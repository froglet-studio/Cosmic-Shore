#!/usr/bin/env python3
"""Find the clearest places to photograph a thing in a cell from.

    python3 Tools/Build/cell_kit/views.py <key> <LIST> [height back aim]

LIST names a list of directions in the cell's own file, such as DUCKS. For each entry and 24 bearings, the camera stands `back` to the
side at `height` from the middle and looks at `aim` above the thing. The answer counts the prisms standing in the way, fewest first.
"""
import argparse
import math

import numpy as np

import cell
import things
import world as W

OWN = 190.0                                                    # prisms this near the target are the thing itself


def blocked(P, eye, target):
    """How many prisms stand between the camera and its target, in a cone that widens away from the camera."""
    go = target - eye
    far = float(np.linalg.norm(go))
    go = go / far
    along = (P - eye) @ go
    aside = np.linalg.norm(P - eye - along[:, None] * go, axis=1)
    near = np.linalg.norm(P - target, axis=1) < OWN
    return int(((along > -40) & (along < far - 120) & (aside < 60 + 0.55 * np.maximum(along, 0)) & ~near).sum())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("key")
    ap.add_argument("list")
    ap.add_argument("height", type=float, nargs="?", default=700.0)
    ap.add_argument("back", type=float, nargs="?", default=430.0)
    ap.add_argument("aim", type=float, nargs="?", default=620.0)
    a = ap.parse_args()
    module = cell.cells([a.key])[0]
    world, _ = cell.build(module)
    P = world.arrays()[0]
    found = []
    for i, d in enumerate(getattr(module, a.list)):
        d = W.unit(np.asarray(d, float))
        for f in np.arange(24) * math.tau / 24:
            found.append((blocked(P, d * a.height + things.line(d, f) * a.back, d * a.aim), i, round(float(f), 2)))
    for count, i, f in sorted(found)[:12]:
        print(f"  {count:4d} in the way   {a.list}[{i}] from {f:.2f}")


if __name__ == "__main__":
    main()
