#!/usr/bin/env python3
"""A woodcock with its long bill in the ground, only the tip open like tweezers, on a worm it cannot see."""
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


def opens_at_the_tip():
    """How a woodcock catches a worm it cannot see: the bird side on, facing right, plump and barred, standing with its head down and its very long straight bill pushed to the root in soft ground; the ground is cut open below it, and there the last bit of the bill alone bends open like tweezers on an earthworm lying in its burrow, while the rest of the bill stays shut; the big dark eye sits far back and high on the head; a new moon above."""
    f = Figure()
    B = [(-96, 26), (-84, 38), (-60, 52), (-34, 56), (-10, 50), (8, 44), (20, 46), (32, 44), (40, 34), (40, 22), (34, 14), (24, 12), (10, 14), (-8, 8), (-28, 2), (-52, 4), (-76, 14)]
    rim(f, B, "edge of the bird", 4.4, 9.0, step=5.2)
    # barred back and wing
    shape(f, [(-84, 32), (-60, 46), (-34, 50), (-10, 44), (-6, 30), (-24, 20), (-52, 20), (-76, 24)], 0, 0, 1.0, "wing", 5.0, 4.3)
    for i in range(5):
        chain(f, ((-22 + 9 * i, 8 + 1.6 * i, 4), (-18 + 9 * i, 16 + 1.2 * i, 4)), 2.4, 2.4, "bar on the breast", 3.0, step=4.2)
    for i in range(3):
        chain(f, ((12 + 6 * i, 38 + 0.6 * i, 4), (14 + 6 * i, 44 + 0.2 * i, 4)), 2.6, 2.6, "bar on the crown", 3.0, step=4.0)
    rim(f, [(26 + 4.8 * math.cos(TAU * i / 8), 33 + 4.8 * math.sin(TAU * i / 8)) for i in range(8)], "eye", 2.4, 5.0, z=2, step=3.4)
    f.plate(at(26, 33, 2), NEAR, UP, (3.6, 4.0, 3.6), "eye")
    # tail
    for g in range(3):
        chain(f, ((-92, 28 - 3 * g, 0), (-101, 25 - 5 * g, 0)), 4.6, 5.0, "tail", 4.0, step=4.6)
    # legs
    for x in (-40, -24):
        chain(f, ((x, 2, 0), (x + 4, -10, 0), (x + 1, -22, 0)), 3.4, 3.0, "leg", 4.0, step=4.4)
        for e in (-9, 9):
            chain(f, ((x + 1, -23, 0), (x + 1 + e, -25, 0)), 2.6, 2.2, "toe", 3.0, step=4.2)
    # bill: two halves shut, then open at the tip
    top = [(42, 20), (52, -10), (60, -36), (66, -54)]
    low = [(36, 16), (46, -13), (54, -39), (60, -57)]
    chain(f, [(x, y, 2) for x, y in top], 4.6, 3.2, "bill", 5.0, step=4.8)
    chain(f, [(x, y, 2) for x, y in low], 4.6, 3.2, "bill", 5.0, step=4.8)
    chain(f, ((66, -57, 2), (76, -64, 2), (79, -74, 2), (75, -82, 2)), 3.4, 3.0, "tip bent open", 5.0, step=4.2)
    chain(f, ((60, -59, 2), (58, -68, 2), (60, -76, 2), (65, -83, 2)), 3.4, 3.0, "tip bent open", 5.0, step=4.2)
    # worm through the tweezers
    P = [(20, -74), (30, -68), (42, -72), (54, -80), (68, -78), (82, -82), (94, -76), (104, -80)]
    chain(f, [(x, y - 6 if 50 < x < 90 else y, 6) for x, y in P], 5.2, 5.2, "worm", 6.0, step=3.7)
    # a new moon: it feeds at dusk
    for i in range(13):
        g = 0.75 + 4.2 * i / 12
        w = 7.0 * math.sin(math.pi * (i + 0.6) / 13.2) + 1.6
        d = RIGHT * math.cos(g) + UP * math.sin(g)
        f.plate(at(58, 72) + d * (17 - w / 2), NEAR, np.cross(d, NEAR), (w, 5.0, 5.6), "new moon")
    # ground, open where the bill goes in
    for i in range(3, 39):
        x = -114 + 5.9 * i
        if 40 < x < 62:
            continue
        f.plate(at(x, -28 + math.sin(i)), NEAR, RIGHT, (4.6, 24.0, 5.6), "ground")
    for r in range(7):
        for i in range(20):
            x, y = -108 + 11.4 * i + 5 * (r % 2), -40 - 9.4 * r
            if (22 < x < 90 and y > -66 and abs(x - (50 + (-28 - y) * 0.33)) < 16) or (12 < x < 112 and y < -60):
                continue
            f.plate(at(x, y, 2 * math.sin(3 * i + r)), NEAR, W.unit(UP + RIGHT * math.sin(i + 2 * r)), (2.6, 3.0, 2.6), "soft earth")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OpensAtTheTip": (opens_at_the_tip, "A woodcock with its long bill in the ground, only the tip open like tweezers, on a worm it cannot see.", "You try opening your mouth in a hole that size. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
