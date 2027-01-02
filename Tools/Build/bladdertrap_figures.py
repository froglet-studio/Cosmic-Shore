#!/usr/bin/env python3
"""A bladderwort's trap twice: sucked in and shut with a water flea at its bristles, and sprung open with the flea inside."""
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


def quicker_than_a_blink():
    """How a bladderwort catches a water flea, in two pictures side by side under one line of water, each trap very large, hanging on a feathery green stem: at the left the little bag is set, its two sides sucked in like hollow cheeks, its round door shut, four long bristles in front of the door and a water flea, round, with one big eye and two branched arms, just touching one; at the right the same bag has sprung out round and full, the door hangs open inward, and the water flea is inside, with short arrows of water rushing in after it."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * -4 + RIGHT * 5, *a, **k)

    def flea(x, y, k=1.0):
        rim(f, [(x + k * u, y + k * v) for u, v in ((9, 4), (5, 10), (-3, 10), (-10, 4), (-13, -6), (-9, -13), (0, -12), (6, -6))], "water flea", 2.6, 6.0, step=3.6)
        f.plate(at(x + 3 * k, y + 5 * k, 3), NEAR, UP, (5.0, 4.0, 5.0), "eye")
        for u, v in ((-7, -1), (-6, -7), (-3, 4)):
            f.plate(at(x + k * u, y + k * v, 2), NEAR, UP, (3.4, 3.4, 3.4), "egg")
        for q in (0, 1):
            chain(f, ((x + 6 * k, y + 8 * k, 1), (x + 13 * k, y + (17 - 5 * q) * k, 1), (x + 20 * k, y + (21 - 12 * q) * k, 1)), 2.0, 1.4, "branched arm", 2.4, step=4.0)
        chain(f, ((x - 10 * k, y - 12 * k, 0), (x - 15 * k, y - 20 * k, 0)), 1.8, 1.4, "tail spine", 2.4, step=4.0)

    def bag(ox, oy, full):
        P = [(28, 14), (14, 30), (-6, 36), (-26, 30), (-38, 10), (-38, -12), (-26, -30), (-6, -36), (14, -30), (28, -14)] if full else \
            [(28, 14), (12, 22), (-6, 15), (-24, 19), (-36, 10), (-36, -10), (-24, -19), (-6, -15), (12, -22), (28, -14)]
        rim(f, [(ox + x, oy + y) for x, y in P], "wall of the trap", 5.0, 13.0, step=5.2, closed=False)
        if full:
            chain(f, ((ox + 27, oy + 13, 2), (ox + 15, oy + 9, 2), (ox + 8, oy + 1, 2)), 4.4, 4.0, "door swung in", 9.0, step=4.4)
        else:
            chain(f, ((ox + 29, oy + 13, 2), (ox + 33, oy, 2), (ox + 29, oy - 13, 2)), 4.4, 4.4, "door shut", 11.0, step=4.4)
        for s in (-1, 1):
            chain(f, ((ox + 30, oy + s * 17, 0), (ox + 42, oy + s * 25, 0), (ox + 54, oy + s * 27, 0)), 2.4, 1.4, "bristle", 2.4, step=4.4)
            chain(f, ((ox + 32, oy + s * 15, 2), (ox + 42, oy + s * 16, 2), (ox + 50, oy + s * 14, 2)), 2.0, 1.2, "bristle", 2.4, step=4.4)
        # stalk up to the feathery stem
        chain(f, ((ox - 10, oy + (39 if full else 19), 0), (ox - 12, 52, 0)), 3.4, 3.4, "stalk", 4.0, step=4.8)
    bag(-60, -18, False)
    flea(-1, -28, 0.8)
    bag(54, -18, True)
    flea(40, -26, 0.95)
    for y in (-6, -30):
        chain(f, ((114, 0.6 * y - 8, 3), (92, 0.7 * y - 6, 3)), 2.6, 2.6, "water rushing in", 3.0, step=4.4)
        chain(f, ((98, 0.7 * y - 1, 3), (91, 0.7 * y - 6, 3), (98, 0.7 * y - 11, 3)), 2.6, 2.6, "water rushing in", 3.0, step=4.0)
    chain(f, ((-96, 50, 0), (-20, 56, 0), (104, 52, 0)), 4.4, 4.0, "green stem", 5.0, step=5.4)
    for x in (-34, 14, 88):
        rim(f, [(x + u, 40 + v) for u, v in ((5, 0), (0, 5), (-6, 4), (-8, -2), (-3, -6), (3, -5))], "small trap", 2.6, 5.0, step=3.6)
    for i in range(10):
        x = -92 + 20 * i
        for s in (-1, 1):
            y = 54
            chain(f, ((x, y + 3 * s, 0), (x + 5, y + 11 * s, 0), (x + 13, y + 16 * s, 0)), 1.8, 1.2, "feathery leaf", 2.0, step=4.6)
            chain(f, ((x + 4, y + 9 * s, 0), (x + 2, y + 17 * s, 0)), 1.5, 1.2, "feathery leaf", 2.0, step=4.6)
    chain(f, [(-98 + 7 * i, 88 + 2.4 * math.sin(1.0 * i), 0) for i in range(30)], 2.8, 2.8, "top of the water", 14.0, step=5.6)
    del f.plate
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "QuickerThanABlink": (quicker_than_a_blink, "A bladderwort's trap twice: sucked in and shut with a water flea at its bristles, and sprung open with the flea inside.", "The door was never locked. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
