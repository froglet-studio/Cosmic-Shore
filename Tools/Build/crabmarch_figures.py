#!/usr/bin/env python3
"""Red crabs marching down the beach to let their eggs go in the sea."""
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


def waits_for_the_moon(seed=0):
    """The march of the red crabs: a beach sloping down from the forest at the left, a palm at the top of it, to the waves
    at the right, crabs coming down it one after another, the first one in the water with its claws up shaking off a cloud
    of eggs; a thin moon over the sea."""
    f = Figure()
    def ground(x):
        return -10.0 - 0.52 * (x + 90.0) if x < 40 else -77.6 - 0.2 * (x - 40.0)
    for m in range(26):
        x = -92.0 + 7.1 * m
        s = -0.52 if x < 40 else -0.2
        f.plate(at(x, ground(x), 0.0), W.unit(at(-s, 1.0)), W.unit(at(1.0, s)), (40.0, 5.0, 7.6), "sand")
    # the palm
    trunk = [(-84.0, -10.0), (-82.0, 14.0), (-77.0, 38.0), (-69.0, 62.0)]
    chain(f, trunk, 9.0, 6.0, "palm trunk", 8.0, step=6.0)
    for a, l in ((2.75, 40.0), (2.2, 38.0), (1.5, 34.0), (0.8, 40.0), (0.2, 46.0), (3.4, 34.0), (-0.35, 38.0)):
        n = 8
        x, y, t = -68.0, 65.0, a
        for i in range(n):
            t += (-0.16 if math.cos(a) > 0 else 0.16)
            d = at(math.cos(t), math.sin(t))
            p = at(x, y) + d * (l / n / 2)
            f.plate(p, NEAR, d, (2.6, 3.0, l / n * 0.95), "palm frond")
            e = W.unit(np.cross(d, NEAR))
            for g in (-1.0, 1.0):
                h = W.unit(e * g + d * 0.7)
                f.plate(p + h * 5.6, NEAR, h, (3.0, 2.0, 9.0 - 0.7 * i), "palm frond")
            x, y = x + l / n * math.cos(t), y + l / n * math.sin(t)
    def crab(cx, cy, k, tilt, up=False):
        """A crab face on: a wide low shell, two eyes on stalks, claws, eight bent legs."""
        c, s = math.cos(tilt), math.sin(tilt)
        def p(x, y, z=0.0):
            return at(cx + k * (c * x - s * y), cy + k * (s * x + c * y), k * z)
        def seg(a, b, w, part):
            a, b = p(*a), p(*b)
            f.plate(0.5 * (a + b), NEAR, W.unit(b - a), (k * w, k * 3.4, float(np.linalg.norm(b - a)) * 0.96), part)
        for y, w in ((-5.6, 15.0), (-1.9, 23.0), (1.8, 26.0), (5.5, 24.0), (9.2, 16.0)):
            f.plate(p(0.0, y, 0.0), NEAR, at(c, s), (k * 3.5, k * 13.0, k * w), "crab")
        for g in (-1.0, 1.0):
            seg((g * 4.6, 11.0), (g * 5.4, 16.0), 2.0, "eye stalk")
            f.plate(p(g * 5.6, 18.4), NEAR, UP, (k * 4.2, k * 4.2, k * 4.2), "eye")
            for i, (a, b, d) in enumerate((((12, 3), (24, 12), (30, -9)), ((12, 0), (26, 5), (33, -11)), ((11, -3), (22, -2), (27, -13)), ((9, -5), (15, -7), (18, -14)))):
                q = (lambda v: (g * v[0], v[1], -4.0 + 2.6 * i))
                seg(q(a), q(b), 3.2, "leg")
                seg(q(b), q(d), 2.6, "leg")
            if up:
                A = ((12, 8), (22, 20), (15, 33))
            else:
                A = ((11, 1), (18, -6), (8, -9))
            seg((g * A[0][0], A[0][1], 9.0), (g * A[1][0], A[1][1], 9.0), 4.2, "claw arm")
            x0, y0 = A[1]
            x1, y1 = A[2]
            L = math.hypot(x1 - x0, y1 - y0)
            ux, uy = (x1 - x0) / L, (y1 - y0) / L
            for t in (-0.42, 0.42):
                vx, vy = ux * math.cos(t) - uy * math.sin(t), ux * math.sin(t) + uy * math.cos(t)
                seg((g * (x0 + 2 * ux), y0 + 2 * uy, 9.0), (g * (x0 + 2 * ux + 13 * vx), y0 + 2 * uy + 13 * vy, 9.0), 4.0, "claw")
    tl = math.atan(-0.52)
    for x, k in ((-60.0, 0.86), (-26.0, 0.92), (10.0, 0.98)):
        crab(x + 5.0, ground(x) + 17.5 * k, k, tl)
    crab(56.0, -58.0, 1.05, -0.12, up=True)
    # the eggs she lets go
    rng = np.random.default_rng(3)
    got = []
    for _ in range(900):
        a, r = rng.uniform(-0.55, 1.1), rng.uniform(24.0, 52.0)
        x, y = 52.0 + r * math.cos(a), -84.0 + 0.62 * r * math.sin(a)
        if any(math.hypot(x - u, y - v) < 6.0 for u, v in got) or x > 104 or y > -46:
            continue
        got.append((x, y))
        f.plate(at(x, y, rng.uniform(4, 16)), NEAR, UP, (2.6, 2.6, 2.6), "eggs")
    # the sea: three curling wave lines behind her
    for y, x0, z in ((-34.0, 44.0, -12.0), (-20.0, 56.0, -20.0), (-7.0, 66.0, -26.0)):
        n = 9
        for i in range(n):
            x = x0 + 6.6 * i
            if x > 110:
                break
            f.plate(at(x, y + 3.6 * abs(math.sin(0.24 * (x - x0)))), W.unit(at(-0.5 * math.cos(0.24 * (x - x0)), 1.0)), RIGHT, (15.0, 3.6, 6.2), "wave")
    # the last thin moon
    for i in range(15):
        a = math.radians(-105 + 15 * i)
        w = 11.0 * math.cos(math.radians(-105 + 15 * i) * 0.82) ** 0.8
        o = at(math.cos(a), math.sin(a))
        f.plate(at(16.0, 48.0) + o * (24.0 - 0.5 * w), NEAR, W.unit(np.cross(o, NEAR)), (max(2.0, w), 5.0, 5.9), "moon")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WaitsForTheMoon": (waits_for_the_moon, "Red crabs marching down the beach to let their eggs go in the sea.", "Forty million of them live in the forest. Once a year they all look at the same moon and set off. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
