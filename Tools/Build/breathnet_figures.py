#!/usr/bin/env python3
"""Humpback whales and their net of bubbles."""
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


def ring_of_breath():
    """How humpback whales fish with bubbles, in three pictures from left to right: a whale circling down below a shoal and letting out a line of bubbles that winds up round it, the ring closed into a tall net with the fish packed inside, and the whale coming straight up through the middle with its mouth wide open and the fish spilling over its lip."""
    f = Figure()
    S = 40.0

    def bead(x, y, z, r):
        """One bubble: two tiles crossed."""
        a = 1.7 * x + 0.9 * y + z
        f.plate(at(x, y, z), W.unit(at(math.sin(a), 0.4, math.cos(a))), W.unit(np.cross(W.unit(at(math.sin(a), 0.4, math.cos(a))), UP)), (2.0 * r, 2.0 * r, 2.0 * r), "bubble")

    def fish(cx, cy, r, h, n, turn=0.0):
        for i in range(n):
            y = 1.0 - 2.0 * (i + 0.5) / n
            q, t = math.sqrt(1 - y * y), i * 2.399963 + turn
            p = at(cx + r * q * math.cos(t), cy + h * y, r * q * math.sin(t))
            d = W.unit(at(-math.sin(t), 0.12 * math.sin(3 * t), math.cos(t)))
            f.plate(p, NEAR if abs(float(d @ NEAR)) < 0.8 else RIGHT, d, (3.2, 2.2, 7.0), "fish")
            f.plate(p - d * 5.6, NEAR if abs(float(d @ NEAR)) < 0.8 else RIGHT, d, (4.4, 1.6, 2.6), "fish")

    def bubbles(cx, r, y0, y1, turns, n, big):
        for i in range(n):
            q = i / (n - 1)
            a = TAU * turns * q + 0.6
            rr = big * (0.72 + 0.42 * q) * (1.0 + 0.16 * math.sin(2.7 * i))
            bead(cx + r * math.cos(a), y0 + (y1 - y0) * q, r * math.sin(a), rr)

    def whale(pts, w, k, gape=False):
        P_ = [np.array(p, float) for p in pts]
        body(f, P_, [v * k for v in w], [v * k * 0.94 for v in w], 13 if not gape else 9, 12, "whale", thick=2.8)

    # circling below
    X = -66.0
    fish(X, 6.0, 13.0, 20.0, 34)
    bubbles(X, 27.0, -34.0, 26.0, 1.9, 34, 1.9)
    arc = [at(X + x, y, 0.0) for x, y in ((31.0, -42.0), (27.0, -48.0), (19.0, -55.0), (8.0, -60.0), (-4.0, -61.5), (-15.0, -59.0), (-23.0, -53.0), (-28.0, -46.0))]
    for z in (-1.0, 1.0):
        d = W.unit(at(-0.5, -0.75, 0.7 * z))
        for i in range(6):
            f.plate(arc[3] + at(4.0, -5.0, 6.0 * z) + d * (2.0 + 4.8 * i), W.unit(np.cross(d, UP)), d, (6.0 - 0.7 * i, 2.2, 4.5), "flipper")
        orb(f, float(arc[2] @ RIGHT) + 2.0, float(arc[2] @ UP) + 2.0, 8.6 * z, 1.5, "eye", 1.4)
    whale(arc, [2.6, 6.0, 9.2, 10.4, 9.0, 6.0, 3.4, 2.2], 1.0)
    t = W.unit(arc[-1] - arc[-2])
    s = W.unit(NEAR * 0.6 + at(float(t @ UP), -float(t @ RIGHT)))
    for g in (-1.0, 1.0):
        for i in range(4):
            f.plate(arc[-1] + t * (3.0 + 1.6 * i) + s * g * (2.8 + 4.4 * i), W.unit(np.cross(t, s)), W.unit(s * g + t * 0.4), (7.4 - 1.4 * i, 2.4, 4.3), "fluke")
    # the net shut
    X = -2.0
    fish(X, -4.0, 13.0, 27.0, 44, 1.0)
    for k in range(7):
        y = -44.0 + 12.4 * k
        n = 12
        for i in range(n):
            a = TAU * (i + 0.5 * (k % 2)) / n
            bead(X + 23.0 * math.cos(a), y, 23.0 * math.sin(a), 1.8 + 0.16 * k)
    # up through the middle
    X = 62.0
    whale([at(X, 34), at(X, 26), at(X, 12), at(X, -8), at(X, -28), at(X, -46), at(X, -58)], [13.0, 14.6, 15.4, 14.0, 10.0, 5.6, 3.0], 1.0)
    for g in (-1.0, 1.0):                                        # the mouth: a flat upper jaw, a great pouched lower one
        for i in range(4):
            for j in range(3):
                if g > 0:
                    f.plate(at(X + 13.0 + 3.4 * i, 37.0 + 6.6 * i, -6.4 + 6.4 * j), W.unit(at(1.0, -0.5)), W.unit(at(0.46, 1.0)), (6.0, 3.0, 6.6), "lower jaw")
                else:
                    f.plate(at(X - 11.0 - 1.2 * i, 37.0 + 6.8 * i, (-6.0 + 6.0 * j) * (1.0 - 0.18 * i)), W.unit(at(-1.0, -0.16)), W.unit(at(-0.17, 1.0)), (5.6 * (1.0 - 0.18 * i), 3.0, 6.4), "upper jaw")
    for i in range(14):                                          # baleen hanging from the upper jaw
        f.plate(at(X - 8.4 - 0.32 * i, 40.0 + 1.5 * i, -9.0 + 1.4 * i), RIGHT, W.unit(at(0.8, -0.5)), (1.2, 1.2, 6.0), "baleen")
    for i in range(6):                                           # the pleats of the throat
        for j in range(6):
            a = -0.9 + 0.36 * i
            f.plate(at(X + 16.4 * math.cos(a), 26.0 - 7.0 * j, 16.4 * math.sin(a)), W.unit(at(math.cos(a), 0.0, math.sin(a))), UP, (1.6, 2.4, 6.2), "pleat")
    fish(X + 4.0, 50.0, 9.0, 8.0, 12)
    for g in (-1.0, 1.0):
        d = W.unit(at(0.75 * g, -0.75, 0.5))
        for i in range(6):
            f.plate(at(X + 11.0 * g, 2.0, 8.0) + d * (5.0 + 5.2 * i), W.unit(np.cross(d, UP)), d, (6.4 - 0.7 * i, 2.4, 4.8), "flipper")
        for i in range(4):
            f.plate(at(X + g * (3.0 + 5.0 * i), -62.0 - 1.4 * i), W.unit(NEAR + UP * 0.4), W.unit(at(g, -0.3)), (8.0 - 1.5 * i, 2.4, 4.7), "fluke")
    for i in range(14):
        a = TAU * i / 14
        if i % 7 in (0, 1, 6):
            continue
        bead(X + 29.0 * math.cos(a), -20.0 + 4.4 * i, 24.0 * math.sin(a), 2.6)
    for i in range(27):                                          # the top of the sea
        x = -97.0 + 194.0 * (i + 0.5) / 27
        for g in range(4):
            if math.hypot(x - 62.0, 18.0 - 12.0 * g) < 24.0:
                continue
            f.plate(at(x, S + 1.3 * math.sin(0.8 * i + 0.9 * g), 18.0 - 12.0 * g), UP, RIGHT, (8.0, 2.6, 6.4), "sea")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "RingOfBreath": (ring_of_breath, "How humpback whales fish with bubbles in three pictures: circling under a shoal, the net of bubbles shut round it, up through the middle mouth open", "They built a net out of nothing but breathing out. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
