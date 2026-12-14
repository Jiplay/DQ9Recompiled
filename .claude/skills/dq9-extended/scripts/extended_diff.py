#!/usr/bin/env python3
"""Compare a DQ9 Extended ROM with the Europe ROM this build runs, and check
what it changes against what DQ9Recompiled relies on.

usage (from the repo root, Python 3.11+):
  python3.13 -I .claude/skills/dq9-extended/scripts/extended_diff.py \
      --patch DQ9_Extended_vX_EUR.xdelta [--rom dq9.nds] \
      [--out build/extended-diff/vX] [--baseline build/extended-diff/vY/report.json] \
      [--disasm]
  (or --extended Extended.nds instead of --patch)

Writes to --out: report.md (read this), report.json (for --baseline next
time), ext.nds, the two unpacked trees, and with --disasm patches.txt (old
vs new instructions of every changed spot; needs Xcode's llvm-objdump).
Findings: CONFLICT (fix before porting), CHECK (likely; confirm in
patches.txt), WORK (porting work), NOTE. Exit status 0 regardless.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import vcdiff  # noqa: E402

REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "ext" / "ndsrecomp" / "tools"))
import nds_folder  # noqa: E402

# What DQ9Recompiled owns, that Extended must not touch (keep in step with
# src/hooks/title_ram.h and src/hooks/quest_limit.cpp).
OWNED_RAM = [(0x08000000, 0x08400000, "title RAM window (src/hooks/title_ram.h)")]
OWNED_SAVE = [(0x7200, 0x8000, "quest list, copy 1 (quest_limit.cpp kTails)"),
              (0xF200, 0x10000, "quest list, copy 2 (quest_limit.cpp kTails)")]
# The save bytes the game itself never writes: Extended's own blocks go here.
SPARE_SAVE = [(0x6FF4, 0x8000), (0xEFF4, 0x10000)]
DS_MAIN_RAM_LIMIT = 0x02400000
MAGIC = bytes.fromhex("2106c0dedec00621")  # module params (nitrocode)
AUTOLOAD_NAMES = {0x01FF8000: "itcm", 0x027E0000: "dtcm"}
ARM9_BANK_MODULES = ("arm9", "itcm", "dtcm")  # all in the dq9_arm9 bank


# ------------------------------------------------------------------ decoding
def blz_decompress(data: bytes) -> bytes:
    data = bytearray(data)
    bufbot, extra = struct.unpack_from("<II", data, len(data) - 8)
    hdr_len, comp_len = bufbot >> 24, bufbot & 0xFFFFFF
    out = bytearray(len(data) + extra)
    out[:len(data)] = data
    src, dst, stop = len(data) - hdr_len, len(out), len(data) - comp_len
    while src > stop:
        src -= 1
        flags = out[src]
        for _ in range(8):
            if src <= stop:
                break
            if flags & 0x80:
                src -= 2
                v = out[src] | (out[src + 1] << 8)
                for _ in range((v >> 12) + 3):
                    dst -= 1
                    out[dst] = out[dst + (v & 0xFFF) + 3]
            else:
                src -= 1
                dst -= 1
                out[dst] = out[src]
            flags = (flags << 1) & 0xFF
    return bytes(out)


def modules(tree: Path):
    """{name: (ram, bytes)} for arm9's static part (decompressed, params'
    compressed end cleared), each autoload block (itcm, dtcm: copied there at
    boot), arm7 and every ARM9 overlay (decompressed); plus the autoload list
    and the y9 table."""
    hdr = (tree / "header.bin").read_bytes()
    arm9_ram, arm7_ram = struct.unpack_from("<I", hdr, 0x28)[0], struct.unpack_from("<I", hdr, 0x38)[0]
    arm9 = bytearray((tree / "arm9.bin").read_bytes())
    p = arm9.find(MAGIC) - 0x1C
    cend = struct.unpack_from("<I", arm9, p + 0x14)[0]
    if cend:
        n = cend - arm9_ram
        arm9 = bytearray(blz_decompress(bytes(arm9[:n])) + bytes(arm9[n:]))
        p = arm9.find(MAGIC) - 0x1C
        struct.pack_into("<I", arm9, p + 0x14, 0)
    params = dict(zip(("autoload_list", "autoload_end", "autoload_start",
                       "bss_start", "bss_end"), struct.unpack_from("<5I", arm9, p)))
    autoloads = []
    pos = params["autoload_start"] - arm9_ram
    for k in range(params["autoload_list"] - arm9_ram, params["autoload_end"] - arm9_ram, 12):
        ram, size, bss = struct.unpack_from("<3I", arm9, k)
        autoloads.append({"ram": ram, "size": size, "bss": bss, "file_offset": pos})
        pos += size
    mods = {"arm9": (arm9_ram, bytes(arm9[: params["autoload_start"] - arm9_ram])),
            "arm7": (arm7_ram, (tree / "arm7.bin").read_bytes())}
    for a in autoloads:
        a["name"] = AUTOLOAD_NAMES.get(a["ram"], f"autoload_{a['ram']:08x}")
        mods[a["name"]] = (a["ram"], bytes(arm9[a["file_offset"]: a["file_offset"] + a["size"]]))
    y9 = (tree / "y9.bin").read_bytes()
    table = []
    for k in range(0, len(y9), 32):
        oid, ram, size, bss, sinit, einit, fid, flags = struct.unpack_from("<8I", y9, k)
        raw = (tree / "overlay" / f"overlay9_{oid:04d}.bin").read_bytes()
        if flags & 0x01000000:
            raw = blz_decompress(raw[: flags & 0xFFFFFF])
        mods[f"ov{oid}"] = (ram, raw)
        table.append({"id": oid, "ram": ram, "size": size, "bss": bss, "file_id": fid,
                      "compressed": bool(flags & 0x01000000)})
    return mods, autoloads, table


def spans(a: bytes, b: bytes, gap=16):
    out, i, n = [], 0, min(len(a), len(b))
    while i < n:
        if a[i] == b[i]:
            i += 1
            continue
        last = j = i
        while j < n and j - last <= gap:
            if a[j] != b[j]:
                last = j
            j += 1
        out.append((i, last + 1))
        i = last + 1
    return out


def nonzero(b: bytes, gap=64):
    out, i, n = [], 0, len(b)
    while i < n:
        if not b[i]:
            i += 1
            continue
        s = last = i
        while i < n and i - last < gap:
            if b[i]:
                last = i
            i += 1
        out.append((s, last + 1))
    return out


def words(b: bytes, base: int, start: int, end: int):
    start &= ~3
    for o in range(start, min(end, len(b) - 3), 4):
        yield base + o, struct.unpack_from("<I", b, o)[0]


def llvm_tool(name):
    """Path to an LLVM tool: PATH first (Windows: the build's LLVM), then
    Xcode's (macOS), else None."""
    found = shutil.which(name)
    if found:
        return found
    if sys.platform == "darwin":
        r = subprocess.run(["xcrun", "-f", name], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    return None


def load_hooks():
    """[(config file name, module, hooks)] from config/hooks/*.toml."""
    out = []
    for f in sorted(glob.glob(str(REPO / "config" / "hooks" / "*.toml"))):
        d = tomllib.loads(Path(f).read_text(encoding="utf-8"))
        bank = d["program"]["bank"]
        m = "arm9" if bank == "dq9_arm9" else "arm7" if bank == "dq9_arm7" else f"ov{int(bank.split('_ov')[1])}"
        out.append((os.path.basename(f), m, d.get("hook", [])))
    return out


def hx(v):
    return f"0x{v:08X}"


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--patch", help="Extended's EUR xdelta (from the original ROM)")
    g.add_argument("--extended", help="an already patched Extended EUR ROM")
    ap.add_argument("--rom", default=str(REPO / "dq9.nds"))
    ap.add_argument("--out", help="default: build/extended-diff/<extended sha1 prefix>")
    ap.add_argument("--baseline", help="report.json of an earlier run, to list what changed since")
    ap.add_argument("--disasm", action="store_true")
    args = ap.parse_args()

    game = tomllib.loads((REPO / "game.toml").read_text(encoding="utf-8"))["game"]
    rom = Path(args.rom).read_bytes()
    rom_sha = hashlib.sha1(rom).hexdigest()
    if rom_sha != game["sha1"]:
        sys.exit(f"{args.rom} is {rom_sha}, not the ROM this build runs ({game['sha1']})")
    if args.patch:
        ext = vcdiff.decode(rom, Path(args.patch).read_bytes())
    else:
        ext = Path(args.extended).read_bytes()
    ext_sha = hashlib.sha1(ext).hexdigest()
    out = Path(args.out or REPO / "build" / "extended-diff" / ext_sha[:10])
    out.mkdir(parents=True, exist_ok=True)
    (out / "ext.nds").write_bytes(ext)
    for name, data in (("orig", rom), ("ext", ext)):
        if (out / name).exists():
            shutil.rmtree(out / name)
        nds_folder.unpack(data, out / name)

    R = {"extended_sha1": ext_sha, "extended_size": len(ext), "game_code": ext[0xC:0x10].decode(),
         "title": ext[0:12].decode(errors="replace").strip("\0")}
    findings = []  # (level, text): CONFLICT must be fixed, WORK is porting work, NOTE informs

    def find(level, text):
        findings.append((level, text))

    # ---- files
    o_files, e_files = {}, {}
    for side, d in (("orig", o_files), ("ext", e_files)):
        root = out / side
        for p in root.rglob("*"):
            if p.is_file():
                d[p.relative_to(root).as_posix()] = p
    changed = sorted(k for k in o_files.keys() & e_files.keys()
                     if k.startswith("data/") and o_files[k].read_bytes() != e_files[k].read_bytes())
    added = sorted(k for k in e_files.keys() - o_files.keys() if k.startswith(("data/", "unnamed/")))
    removed = sorted(k for k in o_files.keys() - e_files.keys() if k.startswith("data/"))
    R["data"] = {"changed": changed, "added": added, "removed": removed}

    # data files that this repo's code reads by name
    names = {Path(k).name for k in changed + removed}
    used = {}
    for src in list((REPO / "src" / "hooks").glob("*.[ch]*")) + list((REPO / "scripts").glob("*.py")) \
            + list((REPO / "scripts").glob("*.toml")) + list((REPO / "tools").glob("*.py")):
        text = src.read_text(encoding="utf-8", errors="replace")
        for n in names:
            if n in text:
                used.setdefault(n, []).append(src.relative_to(REPO).as_posix())
    R["data_used_by_repo"] = used
    ja = sorted(n for n, who in used.items() if all(Path(w).name.startswith("ja") for w in who))
    if ja:
        find("NOTE", f"{len(ja)} changed data files are only read by the Japanese conversion "
                     f"(scripts/ja-*): matters only for a Japanese Extended")
    for n, who in sorted(used.items()):
        others = sorted({w for w in who if not Path(w).name.startswith("ja")})
        if others:
            find("WORK", f"data file {n} changed and is read by {', '.join(others)}: check it still parses")

    # ---- code
    om, o_auto, o_table = modules(out / "orig")
    em, e_auto, e_table = modules(out / "ext")
    R["autoloads"] = {"orig": o_auto, "ext": e_auto}
    R["overlays"] = {"orig": o_table, "ext": e_table}
    code = {}
    new_regions = []  # (module, ram start, ram end)
    for name, (ram, b) in em.items():
        if name not in om:
            code[name] = {"ram": ram, "new": True, "size": len(b), "spans": []}
            new_regions += [(name, ram + s, ram + e) for s, e in nonzero(b)]
            continue
        oram, a = om[name]
        sp = spans(a, b)
        if not sp and len(a) == len(b) and oram == ram:
            continue
        code[name] = {"ram": ram, "orig_ram": oram, "orig_size": len(a), "size": len(b),
                      "spans": [[ram + s, ram + e] for s, e in sp]}
        if len(b) > len(a):
            new_regions += [(name, ram + len(a) + s, ram + len(a) + e) for s, e in nonzero(b[len(a):])]
    for oa, ea in zip(o_auto, e_auto):
        if (oa["size"], oa["bss"]) != (ea["size"], ea["bss"]):
            find("WORK", f"{ea['name']} block at {hx(ea['ram'])}: size {oa['size']:#x} -> {ea['size']:#x}, "
                         f"bss {oa['bss']:#x} -> {ea['bss']:#x}: new code or data there")
    if len(e_auto) != len(o_auto):
        find("WORK", f"autoload blocks: {len(o_auto)} -> {len(e_auto)}")
    R["code"] = code
    R["new_regions"] = [[m, s, e] for m, s, e in new_regions]

    for t_o, t_e in zip(o_table, e_table):
        for key in ("ram", "size", "bss", "compressed"):
            if t_o[key] != t_e[key]:
                find("WORK", f"ov{t_e['id']}: {key} {t_o[key]!r} -> {t_e[key]!r}")
    for t in e_table[len(o_table):]:
        where = "above the DS's 4 MB: static_scan_dq9.py and prepare_dq9.py skip it, the runner mirrors it" \
            if t["ram"] >= DS_MAIN_RAM_LIMIT else "in main RAM"
        find("WORK", f"new overlay ov{t['id']} at {hx(t['ram'])}, {t['size']:#x} bytes, {where}")

    # ---- literals in Extended's new and changed code
    def ext_words():
        for m, s, e in new_regions:
            ram, b = em[m]
            yield from ((m, addr, v) for addr, v in words(b, ram, s - ram, e - ram))
        for m, c in code.items():
            ram, b = em[m]
            for s, e in c["spans"]:
                yield from ((m, addr, v) for addr, v in words(b, ram, s - ram, e - ram + 3))

    save_refs, ram_refs = set(), set()
    for m, addr, v in ext_words():
        if v & 3:  # offsets and pointers in use are word aligned; the rest is data
            continue
        for lo, hi in SPARE_SAVE:
            if lo <= v < hi:
                save_refs.add((m, addr, v))
        for lo, hi, what in OWNED_RAM:
            if lo <= v < hi:
                ram_refs.add((m, addr, v, what))
    R["save_offsets"] = sorted([m, a, v] for m, a, v in save_refs)
    for m, a, v, what in sorted(ram_refs):
        find("CONFLICT", f"{m} {hx(a)} holds {hx(v)}, in the {what}")
    for m, a, v in sorted(save_refs):
        clash = [w for lo, hi, w in OWNED_SAVE if lo <= v < hi]
        if clash:
            find("CHECK", f"{m} {hx(a)}: {v:#x} would be in the {clash[0]}, if it is a save "
                          "offset (see patches.txt: is it passed to the save read/write?)")

    # ---- hooks
    hooked, hook_hits = {}, []
    for f, m, hooks in load_hooks():
        group = ARM9_BANK_MODULES if m == "arm9" else (m,)
        for mm in group:
            hooked.setdefault(mm, []).append(f)
        for h in hooks:
            for s, e in (x for mm in group for x in code.get(mm, {}).get("spans", [])):
                if s - 16 <= h["address"] < e + 16:
                    hook_hits.append((f, h["name"], h["address"], s, e))
    for f, name, a, s, e in hook_hits:
        find("CONFLICT", f"hook {name} ({f}) at {hx(a)} is on or next to a changed span {hx(s)}-{hx(e)}")
    resha = sorted({f for m in code for f in hooked.get(m, [])})
    R["hook_configs_to_resha"] = resha
    if resha:
        find("WORK", f"{len(resha)} hook configs need the new bank SHA-1: {', '.join(resha)}")

    # addresses the hook sources hard-code that Extended changed (main
    # program and ITCM only: an overlay address is ambiguous)
    src_hits = []
    for src in (REPO / "src" / "hooks").glob("*.[ch]*"):
        for ln, line in enumerate(src.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            line = line.split("//")[0]
            if "kLegacy" in line:  # where older builds kept things, on purpose
                continue
            for tok in re.findall(r"0x0[12][0-9A-Fa-f]{6}", line):
                v = int(tok, 16)
                if not (0x01FF8000 <= v < 0x02000000 or 0x02000000 <= v < 0x020F2E60):
                    continue
                for s, e in (x for mm in ARM9_BANK_MODULES for x in code.get(mm, {}).get("spans", [])):
                    if s <= v < e:
                        src_hits.append((f"{src.relative_to(REPO).as_posix()}:{ln}", v))
                for m, s, e in new_regions:
                    if m in ARM9_BANK_MODULES and s <= v < e:
                        src_hits.append((f"{src.relative_to(REPO).as_posix()}:{ln}", v))
    for where, v in sorted(set(src_hits)):
        find("CONFLICT", f"{where} names {hx(v)}, which Extended changed or now uses")

    # ---- build-tool assumptions
    unprotect = (REPO / "tools" / "ov029_unprotect.py").read_text(encoding="utf-8")
    m = re.search(r"^SIZE = (0x[0-9A-Fa-f]+)", unprotect, re.M)
    if m and "ov29" in em and len(em["ov29"][1]) != int(m.group(1), 16):
        find("WORK", f"ov29 is {len(em['ov29'][1]):#x} bytes; tools/ov029_unprotect.py expects {m.group(1)}")
    if len(ext) != game.get("rom_size", len(rom)):
        find("WORK", f"ROM is {len(ext):#x} bytes; game.toml rom_size is {game.get('rom_size', 0):#x}")

    # ---- baseline
    if args.baseline:
        base = json.loads(Path(args.baseline).read_text(encoding="utf-8"))
        delta = []
        for m, c in code.items():
            old = {tuple(x) for x in base.get("code", {}).get(m, {}).get("spans", [])}
            new = {tuple(x) for x in c["spans"]}
            if new - old or old - new:
                delta.append(f"{m}: {len(new - old)} new spans, {len(old - new)} gone: "
                             + ", ".join(f"{hx(s)}-{hx(e)}" for s, e in sorted(new - old)[:20]))
        for m in base.get("code", {}).keys() - code.keys():
            delta.append(f"{m}: no longer changed")
        for k in ("changed", "added", "removed"):
            old, new = set(base["data"][k]), set(R["data"][k])
            if new != old:
                delta.append(f"data {k}: +{sorted(new - old)} -{sorted(old - new)}")
        old_save = {v for _, _, v in base.get("save_offsets", [])}
        new_save = {v for _, _, v in R["save_offsets"]}
        if new_save != old_save:
            delta.append(f"save offsets: +{sorted(map(hex, new_save - old_save))} -{sorted(map(hex, old_save - new_save))}")
        R["since_baseline"] = delta

    # ---- disassembly
    if args.disasm:
        od, cc = llvm_tool("llvm-objdump"), llvm_tool("clang")
        if not od or not cc:
            find("NOTE", "--disasm: needs LLVM's llvm-objdump and clang (Xcode on macOS, "
                         "the LLVM the Windows build uses on Windows)")
        else:
            work = out / "disasm"
            work.mkdir(exist_ok=True)

            def obj(side, m, b):
                fn = work / f"{side}.{m}.bin"
                fn.write_bytes(b)
                (work / f"{side}.{m}.s").write_text(f'.section .text\n.incbin "{fn.resolve().as_posix()}"\n',
                                                    encoding="utf-8")
                subprocess.run([cc, "-target", "armv5te-none-eabi", "-c",
                                str(work / f"{side}.{m}.s"), "-o", str(work / f"{side}.{m}.o")], check=True)
                return work / f"{side}.{m}.o"

            def dis(o, base, s, e):
                txt = subprocess.run([od, "-d", "--triple=armv5te", "--no-show-raw-insn",
                                      f"--start-address={s - base}", f"--stop-address={e - base}", str(o)],
                                     capture_output=True, text=True).stdout
                res = {}
                for line in txt.splitlines():
                    mm = re.match(r"\s*([0-9a-f]+):\s+(.*)", line)
                    if mm:
                        res[int(mm[1], 16) + base] = re.sub(r"\s*<\.text\+0x[0-9a-f]+>", "", mm[2]).split("@")[0].strip()
                return res

            lines = ["Branch targets are offsets from the start of the module, not RAM addresses.", ""]
            for m, c in code.items():
                ram = em[m][0]
                eo = obj("ext", m, em[m][1])
                oo = obj("orig", m, om[m][1]) if m in om else None
                lines.append(f"== {m} @{hx(ram)}")
                for s, e in c["spans"]:
                    s, e = s & ~3, (e + 3) & ~3
                    x, o = dis(eo, ram, s, e), dis(oo, ram, s, e) if oo else {}
                    lines.append(f"  -- {hx(s)}..{hx(e)}")
                    lines += [f"    {a:08x}: {o.get(a, '?'):40s} => {x[a]}" for a in sorted(x) if o.get(a) != x[a]]
                for mm, s, e in new_regions:
                    if mm != m:
                        continue
                    lines.append(f"  ++ new {hx(s)}..{hx(e)}")
                    lines += [f"    {a:08x}: {t}" for a, t in sorted(dis(eo, ram, s, e).items())]
            (out / "patches.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # ---- report
    R["findings"] = findings
    (out / "report.json").write_text(json.dumps(R, indent=1), encoding="utf-8")
    md = [f"# DQ9 Extended vs {game['id']} — {R['title']} {R['game_code']}",
          "", f"- Extended ROM SHA-1 `{ext_sha}`, {len(ext):#x} bytes",
          f"- data: {len(changed)} files changed, {len(added)} added, {len(removed)} removed", ""]
    for level in ("CONFLICT", "CHECK", "WORK", "NOTE"):
        items = [t for lv, t in findings if lv == level]
        md.append(f"## {level} ({len(items)})")
        md += [f"- {t}" for t in items] or ["- none"]
        md.append("")
    md.append("## Code changed")
    for m, c in code.items():
        nb = sum(e - s for s, e in c["spans"])
        md.append(f"- {m} @{hx(c['ram'])}: {len(c['spans'])} spans, {nb} bytes"
                  + (f", size {c.get('orig_size', 0):#x} -> {c['size']:#x}" if c.get("orig_size") != c["size"] else "")
                  + (" (new)" if c.get("new") else ""))
    md += ["", "## New code and data regions"]
    md += [f"- {m} {hx(s)}-{hx(e)} ({e - s} bytes)" for m, s, e in new_regions]
    md += ["", "## Save offsets in Extended's code (spare save bytes)"]
    md += [f"- {m} {hx(a)}: {v:#x}" for m, a, v in R["save_offsets"]] or ["- none"]
    if args.baseline:
        md += ["", "## Since the baseline"] + ([f"- {d}" for d in R["since_baseline"]] or ["- nothing"])
    md += ["", "## Data files", "", "Changed:", ""] + [f"- {k}" for k in changed] \
        + ["", "Added:", ""] + [f"- {k}" for k in added]
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    n_conf = sum(1 for lv, _ in findings if lv == "CONFLICT")
    print(f"{out / 'report.md'}: {n_conf} conflict(s), {len(findings) - n_conf} other finding(s)")


if __name__ == "__main__":
    main()
