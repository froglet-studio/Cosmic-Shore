#!/usr/bin/env python3
"""Four spoiled leaves: round bites by a leaf-cutter bee, a miner's winding tunnel, beetles' shot holes and a crop of galls."""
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



def who_ate_this(seed=0):
    """Four leaves and what was done to them, two over two: one with neat round bites out of its edge by a leaf-cutter
    bee; one with a winding tunnel inside it that widens as the miner grew; one shot through with small round holes by
    beetles; and one carrying a crop of little ball galls on stalks."""
    f = Figure()

    half = lambda y: 35.0 * math.sin(math.pi * min(1.0, max(0.0, (y + 42.0) / 92.0)) ** 0.85)

    def leaf(ox, oy, keep, bites=()):
        """A pointed leaf with its midrib, its tiles kept where keep(x, y) says so, its edge following every bite."""
        s = 4.1
        for i in range(-9, 10):
            for j in range(-11, 13):
                x, y = s * i, s * j
                if i == 0 or abs(x) > half(y) - 3.4 or not keep(x, y) or any(math.hypot(x - p, y - q) < r + 2.6 for p, q, r in bites):
                    continue
                f.plate(at(ox + x, oy + y, 0.1 * abs(x)), W.unit(NEAR - RIGHT * 0.22 * (1 if x > 0 else -1)), UP, (3.9, 3.2, 3.9), "leaf")
        for i in range(27):
            y = -60 + 110 * (i + 0.5) / 27
            if y < -40 or keep(0, y):
                f.plate(at(ox, oy + y, 2), NEAR, UP, (4.6 - 1.6 * i / 27, 5.0, 3.9), "midrib and stalk")
        for sd in (-1.0, 1.0):
            line = []
            for i in range(47):
                y = -42 + 2.0 * i
                x = sd * half(y)
                for p, q, r in bites:
                    if p * sd > 0 and abs(y - q) < r:
                        x = sd * min(abs(x), abs(p) - math.sqrt(r * r - (y - q) ** 2))
                line.append((ox + x, oy + y, 0))
            chain(f, line, 2.8, 2.8, "leaf's edge", 4.4, step=4.4)
    # bites
    B = ((36, 12, 14), (34, -18, 12), (-28, 27, 12), (-38, -4, 15))
    leaf(-56, 56, lambda x, y: True, B)
    # the mine
    knots = ((-10, 30), (3, 31), (13, 27), (15, 19), (4, 14), (-12, 14), (-23, 8), (-22, -1), (-8, -5), (10, -4), (23, -10), (18, -22), (2, -25))
    path = []
    for k, ((x0, y0), (x1, y1)) in enumerate(zip(knots, knots[1:])):
        path += [(x0 + (x1 - x0) * q / 6.0, y0 + (y1 - y0) * q / 6.0, 2.9 + 0.17 * (k + q / 6.0)) for q in range(6)]
    leaf(56, 56, lambda x, y: all(math.hypot(x - a, y - b) > r for a, b, r in path))
    gx, gy, _ = path[-1]
    chain(f, ((56 + gx - 6, 56 + gy + 4, 2), (56 + gx, 56 + gy, 2), (56 + gx + 5, 56 + gy - 3, 2)), 4.4, 4.4, "miner", 4.4, step=3.8)
    # shot holes
    H = ((12, 32, 4.0), (-11, 25, 4.4), (17, 14, 4.2), (-20, 8, 4.4), (9, 3, 4.0), (-9, -8, 4.2), (20, -8, 4.4), (-20, -20, 4.0), (10, -22, 4.4))
    leaf(-56, -64, lambda x, y: all(math.hypot(x - a, y - b) > r for a, b, r in H))
    # galls
    leaf(56, -64, lambda x, y: True)
    for a, b in ((12, 28), (-12, 20), (18, 6), (-19, 2), (9, -10), (-9, -20), (17, -24)):
        f.plate(at(56 + a, -64 + b, 6), UP, NEAR, (3.0, 3.0, 9.0), "gall's stalk")
        orb(f, 56 + a, -64 + b, 17, 6.4, "ball gall")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WhoAteThis": (who_ate_this, "Four spoiled leaves: round bites by a leaf-cutter bee, a miner's winding tunnel, beetles' shot holes and a crop of galls.", "All four have signed their work. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
