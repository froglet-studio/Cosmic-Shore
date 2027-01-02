#!/usr/bin/env python3
"""The rain going round, and the reader of the tape (FigureFlora).

    python3 Tools/Build/cycle_figures.py [Species ...] [--elements]    # draw them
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


def cloud(f, balls, part):
    for j, (c, s) in enumerate(balls):
        rest = [(c2, s2) for k, (c2, s2) in enumerate(balls) if k != j]
        globe(f, c, s, part, Y, skip=lambda d, c=c, s=s, rest=rest: any(float(np.linalg.norm(c + d * s - c2)) < s2 * 0.95 for c2, s2 in rest))


def arrow(f, line, part, root=False):
    run = smooth(line, closed=False, passes=3)
    ribbon(f, run, (0.0,), 7.0, 5.0, part, step=9.4, root=root)
    d = W.unit(X * float(run[-1][0] - run[-4][0]) + Y * float(run[-1][1] - run[-4][1]))
    n = np.cross(d, F)
    tip = spot(run[-1][0], run[-1][1], 0.0) + d * 3.0
    for e in (-1.0, 1.0):
        bar(f, tip, tip - d * 11.0 + n * e * 11.0, 6.0, 5.0, part, step=9.0)


def round_again():
    """All the water there is, going round: the sun lifts it off the sea, it gathers in a cloud, the cloud is blown over the land and rains on the mountain, and a river brings it down to the sea to be lifted again. The crystal is in the middle, with the whole round going on about it."""
    f = Figure()
    low = -62.0
    for u in np.arange(-110.0, 111.0, 11.0):          # the land and the sea
        for v in np.arange(-33.0, 34.0, 11.0):
            sea = u > 8.0
            y = low - 6.0 + (2.6 * math.sin(u / 7.0 + v / 9.0) if sea else 6.0)
            f.plate(spot(u, y, v), Y, X, (10.4, 3.4, 10.4), "sea" if sea else "land")
            if abs(v) > 32.0 or abs(u) > 109.0:
                f.plate(spot(u, y - 9.0, v), F if abs(v) > 32.0 else X, Y, (10.4, 3.4, 10.4), "land")
    turned(f, [(9.6 * k, 37.0 - 6.0 * k + 0.12 * k * k) for k in range(7)], Y, spot(-74.0, low + 0.6, -4.0), "mountain", tile=9.6)
    river = [(-58.0, -32.0), (-46.0, -46.0), (-30.0, -57.0), (-12.0, -57.6), (6.0, -60.0)]
    ribbon(f, smooth(river, closed=False, passes=2), (26.0, 33.0), 7.0, 3.4, "river", step=8.4)
    cloud(f, [(spot(-92.0, 62.0, 0.0), 17.0), (spot(-68.0, 72.0, 0.0), 23.0), (spot(-40.0, 63.0, 0.0), 18.0)], "cloud")
    for k, u in enumerate((-100.0, -86.0, -72.0, -58.0, -44.0, -32.0)):          # rain
        for j in range(4 if abs(u + 74.0) > 15.0 else 3):
            f.plate(spot(u - 4.0 * j, 41.0 - 11.0 * j - 5.0 * (k % 2), 0.0), F, W.unit(Y + X * 0.3), (3.4, 3.4, 9.0), "rain")
    globe(f, spot(92.0, 74.0, 0.0), 16.0, "sun", Y)
    for k in range(10):
        a = (k + 0.5) * TAU / 10
        d = X * math.cos(a) + Y * math.sin(a)
        f.plate(spot(92.0, 74.0, 0.0) + d * 25.0, F, d, (4.6, 4.0, 11.0), "sun")
    for j in range(10):          # its light on the water
        f.plate(spot(93.0 + 1.6 * j, 39.0 - 11.4 * j, 0.0), F, W.unit(Y - X * 0.14), (4.0, 4.0, 8.0), "light")
    for u, tall in ((30.0, 48.0), (54.0, 88.0), (78.0, 60.0)):          # what is lifted
        arrow(f, [(u, low - 4.0), (u + 5.0, low + tall * 0.4), (u - 4.0, low + tall * 0.72), (u, low + tall)], "lifted")
    arrow(f, [(51.0, 38.0), (35.0, 56.0), (10.0, 66.0), (-17.0, 65.0)], "blown")
    for v in (-15.0, -26.6, -38.2, -49.8):
        f.plate(spot(0.0, v, 0.0), F, Y, (3.4, 3.4, 8.0), "lifted", root=v == -15.0)
    return f.finish(13.0, heart=ROOM)


def reads_the_tape():
    """The machine that every living thing is made by: a tape of letters is drawn through between two round halves, small bent carriers come in one after another, each with the one bead that the next three letters ask for, and the beads are joined into a chain that comes out at the top and will fold itself up into something. The crystal is in the gap, where the reading is done."""
    f = Figure()
    turned(f, [(0.0, 13.0), (0.6, 24.0), (1.2, 35.0), (2.0, 46.0), (9.0, 55.0), (18.0, 59.5), (28.0, 60.0), (37.5, 56.5), (45.5, 50.0), (52.5, 42.0), (58.5, 33.0), (62.5, 23.0), (64.5, 13.0)], Y, Y * 25.0, "large half", tile=9.8)
    turned(f, [(0.0, 13.0), (0.6, 24.0), (1.2, 35.0), (2.0, 44.0), (9.0, 50.0), (17.0, 49.0), (24.0, 42.0), (30.0, 33.0), (34.0, 23.0), (36.0, 13.0)], -Y, Y * -31.0, "small half", tile=9.8)
    for i, u in enumerate(np.arange(-121.0, 122.0, 11.0)):          # the tape and its letters
        dip = 5.0 * math.sin(u / 21.0) if abs(u) > 60.0 else 0.0
        f.plate(spot(u, -24.0 + dip, 0.0), Y, X, (8.0, 3.4, 10.4), "tape")
        f.plate(spot(u, -16.5 + dip, 0.0), X, Y, (6.0, 3.0, 9.0), "letter")
    for u in (-23.0, 23.0):          # the carriers
        bar(f, spot(u, -9.0, 0.0), spot(u, 19.0, 0.0), 7.0, 6.0, "carrier", step=9.0, root=True)
        bar(f, spot(u, 18.0, 0.0), spot(u + 15.0 * (1 if u > 0 else -1), 18.0, 0.0), 7.0, 6.0, "carrier", step=8.0)
    chain = [spot(-30.0 + 6.0 * k, 23.0 + 8.6 * k, 0.0) for k in range(5)] + [Y * y for y in (66.0, 76.0, 86.0, 95.0)] + [spot(4.0, 104.0, 0.0), spot(13.0, 111.0, 0.0), spot(24.0, 113.0, 0.0), spot(35.0, 110.0, 0.0), spot(44.0, 103.0, 0.0), spot(54.0, 98.0, 0.0), spot(65.0, 100.0, 0.0), spot(74.0, 107.0, 0.0), spot(84.0, 112.0, 0.0)]
    for i, c in enumerate(chain):
        if i > 8:
            globe(f, c, 5.4, "bead", Y)
        else:
            f.plate(c, F, Y, (7.0, 7.0, 7.0), "bead")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "RoundAgain": (round_again, "a sea and a mountain on one tray, with a sun, arrows rising, a cloud, rain and a river running back",
        "You have drunk this one before. So has everybody. Each element is its own plant."),
    "ReadsTheTape": (reads_the_tape, "two round halves closed on a long tape of letters, bent carriers in the gap, and a string of beads coming out at the top",
        "Three letters, one bead, and do not lose your place. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
