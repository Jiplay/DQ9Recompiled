---
name: dq9-extended
description: Check a new DQ9 Extended release (github damien080505/DQ9-Extended, a fan mod shipped as xdelta patches) against DQ9Recompiled. Use when Extended publishes a new version, when asked whether Extended still works with or clashes with this repo, or when porting Extended onto the recompiled build. It diffs Extended's ROM with the Europe ROM and checks the changes against the hooks, the save file and the memory this repo uses.
---

# DQ9 Extended vs DQ9Recompiled

DQ9 Extended changes both data and code of the Europe ROM (YDQP). This repo
runs recompiled code that must match the ROM byte for byte, and its hooks
assume Europe's addresses, free memory and spare save bytes. This skill finds
what a new Extended release changes and what that breaks here.

Read `references/v1.0.2-findings.md` first: what the last analysed release
does, its save blocks, known false alarms, the fixed conflicts and the open
porting work.

Which release this repo is at lives in `config/extended.toml` (version,
patch commit, `reviewed_commit`, status), shown in the README's "DQ9
Extended" section. `.github/workflows/extended-watch.yml` checks Extended
every Monday and keeps one issue labelled `dq9-extended` open while it has
commits after `reviewed_commit`: that issue is usually why this skill runs.
`python scripts/extended_watch.py --dry-run` gives the same report locally.

The Extended build itself is the `extended-build` branch (worktree
`../DQ9Recompiled-extended` on the user's Mac): game.toml, build.py and
prepare_dq9.py pinned to Extended's ROM, the hook configs pinned to its
banks, `[memory] upper_main_ram` with its ndsrecomp patch, and the ov29 hook
that loads Extended's heaps. A new release means re-pinning those too.

Everything here runs on macOS and Windows. Commands are given for both;
on Windows use PowerShell from the repo root, with the LLVM the Windows
build already needs on PATH.

## 1. Before anything: protect the save

The data folder is `~/Library/Application Support/DQ9Recompiled` on macOS,
`Documents\DQ9Recompiled` on Windows (or next to the executable if a
`portable.txt` is there). The save is `saves/DQ9Recompiled.sav` (65536
bytes). Before running anything that touches it, copy `saves/`,
`savestates/` and `settings.toml` into `backups/<YYYY-MM-DD_HHMMSS>-<why>/`
in the data folder and into `~/Documents/DQ9-save-backups/<timestamp>/`
(`Documents\DQ9-save-backups\<timestamp>\` on Windows). Compare hashes
(`shasum` / `Get-FileHash`). Never delete earlier backups.

## 2. Get the release

Extended has no GitHub releases: the patches sit in its repo's `PATCHS/`.

```sh
gh api repos/damien080505/DQ9-Extended/contents/CHANGELOG.md --jq .content | base64 -d
gh api repos/damien080505/DQ9-Extended/contents/CHECKSUMS.txt --jq .content | base64 -d
gh api repos/damien080505/DQ9-Extended/contents/PATCHS --jq '.[].name'
mkdir -p build/extended-src/vX && curl -sL -o build/extended-src/vX/eur.xdelta \
  https://github.com/damien080505/DQ9-Extended/raw/main/PATCHS/DQ9_Extended_vX_EUR.xdelta
shasum -a 256 build/extended-src/vX/eur.xdelta   # must match CHECKSUMS.txt [EUR] "Patch"
```

Windows (PowerShell; `gh` works the same, decode with .NET):

```powershell
$b64 = gh api repos/damien080505/DQ9-Extended/contents/CHECKSUMS.txt --jq .content
[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String(($b64 -join '')))
New-Item -ItemType Directory -Force build\extended-src\vX | Out-Null
Invoke-WebRequest -OutFile build\extended-src\vX\eur.xdelta `
  https://github.com/damien080505/DQ9-Extended/raw/main/PATCHS/DQ9_Extended_vX_EUR.xdelta
Get-FileHash -Algorithm SHA256 build\extended-src\vX\eur.xdelta
```

Use the full patch from the original ROM (`DQ9_Extended_vX_EUR.xdelta`), not
an update patch. EUR only: this build's code is Europe's.

## 3. Run the diff

From the repo root, with Python 3.11+ (on macOS the default `python3` is
3.9: use `/opt/homebrew/bin/python3.13`; on Windows `py -3.13`):

```sh
/opt/homebrew/bin/python3.13 -I .claude/skills/dq9-extended/scripts/extended_diff.py \
  --patch build/extended-src/vX/eur.xdelta --out build/extended-diff/vX \
  --baseline .claude/skills/dq9-extended/references/v1.0.2-report.json --disasm
```

```powershell
py -3.13 -I .claude\skills\dq9-extended\scripts\extended_diff.py `
  --patch build\extended-src\vX\eur.xdelta --out build\extended-diff\vX `
  --baseline .claude\skills\dq9-extended\references\v1.0.2-report.json --disasm
```

`--disasm` needs LLVM's `clang` and `llvm-objdump`: found on PATH, or
through Xcode on macOS. Without them the report says so and skips it.

It needs no xdelta: `scripts/vcdiff.py` decodes the patch (no secondary
compression; if it stops on that, ask the user to get xdelta3 (`brew install
xdelta` / `scoop install xdelta3`) and pass `--extended` with the patched ROM). It checks the result's SHA-1 against
`dq9.nds` and `game.toml`; compare the Extended SHA-1 it prints with
CHECKSUMS.txt [EUR] "ROM finale" (SHA-1 line).

Output in `build/extended-diff/vX/` (gitignored): `report.md`, `report.json`,
`patches.txt` (old vs new instructions of each changed spot, plus the new
code; branch targets there are module offsets, not addresses), `ext.nds`,
and both ROMs unpacked (`orig/`, `ext/`, the nds_folder.py layout).

## 4. Read the report

- **CONFLICT**: Extended uses something this repo owns: the title RAM window
  (0x08000000-0x08400000), a hook address, or an address a hook source names.
  Must be fixed here before Extended can run on this build.
- **CHECK**: an Extended constant that falls in the quest list's save bytes
  (0x7200-0x8000, 0xF200-0x10000). Open patches.txt at that address: it is a
  real clash only if the value reaches the save read/write calls the ITCM code
  makes (see findings, "Extended's save blocks"). Add new false alarms to the
  findings file.
- **WORK**: porting work: blocks that grew, new overlays, hook configs whose
  bank SHA-1 changes, build-tool assumptions (ov29 size, ROM size), changed
  data files that a hook reads.
- **Since the baseline**: what moved since the last analysed release. New
  save offsets or new code regions deserve a look in patches.txt.

The checks know what this repo owns from constants at the top of
`extended_diff.py` (`OWNED_RAM`, `OWNED_SAVE`). If the repo moves the quest
list, the title RAM window or adds another owner of spare save bytes or free
memory, update them there in the same change.

## 5. Fixing a conflict

Move this repo off what Extended uses; never patch Extended's code. Places
known to be free in both the game and Extended:

- title RAM: `src/hooks/title_ram.h` splits the 4 MB window between hooks
  (map it with `dq9::title_ram::Map()`; give a new user its own range and a
  static_assert). Savestates carry it.
- save bytes 0x71B8-0x7200 and the room left after the quest list (the list
  takes at most 16 + 204*16 + 4 bytes from 0x7200).

Keep reading what older builds left (see `kLegacy*` in quest_limit.cpp), and
write the move so a save that went through Extended is not damaged. Then:
build (`scripts/build.py`), rerun the diff (zero CONFLICT), and test on a
copy of the save (`./DQ9Recompiled --save-path <copy>`, `DQ9Recompiled.exe`
on Windows).

Every fix must build on Windows too (LLVM clang, MSVC target, C++20, flags
`-DNOMINMAX -D_CRT_SECURE_NO_WARNINGS -D__WIN32__`): standard C++ only in
hooks, no POSIX headers, `<cstdio>` formats that UCRT knows. Python: open
text files with `encoding="utf-8"` (the hook configs hold Japanese), build
paths with `pathlib`/`as_posix()`, find tools with `shutil.which`.

## 6. When done

- Save `build/extended-diff/vX/report.json` as
  `references/vX-report.json` and write `references/vX-findings.md` (start
  from the previous one; keep only what is still true). Point this file at
  the new pair.
- Update `config/extended.toml`: `reviewed_commit` and `reviewed_date`
  always (the last Extended commit looked at, even a docs-only one); for a
  new release also `version`, `patch`, `patch_sha256`, `patch_size`,
  `rom_sha1`, `patch_commit`, `patch_date`, and `status`. Then the README's
  "DQ9 Extended" section to match: `python scripts/extended_watch.py
  --check-readme` must pass (CI runs it). The open `dq9-extended` issue
  closes itself at the next weekly check, or run the "DQ9 Extended watch"
  workflow by hand.
- Tell the user what changed, what clashed, what was fixed, and what the
  port still needs.
- Commit only when asked, push only to the `fork` remote.
