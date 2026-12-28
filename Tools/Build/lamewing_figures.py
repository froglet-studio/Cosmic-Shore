#!/usr/bin/env python3
"""A killdeer dragging a wing to lead a fox away from its eggs."""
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


def only_pretending(seed=0):
    """A killdeer's trick: above, a fox stalking to the right after a small plover that trails one wing along the ground
    as if it were broken, its tail fanned, looking back over its shoulder; below, what it is leading the fox away from: a
    scrape in the pebbles seen from over it, four pointed speckled eggs with their tips together."""
    f = Figure()
    fox = ((-46, 6), (-40, 14), (-26, 16), (-8, 14), (6, 17), (14, 22), (17, 32), (23, 25), (28, 31), (32, 21), (40, 14), (50, 8), (47, 4), (36, 3), (28, -1), (22, -8), (23, -22), (28, -30), (20, -31), (15, -20), (11, -8), (-8, -8), (-22, -7),
           (-24, -18), (-30, -26), (-28, -32), (-36, -31), (-38, -22), (-34, -10), (-42, -2))
    shape(f, fox, -44.0, 66.0, 0.95, "fox", 8.0, 4.2, holes=((31, 13, 3.8),))
    for g in (-1.0, 0.0, 1.0):                                            # the brush, low behind it
        chain(f, ((-86, 72 + 1.5 * g, 0), (-97, 63 + 4.5 * g, 0), (-107, 52 + 4.5 * g, 0), (-114, 40 + 0.5 * g, 0)), 5.0, 4.4, "brush", 8.0, step=5.6)
    # the bird, running off to the right and looking back at the fox
    bird = ((-20, 4), (-14, 14), (-6, 19), (-3, 27), (-10, 32), (-17, 33), (-10, 37), (-2, 41), (7, 39), (11, 31), (12, 21), (19, 12), (21, 0), (16, -9), (4, -14), (-10, -11))
    bx, by = 48.0, 56.0
    shape(f, bird, bx, by, 0.92, "plover", 8.0, 3.7, holes=((1, 33, 3.9),))
    for y, w in ((21.0, 13.0), (14.0, 17.0)):                             # its two breast bands
        f.plate(at(bx + 0.92 * 6.0, by + 0.92 * y, 12.0), NEAR, RIGHT, (3.0, 3.0, w), "band")
    for k in range(7):                                                    # the tail, fanned
        a = math.radians(196.0 - 14.0 * k)
        d = at(math.cos(a), math.sin(a))
        for m in range(3):
            f.plate(at(bx - 16.0, by + 1.0) + d * (3.0 + 7.0 * (m + 0.5)), NEAR, d, (2.6 + 1.2 * m, 2.6, 6.6), "tail")
    for x in (2.0, 9.0):
        chain(f, ((bx + x, by - 12, 0), (bx + x + 3, by - 24, 0)), 3.0, 2.4, "leg", 3.0, step=4.4)
    # the wing dragged along the ground on the near side, feathers splayed
    chain(f, ((bx + 14, by + 8, 10), (bx + 28, by + 8, 14), (bx + 36, by - 6, 15)), 7.0, 6.0, "wing arm", 5.0, step=4.8)
    for k in range(8):
        a = math.radians(-128.0 + 14.5 * k)
        d = at(math.cos(a), math.sin(a))
        q = k / 7.0
        o = at(bx + 27 + 10 * q, by + 4 - 10 * q, 14.0)
        n = 4
        for m in range(n):
            f.plate(o + d * (2.0 + (20.0 + 6.0 * q) * (m + 0.5) / n), NEAR, d, (4.0, 2.4, (20.0 + 6.0 * q) / n * 0.92), "wing")
    for m in range(28):
        f.plate(at(-97.0 + 7.2 * m, 29.0 + 1.2 * math.sin(1.1 * m), 0.0), UP, RIGHT, (26.0, 4.0, 6.8), "ground")
    # the nest from above
    cx, cy = 0.0, -56.0
    for q in range(4):
        a = math.radians(45.0 + 90.0 * q)
        side = []
        for i in range(20):                                               # an egg: narrow at the middle of the nest, broad outside
            b = TAU * i / 20
            x = 21.0 - 16.0 * math.cos(b)
            w = 11.5 * math.sin(b) * (1.0 + 0.24 * (x - 21.0) / 16.0)
            side.append((x * math.cos(a) - w * math.sin(a), x * math.sin(a) + w * math.cos(a)))
        spots = [(x * math.cos(a) - w * math.sin(a), x * math.sin(a) + w * math.cos(a), 2.4) for x, w in ((27.0, 4.0), (20.0, -4.0), (31.0, -4.5), (14.0, 2.5))]
        shape(f, side, cx, cy, 1.0, "egg", 7.0, 3.6, holes=spots)
    rng = np.random.default_rng(5)
    got = []
    for _ in range(2600):
        a, r = rng.uniform(0, TAU), rng.uniform(42.0, 66.0)
        w = rng.uniform(5.0, 8.5)
        x, y = cx + 1.22 * r * math.cos(a), cy + 0.78 * r * math.sin(a)
        if math.hypot((x - cx) / 1.12, y - cy) < 39.0 or math.hypot(x, y) < 14.0 or y > 12.0 or any(math.hypot(x - u, y - v) < 0.62 * (w + k) for u, v, k in got):
            continue
        got.append((x, y, w))
        t = rng.uniform(0, math.pi)
        f.plate(at(x, y, rng.uniform(-3.0, 3.0)), W.unit(NEAR + at(rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3))), at(math.cos(t), math.sin(t)), (0.86 * w, 5.0, w), "pebble")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OnlyPretending": (only_pretending, "A killdeer dragging a wing to lead a fox away from its eggs.", "There is nothing the matter with that wing. Ask the fox in a minute, a long way from here. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
