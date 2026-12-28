#!/usr/bin/env python3
"""Four sounds made without a voice: a woodpecker's drum, a rattlesnake's rattle, a gorilla's chest and a cricket's wings."""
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




def sings_without_a_voice(seed=0):
    """Four animals that make their noise without a voice, two above two, bent lines of sound going out of the part that
    makes it: a woodpecker drumming on a trunk; a rattlesnake coiled with its rattle up; a gorilla beating its chest; and a
    cricket with its wings lifted and rubbed together."""
    f = Figure()

    def sound(x, y, d, r0=8.0, rings=3):
        for k in range(rings):
            r = r0 + 8.6 * k
            n = 3 + k
            for i in range(n):
                a = d + (i - (n - 1) / 2) * 5.4 / r
                f.plate(at(x + r * math.cos(a), y + r * math.sin(a)), NEAR, at(-math.sin(a), math.cos(a)), (2.0, 3.0, 4.8), "sound")
    # woodpecker
    ox, oy = -58.0, 50.0
    chain(f, ((ox + 24, oy - 46, 0), (ox + 24, oy + 46, 0)), 13.0, 12.0, "trunk", 9.0, step=7.0)
    shape(f, ((-12, -20), (-16, -4), (-12, 10), (-4, 18), (6, 14), (6, -2), (-4, -18)), ox - 4, oy, 1.0, "woodpecker", 6.0, 3.3)
    shape(f, ((-9, -6), (-16, 10), (-6, 10), (4, 8), (7, 0), (4, -8)), ox - 5, oy + 24, 1.0, "crested head", 6.0, 2.9, holes=((-1, 2, 2.1),))
    bar(f, at(ox + 2, oy + 25), at(ox + 16, oy + 27), 3.0, 3.4, "bill", 4.8)
    for y in (-6, -13):
        bar(f, at(ox + 1, oy + y), at(ox + 16, oy + y + 2), 2.4, 3.0, "foot", 4.8)
    bar(f, at(ox - 10, oy - 21), at(ox + 10, oy - 39), 5.4, 3.4, "tail propped on the trunk", 5.2)
    sound(ox + 24, oy + 28, 0.0, 14.0)
    # rattlesnake
    ox, oy = 60.0, 44.0
    for r, w in ((0, 36), (1, 29), (2, 20)):
        n = 26
        rim(f, [(ox + w * math.cos(TAU * i / n), oy - 26 + 11 * r + 9 * math.sin(TAU * i / n)) for i in range(n)], "coil", 7.0, 8.0, z=3.0 * r, step=6.0)
    chain(f, ((ox + 12, oy + 2, 4), (ox + 20, oy + 16, 4), (ox + 8, oy + 26, 4), (ox + 10, oy + 40, 4)), 6.4, 5.4, "neck", 6.0, step=5.0)
    shape(f, ((-8, -5), (-7, 5), (2, 8), (13, 3), (15, -3), (4, -7)), ox + 14, oy + 45, 1.0, "head", 9.0, 2.8, holes=((2, 1, 2.0),))
    for d in (0.25, -0.25):
        bar(f, at(ox + 30, oy + 43, 4), at(ox + 30, oy + 43, 4) + at(math.cos(d), math.sin(d)) * 10, 1.6, 2.0, "tongue", 4.8)
    chain(f, ((ox - 22, oy - 8, 0), (ox - 32, oy + 2, 0), (ox - 32, oy + 12, 0)), 5.0, 4.0, "tail", 5.0, step=4.8)
    for k in range(5):
        orb(f, ox - 32 - 0.6 * k, oy + 17 + 5.4 * k, 0.0, 4.0 - 0.45 * k, "rattle")
    sound(ox - 34, oy + 34, 2.0, 12.0)
    # gorilla
    ox, oy = -58.0, -74.0
    shape(f, ((-14, -30), (-22, -12), (-26, 10), (-18, 24), (0, 27), (18, 24), (26, 10), (22, -12), (14, -30)), ox, oy, 1.0, "gorilla", 8.0, 3.9, holes=((-9, 6, 9.4), (9, 6, 9.4)))
    shape(f, ((-13, -8), (-14, 4), (-9, 14), (0, 22), (9, 14), (14, 4), (13, -8), (0, -13)), ox, oy + 36, 1.0, "crested head", 10.0, 3.1, holes=((-5, 3, 2.3), (5, 3, 2.3)))
    for s in (-1.0, 1.0):
        chain(f, ((ox + s * 25, oy + 18, 3), (ox + s * 42, oy + 2, 6), (ox + s * 28, oy - 6, 12), (ox + s * 11, oy + 4, 14)), 9.0, 7.0, "arm", 6.0, step=5.2)
        orb(f, ox + s * 8, oy + 6, 15.0, 5.4, "fist on its chest")
        chain(f, ((ox + s * 11, oy - 30, 2), (ox + s * 17, oy - 40, 3)), 9.0, 9.0, "leg", 7.0, step=5.2)
    sound(ox + 44, oy + 14, 0.35, 8.0, 2)
    sound(ox - 44, oy + 14, math.pi - 0.35, 8.0, 2)
    # cricket
    ox, oy = 62.0, -78.0
    chain(f, ((ox - 24, oy - 6, 0), (ox - 6, oy - 2, 0), (ox + 14, oy, 0)), 9.0, 11.0, "cricket", 8.0, step=5.0)
    shape(f, ((-7, -9), (-7, 7), (1, 9), (7, 4), (7, -6), (1, -10)), ox + 23, oy, 1.0, "head", 7.0, 2.9, holes=((2, 2, 2.2),))
    for z in (4.0, -4.0):
        chain(f, ((ox + 26, oy + 8, z), (ox + 38, oy + 22, z), (ox + 54, oy + 28, z)), 1.9, 1.6, "long feeler", 2.0, step=5.2)
        chain(f, ((ox - 6, oy - 4, 2 * z), (ox - 28, oy + 18, 2.5 * z), (ox - 34, oy - 20, 2.5 * z)), 5.4, 2.6, "bent hind leg", 4.4, step=5.0)
        for x in (4, 14):
            chain(f, ((ox + x, oy - 6, z), (ox + x + 5, oy - 14, z), (ox + x + 3, oy - 21, z)), 2.4, 2.0, "leg", 2.6, step=4.4)
        chain(f, ((ox - 26, oy - 7, z), (ox - 42, oy - 8 + z, z)), 2.0, 1.8, "tail prong", 2.0, step=5.0)
    shape(f, ((10, 5), (4, 22), (-14, 34), (-24, 34), (-22, 24), (-8, 8)), ox + 2, oy + 4, 1.0, "lifted wing", 3.0, 3.4)
    sound(ox - 14, oy + 32, 1.75, 11.0)
    bar(f, at(ox - 44, oy - 24), at(ox + 42, oy - 24), 3.6, 9.0, "ground", 7.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SingsWithoutAVoice": (sings_without_a_voice, "Four sounds made without a voice: a woodpecker's drum, a rattlesnake's rattle, a gorilla's chest and a cricket's wings.", "Percussion and strings. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
