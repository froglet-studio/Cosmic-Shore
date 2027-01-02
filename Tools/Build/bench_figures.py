#!/usr/bin/env python3
"""The green machine of a leaf, a ramp that winds for ever and the gap between two nerve cells (FigureFlora).

    python3 Tools/Build/bench_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from anatomy_figures import bar
from flora_figure import TAU, Figure
from primer_figures import F, X, Y, ribbon, smooth, spot
from wild_figures import ROOM
import world as W

np = W.np


def green_coins():
    """The green machine inside a leaf's cells, cut open: a long bean with two skins, and in it stacks of flat round coins like a banker's table, joined stack to stack by thin sheets. It turns light into sugar. The crystal floats among the stacks."""
    f = Figure()
    for a, b, wide, n in ((92.0, 52.0, 10.0, 0), (82.0, 42.0, 7.0, 1)):
        line = np.array([(a * math.copysign(abs(math.cos(q)) ** 0.86, math.cos(q)), b * math.copysign(abs(math.sin(q)) ** 0.86, math.sin(q))) for q in np.linspace(0, TAU, 400)])
        ribbon(f, line, (-9.0, 1.0) if n == 0 else (-4.0,), wide, 3.6, "outer skin" if n == 0 else "inner skin", step=8.6)
    up = W.unit(Y * 0.90 + F * 0.42)          # the coins tipped toward you
    e1 = X
    e2 = np.cross(up, e1)
    stacks = [(-58.0, 0.0, 4), (-31.0, 14.0, 4), (-31.0, -19.0, 3), (31.0, 14.0, 4), (31.0, -19.0, 3), (58.0, 0.0, 4), (0.0, 29.0, 2), (0.0, -29.0, 2)]
    r = 11.0
    for k, (u, v, n) in enumerate(stacks):
        c = spot(u, v, -4.0)
        for i in range(n):
            h = (i - (n - 1) / 2) * 6.6
            for q in range(8):
                a = (q + 0.5) * TAU / 8
                o = e1 * math.cos(a) + e2 * math.sin(a)
                f.plate(c + up * h + o * r, o, np.cross(up, o), (4.6, 3.0, TAU * r / 8 * 1.04), "coin", root=(i == n // 2 and q == 2 and k in (1, 2, 3, 4)))
            if i == n - 1:
                f.plate(c + up * (h + 1.4), up, e1, (13.0, 2.4, 13.0), "coin")
    for p, q in ((0, 1), (0, 2), (1, 6), (6, 3), (2, 7), (7, 4), (3, 5), (4, 5)):          # the sheets between them
        a, b = (spot(stacks[i][0], stacks[i][1], -4.0) for i in (p, q))
        d = W.unit(b - a)
        bar(f, a + d * 13.6, b - d * 13.6, 9.0, 2.0, "sheet", step=8.0, face=up)
    return f.finish(13.0, heart=ROOM)


def for_ever_up():
    """A ramp that winds round an open well and never comes to a floor: two ramps in truth, one between the turns of the other, like the thread of a double screw. Every ring of tiles is a true screw line. You can fly down the well past the crystal, or walk the ramp round and round."""
    f = Figure()
    up = W.unit(Y * 0.93 + F * 0.36)
    e1 = X
    e2 = np.cross(up, e1)
    pitch, turns = 88.0, 1.6
    radii = [17.0, 26.4, 35.8, 45.2, 54.6, 64.0]
    for ramp in range(2):
        for j, r in enumerate(radii):
            n = round(TAU * r / 9.4)
            for i in range(round(n * turns)):
                a = TAU * i / n
                h = pitch * (a / TAU - turns / 2)
                a += math.pi * ramp
                o = e1 * math.cos(a) + e2 * math.sin(a)
                d = W.unit(np.cross(up, o) * TAU * r + up * pitch * (1.0 if float(np.cross(up, o) @ (e2 * math.cos(a) - e1 * math.sin(a))) > 0 else -1.0))
                f.plate(o * r + up * h, np.cross(d, o), d, (8.8, 3.0 if j < 5 else 6.0, math.hypot(TAU * r, pitch) / n * 0.95), "ramp" if j < 5 else "kerb", root=(j == 0 and i == round(n * turns) // 2))
    return f.finish(13.0, heart=ROOM)


def small_gap():
    """The gap between two nerve cells, as every biology book draws it: a cord that comes down and swells into a bulb with a flat foot, little round bubbles inside it, one just opening at the foot and spilling its grains into the gap, and below, a dished shore set with cups to catch them. The crystal is in the gap, among the grains."""
    f = Figure()
    for s in (-1, 1):          # the cord, the bulb, the foot
        side = smooth([(s * 13.0, 122.0), (s * 12.0, 96.0), (s * 15.0, 82.0), (s * 46.0, 72.0), (s * 60.0, 48.0), (s * 54.0, 24.0), (s * 38.0, 17.0)], closed=False, passes=3)
        ribbon(f, side, (-9.0, 0.0, 9.0), 8.4, 4.0, "bulb", step=8.4)
        foot = np.array([(s * 34.0, 16.0), (s * 14.0, 16.0)])
        ribbon(f, foot, (-9.0, 0.0, 9.0), 8.4, 4.0, "foot", step=8.0, root=(s > 0))
        shore = smooth([(s * 0.5, -22.0), (s * 24.0, -22.0), (s * 46.0, -17.0), (s * 62.0, -24.0), (s * 74.0, -44.0), (s * 88.0, -52.0)], closed=False, passes=3)
        ribbon(f, shore, (-9.0, 0.0, 9.0), 8.4, 4.0, "shore", step=8.0)
    for s in (-1, 1):          # the bubble that is opening
        ribbon(f, smooth([(s * 13.0, 18.0), (s * 14.0, 26.0), (s * 8.0, 33.0), (s * 1.0, 35.0)], closed=False, passes=2), (0.0,), 8.0, 3.0, "bubble", step=5.6)
    for u, v in ((-34.0, 38.0), (32.0, 36.0), (-20.0, 58.0), (12.0, 56.0), (38.0, 58.0), (-42.0, 60.0), (-3.0, 77.0)):
        for z in (-3.0, 3.0):
            ribbon(f, np.array([(u + 8.4 * math.cos(q), v + 8.4 * math.sin(q)) for q in np.linspace(0, TAU, 60)]), (z,), 5.4, 2.8, "bubble", step=6.4)
        for k in range(3):
            a = k * TAU / 3 + u
            f.plate(spot(u + 3.0 * math.cos(a), v + 3.0 * math.sin(a), 0.0), F, X, (3.2, 3.2, 3.2), "grain")
    for u, v, z in ((-5.0, 24.0, 0.0), (5.0, 23.0, 1.0), (-9.0, 12.0, 4.0), (8.0, 11.0, -4.0), (-19.0, 4.0, 5.0), (17.0, -1.0, 1.0), (-15.0, -7.0, -5.0), (28.0, -5.0, -3.0), (-30.0, -2.0, 0.0), (12.0, -10.0, 5.0)):
        f.plate(spot(u, v, z), W.unit(F + X * 0.3), W.unit(X + Y * 0.4), (4.0, 4.0, 4.0), "grain")
    for u in (-42.0, -25.0, -8.0, 9.0, 26.0, 43.0):          # the cups on the far shore
        base = -20.0 + 3.0 * (abs(u) / 43.0) ** 2
        for e in (-1.0, 1.0):
            f.plate(spot(u + 3.4 * e, base + 6.4, 0.0), X, W.unit(Y + X * 0.45 * e), (8.0, 2.4, 8.0), "cup", root=(e < 0 and u in (-8.0, 9.0)))
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "GreenCoins": (green_coins, "a long bean with two skins, cut open, and stacks of flat round coins inside joined by thin sheets",
        "The only bank that pays in sugar. Each element is its own plant."),
    "ForEverUp": (for_ever_up, "two broad ramps winding round an open well, one between the turns of the other, with no floor anywhere",
        "The view from the top is of more ramp. Each element is its own plant."),
    "SmallGap": (small_gap, "a cord that swells into a flat-footed bulb full of little bubbles, a narrow gap with grains drifting across it, and a shore set with cups",
        "Every thought you have had jumped this. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
