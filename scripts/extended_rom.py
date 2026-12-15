#!/usr/bin/env python3
"""Make the DQ9 Extended ROM this branch builds from the Europe ROM.

Downloads Extended's own patch for the release config/extended.toml names, at
the commit that published it, checks its SHA-256, applies it to the Europe
ROM and checks the result's SHA-1 against config/extended.toml (the one
scripts/build.py and game.toml expect). CI runs it after fetching the Europe
ROM from the assets repository; it works the same on a player's machine.

usage: extended_rom.py [--base dq9-europe.nds] [--out dq9.nds]
                       [--patch FILE]  (a patch already downloaded)
"""
import argparse
import hashlib
import sys
import tomllib
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CONFIG = REPO / "config" / "extended.toml"
# The Europe ROM Extended's EUR patch applies to (Extended's CHECKSUMS.txt).
EUROPE_SHA1 = "ff761d349709f329c8ac4bd0023fdce21861e8a1"

sys.path.insert(0, str(REPO / ".claude" / "skills" / "dq9-extended" / "scripts"))
import vcdiff  # noqa: E402  (the skill's VCDIFF decoder)


def fail(message):
    sys.exit(f"extended_rom: {message}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base", default=str(REPO / "dq9-europe.nds"),
                    help="the Europe ROM (default: dq9-europe.nds)")
    ap.add_argument("--out", default=str(REPO / "dq9.nds"),
                    help="where to write the Extended ROM (default: dq9.nds)")
    ap.add_argument("--patch", help="Extended's patch, already downloaded")
    args = ap.parse_args()

    with CONFIG.open("rb") as f:
        ext = tomllib.load(f)["extended"]

    base = Path(args.base).read_bytes()
    if hashlib.sha1(base).hexdigest() != EUROPE_SHA1:
        fail(f"{args.base} is not the Europe ROM (SHA-1 {EUROPE_SHA1})")

    if args.patch:
        patch = Path(args.patch).read_bytes()
    else:
        url = (f"https://github.com/{ext['repo']}/raw/"
               f"{ext['patch_commit']}/{ext['patch']}")
        print(f"downloading {url}")
        with urllib.request.urlopen(url, timeout=120) as response:
            patch = response.read()
    if len(patch) != ext["patch_size"] or \
            hashlib.sha256(patch).hexdigest() != ext["patch_sha256"]:
        fail(f"the patch is not {ext['patch']} from Extended {ext['version']} "
             f"(expected {ext['patch_size']} bytes, SHA-256 {ext['patch_sha256']})")

    print(f"applying Extended {ext['version']} to {args.base}")
    rom = vcdiff.decode(base, patch)
    if hashlib.sha1(rom).hexdigest() != ext["rom_sha1"]:
        fail(f"the patched ROM does not have the SHA-1 Extended publishes "
             f"({ext['rom_sha1']})")
    Path(args.out).write_bytes(rom)
    print(f"wrote {args.out} ({len(rom)} bytes, Extended {ext['version']})")


if __name__ == "__main__":
    main()
