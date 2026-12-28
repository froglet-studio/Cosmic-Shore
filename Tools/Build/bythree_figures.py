#!/usr/bin/env python3
"""Lessons on a wall: how plates of the crust meet, and what cut the valley."""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from margin_figures import P, body
from plains_figures import hose
from nursery_figures import lit, shell
from wild_figures import ROOM, UP
import world as W

np = W.np


def at(x, y, z=0.0):
    return RIGHT * float(x) + UP * float(y) + NEAR * float(z)


def rod(f, a, b, w, part):
    n = max(1, round(float(np.linalg.norm(b - a)) / 6.0))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, w, float(np.linalg.norm(d)) * 0.93), part)


def arrow(f, a, b, part="arrow", w=3.4):
    d = W.unit(b - a)
    e = W.unit(np.cross(NEAR, d))
    rod(f, a, b - d * 1.0, w, part)
    for s in (-1.0, 1.0):
        rod(f, b + d * 2.0 + e * s * 1.4, b - d * 6.0 + e * s * 9.0, w * 0.92, part)


def apart_together_past():
    """The three things two plates of the Earth's crust can do where they meet, one over another: above, they come together and one dives under the other, which buckles into mountains, in the middle, they draw apart and melted rock wells up between, below, they slide past each other, one this way and one that."""
    f = Figure()

    def slab(x0, x1, y, z0, z1, part, dip=None, lift=None):
        """A plate two beds thick: top, front and the end that shows."""
        nx, nz = max(2, round((x1 - x0) / 8.4)), max(2, round((z1 - z0) / 9.0))
        for i in range(nx):
            x = x0 + (x1 - x0) * (i + 0.5) / nx
            g = (dip or lift or (lambda v: 0.0))
            y0 = y + g(x)
            t = W.unit(at(1.0, (g(x + 0.5) - g(x - 0.5))))
            n = W.unit(np.cross(NEAR, t)); n = n if float(n @ UP) > 0.0 else -n
            L = (x1 - x0) / nx * 0.93 / max(0.5, float(t @ RIGHT))
            for k in range(nz):
                f.plate(at(x, y0, z0 + (z1 - z0) * (k + 0.5) / nz), n, t, ((z1 - z0) / nz * 0.93, 3.0, L), part)
            for j in range(2):
                f.plate(at(x, y0, z1 - 2.0) - n * (6.4 + 8.2 * j), NEAR, t, (7.4, 3.0, L), part)
    Z0, Z1 = -22.0, 22.0
    # together
    Y = 72.0
    slab(-88.0, 24.0, Y, Z0, Z1, "diving", dip=lambda x: -0.012 * max(0.0, x + 34.0) ** 2)
    slab(-8.0, 88.0, Y + 5.0, Z0, Z1, "riding", lift=lambda x: 23.0 * math.exp(-((x - 26.0) / 17.0) ** 2))
    arrow(f, at(-84.0, Y + 20.0, 20.0), at(-48.0, Y + 20.0, 20.0))
    arrow(f, at(94.0, Y + 27.0, 20.0), at(62.0, Y + 27.0, 20.0))
    # apart
    Y = 6.0
    slab(-88.0, -17.0, Y, Z0, Z1, "parting")
    slab(17.0, 88.0, Y, Z0, Z1, "parting")
    arrow(f, at(-40.0, Y + 18.0, 20.0), at(-78.0, Y + 18.0, 20.0))
    arrow(f, at(40.0, Y + 18.0, 20.0), at(78.0, Y + 18.0, 20.0))
    body(f, [at(0.0, Y - 46.0), at(0.0, Y - 40.0), at(0.0, Y - 28.0), at(0.0, Y - 16.0), at(0.0, Y - 5.0)], [13.0, 17.0, 11.0, 7.0, 12.5], [13.0, 17.0, 13.0, 12.0, 17.0], 7, 14, "melt", thick=3.0)
    for x, a in ((-7.0, 2.1), (0.0, 1.57), (7.0, 1.0)):          # and spills over
        for b in range(2):
            f.plate(at(x * (1.0 + 0.5 * b), Y + 6.0 + 7.6 * b, 4.0), NEAR, at(math.cos(a), math.sin(a)), (4.4, 4.0, 6.0), "melt")
    # past
    Y = -76.0
    slab(-88.0, 62.0, Y, -23.0, -1.6, "sliding")
    slab(-62.0, 88.0, Y, 1.6, 23.0, "sliding")
    arrow(f, at(28.0, Y + 20.0, -2.0), at(-42.0, Y + 20.0, -2.0))
    arrow(f, at(-28.0, Y - 31.0, 20.0), at(42.0, Y - 31.0, 20.0))
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def river_or_ice():
    """Two valleys side by side, each a block of land cut across: left, the one a river cut, a sharp notch with steep even sides and the water in the bottom, right, the one ice cut, a wide trough with a flat floor and walls like cliffs, a lake lying in it and a waterfall off a shelf."""
    f = Figure()

    def land(ox, high, part):
        S = 7.2
        for i in range(12):
            x = (i - 5.5) * S
            for k in range(7):
                z = (k - 3.0) * S
                h = high(x, z)
                gx, gz = high(x + 0.5, z) - high(x - 0.5, z), high(x, z + 0.5) - high(x, z - 0.5)
                n = W.unit(at(-gx, 1.0, -gz))
                t = W.unit(at(1.0, gx))
                m = max(1, round(math.hypot(1.0, gx) / 1.35))
                for j in range(m):
                    q = (j + 0.5) / m - 0.5
                    f.plate(at(ox + x, h, z) + at(q * S, gx * q * S), n, t, (S * 0.93, 2.8, S * math.hypot(1.0, gx) / m * 0.93), part)
            h, z = high(x, 3.4 * S), 3.4 * S                      # the cut face, bed on bed
            y = -52.0
            while y < h - 4.0:                                    # the top one cut to fit
                b = min(6.2, h - 1.5 - y + 3.1)
                f.plate(at(ox + x, y - 3.1 + b / 2.0, z), NEAR, RIGHT, (b, 3.0, S * 0.93), "bed")
                y += 7.0

    def notch(x, z):
        w = 5.0 * math.sin(z / 11.0)
        return min(40.0 + 2.0 * math.sin(0.2 * z + 0.15 * x), -30.0 + 2.05 * abs(x - w))

    def trough(x, z):
        a = abs(x)
        return -30.0 if a < 21.0 else -30.0 + 70.0 * min(1.0, ((a - 21.0) / 15.0)) ** 1.6 + 2.0 * math.sin(0.2 * z + 0.2 * x) * (a > 36.0)
    land(-52.0, notch, "notch")
    land(52.0, trough, "trough")
    for k in range(9):                                           # the river, and where it leaves the block
        z = -21.0 + 5.8 * k
        f.plate(at(-52.0 + 5.0 * math.sin(z / 11.0), -24.0, z), UP, NEAR, (8.0, 2.4, 5.2), "water")
    for i in range(5):
        for k in range(5):
            if math.hypot((i - 2) / 2.4, (k - 2) / 2.5) < 1.05:
                f.plate(at(52.0 + (i - 2) * 6.8, -24.6, (k - 2) * 7.4 - 2.0), UP, RIGHT, (6.8, 2.2, 6.2), "water")
    for s in (-1.0, 1.0):                                        # firs on the rims
        for x, z in ((38.0, -14.0), (38.0, 8.0)):
            for ox in (-52.0, 52.0):
                for j in range(3):
                    f.plate(at(ox + s * x, 48.0 + 6.4 * j, z), UP, RIGHT, (8.6 - 2.4 * j, 5.0, 8.6 - 2.4 * j), "fir")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ApartTogetherPast": (apart_together_past, "The three ways the plates of the crust meet: one diving under another, two drawing apart, two sliding past", "Everything on the map got there by one of these. Each element is its own plant."),
    "RiverOrIce": (river_or_ice, "Two valleys cut across: a river's sharp notch and a glacier's wide flat-bottomed trough", "Water saws. Ice scoops. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
