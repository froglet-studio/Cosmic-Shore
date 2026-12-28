#!/usr/bin/env python3
"""Little by little: a pearl, a split rock, a strangler fig."""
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


def grain_of_annoyance():
    """How a pearl grows, in three pictures, two over one: an oyster open with one grain of sand on its soft bed, the grain grown to a bead, and a great round pearl with the lid pushed high."""
    f = Figure()

    def valve(hinge, open_, k, part, up):
        """Half a shell, a ribbed fan hung at the back; open_ is how far it is tipped up from flat."""
        out = W.unit(NEAR * math.cos(open_) + UP * math.sin(open_))      # from the hinge to the lip
        n0 = W.unit(np.cross(out, RIGHT)) * (1.0 if up else 1.0)
        dome = -n0 if (float(n0 @ UP) > 0) != up else n0
        for i in range(6):                                               # ring after ring out to the lip
            q = (i + 0.7) / 6
            r = 44.0 * k * q
            m = max(3, round(2.3 * r / 6.4))
            for j in range(m):
                a = -1.15 + 2.3 * (j + 0.5) / m
                d = out * math.cos(a) + RIGHT * math.sin(a)
                bow = 9.0 * k * math.sin(math.pi * min(1.0, q * 0.93))
                rib = 1.3 * (1.0 if (j + i) % 2 else -1.0)
                f.plate(hinge + d * r + dome * (bow + rib * 0.5), W.unit(dome + d * (q - 0.5) * 0.9), d, (2.3 * r / m * 0.90, 3.0, 44.0 * k / 6 * 0.92), part)

    def oyster(x, y, k, open_, r):
        hinge = at(x, y, -20.0 * k)
        valve(hinge, -0.22, k, "lower", False)
        valve(hinge, open_, k, "lid", True)
        c = hinge + at(0.0, -2.0, 24.0 * k)
        for i in range(10):                                              # the soft bed, in frills
            a = TAU * i / 10
            f.plate(c + at(13.5 * k * math.cos(a), -1.0, 11.0 * k * math.sin(a)), W.unit(UP + at(math.cos(a), 0.0, math.sin(a)) * 0.5), at(-math.sin(a), 0.0, math.cos(a)), (5.0, 2.6, 6.6 * k), "bed")
        if r < 3.0:
            f.plate(c + UP * 4.0, NEAR, UP, (4.6, 4.6, 4.6), "pearl")
        else:
            orb(f, float(c @ RIGHT), float(c @ UP) + r + 0.5, float(c @ NEAR), r, "pearl", 3.0)
    oyster(-45.0, 18.0, 0.92, 1.10, 2.0)
    oyster(47.0, 18.0, 0.92, 1.15, 8.6)
    oyster(0.0, -72.0, 1.28, 1.25, 15.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def cold_is_a_wedge():
    """How frost splits a rock, in three pictures from left to right: rain falling into a crack in the top of a boulder, the crack forced wide by a wedge of ice that stands up out of it under a snowflake, and the boulder in two halves fallen apart."""
    f = Figure()
    B = -56.0

    def rock(cx, gap, deep, lean=0.0, apart=0.0):
        """A boulder with a crack from the top: gap wide at the lip and deep down."""
        for s in (-1.0, 1.0):
            c, w = math.cos(-s * lean), math.sin(-s * lean)
            for g, z in ((1.0, 15.0), (1.0, 5.0), (-1.0, -5.0), (-1.0, -15.0)):
                for i in range(9):
                    for j in range(5):
                        y = -23.5 + 5.7 * i
                        half = (26.0 + 2.4 * math.sin(2.3 * i + 1.7 * s)) * math.sqrt(max(0.0, 1.0 - (abs(y + 3.0) / 33.0) ** 2.6)) * (1.0 - 0.012 * abs(z))
                        edge = gap * max(0.0, (y - (25.0 - deep)) / deep) if y > 25.0 - deep else 0.0
                        if apart:
                            edge = 1.0
                        a, b = edge + 0.4, half
                        if b - a < 5.0:
                            continue
                        m = max(1, round((b - a) / 5.8))
                        if j >= m or (abs(z) < 10.0 and 0 < j < m - 1 and i < 8):
                            continue
                        x = s * (a + (b - a) * (j + 0.5) / m)
                        X, Y = x - s * 0.0, y + 26.0
                        px, py = s * 24.0, 0.0                            # each half tips about its own outer foot
                        rx, ry = c * (X - px) - w * (Y - py) + px, w * (X - px) + c * (Y - py) + py
                        f.plate(at(cx + rx + s * apart, B + 3.0 + ry, z + 1.5 * math.sin(2.1 * i + 3.3 * j)), W.unit(NEAR * g + RIGHT * 0.12 * math.sin(3.0 * i + j)), W.unit(at(-w, c)), ((b - a) / m * 0.91, 7.0, 5.3), "rock")
    # rain into the crack
    rock(-67.0, 5.6, 26.0)
    for i, (x, y) in enumerate(((-84.0, 62.0), (-72.0, 74.0), (-60.0, 60.0), (-48.0, 72.0), (-66.0, 46.0), (-82.0, 42.0), (-50.0, 46.0))):
        f.plate(at(x, y, 6.0 * math.sin(2.0 * i)), NEAR, UP, (3.4, 3.4, 6.4), "rain")
        f.plate(at(x, y + 6.4, 6.0 * math.sin(2.0 * i)), NEAR, UP, (1.8, 1.8, 4.6), "rain")
    # ice in it
    rock(-3.0, 15.0, 44.0)
    for i in range(8):
        y = B + 16.0 + 5.8 * i
        w = 2.0 + 2.05 * i
        for z in (13.0, 0.0, -13.0):
            m = max(1, round(w / 7.0))
            for j in range(m):
                f.plate(at(-3.0 - w / 2 + w * (j + 0.5) / m, y + 2.0, z), W.unit(NEAR + RIGHT * 0.3 * math.sin(4.0 * i + j)), UP, (w / m * 0.86, 9.0, 5.2), "ice")
    for i in range(6):                                                   # the snowflake over it
        a = TAU * i / 6 + math.pi / 6
        d = at(math.cos(a), math.sin(a))
        s = at(-math.sin(a), math.cos(a))
        c = at(0.0, 50.0)
        for q in range(3):
            f.plate(c + d * (4.6 + 5.6 * q), NEAR, d, (2.8, 2.6, 5.2), "flake")
        for g in (-1.0, 1.0):
            v = W.unit(d + s * g)
            f.plate(c + d * 11.0 + v * 4.0, NEAR, v, (2.2, 2.2, 6.0), "flake")
    # two halves
    rock(65.0, 1.0, 40.0, 0.26, 4.5)
    n = 27
    for i in range(n):
        x = -97.0 + 194.0 * (i + 0.5) / n
        for g in range(4):
            f.plate(at(x, B - 2.0 + 0.9 * math.sin(1.3 * i + 0.8 * g), 20.0 - 13.4 * g), UP, RIGHT, (12.0, 4.0, 194.0 / n * 0.93), "ground")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def the_lodger():
    """How a strangler fig takes a tree, in three pictures from left to right: a tree with a small plant sprouting in the fork of its boughs, the same tree with ropes of root let down round its trunk to the ground, and a hollow net of roots standing under the fig's own crown, the tree inside it gone."""
    f = Figure()
    B = -72.0

    def crown(cx, cy, k, part):
        for dx, dy, r in ((0.0, 3.0, 15.0), (-15.0, -3.0, 11.0), (15.0, -3.0, 11.0)):
            orb(f, cx + dx * k, cy + dy * k, 0.0, r * k, part, 3.0)

    def trunk(cx, y0, y1, r):
        n = round((y1 - y0) / 7.6)
        for i in range(n):
            y = y0 + (y1 - y0) * (i + 0.5) / n
            rr = r * (1.0 + 0.5 * max(0.0, 1.0 - (y - y0) / 14.0))
            m = 7
            for j in range(m):
                a = TAU * (j + 0.5 * (i % 2)) / m
                o = at(math.cos(a), 0.0, math.sin(a))
                f.plate(at(cx, y) + o * rr, o, UP, (TAU * rr / m * 0.9, 2.8, (y1 - y0) / n * 0.92), "trunk")
        return y1

    def sprout(x, y, k):
        for i, a in enumerate((-0.9, -0.3, 0.3, 0.9)):
            v = W.unit(at(math.sin(a), math.cos(a), 0.4))
            for j, w in enumerate((2.4, 5.6, 6.4, 3.4)):
                f.plate(at(x, y, 8.0) + v * (2.4 + 4.0 * j) * k, W.unit(NEAR + UP * 0.2), v, (w * k, 2.2, 3.7 * k), "fig")

    def rope(cx, r, a0, turn, y0, y1, w, part="root"):
        """One root down the outside, winding a little."""
        n = max(2, round((y0 - y1) / 6.0))
        P = []
        for i in range(n + 1):
            q = i / n
            a = a0 + turn * q
            rr = r * (1.0 + 0.55 * max(0.0, (q - 0.80) / 0.20))
            P.append(at(cx + rr * math.cos(a), y0 + (y1 - y0) * q, rr * math.sin(a)))
        for i in range(n):
            d = P[i + 1] - P[i]
            m = (P[i] + P[i + 1]) / 2
            o = W.unit(m - at(cx, float(m @ UP)))
            f.plate(m, o, W.unit(d), (w, 3.4, float(np.linalg.norm(d)) * 0.92), part)
    X = -64.0
    trunk(X, B + 3.0, 14.0, 6.4)
    for s in (-1.0, 1.0):
        bar(f, at(X + 3.0 * s, 16.0), at(X + 15.0 * s, 32.0), 5.4, 4.6, "bough", 5.6)
    sprout(X, 19.0, 1.0)
    crown(X - 2.0, 50.0, 1.05, "leaves")
    X = 0.0
    X = 2.0
    trunk(X, B + 3.0, -14.0, 6.4)
    trunk(X, 14.0, 26.0, 6.0)
    for i in range(6):
        rope(X, 10.6, TAU * i / 6 + 0.3, 1.1 * (1.0 if i % 2 else -1.0), 22.0, B + 3.0 + (0.0 if i % 3 else 18.0), 3.6)
    for s in (-1.0, 1.0):
        sprout(X + 11.0 * s, 24.0, 1.25)
    crown(X, 52.0, 1.05, "leaves")
    X = 66.0
    for i in range(9):
        rope(X, 13.0, TAU * i / 9, 1.3, 30.0, B + 3.0, 4.4)
        rope(X, 13.6, TAU * i / 9, -1.3, 30.0, B + 3.0, 4.4)
    crown(X, 50.0, 1.2, "crown")
    n = 27
    for i in range(n):
        x = -97.0 + 194.0 * (i + 0.5) / n
        for g in range(4):
            f.plate(at(x, B - 1.0 + 0.9 * math.sin(1.3 * i + 0.8 * g), 20.0 - 13.4 * g), UP, RIGHT, (12.0, 4.0, 194.0 / n * 0.93), "ground")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "GrainOfAnnoyance": (grain_of_annoyance, "A pearl growing in three pictures: an open oyster with a grain of sand on its bed, the grain grown to a bead, and a great round pearl.", "It could not get rid of the thing, so it was polite to it for years. Each element is its own plant."),
    "ColdIsAWedge": (cold_is_a_wedge, "Frost splitting a boulder in three pictures: rain falling into a crack, a wedge of ice forcing it wide, and two halves fallen apart.", "Water came in and asked to stay the night. Each element is its own plant."),
    "TheLodger": (the_lodger, "A strangler fig taking a tree in three pictures: a sprout in the fork, roots let down round the trunk, and a hollow net of roots with the tree gone.", "It only ever asked for a little room at the top. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
