#!/usr/bin/env python3
"""A horned lizard and a coyote."""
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


def seeing_red():
    """A horned lizard shooting blood from its eye at a coyote: at the right a squat flat lizard side on, a crown of long horns at the back of its blunt head and a saw of spikes down its back and along its belly, short legs and a short tail; from its eye a stream of drops arcs across to the left, into the face of a coyote's head and neck, ears back, muzzle open, tongue out."""
    f = Figure()
    X, Y = 30.0, -62.0                                                   # the lizard, facing left
    for a, lo, hi in ((-30.0, 3.0, 20.0), (-23.0, 0.0, 23.0), (-16.0, -3.0, 26.0), (-9.0, -4.0, 27.0), (-2.0, -4.0, 27.0), (5.0, -4.0, 26.0), (12.0, -3.0, 24.0), (19.0, -1.0, 21.0), (26.0, 2.0, 17.0), (33.0, 4.0, 13.0), (40.0, 4.5, 10.5), (47.0, 4.5, 9.0), (54.0, 4.5, 8.0)):
        f.plate(at(X + a, Y + (lo + hi) / 2), NEAR, UP, (6.4, 24.0, hi - lo), "lizard")
        if hi > 15 and a > -24:
            f.plate(at(X + a, Y + hi + 4.0), NEAR, W.unit(at(0.35, 1.0)), (3.6, 3.6, 9.0), "spike")
    for m, (w, h) in enumerate(((15.0, 9.0), (19.0, 9.0), (18.0, 8.0))):
        f.plate(at(X - 45.0 + 2.0 * m, Y + 7.0 + 8.4 * m), NEAR, UP, (w + 4.0, 20.0, 8.0), "head")
    f.plate(at(X - 47.0, Y + 22.0, 11.6), NEAR, UP, (6.0, 3.0, 6.0), "eye")
    for d, e, n in ((0.9, 1.0, 4), (-0.1, 1.0, 3)):
        u = W.unit(at(d, e))
        for m in range(n):
            f.plate(at(X - 33.0, Y + 26.0, 4.0) + u * (4.0 + 6.0 * m), NEAR, u, (6.0 - 1.4 * m, 5.0, 5.8), "horn")
    for x, t, z in ((-22.0, -30.0, 6.0), (10.0, 18.0, 6.0), (-14.0, -10.0, -8.0), (16.0, 27.0, -8.0)):
        chain(f, ((X + x, Y), (X + 0.5 * (x + t) - 3.0, Y - 9.0), (X + t, Y - 18.0)), 7.0, 6.0, "leg", 6.0, step=8.0, z=z)
        f.plate(at(X + t - 3.0, Y - 21.0, z), NEAR, RIGHT, (3.6, 8.0, 11.0), "leg")
    for m in range(9):                                                   # the ground
        f.plate(at(-80.0 + 20.0 * m, Y - 26.0 - (m % 2)), UP, NEAR, (19.0, 5.0, 46.0), "sand")
    H = at(-56.0, 52.0)                                                  # the coyote, facing right
    q = lambda a, b, c=0.0: H + RIGHT * a + UP * b + NEAR * c
    for a, lo, hi in ((-22.0, -17.0, 12.0), (-15.0, -17.0, 17.0), (-8.0, -15.0, 18.0), (-1.0, -11.0, 16.0), (6.0, -5.0, 11.0), (13.0, -5.0, 9.0), (20.0, -4.0, 8.0), (27.0, -4.0, 7.0)):
        f.plate(q(a, (lo + hi) / 2), NEAR, UP, (6.4, 20.0 if a < 0 else 12.0, hi - lo), "coyote")
    f.plate(q(32.0, 4.0), NEAR, UP, (5.0, 8.0, 6.0), "nose")
    jaw = W.unit(at(1.0, -0.45))
    for m in range(4):
        f.plate(q(0.0, -9.0) + jaw * (3.0 + 6.4 * m), NEAR, jaw, (8.0 - 0.8 * m, 10.0, 6.2), "jaw")
    f.plate(q(-1.0, 7.0, 11.0), NEAR, UP, (7.0, 4.0, 6.0), "eye")
    for z in (-7.0, 7.0):
        u = W.unit(at(-0.3, 1.0))
        for m, w in enumerate((17.0, 14.0, 7.0)):
            f.plate(q(-14.0, 18.0, z) + u * (3.0 + 7.0 * m), NEAR, u, (w, 4.0, 6.6), "ear")
    d = W.unit(at(-0.35, -1.0))                                          # its neck and chest
    for m, w in enumerate((30.0, 33.0, 36.0, 38.0, 38.0, 36.0)):
        f.plate(q(-15.0, -11.0) + d * (3.0 + 8.0 * m), NEAR, d, (w, 18.0, 7.7), "ruff")
    a0, a1 = at(X - 54.0, Y + 28.0, 8.0), q(30.0, -7.0, 4.0)              # the blood
    for m in range(9):
        t = (m + 0.5) / 9
        p = a0 * (1 - t) + a1 * t + RIGHT * -20.0 * t * (1 - t)
        s = 7.0 - 2.4 * abs(t - 0.4)
        f.plate(p, NEAR, UP, (s, s, s), "blood")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SeeingRed": (seeing_red, "A horned lizard shooting blood from its eye into a coyote's face.", "It had tried looking frightening. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
