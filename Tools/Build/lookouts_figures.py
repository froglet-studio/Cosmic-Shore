#!/usr/bin/env python3
"""Four alarms: a beaver slaps the water, a deer flags its tail, a prairie dog calls and a rabbit thumps."""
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




def somebody_look_out(seed=0):
    """Four ways to say danger, two above two: a beaver slapping the water with its tail; a white-tailed deer running off
    with its tail held up like a flag; a prairie dog upright on its mound, calling; and a rabbit thumping the ground with its
    back foot. Short strokes spread from each noise."""
    f = Figure()

    def ring(x, y, d, n=3, r0=8.0, half=0.5):
        for k in range(n):
            r = r0 + 8.5 * k
            m = 3 + k
            for i in range(m):
                a = d + half * (2 * (i + 0.5) / m - 1)
                f.plate(at(x + r * math.cos(a), y + r * math.sin(a), 2), NEAR, at(-math.sin(a), math.cos(a)), (2.2, 3.0, 2 * half * r / m - 1.0), "noise going out")
    # beaver
    ox, oy = -58.0, 44.0
    shape(f, ((-8, -4), (-10, 6), (0, 15), (18, 17), (32, 11), (36, 2), (30, -4)), ox, oy, 1.0, "beaver", 11.0, 3.2)
    shape(f, ((-8, -6), (-7, 7), (2, 11), (11, 6), (15, -1), (8, -6)), ox + 40, oy + 5, 1.0, "head", 10.0, 2.7, holes=((4, 3, 2.2),))
    orb(f, ox + 35, oy + 16, 3.0, 2.8, "small ear")
    shape(f, ((0, -4), (0, 4), (-14, 9), (-34, 10), (-42, 3), (-42, -3), (-34, -8), (-14, -8)), ox - 10, oy + 1, 1.0, "flat tail", 5.0, 3.0)
    for d, L in ((2.5, 18), (2.0, 24), (1.55, 26), (1.1, 20)):
        o = at(ox - 34, oy + 12)
        u = at(math.cos(d), math.sin(d))
        for t in (0.35, 0.7, 1.0):
            f.plate(o + u * L * t, NEAR, u, (2.6, 3.0, 5.4), "splash")
    for k in range(11):
        f.plate(at(ox - 52 + 10.6 * k, oy - 11 + 1.3 * (-1) ** k), NEAR, RIGHT, (3.2, 13.0, 9.0), "water")
    # deer from behind, running off
    ox, oy = 58.0, 50.0
    shape(f, ((-32, 0), (-34, 11), (-22, 16), (0, 15), (14, 18), (25, 32), (31, 28), (28, 12), (20, 0), (0, -2)), ox, oy, 1.0, "deer", 8.0, 3.3)
    shape(f, ((-6, -4), (-6, 5), (1, 8), (15, 2), (14, -3), (3, -5)), ox + 30, oy + 34, 1.0, "head", 7.0, 2.6, holes=((2, 2, 2.0),))
    for d in (1.9, 2.4):
        bar(f, at(ox + 27, oy + 40), at(ox + 27 + 13 * math.cos(d), oy + 40 + 13 * math.sin(d)), 4.0, 2.8, "ear", 4.8)
    shape(f, ((-4, -2), (-9, 10), (-9, 24), (-2, 32), (6, 24), (6, 8), (4, -2)), ox - 33, oy + 14, 0.72, "white tail up like a flag", 5.0, 2.8)
    for pts in (((20, 2), (34, -6), (48, -4)), ((14, 0), (28, -14), (40, -16)), ((-28, 1), (-38, -10), (-54, -14)), ((-22, 0), (-28, -16), (-44, -24))):
        chain(f, [(ox + x, oy + y, 0) for x, y in pts], 4.2, 3.0, "leg at full stretch", 3.8, step=5.0)
    bar(f, at(ox - 50, oy - 33), at(ox + 50, oy - 33), 3.4, 10.0, "ground", 7.0)
    # prairie dog
    ox, oy = -58.0, -74.0
    shape(f, ((-10, -18), (-14, 0), (-10, 16), (-4, 22), (8, 22), (13, 8), (13, -18)), ox - 10, oy, 1.0, "prairie dog", 10.0, 3.2)
    shape(f, ((-9, -4), (-9, 8), (-1, 13), (8, 11), (17, 5), (10, 2), (14, -4), (4, -6)), ox - 7, oy + 26, 1.0, "head, mouth open", 10.0, 2.7, holes=((3, 6, 2.2),))
    orb(f, ox - 14, oy + 38, 2.0, 2.8, "small ear")
    chain(f, ((ox, oy + 12, 6), (ox + 7, oy + 3, 7), (ox + 6, oy - 5, 7)), 3.6, 3.0, "folded paw", 3.6, step=4.6)
    chain(f, ((ox - 22, oy - 14, 0), (ox - 34, oy - 13, 0), (ox - 44, oy - 8, 0)), 6.0, 5.0, "tail", 5.0, step=4.8)
    shape(f, ((-46, -16), (-34, -2), (-10, 2), (16, 1), (30, -6), (34, -16)), ox, oy - 20, 1.0, "mound", 14.0, 5.0)
    ring(ox + 10, oy + 28, 0.1)
    # rabbit
    ox, oy = 58.0, -74.0
    shape(f, ((-28, -14), (-32, 0), (-22, 16), (-4, 18), (10, 10), (14, -4), (8, -14)), ox + 6, oy, 1.0, "rabbit", 10.0, 3.3)
    shape(f, ((-9, -6), (-10, 6), (0, 11), (10, 6), (14, -1), (8, -7)), ox + 23, oy + 17, 1.0, "head", 9.0, 2.7, holes=((4, 2, 2.3),))
    for d in (1.75, 2.05):
        bar(f, at(ox + 19, oy + 26), at(ox + 19 + 27 * math.cos(d), oy + 26 + 27 * math.sin(d)), 5.0, 3.0, "long ear", 5.0)
    chain(f, ((ox + 15, oy - 6, 4), (ox + 18, oy - 24, 4)), 4.4, 3.6, "front leg", 4.4, step=4.8)
    chain(f, ((ox - 12, oy - 6, 6), (ox - 22, oy - 13, 7), (ox - 10, oy - 22, 7), (ox + 4, oy - 24, 7)), 6.4, 5.0, "thumping foot", 5.4, step=4.8)
    orb(f, ox - 28, oy + 2, 0.0, 4.4, "scut")
    bar(f, at(ox - 50, oy - 30), at(ox + 50, oy - 30), 4.0, 12.0, "ground", 7.0)
    for s in (-1.0, 1.0):
        for k in range(2):
            f.plate(at(ox - 6 + s * (21 + 9 * k), oy - 24 + 3 * k, 6), NEAR, at(-s * 0.3, 1.0), (2.4, 3.0, 6.0 + 4 * k), "thump")
    for k in range(3):
        for i in range(3 + k):
            a = -math.pi / 2 + 0.75 * (2 * (i + 0.5) / (3 + k) - 1)
            r = 8 + 6.4 * k
            f.plate(at(ox - 4 + 1.6 * r * math.cos(a), oy - 29 + r * math.sin(a)), NEAR, at(-math.sin(a), math.cos(a)), (2.0, 3.0, 5.4), "thump through the ground")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SomebodyLookOut": (somebody_look_out, "Four alarms: a beaver slaps the water, a deer flags its tail, a prairie dog calls and a rabbit thumps.", "They all mean you. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
