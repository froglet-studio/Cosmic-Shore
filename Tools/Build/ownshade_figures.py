#!/usr/bin/env python3
"""A heron under its own umbrella, and a hill that breathes."""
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


def draught(f, a, b, part):
    """A broad arrow of moving air: a shaft and two long barbs."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 11.0, 6.4, 4.0, part, 7.0)
    f.plate(b - d * 5.0, NEAR, d, (6.0, 4.0, 10.0), part)
    for s in (-1.0, 1.0):                                                # each barb runs back from the very tip
        f.plate(b - d * 9.0 + e * 9.0 * s, NEAR, W.unit(d - e * 1.0 * s), (6.4, 4.0, 19.0), part)


def brings_its_own_shade():
    """How a black heron fishes, in two pictures one over the other: above, the heron standing in shallow water, long neck out, looking for fish that keep away; below, it has thrown both wings forward over its head into a closed round umbrella that touches the water, only its legs showing, and the small fish swim into the shade under it."""
    f = Figure()
    def water(y):
        for i in range(14):
            f.plate(at(-84.0 + 13.0 * i, y + 0.8 * math.sin(2.0 * i)), UP, RIGHT, (44.0, 6.0, 12.2), "water")
    def fish(x, y, g, z=10.0):
        for dx, h in ((-4.6, 4.6), (0.0, 7.0), (4.6, 5.0)):
            f.plate(at(x + g * dx, y, z), NEAR, UP, (4.2, 5.0, h), "fish")
        f.plate(at(x - g * 9.6, y, z), NEAR, UP, (3.2, 3.0, 8.0), "fish")
    def legs(x, y, h):
        for dx, z in ((-4.0, 5.0), (5.0, -5.0)):
            chain(f, ((x + dx, y + h), (x + dx + 2.0, y + h * 0.5), (x + dx, y)), 3.6, 3.2, "leg", 3.4, z=z)
    water(22.0)
    legs(-20.0, 25.0, 24.0)
    for dx, b, u in ((-30.0, 6.0, 12.0), (-24.0, 3.0, 14.0), (-18.0, 0.0, 17.0), (-12.0, -2.0, 20.0), (-6.0, -2.0, 22.0), (0.0, -1.0, 24.0), (6.0, 2.0, 25.0), (12.0, 8.0, 26.0)):
        f.plate(at(-20.0 + dx, 50.0 + (b + u) / 2), NEAR, UP, (5.7, 18.0, u - b), "heron")
    chain(f, ((-6.0, 70.0), (4.0, 80.0), (2.0, 92.0), (12.0, 101.0)), 8.0, 6.0, "neck", 7.0)
    for dx, h in ((0.0, 9.0), (6.0, 9.0), (12.0, 6.6)):
        f.plate(at(16.0 + dx, 101.0 - 0.5 * dx), NEAR, UP, (5.6, 8.0, h), "head")
    chain(f, ((31.0, 94.0), (54.0, 84.0)), 3.8, 2.6, "bill", 3.8)
    f.plate(at(21.0, 101.4, 5.6), NEAR, UP, (3.4, 3.0, 3.4), "eye")
    for x, y, g in ((60.0, 38.0, 1.0), (82.0, 33.0, 1.0), (74.0, 48.0, 1.0)):
        fish(x, y, g)
    water(-96.0)
    O = at(-6.0, -84.0)                                                  # the umbrella, long feathers hanging all round from a low crown
    for row, (r0, r1, y0, y1, n) in enumerate(((10.0, 34.0, 62.0, 52.0, 8), (32.0, 54.0, 52.0, 26.0, 13), (52.0, 60.0, 27.0, 0.0, 16))):
        for i in range(n):
            a = TAU * (i + 0.5 * (row % 2)) / n
            o = at(math.cos(a), 0.0, 0.62 * math.sin(a))
            p, q = O + o * r0 + UP * y0, O + o * r1 + UP * y1
            if row == 2 and math.sin(a) > 0.35:                          # open to you in front, so that the shade can be looked into
                continue
            d = q - p
            L = float(np.linalg.norm(d))
            t = W.unit(at(-math.sin(a), 0.0, 0.62 * math.cos(a)))
            f.plate((p + q) / 2, W.unit(np.cross(t, d)), W.unit(d), ((12.0, 16.0, 17.0)[row], 4.0, L * 0.96), "wing")
    for m in range(2):
        f.plate(O + UP * (62.0 + 2.0 * m) + RIGHT * (6.0 - 12.0 * m), UP, RIGHT, (14.0, 5.0, 11.0), "wing")
    legs(-22.0, -93.0, 34.0)
    chain(f, ((-14.0, -56.0), (4.0, -62.0), (18.0, -76.0)), 5.0, 2.8, "bill", 4.0, z=2.0)
    fish(4.0, -86.0, -1.0, 16.0)
    fish(74.0, -84.0, -1.0)
    fish(94.0, -76.0, -1.0)
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def breathes_all_day():
    """How a termite hill keeps cool, cut down the middle: a tall spired hill of earth with one wide chimney from top to bottom, warm air going up it in arrows and out at the top, cool air drawn in low at both sides, and at the foot, under the ground, the round nest with its floors and the big queen lying in the middle of it."""
    f = Figure()
    for g in (-1.0, 1.0):                                                # the walls, upright flutes of earth either side of the chimney, lifted clear of the way in
        for i, h in enumerate((84.0, 90.0, 70.0, 50.0, 56.0, 28.0) if g > 0 else (92.0, 80.0, 74.0, 42.0, 24.0, 34.0)):
            x = g * (21.0 + 9.0 * i)
            y0 = -27.0 if i < 4 else -38.0
            n = max(1, round((h - y0) / 34.0))
            for m in range(n):
                q = (m + 0.5) / n
                f.plate(at(x + g * -0.5 * m, y0 + (h - y0) * q, 3.0 * math.sin(1.9 * i + g)), NEAR, UP, (8.6 - (1.6 if m == n - 1 and n > 1 else 0.0), 36.0 - 7.0 * m, (h - y0) / n * 0.97), "earth")
    for i in range(14):                                                  # the ground, cut, with the nest's round room in it
        x = -84.0 + 13.0 * i
        deep = 0.0 if abs(x) > 50.0 else 46.0 * math.sqrt(max(0.0, 1.0 - (x / 52.0) ** 2))
        lo, hi = -68.0 - deep / 2.0, -68.0 + deep / 2.0 + 2.0
        for u, v in ((-110.0, lo), (hi, -40.0)):
            if v - u > 4.0 and not (abs(x) < 14.0 and u > lo):
                f.plate(at(x, (u + v) / 2, -4.0), NEAR, UP, (12.4, 40.0, v - u), "ground")
    for x in (-30.0, -20.0, 20.0, 30.0):                                 # floors
        for y in (-60.0, -76.0):
            f.plate(at(x, y - 0.0, 2.0), UP, RIGHT, (16.0, 3.2, 9.2), "floor")
    for m, (dx, h) in enumerate(((-17.0, 7.0), (-11.0, 13.0), (-5.0, 16.0), (1.0, 17.0), (7.0, 16.0), (13.0, 12.0))):
        f.plate(at(dx, -72.0, 8.0), NEAR, UP, (5.6, 12.0, h), "queen")
    f.plate(at(20.6, -72.0, 8.0), NEAR, UP, (7.0, 7.0, 8.0), "queen")
    for g in (-1.0, 1.0):
        chain(f, ((23.0, -72.0 + 2.0 * g), (29.0, -72.0 + 7.0 * g)), 2.2, 2.0, "queen", 2.2, z=9.0)
    for a, b in (((0.0, 24.0, 6.0), (0.0, 56.0, 6.0)), ((0.0, 72.0, 6.0), (0.0, 114.0, 6.0))):
        draught(f, a, b, "warm")
    for g in (-1.0, 1.0):
        draught(f, (g * 108.0, -20.0, 8.0), (g * 76.0, -29.0, 8.0), "cool")
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BringsItsOwnShade": (brings_its_own_shade, "How a black heron fishes: standing in the shallows, then its wings thrown over its head like an umbrella.", "Fish like a shady spot. Each element is its own plant."),
    "BreathesAllDay": (breathes_all_day, "A termite hill cut down the middle: cool air in at the foot, warm air up the chimney, the queen below.", "Built by a million who have never seen it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
