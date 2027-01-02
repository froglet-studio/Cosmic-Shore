#!/usr/bin/env python3
"""Four plants that eat: a flytrap snapping, a pitcher with a beetle in its juice, a sundew with a stuck fly and a bladderwort sucking in a water flea."""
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




def stay_for_dinner(seed=0):
    """Four plants that eat, two above two: a flytrap's toothed jaws half shut on a fly; a pitcher cut open with a beetle
    afloat in its juice; a sundew paddle with its beaded hairs bent over a gnat; and a bladderwort's little bag under
    water, its trapdoor open and a water flea going in."""
    f = Figure()

    def fly(x, y, k=1.0, z=8.0):
        bar(f, at(x - 7 * k, y, z), at(x + 6 * k, y, z), 6.4 * k, 6.0, "fly", 4.6)
        orb(f, x + 9 * k, y, z, 3.4 * k, "fly")
        for d in (1.95, 2.6):
            bar(f, at(x, y + 2, z), at(x, y + 2, z) + at(math.cos(d), math.sin(d)) * 14 * k, 4.6 * k, 2.4, "fly's wing", 4.8)
        for a in (-1.9, -1.4, -0.9):
            bar(f, at(x, y - 3, z), at(x, y - 3, z) + at(math.cos(a), math.sin(a)) * 9 * k, 1.8, 2.0, "fly's leg", 4.6)
    # flytrap
    ox, oy = -58.0, 54.0
    for s in (-1.0, 1.0):
        shape(f, ((2, -18), (12, -20), (32, -8), (42, 10), (44, 24), (36, 22), (22, 8), (8, -4)), ox, oy, 1.0, "jaw", 7.0, 3.6, flip=s)
        for k in range(6):
            t = k / 5
            x, y, d = 13 + 29 * t, 3 + 22 * t, 2.25 - 0.45 * t
            bar(f, at(ox + s * x, oy + y, 4), at(ox + s * (x + 15 * math.cos(d)), oy + y + 15 * math.sin(d), 4), 2.4, 2.6, "long tooth", 5.0)
    fly(ox - 1, oy + 13, 0.9)
    chain(f, ((ox, oy - 20, 0), (ox - 1, oy - 30, 0), (ox, oy - 44, 0)), 5.0, 9.0, "winged stalk", 4.0, step=5.0)
    # pitcher
    ox, oy = 58.0, 50.0
    out = [(-14, 30), (-16, 14), (-20, -4), (-21, -22), (-14, -36), (0, -42), (14, -36), (21, -22), (20, -4), (16, 14), (14, 30)]
    rim(f, [(ox + x, oy + y) for x, y in out], "jug", 5.0, 9.0, closed=False, step=5.6)
    for s in (-1.0, 1.0):
        chain(f, ((ox + s * 14, oy + 31, 4), (ox + s * 21, oy + 33, 4), (ox + s * 23, oy + 28, 4)), 4.4, 4.0, "slippery lip", 8.0, step=4.6)
    shape(f, ((-16, 0), (-20, 8), (-8, 16), (12, 16), (24, 10), (16, 2)), ox + 4, oy + 44, 1.0, "lid", 5.0, 3.3)
    for r in range(3):
        for k in range(4 - (r == 2)):
            f.plate(at(ox - 11 + 7.4 * k + 3.4 * (r == 2), oy - 18 - 6.6 * r), NEAR, RIGHT, (4.0, 6.0, 6.4), "juice")
    orb(f, ox - 1, oy - 7, 3.0, 6.0, "drowning beetle")
    for s in (-1.0, 1.0):
        for d in (0.7, 0.1):
            bar(f, at(ox - 1 + s * 6, oy - 6, 3), at(ox - 1 + s * (6 + 7 * math.cos(d)), oy - 6 + 8 * math.sin(d), 3), 1.8, 2.0, "beetle's leg", 4.4)
    chain(f, ((ox - 1, oy - 45, 0), (ox + 14, oy - 48, 0), (ox + 32, oy - 40, 0), (ox + 42, oy - 20, 0), (ox + 42, oy + 4, 0)), 3.6, 3.6, "cord", 4.0, step=5.2)
    # sundew
    ox, oy = -58.0, -74.0
    n = 18
    shape(f, [(24 * math.cos(TAU * i / n), 19 * math.sin(TAU * i / n)) for i in range(n)], ox, oy, 1.0, "sundew paddle", 6.0, 3.8, holes=((-1, 3, 13.0),))
    for k in range(20):
        a = TAU * k / 20 + 0.1
        if abs((a - 1.5 * math.pi + math.pi) % TAU - math.pi) < 0.3:
            continue
        p = [(ox + 26 * math.cos(a), oy + 21 * math.sin(a)), (ox + 40 * math.cos(a), oy + 35 * math.sin(a))]
        bar(f, at(*p[0]), at(*p[1]), 1.9, 2.2, "hair", 5.0)
        orb(f, ox + 44 * math.cos(a), oy + 38.5 * math.sin(a), 0.0, 2.9, "sticky bead")
    chain(f, ((ox, oy - 21, 0), (ox + 2, oy - 34, 0), (ox - 2, oy - 48, 0)), 5.0, 5.0, "stalk", 4.0, step=5.0)
    fly(ox - 2, oy + 1, 1.0, 5.0)
    # bladderwort
    ox, oy = 60.0, -72.0
    out = [(28 * math.cos(a) - 8, 24 * math.sin(a)) for a in [math.pi * (0.2 + 1.62 * i / 18) for i in range(19)]]
    rim(f, [(ox + x, oy + y) for x, y in out], "little bag", 5.0, 9.0, closed=False, step=5.6)
    chain(f, ((ox + 15, oy + 15, 0), (ox + 6, oy + 8, 0), (ox - 2, oy + 4, 0)), 4.4, 3.6, "trapdoor swung in", 7.0, step=4.6)
    for d in (0.9, 0.55, 0.2):
        bar(f, at(ox + 17, oy + 16), at(ox + 17, oy + 16) + at(math.cos(d), math.sin(d)) * 19, 1.8, 2.2, "trigger hair", 5.0)
    shape(f, ((-9, -8), (-10, 4), (-2, 10), (8, 8), (13, 0), (6, -10)), ox + 31, oy + 0, 0.95, "water flea", 6.0, 2.9, holes=((6, 2, 2.1),))
    for d in (1.2, 1.9):
        bar(f, at(ox + 32, oy + 10), at(ox + 32, oy + 10) + at(math.cos(d), math.sin(d)) * 11, 1.8, 2.0, "feeler", 4.6)
    orb(f, ox - 15, oy - 9, 0.0, 5.0, "one caught before")
    chain(f, ((ox - 36, oy + 2, 0), (ox - 46, oy + 18, 0), (ox - 42, oy + 40, 0)), 3.0, 3.0, "stem", 3.6, step=5.2)
    for x, y, d in ((-46, 18, 2.6), (-44, 30, 0.5), (-43, 36, 2.4)):
        bar(f, at(ox + x, oy + y), at(ox + x, oy + y) + at(math.cos(d), math.sin(d)) * 14, 2.0, 2.2, "water weed", 5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "StayForDinner": (stay_for_dinner, "Four plants that eat: a flytrap snapping, a pitcher with a beetle in its juice, a sundew with a stuck fly and a bladderwort sucking in a water flea.", "The flowers are held well out of the way. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
