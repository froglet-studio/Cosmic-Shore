#!/usr/bin/env python3
"""Inside an ant: a small brain, a thin pipe through its waist, a big stomach it shares and a small one it does not."""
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



def carries_lunch_for_everyone(seed=0):
    """What is inside an ant, seen from the side, facing right: only the edge of its three parts, and in them a small
    brain, a thin food pipe that runs back through the narrow waist, a big shared stomach full of drops, a small stomach of
    its own behind it, a long heart along the back and a bag of acid at the tail end."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + RIGHT * 4.0 + UP * 20.0, *a, **k)
    # outlines
    rim(f, ((54, 26), (62, 40), (78, 46), (94, 38), (100, 22), (96, 8), (84, 0), (66, 4), (56, 14)), "head", 4.8)
    chain(f, ((97, 10, 0), (110, 2, 0), (104, -9, 0)), 6.0, 3.6, "jaw", 5.0, step=5.0)
    rim(f, ((48, 26), (42, 38), (24, 42), (6, 32), (-6, 20), (-8, 10), (8, 4), (30, 2), (46, 12)), "middle", 4.8)
    rim(f, ((-14, 12), (-18, 28), (-25, 12)), "the narrow waist", 4.2, step=5.0)
    gaster = [(-66 + 38 * math.cos(a), 14 + 34 * math.sin(a) - 0.12 * 38 * math.cos(a)) for a in [TAU * i / 22 for i in range(22)]]
    rim(f, gaster, "hind part", 5.0)
    # legs and feelers
    for x, y, pts in ((36, 2, ((52, 16), (60, -46), (72, -88))), (20, 0, ((22, 14), (18, -50), (22, -92))), (4, 2, ((-14, 6), (-34, -52), (-46, -92)))):
        chain(f, [(x, y, 6)] + [(a, b, 8) for a, b in pts], 5.0, 3.2, "leg", 4.2, step=5.6)
    for z, d in ((5, 0), (-6, 9)):
        chain(f, ((80, 44, z), (72 + d, 78, z), (94 + d, 88, z), (107 + d, 72, z)), 3.6, 4.2, "elbowed feeler", 3.6, step=5.4)
    # inside
    shape(f, ((-8, -5), (-10, 3), (-3, 8), (0, 4), (4, 8), (10, 3), (8, -5)), 78, 32, 1.0, "small brain", 5.0, 3.0)
    f.plate(at(90, 22, 5), NEAR, UP, (6.0, 5.0, 8.0), "eye")
    chain(f, ((92, 8, 0), (70, 14, 0), (48, 18, 0), (24, 18, 0), (-4, 13, 0), (-24, 9, 0), (-34, 14, 0)), 3.6, 3.6, "thin food pipe", 3.6, step=5.4)
    crop = [(-55 + 17 * math.cos(a), 14 + 15 * math.sin(a)) for a in [TAU * i / 14 for i in range(14)]]
    rim(f, crop, "shared stomach", 3.4, step=5.0)
    for x, y in ((-62, 18), (-53, 20), (-46, 13), (-57, 9), (-49, 5), (-64, 9)):
        f.plate(at(x, y), NEAR, UP, (6.0, 5.0, 6.0), "drop of food")
    shape(f, ((-7, -5), (-8, 3), (0, 7), (7, 3), (6, -5)), -83, 14, 1.0, "its own small stomach", 5.0, 2.9)
    chain(f, ((-88, 6, 0), (-84, -6, 0), (-74, -8, 0), (-86, -13, 0)), 3.0, 3.0, "gut", 3.0, step=4.8)
    chain(f, ((-36, 36, 0), (-60, 43, 0), (-86, 36, 0)), 3.6, 3.6, "long heart", 3.4, step=6.4)
    shape(f, ((-9, 5), (6, 7), (10, 0), (4, -6), (-8, -5)), -60, -11, 1.0, "bag of acid", 5.0, 3.0)
    # ground
    chain(f, ((-92, -99, 0), (-20, -97, 0), (92, -99, 0)), 6.0, 6.0, "ground", 9.0, step=8.0)
    lit(f, clear=9.0, far=170.0)
    del f.plate
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "CarriesLunchForEveryone": (carries_lunch_for_everyone, "Inside an ant: a small brain, a thin pipe through its waist, a big stomach it shares and a small one it does not.", "Ask politely and it will spit some up. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
