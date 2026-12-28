#!/usr/bin/env python3
"""A tick and a deer."""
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


def waits_with_open_arms():
    """A tick waiting for a deer: at the left a tall bent grass blade with a tick at its very tip, flat round body, small head, hanging on by its back legs with its front pair stretched out wide; from the right a deer walks past, side on, slender legs, short antlers, its flank about to brush the blade; below the blade, lower down the same stem, a second tick is still climbing."""
    f = Figure()
    G = -100.0
    for m in range(18):
        f.plate(at(-93.0 + 11.0 * m, G - 4.0), NEAR, RIGHT, (7.0, 34.0, 10.4), "ground")
    chain(f, ((-66.0, G), (-64.0, -50.0), (-58.0, 0.0), (-47.0, 40.0), (-36.0, 60.0)), 9.0, 5.0, "grass", 4.0, step=8.0)
    for x, b, h in ((-88.0, -0.3, 60.0), (-78.0, 0.2, 44.0), (-50.0, 0.35, 40.0)):
        for m in range(7):
            t = (m + 0.5) / 7
            f.plate(at(x + b * h * t * t, G + h * t), NEAR, W.unit(at(2 * b * t, 1.0)), (6.0 - 4.0 * t, 3.4, h / 7 * 0.94), "grass")
    def tick(x, y, u, k, reach):
        c = at(x, y, 6.0)
        s = W.unit(np.cross(u, NEAR))
        for m, w in enumerate((12.0, 20.0, 25.0, 27.0, 26.0, 22.0, 15.0)):
            f.plate(c + u * (k * (4.4 * m - 26.0)), NEAR, u, (k * w, k * 9.0, k * 4.1), "tick")
        for m, w in enumerate((8.0, 5.0)):
            f.plate(c + u * (k * (5.6 + 4.4 * m)), NEAR, u, (k * w, k * 6.0, k * 4.0), "mouth")
        for g in (-1.0, 1.0):
            L = [((9.0, -2.0), (17.0, 8.0 if reach else 5.0), (25.0, 26.0) if reach else (27.0, 11.0))]
            L += [((11.0, -8.0), (21.0, -5.0), (29.0, -10.0)), ((12.0, -14.0), (21.0, -17.0), (28.0, -24.0)), ((10.0, -20.0), (18.0, -28.0), (22.0, -36.0))]
            for q in L:
                P = [c + s * (g * k * a) + u * (k * b) + NEAR * 2.0 for a, b in q]
                chain(f, tuple((float(p @ RIGHT), float(p @ UP), float(p @ NEAR)) for p in P), 3.6 * k, 2.8 * k, "leg", 3.4 * k, step=5.6 * k)
    tick(-30.0, 78.0, W.unit(at(0.75, 0.66)), 1.15, True)
    tick(-66.0, -34.0, W.unit(at(0.08, 1.0)), 0.62, False)
    X, Y = 34.0, -22.0                                                   # the deer, facing right
    for m, w in enumerate((21.0, 28.0, 31.0, 31.0, 30.0, 29.0, 29.0, 30.0, 31.0, 28.0)):
        f.plate(at(X - 14.0 + 6.4 * m, Y), NEAR, RIGHT, (w, 0.62 * w, 6.1), "deer")
    chain(f, ((X + 40.0, Y + 12.0), (X + 47.0, Y + 28.0), (X + 50.0, Y + 44.0)), 17.0, 11.0, "neck", 11.0, step=6.0)
    for m, w in enumerate((14.0, 15.0, 13.0, 10.0, 7.0)):
        f.plate(at(X + 46.0 + 5.2 * m, Y + 53.0 - 1.4 * m), NEAR, W.unit(at(1.0, -0.25)), (w, 10.0, 5.0), "head")
    for s, z in ((-1.0, 5.0), (1.0, -5.0)):
        f.plate(at(X + 41.0, Y + 62.0, 2.0 * z), NEAR, W.unit(at(-0.8, 0.6)), (6.0, 3.0, 12.0), "ear")
        chain(f, ((X + 48.0, Y + 62.0, z), (X + 44.0 + 3.0 * s, Y + 78.0, 2.0 * z), (X + 52.0 + 6.0 * s, Y + 92.0, 2.6 * z)), 4.0, 3.0, "antler", 4.0, step=5.6)
        chain(f, ((X + 46.0 + 2.0 * s, Y + 76.0, 2.0 * z), (X + 57.0 + 3.0 * s, Y + 82.0, 2.4 * z)), 3.2, 2.6, "antler", 3.2, step=5.6)
    for a, b, z in ((-10.0, -6.0, 6.0), (-6.0, 5.0, -6.0), (36.0, 32.0, 6.0), (40.0, 47.0, -6.0)):
        chain(f, ((X + a, Y - 12.0, z), (X + 0.5 * (a + b) - 2.0, Y - 38.0, z), (X + b, G + 2.0, z)), 9.0, 5.0, "deer leg", 7.0, step=6.4)
    f.plate(at(X - 19.0, Y + 10.0), NEAR, W.unit(at(-0.5, 1.0)), (7.0, 5.0, 9.0), "tail")
    f.plate(at(X + 53.0, Y + 55.0, 7.0), NEAR, UP, (4.0, 3.0, 4.0), "eye")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OpenArms": (waits_with_open_arms, "A tick at the tip of a grass blade, and a deer walking by.", "It cannot run, jump or fly. It can hold on, and it is very patient. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
