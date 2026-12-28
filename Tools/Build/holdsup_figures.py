#!/usr/bin/env python3
"""Warm air, a worker with a notch, and a pyramid of the living."""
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


def outline(spine, left, right):
    """A closed outline round a spine drawn from the top down, so far out to its left and so far to its right."""
    P = np.array(spine, float)
    a, b = [], []
    for i in range(len(P)):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        d = d / np.linalg.norm(d)
        n = np.array([d[1], -d[0]])                                      # left of the way down
        a.append(tuple(P[i] + n * left[i]))
        b.append(tuple(P[i] - n * right[i]))
    return tuple(a + b[::-1])


def arrow(f, a, b, w=5.0, part="arrow"):
    """A plain solid arrow from a to b."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 5.0, w, 3.6, part, 6.0)
    for s in (-1.0, 1.0):
        f.plate(b - d * 5.0 + e * 4.6 * s, NEAR, W.unit(d - e * 0.9 * s), (w * 0.86, 3.6, 14.0), part)


def ball(f, x, y, r, part, thick=3.0):
    shell(f, at(x, y), UP, RIGHT, NEAR, r, r, r, max(4, round(r / 1.9)), max(7, round(r * 1.05)), part, thick=thick)


def ray(f, a, b, part="light", w=2.4, gap=9.0):
    """A dashed line from a to b."""
    a, b = at(*a), at(*b)
    d = b - a
    L = float(np.linalg.norm(d))
    n = max(1, round(L / gap))
    for i in range(n):
        f.plate(a + d * (i + 0.5) / n, NEAR, W.unit(d), (w, 2.4, L / n * 0.72), part)


def a_warm_blanket():
    """Why the world stays warm, in two pictures side by side under one sun: left, a world with thin air, its warmth all going straight out as arrows; right, the same world in thick air, most of the arrows turned back down."""
    f = Figure()
    ball(f, 0.0, 74.0, 17.0, "sun")
    for i in range(14):
        a = TAU * i / 14
        u = at(math.cos(a), math.sin(a))
        f.plate(at(0.0, 74.0) + u * 24.0, NEAR, u, (3.2, 3.0, 6.6), "flame")
    Y = -30.0
    for s, thick in ((-1.0, False), (1.0, True)):
        cx = 50.0 * s
        ball(f, cx, Y, 17.0, "world")
        for a, b, w in ((0.35, 0.5, 6.4), (0.1, 0.3, 6.0), (-0.35, 0.35, 5.0), (0.3, -0.45, 6.0), (-0.1, -0.6, 5.0), (-0.45, -0.3, 4.4)):
            o = W.unit(at(math.sin(b) * math.cos(a), math.sin(a), math.cos(b) * math.cos(a)))
            f.plate(at(cx, Y) + o * 19.6, o, UP, (w * 1.2, 4.0, w * 1.2), "land")
        ray(f, (12.0 * s, 52.0, 0.0), (cx - 3.0 * s, Y + (37.0 if not thick else 49.0), 0.0), "light", 3.0, 8.0)
        rings = (25.0,) if not thick else (38.0, 42.0, 46.0)
        for q, R in enumerate(rings):                                    # the air
            n = round(TAU * R / 6.4)
            for i in range(n):
                a = TAU * (i + 0.5 * (q % 2)) / n
                o = at(math.cos(a), math.sin(a))
                if thick or i % 2 == 0:
                    f.plate(at(cx, Y) + o * R, o, np.cross(NEAR, o), (3.0 if not thick else 8.0, 2.4, 5.0), "air")
        for a in (-0.47, -1.57, -2.67, 0.62, 2.52):          # the warmth going out
            o = np.array([math.cos(a), math.sin(a)])
            c = np.array([cx, Y])
            if thick and a != -1.57:                                     # up, and turned back down by the thick air
                e = np.array([-o[1], o[0]]) * (5.4 if a > -1.57 else -5.4)
                bar(f, at(*(c + o * 21.0 - e)), at(*(c + o * 34.0 - e * 0.6)), 3.4, 3.0, "heat", 5.0)
                bar(f, at(*(c + o * 34.6 - e * 0.6)), at(*(c + o * 34.6 + e * 0.8)), 3.2, 3.0, "heat", 6.0)
                arrow(f, tuple(c + o * 33.0 + e), tuple(c + o * 20.4 + e), 3.4, "heat")
            else:
                arrow(f, tuple(c + o * (29.0 if not thick else 49.0)), tuple(c + o * (46.0 if not thick else 62.0)), 3.8, "heat")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def cut_to_fit():
    """How the body takes things apart, in three pictures from left to right: a big round worker with a notch, and a piece made of a tall block and a short one coming down to it; the piece sitting snugly in the notch; and its two halves flying off, the worker just as it was."""
    f = Figure()

    T = 5.4                                                              # everything is made of one size of tile

    def pocket(i, j):
        """Columns -3..2 are the notch: deep on the left, shallow on the right."""
        return (-3 <= i <= -1 and j >= -1) or (0 <= i <= 2 and j >= 2)

    def worker(cx, cy):
        for i in range(-5, 5):
            for j in range(-5, 5):
                x, y = (i + 0.5) * T, (j + 0.5) * T
                if math.hypot(x, y) < 25.0 and not pocket(i, j):
                    for z in (-6.0, 6.0):
                        f.plate(at(cx + x, cy + y, z), NEAR, UP, (T * 0.97, 5.0, T * 0.97), "worker")
        for i in range(34):                                              # its round edge, open at the notch
            a = TAU * i / 34
            x, y = 28.8 * math.cos(a), 28.8 * math.sin(a)
            if y > 0 and abs(x) < 18.6:
                continue
            f.plate(at(cx + x, cy + y), at(math.cos(a), math.sin(a)), at(-math.sin(a), math.cos(a)), (18.0, 3.6, 5.1), "worker")

    def block(cx, cy, i0, j0, m, n, part, turn=0.0, dx=0.0, dy=0.0):
        """m by n tiles, proud of the worker, edges bright."""
        c = np.array([(i0 + m / 2) * T, (j0 + n / 2) * T])
        co, si = math.cos(turn), math.sin(turn)
        for i in range(m):
            for j in range(n):
                p = (np.array([(i0 + i + 0.5) * T, (j0 + j + 0.5) * T]) - c) * 0.86  # a dark seam all round
                q = np.array([p[0] * co - p[1] * si, p[0] * si + p[1] * co]) + c
                for z in (-8.0, 0.0, 8.0):
                    f.plate(at(cx + q[0] + dx, cy + q[1] + dy, z), NEAR, at(-si, co), (T * 0.80, 5.6, T * 0.80), part)
    C = -44.0
    for cx in (-62.0, 0.0, 62.0):
        worker(cx, C)
    for cx, up, apart, turn in ((-62.0, 46.0, 0.0, 0.0), (0.0, 0.6, 0.0, 0.0), (62.0, 44.0, 8.0, 0.35)):
        block(cx, C + up, -3, -1, 3, 6, "tall", turn, -apart)
        block(cx, C + up, 0, 2, 3, 3, "short", -turn, apart + 0.4)
    arrow(f, (-62.0 + 9.0, C + 52.0, 0.0), (-62.0 + 9.0, C + 35.0, 0.0), 4.0)
    for s in (-1.0, 1.0):
        arrow(f, (62.0 + 10.0 * s, C + 84.0, 0.0), (62.0 + 20.0 * s, C + 100.0, 0.0), 3.8)
    for x in (-32.0, 32.0):                                              # and then, and then
        arrow(f, (x - 6.0, C + 80.0, 0.0), (x + 8.0, C + 80.0, 0.0), 4.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def fewer_and_fewer():
    """Why there are few hunters, in four rows on four shelves, each shorter than the one below: a long row of grass, four rabbits, two foxes, and one eagle on top with its wings spread."""
    f = Figure()
    RABBIT = ((-13, 0), (-12, 6), (-15, 9), (-14, 14), (-10, 16), (-13, 27), (-9, 28), (-6, 19), (-3, 28), (1, 26), (-1, 16), (3, 15), (9, 12), (13, 6), (15, 7), (16, 3), (13, 0))
    FOX = ((-29, 19), (-21, 23), (-19, 29), (-15, 24), (-11, 18), (8, 17), (16, 15), (27, 20), (38, 19), (31, 11), (19, 9), (15, 8), (15, 0), (11, 0), (9, 8), (-6, 8), (-7, 0), (-11, 0), (-12, 9), (-17, 14))
    WINGS = ((0, 23), (4, 20), (5, 14), (20, 22), (36, 25), (47, 17), (39, 14), (41, 8), (32, 8), (31, 2), (22, 4), (18, -2), (8, 3), (5, -6), (9, -16), (0, -18))
    rows = (-90.0, -44.0, 12.0, 60.0)
    for y, hw in zip(rows, (92.0, 76.0, 60.0, 34.0)):
        for i in range(round(hw / 4.0)):
            for z in (-8.0, 0.0, 8.0):
                f.plate(at(-hw + 2 * hw * (i + 0.5) / round(hw / 4.0), y - 2.4, z), UP, RIGHT, (7.4, 3.2, 7.4), "shelf")
    for i in range(9):
        x = -82.0 + 20.5 * i
        for j in range(5):
            a = (j - 2) * 0.32
            chain(f, ((x + 1.6 * (j - 2), rows[0], 0.0), (x + 1.6 * (j - 2) + 11.0 * math.sin(a), rows[0] + 13.0 * math.cos(a), 3.0 * (j % 2)), (x + 1.6 * (j - 2) + 24.0 * math.sin(a), rows[0] + 21.0 * math.cos(a * 1.2), 3.0 * (j % 2))), 3.6, 2.0, "grass", 2.6, 6.0)
    for x in (-54.0, -18.0, 18.0, 54.0):
        shape(f, RABBIT, x, rows[1] + 0.8, 1.02, "rabbit", 9.0, 4.4, (), 1.0)
    for x in (-31.0, 27.0):
        shape(f, FOX, x, rows[2] + 0.8, 0.84, "fox", 8.0, 4.2, (), 1.0)
    for s in (-1.0, 1.0):
        shape(f, WINGS, 0.0, rows[3] + 20.0, 1.05, "eagle", 7.0, 4.4, (), s)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AWarmBlanket": (a_warm_blanket, "Why the world stays warm, in two pictures under one sun: thin air that lets the warmth out, and thick air that turns most of it back.", "One blanket is comfortable. Each element is its own plant."),
    "CutToFit": (cut_to_fit, "How the body takes things apart in three pictures: a worker with a notch and a piece coming to it, the piece in the notch, and its two halves leaving.", "It does one job a thousand times a second and is never used up. Each element is its own plant."),
    "FewerAndFewer": (fewer_and_fewer, "Why there are few hunters: a long row of grass, four rabbits, two foxes and one eagle, each row shorter than the one below.", "Do not ask the bottom row whether it is fair. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
