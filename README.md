# Starflight

[DQ9 Extended](https://github.com/damien080505/DQ9-Extended) (damien080505) as a
native PC and Mac game, built from
[DQ9Recompiled](https://github.com/birabittoh/DQ9Recompiled) (birabittoh). A
standalone fan project: not an official version of either, provided as is,
without any warranty. **To play, read [JOUER.md](JOUER.md)** (en français, with
an English part).

Below is DQ9Recompiled's own README, with a section on this fork: where it
says DQ9Recompiled, this fork's program and data folder are `DQ9Extended`.

Static recompilation of **Dragon Quest IX: Sentinels of the Starry Skies**
(Europe, `YDQP`, SHA-1 `ff761d349709f329c8ac4bd0023fdce21861e8a1`), built on the
[ndsrecomp](https://github.com/birabittoh/ndsrecomp) framework.

**You must own the game.** This project does **not** ship any copyrighted code,
data, or assets: no ROM, BIOS, firmware or generated code. You provide your own
dump of the USA, PAL or JP (`YDQJ`, experimental) copy of the game.

The game runs as compiled code from its first instruction, with no interpreter,
on a recompiled FreeBIOS and a generated firmware.

Feel free to visit DQ9Recompiled's [official Discord server](https://discord.gg/DJe2pXMH7S) if you need any help.

### DQ9 Extended (this fork)

**To play DQ9 Extended on PC or Mac, read
[JOUER.md](https://github.com/Jiplay/Starflight/blob/main/JOUER.md)**
(en français, with an English part).

This fork tracks [DQ9 Extended](https://github.com/damien080505/DQ9-Extended),
a fan mod, and works on running it on the recompiled build.

| | |
|---|---|
| DQ9Recompiled version | **v1.1.4+44**: its release v1.1.4 and the 44 commits after it |
| DQ9 Extended version | **v1.0.2** (Europe), from Extended commit [`c415745`](https://github.com/damien080505/DQ9-Extended/commit/c4157453315d20387f5746e91a8041261eac3013) (2026-12-13) |
| Reviewed up to | [`7b3fed7`](https://github.com/damien080505/DQ9-Extended/commit/7b3fed7109e07f9460996c1b2824aa353aace66a) (2026-12-14) |
| Extended since then | [![commits since the reviewed one](https://img.shields.io/github/commits-since/damien080505/DQ9-Extended/7b3fed7109e07f9460996c1b2824aa353aace66a?label=new%20commits)](https://github.com/damien080505/DQ9-Extended/compare/7b3fed7109e07f9460996c1b2824aa353aace66a...main) [![last commit](https://img.shields.io/github/last-commit/damien080505/DQ9-Extended?label=last%20commit)](https://github.com/damien080505/DQ9-Extended/commits/main) |
| Status | Played on Windows and macOS, multiplayer included, local and online; a v1.1.4 save carries over with its quests |
| Weekly check | [![DQ9 Extended watch](https://github.com/Jiplay/Starflight/actions/workflows/extended-watch.yml/badge.svg)](https://github.com/Jiplay/Starflight/actions/workflows/extended-watch.yml): opens an [issue](https://github.com/Jiplay/Starflight/issues?q=label%3Adq9-extended) when Extended has new commits |

The source of these values is [`config/extended.toml`](config/extended.toml)
and [`config/recompiled.toml`](config/recompiled.toml); the game shows both
versions, and its own, in Options > Versions.
Builds are shared with the agreement of DQ9 Extended's author, in this
fork's [releases](https://github.com/Jiplay/Starflight/releases).

|   |   |
|:---:|:---:|
| <img width="3840" height="2160" alt="battle" src="https://github.com/user-attachments/assets/44ba7ca2-5543-4fe5-8efb-a62c6e5a469e" /><br>Single-screen battle UI | <img width="3840" height="2160" alt="battle2" src="https://github.com/user-attachments/assets/e44a6eb4-1882-4b3e-ba49-b50d544cb549" /><br>Minimal when not issuing orders |
| <img width="1470" height="2112" alt="vertical" src="https://github.com/user-attachments/assets/5730ddef-47ae-4e60-bc19-40c610ed4046" /><br>Variable resolution support (including ultrawide) | <img width="1441" height="2160" alt="qol" src="https://github.com/user-attachments/assets/d89164d5-cb75-4a4f-b6b4-61799045a7f0" /><br>Quality of life options |

## Features

* **Skip intros**: boots past the logos and the opening movie.
* **Camera zoom**: Manual (mouse wheel, right stick, pinch to zoom) or Auto.
* **Unlocked camera rotation**: you can now rotate it freely.
* **UI size**: optimized text boxes and menus for big windows.
* **Language**: switch between English, French, German, Italian and Spanish
  without a restart. Japanese is available only with a JP ROM.
* **Any resolution**: 3D renders at any resolution, including ultrawide.
* **2nd screen position**: pieces of the secondary screen are drawn on top of
  the primary one during exploration and battles.
* **Mouse-friendly menus**: hover to highlight, one click to choose.
* **60 FPS mode**: Off, Fast or Accurate.
* **Analog movement**: the left stick walks at any angle.
* **Skip text**: press B, the right mouse button or double tap to print instantly.
* **Remappable keyboard**: every keyboard button can be remapped.
* **Touch buttons**: additional touch buttons with adjustable opacity.
* **Virtual stylus**: use the touch screen from a controller.
* **Local DLC**: Sellma's shop and DLC quests work without any external service.
* **Options**: every option is displayed natively in-game.
* **Multiplayer**: local wireless over the LAN, and online lobbies with Netplay,
  direct STUN connections or, with "Online (relay)", through the relay.

## Play

```bash
./DQ9Recompiled
```

On first launch it asks for your ROM and unpacks it into `assets/<code>` in the
data folder; your `.nds` can then be moved or deleted. You can also drag a ROM
over the executable to extract it.

Settings, saves and the unpacked ROM live in a per-user folder, or
next to the executable if a `portable.txt` file is there:

| Platform | Folder |
| --- | --- |
| Linux | `~/.local/share/DQ9Recompiled` |
| Windows | `Documents\DQ9Recompiled` |
| macOS | `~/Library/Application Support/DQ9Recompiled` |

Logs go to `logs/` next to the executable. On macOS, or if that folder
cannot be written, they go to `logs/` in the folder above.

At startup the game checks GitHub for a newer release, offered on the title
screen. To skip that, set `check_for_updates = false` under `[system]` in
`settings.toml`, or launch with `--no-update-check`.

### Controls

| DS button | Keyboard | Gamepad |
| --- | --- | --- |
| D-pad | Arrow keys | D-pad, or the left stick (walks at any angle) |
| A (confirm) | Z | Right face button |
| B (cancel, skip text) | X | Bottom face button |
| X (menu) | S | Top face button |
| Y | A | Left face button |
| L / R (turn the camera) | Q / W | Shoulder buttons |
| Start | Return | Start |
| Select | Backspace | Back / View |

The gamepad's face buttons go by position, as on a DS. Set
`gamepad_layout = "labels"` under `[controls]` in `game.toml` to go by their
names instead (pad A is DS A).

* **Mouse**: the bottom screen is the touch screen. Menus highlight on hover;
  one click picks. The right button prints text instantly, and the wheel
  zooms the camera.
* **Camera**: L and R turn it; L+R together recenters it. Touching both
  on-screen camera buttons does the same. The right stick (up/down) zooms.
* **Fast forward**: hold Tab.
* **Save states**: F1 to F12 load slots 1 to 12; Shift+F1 to F12 save to them.
* **Fullscreen**: Alt+Return.
* **Swap screens** (layouts that show one screen): `` ` ``, the key left of 1.
* **Esc** gives the mouse back when the game has captured it.

### Multiplayer

On first launch Windows asks whether to let the game through its firewall;
allow it on private networks. On Linux, open the ports yourself if a
firewall is on (`sudo ufw allow 26710:26725/udp`, or
`sudo firewall-cmd --add-port=26710-26725/udp`). If the
others still don't show up (networks that block broadcast, or players
reached through a VPN such as Tailscale), add `--local-wireless-peer <IP>`
for each of the other PCs.

**Local wireless**: games running on the same network find each other. One player
opens the Rapportal and the others join from the inn in Stornway. Allow the
runner through your firewall (UDP ports 26710-26725). If peers do not show up,
pass `--local-wireless-peer <IP>`.

Two copies can play on one PC: `--instance 0` and `--instance 1` (separate saves).

## Building from scratch

You need Python 3, CMake, Ninja, clang and SDL3.

```bash
git clone --recursive https://github.com/birabittoh/DQ9Recompiled
cd DQ9Recompiled
```

Put your ROM in the repository root as `dq9.nds`, then:

```bash
python3 scripts/build.py
```

The first build unpacks `dq9.nds` into `assets/YDQP/` and builds from that
folder from then on (`dq9.nds` is no longer needed). A runner started from
the repository finds `assets/YDQP/` on its own.

`python3 scripts/build.py --package` then packs the build as the release asset
the updater looks for (`DQ9Recompiled-<tag>-<platform>.zip`, `.tar.gz` on Linux,
`.dmg` on macOS). The version a build compares releases against is the newest
`v*` tag (or `--version X.Y.Z`, or `NDS_VERSION_NAME`); with none, the updater
is off.

On a Mac, `--arch arm64` or `--arch x86_64` builds the runner for the other
kind of Mac (with an SDL3 built for it, `--sdl3-dir`); CI builds both on an
Intel runner. The `.dmg` bundles the MoltenVK at `MOLTENVK_DYLIB` if set,
else Homebrew's, and packaging stops if a bundled library lacks the app's CPU.

If you already cloned without `--recursive`, run
`git submodule update --init --recursive` first.

This sets up a virtual environment, generates the banks from the ROM, builds the
runner and copies it to `DQ9Recompiled[.exe]`. The bank compile is large (about 1 GB
of C), so keep `--jobs` at 6 or below on a small machine. `--help` lists the
other options (`--release`, `--no-online`, `--no-hooks`, ...).

## Credits

* [ndsrecomp](https://github.com/mstan/ndsrecomp)
* [recomp-net](https://github.com/RetroPortingToolKit/recomp-net)
* [melonDS](https://melonds.kuribo64.net/)
* [dqix-decomp](https://github.com/dqix/dqix-decomp)

## License

The source in this repository is available under the MIT License; see
[`LICENSE`](LICENSE).

A built `nds_runner` links GPL-3.0-or-later code from melonDS, so it can only be
distributed under **GPL-3.0-or-later**; see [`LICENSE-GPL`](LICENSE-GPL). If you
distribute a build, ship `LICENSE-GPL` with it and make the corresponding source
available. The submodules carry their own licenses.

The macOS app bundles [MoltenVK](https://github.com/KhronosGroup/MoltenVK),
under the Apache-2.0 License.
