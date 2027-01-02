#!/usr/bin/env python3
"""A songbird, and its forked throat cut open: a pair of lips in each branch, and two songs coming out at once."""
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


def two_voices_one_throat():
    """How a songbird sings two notes at once: at the upper left the bird side on, facing right, perched on a twig with its bill wide open; at the lower right its throat very large and cut open, a windpipe of stacked rings that forks in two like a letter Y upside down, and at the top of each branch, just below the fork, two soft lips that bulge in and nearly meet, with air coming up each branch as an arrow; from the open top of the windpipe two different songs go out side by side, one a slow wide wave, the other quick and small."""
    f = Figure()
    ox, oy = -54, 34
    B = [(-52, -30), (-40, -10), (-24, 8), (-8, 22), (0, 34), (12, 40), (24, 36), (28, 28), (26, 16), (24, 0), (14, -14), (-4, -20), (-24, -20), (-44, -36)]
    rim(f, [(ox + x, oy + y) for x, y in B], "songbird", 4.2, 9.0, step=5.0)
    f.plate(at(ox + 15, oy + 30, 2), NEAR, UP, (4.0, 4.0, 4.0), "eye")
    chain(f, ((ox + 28, oy + 32, 0), (ox + 42, oy + 42, 0)), 4.4, 2.6, "open bill", 5.0, step=4.0)
    chain(f, ((ox + 28, oy + 24, 0), (ox + 42, oy + 20, 0)), 4.4, 2.6, "open bill", 5.0, step=4.0)
    shape(f, [(-34, -8), (-14, 8), (2, 8), (6, -4), (-8, -14), (-30, -22)], ox, oy, 1.0, "wing", 5.0, 4.0)
    for x in (-6, 4):
        chain(f, ((ox + x, oy - 22, 0), (ox + x + 1, oy - 34, 0)), 2.6, 2.6, "leg", 3.6, step=4.2)
    chain(f, ((ox - 40, oy - 40, 0), (ox - 6, oy - 37, 0), (ox + 26, oy - 40, 0)), 5.0, 4.0, "twig", 6.0, step=5.0)
    # the big throat
    cx = 52
    for i in range(7):
        y = 22 - 7.4 * i
        for s in (-1, 1):
            f.plate(at(cx + 13 * s, y), NEAR, UP, (5.0, 12.0, 5.4), "ring of the windpipe")
    for s in (-1, 1):
        C0 = [(13, -30), (19, -42), (27, -60), (33, -80), (36, -100)]
        C1 = [(0, -44), (6, -52), (12, -66), (16, -82), (18, -100)]
        for C in (C0, C1):
            chain(f, [(cx + s * x, y, 0) for x, y in C], 4.6, 4.6, "branch of the windpipe", 11.0, step=6.4)
        # lips
        for (x, y), (dx, dy) in (((19, -53), (-1, -0.3)), ((11, -58), (1, 0.3))):
            for a in (-0.9, 0.0, 0.9):
                f.plate(at(cx + s * (x + 2.6 * dx * math.cos(a)), y + 5.4 * math.sin(a) + 2.6 * dy, 3), NEAR, UP, (4.4, 8.0, 4.8), "soft lip")
        arrow(f, (cx + s * 27, -104, 3), (cx + s * 22, -78, 3), 3.0)
    # two songs
    chain(f, [(cx - 9 + 7.0 * math.sin(0.24 * k), 36 + 2.6 * k, 0) for k in range(26)], 3.4, 3.4, "slow low song", 4.0, step=4.4)
    chain(f, [(cx + 14 + 4.2 * math.sin(1.05 * k), 36 + 1.75 * k, 0) for k in range(38)], 2.2, 2.2, "quick high song", 3.0, step=3.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TwoVoicesOneThroat": (two_voices_one_throat, "A songbird, and its forked throat cut open: a pair of lips in each branch, and two songs coming out at once.", "It never needed a second singer. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
