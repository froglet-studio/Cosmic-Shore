#!/usr/bin/env python3
"""Baby turtles running from the nest to the sea."""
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


def every_one_for_itself():
    """Baby turtles running for the sea, the beach seen from above: at the top the nest, a round pit in the sand with a few eggs still in it and one hatchling climbing out; below it seven small turtles spread out over the sand, each with an oval shell in plates, a round head and two long front flippers thrown out, all heading down; behind each a dashed trail; and along the bottom three scalloped lines of surf."""
    f = Figure()
    def baby(x, y, t, k):
        u = W.unit(at(math.sin(t), -math.cos(t)))                        # the way it runs
        s = W.unit(np.cross(u, NEAR))
        p = at(x, y)
        for a, b, w, h in ((-9.0, 0.0, 6.6, 6.0), (-2.2, 0.0, 6.6, 6.4), (4.8, 0.0, 6.6, 6.4), (-7.0, 6.6, 4.8, 7.0), (0.6, 7.4, 5.4, 7.0), (7.2, 5.6, 4.2, 5.4), (-7.0, -6.6, 4.8, 7.0), (0.6, -7.4, 5.4, 7.0), (7.2, -5.6, 4.2, 5.4)):
            f.plate(p + u * (k * a) + s * (k * b) + NEAR * (0.0 if b else 2.0), NEAR, u, (k * w, k * 8.0, k * h), "shell")
        f.plate(p + u * (k * 15.0), NEAR, u, (k * 8.0, k * 6.0, k * 7.0), "head")
        f.plate(p + u * (k * 19.8), NEAR, u, (k * 4.6, k * 5.0, k * 2.4), "head")
        for g in (-1.0, 1.0):
            v = W.unit(s * g + u * 0.55)
            w = W.unit(s * g - u * 0.35)
            q = p + u * (k * 8.0) + s * (g * k * 8.0)
            f.plate(q + v * (k * 5.6), NEAR, v, (k * 6.0, k * 2.6, k * 9.0), "flipper")
            f.plate(q + v * (k * 10.4) + w * (k * 5.4), NEAR, w, (k * 4.8, k * 2.6, k * 10.0), "flipper")
            w = W.unit(s * g - u * 1.1)
            f.plate(p - u * (k * 10.0) + s * (g * k * 4.6) + w * (k * 4.0), NEAR, w, (k * 4.8, k * 2.6, k * 6.6), "hind flipper")
        return u, s, p
    for x, y, t in ((-60.0, 26.0, -0.30), (-34.0, -30.0, -0.12), (-14.0, 32.0, -0.1), (34.0, 24.0, 0.2), (24.0, -34.0, 0.08), (70.0, -14.0, 0.22), (-80.0, -34.0, -0.1)):
        u, s, p = baby(x, y, t, 1.05)
        for m in range(3):                                               # its trail: a drag line between flipper marks
            f.plate(p - u * (21.0 + 7.0 * m), NEAR, u, (2.4, 2.2, 5.0), "trail")
    for m in range(20):                                                  # the pit
        a = TAU * (m + 0.5) / 20
        o = at(math.cos(a), math.sin(a))
        f.plate(at(0.0, 84.0) + o * (27.0 + 2.0 * (m % 2)), NEAR, W.unit(at(-math.sin(a), math.cos(a))), (7.0, 13.0, 8.0), "nest")
    for x, y in ((-13.0, 86.0), (0.0, 96.0), (13.0, 90.0), (-10.0, 74.0)):
        orb(f, x, y, 0.0, 6.0, "egg")
    baby(8.0, 72.0, 0.25, 0.8)
    for j in range(3):                                                   # surf
        for m in range(33):
            x = -94.0 + 188.0 * (m + 0.5) / 33
            y = lambda q: -76.0 - 13.0 * j + 7.0 * abs(math.sin(q * math.pi / 47.0 + 0.9 * j))
            a, b = at(x - 2.8, y(x - 2.8)), at(x + 2.8, y(x + 2.8))
            f.plate(0.5 * (a + b), NEAR, W.unit(b - a), (6.0 - j, 6.0, float(np.linalg.norm(b - a)) * 0.95), "surf")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "EveryOneForItself": (every_one_for_itself, "Baby turtles running from the nest to the sea.", "Nobody told them where it was. Nobody had to. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
