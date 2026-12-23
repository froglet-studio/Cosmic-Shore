#!/usr/bin/env python3
"""
Author the DRAWN FLORA: plants whose form came from a drawn cell (Tools/Build/cell_kit/lineup.py) and was then grown by
the game's own rule. One PhyllotacticFlora prefab each and its four element configs
(_SO_Assets/Lifeforms/<Species> Flora <Element>.asset).

Garrett, 2026-12-23, agreed that 16 of the 24 drawn forms are living plants (Docs/ECOSYSTEM.md 72), the peacock included.
They are not a new kind of plant: they are PhyllotacticFlora with its shoots standing in a fan or a ball
(ShootLayout), grown at a cell's own PlantScale. At PlantScale 1 a species is garden sized, as every other plant is.

Everything else is the alpine tool's (author_alpine_flora_assets.py): donor, element contract, range checks, emission.
Look at a species before writing it: Tools/Build/cell_kit/cell.py look <a cell that plants it>.

Usage:
    python3 Tools/Build/author_drawn_flora_assets.py            # write
    python3 Tools/Build/author_drawn_flora_assets.py --check    # verify the disk, exit 1 on drift
"""

from __future__ import annotations

import argparse
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import author_alpine_flora_assets as alpine  # noqa: E402

REPO = alpine.REPO
sp = alpine.sp

# species -> (one line: which feature of the drawing the parameters carry, parameters)
SPECIES = {
    "Peacock": ("a fan of eyed feathers in one plane: fifteen bare straight stalks side by side, each ending in one "
                "round eye that lies flat in the fan and faces the way the fan faces", sp(
        initialTips=15, maxTips=15, maxDepth=11, maxTotalSpawnedObjects=600, segmentLength=4.2,
        stemScale=(0.3, 0.3, 0.95), leafScale=(0.55, 0.12, 0.9), depthTaper=1.0, prismJitter=0.05,
        tropism=0.0, wander=0.0, spreadDegrees=78, shootLayout=1, rootStandoff=11.0, terminalWhorlInPlane=1,
        whorlLeaves=14, whorlRadius=7.0, leafPitchDegrees=0, whorlAlternateScale=1.0, terminalWhorlScale=1.0,
        leafSize=(2.4, 2.4, 1.0), growPeriod=0.9)),
}


def guid(name):
    return hashlib.md5(f"cosmicshore/drawn-flora/{name}".encode()).hexdigest()


def config_guid(name, element):
    """For the cell generators that quote these configs."""
    return guid(f"{name} Flora {element}.asset")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    clash = set(SPECIES) & set(alpine.SPECIES)
    problems = [f"{n} is also an alpine species" for n in clash] + alpine.validate(SPECIES, guid)
    if problems:
        print("FAIL")
        for p in problems:
            print("  - " + p)
        return 1
    c = alpine.element_contract()
    print(f"drawn flora: {len(SPECIES)} PhyllotacticFlora species, donor RosetteFlora.prefab")
    for name, (_, s) in SPECIES.items():
        b = [int(s["maxTotalSpawnedObjects"] * c[e]["budget"]) for e in ("Time", "Charge", "Mass", "Space")]
        print(f"    {name:<12} depth {s['maxDepth']:>2}  budget(T/C/M/S) {'/'.join(map(str, b))}  "
              f"leaf {alpine.fmt(s['leafSize'])}")
    files = alpine.emit(SPECIES, guid)
    if args.check:
        drift = [p for p, t in files.items() if not os.path.exists(p) or alpine.read(p) != t]
        if drift:
            print("\nFAIL - differs from what this tool authors:")
            for p in drift:
                print("  - " + os.path.relpath(p, REPO))
            return 1
        print(f"\nOK - {len(files)} files match")
        return 0
    for p, t in files.items():
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(t)
    print(f"\nwrote {len(files)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
