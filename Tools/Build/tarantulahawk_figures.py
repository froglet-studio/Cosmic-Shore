#!/usr/bin/env python3
"""A tarantula hawk dragging a spider ten times its weight to a hole in the ground."""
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


def carries_the_larder_home(seed=0):
    """A tarantula hawk with its catch: a long-legged wasp at the left, walking backwards, wings up, feelers curled,
    pulling by one leg a big furry spider that lies on its back at the right with its legs curled over it; behind the
    wasp, at the far left, the ground goes down in a round hole."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.86 * p + RIGHT * 2.0 + UP * -26.0, n, a, tuple(0.86 * v for v in s), part)
    # the spider, on its back
    sx, sy = 46.0, -27.0
    for cx, cy, a, b, n in ((sx + 22.0, sy + 2.0, 25.0, 19.0, 7), (sx - 8.0, sy, 16.0, 13.0, 5)):
        for j in range(-n, n + 1):
            x = a * j / (n + 0.6)
            r = math.sqrt(1.0 - (x / a) ** 2)
            m = max(5, int(round(TAU * b * r / 6.0)))
            for i in range(m):
                t = TAU * (i + 0.5 * (j % 2)) / m
                o = UP * math.sin(t) + NEAR * math.cos(t)
                f.plate(at(cx + x, cy) + o * b * r, W.unit(o + RIGHT * 0.8 * x / a), RIGHT, (TAU * b * r / m * 0.9, 4.0, a * 2 / (2 * n + 1) * 0.94), "spider")
                if (i + j) % 3 == 0 and r > 0.4 and math.sin(t) > -0.7:
                    f.plate(at(cx + x, cy) + o * (b * r + 5.4), W.unit(np.cross(o, RIGHT)), W.unit(o + 0.3 * RIGHT), (1.8, 1.8, 6.0), "fur")
    for i in range(4):                                                     # legs folded over it
        for g in (1.0, -1.0):
            x = sx - 20.0 + 8.0 * i
            lean = -9.0 + 6.5 * i
            pts = ((x, sy + 8.0, 9.0 * g), (x + lean, sy + 32.0, 21.0 * g), (x + 1.3 * lean + 3.0, sy + 48.0, 14.0 * g), (x + 0.9 * lean + 7.0, sy + 42.0, 5.0 * g))
            if i == 0 and g > 0:                                           # the one it is pulled by
                pts = ((x, sy + 4.0, 9.0), (x - 14.0, sy + 13.0, 11.0), (x - 27.0, sy + 17.0, 9.0))
            chain(f, pts, 7.0, 4.6, "spider leg", 6.0, step=5.4)
    # the wasp
    P = lambda x, y, z=0.0: (-38.0 + x, -6.0 + y, z)
    for x, y, w, l, t in ((27, -7, 15, 9, -0.5), (17, -1, 9, 7, -0.3), (6, 2, 19, 10, 0.0), (-4, 2, 18, 9, 0.0), (-12, 0, 6, 7, 0.2), (-19, -3, 10, 7, 0.4), (-26, -7, 14, 7.6, 0.5), (-33, -11, 14.5, 7.6, 0.55), (-40, -16, 12, 7.6, 0.6), (-46, -20.5, 8, 7, 0.65), (-51, -24.5, 3.6, 7, 0.65)):
        d = at(math.cos(t), math.sin(t))
        for g in (1.0, -1.0):
            f.plate(at(*P(x, y, 0.22 * w * g)), W.unit(NEAR * g), d, (w, 0.4 * w, l), "wasp")
    for g in (1.0, -1.0):
        f.plate(at(*P(28.0, -4.0, 9.0 * g)), NEAR, UP, (4.6, 3.0, 6.6), "eye")
        chain(f, (P(31, 0, 3.0 * g), P(37, 13, 6.0 * g), P(33, 23, 8.0 * g), P(25, 23, 8.0 * g)), 3.0, 2.6, "feeler", 3.0, step=4.6)
        chain(f, (P(31, -14, 2.0 * g), P(35, -18, 4.0)), 3.0, 2.6, "jaw", 3.0, step=4.0)
        for x, kx, ky, tx in ((9, 21, 14, 27), (0, -2, 20, -8), (-6, -24, 22, -44)):
            chain(f, (P(x, -5, 6.0 * g), P(kx, ky - 14.0, 20.0 * g), P(tx, -38.0, 26.0 * g), P(tx - 5.0, -43.0, 27.0 * g)), 5.0, 3.0, "wasp leg", 4.4, step=5.4)
        for m in range(8):                                                 # wings, up and back
            q = m / 7.0
            c = at(*P(1.0 - 44.0 * q, 14.0 + 30.0 * q, 9.0 * g + 8.0 * q * g))
            d = W.unit(at(-0.826, 0.563))
            for h in (-1.0, 1.0):
                w = 1.4 + 8.4 * math.sin(math.pi * (0.10 + 0.86 * q))
                f.plate(c + W.unit(at(0.563, 0.826)) * h * w * 0.52, NEAR, d, (w, 2.0, 7.4), "wing")
    for m in range(28):                                                    # the ground and the hole
        x = -96.0 + 7.0 * m
        if not -84.0 < x < -58.0:
            f.plate(at(x, -55.0 + 1.4 * math.sin(m), 0.0), UP, RIGHT, (60.0, 5.0, 6.6), "ground")
    for j in range(5):
        for i in range(9):
            a = math.pi + math.pi * i / 8
            f.plate(at(-71.0 + 15.0 * math.cos(a), -60.0 - 6.4 * j, 15.0 * math.sin(a)), W.unit(at(math.cos(a), 0.0, math.sin(a))), UP, (5.0, 4.0, 5.8), "burrow")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "CarriesTheLarderHome": (carries_the_larder_home, "A tarantula hawk dragging a spider ten times its weight to a hole in the ground.", "The spider is not dead. That is the point. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
