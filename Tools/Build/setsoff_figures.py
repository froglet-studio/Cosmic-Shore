#!/usr/bin/env python3
"""Setting off: a hermit crab moving house, a swan taking to the air."""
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


def a_better_fit():
    """How a hermit crab moves house, in three pictures, two over one: looking out of a shell too small for it, running across bare with its soft curled tail behind, and settled in a big one."""
    f = Figure()

    def turret(x, y, k, s, tilt=0.35):
        """A whelk's shell lying on its side: five whorls narrowing to a point away from the mouth, the mouth to the side s."""
        axis = W.unit(at(-s, tilt))
        side = W.unit(np.cross(NEAR, axis))
        c0 = at(x, y)
        for i, (d, r) in enumerate(((0.0, 13.0), (8.0, 14.5), (16.0, 11.5), (23.0, 8.5), (29.0, 5.8), (34.0, 3.4))):
            m = max(5, round(TAU * r * k / 6.0))
            for j in range(m):
                a = TAU * (j + 0.5 * (i % 2)) / m
                o = side * math.cos(a) + NEAR * math.sin(a)
                f.plate(c0 + axis * d * k + o * r * k, W.unit(o + axis * 0.35), W.unit(np.cross(axis, o)), (6.6 * k, 3.0, TAU * r * k / m * 0.90), "shell")
        f.plate(c0 + axis * 39.0 * k, NEAR, axis, (3.2, 3.2, 5.0 * k), "shell")

    def crab(x, y, s, k, floor, legs=True):
        """Its front half, looking to the side s."""
        for (dx, dy, r) in ((0.0, 0.0, 6.5),):
            orb(f, x + s * dx, y + dy, 0.0, r * k, "body", 2.6)
        for g in (-1.0, 1.0):
            p0, p1 = at(x + s * 4.0 * k, y + 5.0 * k, 3.4 * g), at(x + s * 10.0 * k, y + 15.0 * k, 5.0 * g)
            bar(f, p0, p1, 2.2, 2.2, "stalk", 4.0)
            f.plate(p1 + UP * 2.4, NEAR, UP, (4.4, 3.8, 4.4), "eye")
            bar(f, at(x + s * 6.0 * k, y + 1.0 * k, 4.0 * g), at(x + s * 27.0 * k, y + (13.0 + 3.0 * g) * k, 9.0 * g), 1.8, 1.8, "feeler", 5.4)
            big = 1.35 if g > 0 else 0.85                                # one claw big, one small
            e = at(x + s * 11.0 * k, y - 5.0 * k, 8.0 * g)
            bar(f, at(x + s * 3.0 * k, y - 2.0 * k, 6.0 * g), e, 4.6, 4.0, "arm", 4.4)
            c = e + at(s * 6.0 * k, -1.0 * k)
            kb = k * big
            for (u, v, w, L, up) in ((-2.0, 3.0, 5.2, 5.6, 0.45), (-2.0, -2.6, 5.2, 5.6, -0.30), (3.8, 3.6, 5.6, 5.6, 0.15), (3.8, -2.2, 5.4, 5.6, -0.05),
                                     (9.8, 5.2, 4.6, 5.8, 0.10), (15.4, 4.6, 3.2, 5.4, -0.35), (9.6, -3.2, 3.6, 5.6, -0.05), (15.0, -2.0, 2.4, 5.0, 0.40)):
                f.plate(c + at(s * u * kb, v * kb), NEAR, W.unit(at(s, up)), (w * kb, 5.0, L * kb * 0.92), "claw")
            if legs:
                for q, (dx, reach) in enumerate(((2.0, 15.0), (-3.0, 11.0))):
                    a_, kn = at(x + s * dx * k, y - 3.0 * k, 6.0 * g), at(x + s * (dx + reach * 0.6) * k, y + 1.0 * k, (12.0 + 3.0 * q) * g)
                    to = at(x + s * (dx + reach) * k, floor + 3.0, (15.0 + 4.0 * q) * g)
                    bar(f, a_, kn, 2.8, 2.6, "leg", 4.6)
                    bar(f, kn, to, 2.4, 2.4, "leg", 5.0)
    U, D = 12.0, -76.0
    turret(-66.0, U + 19.0, 0.80, 1.0, 0.55)                             # one: too tight
    crab(-52.0, U + 19.0, 1.0, 1.35, U)
    crab(54.0, U + 22.0, 1.0, 1.35, U)                                   # two: bare
    for i in range(10):                                                  # the soft tail, curled
        a = 1.45 + 0.42 * i
        rr = 15.0 - 0.8 * i
        c = at(36.0, U + 14.0) + at(rr * math.cos(a), rr * math.sin(a))
        for z in (-1.0, 1.0):
            f.plate(c + NEAR * z * (5.0 - 0.4 * i), W.unit(NEAR * z + at(math.cos(a), math.sin(a)) * 0.3), W.unit(at(-math.sin(a), math.cos(a))), (10.5 - 0.85 * i, 3.4, 5.6), "tail")
    turret(-13.0, D + 29.0, 1.75, 1.0, 0.45)                             # three: at home
    crab(9.0, D + 21.0, 1.0, 1.5, D)
    ground(f, -98.0, -8.0, U, rows=3, deep=24.0)
    ground(f, 10.0, 98.0, U, rows=3, deep=24.0)
    ground(f, -72.0, 72.0, D, rows=4, deep=28.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def runs_on_water():
    """How a swan takes off, in three pictures climbing from left to right: afloat with its neck in an S, up on the water with its wings spread and its feet running, and away with its neck stretched out and a row of splashes left behind."""
    f = Figure()
    W0 = -56.0

    def swan(cx, cy, rise, wing, run, k=1.0):
        """rise: how level the neck lies, 0 up to 1 stretched; wing: 0 folded, else the angle of the stroke."""
        c0 = at(cx, cy)
        d = W.unit(at(1.0, 0.10 + 0.25 * run))
        u = W.unit(np.cross(d, NEAR))
        body(f, [c0 - d * 21.0 * k, c0 - d * 15.0 * k, c0 - d * 8.0 * k, c0, c0 + d * 8.0 * k, c0 + d * 14.0 * k], [2.0 * k, 5.5 * k, 8.2 * k, 9.0 * k, 7.0 * k, 3.6 * k], [2.0 * k, 5.5 * k, 7.6 * k, 8.4 * k, 6.4 * k, 3.4 * k], 6, 9, "body", thick=2.8)
        base = c0 + d * 13.0 * k + u * 3.0 * k
        if rise < 0.5:                                                   # the S of the neck
            pts = [base + at(x * k, y * k) for x, y in ((0, 0), (5.5, 5.0), (6.0, 12.0), (2.5, 18.5), (1.0, 25.5), (4.0, 31.0), (9.0, 32.5))]
        else:
            e = W.unit(at(1.0, 0.30 + 0.3 * run))
            pts = [base + e * (6.0 * i * k) for i in range(7)]
        for i in range(6):
            q = pts[i + 1] - pts[i]
            f.plate((pts[i] + pts[i + 1]) / 2, NEAR, W.unit(q), (6.0 * k, 5.6 * k, float(np.linalg.norm(q)) * 0.93), "neck")
        h = pts[-1]
        hd = W.unit(at(1.0, -0.15))
        f.plate(h + hd * 2.8 * k, NEAR, hd, (8.0 * k, 7.0 * k, 8.0 * k), "head")
        f.plate(h + hd * 9.6 * k - UP * 0.8, NEAR, W.unit(at(1.0, -0.3)), (3.0 * k, 3.6 * k, 5.6 * k), "bill")
        if wing == 0:
            for g in (-1.0, 1.0):                                        # folded, each feather pointing up and back
                for i in range(6):
                    v = W.unit(at(-1.0, 0.30 + 0.04 * i))
                    f.plate(c0 + at((7.0 - 5.6 * i) * k, (5.5 + 1.0 * i) * k, g * (9.8 - 0.8 * i)), W.unit(NEAR * g + UP * 0.35), v, (8.0 * k, 2.6, 10.5 * k), "wing")
        else:
            for g in (-1.0, 1.0):                                        # both wings, near and far
                out = W.unit(NEAR * g * 0.62 + UP * wing)
                back = W.unit(-d + UP * 0.05)
                for i in range(8):
                    q = i / 7
                    ch = (15.0 - 3.0 * q) * k
                    root = c0 + u * 7.0 * k + NEAR * g * 5.0 + d * (6.0 - 5.0 * q * q) * k + out * (4.0 + 5.6 * i) * k
                    m = 3 if i < 6 else 2
                    for j in range(m):
                        f.plate(root + back * ch * (j + 0.5) / m, W.unit(np.cross(out, back)), back, (5.2 * k, 2.2, ch / m * 0.92), "wing")
                tip = c0 + u * 7.0 * k + NEAR * g * 5.0 + d * 1.0 * k + out * 45.0 * k
                for j in range(4):
                    v = W.unit(out + back * (0.25 + 0.5 * j))
                    f.plate(tip + back * (2.0 + 3.4 * j) * k + v * 5.0 * k, W.unit(np.cross(out, back)), v, (3.0 * k, 2.0, 11.0 * k), "finger")
        for g in (-1.0, 1.0):
            if run:                                                      # the feet, one down and one back
                a = c0 - d * 8.0 * k - u * 7.0 * k + NEAR * 3.4 * g
                b = a + at(8.0 * g * k - 3.0, -10.0 * k)
                bar(f, a, b, 3.4, 3.0, "leg", 5.0)
                f.plate(b + at(3.0, -1.0), W.unit(UP + NEAR * 0.6), RIGHT, (7.0 * k, 2.6, 9.0 * k), "foot")
            elif wing:
                bar(f, c0 - d * 19.0 * k - u * 3.0 * k + NEAR * 2.6 * g, c0 - d * 31.0 * k - u * 3.0 * k + NEAR * 2.6 * g, 3.6, 2.4, "foot", 6.0)

    def splash(x):
        for r, L in ((5.0, 6.0),):
            for i in range(8):
                a = TAU * i / 8
                o = at(math.cos(a), 0.0, math.sin(a))
                f.plate(at(x, W0 + 5.4) + o * r, W.unit(o - UP * 0.4), W.unit(o * 0.6 + UP), (3.4, 2.0, L), "splash")
    swan(-77.0, W0 + 11.0, 0.0, 0.0, 0.0, 0.95)
    swan(-13.0, W0 + 31.0, 1.0, 0.80, 1.0, 0.92)
    swan(50.0, 22.0, 1.0, 0.95, 0.0, 0.92)
    for x in (-32.0, -6.0, 18.0, 38.0):
        splash(x)
    n = 27
    for i in range(n):
        x = -97.0 + 194.0 * (i + 0.5) / n
        for g in range(4):
            f.plate(at(x, W0 + 1.0 * math.sin(1.1 * i + 0.9 * g), 18.0 - 12.0 * g), UP, RIGHT, (10.6, 3.6, 194.0 / n * 0.93), "water")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ABetterFit": (a_better_fit, "A hermit crab moving house in three pictures: too big for its shell, running across with its soft tail bare, and at home in a bigger one.", "The worst part of moving is the part in between. Each element is its own plant."),
    "RunsOnWater": (runs_on_water, "A swan taking off in three pictures: afloat with its neck in an S, running along the water with its wings up, and away with its neck stretched out.", "First it has to run at it as if it meant it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
