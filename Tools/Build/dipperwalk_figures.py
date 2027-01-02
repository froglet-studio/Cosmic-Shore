#!/usr/bin/env python3
"""A dipper on its stone, and walking along the bed of the stream."""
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


def walks_on_the_bottom(seed=0):
    """A dipper, the songbird that walks under water: a stream cut through from the side; above the surface the round
    stub-tailed bird bobbing on a wet stone, below it the same bird on the stream bed among the pebbles, head down and
    leaning into the current, a grub in its beak and a string of bubbles going up."""
    f = Figure()
    bird = ((-36, 12), (-26, 14), (-20, 21), (-10, 24), (-1, 20), (8, 14), (20, 9), (28, 10), (37, 17), (40, 11), (32, 0), (24, -10), (12, -17), (-4, -18), (-14, -12), (-20, -2), (-26, 7))
    def dipper(cx, cy, k, turn, feet):
        c, s = math.cos(turn), math.sin(turn)
        def p(x, y):
            return (cx + k * (c * x - s * y), cy + k * (s * x + c * y))
        shape(f, [(c * x - s * y, s * x + c * y) for x, y in bird], cx, cy, k, "dipper", 10.0, 4.2,
              holes=((c * -15 - s * 14, s * -15 + c * 14, 4.2 / k),))
        for g in (1.0, -1.0):                                             # the folded wing, standing off the side
            for m in range(4):
                x, y = p(2.0 + 8.0 * m, 2.0 + 0.6 * m)
                f.plate(at(x, y, g * 15.0), NEAR * g, at(math.cos(turn - 0.05), math.sin(turn - 0.05)), (k * (15.0 - 2.6 * m), 2.6, k * 7.4), "wing")
        for (x0, x1, y1), z in zip(feet, (5.0, -5.0)):
            a = p(x0, -14.0)
            chain(f, ((a[0], a[1], z), (x1, y1 + 2.0, z)), 3.6, 3.0, "leg", 3.6, step=4.6)
            for d in (-9.0, -5.0, 5.0):
                f.plate(at(x1 + d * 0.9, y1, z + (2.0 if d < -5 else 0.0)), NEAR, RIGHT, (2.6, 4.0, 7.0), "toe")
    def stone(cx, cy, a, b, part="stone"):
        for lat in (0.0, 0.5, -0.5, 1.0, -1.0):
            n = max(6, round(TAU * a * math.cos(lat) / 9.0))
            for i in range(n):
                t = TAU * i / n
                o = at(math.cos(t) * math.cos(lat), math.sin(t) * math.cos(lat), math.sin(lat))
                q = at(a * o[0] if False else a * math.cos(t) * math.cos(lat), b * math.sin(t) * math.cos(lat), 0.8 * a * math.sin(lat))
                nrm = W.unit(at(math.cos(t) * math.cos(lat) / a, math.sin(t) * math.cos(lat) / b, math.sin(lat) / (0.8 * a)))
                f.plate(at(cx, cy) + q, nrm, W.unit(np.cross(nrm, NEAR + UP * 0.01)), (0.42 * a + 2.0, 3.0, TAU * math.hypot(a * math.sin(t), b * math.cos(t)) * math.cos(lat) / n * 0.9 + 0.8), part)
    # the surface, broken by the stone
    for m in range(27):
        x = -91.0 + 7.0 * m
        if 20.0 < x < 72.0:
            continue
        f.plate(at(x, 30.0 + 2.6 * math.sin(0.11 * x), 0.0), W.unit(at(-0.28 * math.cos(0.11 * x), 1.0)), RIGHT, (34.0, 3.0, 6.6), "surface")
    stone(46.0, 26.0, 27.0, 19.0, "wet stone")
    dipper(46.0, 74.0, 0.95, 0.12, ((-2.0, 40.0, 47.0), (6.0, 53.0, 47.0)))
    # the bed
    for m in range(26):
        f.plate(at(-90.0 + 7.2 * m, -100.0, 0.0), UP, RIGHT, (32.0, 5.0, 6.8), "bed")
    for x, a, b in ((-78.0, 13.0, 10.0), (62.0, 17.0, 13.0), (84.0, 9.0, 8.0), (-52.0, 8.0, 6.0), (40.0, 8.0, 6.5)):
        stone(x, -97.0 + b, a, b)
    dipper(-6.0, -52.0, 1.12, 0.62, ((0.0, -10.0, -95.0), (8.0, 12.0, -95.0)))
    c, s = math.cos(0.62), math.sin(0.62)
    bx, by = -6.0 + 1.12 * (c * -38 - s * 12), -52.0 + 1.12 * (s * -38 + c * 12)
    for i in range(4):                                                    # the grub in its beak
        a = -0.9 + 0.5 * i
        f.plate(at(bx - 2.0 + 9.0 * math.sin(a), by - 2.0 - 6.0 * math.cos(a), 4.0), NEAR, W.unit(at(math.cos(a), math.sin(a))), (4.0, 4.0, 4.6), "grub")
    for x, y, r in ((-40.0, -40.0, 3.4), (-46.0, -26.0, 4.2), (-41.0, -11.0, 5.0), (-48.0, 5.0, 5.8), (-24.0, -14.0, 3.6), (-28.0, 8.0, 4.4)):
        for k in range(8):
            a = TAU * k / 8
            f.plate(at(x + r * math.cos(a), y + r * math.sin(a)), NEAR, W.unit(at(-math.sin(a), math.cos(a))), (1.8, 2.4, TAU * r / 8 * 0.9), "bubble")
    for y, x0, x1 in ((-20.0, 34.0, 84.0), (-44.0, 44.0, 88.0), (-66.0, -88.0, -52.0), (-8.0, -88.0, -60.0)):   # the current
        n = round((x1 - x0) / 7.0)
        chain(f, [(x0 + (x1 - x0) * i / 8.0, y + 2.6 * math.sin(i * 0.9), 0.0) for i in range(9)], 2.2, 2.2, "current", 2.4, step=6.4)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WalksOnTheBottom": (walks_on_the_bottom, "A dipper on its stone, and walking along the bed of the stream.", "It is a songbird, more or less a wren. It walks into the river as if nobody had told it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
