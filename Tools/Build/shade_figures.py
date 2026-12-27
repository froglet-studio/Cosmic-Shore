#!/usr/bin/env python3
"""How the day is put out, where dinner goes and the place where a leg bends (FigureFlora).

    python3 Tools/Build/shade_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from anatomy_figures import bar
from flora_figure import TAU, Figure
from orbit_figures import globe
from passing_figures import turned
from primer_figures import F, X, Y, ribbon, smooth, spot
from wild_figures import ROOM
import world as W

np = W.np


def noon_goes_out():
    """How the day is put out: a very large light, a very small moon and a world, all in one line, and the lines of light that graze the moon on both sides and run together to a point which just reaches the ground. Whoever stands on that point has night at noon. The crystal is in the light, between the sun and the moon."""
    f = Figure()
    sun, moon, home = -100.0, 34.0, 102.0
    big, small, mid = 36.0, 9.5, 21.0
    globe(f, X * sun, big, "sun", Y)
    for k in range(12):          # its rays
        a = (k + 0.5) * TAU / 12
        if abs(math.sin(a)) < 0.45 and math.cos(a) > 0:
            continue
        d = X * math.cos(a) + Y * math.sin(a)
        f.plate(X * sun + d * (big + 11.0), F, d, (5.0, 4.0, 13.0), "sun")
    globe(f, X * moon, small, "moon", Y)
    globe(f, X * home, mid, "world", Y)
    for s in (-1.0, 1.0):
        up = lambda x: s * (big + (small - big) * (x - sun) / (moon - sun))          # grazes the moon and comes to a point
        bar(f, spot(sun + 8.0, up(sun + 8.0), 0.0), spot(-6.0, up(-6.0), 0.0), 4.6, 4.0, "light", step=10.0)
        bar(f, spot(-5.0, up(-5.0), 0.0), spot(home - mid + 1.0, up(home - mid + 1.0), 0.0), 4.6, 4.0, "light", step=10.0, root=True)
        out = lambda x: s * (small + (big + small) / (moon - sun) * (x - moon))          # the half shade
        bar(f, spot(moon + 3.0, out(moon + 3.0), 0.0), spot(home + 10.0, out(home + 10.0), 0.0), 4.0, 4.0, "half shade", step=10.0)
    lean = W.unit(Y * 0.30 + F * 0.95)
    side = W.unit(np.cross(lean, X))
    r = home - moon
    for i in range(1, 9):          # the way the moon goes
        for s in (-1.0, 1.0):
            a = math.pi + s * (i + 0.35) * 9.8 / r
            f.plate(X * home + (X * math.cos(a) + side * math.sin(a)) * r, lean, X * -math.sin(a) + side * math.cos(a), (3.6, 3.6, 7.0), "way")
    return f.finish(13.0, heart=ROOM)


def where_dinner_goes():
    """A stomach cut open from the front: the pipe that comes down from the throat, the dome that holds the air, the great bag with its lining gathered in long folds, and the narrow gate at the bottom that opens a little at a time into the bend of the gut. The crystal is in the bag, where dinner would be."""
    f = Figure()
    c = np.array([27.0, 14.0])
    short = [(-17.0, 124.0), (-16.0, 96.0), (-14.0, 72.0), (-6.0, 50.0), (-5.0, 22.0), (-14.0, -4.0), (-34.0, -17.0), (-56.0, -16.0), (-72.0, -10.0), (-92.0, -16.0), (-102.0, -36.0), (-102.0, -62.0), (-98.0, -92.0)]
    long = [(2.0, 124.0), (2.0, 98.0), (5.0, 82.0), (16.0, 94.0), (36.0, 101.0), (58.0, 91.0), (70.0, 64.0), (69.0, 24.0), (58.0, -18.0), (32.0, -50.0), (-4.0, -64.0), (-36.0, -54.0), (-56.0, -36.0), (-70.0, -34.0), (-79.0, -44.0), (-80.0, -66.0), (-76.0, -92.0)]
    walls = [smooth([np.array(q) - c for q in w], closed=False, passes=3) for w in (short, long)]
    for w in walls:
        ribbon(f, w, (-9.0, 0.0, 9.0), 8.4, 5.0, "wall", step=9.0)
    keep = lambda w, lo, hi: np.array([q for i, q in enumerate(w) if lo <= i / len(w) <= hi])
    for j, (deep, lo, hi) in enumerate(((11.0, 0.24, 0.74), (22.0, 0.30, 0.72))):          # the folds
        line = keep(walls[1], lo, hi)
        run = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        d = np.gradient(line, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None]
        inward = np.stack([d[:, 1], -d[:, 0]], axis=1)
        wave = line + inward * (deep + 3.4 * np.sin(run / 7.5 + j * 1.6))[:, None]
        ribbon(f, wave, (-5.0,), 5.4, 5.0, "fold", step=7.8, root=j == 1)
    return f.finish(13.0, heart=ROOM)


def bend_here():
    """A knee seen from the side and half bent: the long bone of the thigh coming down to its two smooth round knuckles, the flat-topped shin they roll on, the thin bone beside it, and in front the small loose kneecap on the strap that pulls the leg straight. The crystal is in the joint, where all four would meet."""
    f = Figure()
    hip = W.unit(X * -0.62 + Y * 0.78)
    turned(f, [(0.0, 21.0), (9.0, 21.0), (18.0, 17.0), (28.0, 13.0), (39.0, 11.0), (50.0, 10.0), (61.0, 10.0), (72.0, 10.0), (83.0, 10.5), (94.0, 12.0), (104.0, 15.0)], hip, spot(-22.0, 28.0, 0.0) + hip * 6.0, "thigh", tile=8.8)
    for z in (-13.0, 13.0):          # the knuckles
        globe(f, spot(-17.0, 25.0, z), 15.5, "thigh", X)
    foot = W.unit(X * -0.10 - Y)
    turned(f, [(0.0, 4.0), (0.6, 14.0), (1.2, 25.0), (9.0, 26.0), (18.0, 20.0), (28.0, 14.0), (39.0, 11.5), (50.0, 10.0), (61.0, 9.5), (72.0, 9.5), (83.0, 11.0), (92.0, 14.0), (99.0, 14.0)], foot, spot(-2.0, -20.0, 0.0), "shin", tile=8.8, root=1)
    turned(f, [(0.0, 7.0), (9.0, 7.0), (18.0, 4.6), (29.0, 4.4), (40.0, 4.4), (51.0, 4.4), (62.0, 4.4), (73.0, 5.0), (82.0, 7.0), (90.0, 7.0)], foot, spot(-27.0, -36.0, 14.0), "thin bone", tile=8.8)
    globe(f, spot(27.0, 17.0, 0.0), 11.0, "kneecap", W.unit(X * 0.5 + Y))
    strap = smooth([(-42.0, 82.0), (-20.0, 62.0), (8.0, 44.0), (24.0, 32.0)], closed=False, passes=3)
    low = smooth([(34.0, 6.0), (33.0, -12.0), (27.0, -34.0), (17.0, -50.0)], closed=False, passes=3)
    for run in (strap, low):
        ribbon(f, run, (-4.5, 4.5), 8.4, 3.0, "strap", step=9.0)
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "NoonGoesOut": (noon_goes_out, "a great ball with rays, a small ball and a middling ball in one line, with straight lines grazing the small one and closing to a point on the last",
        "Something small stood in exactly the right place. Each element is its own plant."),
    "WhereDinnerGoes": (where_dinner_goes, "a bent bag with thick walls hanging from a pipe, wavy folds along the inside, and a narrow gate into a curling tube",
        "Nobody thanks it. It speaks up about once a day. Each element is its own plant."),
    "BendHere": (bend_here, "a long bone ending in two round knuckles, a flat-topped one below with a thin one beside it, and a small round one in front held by a strap",
        "It was only ever meant to go one way. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
