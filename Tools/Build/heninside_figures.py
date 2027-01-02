#!/usr/bin/env python3
"""How a hen makes an egg: a hen side on in outline, a bunch of yolks from small to large, a winding pipe with a finished egg in it, and one laid."""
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




def one_a_day(seed=0):
    """How a hen makes an egg: a hen side on in thick outline, facing right, comb, wattle and two legs; and inside her a
    bunch of yolks of every size, from a dot to a full ball, then a wide pipe that winds back through her with one egg in it
    already in its shell, and one more egg just laid on the straw behind her."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(p + RIGHT * 4.0 + UP * 14.0, n, a, s, part)
    edge = ((62, 76), (54, 84), (43, 82), (36, 70), (32, 52), (20, 38), (-6, 32), (-34, 40), (-56, 62), (-70, 64), (-72, 44), (-64, 16), (-50, -14), (-28, -34), (0, -42), (28, -36), (48, -14), (56, 14), (56, 40), (58, 62))
    rim(f, edge, "hen", 5.0, 9.0)
    bar(f, at(64, 74), at(78, 68), 5.0, 5.0, "beak", 5.0)
    for x, y, h in ((38, 88, 8), (46, 91, 11), (54, 90, 9)):
        bar(f, at(x, y), at(x - 1, y + h), 6.0, 5.0, "comb", 5.0)
    bar(f, at(61, 62), at(63, 50), 5.0, 5.0, "wattle", 5.0)
    f.plate(at(52, 73, 3), NEAR, UP, (4.6, 4.0, 4.6), "eye")
    for x in (-8, 16):
        chain(f, ((x, -46, 0), (x + 3, -62, 0), (x - 2, -82, 0)), 4.6, 3.6, "leg", 5.0, step=5.4)
        for dx in (-9, 5, 14):
            bar(f, at(x - 2, -84), at(x - 2 + dx, -90), 2.6, 3.0, "toe", 5.0)
    for x, y, r in ((36, 22, 4.0), (28, 27, 3.2), (43, 12, 5.4), (30, 14, 6.6), (17, 23, 3.6), (38, -4, 9.0)):
        orb(f, x, y, 2.0, r, "yolk")
    for s in (-1.0, 1.0):                                                 # the pipe
        chain(f, ((25, -14 + s * 7, 2), (10, -25 + s * 7, 2), (-8, -22 + s * 9, 2), (-24, -8 + s * 10, 2)), 2.6, 2.6, "pipe", 5.0, step=5.0)
        chain(f, ((-24 + s * 2, -8 + s * 10, 2), (-46 + s * 4, 14 + s * 10, 2), (-58 + s * 6, 34 + s * 6, 2)), 2.6, 2.6, "pipe", 5.0, step=5.0)
    n = 14
    egg = [(math.cos(TAU * i / n) * 12.5 * (1 + 0.0), math.sin(TAU * i / n) * (8.6 + 1.4 * math.cos(TAU * i / n))) for i in range(n)]
    c, s = math.cos(-0.72), math.sin(-0.72)
    shape(f, [(c * x - s * y, s * x + c * y) for x, y in egg], -36.0, 5.0, 0.86, "egg", 5.0, 3.4)
    shape(f, [(x * 1.0, y * 1.0) for x, y in egg], -62.0, -80.0, 1.0, "egg", 6.0, 3.6)
    for i in range(12):                                                   # straw
        x = -84 + 13.4 * i
        bar(f, at(x - 9, -94 + 2 * math.sin(2.0 * i)), at(x + 9, -94 - 3 * math.sin(2.6 * i)), 2.6, 5.0, "straw", 6.0)
    del f.plate
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneADay": (one_a_day, "How a hen makes an egg: a hen side on in outline, a bunch of yolks from small to large, a winding pipe with a finished egg in it, and one laid.", "Tomorrow's is already in the queue. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
