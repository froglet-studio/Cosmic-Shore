#!/usr/bin/env python3
"""Lessons on a wall: bison or cow, eagle or vulture, stalactite or stalagmite."""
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
    return RIGHT * x + UP * y + NEAR * z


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
        return s and near > 4.4, near
    for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 8.0))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), NEAR, W.unit(RIGHT * (x1 - x0) + UP * (y1 - y0)), (4.2, 6.0, L / n * 0.93), part)
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    for i in range(int(min(xs) / step) - 1, int(max(xs) / step) + 2):
        for j in range(int(min(ys) / step) - 1, int(max(ys) / step) + 2):
            x, y = step * (i + 0.5), step * (j + 0.5)
            ok, near = within(x, y)
            if not ok or any(math.hypot(x - ox - flip * k * a, y - oy - k * b) < r for a, b, r in holes):
                continue
            for g in (-1.0, 1.0):
                f.plate(at(x, y, g * (2.6 + deep * min(1.0, near / 14.0))), NEAR * g, UP, (step * 0.94, 2.6, step * 0.94), part)


BISON = [(-54, 10), (-59, -2), (-57, -16), (-51, -28), (-52, -48), (-54, -56), (-43, -56), (-42, -46), (-41, -30), (-33, -16), (-22, -10), (4, -15), (14, -24), (17, -34), (18, -48), (16, -56), (27, -56), (28, -46), (32, -26), (42, -14), (54, -24), (70, -32), (82, -30), (84, -20), (78, -4), (70, 10), (58, 18), (44, 32), (24, 46), (6, 42), (-12, 28), (-34, 20)]
COW = [(-54, 24), (-60, 14), (-58, -4), (-52, -20), (-53, -44), (-55, -54), (-44, -54), (-43, -44), (-42, -22), (-34, -12), (-10, -16), (12, -14), (20, -22), (21, -42), (19, -54), (30, -54), (30, -42), (32, -20), (38, -8), (46, 4), (56, 2), (76, -6), (82, 0), (78, 10), (66, 22), (56, 28), (44, 27), (28, 25), (0, 23), (-30, 25)]


def hump_or_level():
    """A bison and a cow, one over the other, side on: the bison all front, a mountain of a hump over its shoulders, its head slung low with a beard and short horns, shaggy to the knee, the cow level along the back, with patches, long lashes of a tail and a heavy udder."""
    f = Figure()
    spots = tuple((x + 4.4 * i, y + 4.4 * j, 3.2) for x, y, a, b in ((-40.0, 8.0, 4, 3), (-8.0, 4.0, 5, 3), (22.0, 8.0, 3, 2)) for i in range(a) for j in range(b) if (i, j) not in ((0, 0), (a - 1, b - 1)))
    for side, ox, oy, k, s, wild in ((BISON, -10.0, 50.0, 1.04, 1.0, True), (COW, 6.0, -58.0, 0.94, -1.0, False)):
        shape(f, side, ox, oy, k, "body", deep=20.0, flip=s, holes=((65.0, -4.0, 3.4),) if wild else ((64.0, 14.0, 3.0),) + spots)
        P = lambda x, y, z=0.0: at(ox + s * k * x, oy + k * y, z)
        foot = -56.0 if wild else -54.0
        for x, a in ((-38.0, 8.0), (12.0, -8.0)):
            hose(f, [P(x, -14.0, -18.0), P(x + a * 0.5, foot * 0.66, -18.0), P(x + a, foot + 3.0, -18.0)], 7.4, 4.8, 5, "leg", around=7)
        for g in (-1.0, 1.0):
            if wild:
                b = P(62.0, 13.0, 14.0 * g)
                string(f, [b, b + at(-s * 0.5, 7.0, 6.0 * g), b + at(s * 5.0, 20.0, 7.0 * g)], [9.0, 8.0, 4.0], 1.0, "horn", step=3.8)
                for i in range(9):                               # shaggy in front
                    for q in (0.0, 1.0):
                        b = P(42.0 - 5.0 * i, 26.0 - 19.0 * q - 0.7 * i, (16.0 + 7.0 * q) * g)
                        string(f, [b, b + at(-s * 2.0, -10.0, 3.0 * g), b + at(-s * 4.0, -21.0, 1.0 * g)], [5.0, 5.4, 2.6], 0.6, "wool", step=6.4)
                for i in range(4):                               # trousers of it
                    b = P(20.0 + 3.6 * i, -24.0, 12.0 * g)
                    string(f, [b, b + at(0.0, -16.0, 2.0 * g)], [4.6, 2.6], 0.7, "wool", step=6.0)
            else:
                b = P(54.0, 28.0, 7.0 * g)
                string(f, [b, b + at(-s * 1.0, 4.0, 8.0 * g), b + at(s * 5.0, 15.0, 9.0 * g)], [5.4, 4.8, 2.4], 0.8, "horn", step=5.0)
                b = P(50.0, 22.0, 12.0 * g)
                string(f, [b, b + at(-s * 7.0, 1.0, 8.0 * g), b + at(-s * 14.0, -4.0, 11.0 * g)], [5.0, 8.0, 4.0], 0.5, "ear", step=6.0)
        if wild:
            for j in range(7):                                   # beard
                b = P(72.0 - 4.4 * j, -34.0 + 2.6 * j, 5.0 * math.sin(2.2 * j))
                L = 19.0 - 2.0 * abs(j - 3)
                string(f, [b, b + at(-s * 1.0, -L * 0.6), b + at(-s * 3.0, -L)], [4.4, 4.0, 2.0], 0.7, "beard", step=5.4)
            b = P(-56.0, 8.0)
            string(f, [b, b + at(-s * 6.0, -9.0), b + at(-s * 6.0, -24.0)], [4.0, 3.4, 5.4], 0.95, "tail", step=6.0)
        else:
            u = P(-26.0, -19.0)
            shell(f, u, UP, RIGHT, NEAR, 9.0, 12.0, 10.0, 5, 11, "udder", thick=2.8)
            for g in (-1.0, 1.0):
                for x in (-5.0, 5.0):
                    f.plate(u + at(x, -11.4, 5.0 * g), NEAR, UP, (3.2, 3.2, 6.0), "udder")
            b = P(-59.0, 20.0)
            string(f, [b, b + at(-s * 6.0, -8.0), b + at(-s * 7.0, -30.0), b + at(-s * 6.0, -42.0)], [3.6, 3.0, 3.0, 3.2], 0.95, "tail", step=7.0)
            for q in (-1.0, 0.0, 1.0):
                string(f, [b + at(-s * 6.0 + 2.0 * q, -45.0), b + at(-s * 6.0 + 4.6 * q, -57.0)], [3.6, 2.6], 0.8, "tail", step=6.0)
        for i in range(14):
            for j in range(5):
                f.plate(at(ox - 82.0 + 12.4 * i, oy + k * foot - 5.0 + 1.2 * math.sin(0.9 * i + j), -26.0 + 13.0 * j), UP, RIGHT, (13.0, 3.8, 10.8), "ground")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def feathered_or_bare():
    """An eagle's head and a vulture's, side on and back to back: the eagle's flat-crowned and feathered to the bill, with a frown over the eye and a great hook, the vulture's bald, on a long bare bent neck that comes up out of a ruff of feathers, with a longer bill hooked only at the end."""
    f = Figure()

    def head(p, s, R, hook, bald):
        e = p + at(s * R * 0.42, R * 0.18)
        shell(f, p, UP, RIGHT, NEAR, R * (0.86 if not bald else 0.92), R * 1.12, R * 0.86, 10, 18, "head", thick=3.0, skip=lambda q: math.hypot(float((q - e) @ RIGHT), float((q - e) @ UP)) < max(7.0, R * 0.27))
        for g in (-1.0, 1.0):
            if not bald:                                         # the frown
                string(f, [e + at(-s * 9.0, 7.0, g * R * 0.70), e + at(s * 2.0, 7.4, g * R * 0.78), e + at(s * 12.0, 2.4, g * R * 0.66)], [4.4, 5.0, 3.6], 0.9, "brow", step=5.4)
        # the bill in slices, deep at the root
        n = 9 if not bald else 11
        L = 38.0 if not bald else 46.0
        for i in range(n):
            q = (i + 0.5) / n
            x = R * 1.02 + L * q
            top = (R * 0.34 if not bald else R * 0.20) - (0.0 if q < 0.45 else 42.0 * (q - 0.45) ** 1.7)
            low = (-R * 0.34 if not bald else -R * 0.28) - (0.0 if q < 0.55 else 40.0 * (q - 0.55) ** 1.5)
            if not bald:
                top += 5.0 * math.sin(math.pi * min(1.0, q * 1.4)) + 2.0
                low -= 20.0 * max(0.0, q - 0.62)
            m = max(1, round((top - low) / 6.0))
            half = R * 0.30 * (1.0 - q) + 1.8
            for k in range(m):
                y = low + (top - low) * (k + 0.5) / m
                for g in (-1.0, 1.0):
                    f.plate(p + at(s * x, y, g * half), W.unit(NEAR * g + RIGHT * s * 0.25), UP, (L / n * 0.92, 2.8, (top - low) / m * 0.93), "bill")
            f.plate(p + at(s * x, top + 2.0), UP, RIGHT, (max(4.0, half * 2.0), 2.8, L / n * 0.92), "bill")
        for g in (-1.0, 1.0):                                    # lower jaw, a little open
            string(f, [p + at(s * R * 0.96, -R * 0.52, g * 4.0), p + at(s * (R + L * 0.35), -R * 0.60, g * 3.4), p + at(s * (R + L * 0.62), -R * 0.62, g * 1.8)], [5.4, 4.6, 3.0], 0.8, "jaw", step=5.4)
    # the eagle, looking left
    p = at(-36.0, 34.0)
    head(p, -1.0, 27.0, 1.0, False)
    rows = 9
    for i in range(rows):                                        # neck feathers, each a point, lying down over the last
        q = i / (rows - 1)
        c = p + at(3.0 + 5.0 * q, -16.0 - 78.0 * q)
        w = 23.0 + 10.0 * q
        m = 13 + 2 * int(3 * q)
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            u = at(math.cos(a), 0.0, 0.84 * math.sin(a))
            b = c + u * w
            string(f, [b, b + u * 2.0 - UP * 9.0, b + u * 3.0 - UP * 17.0], [8.0 + 2.4 * q, 8.4 + 2.4 * q, 3.4], 0.4, "feather", step=6.4)
    # the vulture, looking right
    p = at(52.0, 52.0)
    head(p, 1.0, 20.0, 0.6, True)
    way = [p + at(-14.0, -4.0), p + at(-26.0, -20.0), p + at(-26.0, -42.0), p + at(-14.0, -62.0), p + at(-6.0, -82.0)]
    hose(f, way, 9.0, 13.0, 16, "neck", around=10)
    c = p + at(-6.0, -84.0)
    for ring, (r, L, m, y) in enumerate(((15.0, 24.0, 15, 0.0), (25.0, 27.0, 20, -7.0), (34.0, 26.0, 24, -17.0))):
        for k in range(m):                                       # the ruff
            a = TAU * (k + 0.5 * (ring % 2)) / m
            u = at(math.cos(a), 0.34 - 0.24 * ring, 0.86 * math.sin(a))
            b = c + UP * y + at(math.cos(a), 0.0, 0.86 * math.sin(a)) * r
            string(f, [b, b + u * L * 0.55, b + u * L - UP * 7.0], [6.4, 7.0, 3.4], 0.5, "ruff", step=7.0)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def down_or_up():
    """Stalactites and stalagmites in a cave: a roof hung with thin stone icicles, a drop at the tip of each, and under every one a thick blunt stump standing on the floor, and at one side a pair that have met and made a pillar."""
    f = Figure()

    def cone(x, z, y0, y1, r0, r1, part, wob):
        n = max(3, round(abs(y1 - y0) / 7.4))
        for i in range(n):
            q = (i + 0.5) / n
            r = r0 + (r1 - r0) * (q ** 0.72 if part == "icicle" else q ** 1.7)
            r *= 1.0 + 0.10 * math.sin(2.2 * i + wob)
            m = max(4, round(TAU * r / 6.4))
            L = (y1 - y0) / n
            for k in range(m):
                a = TAU * (k + 0.5 * (i % 2)) / m
                u = at(math.cos(a), 0.0, math.sin(a))
                f.plate(at(x, y0 + (i + 0.5) * L, z) + u * r, u, UP, (TAU * r / m * 0.88, 3.0, abs(L) * 0.93), part)
    spots = [(-72.0, 4.0, 46.0, 30.0, 8.0), (-44.0, -14.0, 70.0, 16.0, 7.0), (-18.0, 10.0, 52.0, 36.0, 9.0), (10.0, -8.0, 78.0, 15.0, 7.0), (34.0, 14.0, 44.0, 40.0, 10.0)]
    top, floor = 88.0, -86.0
    for i, (x, z, hang, stand, r) in enumerate(spots):
        cone(x, z, top - 4.0, top - 4.0 - hang, r, 1.4, "icicle", i)
        cone(x, z, floor + 3.0, floor + 3.0 + stand, r * 1.75, r * 0.62, "stump", i * 1.7)
        f.plate(at(x, floor + 4.6 + stand, z), UP, RIGHT, (r * 0.9, 3.0, r * 0.9), "stump")
        d = top - 4.0 - hang - 11.0 - 9.0 * (i % 3)
        shell(f, at(x, d, z), UP, RIGHT, NEAR, 4.0, 3.0, 3.0, 3, 6, "drop", thick=2.0)
        if i % 2:                                                # small ones between
            cone(x + 14.0, z + 12.0, top - 4.0, top - 30.0, 4.6, 1.2, "icicle", i)
    n = 22                                                       # the pair that met
    for i in range(n):
        q = (i + 0.5) / n
        r = 7.0 + 11.0 * abs(2.0 * q - 0.92) ** 2.2
        m = max(6, round(TAU * r / 6.6))
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            u = at(math.cos(a), 0.0, math.sin(a))
            f.plate(at(70.0, floor + (top - floor) * q, 0.0) + u * r * (1.0 + 0.08 * math.sin(3.0 * i)), u, UP, (TAU * r / m * 0.88, 3.0, (top - floor) / n * 0.93), "pillar")
    for y, s in ((top, 1.0), (floor, -1.0)):
        for i in range(16):
            for j in range(5):
                x, z = -92.0 + 12.4 * i, -28.0 + 14.0 * j
                f.plate(at(x, y + s * (1.0 + 2.6 * math.sin(0.7 * i + 1.3 * j)), z), W.unit(UP + RIGHT * 0.12 * math.cos(0.7 * i)), RIGHT, (13.2, 5.4, 12.0), "rock")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HumpOrLevel": (hump_or_level, "A bison over a cow, side on: a mountain of a hump and a beard, a level back with patches and an udder", "Same family. One of them never agreed to the fence. Each element is its own plant."),
    "FeatheredOrBare": (feathered_or_bare, "An eagle's head and a vulture's back to back: a frown and a great hook, a bald head on a bare neck out of a ruff", "One kills for its dinner and gets on the flag. Each element is its own plant."),
    "DownOrUp": (down_or_up, "Stalactites over stalagmites in a cave: thin stone icicles with a drop at the tip, blunt stumps under them, and one pair that met", "A thousand years to the finger's width, and they can already see each other. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
