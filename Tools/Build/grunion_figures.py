#!/usr/bin/env python3
"""Grunion spawning on a beach at night, the female standing on her tail in the sand."""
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


def on_the_highest_tide(seed=0):
    """Grunion laying their eggs on the beach at the top of the tide: a sloping beach cut to show the sand; a female
    fish stands on her tail, sunk to the fins, laying a clump of eggs under the sand; two males lie curled round
    her; the last of a wave slides back at the left; over it a full moon."""
    f = Figure()
    def top(x):
        return -26.0 + 0.16 * x
    for i in range(24):                                                   # the sand, cut
        x = -92.0 + 8.0 * i
        for j in range(5):
            y = top(x) - 5.0 - 9.0 * j
            if (x - 14.0) ** 2 + (y + 52.0) ** 2 < 17.0 ** 2:
                continue
            f.plate(at(x, y), NEAR, W.unit(at(1.0, 0.16)), (8.0, 20.0, 7.2), "sand")
    rng = np.random.default_rng(5)
    for i in range(16):                                                   # the eggs
        a, r = 2.4 * i, 2.8 * math.sqrt(i)
        orb(f, 14.0 + r * math.cos(a), -53.0 + r * math.sin(a), 0.0, 2.3, "egg", 1.6)
    fish = ((-5, -40), (-10, -20), (-11, 0), (-10, 20), (-8, 34), (-5, 44), (0, 50), (5, 44), (8, 34), (10, 20), (11, 0), (10, -20), (5, -40))
    c, s = math.cos(0.12), math.sin(0.12)
    shape(f, tuple((x * c - y * s, x * s + y * c) for x, y in fish), 16.0, 12.0, 0.98, "female", 8.0, 3.6, holes=((-7.5, 39, 3.8),))
    f.plate(at(8.6, 50.2, 4.0), NEAR, UP, (2.8, 2.8, 2.8), "eye")
    for y in (4.0, 26.0):
        f.plate(at(29.0 - 0.1 * y, y + 8.0), NEAR, W.unit(at(1.0, -0.7)), (6.0, 2.2, 11.0), "fin")
    def male(pts, g):
        n = len(pts)
        w = (5.0, 10.0, 13.0, 14.0, 12.0, 8.0, 5.0)
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            A, B = at(*a), at(*b)
            d = W.unit(B - A)
            o = W.unit(np.cross(d, NEAR))
            k = 3
            for j in range(k):
                for m in range(2):
                    q = (j + 0.5) / k
                    ww = w[i] + (w[min(i + 1, 6)] - w[i]) * q
                    f.plate(A + (B - A) * q + o * ww * (m - 0.5) * 0.5, NEAR, d, (ww * 0.46, 8.0, float(np.linalg.norm(B - A)) / k * 0.92), "male")
        A, d = at(*pts[-1]), W.unit(at(*pts[-1]) - at(*pts[-2]))
        for h in (-0.7, 0.7):
            f.plate(A + 5.0 * W.unit(d + h * np.cross(d, NEAR)), NEAR, W.unit(d + h * np.cross(d, NEAR)), (5.0, 3.0, 12.0), "male tail")
    male(((-8, 6, 13), (-16, -2, 14), (-24, -11, 14), (-36, -17, 14), (-48, -18, 13), (-60, -14, 12)), 1.0)
    male(((38, 4, 13), (46, -5, 14), (56, -10, 14), (68, -9, 14), (78, -2, 13), (86, 6, 12)), -1.0)
    for k in range(4):                                                    # the last thin wash, sliding back
        for i in range(5):
            x = -92.0 + 8.0 * i + 4.0 * (k % 2)
            f.plate(at(x, top(x) + 4.0 + 3.0 * math.sin(1.9 * i + k), -12.0 + 8.0 * k), UP, RIGHT, (6.0, 2.4, 7.4), "wash")
    for i in range(24):                                                   # the moon
        a = TAU * i / 24
        f.plate(at(-46.0 + 23.0 * math.cos(a), 72.0 + 23.0 * math.sin(a), -10.0), NEAR, W.unit(at(-math.sin(a), math.cos(a))), (4.0, 4.0, 5.6), "moon")
    for i in range(-3, 4):
        for j in range(-3, 4):
            if math.hypot(i, j) < 3.3:
                f.plate(at(-46.0 + 6.0 * i, 72.0 + 6.0 * j, -10.0), NEAR, UP, (5.5, 3.0, 5.5), "moon")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OnTheHighestTide": (on_the_highest_tide, "Grunion spawning on a beach at night, the female standing on her tail in the sand.", "Twelve hours early or late and nothing comes of it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
