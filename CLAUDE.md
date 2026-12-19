# Starflight (local fork of DQ9Recompiled)

The project is named **Starflight** since 2026-12-19: the repo, releases, app,
window title and installer. These keep the old name `DQ9Extended` on purpose:
the executable (the Windows updater restarts it by name), the data folder
(`app_name`: players' saves), the online `game_name` (lobbies match on it) and
the bundle and installer ids. Never create a repo named `Jiplay/DQ9Recompiled`
again: v0.1.x finds updates through GitHub's redirect from it.

A static recompilation of Dragon Quest IX (Europe, YDQP) on ndsrecomp
(`ext/ndsrecomp`) that builds **DQ9 Extended** (see below). `dq9.nds` in the
root is the ROM the build checks: DQ9 Extended v1.0.2 (SHA-1
44090ba0d2a46308057047dc72f5d74605700770), made from the Europe ROM
(ff761d349709f329c8ac4bd0023fdce21861e8a1) with
`python3.13 scripts/extended_rom.py --base <europe.nds> --out dq9.nds`.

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
- `python3.13 scripts/build.py` builds `./DQ9Extended`.
- `python3.13 scripts/build.py --package DQ9Extended-local` also makes
  `Starflight.app` (replacing the one there) and
  `pkg/DQ9Extended-local.dmg`.
- `build.py` applies `patches/<prefix>*.patch` to the submodules and stops if
  one no longer applies. When upstream ndsrecomp carries a fix, move its
  patch to `patches/retired/`. `ext/recomp-net` shows as modified because the
  build applies `recomp-net-poll-retry.patch`: never commit that.

## Git

- `origin` is upstream (birabittoh): never push there. Push only to `fork`
  (git@github.com:Jiplay/Starflight.git). Local `main` tracks
  `origin/main`, so always `git push fork main`.
- One branch: `main` is the DQ9 Extended build (`extended-build` was merged
  into it on 2026-12-16 and is no longer worked on). Merging `origin/main`
  brings upstream's changes to the normal game into it.
- `.venv-py39-old/`, `ndsrecomp/` and `recomp-net/` at the root are
  untracked leftovers. Commit with explicit paths
  (`git commit -- <paths>`) and check `git show --stat HEAD` before pushing:
  a plain `git add` + commit once swept them in.
- Updating from upstream: back up the save first, stash the submodules'
  local changes, `git merge origin/main`, `git submodule update --init`, pop
  the stashes, `python3.13 scripts/versions.py --update` (the DQ9Recompiled
  version the game shows; put it in the README's table too), rebuild.

## The player's save

`~/Library/Application Support/DQ9Extended/` on macOS,
`Documents\DQ9Extended\` on Windows (`saves/DQ9Extended.sav`,
`savestates/`, `settings.toml`). The normal game's, from before the merge,
is in `DQ9Recompiled/` there, with `DQ9Recompiled.app`. Before an update or any change to save
handling, copy them to `backups/<YYYY-MM-DD_HHMMSS>-<why>/` there and to
`~/Documents/DQ9-save-backups/<timestamp>/`, and compare hashes. Never delete
backups. Test save changes on a copy: `./DQ9Extended --save-path <copy>`.

## Hooks and what they own

`config/hooks/*.toml` place hooks at Europe's addresses (each file pinned to
its code bank's SHA-1); handlers in `src/hooks/`. Memory and save bytes the
hooks use beyond the game's own:

- title RAM 0x08000000-0x08400000, split in `src/hooks/title_ram.h` (inn
  guests, Detailed models' battle models, quest slots past 8). Free ITCM is
  not free under DQ9 Extended.
- save file: the game writes [0x10, 0x6FF4) and [0x8010, 0xEFF4); DQ9
  Extended keeps [0x7000, 0x71B8) of each copy; the quest list
  (`quest_limit.cpp`) is from 0x7200 (0xF200).

## DQ9 Extended

A fan mod (github damien080505/DQ9-Extended) that changes code and data. Use
the `dq9-extended` skill (`.claude/skills/dq9-extended/`) to check a new
release against this repo or to work on porting it. It has no license, but
its author agreed (2026-12-15) to this fork releasing DQ9 Extended builds;
ask before anything from it goes elsewhere.

`config/extended.toml` says which Extended release and commit this repo is
at; the README's "DQ9 Extended" section shows it (CI checks they agree) and
a weekly workflow opens a `dq9-extended` issue when Extended moves on.

Releases: a `v*` tag on `main` runs the fork's Release workflow
(Windows, macOS; `Starflight-<tag>-<platform>` assets, which the app
updates itself from, copies named `DQ9Extended-...` for v0.1.x, plus
`Starflight-<tag>-win-amd64-setup.exe` from
`scripts/windows-installer.iss`); a tag with a hyphen (`v0.1.0-rc1`) only builds
artifacts. CI reads the Europe ROM from the private repo
`Jiplay/DQ9Recompiled-assets` (release `rom`, secret `ASSETS_TOKEN`) and
patches it with `scripts/extended_rom.py`. Never push upstream's `v*` tags
to `fork`. The player guide is `JOUER.md`. Multiplayer between two places goes through
Netplay Online (upstream's lobby server, `game.toml` `[online]`).
