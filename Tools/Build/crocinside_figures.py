#!/usr/bin/env python3
"""What is inside a crocodile seen from above: heart, lungs, and a stomach with a heap of swallowed stones."""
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




def carries_its_ballast(seed=0):
    """What is inside a crocodile, seen from above, head up: a long toothed snout, two eyes, four short legs with spread
    toes and a heavy tail curling away, all in outline; and inside, a heart, a lung each side of it, and a round stomach
    with a heap of swallowed stones in it."""
    f = Figure()
    left = [(-5, 112), (-9, 104), (-7, 92), (-9, 78), (-14, 66), (-17, 52), (-14, 42), (-30, 28), (-39, 4), (-37, -20), (-24, -42), (-10, -56), (0, -74), (14, -88), (32, -96), (54, -98)]
    right = [(56, -92), (36, -84), (24, -74), (18, -58), (24, -42), (37, -20), (39, 4), (30, 28), (14, 42), (17, 52), (14, 66), (9, 78), (7, 92), (9, 104), (5, 112)]
    rim(f, left + right, "crocodile", 5.0, 9.0)
    for s in (-1.0, 1.0):
        for i in range(5):                                                # the teeth
            f.plate(at(s * (13.0 + (1.8 if i > 2 else 0)), 103 - 7.6 * i), NEAR, RIGHT, (3.0, 4.0, 8.0), "tooth")
        orb(f, s * 8.5, 60, 3.0, 4.4, "eye")
        for y, dy in ((22, 12), (-26, -14)):
            chain(f, ((s * 38, y, 0), (s * 53, y + dy * 0.2, 0), (s * 63, y + dy, 0)), 8.0, 6.0, "leg", 7.0, step=5.2)
            for k in range(4):
                d = (0.95 if dy > 0 else -0.95) + (k - 1.5) * 0.42
                o = at(s * 65, y + dy * 1.2)
                bar(f, o, o + at(s * math.cos(d), math.sin(d)) * 13.0, 2.6, 3.0, "toe", 4.8)
        rim(f, ((s * 14, 34), (s * 21, 32), (s * 29, 18), (s * 31, 0), (s * 22, -3), (s * 16, 10)), "lung", 2.4, 5.0, 2.0, step=5.0)
    shape(f, ((-6, 10), (0, 6), (6, 10), (9, 3), (0, -10), (-9, 3)), 0.0, 24.0, 1.0, "heart", 3.0, 3.2)
    n = 16
    rim(f, [(24 * math.cos(TAU * i / n), -24 + 18 * math.sin(TAU * i / n)) for i in range(n)], "stomach", 3.0, 6.0, 1.0, step=5.6)
    for x, y in ((-13, -28), (-4, -33), (6, -33), (14, -27), (0, -24)):
        orb(f, x, y, 2.0, 4.2, "swallowed stone")
    lit(f, clear=6.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "CarriesItsBallast": (carries_its_ballast, "What is inside a crocodile seen from above: heart, lungs, and a stomach with a heap of swallowed stones.", "The stones are not a mistake. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
