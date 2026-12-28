#!/usr/bin/env python3
"""A jaguar with its jaws shut on the back of a caiman's head."""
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


def through_the_skull(seed=0):
    """A jaguar taking a caiman at the water's edge: the jaguar side on, heavy and short-legged, rings for spots, its
    front paws on the caiman's back and its jaws shut on the back of the caiman's head; the caiman below, long and low,
    ridged back and tail, its mouth thrown open, half in the water."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.88 * p + RIGHT * 2.0 + UP * -4.0, n, a, tuple(0.88 * v for v in s), part)
    ox, oy = -2.0, 30.0
    cat = ((0, 6), (-4, 16), (4, 25), (20, 29), (40, 26), (58, 28), (74, 24), (82, 12), (84, -2), (80, -12), (68, -16), (54, -7), (38, -10), (20, -12), (8, -8))
    head = ((4, 19), (-6, 26), (-18, 28), (-29, 23), (-38, 12), (-44, 2), (-43, -5), (-35, -6), (-26, -1), (-16, -3), (-4, 0), (4, 6))
    spots = tuple((x, y, 5.0) for x, y in ((12, 15), (28, 19), (22, 2), (42, 13), (57, 19), (54, 3), (72, 14), (71, -3)))
    shape(f, cat, ox, oy, 1.0, "jaguar", 5.0, 3.6, holes=spots)
    shape(f, head, ox, oy, 1.0, "jaguar head", 8.0, 3.6, holes=((-25, 12, 3.6),))
    for z in (6.0, -6.0):
        f.plate(at(ox - 9.0 + 0.4 * z, oy + 31.0, 1.4 * z), NEAR, at(0.2, 1.0), (8.0, 4.0, 9.0), "ear")
        chain(f, ((ox - 38, oy - 7, z), (ox - 34, oy - 18, z)), 4.0, 2.4, "fang", 4.0, step=4.4)
        s = 0.0 if z > 0 else 9.0
        chain(f, ((ox + 12 + s, oy - 6, 1.4 * z), (ox + 6 + s, oy - 22, 1.8 * z), (ox + 2 + s, oy - 38, 1.8 * z)), 11.0, 8.0, "fore leg", 8.0, step=5.6)
        chain(f, ((ox + 74 + s * 0.6, oy - 6, 1.4 * z), (ox + 66 + s * 0.6, oy - 26, 1.8 * z), (ox + 78 + s * 0.6, oy - 42, 1.8 * z), (ox + 74 + s * 0.6, oy - 62, 1.8 * z), (ox + 64 + s * 0.6, oy - 64, 1.8 * z)), 13.0, 7.0, "hind leg", 8.0, step=5.6)
    chain(f, ((ox + 82, oy + 16, 0), (ox + 96, oy + 24, 0), (ox + 98, oy + 42, 0), (ox + 88, oy + 54, 0)), 7.0, 6.0, "tail", 6.4, step=5.4)
    # the caiman: head up into the jaws, back ridged, tail along the ground
    B = [(-34.0, 16.0, 13.0), (-26.0, 4.0, 17.0), (-12.0, -8.0, 22.0), (6.0, -17.0, 25.0), (24.0, -22.0, 23.0), (42.0, -27.0, 17.0), (60.0, -32.0, 11.0), (80.0, -34.0, 6.0), (98.0, -32.0, 3.0)]
    L = []
    for i in range(33):
        q = i / 4.0
        k = min(int(q), 7)
        t = q - k
        L.append(tuple(B[k][m] * (1 - t) + B[k + 1][m] * t for m in range(3)))
    for i, (a, b) in enumerate(zip(L, L[1:])):
        u, v, h = at(a[0], a[1]), at(b[0], b[1]), 0.5 * (a[2] + b[2])
        d = W.unit(v - u)
        s = W.unit(np.cross(d, NEAR))
        s = s if s @ UP > 0 else -s
        l = float(np.linalg.norm(v - u)) * 0.94
        m = max(1, int(round(h / 5.0)))
        for k in range(m):
            f.plate(0.5 * (u + v) + s * h * ((k + 0.5) / m - 0.5), NEAR, d, (h / m * 0.9, 12.0 if h > 14 else 7.0, l), "caiman")
        if i % 2 == 0 and i > 3:
            f.plate(0.5 * (u + v) + s * (0.5 * h + 3.0), NEAR, W.unit(s + 0.4 * d), (4.4, 3.0, 7.0), "ridge")
    jaw = ((-34, 22), (-46, 27), (-62, 37), (-84, 46), (-87, 41), (-66, 27), (-50, 16), (-38, 10))
    low = ((-36, 12), (-48, 12), (-66, 10), (-88, 5), (-88, 0), (-64, 2), (-44, 3), (-32, 6))
    shape(f, jaw, 0.0, 0.0, 1.0, "upper jaw", 5.0, 3.8, holes=((-44, 21, 2.8),))
    shape(f, low, 0.0, 0.0, 1.0, "lower jaw", 5.0, 3.8)
    for m in range(6):
        for z in (5.0, -5.0):
            q = m / 5.0
            f.plate(at(-52.0 - 31.0 * q, 14.0 + 24.6 * q ** 1.05, z), NEAR, W.unit(at(0.35, -1.0)), (2.4, 2.4, 5.6), "tooth")
            f.plate(at(-50.0 - 33.0 * q, 15.0 - 5.6 * q, z), NEAR, UP, (2.4, 2.4, 5.6), "tooth")
    for x in (-8.0, 34.0):
        for z in (10.0, -10.0):
            y = -20.0 if x < 0 else -30.0
            chain(f, ((x, y, z), (x - 8, y - 6, 2 * z), (x - 6, -41, 2.4 * z)), 7.0, 5.0, "caiman leg", 5.0, step=5.0)
    for m in range(27):                                                    # the bank at the right, the water at the left
        x = -92.0 + 7.0 * m
        if x > -20.0:
            f.plate(at(x, -45.0 + 1.6 * math.sin(m), 0.0), UP, RIGHT, (46.0, 5.0, 6.6), "bank")
    for j in range(3):
        for m in range(11):
            x = -96.0 + 7.4 * m
            f.plate(at(x, -46.0 - 8.0 * j + 2.6 * math.sin(1.1 * m + j), 12.0 - 8.0 * j), NEAR, W.unit(at(1.0, 0.4 * math.cos(1.1 * m + j))), (2.8, 10.0, 6.8), "water")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ThroughTheSkull": (through_the_skull, "A jaguar with its jaws shut on the back of a caiman's head.", "Other cats go for the throat. This one goes for the lid. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
