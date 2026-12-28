#!/usr/bin/env python3
"""Musk oxen in a wall, and a shrimp with a hammer."""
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


def shoulder_to_shoulder():
    """Musk oxen standing their ground, from in front: three of them shoulder to shoulder in a wall, shaggy skirts of hair hanging to their hooves, each with a broad boss of horn parted down the middle of its brow that sweeps down past the eyes and hooks up at the tips; a calf's small face looks out between two of them, and below, side on, a wolf stands looking up at them."""
    f = Figure()
    def ox(X, Y, Z):
        for i in range(9):                                               # hair, in long hanging locks
            q = (i - 4) / 4.0
            top = Y + 44.0 - 20.0 * q * q
            low = Y - 38.0 + 5.0 * (i % 2)
            for a, b in ((0.02, 0.33), (0.35, 0.66), (0.68, 0.98)):
                if abs(q) < 0.45 and a > 0.3 and a < 0.6:
                    continue                                             # the face goes here
                y0, y1 = top + (low - top) * a, top + (low - top) * b
                f.plate(at(X + 27.0 * q, 0.5 * (y0 + y1), Z + 7.0 * (1.0 - q * q) - 6.0), W.unit(NEAR + RIGHT * (0.7 * q)), UP, (6.2, 6.0, y0 - y1), "hair")
        for g in (-1.0, 1.0):
            bar(f, at(X + 12.0 * g, Y - 38.0, Z), at(X + 12.0 * g, Y - 50.0, Z), 7.0, 6.0, "leg", 6.0)
        F = Z + 14.0
        f.plate(at(X, Y + 10.0, F), NEAR, UP, (13.0, 6.0, 9.0), "face")   # brow, nose, muzzle
        f.plate(at(X, Y + 0.0, F + 1.0), NEAR, UP, (12.0, 6.0, 10.0), "face")
        f.plate(at(X, Y - 11.0, F + 2.0), NEAR, UP, (15.0, 7.0, 10.0), "muzzle")
        for g in (-1.0, 1.0):
            f.plate(at(X + 10.0 * g, Y + 5.0, F), NEAR, UP, (4.6, 5.0, 4.6), "eye")
            chain(f, ((X + 1.6 * g, Y + 20.0, F + 4.0), (X + 11.0 * g, Y + 19.0, F + 4.0), (X + 19.0 * g, Y + 8.0, F + 4.0), (X + 23.0 * g, Y - 3.0, F + 4.0), (X + 29.0 * g, Y + 0.0, F + 6.0), (X + 31.0 * g, Y + 11.0, F + 8.0)), 9.6, 3.0, "horn", 5.0, 5.0)
    ox(-66.0, 52.0, -4.0)
    ox(0.0, 66.0, 4.0)
    ox(66.0, 52.0, -4.0)
    for X in (-33.0, 33.0):                                              # a calf looking out on each side
        Y, Z = 14.0, 16.0
        f.plate(at(X, Y + 9.0, Z), NEAR, UP, (14.0, 6.0, 7.0), "calf")
        f.plate(at(X, Y + 1.0, Z + 1.0), NEAR, UP, (10.0, 6.0, 8.0), "calf")
        f.plate(at(X, Y - 6.0, Z + 2.0), NEAR, UP, (8.0, 6.0, 5.0), "calf")
        for g in (-1.0, 1.0):
            f.plate(at(X + 11.0 * g, Y + 10.0, Z), NEAR, W.unit(at(g, 0.3)), (4.6, 4.0, 7.0), "calf")
    wolf = ((-40, 9), (-30, 13), (-8, 12), (6, 15), (17, 25), (22, 34), (26, 27), (36, 24), (45, 20), (44, 15), (32, 13), (26, 4), (20, -6), (19, -28), (25, -31), (13, -31), (12, -8), (-12, -5), (-22, -6), (-25, -17), (-20, -28), (-14, -31), (-27, -31), (-33, -17), (-36, -4), (-42, -2), (-52, -15), (-60, -18), (-52, -4), (-46, 6))
    shape(f, wolf, 8.0, -72.0, 1.0, "wolf", 5.0, 4.2, ((29.0, 21.0, 2.6),), 1.0)
    for i in range(20):
        f.plate(at(-85.0 + 9.0 * i, -108.0, 0.0), UP, RIGHT, (16.0, 4.0, 8.4), "snow")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def one_blow():
    """How a mantis shrimp opens a snail, in two pictures, one over the other: above, the shrimp at the left side on, a long jointed body in plates, two eyes on stalks, a fanned tail and one great clubbed arm folded shut under its chin, with a snail shell before it; below, the arm shot straight out, a ring of short lines where it hit, and the shell in pieces flying."""
    f = Figure()
    def shrimp(X, Y, out):
        for i in range(9):                                               # plate behind plate
            x = X - 10.0 - 8.6 * i
            y = Y + 5.0 * math.sin(0.30 * i + 0.4)
            r = (10.0, 12.0, 12.4, 12.4, 12.0, 12.0, 11.6, 11.0, 10.0)[i]
            for k in range(7):
                b = -2.2 + 4.4 * k / 6
                o = at(0.0, math.cos(b), math.sin(b))
                f.plate(at(x, y) + o * r, o, RIGHT, (r * 0.70, 3.2, 8.2), "plate")
            if 2 <= i <= 7:
                for g in (-1.0, 1.0):
                    bar(f, at(x, y - 8.0, 6.0 * g), at(x + (3.0 if i % 2 else -3.0), y - 20.0, 8.0 * g), 4.4, 3.0, "swimmer", 6.0)
        tx, ty = X - 88.0, Y + 4.0
        for k in range(5):                                               # the tail fan
            a = math.pi + 0.42 * (k - 2)
            u = at(math.cos(a), math.sin(a))
            f.plate(at(tx, ty) + u * 8.0, NEAR, u, (6.0, 8.0, 14.0), "fan")
        head = ((-12, -9), (-13, 8), (-4, 13), (8, 11), (14, 3), (10, -6), (0, -11))
        shape(f, head, X + 4.0, Y, 1.0, "head", 7.0, 4.4, (), 1.0)
        for g in (-1.0, 1.0):
            bar(f, at(X + 13.0, Y + 8.0, 4.0 * g), at(X + 18.0, Y + 18.0, 7.0 * g), 2.6, 2.6, "stalk", 6.0)
            f.plate(at(X + 19.0, Y + 22.0, 7.4 * g), NEAR, W.unit(at(0.5, 1.0)), (7.0, 6.0, 8.4), "eye")
            chain(f, ((X + 16.0, Y + 6.0, 3.0 * g), (X + 28.0, Y + 16.0, 8.0 * g), (X + 36.0, Y + 30.0, 12.0 * g)), 2.0, 1.6, "feeler", 2.0, 6.0)
            for q in (0.0, 1.0):
                chain(f, ((X - 4.0 - 8.0 * q, Y - 9.0, 5.0 * g), (X - 8.0 * q, Y - 16.0, 9.0 * g), (X - 2.0 - 8.0 * q, Y - 24.0, 9.0 * g)), 3.0, 2.4, "leg", 3.0, 5.0)
        if not out:                                                      # folded: elbow forward, club tucked under
            chain(f, ((X + 18.0, Y - 6.0, 0.0), (X + 35.0, Y - 1.0, 0.0)), 6.4, 6.4, "arm", 7.0, 6.0)
            chain(f, ((X + 35.0, Y - 9.0, 0.0), (X + 27.0, Y - 14.0, 0.0)), 6.4, 7.0, "arm", 7.0, 5.0)
            orb(f, X + 19.0, Y - 19.0, 0.0, 6.4, "club", 4.0)
        else:                                                            # let go
            chain(f, ((X + 12.0, Y - 5.0, 0.0), (X + 30.0, Y - 9.0, 0.0), (X + 44.0, Y - 9.0, 0.0)), 6.4, 7.0, "arm", 7.0, 6.0)
            orb(f, X + 51.0, Y - 9.0, 0.0, 7.4, "club", 4.0)
    def shell(X, Y):
        for i in range(26):
            a = 0.42 * i
            r = 20.0 * math.exp(-0.105 * i)
            c = at(X + r * math.cos(a), Y + r * math.sin(a))
            w = 0.62 * r
            d = W.unit(at(-math.sin(a), math.cos(a)))
            for g in (-1.0, 1.0):
                f.plate(c + NEAR * (0.45 * w * g), W.unit(NEAR * g + at(math.cos(a), math.sin(a)) * 0.6), d, (w, 3.0, 0.42 * r * 0.96 + 0.6), "shell")
    for Y in (22.0, -86.0):
        for i in range(22):
            f.plate(at(-94.0 + 9.0 * i, Y, 0.0), UP, RIGHT, (24.0, 4.0, 8.6), "sand")
    shrimp(4.0, 52.0, False)
    shell(66.0, 45.0)
    shrimp(-2.0, -56.0, True)
    cx, cy = 60.0, -65.0
    for i in range(9):                                                   # the blow
        a = -1.35 + 2.7 * i / 8
        u = at(math.cos(a), math.sin(a))
        bar(f, at(cx, cy) + u * 11.0, at(cx, cy) + u * 19.0, 2.4, 3.0, "blow", 8.0)
    for i, (x, y) in enumerate(((84.0, -44.0), (92.0, -62.0), (82.0, -78.0), (70.0, -34.0), (97.0, -80.0), (99.0, -40.0))):
        a = 1.1 * i
        for q in range(3):                                               # a curved piece of shell each
            b = a + 0.5 * q
            f.plate(at(x + 6.0 * math.cos(b), y + 6.0 * math.sin(b), 0.0), at(math.cos(b), math.sin(b)), at(-math.sin(b), math.cos(b)), (9.0, 3.0, 3.4), "piece")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ShoulderToShoulder": (shoulder_to_shoulder, "Three musk oxen in a wall with their calves behind them, and a wolf looking up.", "None of them has ever turned its back. Each element is its own plant."),
    "OneBlow": (one_blow, "How a mantis shrimp opens a snail: the club folded, and the club let go.", "Over before the water knows. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
