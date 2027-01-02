#!/usr/bin/env python3
"""Striped piglets, and a cockerel at sunrise."""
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


def pyjamas():
    """A wild boar sow out with her young: the sow side on, high in the shoulder and low behind, a ridge of bristles standing along her back, a long wedge of a snout to the ground, a thin tail; before and behind her two small piglets, each striped from nose to tail with long bands that have dark gaps between them."""
    f = Figure()
    put = f.plate                                                        # the whole family stands lower, so that the crystal hangs over the sow's shoulders
    f.plate = lambda p, n, a, s, part: put(0.88 * p + RIGHT * 0.0 + UP * -5.0, n, a, tuple(0.88 * v for v in s), part)
    G = -92.0
    for i in range(14):
        f.plate(at(-91.0 + 14.0 * i, G - 6.0 + 1.4 * math.sin(1.9 * i)), NEAR, UP, (13.4, 66.0, 10.0), "ground")
    X, Y = 0.0, G
    sow = f.plate                                                        # the sow, four fifths of her drawn size
    f.plate = lambda p, n, a, s, part: sow(at(-11.0, G) + 0.8 * (p - at(0.0, G)), n, a, tuple(0.8 * v for v in s), part)
    back = tuple((x, lo + 12.0, hi + 10.0) for x, lo, hi in ((-46.0, 34.0, 62.0), (-39.4, 27.0, 70.0), (-32.8, 25.0, 74.0), (-26.2, 25.0, 76.0), (-19.6, 25.0, 78.0), (-13.0, 25.0, 80.0), (-6.4, 25.0, 83.0), (0.2, 24.0, 86.0), (6.8, 24.0, 88.0), (13.4, 25.0, 88.0), (20.0, 28.0, 85.0)))
    for x, lo, hi in back:
        for m in range(2):
            h = (hi - lo) / 2
            f.plate(at(X + x, Y + lo + h * (m + 0.5)), NEAR, UP, (6.4, 34.0, h * 0.985), "boar")
        a = -0.45
        f.plate(at(X + x - 3.0, Y + hi + 5.0), NEAR, at(math.sin(a), math.cos(a)), (3.4, 6.0, 10.0 + 0.09 * (x + 46.0)), "bristle")
    for x, lo, hi in ((26.6, 28.0, 82.0), (33.0, 26.0, 77.0), (39.4, 23.0, 69.0), (45.8, 20.0, 58.0), (52.2, 17.0, 46.0), (58.6, 13.0, 37.0), (65.0, 10.0, 29.0), (71.4, 8.0, 23.0)):
        f.plate(at(X + x, Y + (lo + hi) / 2 + 10.0 * (71.4 - x) / 45.0), NEAR, UP, (6.2, 25.0 - 0.28 * (x - 26.0), hi - lo), "head")
    f.plate(at(X + 76.6, Y + 14.0), NEAR, UP, (3.4, 13.0, 15.0), "nose")
    f.plate(at(X + 41.0, Y + 62.0, 13.6), NEAR, UP, (4.6, 3.0, 4.6), "eye")
    for z in (11.0, -11.0):
        f.plate(at(X + 29.0, Y + 98.0, z), NEAR, W.unit(at(-0.35, 1.0)), (10.0, 4.0, 17.0), "ear")
    for x, z, a in ((-38.0, 11.0, -3.0), (-30.0, -11.0, 6.0), (8.0, 11.0, -2.0), (17.0, -11.0, 5.0)):
        chain(f, ((X + x, Y + 38.0), (X + x + a, Y + 19.0), (X + x + 0.4 * a, Y)), 11.0, 7.0, "leg", 9.0, step=9.0, z=z)
    chain(f, ((X - 50.0, Y + 70.0), (X - 57.0, Y + 56.0), (X - 56.0, Y + 40.0)), 3.4, 3.0, "tail", 3.4, step=8.0)
    f.plate = sow
    def piglet(x0, z, s, k):
        for m in range(8):                                               # a small round barrel, and three long bands standing proud of it
            a = 4.7 * (m - 3.5)
            q = a / 19.5
            hh = 23.0 * math.sqrt(1.0 - q * q)
            f.plate(at(x0 + s * k * a, Y + k * 20.5, z), NEAR, UP, (4.5 * k, 15.0 * k, hh * k), "piglet")
        for y, L in ((14.6, 24.0), (20.8, 32.0), (27.0, 24.0)):
            for m in range(3):
                f.plate(at(x0 + s * k * L * (m - 1) / 3, Y + k * y, z + 10.0 * k), NEAR, RIGHT, (2.8 * k, 3.6 * k, L / 3 * k * 0.97), "stripe")
        for a, lo, hi in ((19.6, 13.0, 31.0), (24.2, 12.0, 27.0), (28.8, 11.0, 22.0), (33.4, 11.0, 18.0)):
            f.plate(at(x0 + s * k * a, Y + k * (lo + hi) / 2, z), NEAR, UP, (4.4 * k, 11.0 * k, (hi - lo) * k), "pighead")
        f.plate(at(x0 + s * k * 18.0, Y + k * 34.0, z), NEAR, W.unit(at(-0.3 * s, 1.0)), (4.6 * k, 9.0 * k, 7.0 * k), "pighead")
        f.plate(at(x0 + s * k * 23.0, Y + k * 22.0, z + 7.0 * k), NEAR, UP, (3.4 * k, 3.0 * k, 3.4 * k), "pigeye")
        for a in (-12.0, -5.0, 7.0, 13.0):
            f.plate(at(x0 + s * k * a, Y + 5.0 * k, z + (3.0 if a in (-12.0, 7.0) else -3.0)), NEAR, UP, (3.6 * k, 4.0 * k, 11.0 * k), "pigleg")
    piglet(83.0, 6.0, -1.0, 0.92)
    piglet(-78.0, 6.0, 1.0, 0.92)
    del f.plate
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def everybody_up():
    """A cockerel crowing at sunrise: he stands on a hump of earth at the left, chest out and neck stretched up, beak wide open, a toothed comb, hanging wattles, and a great fountain of curved tail feathers; at the right half a sun is coming over the edge of the world with its rays spread."""
    f = Figure()
    put = f.plate                                                        # the whole scene a little smaller and to the right, so that the crystal hangs before his chest
    f.plate = lambda p, n, a, s, part: put(0.92 * p + RIGHT * 9.0 + UP * 0.0, n, a, tuple(0.92 * v for v in s), part)
    for i in range(14):
        x = -91.0 + 14.0 * i
        h = 10.0 + 24.0 * math.exp(-((x + 42.0) / 26.0) ** 2)
        f.plate(at(x, -106.0 + h / 2), NEAR, UP, (13.4, 48.0, h), "ground")
    T = -73.0
    X = -44.0
    for x, lo, hi in ((-26.0, 38.0, 58.0), (-19.6, 32.0, 60.0), (-13.2, 28.0, 60.0), (-6.8, 26.0, 61.0), (-0.4, 26.0, 64.0), (6.0, 28.0, 72.0), (12.4, 31.0, 82.0), (18.8, 37.0, 84.0)):
        f.plate(at(X + x, T + (lo + hi) / 2), NEAR, UP, (6.2, 0.6 * min(44.0, hi - lo), hi - lo), "cock")
    d = W.unit(at(0.22, 1.0))
    for m in range(4):                                                   # the stretched neck
        f.plate(at(X + 15.0, T + 86.0) + d * (6.4 * m), NEAR, d, (21.0 - 2.4 * m, 16.0 - 1.4 * m, 6.2), "neck")
    H = at(X + 24.0, T + 116.0)
    h = W.unit(at(1.0, 0.45))
    for m, w in enumerate((13.0, 17.0, 16.0, 12.0)):
        f.plate(H + h * (5.0 * (m - 1)), NEAR, h, (w, 12.0, 4.8), "head")
    f.plate(H + h * 5.0 + NEAR * 7.0 + UP * 2.0, NEAR, h, (4.0, 3.0, 4.0), "eye")
    for a, y in ((0.75, 3.6), (0.05, -3.6)):                             # the open beak
        u = at(math.cos(a), math.sin(a))
        for m in range(3):
            f.plate(H + h * 13.0 + UP * y + u * (3.0 + 5.0 * m), NEAR, u, (6.0 - 1.7 * m, 6.0 - m, 4.8), "beak")
    for m, L in enumerate((10.0, 14.0, 15.0, 13.0, 9.0)):                # the comb
        a = -0.75 + 0.33 * m
        u = at(math.sin(a), math.cos(a))
        f.plate(H + at(-1.0, 3.0) + u * (8.0 + L / 2), NEAR, u, (4.4, 4.0, L), "comb")
    for m in range(2):
        f.plate(H + at(9.0 + 0.6 * m, -11.0 - 6.0 * m), NEAR, UP, (6.6 - 1.4 * m, 5.0, 5.8), "wattle")
    for j, (a, L, c) in enumerate(((2.55, 62.0, 0.95), (2.3, 70.0, 1.1), (2.05, 74.0, 1.25), (1.8, 70.0, 1.35))):   # the tail, a fountain
        p = at(X - 24.0, T + 52.0 + 2.0 * j)
        n = 8
        for m in range(n):
            q = (m + 0.5) / n
            b = a + 2.0 * c * q ** 1.4 * 0.95
            u = at(math.cos(b), math.sin(b))
            p = p + u * L / n * 0.5
            f.plate(p, NEAR, u, (6.6 - 3.0 * q, 3.6, L / n * 0.96), "tail")
            p = p + u * L / n * 0.5
    for m in range(5):                                                   # the wing
        f.plate(at(X + 5.0 - 6.6 * m, T + 50.0 - 2.4 * m, 15.0), NEAR, W.unit(at(-0.9, -0.42)), (17.0 - 2.0 * m, 4.0, 8.2), "wing")
    for x, z in ((-4.0, 7.0), (4.0, -7.0)):
        chain(f, ((X + x, T + 27.0), (X + x - 3.0, T + 14.0), (X + x, T + 2.0)), 5.4, 3.4, "leg", 4.4, step=7.0, z=z)
        f.plate(at(X + x + 4.0, T + 0.6, z), UP, RIGHT, (6.0, 2.8, 13.0), "foot")
    S = at(56.0, -92.0)                                                  # half a sun
    for m in range(9):
        u = (m - 4) / 4.6
        h = 36.0 * math.sqrt(1.0 - u * u)
        f.plate(S + at(36.0 * u, h / 2), NEAR, UP, (7.5, 14.0, h), "sun")
    for m in range(7):
        a = math.pi * (0.06 + 0.88 * m / 6)
        u = at(math.cos(a), math.sin(a))
        L = 20.0 if m % 2 else 27.0
        for n in range(2):
            f.plate(S + u * (45.0 + L * (n + 0.5) / 2), NEAR, u, (5.0 - n, 5.0, L / 2 * 0.95), "ray")
    del f.plate
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "StripedForTheWoods": (pyjamas, "A wild boar sow with a ridge of bristles, and two small piglets striped from nose to tail.", "They grow out of the stripes, and into the temper. Each element is its own plant."),
    "EverybodyUp": (everybody_up, "A cockerel crowing on a hump of earth while half a sun comes up with its rays spread.", "He is quite sure that he does it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
