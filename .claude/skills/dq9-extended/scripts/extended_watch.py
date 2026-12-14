#!/usr/bin/env python3
"""Checks whether DQ9 Extended moved on since the commit this repo reviewed.

Reads config/extended.toml, asks GitHub for Extended's commits after its
`reviewed_commit`, and keeps one issue labelled `dq9-extended` in this repo
up to date: opened (or updated) while there are new commits, closed once the
file is updated past them. Run weekly by .github/workflows/extended-watch.yml;
locally, --dry-run prints the report without touching any issue.

Standard library only. A token (GITHUB_TOKEN or GH_TOKEN) is needed to write
the issue; reading Extended's public repo works without one.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
CONFIG = ROOT / "config" / "extended.toml"
README = ROOT / "README.md"
LABEL = "dq9-extended"
TITLE = "DQ9 Extended has new commits"
API = "https://api.github.com"


def read_config(path: Path) -> dict:
    """The [extended] table. tomllib needs Python 3.11; the file is flat
    key = "string" | integer lines, which the fallback reads."""
    text = path.read_text(encoding="utf-8")
    try:
        import tomllib
        return tomllib.loads(text)["extended"]
    except ImportError:
        out = {}
        for line in text.splitlines():
            m = re.match(r'\s*(\w+)\s*=\s*(?:"([^"]*)"|(\d+))', line)
            if m:
                out[m[1]] = m[2] if m[2] is not None else int(m[3])
        return out


def api(method: str, url: str, token: str | None, body: dict | None = None):
    req = urllib.request.Request(
        url if url.startswith("http") else API + url, method=method,
        data=json.dumps(body).encode("utf-8") if body is not None else None,
        headers={"Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28",
                 "User-Agent": "dq9-extended-watch"})
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    if body is not None:
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    return json.loads(data.decode("utf-8")) if data else None


MAX_COMMITS = 300  # how far back reviewed_commit is looked for


def new_commits(ext: str, branch: str, reviewed: str, token: str | None):
    """Extended's commits after `reviewed` on `branch`, newest first, each
    with its changed files, or None if `reviewed` is not among the last
    MAX_COMMITS. Commit by commit: GitHub gives up on a compare across the
    release commits (their patch files are large)."""
    found, page = [], 1
    while len(found) < MAX_COMMITS:
        batch = api("GET", f"/repos/{ext}/commits?sha={branch}&per_page=100&page={page}", token)
        if not batch:
            return None
        for c in batch:
            if c["sha"] == reviewed:
                for c2 in found:
                    try:
                        c2["files"] = api("GET", f"/repos/{ext}/commits/{c2['sha']}",
                                          token).get("files") or []
                    except urllib.error.HTTPError:
                        c2["files"] = None  # too large to list
                return found
            found.append(c)
        page += 1
    return None


def report(cfg: dict, commits: list, branch: str) -> str:
    """The issue body (Markdown) for new commits (newest first)."""
    repo, reviewed = cfg["repo"], cfg["reviewed_commit"]
    n = len(commits)
    files = {}
    for c in reversed(commits):
        for f in c.get("files") or []:
            files[f["filename"]] = f["status"]
    unknown = sum(1 for c in commits if c.get("files") is None)
    patches = sorted(name for name in files if name.startswith("PATCHS/"))
    lines = [
        f"[DQ9 Extended](https://github.com/{repo}) has **{n} new "
        f"commit{'s' if n != 1 else ''}** since the one this repo last "
        f"reviewed ([`{reviewed[:7]}`](https://github.com/{repo}/commit/{reviewed}), "
        f"{cfg['version']}).", ""]
    if patches:
        lines += ["**Patch files changed (a new release?):**", ""]
        lines += [f"- `{name}` ({files[name]})" for name in patches]
    elif unknown:
        lines += [f"{unknown} commit(s) too large to list: check them for new "
                  "patch files."]
    else:
        lines += ["No patch file changed: probably documentation only, with "
                  "nothing to port. Check, then move `reviewed_commit` on."]
    lines += ["", "| Commit | Date | Message |", "|---|---|---|"]
    for c in commits[:30]:
        msg = c["commit"]["message"].split("\n", 1)[0].replace("|", "\\|")[:100]
        lines.append(f"| [`{c['sha'][:7]}`]({c['html_url']}) | "
                     f"{c['commit']['committer']['date'][:10]} | {msg} |")
    if n > 30:
        lines.append(f"| … | | {n - 30} older ones not shown |")
    lines += ["", f"Files changed: {len(files)} ({len(patches)} under PATCHS/, "
              f"{len(files) - len(patches)} other).",
              f"[All changes](https://github.com/{repo}/compare/{reviewed}...{branch})",
              "",
              "To review: run the `dq9-extended` skill on the new patch, then "
              "update `config/extended.toml` (`reviewed_commit`, and the "
              "version fields for a new release) and the README's DQ9 Extended "
              "section. This issue closes on the next check after that."]
    return "\n".join(lines) + "\n"


def readme_problems(cfg: dict, readme: Path) -> list[str]:
    """What README.md's DQ9 Extended section misses of config/extended.toml."""
    text = readme.read_text(encoding="utf-8")
    want = {
        "version": f"**{cfg['version']}**",
        "patch_commit": cfg["patch_commit"],
        "reviewed_commit": f"commit/{cfg['reviewed_commit']}",
        "reviewed_commit (badge)": f"commits-since/{cfg['repo']}/{cfg['reviewed_commit']}",
        "status": cfg["status"],
    }
    return [f"README.md does not show {key} ({value})"
            for key, value in want.items() if value not in text]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", type=Path, default=CONFIG)
    ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY"),
                    help="owner/name the issue lives in (default: $GITHUB_REPOSITORY)")
    ap.add_argument("--dry-run", action="store_true",
                    help="print the report; read nothing but Extended, write nothing")
    ap.add_argument("--check-readme", action="store_true",
                    help="only check that README.md shows config/extended.toml (offline)")
    args = ap.parse_args()

    cfg = read_config(args.config)
    if args.check_readme:
        problems = readme_problems(cfg, README)
        for p in problems:
            print(f"error: {p}", file=sys.stderr)
        if not problems:
            print("README.md matches config/extended.toml")
        return 1 if problems else 0
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    ext = cfg["repo"]
    branch = api("GET", f"/repos/{ext}", token)["default_branch"]
    commits = new_commits(ext, branch, cfg["reviewed_commit"], token)
    if commits is None:
        print(f"error: reviewed_commit is not among the last {MAX_COMMITS} "
              f"commits of {ext}'s {branch} (history rewritten?)", file=sys.stderr)
        return 1
    body = report(cfg, commits, branch) if commits else None
    summary = body or (f"DQ9 Extended: up to date ({cfg['version']}, nothing "
                       f"after `{cfg['reviewed_commit'][:7]}`).\n")
    print(summary, end="")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(summary)
    if args.dry_run:
        return 0
    if not args.repo or not token:
        print("error: --repo and a token are needed to write the issue "
              "(or pass --dry-run)", file=sys.stderr)
        return 2

    repo = args.repo
    try:
        api("POST", f"/repos/{repo}/labels", token,
            {"name": LABEL, "color": "5319e7",
             "description": "A new DQ9 Extended commit to review"})
    except urllib.error.HTTPError as e:
        if e.code != 422:  # 422: it exists already
            raise
    open_issues = [i for i in api("GET", f"/repos/{repo}/issues?state=open&labels={LABEL}",
                                  token) if "pull_request" not in i]
    if body:
        if open_issues:
            issue = open_issues[0]
            if (issue.get("body") or "") != body:
                api("PATCH", f"/repos/{repo}/issues/{issue['number']}", token, {"body": body})
                print(f"updated issue #{issue['number']}")
        else:
            issue = api("POST", f"/repos/{repo}/issues", token,
                        {"title": TITLE, "body": body, "labels": [LABEL]})
            print(f"opened issue #{issue['number']}")
    else:
        for issue in open_issues:
            api("POST", f"/repos/{repo}/issues/{issue['number']}/comments", token,
                {"body": f"Reviewed up to `{cfg['reviewed_commit'][:7]}` "
                         f"({cfg['version']}): closing."})
            api("PATCH", f"/repos/{repo}/issues/{issue['number']}", token,
                {"state": "closed", "state_reason": "completed"})
            print(f"closed issue #{issue['number']}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:300]
        print(f"error: GitHub API {e.code} for {e.url}: {detail}", file=sys.stderr)
        sys.exit(1)
