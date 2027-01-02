#!/usr/bin/env python3
"""Four voices: a wolf howling, a cockerel crowing, a lion roaring and a stag bellowing, with the sound going out as bent lines."""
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




def heard_from_here(seed=0):
    """Four voices, two above two, each animal with its head up, its mouth open and three bent lines of sound going out: a
    wolf sitting to howl; a cockerel crowing, comb, wattle and a fountain of a tail; a lion roaring, a great mane round its
    face; and a stag bellowing with its antlers laid back."""
    f = Figure()

    def sound(x, y, d, r0=9.0):
        for k in range(3):
            r = r0 + 9.0 * k
            n = 3 + k
            for i in range(n):
                a = d + (i - (n - 1) / 2) * 5.6 / r * 1.0
                f.plate(at(x + r * math.cos(a), y + r * math.sin(a)), NEAR, at(-math.sin(a), math.cos(a)), (2.0, 3.0, 5.0), "sound")

    def legs(ox, oy, xs, top, low, w=5.0):
        for x, d in xs:
            chain(f, ((ox + x, oy + top, 0), (ox + x + d, oy + low, 0)), w, w * 0.8, "leg", 5.0, step=5.2)
    # wolf, sitting
    ox, oy = -58.0, 40.0
    shape(f, ((-22, -30), (-24, -16), (-14, 2), (-2, 20), (8, 30), (18, 24), (16, 6), (12, -12), (0, -30)), ox, oy, 1.0, "wolf", 6.0, 3.6)
    legs(ox, oy, ((13, 1),), -10, -32)
    shape(f, ((-8, -8), (-10, 4), (0, 12), (10, 26), (15, 24), (10, 10), (8, 0)), ox + 11, oy + 34, 1.0, "head", 5.0, 3.0)
    bar(f, at(ox + 21, oy + 36), at(ox + 32, oy + 48), 3.6, 5.0, "lower jaw", 4.8)
    bar(f, at(ox + 1, oy + 41), at(ox - 10, oy + 44), 4.4, 4.0, "ear", 4.8)
    chain(f, ((ox - 24, oy - 30, 0), (ox - 36, oy - 32, 0), (ox - 46, oy - 26, 0)), 6.0, 4.0, "tail", 5.0, step=5.0)
    sound(ox + 28, oy + 56, 1.0)
    # cockerel
    ox, oy = 52.0, 46.0
    shape(f, ((-20, 0), (-10, -16), (6, -18), (18, -4), (20, 14), (14, 30), (6, 30), (4, 14), (-8, 10), (-20, 14)), ox, oy, 1.0, "cockerel", 6.0, 3.6)
    shape(f, ((-7, -6), (-7, 5), (0, 9), (7, 5), (7, -5)), ox + 12, oy + 37, 1.0, "head", 5.0, 3.0)
    for d in (0.25, 0.75):
        bar(f, at(ox + 20, oy + 38), at(ox + 20, oy + 38) + at(math.cos(d), math.sin(d)) * 10, 3.0, 3.4, "bill", 4.6)
    for k in range(4):
        bar(f, at(ox + 3 + 4.6 * k, oy + 46 + (2 if k in (1, 2) else 0)), at(ox + 1 + 5.0 * k, oy + 54 + (3 if k in (1, 2) else 0)), 3.8, 3.4, "comb", 4.2)
    bar(f, at(ox + 18, oy + 30), at(ox + 18, oy + 21), 4.6, 4.0, "wattle", 4.6)
    for k in range(4):
        chain(f, ((ox - 18, oy + 10 - 3 * k, 0), (ox - 28 - 2 * k, oy + 32 - 7 * k, 0), (ox - 40 - 3 * k, oy + 30 - 10 * k, 0), (ox - 46 - 2 * k, oy + 14 - 10 * k, 0)), 4.4, 3.4, "tail feather", 3.0, step=5.2)
    for x in (-3, 5):
        bar(f, at(ox + x, oy - 20), at(ox + x + 1, oy - 34), 2.8, 3.4, "leg", 5.0)
        bar(f, at(ox + x - 4, oy - 36), at(ox + x + 8, oy - 36), 2.6, 4.0, "foot", 4.6)
    sound(ox + 27, oy + 46, 0.5)
    # lion
    ox, oy = -58.0, -76.0
    shape(f, ((-40, -10), (-42, 6), (-32, 14), (-8, 14), (4, 10), (4, -12), (-20, -12)), ox, oy, 1.0, "lion", 6.0, 3.8)
    n = 13
    for i in range(n):                                                    # mane
        a = TAU * i / n + 0.2
        if -0.75 < (a + math.pi) % TAU - math.pi < 0.55:
            continue
        o = at(ox + 14, oy + 14)
        bar(f, o + at(math.cos(a), math.sin(a)) * 13, o + at(math.cos(a), math.sin(a)) * 25, 6.0, 5.0, "mane", 5.0)
    shape(f, ((-10, -8), (-11, 6), (-3, 12), (6, 10), (18, 5), (18, -1), (6, -2), (4, -10)), ox + 14, oy + 14, 1.0, "face", 7.0, 3.1, holes=((3, 5, 2.3),))
    bar(f, at(ox + 21, oy + 3), at(ox + 31, oy - 2), 4.4, 6.0, "lower jaw", 4.8)
    for x in (24, 30):
        f.plate(at(ox + x, oy + 10, 3), NEAR, UP, (2.4, 3.0, 5.0), "tooth")
    legs(ox, oy, ((-36, -2), (-26, 1), (-8, 0), (1, 2)), -14, -32, 6.0)
    chain(f, ((ox - 44, oy + 6, 0), (ox - 54, oy - 4, 0), (ox - 58, oy - 20, 0)), 3.0, 3.0, "tail", 4.0, step=5.0)
    orb(f, ox - 59, oy - 25, 0.0, 4.4, "tail tuft")
    sound(ox + 32, oy + 5, 0.0)
    # stag
    ox, oy = 50.0, -78.0
    shape(f, ((-32, -8), (-34, 6), (-24, 13), (-2, 12), (10, 18), (20, 30), (28, 24), (22, 8), (12, -6), (-10, -8)), ox, oy, 1.0, "stag", 6.0, 3.8)
    shape(f, ((-7, -4), (-6, 6), (4, 12), (17, 18), (20, 14), (12, 5), (4, -3)), ox + 26, oy + 32, 1.0, "head", 5.0, 3.0)
    bar(f, at(ox + 35, oy + 32), at(ox + 45, oy + 38), 3.4, 5.0, "lower jaw", 4.6)
    for z, s in ((4.0, 1.0), (-4.0, 0.8)):
        A = [(ox + 21, oy + 40), (ox + 10, oy + 50), (ox - 8 * s, oy + 54), (ox - 24 * s, oy + 48)]
        chain(f, [(x, y, z) for x, y in A], 4.0, 3.0, "antler", 4.0, step=5.0)
        for i, (x, y) in enumerate(((ox + 14, oy + 46), (ox + 2 * s, oy + 52), (ox - 12 * s, oy + 53))):
            bar(f, at(x, y + 3, z), at(x - 6, y + 21 - 2 * i, z), 2.8, 3.0, "antler point", 5.0)
    legs(ox, oy, ((-29, -2), (-21, 1), (5, 0), (12, 1)), -10, -34, 4.4)
    sound(ox + 47, oy + 48, 0.55)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HeardFromHere": (heard_from_here, "Four voices: a wolf howling, a cockerel crowing, a lion roaring and a stag bellowing, with the sound going out as bent lines.", "All four are saying the same thing: mine. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
