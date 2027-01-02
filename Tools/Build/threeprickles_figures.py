#!/usr/bin/env python3
"""A hawthorn, a rose and a cactus, and what each pricks with cut open below: a small branch, a hook of skin, and leaves turned to needles."""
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


def ringof(f, cx, cy, R, part, w=4.4, th=12.0, step=6.2):
    n = round(TAU * R / step)
    for i in range(n):
        a = TAU * i / n
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(cx, cy) + d * R, NEAR, np.cross(d, NEAR), (w, th, TAU * R / n * 0.93), part)



def leaf_twig_or_skin():
    """Three plants that prick and what each of them pricks with, side by side, each a piece of the plant above and its point cut open very large below: at the left a hawthorn twig with leaves and berries, its thorn a whole small branch with wood running up the middle from the stem; in the middle a rose stem with one flower, its prickle only a hook of skin that sits on the stem and would snap off clean; at the right a barrel of a cactus, its spines a star of needles on a small cushion, each of them all that is left of a leaf."""
    f = Figure()
    # hawthorn
    chain(f, ((-92, 18, 0), (-78, 52, 0), (-66, 92, 0)), 4.4, 3.0, "twig", 5.0, step=5.2)
    for x, y, dx, dy in ((-85, 36, 18, 6), (-77, 56, -20, 8), (-71, 76, 18, 6)):
        chain(f, ((x, y, 0), (x + dx, y + dy, 0)), 3.4, 1.4, "thorn", 3.4, step=4.4)
    for x, y in ((-64, 104), (-52, 92)):
        rim(f, [(x - 8, y - 6), (x - 10, y + 2), (x - 4, y + 1), (x, y + 9), (x + 4, y + 1), (x + 10, y + 2), (x + 8, y - 6), (x, y - 8)], "lobed leaf", 2.6, 4.0, step=4.0)
    for x, y in ((-94, 78), (-84, 86)):
        orb(f, x, y, 0, 4.6, "berry")
    # rose
    chain(f, ((-2, 18, 0), (2, 50, 0), (0, 82, 0)), 4.6, 3.6, "stem", 5.0, step=5.2)
    for x, y, s in ((0, 34, 1), (1, 48, -1), (1, 62, 1)):
        chain(f, ((x + 2 * s, y + 3, 0), (x + 8 * s, y + 1, 0), (x + 12 * s, y - 5, 0)), 4.6, 1.6, "prickle", 3.4, step=3.8)
    for r, n, z in ((14, 8, 0), (9, 6, 3), (4.5, 4, 6)):
        for i in range(n):
            a = TAU * (i + 0.3 * z) / n
            d = RIGHT * math.cos(a) + UP * math.sin(a)
            f.plate(at(0, 98, z) + d * r, W.unit(NEAR - d * 0.5), np.cross(d, NEAR), (7.0, 2.6, TAU * r / n * 1.04), "rose petal")
    # cactus
    for q in range(5):
        x = 76 + (q - 2) * 10
        h = 30 - 3.0 * (q - 2) ** 2
        chain(f, ((x * 1.0 - (q - 2) * 3, 20, 4 - abs(q - 2) * 3), (x, 40, 7 - abs(q - 2) * 4), (x - (q - 2) * 3, 40 + h, 4 - abs(q - 2) * 3)), 7.6, 6.6, "cactus rib", 7.0, step=5.2)
        for y in (28, 44, 58):
            if y > 36 + h:
                continue
            for g in (0.5, 1.57, 2.64):
                chain(f, ((x + 3 * math.cos(g), y + 3 * math.sin(g), 12), (x + 11 * math.cos(g), y + 11 * math.sin(g), 14)), 1.4, 1.0, "spine", 1.8, step=4.4)
    # the points cut open: thorn with wood in it, prickle on the skin, spines on a cushion
    for cx in (-70, 0, 70):
        chain(f, ((cx - 26, -84, 0), (cx, -84, 0), (cx + 26, -84, 0)), 5.0, 5.0, "skin of the stem", 12.0, step=5.6) if cx != -70 else None
        chain(f, ((cx - 26, -98, 0), (cx, -98, 0), (cx + 26, -98, 0)), 5.0, 5.0, "wood of the stem", 12.0, step=5.6)
    cx = -70
    for s in (-1, 1):
        chain(f, ((cx + 27 * s, -84, 0), (cx + 15 * s, -83, 0), (cx + 10 * s, -60, 0), (cx + 1.5 * s, -8, 0)), 4.4, 3.4, "skin of the thorn", 11.0, step=5.2)
        chain(f, ((cx + 5 * s, -95, 0), (cx + 4 * s, -62, 0), (cx + 1.0 * s, -28, 0)), 3.0, 2.2, "wood running up the thorn", 9.0, step=5.0)
    rim(f, [(-17, -79), (-13, -56), (-2, -36), (24, -24), (12, -44), (13, -62), (18, -79)], "prickle of skin", 4.4, 11.0, step=5.0)
    cx = 70
    chain(f, [(cx + 14 * math.cos(a), -80 + 9 * math.sin(a), 0) for a in np.linspace(math.pi, 0, 7)], 4.4, 4.4, "cushion", 11.0, step=4.8)
    for g in (0.35, 0.95, 1.57, 2.19, 2.79):
        chain(f, ((cx + 14 * math.cos(g), -78 + 12 * math.sin(g), 2), (cx + 56 * math.cos(g) * 0.62, -78 + 62 * math.sin(g), 4)), 3.6, 1.4, "spine", 4.0, step=5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LeafTwigOrSkin": (leaf_twig_or_skin, "A hawthorn, a rose and a cactus, and what each pricks with cut open below: a small branch, a hook of skin, and leaves turned to needles.", "Three ways to say the same thing. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
