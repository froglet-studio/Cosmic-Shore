#!/usr/bin/env python3
"""A gecko's foot closer and closer, and lightning about to strike."""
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


def ten_thousand_feet():
    """Why a gecko holds to glass, three pictures each a closer look at the last: at the left the whole gecko from above on nothing at all, four spread feet with fat round toes and a tapering tail; in the middle one toe large, a wide pad crossed by curved ridges with a small claw at its end; at the right one ridge larger still, a row of hairs standing on it, each splitting at its tip into a brush of flat ends."""
    f = Figure()
    X = -48.0
    for i in range(15):                                                  # head, body, tail
        y = 74.0 - 9.4 * i
        w = (10.0, 17.0, 19.0, 13.0, 16.0, 20.0, 21.0, 20.0, 15.0, 9.0, 8.0, 7.0, 6.0, 5.0, 3.6)[i]
        x = X + (0.0 if i < 9 else 3.4 * math.sin(0.9 * (i - 8)) * 1.6)
        m = 3 if w > 14.0 else 2 if w > 8.4 else 1
        for j in range(m):
            q = (j + 0.5) / m - 0.5
            f.plate(at(x + q * w, y, 5.0 - 9.0 * abs(q)), W.unit(NEAR + RIGHT * (1.1 * q)), UP, (w / m * 0.94, 6.0, 8.8), "gecko")
    for g in (-1.0, 1.0):
        f.plate(at(X + 11.4 * g, 66.0, 6.0), NEAR, UP, (4.6, 6.0, 6.0), "eye")
        for y0, y1, k in ((40.0, 56.0, 1.0), (6.0, -12.0, -1.0)):
            chain(f, ((X + 8.0 * g, y0, 0.0), (X + 18.0 * g, y0 - 4.0 * k, 0.0), (X + 24.0 * g, y1, 0.0)), 5.6, 4.4, "leg", 4.6, 6.0)
            for j in range(5):
                a = 0.5 * math.pi * k + 0.62 * (j - 2)
                u = at(math.cos(a), math.sin(a))
                c = at(X + 24.0 * g, y1 + 3.0 * k)
                f.plate(c + u * 7.0, NEAR, u, (2.8, 3.4, 5.4), "toe")
                f.plate(c + u * 12.4, NEAR, u, (5.2, 3.6, 4.6), "toe")
    X = 23.0                                                             # one toe: ridge over ridge
    for i in range(11):
        y = -58.0 + 10.2 * i
        w = (15.0, 17.0, 21.0, 28.0, 34.0, 38.0, 40.0, 39.0, 35.0, 28.0, 17.0)[i]
        m = 5 if w > 24.0 else 3
        for j in range(m):
            q = (j + 0.5) / m - 0.5
            f.plate(at(X + q * w, y - 16.0 * q * q * (1.0 if i > 2 else 0.4), 2.0), W.unit(NEAR - UP * 0.55 + RIGHT * (0.5 * q)), W.unit(at(1.0, -26.0 * q / w * (1.0 if i > 2 else 0.4))), (6.4, 4.6, w / m * 0.96), "pad")
    chain(f, ((X, 54.0, 0.0), (X + 2.0, 64.0, 6.0), (X + 6.0, 70.0, 12.0)), 6.0, 2.4, "claw", 5.0, 5.0)
    X = 73.0                                                             # one ridge: hairs with brushes
    for i in range(4):
        f.plate(at(X - 15.0 + 10.0 * i, -52.0), NEAR, RIGHT, (12.0, 20.0, 9.6), "ridge")
    for i in range(3):
        x = X - 16.0 + 14.0 * i
        chain(f, ((x, -45.0, 0.0), (x + 1.0, -20.0, 0.0), (x + 4.0, 6.0, 0.0)), 5.0, 3.6, "hair", 4.6, 8.0)
        for j in range(4):
            q = j - 1.5
            bar(f, at(x + 4.0, 8.0), at(x + 4.0 + 3.4 * q, 26.0 - 0.8 * q * q), 1.8, 2.4, "split", 6.4)
            f.plate(at(x + 4.0 + 3.7 * q, 30.0 - 0.8 * q * q), NEAR, RIGHT, (3.0, 4.0, 3.2), "split")
    lit(f, clear=12.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def the_ground_reaches_up():
    """How lightning comes: a tall cloud, plus signs up in its head and minus signs along its flat base, a tree standing alone below on a strip of ground with plus signs round its foot, and a forked bolt halfway down from the base while a short one rises from the top of the tree to meet it."""
    f = Figure()
    cloud = [(-58.0, 46.0), (-70.0, 52.0), (-72.0, 64.0), (-62.0, 73.0), (-50.0, 72.0), (-46.0, 86.0), (-32.0, 95.0), (-16.0, 92.0), (-4.0, 104.0), (16.0, 107.0), (32.0, 98.0), (36.0, 90.0), (52.0, 92.0), (64.0, 82.0), (63.0, 72.0), (76.0, 68.0), (80.0, 56.0), (70.0, 46.0)]
    for a, b in zip(cloud, cloud[1:] + cloud[:1]):                       # only its edge, so that the signs show
        bar(f, at(*a), at(*b), 6.0, 12.0, "cloud", 7.0)
    def plus(x, y, z=16.0, k=1.0):
        for d in (RIGHT, UP):
            for g in ((-1.0, 1.0) if d is UP else (0.0,)):
                f.plate(at(x, y, z) + d * (4.4 * g * k), NEAR, d, (3.4 * k, 3.6, (5.0 if g else 12.0) * k), "plus")
    for x, y in ((-30.0, 80.0), (-6.0, 86.0), (18.0, 90.0), (44.0, 80.0)):
        plus(x, y, 0.0)
    for i in range(6):
        f.plate(at(-52.0 + 22.0 * i, 59.0, 0.0), NEAR, RIGHT, (3.6, 3.6, 11.0), "minus")
    chain(f, ((20.0, 43.0, 0.0), (28.0, 28.0, 0.0), (20.0, 20.0, 0.0), (30.0, 4.0, 0.0), (24.0, -4.0, 0.0), (30.0, -14.0, 0.0)), 5.6, 3.0, "bolt", 4.0, 6.0)
    chain(f, ((20.0, 20.0, 0.0), (6.0, 14.0, 0.0), (2.0, 20.0, 0.0), (-12.0, 14.0, 0.0)), 3.4, 2.0, "bolt", 3.4, 5.0)
    chain(f, ((30.0, 4.0, 0.0), (44.0, -4.0, 0.0), (46.0, -14.0, 0.0)), 3.4, 2.0, "bolt", 3.4, 5.0)
    chain(f, ((34.0, -36.0, 0.0), (30.0, -30.0, 0.0), (33.0, -24.0, 0.0)), 3.0, 2.0, "answer", 3.4, 4.0)
    chain(f, ((34.0, -92.0, 0.0), (34.0, -64.0, 0.0)), 8.0, 6.0, "trunk", 7.0, 7.0)
    puffs(f, 34.0, -52.0, 0.0, 14.0, "crown", 6.4)
    puffs(f, 23.0, -60.0, 0.0, 9.0, "crown", 6.0)
    puffs(f, 46.0, -60.0, 0.0, 9.0, "crown", 6.0)
    for i in range(20):
        f.plate(at(-85.0 + 9.0 * i, -95.0, 0.0), UP, RIGHT, (24.0, 4.0, 8.4), "ground")
    for x in (2.0, 60.0, -28.0, 80.0):
        plus(x, -84.0, 6.0, 0.9)
    lit(f, clear=12.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TenThousandFeet": (ten_thousand_feet, "A gecko, one of its toes, and the split hairs on one ridge of that toe.", "It lets go more easily than it holds. Each element is its own plant."),
    "TheGroundReachesUp": (the_ground_reaches_up, "Lightning about to strike: charges in the cloud, and a spark rising from a tree to meet it.", "Look what comes to meet it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
