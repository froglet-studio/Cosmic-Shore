#!/usr/bin/env python3
"""An ant and a stone."""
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


def fifty_of_her():
    """An ant carrying a stone far bigger than herself: side on, three round body parts with a thin waist, six jointed legs on the ground, two elbowed feelers, and held up in her jaws over her head a great rough stone; a small pebble and a blade of grass for size."""
    f = Figure()
    X, Y = -27.0, -66.0
    def ball(x, y, a, b, part, tilt=0.0, n=6):
        u = at(math.cos(tilt), math.sin(tilt))
        for m in range(n):
            q = -1.0 + 2.0 * (m + 0.5) / n
            h = 2 * b * math.sqrt(1.0 - q * q)
            f.plate(at(x, y) + u * a * q, NEAR, u, (h, 0.95 * h, 2 * a / n * 0.95), part)
    ball(X - 42.0, Y + 4.0, 21.0, 13.0, "ant", -0.12, 8)                  # hind body
    ball(X - 16.0, Y + 6.0, 4.4, 4.6, "ant", 0.0, 2)                      # waist
    ball(X + 3.0, Y + 8.0, 13.6, 8.0, "ant", 0.12, 5)
    ball(X + 28.0, Y + 16.0, 11.4, 10.6, "head", 0.75, 5)
    f.plate(at(X + 29.0, Y + 18.0, 10.6), NEAR, UP, (4.0, 2.4, 4.6), "eye")
    for z in (3.0, -3.0):                                                # the jaws, reaching up to the stone
        chain(f, ((X + 35.0, Y + 24.0), (X + 42.0, Y + 33.0), (X + 37.0, Y + 41.0)), 7.0, 4.6, "jaw", 4.4, step=5.0, z=z)
    for z, p in ((6.0, ((X + 34.0, Y + 14.0), (X + 50.0, Y + 22.0), (X + 63.0, Y + 6.0))), (-6.0, ((X + 34.0, Y + 14.0), (X + 54.0, Y + 16.0), (X + 70.0, Y + 2.0)))):
        chain(f, p, 2.8, 2.4, "feeler", 2.6, step=6.0, z=z)
    for g, a, kx, fx in ((1.0, 8.0, 24.0, 38.0), (1.0, 2.0, -2.0, 4.0), (1.0, -4.0, -26.0, -44.0), (-1.0, 9.0, 32.0, 50.0), (-1.0, 3.0, 8.0, 20.0), (-1.0, -3.0, -18.0, -28.0)):
        z = 8.0 * g
        chain(f, ((X + a, Y + 4.0), (X + kx, Y + 2.0 + (0.0 if g > 0 else 6.0)), (X + 0.4 * kx + 0.6 * fx, Y - 18.0), (X + fx, Y - 34.0), (X + fx + (5.0 if fx > 0 else -5.0), Y - 36.0)), 4.2, 2.2, "leg", 4.0, step=6.0, z=z)
    C = at(9.0, 12.0)                                               # the stone, its faces flat and uneven
    n = 0
    for m in range(6):
        b = -1.25 + 2.5 * (m + 0.5) / 6
        k = max(3, round(9 * math.cos(b)))
        for q in range(k):
            a = TAU * (q + 0.5 * (m % 2)) / k
            u = at(math.cos(b) * math.cos(a), math.sin(b), math.cos(b) * math.sin(a))
            r = 36.0 + 3.4 * math.sin(5.0 * n)
            n += 1
            e = W.unit(np.cross(UP, u))
            f.plate(C + u * r, u, np.cross(u, e), (2 * math.pi * 36.0 * math.cos(b) / k * 0.94, 8.0, 36.0 * 2.5 / 6 * 0.94), "stone")
    for i in range(13):
        f.plate(at(-86.0 + 14.0 * i, Y - 41.0 + 1.6 * math.sin(1.7 * i)), UP, RIGHT, (46.0, 5.0, 13.4), "ground")
    chain(f, ((76.0, Y - 38.0), (75.0, Y - 4.0), (69.0, Y + 30.0), (84.0, Y + 52.0)), 6.4, 1.8, "grass", 2.6, step=8.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FiftyOfHer": (fifty_of_her, "An ant carrying a stone many times her own size over her head.", "She weighs a fiftieth of that. She has not been told. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
