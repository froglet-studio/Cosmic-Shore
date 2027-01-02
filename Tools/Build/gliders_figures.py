#!/usr/bin/env python3
"""Four that glide without wings: a flying squirrel, a lizard on its ribs, a frog on its feet and a snake."""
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



def nobody_flaps(seed=0):
    """Four animals that glide without wings, seen from above with their limbs spread, two over two: a flying
    squirrel, a square of skin with a leg at each corner and a flat furry tail; a flying lizard with a round fan on each
    side held out by its ribs; a flying frog with four huge webbed feet; and a flying snake, a flattened ribbon in an S."""
    f = Figure()
    # squirrel
    ox, oy = -58.0, 60.0
    for s in (-1.0, 1.0):
        shape(f, ((0.6, 22), (9, 23), (25, 25), (38, 34), (42, 31), (35, 14), (33, -4), (36, -22), (31, -26), (18, -21), (0.6, -23)), ox, oy, 1.0, "cape of skin", 3.0, 4.4, flip=s)
        chain(f, ((ox + s * 40, oy + 34, 0), (ox + s * 46, oy + 40, 0)), 5.0, 6.0, "hand", 4.0, step=5.0)
        chain(f, ((ox + s * 34, oy - 26, 0), (ox + s * 39, oy - 33, 0)), 5.0, 6.0, "foot", 4.0, step=5.0)
        shape(f, ((-4, 0), (-5, 6), (0, 10), (5, 6), (4, 0)), ox + s * 9, oy + 43, 1.0, "ear", 2.0, 2.7)
    shape(f, ((-10, 0), (-13, 10), (-10, 19), (-3, 27), (3, 27), (10, 19), (13, 10), (10, 0)), ox, oy + 25, 1.0, "head", 1.0, 2.9, holes=((-7, 15, 2.8), (7, 15, 2.8)))
    shape(f, ((-4, 0), (-10, -12), (-10, -34), (-5, -45), (5, -45), (10, -34), (10, -12), (4, 0)), ox, oy - 25, 1.0, "flat furry tail", 5.0, 3.4)
    # lizard
    ox, oy = 58.0, 60.0
    shape(f, ((-7, 30), (-9, 38), (-5, 48), (0, 54), (5, 48), (9, 38), (7, 30), (8, 20), (7, -14), (4, -24), (-4, -24), (-7, -14), (-8, 20)), ox, oy, 1.0, "slim body", 6.0, 3.0)
    for s in (-1.0, 1.0):
        tips = []
        for i in range(6):
            a = 0.62 - 0.26 * i
            r = 42 - 1.6 * (i - 2) ** 2
            y0 = 19 - 6.4 * i
            tip = (ox + s * (8 + r * math.cos(a)), oy + y0 + r * math.sin(a) * 0.8)
            chain(f, ((ox + s * 9, oy + y0, 0), (*tip, 0)), 3.4, 2.6, "rib that holds the fan", 3.0, step=5.6)
            tips.append(tip)
        rim(f, tips, "edge of the fan", 3.4, 3.4, closed=False, step=5.2)
        chain(f, ((ox + s * 8, oy + 27, 0), (ox + s * 24, oy + 38, 0), (ox + s * 21, oy + 50, 0)), 4.4, 3.4, "front leg", 3.8, step=5.0)
        chain(f, ((ox + s * 5, oy - 21, 0), (ox + s * 21, oy - 29, 0), (ox + s * 25, oy - 41, 0)), 4.4, 3.4, "back leg", 3.8, step=5.0)
    chain(f, ((ox, oy - 26, 0), (ox + 3, oy - 44, 0), (ox - 4, oy - 60, 0)), 5.0, 2.2, "thin tail", 4.0, step=5.2)
    # frog
    ox, oy = -58.0, -62.0
    shape(f, ((-15, -20), (-18, -2), (-19, 14), (-12, 28), (0, 33), (12, 28), (19, 14), (18, -2), (15, -20), (0, -26)), ox, oy, 1.0, "frog's body", 1.0, 3.5, holes=((-10, 20, 3.4), (10, 20, 3.4)))
    for s in (-1.0, 1.0):
        for y0, elbow, foot, up in ((10, (31, 6), (36, 24), 1.0), (-18, (34, -14), (32, -34), -1.0)):
            chain(f, ((ox + s * 17, oy + y0, 0), (ox + s * elbow[0], oy + elbow[1], 0), (ox + s * foot[0], oy + foot[1], 0)), 6.4, 4.8, "leg", 5.0, step=5.0)
            rays = []
            for k in range(4):
                a = up * (0.35 + 0.52 * k)
                tip = (ox + s * (foot[0] + 26 * math.cos(a)), oy + foot[1] + 26 * math.sin(a))
                chain(f, ((ox + s * foot[0], oy + foot[1], 1), (*tip, 1)), 3.2, 3.6, "toe", 3.0, step=4.8)
                rays.append(tip)
            rim(f, rays, "web between the toes", 6.4, 2.8, closed=False, step=5.0)
    # snake
    ox, oy = 58.0, -66.0
    pts = [(ox + 30 * math.sin(2.55 * math.pi * t + 0.2) * (1 - 0.25 * t), oy + 46 - 92 * t, 0) for t in [i / 40.0 for i in range(41)]]
    chain(f, pts, 11.0, 5.0, "flattened snake", 4.0, step=4.8)
    hx, hy = pts[0][0], pts[0][1]
    shape(f, ((-6, 0), (-8, 7), (-4, 15), (4, 15), (8, 7), (6, 0)), hx + 1, hy + 1, 1.0, "head", 4.0, 2.7)
    for s in (-1.0, 1.0):
        chain(f, ((hx + 1, hy + 18, 0), (hx + 1 + s * 4, hy + 26, 0)), 2.0, 1.6, "forked tongue", 2.0, step=4.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NobodyFlaps": (nobody_flaps, "Four that glide without wings: a flying squirrel, a lizard on its ribs, a frog on its feet and a snake.", "Falling, with opinions. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
