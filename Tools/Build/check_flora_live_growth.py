#!/usr/bin/env python3
"""
Grow the DRAWN FLORA (author_drawn_flora_assets.py) with the shipped code, running: the grow clock, the growth pump, the
prism pool, the spatial index, the limbs. Then bite each plant three ways and watch it mend.

Tools/Build/measure_flora_heart_clearance.py reads the PREVIEW, which stops when the shoots do. What a plant does after
that, and after it is grazed, only happens live; this is the check for it (Docs/ECOSYSTEM.md 72). A plant that holds its
form must finish near what the preview drew, rest without changing, and come back to its figure with nothing out of place.

    python3 Tools/Build/check_flora_live_growth.py [species ...] [--elements Time,Space]     # needs .NET 10

Exit 1 when a plant breaks one of those rules. Each plant runs in its own process: the pump and the pools are static.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import author_drawn_flora_assets as D  # noqa: E402

REPO = D.REPO
HARNESS = os.path.join(REPO, "Tools/Build/flora_live_harness")
ELEMENTS = ("Time", "Charge", "Mass", "Space")
SHORT = 0.9          # a mended plant holds at least this much of its figure
STRAY = 0.01         # where two shoots want one site, the other may win it after a bite
SCALE = 4.0          # about what the cells plant them at


def run(job):
    species, element = job
    out = subprocess.run(["dotnet", f"{HARNESS}/bin/Release/net10.0/harness.dll",
                          f"Assets/_SO_Assets/Lifeforms/{species} Flora {element}.asset@{SCALE}"],
                         capture_output=True, text=True, cwd=REPO, timeout=600)
    line = re.search(r"^PLANT (.*)$", out.stdout, re.M)
    if not line:
        return f"{species} {element}", [f"did not run: {(out.stderr or out.stdout)[-300:]}"], ""
    name, _scale, drawn, grown, took, rested, mass, *bites = line.group(1).split("|")
    drawn, grown, rested, mass = int(drawn), int(grown), int(rested), float(mass)
    bad = []
    # The preview refuses a leaf that a bigger neighbour's claim covers. A live claim lapses once the neighbour stands, so the
    # finished plant also holds the leaves that only just fit.
    if not 0.93 * drawn <= grown <= 1.25 * drawn:
        bad.append(f"grew {grown} prisms where its preview draws {drawn}")
    # A prism is filed with its plant twice, and the second filing once stamped the plain leaf size over the prism's own: every
    # plant stood as chips along its lines, at a hundredth of its mass, and no count could see it.
    if not 0.8 <= mass <= 1.3:
        bad.append(f"stands at {mass:.3f} of the mass its preview draws, so its prisms are not the size they were drawn")
    if rested != grown:
        bad.append(f"went from {grown} to {rested} prisms after it had finished")
    for i, b in enumerate(bites, 1):
        left, whole, stray = map(int, re.match(r"(\d+)>(\d+) in -?\d+ s, (\d+) stray", b).groups())
        if left and not SHORT * grown <= whole <= 1.05 * grown:
            bad.append(f"bite {i} left {left}, and it mended to {whole} of {grown}")
        if stray > STRAY * grown:
            bad.append(f"bite {i}: {stray} prisms grew back where the figure has none")
    return name, bad, f"drawn {drawn}, grown {grown} in {took} s, mass x{mass:.2f}, bites " + "; ".join(bites)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("species", nargs="*")
    ap.add_argument("--elements", default=",".join(ELEMENTS))
    args = ap.parse_args()
    build = subprocess.run(["dotnet", "build", HARNESS, "-c", "Release", "-v", "q", "--nologo"], capture_output=True, text=True)
    if build.returncode:
        print("\n".join(sorted({x for x in build.stdout.splitlines() if "error" in x})[:10]) or build.stderr[-500:])
        return 1
    jobs = [(s, e) for s in (args.species or D.SPECIES) for e in args.elements.split(",")]
    failed = 0
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count() or 2) as pool:
        for name, bad, note in pool.map(run, jobs):
            failed += bool(bad)
            print(f"  {'FAIL' if bad else 'ok  '} {name:<26} {note}")
            for b in bad:
                print(f"         {b}")
    print(f"\n{'FAIL' if failed else 'OK'} - {len(jobs) - failed} of {len(jobs)} plants grow, rest and mend as one figure")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
