#!/usr/bin/env python3
"""How high birds fly: a gull over the waves, a stork over the hills, geese over the highest mountain, and a vulture over all."""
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




def strip(f, ox, y, part="ground", w=44.0):
    chain(f, ((ox - w, y - 1, 0), (ox, y + 1, 0), (ox + w, y - 1, 0)), 5.0, 5.0, part, 10.0, step=7.0)


def legs(f, ox, oy, xs, top, w, part="leg"):
    """Legs from the height top down to the ground, near ones in front and far ones behind."""
    for k, x in enumerate(xs):
        z = 7 if k % 2 else -7
        chain(f, ((ox + x, oy + top, z), (ox + x - 1, oy + 0.5 * top, z), (ox + x + 1, oy + 5, z)), w, 0.8 * w, part, 0.8 * w, step=5.2)


def beast(f, ox, oy, pts, part, eye=None, r=4.4, step=3.6, deep=1.0):
    """A whole outline filled in, with a hole for an eye and a lone tile in it."""
    shape(f, pts, ox, oy, 1.0, part, deep, step, holes=((eye[0], eye[1], r),) if eye else ())
    if eye:
        f.plate(at(ox + eye[0], oy + eye[1], 3), NEAR, UP, (3.3, 4.0, 3.3), "eye")

def above_the_weather():
    """How high birds fly, against a ruler that stands at the left from the sea to the top of the sky: at the foot a gull close over the waves; a stork gliding above low hills; a goose in line with others over the snowy top of the highest mountain; and above everything a vulture with its broad fingered
    wings spread, higher than an aeroplane needs to be."""
    f = Figure()
    for i in range(32):
        f.plate(at(-92, -88 + 5.8 * i), NEAR, UP, (3.4, 6.0, 5.5), "ruler")
    for i in range(12):
        big = i % 2 == 0
        f.plate(at(-92 + (8 if big else 5.4), -86 + 15.8 * i), NEAR, RIGHT, (2.6, 4.0, 13.0 if big else 7.6), "mark on the ruler")
    for i in range(31):
        f.plate(at(-74 + 5.6 * i, -86 + 2.2 * math.sin(i * 0.9)), NEAR, W.unit(RIGHT + UP * 0.35 * math.cos(i * 0.9)), (3.6, 9.0, 5.4), "sea")
    M = [(-22, -80), (-6, -52), (2, -56), (14, -28), (22, -30), (42, 14), (50, 6), (58, -14), (66, -12), (84, -48), (92, -80)]
    shape(f, M, 0.0, 0.0, 1.0, "highest mountain", 1.0, 5.2, holes=[(x, y, 2.3) for x, y in ((27, -14), (31, -18), (36, -10), (41, -19), (46, -9), (52, -19), (57, -17), (61, -24))])
    def bird(cx, cy, k, up, neck, legs, fingers, part, side=1):
        for i in range(7):
            q = i / 6
            f.plate(at(cx - k * 13 + k * 26 * q, cy), NEAR, RIGHT, (k * (3.0 + 6.4 * math.sin(math.pi * q)), 5.0, k * 4.1), part)
        for j in range(4):
            f.plate(at(cx - k * (15 + 1.4 * j), cy - k * (2.4 - 1.6 * j)), NEAR, W.unit(-RIGHT + UP * (0.45 * j - 0.7)), (k * 2.2, 3.0, k * 8.0), "tail of the " + part)
        n = max(2, round(k * neck / 4.0))
        for j in range(n):
            f.plate(at(cx + k * 13 + neck * k * (j + 0.5) / n, cy + k * 1.6 + k * 0.10 * j), NEAR, RIGHT, (k * 2.8, 4.0, neck * k / n * 0.94), "neck of the " + part)
        hx = cx + k * (14.5 + neck)
        orb(f, hx, cy + k * 2.4, 0, k * 2.8, "head of the " + part, 3.0)
        f.plate(at(hx + k * 5.4, cy + k * 1.6), NEAR, RIGHT, (k * 1.8, 3.0, k * (9.0 if legs else 5.0)), "bill of the " + part)
        if legs:
            f.plate(at(cx - k * 21, cy - k * 3.0), NEAR, W.unit(RIGHT + UP * 0.1), (1.4, 2.4, k * 16.0), "trailing legs")
        for s, l in ((1, 1.0), (-1, 0.72)):
            d = W.unit(UP * (up * s if s > 0 else 0.5 * up) + RIGHT * (-0.35 if s > 0 else -0.75))
            m = 6
            for j in range(m):
                q = (j + 0.5) / m
                f.plate(at(cx + k * 3, cy + k * 2, 3 * s) + d * k * l * 30 * q, NEAR, d, (k * (13.0 - 5.0 * q), 3.0, k * l * 30 / m * 0.94), "wing of the " + part)
            for j in range(5 if fingers else 0):
                e = W.unit(d + np.cross(d, NEAR) * (0.36 * (j - 2)))
                f.plate(at(cx + k * 3, cy + k * 2, 3 * s) + d * k * l * 30 + e * k * 5.6, NEAR, e, (k * 1.5, 2.4, k * 10.0), "finger of the wing")
    bird(-42.0, -62.0, 0.62, 1.0, 2.0, False, False, "gull")
    bird(-46.0, -14.0, 0.8, 1.0, 13.0, True, True, "stork")
    for x, y in ((4, 38), (-22, 50), (-48, 38)):
        bird(x, y, 0.56, 1.0 if x != -22 else 0.8, 11.0, False, False, "goose")
    bird(48.0, 62.0, 1.12, 0.8, 3.0, False, True, "vulture")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AboveTheWeather": (above_the_weather, "How high birds fly: a gull over the waves, a stork over the hills, geese over the highest mountain, and a vulture over all.", "The vulture says it is for the view. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
