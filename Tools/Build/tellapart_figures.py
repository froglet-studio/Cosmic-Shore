#!/usr/bin/env python3
"""Lessons on a wall: one hump or two, bee or wasp, two elephants."""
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


DROMEDARY = [(-50, 24), (-58, 14), (-58, -10), (-54, -12), (-54, 8), (-50, 6), (-47, -14), (-50, -34), (-47, -56), (-51, -61), (-38, -61), (-40, -36), (-37, -16), (-30, -6), (-14, -10), (4, -10), (16, -6), (20, -20), (18, -38), (20, -56), (16, -61), (29, -61), (28, -38), (31, -18), (36, 0), (46, 4), (56, 14), (62, 32), (66, 44), (77, 40), (86, 36), (88, 42), (84, 50), (74, 56), (67, 62), (64, 57), (56, 52), (50, 36), (42, 24), (30, 22), (18, 28), (8, 44), (-2, 56), (-12, 57), (-22, 46), (-32, 32)]
BACTRIAN = [(-50, 22), (-58, 14), (-58, -10), (-54, -12), (-54, 8), (-50, 6), (-47, -14), (-50, -34), (-47, -56), (-51, -61), (-38, -61), (-40, -36), (-37, -16), (-30, -8), (-14, -12), (4, -12), (16, -8), (20, -20), (18, -38), (20, -56), (16, -61), (29, -61), (28, -38), (31, -18), (36, -2), (46, -4), (54, 6), (59, 28), (66, 38), (77, 35), (86, 31), (88, 37), (84, 45), (74, 51), (67, 57), (64, 52), (55, 48), (47, 34), (40, 24), (35, 30), (30, 48), (24, 56), (17, 48), (10, 30), (0, 21), (-9, 24), (-14, 42), (-21, 54), (-29, 50), (-36, 34)]


def hump_or_two():
    """Two camels one over the other, side on and walking: the upper with a single tall hump and thin legs, the lower with two humps and a beard down its throat, each on its own strip of sand."""
    f = Figure()
    shape(f, DROMEDARY, -16.0, 58.0, 0.92, "camel", deep=9.0, holes=((72.0, 51.0, 3.2),))
    shape(f, BACTRIAN, 16.0, -70.0, 0.92, "camel", deep=9.0, holes=((72.0, 46.0, 3.2),), flip=-1.0)
    for k in range(7):                                           # the beard, and a tuft on each hump
        q = k / 6
        p = at(16.0 - 0.92 * (40.0 + 20.0 * q), -70.0 + 0.92 * (-3.0 + 26.0 * q))
        string(f, [p, p + at(-3.0, -8.0), p + at(-1.0, -15.0)], [4.4, 3.6, 2.4], 0.9, "beard", step=6.0)
    for (ox, s), y in (((-16.0, 1.0), 58.0), ((16.0, -1.0), -70.0)):      # the legs of the far side, a step behind
        for x, lean in ((-33.0, 11.0), (25.0, -11.0)):
            a = at(ox + s * 0.92 * x, y - 14.0, -13.0)
            string(f, [a, a + at(s * lean * 0.6, -20.0), a + at(s * lean, -41.0)], [8.0, 6.4, 6.0], 0.9, "leg", step=7.0)
        for i in range(17):                                      # sand
            x = -72.0 + 9.0 * i
            for z in (-12.0, 0.0, 12.0):
                f.plate(at(ox + x, y - 60.4 - 1.2 * math.sin(0.9 * i + z), z), W.unit(UP + RIGHT * 0.12 * math.cos(0.9 * i + z)), RIGHT, (10.8, 3.6, 8.4), "sand")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def bee_or_wasp():
    """A honeybee and a wasp side by side, seen from above, heads up: the bee stout and furry with a fat ball of pollen on each hind leg, the wasp smooth and slim with a waist like a thread, bold bands and a long point to its tail."""
    f = Figure()

    def wing(b, a, g, L, w):
        d = at(math.cos(a) * g, math.sin(a), 0.12)
        e = W.unit(np.cross(NEAR, d))
        n = max(5, int(L / 6.6))
        for i in range(n):
            q = (i + 0.5) / n
            ww = w * (0.40 + 0.78 * math.sin(math.pi * min(1.0, 0.08 + 0.82 * q)))
            for t in (-1.0, 1.0):
                f.plate(b + d * L * q + e * ww * 0.27 * t, NEAR, d, (ww * 0.46, 2.4, L / n * 0.92), "wing")

    def leg(pts, wide=5.0):
        string(f, pts, [wide, wide, wide * 0.8, wide * 0.6][:len(pts)], 0.9, "leg", step=6.0)
    for x, bee in ((-61.0, True), (61.0, False)):
        o = at(x, 0.0)
        if bee:
            tail, L, r = o - UP * 40.0, 39.0, 22.0
            chest, hr = o + UP * 17.0, 20.0
            head = o + UP * 45.0
        else:
            tail, L, r = o - UP * 52.0, 43.0, 15.0
            chest, hr = o + UP * 19.0, 14.0
            head = o + UP * 43.0
        band = 11.0 if bee else 9.4
        def gone(p, tail=tail, L=L, band=band):
            y = float((p - tail) @ UP) + L
            return y > 8.0 and (y % band) < band * 0.40 and y < 2 * L - 6.0
        if bee:
            body(f, [tail + UP * L * k for k in (0.98, 0.84, 0.5, 0.1, -0.4, -0.8, -1.0)], [8.0, r * 0.76, r, r, r * 0.84, r * 0.48, 4.0], [6.0, r * 0.6, r * 0.8, r * 0.8, r * 0.68, r * 0.4, 3.0], 16, 18, "belly", skip=gone, thick=3.0)
        else:                                                    # an egg drawn out to a point
            pts = [tail + UP * L * k for k in (1.0, 0.84, 0.5, 0.1, -0.4, -0.86, -1.12)]
            body(f, pts, [2.6, 9.0, r, r, r * 0.76, r * 0.34, 1.6], [2.4, 8.0, r * 0.8, r * 0.8, r * 0.6, r * 0.3, 1.6], 17, 15, "belly", skip=gone, thick=3.0)
            string(f, [tail + UP * L * 1.02, chest - UP * 13.0], [4.4, 4.4], 0.95, "waist", step=5.0)
        shell(f, chest, UP, RIGHT, NEAR, hr * 0.96, hr, hr * 0.8, 8, 17, "chest", thick=3.0)
        w = 13.0 if bee else 12.0
        eyes = [head + at(w * 0.66 * g, 1.0, 6.0) for g in (-1.0, 1.0)]
        shell(f, head, UP, RIGHT, NEAR, 9.0, w, 8.4, 6, 14, "head", thick=2.8, skip=lambda p, eyes=eyes: any(np.linalg.norm(p - e) < 4.8 for e in eyes))
        for g in (-1.0, 1.0):
            string(f, [head + at(4.0 * g, 8.0), head + at(9.0 * g, 20.0, 4.0), head + at((22.0 if bee else 19.0) * g, 25.0 if bee else 34.0, 4.0)], [3.6, 3.4, 3.0], 0.9, "feeler", step=6.0)
            b = chest + at(g * hr * 0.66, 4.0, 9.0)
            wing(b, 0.40 if bee else 0.46, g, 45.0 if bee else 47.0, 16.0 if bee else 14.0)
            wing(b - UP * 9.0, -0.12, g, 34.0 if bee else 35.0, 12.0 if bee else 10.0)
            s = 1.0 if bee else 1.12
            z = -7.0
            leg([chest + at(g * hr * 0.8, 9.0, z), chest + at(g * 27.0 * s, 24.0 * s, z), chest + at(g * 34.0 * s, 42.0 * s, z)], 4.6)
            leg([chest + at(g * hr * 0.9, -7.0, z), chest + at(g * 34.0 * s, -20.0 * s, z), chest + at(g * 43.0 * s, -36.0 * s, z)], 4.6)
            leg([chest + at(g * hr * 0.6, -14.0, z), chest + at(g * 28.0 * s, -34.0 * s, z), chest + at(g * 31.0 * s, -58.0 * s, z), chest + at(g * 38.0 * s, -76.0 * s, z)], 6.4 if bee else 4.4)
            if bee:                                              # what it has gathered
                shell(f, chest + at(g * 31.0, -48.0, z), UP, RIGHT, NEAR, 12.0, 8.0, 8.0, 5, 9, "pollen", thick=3.0)
        if bee:                                                  # its fur
            for k in range(54):
                h = 1.0 - 2.0 * (k + 0.5) / 54
                c = k * 2.39996
                q = math.sqrt(1.0 - h * h)
                u = RIGHT * math.cos(c) * q + NEAR * math.sin(c) * q + UP * h
                if float(u @ NEAR) < -0.3 or abs(h) > 0.9:
                    continue
                p = chest + RIGHT * float(u @ RIGHT) * (hr + 4.4) + UP * h * (hr + 3.4) + NEAR * float(u @ NEAR) * (hr * 0.8 + 4.4)
                f.plate(p, W.unit(np.cross(u, UP + NEAR * 0.1)), u, (2.0, 2.0, 6.4), "fur")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def two_elephants():
    """Two elephants' heads face on, one over the other: the upper with ears like two great sails wider than itself, a round brow and long tusks, the lower with small ears folded over at the top, a brow in two bumps and tusks that hardly show, a trunk hanging from each."""
    f = Figure()

    def ear(o, side, g, part="ear"):
        """An ear as an outline (x out from the head, y up), dished back."""
        side = [(o[0] + g * x, o[1] + y) for x, y in side]
        n = len(side)
        xs, ys = [p[0] for p in side], [p[1] for p in side]
        step = 5.4
        def within(x, y):
            c, j = False, n - 1
            near = 1e9
            for i in range(n):
                (x0, y0), (x1, y1) = side[i], side[j]
                if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                    c = not c
                q = min(1.0, max(0.0, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2 + 1e-9)))
                near = min(near, math.hypot(x - x0 - q * (x1 - x0), y - y0 - q * (y1 - y0)))
                j = i
            return c and near > 4.6
        deep = lambda x: -6.0 - 0.0042 * (abs(x) - 18.0) ** 2
        for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
            L = math.hypot(x1 - x0, y1 - y0)
            m = max(1, round(L / 8.0))
            for i in range(m):
                q = (i + 0.5) / m
                x, y = x0 + (x1 - x0) * q, y0 + (y1 - y0) * q
                f.plate(at(x, y, deep(x)), W.unit(NEAR + RIGHT * g * 0.0084 * (abs(x) - 18.0)), W.unit(at(x1 - x0, y1 - y0)), (4.8, 5.0, L / m * 0.93), part)
        for i in range(int(min(xs) / step) - 1, int(max(xs) / step) + 2):
            for k in range(int(min(ys) / step) - 1, int(max(ys) / step) + 2):
                x, y = step * (i + 0.5), step * (k + 0.5)
                if within(x, y):
                    f.plate(at(x, y, deep(x)), W.unit(NEAR + RIGHT * g * 0.0084 * (abs(x) - 18.0)), UP, (step * 0.93, 3.0, step * 0.93), part)

    def head(y, bumps, trunk, tusk):
        o = at(0.0, y)
        eyes = [at(14.0 * g, y + 2.0, 12.0) for g in (-1.0, 1.0)]
        def gone(p):
            return any(math.hypot(float((p - e) @ RIGHT), float((p - e) @ UP)) < 5.0 for e in eyes) and float(p @ NEAR) > 0
        if bumps:
            for g in (-1.0, 1.0):
                shell(f, at(11.4 * g, y + 21.0, 0.0), UP, RIGHT, NEAR, 15.0, 11.0, 15.0, 6, 12, "brow", thick=3.0)
        shell(f, o + UP * (4.0 if not bumps else 0.0), UP, RIGHT, NEAR, 28.0 if not bumps else 22.0, 23.0, 19.0, 10, 19, "head", thick=3.0, skip=gone)
        z = 17.0
        way = [at(0.0, y - 12.0, z), at(0.0, y - 26.0, z + 5.0), at(trunk * 0.1, y - 40.0, z + 5.0), at(trunk * 0.45, y - 52.0, z + 6.0), at(trunk, y - 55.0, z + 9.0), at(trunk * 1.35, y - 48.0, z + 11.0)]
        m = 13
        hose(f, way, 9.6, 4.6, m, "trunk", around=10)
        for g in (-1.0, 1.0):
            string(f, [at(12.0 * g, y - 15.0, z - 3.0), at(19.0 * g, y - 17.0 - 0.6 * tusk, z + 0.24 * tusk), at((21.0 - 0.10 * tusk) * g, y - 17.0 - tusk, z + 0.55 * tusk)] if tusk > 16.0 else [at(12.0 * g, y - 15.0, z - 3.0), at(15.0 * g, y - 17.0 - tusk, z + 4.0)], [7.4, 6.4, 3.4][:3 if tusk > 16.0 else 2], 0.95, "tusk", step=6.0)
    big = [(0, 24), (10, 34), (30, 40), (54, 36), (68, 24), (72, 4), (66, -16), (54, -34), (40, -48), (30, -50), (22, -40), (12, -24), (2, -14)]
    small = [(0, 16), (8, 24), (22, 24), (33, 16), (36, 4), (32, -12), (24, -28), (17, -34), (12, -26), (6, -12), (0, -8)]
    for g in (-1.0, 1.0):
        ear((22.0 * g, 72.0), big, g)
        ear((22.0 * g, -54.0), small, g)
        for k in range(4):                                       # the small ear's top edge, turned over
            a = at(g * (28.0 + 7.4 * k), -54.0 + (18.0, 21.0, 20.0, 15.0)[k], 1.0)
            f.plate(a, W.unit(NEAR + UP * 0.6), RIGHT, (7.4, 3.0, 7.0), "fold")
    head(72.0, False, 15.0, 36.0)
    head(-56.0, True, -15.0, 8.0)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HumpOrTwo": (hump_or_two, "Two camels, one over the other: one with a single hump, one with two and a beard", "Lay the letter D on its side, or the letter B. That is the whole lesson. Each element is its own plant."),
    "BeeOrWasp": (bee_or_wasp, "A honeybee and a wasp side by side: one stout and furry with pollen on its legs, one slim with a thread for a waist", "One is after your flowers and one is after your lunch. Look at the waist. Each element is its own plant."),
    "TwoElephants": (two_elephants, "Two elephants' heads face on: one with ears like sails and long tusks, one with small ears and a brow in two bumps", "Cousins from two sides of a sea. One of them carries its map in its ears. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
