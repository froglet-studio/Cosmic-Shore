#!/usr/bin/env python3
"""Four ways to walk on water: a pond skater stands on it, a basilisk outruns it, a jacana uses lily pads and two grebes dance over it."""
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




def over_not_through(seed=0):
    """Four ways to walk on water, two above two: a pond skater standing on dimples, too light to break the skin; a basilisk
    lizard running upright on its hind legs with splashes behind; a jacana stepping over lily pads on its enormous toes; and
    two grebes rushing side by side, breast up, necks curved."""
    f = Figure()

    def water(ox, y, a, b, n):
        for k in range(n):
            f.plate(at(ox + a + (b - a) * (k + 0.5) / n, y + 1.2 * (-1) ** k), NEAR, RIGHT, (3.0, 12.0, (b - a) / n * 0.84), "water")
    # pond skater
    ox, oy = -58.0, 56.0
    chain(f, ((ox - 30, oy + 4, 0), (ox - 10, oy + 8, 0), (ox + 14, oy + 8, 0), (ox + 26, oy + 5, 0)), 7.0, 6.0, "pond skater", 7.0, step=5.4)
    f.plate(at(ox + 30, oy + 9, 3), NEAR, UP, (4.0, 5.0, 4.0), "eye")
    chain(f, ((ox + 28, oy + 8, 0), (ox + 38, oy + 16, 0), (ox + 48, oy + 14, 0)), 2.0, 1.6, "feeler", 2.0, step=5.0)
    feet = (((10, 4), (22, 24), (46, -16)), ((-2, 4), (-6, 28), (-22, -16)), ((-12, 4), (-30, 24), (-54, -16)), ((20, 3), (26, -6), (22, -16)))
    for p in feet:
        chain(f, [(ox + x, oy + y, 4) for x, y in p], 2.8, 2.0, "leg", 3.0, step=5.2)
        x = p[2][0]
        for s in (-1.0, 1.0):
            bar(f, at(ox + x + s * 3, oy - 22), at(ox + x + s * 11, oy - 18.5), 3.0, 12.0, "dimple", 5.0)
    water(ox, oy - 29, -62, 58, 11)
    # basilisk
    ox, oy = 62.0, 52.0
    shape(f, ((-14, -8), (-12, 4), (4, 20), (12, 24), (17, 16), (8, 2), (-4, -10)), ox, oy, 1.0, "basilisk", 6.0, 3.3)
    shape(f, ((-9, -4), (-10, 5), (-9, 14), (-1, 8), (8, 4), (15, 0), (14, -4), (2, -6)), ox + 17, oy + 28, 1.0, "head", 6.0, 2.9, holes=((1, 2, 2.1),))
    for k in range(4):
        bar(f, at(ox - 9 + 5 * k, oy + 9 + 5 * k), at(ox - 15 + 5 * k, oy + 17 + 5 * k), 4.0, 2.6, "crest", 4.6)
    chain(f, ((ox - 13, oy - 4, 0), (ox - 28, oy - 2, 0), (ox - 44, oy + 8, 0), (ox - 56, oy + 24, 0)), 5.4, 2.6, "tail", 4.0, step=5.2)
    chain(f, ((ox - 2, oy - 8, 4), (ox + 14, oy - 6, 5), (ox + 12, oy - 22, 5)), 4.4, 3.4, "hind leg", 4.4, step=4.8)
    chain(f, ((ox - 8, oy - 9, -4), (ox - 16, oy - 18, -4), (ox - 28, oy - 16, -4)), 4.4, 3.4, "hind leg", 4.4, step=4.8)
    for d in (-0.35, 0.05):
        bar(f, at(ox + 12, oy - 23, 5), at(ox + 12, oy - 23, 5) + at(math.cos(d), math.sin(d)) * 11, 2.4, 3.0, "long toe", 4.8)
    for z, y in ((5, 12), (-5, 16)):
        chain(f, ((ox + 13, oy + y, z), (ox + 23, oy + y - 6, z), (ox + 30, oy + y, z)), 3.2, 2.4, "arm", 3.0, step=4.4)
    for d in (1.9, 2.3, 2.7):
        for r in (13, 21):
            f.plate(at(ox - 22 + r * math.cos(d), oy - 24 + r * math.sin(d)), NEAR, at(math.cos(d), math.sin(d)), (2.4, 3.0, 4.6), "splash")
    water(ox, oy - 30, -54, 54, 10)
    # jacana
    ox, oy = -58.0, -72.0
    shape(f, ((-28, 4), (-16, 14), (2, 16), (14, 12), (18, 2), (6, -7), (-12, -5)), ox, oy, 1.0, "jacana", 6.0, 3.4)
    chain(f, ((ox + 14, oy + 9, 0), (ox + 19, oy + 22, 0), (ox + 20, oy + 32, 0)), 6.0, 5.0, "neck", 5.0, step=4.6)
    shape(f, ((-7, -5), (-6, 5), (1, 8), (8, 3), (8, -4)), ox + 22, oy + 37, 1.0, "head", 5.0, 2.8, holes=((2, 1, 2.1),))
    bar(f, at(ox + 31, oy + 36), at(ox + 42, oy + 33), 3.2, 3.4, "bill", 4.8)
    for hip, knee, foot in (((-2, -6), (-10, -16), (-16, -30)), ((6, -6), (14, -14), (24, -30))):
        chain(f, [(ox + x, oy + y, 0) for x, y in (hip, knee, foot)], 3.0, 2.6, "leg", 3.4, step=4.8)
        x, y = foot
        for dx, dy in ((17, 2), (15, 7), (-15, 2)):
            bar(f, at(ox + x, oy + y, 5), at(ox + x + dx, oy + y + dy, 5), 2.2, 2.6, "enormous toe", 5.0)
    for x, w in ((-22, 30), (28, 34)):
        bar(f, at(ox + x - w / 2 - 6, oy - 36), at(ox + x + w / 2 + 6, oy - 36), 4.0, 26.0, "lily pad", 7.0)
        bar(f, at(ox + x - w / 2 - 12, oy - 32), at(ox + x - w / 2 - 6, oy - 35), 3.4, 20.0, "turned up rim", 5.0)
        bar(f, at(ox + x + w / 2 + 6, oy - 35), at(ox + x + w / 2 + 12, oy - 32), 3.4, 20.0, "turned up rim", 5.0)
    # grebes
    ox, oy = 62.0, -74.0
    for dx, z in ((-26, 0.0), (18, 0.0)):
        cx = ox + dx
        shape(f, ((-14, -20), (-13, -4), (-4, 12), (6, 18), (12, 10), (10, -8), (2, -22)), cx, oy, 1.0, "grebe", 6.0, 3.3)
        chain(f, ((cx + 5, oy + 15, z), (cx - 2, oy + 27, z), (cx + 2, oy + 38, z), (cx + 9, oy + 44, z)), 5.0, 4.4, "curved neck", 4.4, step=4.4)
        shape(f, ((-7, -4), (-8, 5), (0, 7), (7, 3), (7, -3)), cx + 13, oy + 46, 1.0, "head", 5.0, 2.7, holes=((2, 1, 2.0),))
        bar(f, at(cx + 21, oy + 46), at(cx + 32, oy + 47), 2.6, 3.0, "bill", 4.8)
        chain(f, ((cx - 6, oy + 10, 5), (cx - 18, oy + 4, 5), (cx - 27, oy + 10, 5)), 5.4, 3.0, "wing held back", 3.0, step=5.0)
        for x in (-10, -1):
            chain(f, ((cx + x, oy - 23, 0), (cx + x + 5, oy - 31, 0)), 3.4, 3.0, "leg", 4.0, step=4.6)
        for d in (2.2, 2.7):
            for r in (12, 20):
                f.plate(at(cx - 12 + r * math.cos(d), oy - 33 + r * math.sin(d)), NEAR, at(math.cos(d), math.sin(d)), (2.4, 3.0, 4.6), "splash")
    water(ox, oy - 38, -56, 54, 10)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OverNotThrough": (over_not_through, "Four ways to walk on water: a pond skater stands on it, a basilisk outruns it, a jacana uses lily pads and two grebes dance over it.", "Three of them get wet feet if they stop. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
