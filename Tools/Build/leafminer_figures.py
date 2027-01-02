#!/usr/bin/env python3
"""A leaf miner's tunnel winding through a leaf, thin at the start and wide where the grub is now, and the moth to come."""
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




def strip(f, ox, y, part="ground", w=44.0):
    chain(f, ((ox - w, y - 1, 0), (ox, y + 1, 0), (ox + w, y - 1, 0)), 5.0, 5.0, part, 10.0, step=7.0)


def legs(f, ox, oy, xs, top, w, part="leg"):
    """Legs from the height top down to the ground, near ones in front and far ones behind."""
    for k, x in enumerate(xs):
        z = 7 if k % 2 else -7
        chain(f, ((ox + x, oy + top, z), (ox + x - 1, oy + 0.5 * top, z), (ox + x + 1, oy + 5, z)), w, 0.8 * w, part, 0.8 * w, step=5.2)


def beast(f, ox, oy, pts, part, eye=None, r=4.4, step=3.6, deep=1.0):
    """A whole outline filled in, with a hole for an eye and a lone tile in it."""
    shape(f, pts, ox, oy, 1.0, part, deep, step, holes=((eye[0], eye[1], r),) if eye else ())
    if eye:
        f.plate(at(ox + eye[0], oy + eye[1], 3), NEAR, UP, (3.3, 4.0, 3.3), "eye")


def eats_its_own_road():
    """A leaf with a leaf miner in it: one broad pointed leaf filling the picture, veined, and through its green a pale winding tunnel left dark, that starts as thin as a thread near the stalk, runs in waves above the middle vein toward the tip, crosses it, comes back in waves below and grows wider all the way; in its wide end the small grub itself, ringed, with a line of droppings behind it down the middle of the tunnel; beside the leaf at the upper right the tiny moth it will be."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + RIGHT * -6 + UP * -74, *a, **k)
    H = lambda x: 58 * math.sin(math.pi * min(1.0, max(0.0, (x + 92) / 184)) ** 0.82) ** 0.85
    path = []
    K = [(-76, 10), (-64, 20), (-50, 28), (-40, 16), (-28, 14), (-16, 36), (-2, 44), (10, 26), (22, 14), (34, 30), (48, 28), (58, 12), (56, -8), (42, -20), (28, -34), (12, -26), (0, -18), (-14, -34), (-28, -42), (-42, -28)]
    for a in range(len(K) - 1):
        p0, p1, p2, p3 = K[max(0, a - 1)], K[a], K[a + 1], K[min(len(K) - 1, a + 2)]
        for i in range(10):
            u = i / 10
            path.append(tuple(0.5 * (2 * p1[c] + (p2[c] - p0[c]) * u + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * u * u + (3 * p1[c] - p0[c] - 3 * p2[c] + p3[c]) * u ** 3) for c in (0, 1)))
    path.append(K[-1])
    wide = lambda i: 2.8 + 5.6 * i / len(path)
    s = 4.3
    for i in range(-22, 23):
        for j in range(-14, 15):
            x, y = i * s, j * s
            if abs(y) > H(x) - 3.0 or abs(y) < 2.2:
                continue
            if any((x - p[0]) ** 2 + (y - p[1]) ** 2 < wide(k) ** 2 for k, p in enumerate(path)):
                continue
            f.plate(at(x, y), NEAR, UP, (s * 0.93, 4.0, s * 0.93), "green of the leaf")
    E = [(x, H(x)) for x in range(-90, 93, 7)]
    chain(f, [(x, y + 1, 0) for x, y in E] + [(97, 0, 0)] + [(x, -y - 1, 0) for x, y in E[::-1]], 3.4, 3.4, "edge of the leaf", 6.0, step=5.2)
    chain(f, ((-112, -10, 0), (-102, -3, 0), (-90, 0, 0)), 5.0, 4.4, "stalk", 6.0, step=4.8)
    chain(f, ((-90, 0, 2), (92, 0, 2)), 3.6, 2.0, "middle vein", 6.0, step=5.2)
    for i in range(6, len(path) - 14, 7):
        p = path[i]
        f.plate(at(p[0], p[1], -1), NEAR, UP, (1.9, 2.4, 1.9), "dropping")
    n = len(path)
    for k in range(6):
        p, q = path[n - 12 + 2 * k], path[min(n - 1, n - 11 + 2 * k)]
        d = W.unit(RIGHT * (q[0] - p[0]) + UP * (q[1] - p[1]))
        f.plate(at(p[0], p[1], 5), NEAR, d, (8.4 if k < 5 else 6.0, 7.0, 3.4), "grub")
    # the moth
    mx, my = 62.0, 88.0
    f.plate(at(mx, my, 3), NEAR, UP, (4.0, 4.6, 15.0), "moth")
    f.plate(at(mx, my + 10, 3), NEAR, UP, (4.6, 4.6, 4.0), "moth")
    for q in (-1, 1):
        for a, L, w in ((24, 20, 9), (-24, 15, 8)):
            d = W.unit(RIGHT * q * math.cos(math.radians(a)) + UP * math.sin(math.radians(a)))
            f.plate(at(mx + 2.4 * q, my + (4 if a > 0 else -3)) + d * L / 2, NEAR, d, (w, 2.0, L), "wing of the moth")
        chain(f, ((mx + 1.6 * q, my + 13, 3), (mx + 8 * q, my + 24, 3)), 1.5, 1.2, "feeler", 2.0, step=4.4)
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "EatsItsOwnRoad": (eats_its_own_road, "A leaf miner's tunnel winding through a leaf, thin at the start and wide where the grub is now, and the moth to come.", "You can read its whole childhood from the outside. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
