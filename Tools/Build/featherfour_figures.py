#!/usr/bin/env python3
"""Four feathers side by side: one to fly with, one with an eye to show off, a puff of down, and a long racket plume."""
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




def four_from_one_bird(seed=0):
    """Four feathers side by side, quills down: a flight feather with a narrow side and a broad one, a tail feather that ends
    in a round eye within an eye, a curl of down like a puff of smoke, and a long thin plume with two flags at its tip."""
    f = Figure()

    def quill(x, y0, y1, lean, w=3.6):
        chain(f, ((x - lean * 0.2, y0, 4), (x + lean * 0.3, (y0 + y1) / 2, 4), (x + lean, y1, 4)), w, 1.8, "quill", 3.4, step=5.4)
        return lambda y: x + lean * (0.3 * (y - y0) / (y1 - y0) * 2 if y < (y0 + y1) / 2 else 0.3 + 0.7 * (y - (y0 + y1) / 2) / ((y1 - y0) / 2))
    # flight feather
    c = quill(-70.0, -106.0, 98.0, 6.0, 5.0)
    for y in np.arange(-58, 98, 5.2):
        q = (y + 58) / 156.0
        for s, W0 in ((-1.0, 9.0), (1.0, 23.0)):
            L = W0 * min(1.0, 1.2 * (1.04 - q) ** 0.45, 0.35 + 5 * q)
            if s > 0 and abs(y - 21) < 3:                                 # one split in the vane
                continue
            bar(f, at(c(y) + 2.4 * s, y), at(c(y) + (2.4 + L) * s, y + 0.75 * L), 4.4, 2.4, "barb", 6.4)
    # peacock's eye
    c = quill(-18.0, -106.0, 40.0, 3.0, 4.0)
    for y in np.arange(-70, 34, 9.0):
        for s in (-1.0, 1.0):
            bar(f, at(c(y) + 3 * s, y), at(c(y) + 19 * s, y + 13), 1.8, 2.0, "loose barb", 5.6)
    ex, ey = -15.0, 66.0
    for r0, r1, z, part in ((27.0, 21.0, 0.0, "outer eye"), (15.0, 10.0, 3.0, "inner eye")):
        n = round(TAU * r0 / 6.2)
        for i in range(n):
            a = TAU * i / n
            u = at(math.cos(a), 1.12 * math.sin(a))
            f.plate(at(ex, ey, z) + u * (r0 + r1) / 2, NEAR, W.unit(u), (TAU * r0 / n * 0.8, 2.8, r0 - r1), part)
    shape(f, ((0, 6), (5, 2), (4, -5), (-4, -5), (-5, 2)), ex, ey, 1.0, "pupil", 4.0, 2.8)
    # down
    c = quill(30.0, -106.0, -30.0, 2.0, 3.6)
    for i in range(15):
        y = -76.0 + 3.6 * i
        for s in (-1.0, 1.0):
            L = 22.0 * math.sin(math.pi * (0.22 + 0.62 * i / 14.0))
            pts = [(c(min(y, -31)), y, 0)]
            for j in range(1, 5):
                q = j / 4.0
                pts.append((c(min(y, -31)) + s * L * math.sin(q * 1.7), y + L * (0.25 + 0.9 * i / 14.0) * q + 5 * math.sin(3 * q + i), 6.0 * math.sin(2.2 * i + q)))
            chain(f, pts, 2.0, 1.4, "down", 2.0, step=5.2)
    # racket plume
    c = quill(76.0, -106.0, 84.0, 4.0, 3.4)
    for y in np.arange(-96, -44, 5.0):
        for s in (-1.0, 1.0):
            L = 11.0 * math.sin(math.pi * (y + 104) / 66.0)
            bar(f, at(c(y) + 2 * s, y), at(c(y) + (2 + L) * s, y + 5), 3.8, 2.2, "barb", 6.0)
    for y in np.arange(56, 100, 4.8):
        for s in (-1.0, 1.0):
            L = 17.0 * math.sin(math.pi * min(1, max(0.05, (y - 50) / 52.0))) ** 0.6
            bar(f, at(c(min(y, 84)) + 2 * s, y), at(c(min(y, 84)) + (2 + L) * s, y + 6), 4.0, 2.4, "racket", 6.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourUsesForAFeather": (four_from_one_bird, "Four feathers side by side: one to fly with, one with an eye to show off, a puff of down, and a long racket plume.", "To lift, to dazzle, to keep warm, and to be difficult about. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
