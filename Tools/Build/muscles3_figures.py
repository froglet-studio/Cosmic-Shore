#!/usr/bin/env python3
"""The three kinds of muscle under a microscope: banded and straight, banded and branching, and smooth spindles with no bands."""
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


def shape(f, side, ox, oy, k, part, deep=6.0, step=4.7, holes=(), flip=1.0):
    """An outline at (ox, oy), k times its own size: tiles on both faces, a bright bar along every side."""
    side = [(ox + flip * k * x, oy + k * y) for x, y in side]
    def within(x, y):
        s, j = False, len(side) - 1
        near = 1e9
        for i in range(len(side)):
            (x0, y0), (x1, y1) = side[i], side[j]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                s = not s
            L2 = (x1 - x0) ** 2 + (y1 - y0) ** 2 + 1e-9
            q = min(1.0, max(0.0, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / L2))
            near = min(near, math.hypot(x - x0 - q * (x1 - x0), y - y0 - q * (y1 - y0)))
            j = i
        return s and near > 3.5, near
    for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 8.0))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), NEAR, W.unit(RIGHT * (x1 - x0) + UP * (y1 - y0)), (3.2, 6.0, L / n * 0.93), part)
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    for i in range(int((min(xs) - ox) / step) - 1, int((max(xs) - ox) / step) + 2):
        for j in range(int((min(ys) - oy) / step) - 1, int((max(ys) - oy) / step) + 2):
            x, y = ox + step * i, oy + step * (j + 0.5)
            ok, near = within(x, y)
            if not ok or any(math.hypot(x - ox - flip * k * a, y - oy - k * b) < r for a, b, r in holes):
                continue
            for g in (-1.0, 1.0):
                f.plate(at(x, y, g * (2.6 + deep * min(1.0, near / 14.0))), NEAR * g, UP, (step * 0.94, 2.6, step * 0.94), part)


def bar(f, a, b, w, thick, part, step=6.0):
    """A straight line of tiles, flat to you."""
    L = float(np.linalg.norm(b - a))
    n = max(1, round(L / step))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, thick, L / n * 0.93), part)


def orb(f, x, y, z, r, part, thick=2.6):
    shell(f, at(x, y, z), UP, RIGHT, NEAR, r, r, r * 0.9, max(3, round(math.pi * r / 6.2)), max(6, round(TAU * r / 6.6)), part, thick=thick)


def chain(f, pts, w0, w1, part, thick=4.0, step=5.6, z=0.0):
    """A limb along a line of points, thinning from w0 to w1."""
    P = [at(p[0], p[1], p[2] if len(p) > 2 else z) for p in pts]
    L = [float(np.linalg.norm(b - a)) for a, b in zip(P, P[1:])]
    T, n = sum(L), max(1, round(sum(L) / step))
    for i in range(n):
        s, k = T * (i + 0.5) / n, 0
        while k < len(L) - 1 and s > L[k]:
            s -= L[k]
            k += 1
        d = W.unit(P[k + 1] - P[k])
        q = (i + 0.5) / n
        f.plate(P[k] + d * s, W.unit(NEAR - d * float(NEAR @ d)), d, (w0 + (w1 - w0) * q, thick, T / n * 0.92), part)


def arrow(f, a, b, w=5.0, part="arrow"):
    """A plain solid arrow from a to b."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 5.0, w, 3.6, part, 6.0)
    for s in (-1.0, 1.0):
        f.plate(b - d * 5.0 + e * 4.6 * s, NEAR, W.unit(d - e * 0.9 * s), (w * 0.86, 3.6, 14.0), part)


def puffs(f, cx, cy, cz, r, part, size=7.4):
    k = int(6 + 0.103 * r * r)
    for i in range(k):
        z = 1.0 - (2.0 * i + 1.0) / k
        q = 2.39996 * i
        o = at(math.sqrt(1 - z * z) * math.cos(q), z, math.sqrt(1 - z * z) * math.sin(q))
        f.plate(at(cx, cy, cz) + o * r, o, W.unit(np.cross(o, NEAR + UP * 0.3)), (size, 3.4, size), part)


def rim(f, pts, part, w=4.4, thick=6.0, z=0.0, step=5.6, closed=True):
    """Only the edge of a shape, so that what is inside shows."""
    P = list(pts) + ([pts[0]] if closed else [])
    chain(f, [(x, y, z) for x, y in P], w, w, part, thick, step=step)



def three_kinds_of_pull(seed=0):
    """The three kinds of muscle side by side as a microscope shows them: at the left long straight fibres with even
    bands across, a dot of a nucleus at the edge; in the middle banded fibres that branch and join, each piece with one
    nucleus in its middle; at the right smooth pointed spindles packed like fish, a nucleus in each and no bands."""
    f = Figure()
    # striped
    for i in range(4):
        x = -86 + 12.6 * i
        for j in range(24):
            y = -80 + 7.0 * j
            f.plate(at(x, y, 0), NEAR, UP, (10.8, 7.0 - 2.6 * (j % 2), 4.4 if j % 2 else 5.8), "banded fibre")
    for i, y in ((0, 40), (1, -20), (2, 60), (3, -52), (0, -58), (2, 4)):
        f.plate(at(-86 + 12.6 * i + 5.4, y, 7), NEAR, UP, (4.4, 4.4, 9.0), "nucleus at the edge")
    # heart
    def fibre(a, b, w=11.0):
        A, B = np.array(a, float), np.array(b, float)
        L = float(np.linalg.norm(B - A)); d = (B - A) / L
        n = max(1, round(L / 7.4))
        for j in range(n):
            p = A + d * L * (j + 0.5) / n
            f.plate(at(float(p[0]), float(p[1])), NEAR, at(float(d[0]), float(d[1])), (w, 7.0, L / n * 0.68), "branching fibre")
    for a, b in (((-24, 84), (-24, 34)), ((-24, 34), (-6, 8)), ((-24, 34), (-26, -28)), ((20, 84), (18, 40)), ((18, 40), (-6, 8)), ((18, 40), (26, -18)), ((-6, 8), (-6, -36)), ((-6, -36), (-26, -28)), ((-26, -28), (-24, -80)), ((-6, -36), (20, -56)), ((26, -18), (20, -56)), ((20, -56), (20, -80))):
        fibre(a, b, 9.6)
    for x, y in ((-24, 60), (19, 64), (-25, 2), (22, 12), (-6, -16), (-25, -56)):
        f.plate(at(x, y, 6), NEAR, UP, (7.0, 5.0, 10.0), "nucleus in the middle")
    # smooth
    for c, (x, y0) in enumerate(((46, 52), (58, 16), (70, 52), (82, 16), (94, 52))):
        for k in range(3):
            y = y0 - 64.0 * k - (0 if y0 > 40 else 0)
            if y < -86 + 18:
                continue
            for s in (-1.0, 1.0):
                chain(f, ((x, y + 32, 0), (x + s * 3.8, y + 14, 0), (x + s * 5.2, y, 0), (x + s * 3.8, y - 14, 0), (x, y - 32, 0)), 3.0, 3.0, "smooth spindle", 5.0, step=6.0)
            f.plate(at(x, y, 3), NEAR, UP, (5.0, 5.0, 10.0), "nucleus of the spindle")
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ThreeKindsOfPull": (three_kinds_of_pull, "The three kinds of muscle under a microscope: banded and straight, banded and branching, and smooth spindles with no bands.", "The middle one never gets a day off. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
