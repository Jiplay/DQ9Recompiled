# DQ9Recompiled (local fork)

A static recompilation of Dragon Quest IX (Europe, YDQP) on ndsrecomp
(`ext/ndsrecomp`). `dq9.nds` in the root is the Europe ROM the build checks
(SHA-1 ff761d349709f329c8ac4bd0023fdce21861e8a1).

## Build

It must keep building on macOS and Windows (upstream CI also builds Linux
and Android). Windows builds with LLVM clang targeting MSVC (LLVM 22+, C++20,
`-DNOMINMAX -D_CRT_SECURE_NO_WARNINGS -D__WIN32__`, see `scripts/build.py`
and `.github/workflows/_build.yml`): hooks stay standard C++, no POSIX
headers. Python scripts open text with `encoding="utf-8"` (configs hold
Japanese) and use `pathlib`. Every hook compiles from source includes alone
(`-I ext/ndsrecomp/runner/src -I ext/ndsrecomp/recompiler/armv4t
-I ext/ndsrecomp/recompiler/support -I ext/ndsrecomp/external/arm-recomp-core/common`),
handy for a quick `-fsyntax-only` check.

- Python 3.10+ is needed. On this Mac the default `python3` is Xcode's 3.9:
  use `/opt/homebrew/bin/python3.13`. On Windows: `py -3.13`, with LLVM on
  PATH.
- `python3.13 scripts/build.py` builds `./DQ9Recompiled`.
- `python3.13 scripts/build.py --package DQ9Recompiled-local` also makes
  `DQ9Recompiled.app` (replacing the one there) and
  `pkg/DQ9Recompiled-local.dmg`. Older apps are kept renamed
  (`DQ9Recompiled-<date>.app`, gitignored).
- `build.py` applies `patches/<prefix>*.patch` to the submodules and stops if
  one no longer applies. When upstream ndsrecomp carries a fix, move its
  patch to `patches/retired/`. `ext/recomp-net` shows as modified because the
  build applies `recomp-net-poll-retry.patch`: never commit that.

## Git

- `origin` is upstream (birabittoh): never push there. Push only to `fork`
  (git@github.com:Jiplay/DQ9Recompiled.git). Local `main` tracks
  `origin/main`, so always `git push fork main`.
- `.venv-py39-old/`, `ndsrecomp/` and `recomp-net/` at the root are
  untracked leftovers. Commit with explicit paths
  (`git commit -- <paths>`) and check `git show --stat HEAD` before pushing:
  a plain `git add` + commit once swept them in.
- Updating from upstream: back up the save first, stash the submodules'
  local changes, `git merge origin/main`, `git submodule update --init`, pop
  the stashes, rebuild.

## The player's save

`~/Library/Application Support/DQ9Recompiled/` on macOS,
`Documents\DQ9Recompiled\` on Windows (`saves/DQ9Recompiled.sav`,
`savestates/`, `settings.toml`). Before an update or any change to save
handling, copy them to `backups/<YYYY-MM-DD_HHMMSS>-<why>/` there and to
`~/Documents/DQ9-save-backups/<timestamp>/`, and compare hashes. Never delete
backups. Test save changes on a copy: `./DQ9Recompiled --save-path <copy>`.

## Hooks and what they own

`config/hooks/*.toml` place hooks at Europe's addresses (each file pinned to
its code bank's SHA-1); handlers in `src/hooks/`. Memory and save bytes the
hooks use beyond the game's own:

- title RAM 0x08000000-0x08400000, split in `src/hooks/title_ram.h` (inn
  guests, quest slots past 8). Free ITCM is not free under DQ9 Extended.
- save file: the game writes [0x10, 0x6FF4) and [0x8010, 0xEFF4); DQ9
  Extended keeps [0x7000, 0x71B8) of each copy; the quest list
  (`quest_limit.cpp`) is from 0x7200 (0xF200).

## DQ9 Extended

A fan mod (github damien080505/DQ9-Extended) that changes code and data. Use
the `dq9-extended` skill (`.claude/skills/dq9-extended/`) to check a new
release against this repo or to work on porting it. It has no license:
ask its author before shipping anything built from its code.

`config/extended.toml` says which Extended release and commit this repo is
at; the README's "DQ9 Extended" section shows it (CI checks they agree) and
a weekly workflow opens a `dq9-extended` issue when Extended moves on. The
Extended build is the `extended-build` branch, worked on in
`../DQ9Recompiled-extended` (own ndsrecomp checkout).
