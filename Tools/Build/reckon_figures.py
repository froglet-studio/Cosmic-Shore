#!/usr/bin/env python3
"""Three shapes that are all rule: a cube made of holes, a ball of sixty corners and a pyramid of pyramids (FigureFlora).

    python3 Tools/Build/reckon_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import itertools
import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT
from wild_figures import ROOM, UP
import world as W

np = W.np


def frame(across, tip):
    """Three square directions, turned a little to one side and tipped a little towards the viewer."""
    a = W.unit(RIGHT * math.cos(across) + NEAR * math.sin(across))
    b = W.unit(UP * math.cos(tip) + W.unit(np.cross(a, UP)) * math.sin(tip))
    if float(np.cross(a, UP) @ NEAR) < 0:
        b = W.unit(UP * math.cos(tip) - W.unit(np.cross(a, UP)) * math.sin(tip))
    return a, b, np.cross(a, b)


def cube_of_holes():
    """A Menger sponge: a cube with a square hole bored through the middle of every face, and round each of those eight smaller ones, so the whole block is a lattice of tunnels. The crystal hangs where the three great tunnels meet."""
    f = Figure()
    a, b, c = frame(0.42, 0.30)
    cell = 12.7

    def hollow(i, j, k):
        while i or j or k:
            if (i % 3 == 1) + (j % 3 == 1) + (k % 3 == 1) >= 2:
                return True
            i, j, k = i // 3, j // 3, k // 3
        return False
    keep = [q for q in itertools.product(range(9), repeat=3) if not hollow(*q)]
    keep.sort(key=lambda q: sum((v - 4) ** 2 for v in q))
    for n, (i, j, k) in enumerate(keep):
        f.plate((a * (i - 4) + b * (j - 4) + c * (k - 4)) * cell, c, b, (cell * 0.95, cell * 0.95, cell * 0.95), "block", root=n == 0)
    return f.finish(13.0, heart=ROOM)


def sixty():
    """A buckyball: a cage of sixty round knobs joined by ninety rods, every knob holding three, so the whole ball is twelve five-sided windows with a six-sided one between each."""
    f = Figure()
    g = (1 + 5 ** 0.5) / 2
    pts = []
    for base in ((0, 1, 3 * g), (1, 2 + g, 2 * g), (g, 2, 2 * g + 1)):
        for signs in itertools.product((-1, 1), repeat=3):
            for r in range(3):
                v = [base[i] * signs[i] for i in range(3)]
                v = tuple(round(v[(i + r) % 3], 6) + 0.0 for i in range(3))
                if v not in pts:
                    pts.append(v)
    a, b, c = frame(0.32, 0.22)
    size = 84.0 / math.sqrt(1 + 9 * g * g)
    P = [(a * v[0] + b * v[1] + c * v[2]) * size for v in pts]
    edge = 2 * size
    for i, p in enumerate(P):
        s = W.unit(p)
        t = W.unit(np.cross(s, a + b * 0.3))
        f.plate(p, s, t, (10.5, 10.5, 10.5), "knob", root=i == 0)
    for i, p in enumerate(P):
        for q in P[i + 1:]:
            if abs(float(np.linalg.norm(p - q)) - edge) > 0.5:
                continue
            d = W.unit(q - p)
            s = W.unit(p + q)
            l0, l1 = p + d * 6.4, q - d * 6.4
            long = float(np.linalg.norm(l1 - l0))
            n = 2
            for k in range(n):
                f.plate(l0 + d * long * (k + 0.5) / n, s, d, (5.4, 5.4, long / n * 0.95), "rod")
    return f.finish(13.0, heart=ROOM)


def pyramid_of_pyramids():
    """A Sierpinski pyramid: four small pyramids stacked corner to corner to make a bigger one with an empty middle, four of those to make a bigger one, and four of those again. The crystal sits in the greatest of the empty places."""
    f = Figure()
    b = UP
    c = W.unit(NEAR - UP * float(NEAR @ UP))
    a = np.cross(b, c)
    top = 172.0          # the whole edge
    h = math.sqrt(2 / 3)
    corners = [np.zeros(3) + b * h * 0.62 * top]
    for k in range(3):
        t = k * TAU / 3 + TAU / 6 + 0.16
        corners.append((a * math.sin(t) + c * math.cos(t)) * top / math.sqrt(3) - b * h * 0.38 * top)
    cells = [corners]
    for _ in range(3):
        cells = [[(q + p) / 2 for q in cell] for cell in cells for p in cell]
    first = True
    for cell in sorted(cells, key=lambda q: float(np.linalg.norm(sum(q) / 4))):
        mid = sum(cell) / 4
        for i, j in itertools.combinations(range(4), 2):
            p, q = cell[i], cell[j]
            d = W.unit(q - p)
            out = W.unit((p + q) / 2 - mid)
            p, q = p + d * 2.6, q - d * 2.6
            long = float(np.linalg.norm(q - p))
            f.plate((p + q) / 2 - out, out, d, (3.7, 3.7, long), "edge", root=first)
            first = False
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "CubeOfHoles": (cube_of_holes, "a cube with a square tunnel bored through every face, and eight smaller ones round each of those",
        "Every time a piece is taken out there is more of it. Each element is its own plant."),
    "Buckyball": (sixty, "a round cage of sixty knobs and ninety rods: twelve five-sided windows with six-sided ones between them",
        "Soot, looked at closely. Each element is its own plant."),
    "PyramidOfPyramids": (pyramid_of_pyramids, "four small pyramids stacked corner to corner to make a bigger one with an empty middle, and again, and again",
        "It is the same all the way down. Nobody has found the last one. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
