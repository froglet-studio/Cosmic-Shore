#!/usr/bin/env python3
"""Four ways to stay in the air: an eagle soaring on warm air, a hummingbird hovering, a goose flapping and a flying squirrel gliding."""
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




def four_ways_up(seed=0):
    """Four ways to stay in the air, two above two: soar, an eagle with broad wings held flat in a rising spiral of warm air;
    hover, a hummingbird hung before a flower with its wings a blur; flap, a goose with one wing stroke drawn three times;
    and glide, a flying squirrel spread like a kite between two trees."""
    f = Figure()
    # eagle in a thermal
    ox, oy = -58.0, 56.0
    for s in (-1.0, 1.0):
        shape(f, [(s * x, y) for x, y in ((3, 8), (20, 13), (40, 12), (42, 2), (36, -4), (18, -6), (3, -6))], ox, oy + 12, 1.0, "wing", 4.0, 3.5)
        for k in range(5):
            d = 0.75 - 0.33 * k
            o = at(ox + s * 41, oy + 20 - 3.6 * k)
            bar(f, o, o + at(s * math.cos(d), math.sin(d)) * 14, 3.0, 2.4, "finger feather", 4.8)
    shape(f, ((-5, -12), (-6, 8), (-3, 17), (3, 17), (6, 8), (5, -12)), ox, oy + 12, 1.0, "eagle", 9.0, 3.0)
    orb(f, ox, oy + 33, 2.0, 4.4, "head")
    for k in range(5):
        d = -math.pi / 2 + 0.24 * (k - 2)
        bar(f, at(ox, oy + 1), at(ox, oy + 1) + at(math.cos(d), math.sin(d)) * 19, 4.4, 2.6, "tail", 5.0)
    for x, y0 in ((-32, -44), (0, -50), (32, -44)):                      # warm air going up
        chain(f, [(ox + x + 5 * math.sin(1.3 * i), oy + y0 + 6.2 * i, 0) for i in range(6)], 3.0, 2.6, "rising air", 3.4, step=5.4)
        x1, y1 = ox + x + 5 * math.sin(6.5), oy + y0 + 34
        for s in (-1.0, 1.0):
            bar(f, at(x1, y1 + 5), at(x1 + s * 9, y1 - 3), 3.0, 3.4, "rising air", 4.8)
    # hummingbird
    ox, oy = 56.0, 56.0
    shape(f, ((-14, -20), (-9, -4), (-6, 8), (2, 14), (9, 8), (8, -4), (0, -14)), ox, oy, 1.0, "hummingbird", 6.0, 3.0)
    shape(f, ((-7, -5), (-7, 4), (0, 8), (7, 4), (7, -3)), ox + 6, oy + 18, 1.0, "head", 6.0, 2.7, holes=((1, 2, 2.0),))
    bar(f, at(ox + 14, oy + 19), at(ox + 36, oy + 21), 2.0, 2.4, "long bill", 5.0)
    for k in range(3):
        bar(f, at(ox - 11, oy - 17), at(ox - 18 + 5 * k, oy - 36), 3.6, 2.6, "tail", 5.0)
    for k in range(7):
        d = 1.75 + 0.27 * k
        o = at(ox - 5, oy + 6)
        bar(f, o + at(math.cos(d), math.sin(d)) * 8, o + at(math.cos(d), math.sin(d)) * 38, 2.4 + 0.4 * (k % 2), 2.0, "blur of wings", 5.6)
    for s in (-1.0, 0.0, 1.0):
        chain(f, ((ox + 52, oy + 22 + 3 * s, 4 * s), (ox + 44, oy + 22 + 6 * s, 5 * s), (ox + 38, oy + 22 + 14 * s, 7 * s)), 5.0, 4.0, "trumpet flower", 3.0, step=4.8)
    chain(f, ((ox + 54, oy + 22, 0), (ox + 62, oy + 14, 0), (ox + 62, oy - 10, 0), (ox + 58, oy - 34, 0)), 3.4, 3.4, "stem", 4.0, step=5.4)
    for y, s in ((-6, -1), (-20, 1)):
        bar(f, at(ox + 61, oy + y), at(ox + 61 + s * 14, oy + y + 7), 5.0, 2.6, "leaf", 5.0)
    # goose, one stroke
    ox, oy = -58.0, -72.0
    shape(f, ((-28, 2), (-14, 9), (4, 10), (16, 6), (20, 0), (8, -8), (-12, -7)), ox, oy, 1.0, "goose", 8.0, 3.4)
    chain(f, ((ox + 19, oy + 2, 0), (ox + 32, oy + 6, 0), (ox + 44, oy + 8, 0)), 4.6, 4.0, "long neck", 5.0, step=4.8)
    orb(f, ox + 49, oy + 10, 0.0, 4.4, "head")
    bar(f, at(ox + 53, oy + 9), at(ox + 61, oy + 7), 3.0, 3.4, "bill", 4.4)
    bar(f, at(ox - 28, oy + 2), at(ox - 40, oy + 3), 6.0, 4.0, "tail", 5.0)
    for s, k in ((1.0, 1.0), (-1.0, 0.85)):                             # the wing at the top and at the bottom of its stroke
        shape(f, [(k * x, s * k * y) for x, y in ((-14, 6), (-26, 26), (-28, 46), (-20, 52), (-6, 40), (10, 20), (12, 6))], ox + 2, oy, 1.0, "wing, up and down", 4.0 if s > 0 else 9.0, 3.6)
    # flying squirrel
    ox, oy = 58.0, -70.0
    shape(f, ((-7, -18), (-24, -26), (-26, -20), (-18, 0), (-28, 18), (-22, 24), (-7, 16), (7, 16), (22, 24), (28, 18), (18, 0), (26, -20), (24, -26), (7, -18)), ox, oy, 1.0, "flying squirrel's sail", 4.0, 3.6)
    shape(f, ((-8, -6), (-8, 5), (0, 10), (8, 5), (8, -6)), ox, oy + 24, 1.0, "head", 7.0, 2.8, holes=((-3.4, 1, 1.9), (3.4, 1, 1.9)))
    for s in (-1.0, 1.0):
        orb(f, ox + s * 8, oy + 32, 0.0, 2.8, "ear")
    shape(f, ((-6, 0), (-7, -14), (-5, -26), (5, -26), (7, -14), (6, 0)), ox, oy - 20, 1.0, "flat tail", 4.0, 3.2)
    for s, y0, y1 in ((-1.0, -44, 40), (1.0, -44, 40)):
        chain(f, ((ox + s * 48, oy + y0, 0), (ox + s * 46, oy, 0), (ox + s * 48, oy + y1, 0)), 8.0, 7.0, "tree trunk", 8.0, step=6.4)
        for y, d in ((26, 0.6), (4, 0.5), (-18, 0.7)):
            bar(f, at(ox + s * 50, oy + y), at(ox + s * (50 + 14 * math.cos(d)), oy + y + 14 * math.sin(d)), 3.4, 4.0, "branch", 5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourWaysUp": (four_ways_up, "Four ways to stay in the air: an eagle soaring on warm air, a hummingbird hovering, a goose flapping and a flying squirrel gliding.", "Only one of them cannot take off. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
