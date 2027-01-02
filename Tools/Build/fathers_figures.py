#!/usr/bin/env python3
"""Four fathers minding the eggs: a penguin with one on its feet, a seahorse giving birth, a midwife toad wound in eggs and an ostrich on the nest."""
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




def ask_your_father(seed=0):
    """Four fathers, two above two: an emperor penguin with the egg on its feet under a fold of belly; a seahorse with a
    round pouch and tiny seahorses coming out of it; a midwife toad with strings of eggs wound round its hind legs; and an
    ostrich sitting on a clutch of great eggs."""
    f = Figure()
    # penguin
    ox, oy = -58.0, 48.0
    shape(f, ((-17, -26), (-22, -8), (-19, 14), (-10, 30), (6, 32), (15, 18), (19, -4), (15, -24)), ox, oy, 1.0, "penguin", 8.0, 3.8)
    shape(f, ((-8, -6), (-9, 4), (-2, 10), (6, 7), (9, 0), (6, -6)), ox + 3, oy + 41, 1.0, "head", 6.0, 2.9, holes=((2, 3, 2.1),))
    bar(f, at(ox + 12, oy + 41), at(ox + 24, oy + 36), 3.0, 3.0, "bill bent to the egg", 4.4)
    chain(f, ((ox - 6, oy + 20, 9), (ox - 12, oy + 4, 10), (ox - 9, oy - 12, 10)), 6.0, 4.4, "flipper", 3.0, step=5.0)
    n = 13
    rim(f, [(ox + 10 + 9.5 * math.cos(TAU * i / n), oy - 29 + 11 * math.sin(TAU * i / n)) for i in range(n)], "egg", 3.6, 8.0, z=8.0, step=4.4)
    orb(f, ox + 10, oy - 29, 8.0, 4.6, "egg")
    for x in (-8, 10):
        bar(f, at(ox + x - 8, oy - 43), at(ox + x + 10, oy - 43), 4.6, 10.0, "foot", 5.4)
    # seahorse
    ox, oy = 50.0, 56.0
    chain(f, ((ox - 4, oy + 26, 0), (ox - 8, oy + 14, 0), (ox - 6, oy + 2, 0), (ox + 2, oy - 10, 0), (ox + 2, oy - 24, 0), (ox - 6, oy - 36, 0), (ox - 18, oy - 36, 0), (ox - 21, oy - 27, 0), (ox - 13, oy - 24, 0)), 9.0, 4.0, "seahorse", 7.0, step=4.8)
    shape(f, ((-8, -6), (-9, 5), (-2, 11), (6, 7), (9, 2), (22, -1), (22, -5), (8, -5)), ox - 1, oy + 34, 1.0, "head", 6.0, 2.9, holes=((1, 3, 2.1),))
    for k in range(3):
        bar(f, at(ox - 9 + 4.6 * k, oy + 45), at(ox - 11 + 5.6 * k, oy + 52), 2.6, 3.0, "crown", 4.4)
    n = 13
    shape(f, [(13 * math.cos(TAU * i / n), 15 * math.sin(TAU * i / n)) for i in range(n)], ox + 12, oy - 6, 1.0, "pouch", 9.0, 3.2)
    for d in (0.4, 0.0, -0.4):
        bar(f, at(ox - 14, oy + 6), at(ox - 14, oy + 6) - at(math.cos(d), math.sin(d)) * 11, 3.0, 2.4, "back fin", 4.8)
    for x, y in ((33, 8), (45, 20), (47, 0), (38, -14), (60, 11), (58, -13)):
        bar(f, at(ox + x - 1, oy + y + 4), at(ox + x + 6, oy + y + 3), 2.6, 2.6, "little one", 4.0)
        chain(f, ((ox + x, oy + y + 2, 0), (ox + x - 1, oy + y - 5, 0), (ox + x + 4, oy + y - 8, 0)), 2.6, 1.8, "little one", 2.6, step=4.0)
    # midwife toad
    ox, oy = -58.0, -78.0
    shape(f, ((-28, -14), (-26, 2), (-10, 16), (10, 24), (24, 24), (35, 16), (34, 8), (20, 0), (8, -12)), ox, oy, 1.0, "toad", 8.0, 3.7, holes=((22, 17, 3.0),))
    orb(f, ox + 20, oy + 27, 0.0, 4.4, "eye bump")
    chain(f, ((ox + 14, oy + 0, 6), (ox + 22, oy - 12, 7), (ox + 18, oy - 24, 7), (ox + 30, oy - 26, 7)), 5.4, 4.0, "front leg", 5.0, step=4.8)
    chain(f, ((ox - 18, oy - 4, 9), (ox + 2, oy - 6, 10), (ox - 16, oy - 22, 10), (ox + 8, oy - 27, 10)), 7.0, 4.4, "hind leg", 5.0, step=5.0)
    for k, (x, y) in enumerate(((-30, -4), (-36, -10), (-33, -18), (-26, -23), (-39, -24), (-31, -30), (-22, -30), (-24, -13), (-43, -16), (-15, -14), (-13, -31))):
        orb(f, ox + x, oy + y, 14.0, 3.4, "egg")
    # ostrich
    ox, oy = 56.0, -78.0
    shape(f, ((-32, -8), (-34, 6), (-20, 18), (2, 20), (18, 12), (24, -2), (14, -10)), ox, oy, 1.0, "ostrich", 8.0, 3.7)
    for k in range(4):
        chain(f, ((ox - 30, oy + 2 + 4 * k, 3), (ox - 44, oy + 6 + 7 * k, 3), (ox - 52, oy + 2 + 8 * k, 3)), 5.0, 3.6, "plume", 3.0, step=5.0)
    chain(f, ((ox + 18, oy + 8, 0), (ox + 29, oy + 22, 0), (ox + 28, oy + 40, 0), (ox + 32, oy + 52, 0)), 5.0, 4.0, "long neck", 5.0, step=5.0)
    shape(f, ((-7, -4), (-6, 5), (1, 7), (8, 2), (15, -1), (14, -4), (4, -5)), ox + 34, oy + 57, 1.0, "head", 5.0, 2.7, holes=((1, 2, 2.0),))
    for i, x in enumerate((-34, -21, -8, 5, 18, 31)):
        n = 10
        shape(f, [(6.6 * math.cos(TAU * j / n), 8 * math.sin(TAU * j / n)) for j in range(n)], ox + x, oy - 18, 1.0, "egg", 13.0, 3.0)
    bar(f, at(ox - 48, oy - 29), at(ox + 46, oy - 29), 4.6, 12.0, "sand", 7.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AskYourFather": (ask_your_father, "Four fathers minding the eggs: a penguin with one on its feet, a seahorse giving birth, a midwife toad wound in eggs and an ostrich on the nest.", "Mother is out. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
