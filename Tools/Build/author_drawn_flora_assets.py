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

# leafPitchDegrees: positive leans a whorl back toward the root (a skirt), negative opens it outward (a cup).
# species -> (one line: which feature of the drawing the parameters carry, parameters)
SPECIES = {
    "Peacock": ("a fan of eyed feathers in one plane: fifteen bare straight stalks side by side, each ending in one "
                "round eye that lies flat in the fan and faces the way the fan faces", sp(
        initialTips=15, maxTips=15, maxDepth=11, maxTotalSpawnedObjects=600, segmentLength=4.2,
        stemScale=(0.3, 0.3, 0.95), leafScale=(0.55, 0.12, 0.9), depthTaper=1.0, prismJitter=0.05,
        tropism=0.0, wander=0.0, spreadDegrees=78, shootLayout=1, rootStandoff=11.0, terminalWhorlInPlane=1,
        whorlLeaves=14, whorlRadius=7.0, leafPitchDegrees=0, whorlAlternateScale=1.0, terminalWhorlScale=1.0,
        leafSize=(2.4, 2.4, 1.0), growPeriod=0.9)),
    "Thistledown": ("a ball of seeds on hair-fine stalks: forty-four shoots spread evenly over a whole sphere, each "
                    "ending in a cup of seven bristles that opens outward", sp(
        initialTips=44, maxTips=44, maxDepth=6, maxTotalSpawnedObjects=960, segmentLength=4.0,
        stemScale=(0.2, 0.2, 0.95), leafScale=(0.35, 0.25, 1.0), depthTaper=1.0, prismJitter=0.05,
        tropism=0.0, wander=0.0, spreadDegrees=0, shootLayout=2, rootStandoff=7.0,
        whorlLeaves=7, whorlRadius=5.0, leafPitchDegrees=-48, whorlAlternateScale=1.0, terminalWhorlScale=1.0,
        leafSize=(2.0, 2.0, 1.0), growPeriod=0.6)),
    "Anemone": ("a crown of tentacles round an open mouth: thirty thick shoots leaning out all round, each curling back "
                "up and ending in a small open star", sp(
        initialTips=30, maxTips=30, maxDepth=9, maxTotalSpawnedObjects=640, segmentLength=4.0,
        stemScale=(0.42, 0.42, 0.92), leafScale=(0.5, 0.5, 0.62), depthTaper=0.97, prismJitter=0.05,
        tropism=0.35, wander=0.0, spreadDegrees=62, shootLayout=3, rootStandoff=9.0, whorlLeaves=4, whorlRadius=5.6, leafPitchDegrees=-50,
        whorlAlternateScale=1.0, terminalWhorlScale=1.0, leafSize=(3.0, 3.0, 1.0), growPeriod=0.8)),
    "Quill": ("one feather: a bare quill, then a vane of paired barbs that swells and closes to a point, the whole "
              "feather bowing back at its tip", sp(
        initialTips=1, maxTips=1, maxDepth=36, maxTotalSpawnedObjects=400, segmentLength=3.6, segmentTaper=0.995,
        stemScale=(0.55, 0.55, 0.98), leafScale=(0.2, 1.15, 0.96), depthTaper=0.985, prismJitter=0.04,
        tropism=0.0, wander=0.0, spreadDegrees=0, curlDegrees=5.0, leafArrangement=1, whorlBelly=1.0,
        whorlStartDepth=5, whorlEvery=1, whorlLeaves=6, whorlRadius=6.4, leafPitchDegrees=-38, whorlAlternateScale=0.88,
        leafSize=(2.6, 2.6, 1.0), growPeriod=0.6)),
    "Fiddlehead": ("a young fern: one thick stem that leaves the ground straight and winds up into a crozier, with pairs "
                   "of small leaves standing out either side of the coil", sp(
        initialTips=1, maxTips=1, maxDepth=38, maxTotalSpawnedObjects=300, segmentLength=4.4, segmentTaper=0.988,
        stemScale=(0.9, 0.6, 0.96), leafScale=(0.5, 0.3, 0.95), depthTaper=0.978, prismJitter=0.04,
        tropism=0.0, wander=0.0, spreadDegrees=0, curlDegrees=44.0, leafArrangement=1, whorlBelly=0.8,
        whorlStartDepth=7, whorlEvery=1, whorlLeaves=4, whorlRadius=6.8, leafPitchDegrees=-24, whorlAlternateScale=0.6,
        leafSize=(3.4, 3.4, 1.0), growPeriod=0.7)),
    "Snowflake": ("a six-armed crystal, flat: every arm carries the same side branches at sixty degrees, longest near its "
                  "middle", sp(
        initialTips=6, maxTips=6, maxDepth=11, maxTotalSpawnedObjects=420, segmentLength=4.0,
        stemScale=(0.7, 0.4, 0.98), leafScale=(0.35, 0.55, 0.96), depthTaper=0.97, prismJitter=0.0,
        tropism=0.0, wander=0.0, spreadDegrees=150, shootLayout=1, rootStandoff=5.0, leafArrangement=2, whorlBelly=0.9,
        whorlStartDepth=2, whorlEvery=2, whorlLeaves=4, whorlRadius=7.2, leafPitchDegrees=-30, whorlAlternateScale=0.75,
        leafSize=(2.6, 2.6, 1.0), growPeriod=0.8)),
    "Lotus": ("a lotus flower: sixteen broad petals spread over a bowl, each one shoot with pairs of flat leaves for its "
              "blade, the outer ones lying open and the inner ones standing", sp(
        initialTips=16, maxTips=16, maxDepth=9, maxTotalSpawnedObjects=720, segmentLength=3.4,
        stemScale=(0.35, 0.25, 0.96), leafScale=(0.16, 1.15, 1.0), depthTaper=1.0, prismJitter=0.02,
        tropism=0.0, wander=0.0, spreadDegrees=74, shootLayout=3, rootStandoff=6.0, curlDegrees=-14, leafArrangement=1,
        whorlBelly=0.88, whorlStartDepth=1, whorlEvery=1, whorlLeaves=2, whorlRadius=6.4, leafPitchDegrees=-12,
        whorlAlternateScale=1.0, leafSize=(3.0, 3.0, 1.0), growPeriod=0.7)),
    "Conifer": ("a closed pine cone: sixty broad scales set at the golden angle on a body twice as long as it is wide, so "
                "they line up in spirals both ways, each lapping the one above and all turning up to a point", sp(
        initialTips=60, maxTips=60, maxDepth=3, maxTotalSpawnedObjects=960, segmentLength=3.6,
        stemScale=(0.45, 0.25, 0.98), leafScale=(0.22, 1.15, 1.0), depthTaper=1.0, prismJitter=0.02,
        tropism=1.0, wander=0.0, spreadDegrees=165, shootLayout=3, rootStandoff=7.0, layoutStretch=2.2, curlDegrees=-20,
        leafArrangement=1, whorlBelly=0.5, whorlStartDepth=1, whorlEvery=1, whorlLeaves=2, whorlRadius=5.2, whorlFlare=0.0,
        leafPitchDegrees=0, whorlAlternateScale=1.0, leafSize=(3.2, 3.2, 1.0), growPeriod=0.6)),
    "Radiolarian": ("a glass globe inside a glass globe: forty needles run straight out from the crystal, and each opens "
                    "a flat star of struts where it passes through either shell", sp(
        initialTips=40, maxTips=40, maxDepth=8, maxTotalSpawnedObjects=1230, segmentLength=3.6,
        stemScale=(0.25, 0.25, 0.95), leafScale=(0.3, 0.3, 1.0), depthTaper=0.98, prismJitter=0.0,
        tropism=0.0, wander=0.0, spreadDegrees=0, shootLayout=2, rootStandoff=8.0, whorlStartDepth=1, whorlEvery=4,
        whorlLeaves=5, whorlRadius=3.0, whorlFlare=2.2, leafPitchDegrees=0, whorlAlternateScale=1.0, terminalWhorlScale=0.0,
        leafSize=(2.6, 2.6, 1.0), growPeriod=0.6)),
    "Diatom": ("a round glass shell, flat: eighteen spokes in one plane, tied by rings that widen from the open hub to the "
               "rim", sp(
        initialTips=18, maxTips=18, maxDepth=8, maxTotalSpawnedObjects=760, segmentLength=2.7,
        stemScale=(0.22, 0.4, 0.98), leafScale=(0.45, 0.5, 0.98), depthTaper=1.0, prismJitter=0.0,
        tropism=0.0, wander=0.0, spreadDegrees=170, shootLayout=1, rootStandoff=6.0, leafArrangement=2,
        whorlStartDepth=1, whorlEvery=1, whorlLeaves=2, whorlRadius=1.2, whorlFlare=2.7, leafPitchDegrees=0,
        whorlAlternateScale=1.0, leafSize=(2.6, 2.6, 1.0), growPeriod=0.6)),
    "Navicula": ("a glass boat: one straight keel with ribs square to it either side, longest before the middle and "
                 "closing to a point at both ends", sp(
        initialTips=1, maxTips=1, maxDepth=24, maxTotalSpawnedObjects=220, segmentLength=2.7, segmentTaper=1.0,
        stemScale=(0.5, 0.9, 0.98), leafScale=(0.5, 0.45, 0.97), depthTaper=1.0, prismJitter=0.0,
        tropism=0.0, wander=0.0, spreadDegrees=0, leafArrangement=1, whorlBelly=1.0, whorlStartDepth=1, whorlEvery=1,
        whorlLeaves=4, whorlRadius=5.2, whorlFlare=0.0, leafPitchDegrees=8, whorlAlternateScale=0.8,
        leafSize=(2.6, 2.6, 1.0), growPeriod=0.6)),
    "Frogspawn": ("a clear egg: thirty-four short shoots stand on a hollow ball round the crystal, each opening one flat "
                  "five-pointed star, so the shell is mostly windows", sp(
        initialTips=34, maxTips=34, maxDepth=1, maxTotalSpawnedObjects=400, segmentLength=2.6,
        stemScale=(0.5, 0.5, 0.6), leafScale=(0.9, 0.22, 0.9), depthTaper=1.0, prismJitter=0.03,
        tropism=0.0, wander=0.0, spreadDegrees=0, shootLayout=2, rootStandoff=10.0, whorlStartDepth=99, whorlEvery=1,
        whorlLeaves=5, whorlRadius=4.0, whorlFlare=0.0, leafPitchDegrees=8, whorlAlternateScale=1.0,
        terminalWhorlScale=1.0, leafSize=(2.4, 2.4, 1.0), growPeriod=0.6)),
}


# Each of these is one figure, so each stops when it is finished and only grows back what was eaten.
for _line, _s in SPECIES.values():
    _s["holdsForm"] = 1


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
