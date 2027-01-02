#!/usr/bin/env python3
"""A snake's new skin, a lizard on the water, two grebes dancing."""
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


def water_rows(f, y0, wave, skip=(), rows=4, amp=1.6):
    """A sheet of small waves from side to side; no tile where a body stands in it."""
    for g in range(rows):
        z = (g - (rows - 1) / 2) * -13.0
        for i in range(29):
            x = -95.0 + 190.0 * (i + 0.5) / 29
            if any(abs(x - c) < w and abs(z) < 12.0 for c, w in skip):
                continue
            s = amp * wave * math.cos(wave * x + 0.8 * g)
            f.plate(at(x, y0 + amp * math.sin(wave * x + 0.8 * g), z), W.unit(UP - RIGHT * s), W.unit(RIGHT + UP * s), (10.0, 2.8, 6.1), "water")


def last_years_coat():
    """How a snake changes its skin, in three pictures from the top down, seen from above: the whole snake, the snake halfway out of a thin hooped tube of old skin, and the snake gliding off with the empty skin lying behind it."""
    f = Figure()

    def path(q, y, x0, x1):
        turns = abs(x1 - x0) / 80.0                                      # the same bends however long it lies
        return at(x0 + (x1 - x0) * q, y + 7.0 * math.sin(TAU * turns * q))

    def tube(y, x0, x1, q0, q1, r0, part, solid, taper):
        L = abs(x1 - x0) * (q1 - q0) * 1.12
        n = max(3, round(L / (6.2 if solid else 7.4)))
        for i in range(n):
            q = q0 + (q1 - q0) * (i + 0.5) / n
            p = path(q, y, x0, x1)
            d = W.unit(path(q + 0.01, y, x0, x1) - path(q - 0.01, y, x0, x1))
            e = W.unit(np.cross(NEAR, d))
            r = r0 * (min(1.0, 0.18 + 2.2 * q) if taper else 1.0)
            m = 7 if solid else 9
            for j in range(m):
                a = TAU * (j + (0.5 if solid and i % 2 else 0.0)) / m
                o = e * math.cos(a) + NEAR * math.sin(a)
                f.plate(p + o * r, o, d if solid else W.unit(np.cross(d, o)), ((TAU * r / m * 0.92, 3.0, L / n * 0.94) if solid else (1.9, 1.8, TAU * r / m * 0.96)), part)
            if not solid and i < n - 1:                                  # threads along it hold the hoops together
                for s in (-1.0, 1.0):
                    f.plate(p + e * r * s + d * L / n * 0.5, NEAR, d, (1.6, 1.8, L / n * 0.6), part)

    def head(y, x0, x1, q, tongue):
        p, d = path(q, y, x0, x1), W.unit(path(q, y, x0, x1) - path(q - 0.02, y, x0, x1))
        e = W.unit(np.cross(NEAR, d))
        for i, w in enumerate((11.0, 16.0, 15.0, 9.0)):
            m = max(2, round(w / 5.2))
            for j in range(m):
                v = w * ((j + 0.5) / m - 0.5)
                f.plate(p + d * (2.0 + 5.0 * i) + e * v + NEAR * (5.0 - 0.06 * v * v), W.unit(NEAR + e * 0.08 * v), d, (w / m * 0.92, 4.4, 4.7), "head")
        for s in (-1.0, 1.0):
            f.plate(p + d * 10.0 + e * 7.0 * s + NEAR * 7.0, W.unit(e * s + NEAR), d, (3.4, 3.0, 3.8), "eye")
            if tongue:
                f.plate(p + d * 24.0, NEAR, d, (1.8, 1.8, 6.0), "tongue")
                bar(f, p + d * 27.0, p + d * 34.0 + e * 4.4 * s, 1.7, 1.7, "tongue", 5.0)
    # one: in last year's skin
    tube(60.0, -90.0, 58.0, 0.0, 1.0, 7.0, "snake", True, True)
    head(60.0, -90.0, 58.0, 1.0, True)
    # two: halfway out
    tube(-22.0, -90.0, 58.0, 0.03, 0.50, 8.6, "skin", False, True)
    tube(-22.0, -90.0, 58.0, 0.36, 1.0, 6.6, "snake", True, False)
    head(-22.0, -90.0, 58.0, 1.0, True)
    # three: gone
    tube(-94.0, -92.0, 18.0, 0.03, 1.0, 8.0, "skin", False, True)
    tube(-66.0, -32.0, 62.0, 0.0, 1.0, 7.0, "snake", True, True)
    head(-66.0, -32.0, 62.0, 1.0, True)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def too_quick_to_sink():
    """How a basilisk lizard runs over water, caught twice along one sheet of water: at the left upright on its hind legs in full stride, with a crest on its head and its long tail held out behind, at the right with its legs crossing under it and one foot slapping down in a ring of splashes."""
    f = Figure()
    S = -56.0
    body = ((-13.0, 2.0), (-14.0, 9.0), (-6.0, 16.0), (3.0, 28.0), (7.0, 36.0), (3.0, 42.0), (6.0, 53.0), (14.0, 48.0), (25.0, 42.0), (26.0, 37.0), (15.0, 34.0), (13.0, 24.0), (7.0, 10.0), (-2.0, 1.0))
    for k, (cx, phase) in enumerate(((-52.0, 0), (46.0, 1))):
        K = 1.3
        by = S + 26.0 * K
        shape(f, body, cx, by, K, "lizard", 7.0, 4.6, ((15.4, 41.6, 2.4),))
        chain(f, ((cx - K * 14.0, by + K * 4.0, 0.0), (cx - K * 24.0, by + K * 3.0, 0.0), (cx - K * 34.0, by + K * 10.0, -3.0), (cx - K * 41.0, by + K * 22.0, -5.0)), 5.4, 2.2, "tail", 3.4, 5.6)
        for i in range(5):                                               # the sail down its back
            f.plate(at(cx - K * (14.4 - 4.2 * i), by + K * (16.0 + 6.2 * i)), NEAR, W.unit(at(-0.8, 0.8)), (7.0, 2.2, 7.4), "sail")
        for g in (-1.0, 1.0):                                            # arms held out like a runner's
            bar(f, at(cx + K * 11.0, by + K * 25.0, 4.0 * g), at(cx + K * (24.0 if g > 0 else 15.0), by + K * (22.0 if g > 0 else 13.0), 7.0 * g), 2.8, 2.6, "arm", 5.4)
        if phase == 0:
            legs = (((cx + K * 2.0, by + K * 5.0), (cx + K * 17.0, by - K * 2.0), (cx + K * 13.0, by - K * 15.0), (cx + K * 25.0, by - K * 17.0)), ((cx - K * 6.0, by + K * 2.0), (cx - K * 9.0, by - K * 12.0), (cx - K * 21.0, by - K * 19.0), (cx - K * 28.0, by - K * 14.0)))
        else:
            legs = (((cx + K * 2.0, by + K * 4.0), (cx + K * 13.0, by + K * 2.0), (cx + K * 5.0, by - K * 9.0), (cx - K * 3.0, by - K * 12.0)), ((cx - K * 4.0, by + K * 2.0), (cx + K * 1.0, by - K * 11.0), (cx - K * 3.0, by - K * 23.0), (cx + K * 11.0, by - K * 24.0)))
        for g, leg in zip((1.0, -1.0), legs):
            for a, b, w in zip(leg, leg[1:], (5.4, 4.0, 3.4)):
                bar(f, at(a[0], a[1], 4.0 * g), at(b[0], b[1], 4.0 * g), w, 3.6, "leg", 5.4)
            e = leg[-1]
            for j in range(3):                                           # long fringed toes
                bar(f, at(e[0], e[1], 4.0 * g), at(e[0] + 7.0, e[1] + 3.4 * (j - 1), 4.0 * g + 3.0 * (j - 1)), 1.9, 1.9, "toe", 5.0)
        # the foot that struck: drops thrown up in a ring
        x = legs[1][-1][0] if phase == 0 else legs[1][-1][0]
        m = 11
        for j in range(m):
            a = TAU * j / m
            o = at(math.cos(a), 0.0, math.sin(a))
            f.plate(at(x, S + 5.0) + o * 11.0, o, W.unit(UP + o * 0.7), (4.0, 2.0, 7.0), "splash")
            if j % 2:
                f.plate(at(x, S + 13.0) + o * 17.0, o, W.unit(UP + o), (2.2, 2.2, 3.4), "splash")
    water_rows(f, S, 0.30)
    water_rows(f, S - 7.0, 0.30, rows=2)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def breast_to_breast():
    """How two great crested grebes dance, in two pictures side by side on one sheet of water: at the left face to face with their necks up and their crests and ruffs spread, at the right risen out of the water breast to breast, each with a beard of weed hanging from its bill."""
    f = Figure()
    S = -50.0
    swim = ((-24.0, 6.0), (-20.0, 12.0), (-4.0, 12.0), (1.0, 16.0), (1.0, 34.0), (-1.0, 40.0), (-3.0, 51.0), (6.0, 50.0), (14.0, 49.0), (19.0, 46.0), (34.0, 42.0), (19.0, 40.0), (14.0, 36.0), (13.0, 28.0), (14.0, 14.0), (14.0, 4.0), (6.0, -4.0), (-14.0, -4.0))
    rise = ((-13.0, -2.0), (-14.0, 12.0), (-9.0, 28.0), (-2.0, 40.0), (0.0, 56.0), (-4.0, 62.0), (-8.0, 73.0), (2.0, 72.0), (10.0, 71.0), (15.0, 68.0), (29.0, 64.0), (15.0, 62.0), (8.0, 57.0), (9.0, 44.0), (13.0, 30.0), (12.0, 12.0), (6.0, -2.0))
    for s in (-1.0, 1.0):
        shape(f, swim, -48.0 + 37.0 * s, S + 5.0, 0.92, "grebe", 11.0, 4.8, ((11.4, 44.0, 2.5),), -s)
        for i in range(3):                                               # the ruff behind the cheek
            f.plate(at(-48.0 + 37.0 * s + 1.4 * s - 2.0 * s * i * 0.0, S + 5.0 + 30.0 + 0.0 * i, 0.0) + at(s * (0.0 + 3.2 * i), 2.0 - 3.0 * i), NEAR, W.unit(at(0.9 * s, -0.6)), (3.4, 7.0, 6.0), "ruff")
        x = 47.0 + 19.0 * s
        shape(f, rise, x, S + 4.0, 0.98, "grebe", 11.0, 4.8, ((8.4, 65.4, 2.5),), -s)
        for i in range(3):
            f.plate(at(x + s * (0.6 + 3.2 * i), S + 57.0 - 3.0 * i), NEAR, W.unit(at(0.9 * s, -0.6)), (3.4, 7.0, 6.0), "ruff")
        for i in range(4):                                               # the weed it brought up
            y1 = S + 64.0 + 0.6
            p = at(x - s * (15.6 + 3.0 * i), y1 - 3.0, 2.0 * (-1) ** i)
            chain(f, ((float(p @ RIGHT), float(p @ UP), 2.0 * (-1) ** i), (float(p @ RIGHT) + 1.5 * s, float(p @ UP) - 9.0, 3.0 * (-1) ** i), (float(p @ RIGHT) - 1.0 * s, float(p @ UP) - (15.0 + 3.0 * (i % 2)), 3.0 * (-1) ** i)), 2.6, 2.0, "weed", 2.0, 5.0)
        for j in range(7):                                               # water thrown up where it stands
            a = math.pi * j / 6
            f.plate(at(x + 17.0 * math.cos(a), S + 6.0 + 2.0 * (j % 2), 12.0 * math.sin(a)), NEAR, W.unit(at(0.5 * math.cos(a), 1.0)), (3.0, 2.2, 7.0), "splash")
    water_rows(f, S, 0.30, ((-82.0, 17.0), (-14.0, 17.0), (28.0, 12.0), (66.0, 12.0)))
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LastYearsCoat": (last_years_coat, "A snake changing its skin in three pictures from above: the whole snake, halfway out of the hooped old skin, and gliding off from the empty tube.", "It takes the whole thing off in one go, eyes and all. Each element is its own plant."),
    "TooQuickToSink": (too_quick_to_sink, "A basilisk lizard running over water, caught twice: upright on its hind legs, tail out behind, each foot slapping down in a ring of splashes.", "The trick is never to finish a step. Each element is its own plant."),
    "BreastToBreast": (breast_to_breast, "Two great crested grebes dancing in two pictures: face to face with crests up, then risen from the water breast to breast with weed in their bills.", "They will do it for a quarter of an hour, for each other. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
