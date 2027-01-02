#!/usr/bin/env python3
"""A cuttlefish and a crab."""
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


def look_into_my_eyes():
    """A cuttlefish about to take a crab: at the left the cuttlefish side on, a long oval body with bold bands across it and a frill of fin along its side, a big eye with a W-shaped pupil, short arms held together and two of them raised like horns; two long thin feeding arms shoot out to the right with a pad at each end; at the right on the sand a crab side to side, claws up, eyes on stalks."""
    f = Figure()
    Y = 46.0
    n = 13
    for m in range(n):                                                   # the body, banded: every third course left thin
        t = (m + 0.5) / n
        h = 40.0 * math.sin(math.pi * (0.14 + 0.80 * t)) ** 0.7
        thin = m % 3 == 1
        f.plate(at(-88.0 + 6.0 * m, Y), NEAR, UP, (3.0 if thin else 5.7, 13.0 if thin else 26.0, h), "band" if thin else "body")
    for m in range(9):
        f.plate(at(-84.0 + 8.0 * m, Y - 6.0 + 2.0 * (m % 2), 17.0), W.unit(NEAR * 0.5 + UP), RIGHT, (9.0, 2.6, 7.8), "fin")
    for m, h in enumerate((33.0, 35.0, 31.0)):
        f.plate(at(-9.0 + 6.4 * m, Y + 1.0), NEAR, UP, (6.0, 27.0, h), "head")
    for a, b, w, h in ((-5.0, 0.0, 3.4, 9.0), (0.0, -2.6, 3.0, 5.0), (5.0, 0.0, 3.4, 9.0), (0.0, 7.4, 17.0, 3.6)):
        f.plate(at(-3.0 + a, Y + 4.0 + b, 16.0), NEAR, UP, (w, 3.6, h), "eye")
    for dy, z, L in ((5.0, 4.0, 3), (-2.0, 9.0, 4), (-9.0, 4.0, 3)):      # the arms, together
        for m in range(L):
            f.plate(at(13.4 + 6.6 * m, Y + dy * (1.0 - 0.16 * m) - 1.0 * m, z), NEAR, RIGHT, (6.6 - 1.2 * m, 7.0, 6.2), "arm")
    for z in (-7.0, 7.0):                                                # two raised
        chain(f, ((10.0, Y + 16.0), (16.0, Y + 30.0), (30.0, Y + 42.0)), 5.4, 3.0, "arm", 5.0, step=6.5, z=z)
    for z in (-3.0, 3.0):                                                # the two long feeding arms, shot out and down
        chain(f, ((34.0, Y - 5.0), (50.0, Y - 24.0), (56.0, Y - 52.0)), 3.6, 3.6, "tentacle", 3.6, step=7.0, z=z)
        f.plate(at(57.0, Y - 61.0, 2.0 * z), NEAR, W.unit(at(0.3, -1.0)), (7.0, 5.0, 10.0), "pad")
    X, G = 60.0, -86.0                                                   # the crab on the sand
    for m, w in enumerate((22.0, 36.0, 44.0, 40.0, 28.0)):
        f.plate(at(X, G + 5.0 * m), NEAR, UP, (w, 22.0, 4.7), "crab")
    for g in (-1.0, 1.0):
        chain(f, ((X + 6.0 * g, G + 23.0), (X + 7.0 * g, G + 31.0)), 3.0, 3.0, "stalk", 3.0, step=5.0, z=6.0)
        f.plate(at(X + 7.4 * g, G + 34.0, 6.0), NEAR, UP, (5.0, 5.0, 5.0), "crabeye")
        for q, (kx, ky, tx) in enumerate(((30.0, 10.0, 38.0), (28.0, 4.0, 33.0), (24.0, 0.0, 26.0))):
            chain(f, ((X + 18.0 * g, G + 6.0), (X + kx * g, G + ky + 2.0), (X + tx * g, G - 12.0)), 4.0, 3.0, "leg", 4.0, step=7.0, z=8.0 - 8.0 * q)
        chain(f, ((X + 20.0 * g, G + 14.0), (X + 32.0 * g, G + 20.0), (X + 31.0 * g, G + 30.0)), 5.4, 5.4, "claw", 5.4, step=6.0, z=6.0)
        f.plate(at(X + 30.0 * g, G + 36.0, 6.0), NEAR, UP, (13.0, 7.0, 7.0), "claw")
        for h, w in ((-4.4, 4.6), (4.0, 3.4)):
            f.plate(at(X + 30.0 * g + h, G + 44.6, 6.0), NEAR, UP, (w, 6.0, 9.0), "claw")
    for m in range(9):
        f.plate(at(-80.0 + 20.0 * m, G - 16.0 - 1.4 * (m % 2)), UP, NEAR, (19.0, 5.0, 44.0), "sand")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LookIntoMyEyes": (look_into_my_eyes, "A cuttlefish shooting its two long arms at a crab.", "The stripes were only to hold its attention. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
