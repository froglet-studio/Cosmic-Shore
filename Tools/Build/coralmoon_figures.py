#!/usr/bin/env python3
"""The night corals spawn: under a full moon small bundles of eggs float up from three corals at once."""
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


def all_on_the_same_night():
    """The one night in the year when corals spawn: a full moon above the water, small waves, and on the sea floor three corals, a branching one like antlers, a round one like a brain and a flat one like a table on a foot, from all of which hundreds of small round bundles of eggs float straight up through the dark water, thickest near the corals and gathering at the top."""
    f = Figure()
    shape(f, [(-52 + 17 * math.cos(TAU * i / 16), 88 + 17 * math.sin(TAU * i / 16)) for i in range(16)], 0, 0, 1.0, "full moon", 3.0, 3.8, holes=((-57, 92, 3.0), (-46, 84, 2.6)))
    for i in range(33):
        f.plate(at(-94 + 5.9 * i, 56 + 2.0 * math.sin(i * 0.9)), NEAR, RIGHT, (2.8, 14.0, 5.7), "top of the water")
        f.plate(at(-94 + 5.9 * i, -92 + 1.2 * math.sin(i)), NEAR, RIGHT, (6.0, 16.0, 5.7), "sea floor")

    def grow(x, y, a, L, w, n):
        d = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        q = (x + d[0] * L, y + d[1] * L)
        chain(f, ((x, y, 0), (q[0], q[1], 0)), w, w * 0.85, "branching coral", 5.0, step=4.6)
        if n:
            for s in (-1, 1):
                grow(q[0], q[1], a + s * (26 if n == 2 else 20), L * 0.82, w * 0.8, n - 1)
    for a in (62, 90, 118):
        grow(-64, -88, a, 17, 6.0, 1)
    D = [(29 * math.cos(math.radians(g)), 27 * math.sin(math.radians(g))) for g in range(0, 181, 15)]
    rim(f, [(0 + x, -88 + y) for x, y in D], "round coral", 4.0, 10.0, step=5.0)
    for r, g0, g1 in ((20, 12, 168), (13, 12, 168), (6, 20, 160)):
        Q = [((r + 1.6 * math.sin(g * 0.2)) * math.cos(math.radians(g)), -88 + (r + 1.6 * math.sin(g * 0.2)) * math.sin(math.radians(g)), 2) for g in range(g0, g1 + 1, 12)]
        chain(f, Q, 2.8, 2.8, "winding ridge", 4.0, step=4.2)
    chain(f, ((66, -90, 0), (66, -70, 0)), 9.0, 11.0, "foot of the table", 9.0, step=4.8)
    for i in range(12):
        f.plate(at(38 + 5.1 * i, -65 + 0.05 * (i - 5.5) ** 2), NEAR, RIGHT, (5.0, 18.0, 4.9), "table coral")
        if i % 2:
            f.plate(at(38 + 5.1 * i, -59), NEAR, UP, (2.6, 4.0, 5.0), "finger of the table")
    for i in range(96):
        x = -88 + (i * 61.8 + 11 * math.sin(i * 1.3)) % 184
        u = (i * 0.6180339 + 0.08 * math.sin(i * 2.1)) % 1.0
        y = -46 + 95 * (u ** 1.25)
        if x < -18 and y < -40 or abs(x) < 14 and abs(y) < 11 or abs(x) < 30 and y < -56:
            continue
        r = 4.4
        f.plate(at(x, y, 7 * math.sin(i * 2.7)), NEAR, W.unit(UP + RIGHT * 0.4 * math.sin(i)), (r, 4.0, r), "bundle of eggs")
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AllOnTheSameNight": (all_on_the_same_night, "The night corals spawn: under a full moon small bundles of eggs float up from three corals at once.", "Nobody sent an invitation; they all read the moon. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
