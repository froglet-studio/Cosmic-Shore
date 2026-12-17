#!/usr/bin/env python3
"""
Author the LAB FLORA Garrett approved out of the NCA ecology lab's triage (2026-12-13): one PhyllotacticFlora
prefab each and its four canonical element configs (_SO_Assets/Lifeforms/<Species> Flora <Element>.asset).

WHERE THEY CAME FROM: the triage page of lab results that had not become game content
(https://claude.ai/artifact/CB5PwFcB5bTaCVi3iTiS8x). Garrett approved two flora there:
  - Giant Kelp, from the reef lab (Tools/Build/flora_kit/reef_nca_lab, reef_species.py "giant_kelp", PR 2609)
  - Veil Lantern, from the glowing fungi lab (Tools/Build/nca_fungi_lab, fungi_targets.py "veil_lantern", PR 2603)
Both were trained as 3D Growing NCAs on CPU at 16-20 cubed; those weights do not load in the game's NcaVoxelCore
(different perception and width), so, exactly as the alpine twelve did (author_alpine_flora_assets.py), the GAME
versions are ports of the same SHAPES into the phyllotactic growth rule, which needs no new code: a species of that
family is its prefab's parameters (/flora 1). Each row says which feature of the voxel target its parameters carry.

EVERYTHING ELSE IS THE ALPINE TOOL'S: the donor (RosetteFlora.prefab), the element contract read off the Rosette's
four configs, the range and 10 u prism-ceiling checks and the emission all come from author_alpine_flora_assets.py,
called with this table and this tool's own guid namespace, so the two families cannot drift apart.

Usage:
    python3 Tools/Build/author_lab_flora_assets.py            # write
    python3 Tools/Build/author_lab_flora_assets.py --check    # verify the disk, exit 1 on drift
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

# species -> (one line: which feature of the voxel target the parameters carry, parameters)
SPECIES = {
    "GiantKelp": ("a tall swaying stipe with alternating golden blades: one thin upright stalk ten nodes high that "
                  "wanders a little (the sway), one broad flat blade at every node turned almost half a turn from "
                  "the last so the blades alternate sides, held nearly flat", sp(
        initialTips=1, maxTips=1, maxDepth=10, maxTotalSpawnedObjects=40, segmentLength=2.6,
        stemScale=(0.22, 0.22, 0.95), leafScale=(1.1, 0.12, 1.2), depthTaper=0.99, prismJitter=0.12,
        tropism=0.9, wander=0.12, spreadDegrees=0, spiralTwist=40, whorlStartDepth=2, whorlEvery=1,
        whorlLeaves=1, whorlRadius=4.5, whorlFlare=0.3, leafPitchDegrees=-12, whorlAlternateScale=1.0,
        terminalWhorlScale=1.0, leafSize=(3.2, 3.2, 1.0), growPeriod=1.2)),
    "VeilLantern": ("a small cap with a lace skirt hanging below it: a short upright stalk whose top three nodes each "
                    "hang a ring of ten thin strands pitched steeply down, every other strand half length, so the "
                    "upper ring reads as the cap and the widening lower rings as the veil", sp(
        initialTips=1, maxTips=1, maxDepth=4, maxTotalSpawnedObjects=50, segmentLength=3.5,
        stemScale=(0.35, 0.35, 0.95), leafScale=(0.35, 0.12, 1.0), prismJitter=0.1, tropism=1.0, wander=0.02,
        spreadDegrees=0, whorlStartDepth=2, whorlEvery=1, whorlLeaves=10, whorlRadius=5.0, whorlFlare=0.4,
        leafPitchDegrees=45, whorlAlternateScale=0.5, terminalWhorlScale=1.0, leafSize=(2.6, 2.6, 1.0),
        growPeriod=1.3)),
}


def guid(name):
    return hashlib.md5(f"cosmicshore/lab-flora/{name}".encode()).hexdigest()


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
    print(f"lab flora: {len(SPECIES)} PhyllotacticFlora species, donor RosetteFlora.prefab")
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
