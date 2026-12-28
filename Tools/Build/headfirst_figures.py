#!/usr/bin/env python3
"""A duck upended, a gull with an urchin, a squirrel in the air."""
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


def ground(f, x0, x1, y, part="ground", rows=4, deep=22.0, wave=0.8):
    n = round((x1 - x0) / 7.2)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        for g in range(rows):
            f.plate(at(x, y + wave * math.sin(1.3 * i + 0.8 * g), deep * (0.5 - (g + 0.5) / rows) * 2 / 2 * 1.4), UP, RIGHT, (deep * 1.4 / rows * 0.92, 4.0, (x1 - x0) / n * 0.93), part)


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


def down_for_dinner():
    """How a duck feeds, in three pictures from left to right along one line of water: afloat with its head up, its head and neck gone under, and standing on its head with its tail straight up and its feet out, its bill in the weed at the bottom."""
    f = Figure()
    S, B = 14.0, -66.0

    def pond(skip):
        for g in range(4):
            z = 21.0 - 14.0 * g
            for i in range(29):
                x = -95.0 + 190.0 * (i + 0.5) / 29
                if any(abs(x - c) < w and abs(z) < 12.0 for c, w in skip):
                    continue
                y = S + 1.6 * math.sin(0.33 * x + 0.8 * g)
                f.plate(at(x, y, z), W.unit(UP - RIGHT * 0.5 * math.cos(0.33 * x + 0.8 * g)), W.unit(RIGHT + UP * 0.5 * math.cos(0.33 * x + 0.8 * g)), (10.0, 2.8, 6.1), "water")
        for i in range(29):                                              # the bottom of the pond
            x = -95.0 + 190.0 * (i + 0.5) / 29
            for g in range(3):
                f.plate(at(x, B + 1.4 * math.sin(0.2 * x), 14.0 - 14.0 * g), UP, RIGHT, (12.6, 4.0, 6.1), "mud")
    # one: afloat, looking about
    float_ = ((-27.0, 9.0), (-30.0, 15.0), (-23.0, 11.0), (-8.0, 13.0), (4.0, 11.0), (8.0, 19.0), (7.0, 29.0), (12.0, 36.0), (20.0, 36.0), (24.0, 31.0), (36.0, 27.0), (35.0, 24.0), (22.0, 24.0), (18.0, 17.0), (20.0, 5.0), (14.0, -4.0), (0.0, -8.0), (-16.0, -6.0))
    shape(f, float_, -60.0, S + 4.0, 0.98, "duck", 11.0, 4.8, ((17.0, 30.4, 2.6),))
    # two: head under
    dip = ((-26.0, 13.0), (-31.0, 21.0), (-22.0, 17.0), (-6.0, 17.0), (8.0, 11.0), (15.0, 0.0), (17.0, -14.0), (24.0, -22.0), (24.0, -30.0), (33.0, -39.0), (30.0, -41.0), (19.0, -35.0), (10.0, -28.0), (7.0, -14.0), (2.0, -6.0), (-14.0, -6.0), (-24.0, 2.0))
    shape(f, dip, 3.0, S + 1.0, 0.92, "duck", 11.0, 4.8, ((19.6, -28.6, 2.6),))
    # three: tail up
    up = ((-3.0, 38.0), (3.0, 46.0), (6.0, 36.0), (14.0, 22.0), (16.0, 6.0), (12.0, -10.0), (8.0, -20.0), (7.0, -38.0), (11.0, -48.0), (9.0, -56.0), (20.0, -64.0), (16.0, -67.0), (2.0, -62.0), (-3.0, -54.0), (-3.0, -38.0), (-7.0, -18.0), (-14.0, -4.0), (-14.0, 14.0), (-9.0, 28.0))
    shape(f, up, 62.0, S + 0.0, 0.92, "duck", 11.0, 4.8, ((3.6, -55.0, 2.6),))
    for s in (-1.0, 1.0):                                                # orange feet, paddling to stay down
        p = at(62.0 + 13.0 * s, S + 14.0, 5.0)
        q = p + at(9.0 * s, 9.0)
        bar(f, p, q, 3.2, 3.0, "foot", 5.6)
        for j in range(3):
            d = W.unit(at(0.5 * (j - 1) + 0.75 * s, 0.8))
            bar(f, q + d * 1.0, q + d * 11.0, 3.0, 2.2, "foot", 5.0)
    pond(((-60.0, 24.0), (0.0, 23.0), (62.0, 17.0)))
    for i, (x, h_) in enumerate(((-84.0, 34.0), (-70.0, 24.0), (-52.0, 32.0), (-38.0, 22.0), (-18.0, 30.0), (2.0, 20.0), (44.0, 28.0), (52.0, 18.0), (85.0, 30.0), (92.0, 20.0))):
        chain(f, ((x, B + 3.0, 0.0), (x + 5.0, B + 3.0 + h_ * 0.35, 2.0), (x - 4.0, B + 3.0 + h_ * 0.7, 3.0), (x + 2.0, B + 3.0 + h_, 4.0)), 4.2, 2.4, "weed", 2.4, 5.4)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def lets_it_fall():
    """How a gull opens a sea urchin, in three pictures: on the shore at the left with the prickly ball in its bill, high in the air in the middle letting it drop on a rock, and at the right bent over the two halves of the broken shell."""
    f = Figure()
    B = -62.0

    def urchin(x, y, r=6.6):
        orb(f, x, y, 0.0, r, "urchin", 2.6)
        for j in range(12):                                              # short spines all round, on the flat and off it
            a = TAU * j / 12
            o = W.unit(at(math.cos(a), math.sin(a), 0.7 * (-1) ** j))
            f.plate(at(x, y) + o * (r + 3.6), W.unit(np.cross(o, NEAR)), o, (1.9, 1.9, 5.0), "spine")
    stand = ((-36.0, -9.0), (-38.0, -4.0), (-20.0, 5.0), (-10.0, 15.0), (2.0, 24.0), (8.0, 32.0), (17.0, 35.0), (25.0, 31.0), (38.0, 26.0), (25.0, 23.0), (20.0, 17.0), (17.0, 5.0), (8.0, -7.0), (-6.0, -12.0), (-20.0, -9.0))
    shape(f, stand, -62.0, B + 34.0, 0.98, "gull", 11.0, 4.8, ((18.0, 28.6, 2.6),))
    for x in (-66.0, -57.0):
        bar(f, at(x, B + 22.0), at(x + 3.0, B + 5.0), 3.2, 3.2, "leg", 5.4)
        for j in range(3):
            bar(f, at(x + 3.0, B + 4.4), at(x + 3.0 + (-7.0, 5.0, 9.0)[j], B + 3.6, (0.0, 6.0, -5.0)[j]), 2.4, 2.4, "toe", 5.0)
    urchin(-20.0, B + 57.0, 5.8)
    # the gull in the air, seen from the side with its wings up
    fly = ((-34.0, -3.0), (-35.0, 5.0), (-16.0, 7.0), (4.0, 9.0), (13.0, 12.0), (22.0, 9.0), (34.0, 4.0), (22.0, 1.0), (13.0, -4.0), (0.0, -7.0), (-14.0, -4.0))
    shape(f, fly, -4.0, 58.0, 0.95, "gull", 8.0, 4.8, ((17.0, 5.6, 2.4),))
    for g in (-1.0, 1.0):
        for j in range(5):                                               # each wing five rows, the last split into fingers
            wide = (24.0, 26.0, 26.0, 24.0, 22.0)[j]
            m = 4 if j < 4 else 3
            for i in range(m):
                x = -6.0 - 2.4 * j + wide * ((i + 0.5) / m - 0.5)
                f.plate(at(x, 67.0 + 7.0 * j, (6.0 + 5.6 * j) * g), W.unit(NEAR * g * 0.7 - UP * 0.5), W.unit(at(-0.25 + 0.16 * (i - 1.5) * (j / 4), 1.0, 0.8 * g)), (wide / m * (0.9 if j < 4 else 0.55), 2.4, 9.2), "wing")
    urchin(24.0, 26.0, 5.8)
    for i in range(3):
        for s in (-1.0, 1.0):
            f.plate(at(24.0 + 5.4 * s, 39.0 + 6.4 * i), NEAR, UP, (1.9, 1.9, 4.8), "fall")
    for i in range(4):                                                   # the stone it is aimed at
        r = (15.0, 13.0, 8.0, 2.6)[i]
        m = (11, 9, 6, 3)[i]
        for j in range(m):
            a = TAU * (j + 0.5 * i) / m
            o = at(math.cos(a), 0.0, math.sin(a))
            f.plate(at(22.0, B + 4.0 + 5.2 * i) + o * r, W.unit(o + UP * (0.2 + 0.9 * i)), UP, (TAU * r / m * 0.92, 4.0, 6.4), "stone")
    # bent over the broken shell
    bent = ((36.0, 16.0), (37.0, 22.0), (18.0, 19.0), (4.0, 22.0), (-8.0, 18.0), (-14.0, 8.0), (-19.0, 0.0), (-28.0, -13.0), (-15.0, -9.0), (-7.0, -4.0), (-1.0, -3.0), (10.0, -4.0), (20.0, 4.0))
    shape(f, bent, 73.0, B + 28.0, 0.92, "gull", 11.0, 4.8, ((-13.6, 1.4, 2.5),))
    for x in (72.0, 82.0):
        bar(f, at(x, B + 23.0), at(x - 2.0, B + 5.0), 3.2, 3.2, "leg", 5.4)
        for j in range(2):
            bar(f, at(x - 2.0, B + 4.4), at(x - 2.0 + (-8.0, 6.0)[j], B + 3.6, 4.0), 2.4, 2.4, "toe", 5.0)
    for x, s in ((45.0, -1.0), (57.0, 1.0)):                              # two half shells, open side up
        for i in range(2):
            m = (5, 8)[i]
            for j in range(m):
                a = TAU * j / m
                o = at(math.cos(a), 0.0, math.sin(a))
                f.plate(at(x, B + 4.4 + 4.6 * i) + o * (3.0 + 3.4 * i), W.unit(o - UP * (1.0 - 0.8 * i)), W.unit(np.cross(UP, o)), (4.8, 2.4, TAU * (3.0 + 3.4 * i) / m * 0.9), "shell")
    for i in range(29):
        x = -95.0 + 190.0 * (i + 0.5) / 29
        for g in range(4):
            f.plate(at(x, B, 18.0 - 12.0 * g), UP, RIGHT, (10.8, 4.0, 6.1), "ground")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def between_two_trees():
    """How a flying squirrel crosses, in three pictures between two trees: gathered to jump on the first trunk at the top left, spread flat in the air like a square kite with its tail out behind, and landing head up on the second trunk lower down at the right."""
    f = Figure()

    def trunk(x, y0, y1, r):
        rows = round((y1 - y0) / 8.0)
        for i in range(rows):
            m = 9
            for j in range(m):
                a = TAU * (j + 0.5 * (i % 2)) / m
                o = at(math.cos(a), 0.0, math.sin(a))
                f.plate(at(x, y0 + (y1 - y0) * (i + 0.5) / rows, -8.0) + o * r, o, UP, (TAU * r / m * 0.88, 3.6, 7.4), "bark")
    trunk(-80.0, -96.0, 96.0, 11.0)
    trunk(80.0, -96.0, 96.0, 11.0)
    for x, y, s, L in ((-80.0, 66.0, -1.0, 14.0), (80.0, 58.0, 1.0, 14.0), (80.0, 74.0, -1.0, 34.0), (-80.0, 74.0, 1.0, 26.0)):    # boughs with leaves
        chain(f, ((x + 10.0 * s, y, -6.0), (x + (10.0 + L) * s, y + 10.0, -4.0)), 6.0, 3.0, "bough", 5.0)
        for i in range(4 if L > 20.0 else 0):
            for e in (-1.0, 1.0):
                p = at(x + (18.0 + 8.0 * i) * s, y + 3.0 + 2.4 * i, -5.0)
                d = W.unit(at(0.5 * s, e, 0.2))
                f.plate(p + d * 7.6, W.unit(NEAR + UP * 0.2), d, (6.4, 2.2, 10.0), "leaf")
    # gathered to jump, side on, nose out
    sit = ((-6.0, -12.0), (-10.0, 0.0), (-5.0, 11.0), (4.0, 16.0), (8.0, 24.0), (13.0, 18.0), (22.0, 14.0), (26.0, 9.0), (18.0, 5.0), (14.0, -3.0), (10.0, -12.0), (3.0, -16.0))
    shape(f, sit, -57.0, 36.0, 1.05, "squirrel", 9.0, 4.6, ((17.0, 11.4, 2.4),))
    for a, b in (((-48.0, 24.0), (-66.0, 16.0)), ((-54.0, 26.0), (-68.0, 27.0))):
        bar(f, at(a[0], a[1], 5.0), at(b[0], b[1], 5.0), 4.0, 3.6, "leg", 5.4)
    chain(f, ((-61.0, 22.0, 4.0), (-64.0, 6.0, 5.0), (-62.0, -10.0, 5.0), (-57.0, -20.0, 5.0)), 9.0, 11.0, "tail", 4.0, 5.6)
    # in the air: a square of skin with a paw at each corner, tilted down the way it goes
    d = W.unit(at(1.0, -0.42, 0.0))                                      # the way it goes
    e = W.unit(np.cross(NEAR, d) * 0.80 + NEAR * 0.6)
    n = W.unit(np.cross(d, e))
    c = at(2.0, -34.0, 0.0)
    N = 7
    for i in range(N):
        for j in range(N):
            u, v = (i - (N - 1) / 2) / (N / 2), (j - (N - 1) / 2) / (N / 2)
            half = 26.0 * (1.0 - 0.16 * (1.0 - abs(u) ** 2))
            p = c + d * 21.0 * u + e * half * v - n * 5.0 * (1.0 - v * v)
            body = abs(v) < 0.2
            f.plate(p + n * (0.0 if not body else 0.0), W.unit(n + e * 0.35 * v), d, (half * 2 / N * 0.9, 7.6 if body else 2.6, 42.0 / N * 0.92), "body" if body else "skin")
    for u in (-1.0, 1.0):
        for v in (-1.0, 1.0):
            p = c + d * 19.0 * u + e * 24.0 * v
            q = p + d * 7.0 * u + e * 9.0 * v
            bar(f, p, q, 4.0, 3.4, "leg", 5.4)
    h_ = c + d * 31.0
    orb(f, float(h_ @ RIGHT), float(h_ @ UP), float(h_ @ NEAR), 7.6, "head", 2.8)
    for v in (-1.0, 1.0):
        f.plate(h_ - d * 2.0 + e * 7.4 * v + n * 5.0, n, W.unit(e * v - d * 0.4), (4.6, 2.4, 6.4), "ear")
    for i in range(7):
        for v in (-1.0, 1.0):
            w = (4.0, 6.0, 7.0, 7.4, 7.0, 6.0, 4.0)[i]
            f.plate(c - d * (27.0 + 6.0 * i) + e * w * 0.5 * v, n, d, (w * 0.94, 3.0, 5.6), "tail")
    # landed, head up on the second trunk
    land = ((6.0, -16.0), (11.0, -4.0), (9.0, 9.0), (4.0, 17.0), (6.0, 27.0), (-2.0, 25.0), (-9.0, 27.0), (-9.0, 19.0), (-6.0, 12.0), (-9.0, 2.0), (-8.0, -12.0), (-2.0, -18.0))
    for i in range(5):                                                   # from behind: a flat body, head at the top
        w = (14.0, 20.0, 22.0, 18.0, 12.0)[i]
        m = max(2, round(w / 5.4))
        for j in range(m):
            x = w * ((j + 0.5) / m - 0.5)
            f.plate(at(80.0 + x, -58.0 + 6.4 * i, 11.0 - 0.02 * x * x), W.unit(NEAR + RIGHT * 0.05 * x), UP, (w / m * 0.9, 4.0, 5.8), "squirrel")
    orb(f, 80.0, -22.0, 10.0, 7.0, "head", 2.8)
    for s in (-1.0, 1.0):
        f.plate(at(80.0 + 6.4 * s, -13.6, 11.0), NEAR, W.unit(at(0.5 * s, 1.0)), (4.4, 2.4, 6.4), "ear")
        for y, k in ((-34.0, 1.0), (-55.0, -1.0)):
            bar(f, at(80.0 + 11.0 * s, y, 9.0), at(80.0 + 20.0 * s, y + 9.0 * k, 5.0), 3.8, 3.4, "leg", 5.4)
    chain(f, ((80.0, -64.0, 11.0), (76.0, -76.0, 12.0), (80.0, -90.0, 12.0), (86.0, -100.0, 12.0)), 9.0, 10.0, "tail", 3.6, 5.6)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "DownForDinner": (down_for_dinner, "A duck feeding in three pictures: afloat, its head under, and standing on its head with its tail up and its feet out.", "Ask it a question now and you get the other end. Each element is its own plant."),
    "LetsItFall": (lets_it_fall, "A gull opening a sea urchin in three pictures: the prickly ball in its bill, dropped on a rock from high up, and the two halves on the ground.", "It learned about gravity before we wrote it down. Each element is its own plant."),
    "BetweenTwoTrees": (between_two_trees, "A flying squirrel crossing in three pictures: gathered on one trunk, spread flat in the air like a kite, and landed head up on the next.", "It never learned to fly, only to be late in landing. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
