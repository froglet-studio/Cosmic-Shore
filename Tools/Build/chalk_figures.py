#!/usr/bin/env python3
"""Three squares on a triangle and a brain (FigureFlora).

    python3 Tools/Build/chalk_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from primer_figures import F, X, Y, spot
from small_figures import cord
from wild_figures import ROOM
import world as W

np = W.np


def three_squares():
    """The oldest proof there is: a triangle with one square corner, and a square standing on each of its sides, tiled three by three, four by four and five by five with tiles all the same size, so that you can count. The crystal is in the triangle."""
    f = Figure()
    t = 17.0
    a, b, c = 3 * t, 4 * t, 5 * t
    hub = np.array([a * b / (a + b + c)] * 2)          # the middle of the triangle's inner circle
    A, B, C = np.array([0.0, 0.0]) - hub, np.array([b, 0.0]) - hub, np.array([0.0, a]) - hub
    first = True
    for p, q, n in ((A, B, 4), (B, C, 5), (C, A, 3)):
        d = (q - p) / np.linalg.norm(q - p)
        o = np.array([d[1], -d[0]])          # away from the triangle
        dx, ox = X * d[0] + Y * d[1], X * o[0] + Y * o[1]
        for i in range(n):
            for j in range(n):
                m = p + d * t * (i + 0.5) + o * (t * (j + 0.5) + 4.0)
                for g in (-1.0, 1.0):          # one tile is four plates, set close
                    for h in (-1.0, 1.0):
                        f.plate(spot(m[0], m[1]) + dx * g * 3.75 + ox * h * 3.75, F, dx, (7.3, 5.0, 7.3), "tile", root=first)
                        first = False
        for i in range(2 * n):          # the side itself, standing proud
            m = p + d * t * (i + 0.5) / 2
            f.plate(spot(m[0], m[1], 1.0), ox, dx, (12.0, 3.4, t * 0.47), "side")
    k = 7.0          # the mark for a square corner
    f.plate(spot(A[0] + k * 1.2, A[1] + k * 0.62 + 2.4), Y, X, (3.0, 3.0, 6.0), "corner")
    f.plate(spot(A[0] + k * 0.62 + 2.4, A[1] + k * 1.2), X, Y, (3.0, 3.0, 6.0), "corner")
    return f.finish(13.0, heart=ROOM)


def thinking():
    """A brain, from the side: a great domed loaf covered in fat folds that wander and never cross, a deep groove slanting across the middle, a small tight-ridged ball tucked under the back and a stem running down. Half of it is open underneath, and the crystal is inside, having the idea."""
    f = Figure()
    ax, up = X, Y

    def shell(a, b):          # b: from the brow (0) to the back (pi); a: round that line, nought at the top, toward you first
        u, v, z = -math.cos(b), math.sin(b) * math.cos(a), math.sin(b) * math.sin(a)
        w = 1.0 + 0.07 * u * u + 0.05 * u
        return ax * 68.0 * u + up * (47.0 * v * w + 5.0) + F * 44.0 * z
    rng = np.random.default_rng(3)
    ks = rng.normal(0, 1, (40, 3)) * np.array([1.0, 1.0, 1.0])
    ks = ks / np.linalg.norm(ks, axis=1)[:, None] * 0.185
    qs = rng.uniform(0, TAU, 40)

    def swell(p):          # the folds: a wandering field, low along its noughts
        return min(1.0, abs(float(np.cos(ks @ p + qs).sum())) / math.sqrt(20.0))
    first = True
    rows = 25
    for j in range(rows):
        b = math.pi * (j + 0.5) / rows
        fine = np.array([shell(a, b) for a in np.linspace(-0.9, math.pi + 0.25, 300)])
        run = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))])
        n = max(2, round(run[-1] / 6.4))
        for i in range(n):
            a = -0.9 + (math.pi + 1.15) * np.interp(run[-1] * (i + 0.5) / n, run, np.linspace(0, 1, 300))
            p = shell(a, b)
            cleft = abs(float(p @ ax) - 2.0 + 0.60 * (float(p @ up) - 8.0)) < 4.4 and float(p @ up) > -4.0          # the deep groove across the middle
            side = abs(float(p @ up) + 13.0 - 0.20 * float(p @ ax)) < 3.6 and float(p @ ax) < 34.0          # and the one along the side
            if cleft or side:
                continue
            du, dv = shell(a + 0.02, b) - shell(a - 0.02, b), shell(a, b + 0.02) - shell(a, b - 0.02)
            nr = W.unit(np.cross(du, dv))
            nr = nr if float(nr @ (p - up * 5.0)) > 0 else -nr
            f.plate(p + nr * (4.0 * swell(p) - 2.0), nr, W.unit(du), (float(np.linalg.norm(dv)) / 0.04 * math.pi / rows * 0.97, 7.0, run[-1] / n * 0.97), "fold", root=first)
            first = False
    c = ax * 43.0 - up * 47.0          # the little brain, in tight level ridges
    for j in range(6):
        h = -14.0 + 5.6 * j
        r = 24.0 * math.sqrt(max(0.1, 1 - (h / 18.5) ** 2))
        cord(f, np.array([c + up * h + (ax * math.cos(a) + F * math.sin(a) * 1.1) * r for a in np.linspace(0, TAU, 300)]), 4.0, 5.0, "little brain", step=8.0, toward=lambda p: up)
    for j in range(8):          # the stem
        p = ax * (11.0 + 1.7 * j) - up * (38.0 + 7.6 * j)
        for k in range(5):
            a = k * TAU / 5
            o = W.unit(ax * math.cos(a) + F * math.sin(a))
            f.plate(p + o * (9.0 - 0.45 * j), o, up, (9.4 - 0.4 * j, 3.2, 7.2), "stem")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "ThreeSquares": (three_squares, "a triangle with one square corner and a tiled square standing on each side, three by three, four by four and five by five",
        "Count them if you like. People have been, for four thousand years. Each element is its own plant."),
    "Thinking": (thinking, "a domed loaf covered in fat wandering folds, a small ridged ball tucked under the back of it and a stem running down",
        "The only thing here that has ever named itself. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
