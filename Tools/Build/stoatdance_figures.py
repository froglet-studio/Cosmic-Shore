#!/usr/bin/env python3
"""A stoat dancing in front of a rabbit that has forgotten to run."""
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


def cannot_look_away():
    """A stoat dancing to spellbind a rabbit: at the right a rabbit sitting quite still, side on, ears up, one round eye; at the left the same stoat twice, a long thin body with a tufted tail, below reared up on its hind legs with its paws hanging, above flung in the air bent like a bow with all four feet off the ground."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.86 * p + RIGHT * 8.0, n, a, tuple(0.86 * v for v in s), part)
    shape(f, ((40, -61), (42, -48), (44, -36), (36, -33), (27, -27), (22, -18), (24, -9), (32, -1), (43, 2), (53, -4), (57, -13), (70, -14), (86, -24), (95, -40), (102, -42), (104, -53), (94, -61)), 0.0, 0.0, 1.0, "rabbit", 9.0, 4.1, holes=((37.0, -11.0, 4.6),))
    for a, b, z in (((43.0, 5.0), (41.0, 46.0), 4.0), ((52.0, 1.0), (62.0, 42.0), -4.0)):
        d = W.unit(at(b[0] - a[0], b[1] - a[1]))
        for m, w in enumerate((6.0, 8.0, 10.0, 11.0, 11.0, 10.0, 8.0, 5.0)):
            f.plate(at(a[0], a[1], z) + d * (2.0 + 5.0 * m), NEAR, d, (w, 5.0, 4.7), "ear")
    # reared up, forepaws hanging, neck stretched toward the rabbit
    shape(f, ((-62, -62), (-60, -50), (-60, -38), (-56, -24), (-50, -10), (-44, 2), (-32, 0), (-20, -6), (-17, -11), (-27, -13), (-36, -13), (-38, -24), (-39, -38), (-40, -50), (-32, -57), (-32, -62), (-46, -62), (-50, -58), (-54, -62)), 0.0, 0.0, 1.0, "stoat", 10.0, 3.9, holes=((-33.0, -5.0, 2.8),))
    f.plate(at(-46.0, 6.0), NEAR, W.unit(at(-0.6, 1.0)), (7.0, 6.0, 6.0), "stoat ear")
    for z, y in ((5.0, -20.0), (-5.0, -27.0)):
        chain(f, ((-36.0, y, z), (-26.0, y - 4.0, z), (-23.0, y - 13.0, z)), 5.0, 4.0, "stoat leg", 4.6, step=4.6)
    chain(f, ((-64.0, -56.0), (-76.0, -57.0), (-90.0, -52.0)), 5.0, 5.0, "stoat tail", 5.0, step=5.0)
    chain(f, ((-93.0, -51.0), (-104.0, -45.0)), 9.0, 6.0, "stoat tail", 7.0, step=4.6)
    # flung in the air, bent like a bow, four feet off the ground
    shape(f, ((-86, 26), (-80, 42), (-66, 56), (-46, 62), (-26, 58), (-12, 50), (-4, 48), (10, 40), (13, 34), (3, 33), (-10, 33), (-22, 40), (-40, 43), (-54, 40), (-62, 32), (-68, 24), (-78, 20)), 0.0, 0.0, 1.0, "stoat", 10.0, 3.9, holes=((-2.0, 42.0, 2.8),))
    f.plate(at(-14.0, 57.0), NEAR, W.unit(at(-0.3, 1.0)), (7.0, 6.0, 6.0), "stoat ear")
    for a, b, c in (((-26.0, 38.0, 5.0), (-26.0, 28.0, 5.0), (-16.0, 22.0, 5.0)), ((-34.0, 40.0, -5.0), (-37.0, 28.0, -5.0), (-29.0, 20.0, -5.0)), ((-60.0, 32.0, 5.0), (-52.0, 22.0, 5.0), (-56.0, 12.0, 5.0)), ((-70.0, 22.0, -5.0), (-64.0, 12.0, -5.0), (-70.0, 3.0, -5.0))):
        chain(f, (a, b, c), 6.4, 4.0, "stoat leg", 5.0, step=4.8)
    chain(f, ((-88.0, 24.0), (-96.0, 34.0), (-98.0, 46.0)), 5.0, 5.0, "stoat tail", 5.0, step=5.0)
    chain(f, ((-98.0, 49.0), (-94.0, 62.0)), 9.0, 6.0, "stoat tail", 7.0, step=4.6)
    for m in range(28):
        x = -98.0 + 204.0 * (m + 0.5) / 28
        f.plate(at(x, -68.0), NEAR, UP, (6.6, 18.0, 9.0 + 2.0 * math.sin(m * 1.7)), "turf")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "CannotLookAway": (cannot_look_away, "A stoat dancing in front of a rabbit that has forgotten to run.", "It was the best dance the rabbit had ever seen, and it kept getting nearer. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
