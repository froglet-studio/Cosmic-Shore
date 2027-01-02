#!/usr/bin/env python3
"""A stack of balanced stones (FigureFlora).

    python3 Tools/Build/keepsake_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT
from wild_figures import ROOM, UP
import world as W

np = W.np
A = W.unit(RIGHT * 0.94 + NEAR * 0.34)
B = W.unit(NEAR * 0.94 - RIGHT * 0.34)


def cairn():
    """Seven water-worn stones balanced one on another, each flat and rounded and set a little off the last, the smallest on top, on a shelf of shingle at the edge of the water."""
    f = Figure()
    low = -112.0
    y = low
    first = True
    for i, (rx, rz, h, dx, dz, tip) in enumerate(((62, 48, 23, 0, 0, 0.03), (47, 40, 18, -7, 3, -0.07), (53, 34, 15, 6, -2, 0.08), (33, 30, 21, -2, 2, -0.05), (39, 26, 12, 5, 0, 0.09), (22, 19, 15, -1, 1, -0.10), (13, 11, 11, 2, 0, 0.12))):
        up = W.unit(UP + A * tip)
        a1 = W.unit(A - UP * tip)
        c = A * dx + B * dz + UP * (y + h)
        rows = max(5, round((h * 1.5 + rx) * 1.25 / 8.8))
        for g in range(rows):
            th = (g + 0.5) / rows * math.pi
            sr = math.sin(th) ** 0.72
            n = max(4, round(TAU * sr * (rx + rz) / 2 / 9.2))
            for k in range(n):
                p = (k + 0.5 * (g % 2)) * TAU / n
                e = 1.0 + 0.06 * math.sin(2 * p + i) + 0.04 * math.sin(3 * p + i * 2)
                pos = a1 * rx * e * sr * math.cos(p) + B * rz * e * sr * math.sin(p) + up * h * math.cos(th)
                nrm = W.unit(a1 * math.sin(th) * math.cos(p) / rx * h * 1.4 + B * math.sin(th) * math.sin(p) / rz * h * 1.4 + up * math.cos(th))
                al = W.unit(np.cross(up + a1 * 0.001, nrm))
                f.plate(c + pos, nrm, al, (8.4, 4.2, 9.0), "stone", root=first)
                first = False
        y += 2 * h + 2.2
    for i in range(170):          # shingle
        a = i * W.GOLDEN
        q = math.sqrt((i + 1.0) / 171)
        s = 8.0 + 2.6 * math.sin(i * 2.7)
        o = A * math.cos(a) * 104.0 * q + B * math.sin(a) * 74.0 * q
        f.plate(o + UP * (low - 4.0 + 2.0 * math.sin(i * 1.9)), W.unit(UP + (A * math.sin(i * 1.3) + B * math.cos(i * 2.2)) * 0.3), W.unit(A * math.cos(a * 2) + B * math.sin(a * 2)), (s, s * 0.55, s * 1.15), "shingle")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "StoneStack": (cairn, "seven water-worn stones balanced one on another, each a little off the last, on a shelf of shingle",
        "Do not be the one who adds an eighth. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
