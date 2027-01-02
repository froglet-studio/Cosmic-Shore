#!/usr/bin/env python3
"""A swift asleep on the wing, cut out of a full moon, with two more behind."""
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




def sleeps_up_there(seed=0):
    """A swift asleep on the wing in front of a full moon: a round domed moon, and cut right through it the shape of one
    big swift seen from below, long narrow wings bent back like a sickle, a blunt head, a short forked tail; two more
    swifts, small, off to the sides of it."""
    f = Figure()
    half = ((0, 32), (6, 30), (10, 23), (11, 17), (26, 18), (46, 11), (64, -6), (77, -32), (58, -15), (40, -6), (24, -2), (11, -3), (9, -16), (20, -50), (7, -33), (0, -27))
    a = 0.22
    bird = [(x, y) for x, y in half] + [(-x, y) for x, y in half[::-1]]
    bird = [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in bird]
    def inside(x, y, pts):
        s = False
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                s = not s
        return s
    R, st = 90.0, 4.6
    rim = [(p[0] + (q[0] - p[0]) * t / 12.0, p[1] + (q[1] - p[1]) * t / 12.0) for p, q in zip(bird, bird[1:] + bird[:1]) for t in range(12)]
    for i in range(-20, 21):
        for j in range(-20, 21):
            x, y = st * i, st * j
            r = math.hypot(x, y)
            if r > R - 2.0 or inside(x, y - 2.0, bird) or min(math.hypot(x - q[0], y - 2.0 - q[1]) for q in rim) < 3.0:
                continue
            z = 0.34 * math.sqrt(max(0.0, R * R - r * r)) - 12.0
            n = W.unit(at(x * 0.30, y * 0.30, 60.0))
            f.plate(at(x, y, z), n, UP, (st * 0.94, 3.0, st * 0.94), "moon")
    ring = [(x, y + 2.0) for x, y in bird]
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 7.0))
        for i in range(n if L > 1.0 else 0):
            x, y = x0 + (x1 - x0) * (i + 0.5) / n, y0 + (y1 - y0) * (i + 0.5) / n
            f.plate(at(x, y, 0.34 * math.sqrt(max(0.0, R * R - x * x - y * y)) - 9.0), NEAR, W.unit(at(x1 - x0, y1 - y0)), (2.8, 5.0, L / n * 0.93), "moon edge")
    for i in range(72):
        t = TAU * i / 72
        f.plate(at(R * math.cos(t), R * math.sin(t), -12.0), NEAR, at(-math.sin(t), math.cos(t)), (3.4, 5.0, 7.3), "moon rim")
    for X, Y, b, k in ((-84.0, 84.0, -0.5, 0.42), (90.0, -82.0, 0.7, 0.36)):
        o = [(k * (x * math.cos(b) - y * math.sin(b)), k * (x * math.sin(b) + y * math.cos(b))) for x, y in half]
        for s in (-1.0, 1.0):
            pts = [(s * x, y) for x, y in ((4, 9), (24, 10), (42, 3), (58, -9), (70, -26))]
            chain(f, [(X + k * (x * math.cos(b) - y * math.sin(b)), Y + k * (x * math.sin(b) + y * math.cos(b)), 6.0) for x, y in pts], 6.4, 2.4, "swift wing", 3.0, step=4.4)
            chain(f, [(X + k * (x * math.cos(b) - y * math.sin(b)), Y + k * (x * math.sin(b) + y * math.cos(b)), 6.0) for x, y in ((3 * s, -8), (13 * s, -32))], 3.4, 2.2, "swift tail", 3.0, step=4.4)
        chain(f, [(X - k * y * math.sin(b), Y + k * y * math.cos(b), 6.0) for y in (28, -14)], 6.4, 5.0, "swift", 6.0, step=4.4)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SleepsUpThere": (sleeps_up_there, "A swift asleep on the wing, cut out of a full moon, with two more behind.", "Ten months without once sitting down. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
