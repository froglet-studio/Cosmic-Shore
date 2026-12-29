"""Find an open place for a cell's "whole" picture and write it into the cell's SHOTS.

    python3 Tools/Build/cell_kit/stand.py <key> [<key> ...]

`look` and `fly.py` stand every camera inside the wall (sky_look.INSIDE), so a walled cell's "whole" shot can open on the
back of one slab, or inside it. This tries 1,500 places at that distance, looking at the core, and keeps the one where the
nearest thing in view is farthest off and nothing touches the camera. Only azimuth and elevation change.
"""
import pathlib
import re
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import cell  # noqa: E402
import sky_look  # noqa: E402
import world as W  # noqa: E402

ELBOW = 55     # nothing nearer than this to the camera on any side


def best(prisms):
    """(azimuth, elevation, distance to the nearest thing in view) of the most open place."""
    top = (-1.0, 0.0, 0.0)
    for x in W.fibonacci(1500):
        if abs(x[1]) > 0.85:                                   # not straight down: the picture would have no upright
            continue
        way = prisms - x * sky_look.INSIDE
        far = np.linalg.norm(way, axis=1)
        view = far[way @ -x > 0.35 * far]
        room = min(view.min() if len(view) else 9e3, 9 * max(0.0, far.min() - ELBOW))
        if room > top[0]:
            top = (room, np.degrees(np.arctan2(x[0], x[2])), np.degrees(np.arcsin(x[1])))
    return top[1], top[2], top[0]


def main(keys):
    bad = 0
    for key in keys:
        built, _ = cell.build(cell.cells([key])[0])
        az, el, room = best(np.array(built.c, float))
        path = pathlib.Path(__file__).parent / "cells" / f"{key}.py"
        text = path.read_text()
        new, n = re.subn(r'("whole": \{"azimuth": )[-\d.]+(, "elevation": )[-\d.]+', lambda g: f"{g[1]}{az:.0f}{g[2]}{el:.0f}", text)
        if n:
            path.write_text(new)
        bad += not n
        print(f"{key}: azimuth {az:.0f}, elevation {el:.0f}, nearest thing {room:.0f} away" + ("" if n else " - NOT WRITTEN, its whole shot has no azimuth"))
    return 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
