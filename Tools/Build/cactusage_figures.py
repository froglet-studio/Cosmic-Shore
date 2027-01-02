#!/usr/bin/env python3
"""A saguaro at five ages, from a ball under a bush to a giant with many arms."""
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


def saguaro(f, x, y0, h, w, arms):
    """A ribbed column h tall and w wide on y0, spines at its edges, with arms given as (height, side, reach, rise)."""
    n = max(2, round(w / 4.4))
    m = max(2, round(h / 5.0))
    for i in range(n):
        u = (i - (n - 1) / 2) * w / n
        for j in range(m):
            v = (j + 0.5) * h / m
            top = h - 0.5 * w + math.sqrt(max(0.0, (0.5 * w) ** 2 - u * u))
            if v < top:
                f.plate(at(x + u, y0 + v, 3.0 * math.cos(math.pi * u / w)), NEAR, UP, (w / n * 0.86, 4.0, h / m * 0.95), "rib of the cactus")
    for j in range(1, max(2, round(h / 9.0))):
        for s in (-1, 1):
            f.plate(at(x + s * (w / 2 + 2.6), y0 + 9.0 * j - 3), NEAR, W.unit(RIGHT * s + UP * 0.4), (1.2, 1.6, 4.4), "spines")
    for v, s, r, u in arms:
        chain(f, ((x + s * w / 2, y0 + v, 0), (x + s * (w / 2 + r * 0.7), y0 + v + 1, 0), (x + s * (w / 2 + r), y0 + v + 7, 0), (x + s * (w / 2 + r), y0 + v + u, 0)), 8.0, 7.0, "arm of the cactus", 7.0, step=4.8)


def first_arm_at_seventy():
    """How slowly a saguaro grows, five ages side by side on the desert floor from left to right: at ten years a ball no bigger than a fist in the shade of a small bush, at thirty a short club, at sixty a tall single column taller than the bush, at a hundred with its first arms bent up, and at a hundred and fifty a giant with many arms and flowers at the tips; a sun above."""
    f = Figure()
    top = -72.0
    for i in range(36):
        f.plate(at(-104 + 5.9 * i, top - 3 + math.sin(i * 0.9)), NEAR, RIGHT, (6.0, 16.0, 5.7), "desert floor")
    # nurse bush
    for a in (30, 55, 80, 105, 130, 152):
        d = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        chain(f, ((-84, top, -7), (-84 + 13 * d[0], top + 15 * d[1], -7), (-84 + 26 * d[0], top + 32 * d[1], -7)), 2.4, 1.6, "bush", 2.4, step=5.4)
        for r in (0.62, 0.8, 1.0):
            f.plate(at(-84 + 27 * r * d[0] + 2, top + 33 * r * d[1] + 1, -7), NEAR, UP, (4.0, 1.8, 3.0), "leaf of the bush")
    saguaro(f, -84, top, 11, 11, ())
    saguaro(f, -50, top, 27, 12, ())
    saguaro(f, -20, top, 70, 13, ())
    saguaro(f, 22, top, 100, 14, ((48, 1, 12, 34), (56, -1, 11, 28)))
    saguaro(f, 80, top, 140, 16, ((44, 1, 13, 56), (56, -1, 13, 62), (72, 1, 26, 44), (84, -1, 27, 30)))
    for x, y in ((80, 143), (101, 103), (59, 121), (114, 119), (45, 117)):
        for a in (40, 90, 140):
            d = RIGHT * math.cos(math.radians(a)) + UP * math.sin(math.radians(a))
            f.plate(at(x, top + y) + d * 3.4, NEAR, d, (2.6, 2.4, 5.0), "flower")
    shape(f, [(-54 + 12 * math.cos(TAU * i / 14), 12 + 12 * math.sin(TAU * i / 14)) for i in range(14)], 0, 0, 1.0, "sun", 3.0, 3.6)
    for i in range(10):
        a = TAU * i / 10
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(-54, 12) + d * 21, NEAR, d, (2.4, 3.0, 8.0), "ray of the sun")
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FirstArmAtSeventy": (first_arm_at_seventy, "A saguaro at five ages, from a ball under a bush to a giant with many arms.", "Ask it again in a hundred years. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
