#!/usr/bin/env python3
"""A snail at four sizes, one turn of shell more each time, with the first small shell still at the middle."""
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


def shell(f, ox, oy, turns, r0, w):
    """One shell side on: a spiral of `turns` from a dot at its middle, each step wider, with a lip at the mouth."""
    pts = []; a = 0.0
    k = 0.155
    while a <= turns * TAU:
        r = r0 * math.exp(k * a)
        pts.append((r * math.cos(-a), r * math.sin(-a), r, a)); a += 0.05
    for q in (0.10, 0.27, 0.44):
        last = None
        for x, y, r, a in pts:
            if q > 0.2 and r < 3.4:
                continue
            x, y = x * (1 - q), y * (1 - q)
            L = max(2.4, min(5.6, 0.24 * r))
            if last is None or math.hypot(x - last[0], y - last[1]) > L * 1.04:
                d = W.unit(RIGHT * math.sin(-a) + UP * -math.cos(-a))
                f.plate(at(ox + x, oy + y, 4 - 9 * abs(q - 0.27)), NEAR, d, (max(1.6, 0.155 * r), max(3.0, min(8.0, 0.3 * r)), L), "whorl")
                last = (x, y)
    return pts[-1]


def never_moves_house():
    """How a snail's shell grows, the same snail four times from small to large, two above two, each on its own strip of ground: a hatchling with a single turn on its back, then two turns, three and four, always coiled the same way and always with the first small shell still there at the middle; under each shell the soft body with its foot along the ground, its neck and two eyes on stalks, in its own size."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * -4, *a, **k)
    for ox, oy, turns, S in ((-66, 38, 1.25, 0.36), (30, 38, 2.25, 0.60), (-64, -62, 3.25, 0.88), (40, -62, 4.25, 1.20)):
        # shell drawn so its outer radius is about 40 S
        rr = 40 * S
        r0 = rr / math.exp(0.155 * turns * TAU)
        shell(f, ox, oy + 12 * S + rr * 0.86, turns, r0, 6.4)
        w = max(2.6, 9 * S)
        chain(f, ((ox - 46 * S, oy + 2 * S, 0), (ox - 10 * S, oy + 5 * S, 0), (ox + 40 * S, oy + 5 * S, 0)), w * 0.7, w, "foot", w, step=max(2.8, 5.4 * S))
        chain(f, ((ox + 40 * S, oy + 5 * S, 0), (ox + 54 * S, oy + 20 * S, 0), (ox + 62 * S, oy + 32 * S, 0)), w, w, "neck", w, step=max(2.8, 5.4 * S))
        for q in (0, 1):
            chain(f, ((ox + (61 + 3 * q) * S, oy + 36 * S, 2 * q), (ox + (64 + 11 * q) * S, oy + 56 * S, 2 * q)), max(1.6, 2.6 * S), max(1.4, 2.2 * S), "eye stalk", 2.4, step=max(2.6, 4.4 * S))
            f.plate(at(ox + (64 + 11 * q) * S, oy + 59 * S, 2 * q), NEAR, UP, (max(2.2, 4.6 * S),) * 3, "eye")
    for x0, x1, y in ((-92, -36, 33), (-4, 78, 33), (-112, -4, -68), (4, 118, -68)):
        chain(f, ((x0, y, 0), (x1, y, 0)), 4.0, 4.0, "ground", 14.0, step=5.4)
    lit(f, clear=8.0, far=170.0)
    del f.plate
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NeverMovesHouse": (never_moves_house, "A snail at four sizes, one turn of shell more each time, with the first small shell still at the middle.", "It never moved. It just kept adding rooms. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
