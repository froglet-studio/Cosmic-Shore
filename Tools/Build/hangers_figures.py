#!/usr/bin/env python3
"""Four that hang about: a sloth by four sets of hooks, an orangutan by its long arms, a spider monkey by its tail and a bat by its toes."""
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




def upside_down_club(seed=0):
    """Four that hang from the same kind of bough, two above two: a sloth by all four hooked feet, belly up; an orangutan
    by two long arms; a spider monkey by its tail alone, reaching down for a fruit; and a bat folded in its wings."""
    f = Figure()

    def bough(ox, y, a=-48, b=48):
        chain(f, ((ox + a, y + 1, 0), (ox, y + 4, 0), (ox + b, y, 0)), 6.4, 5.4, "bough", 8.0, step=6.4)
    # sloth
    ox, oy = -58.0, 60.0
    bough(ox, oy + 34)
    shape(f, ((-28, 4), (-24, -10), (-6, -17), (14, -14), (24, -4), (20, 6), (0, 4), (-16, 8)), ox, oy, 1.0, "sloth", 8.0, 3.6)
    n = 13
    rim(f, [(ox + 34 + 10.5 * math.cos(TAU * i / n), oy + 5 + 10.5 * math.sin(TAU * i / n)) for i in range(n)], "sloth's head", 4.4, 8.0, step=4.8)
    for x, y in ((31, 7), (38, 7)):
        f.plate(at(ox + x, oy + y, 3), NEAR, at(1, 0.3 if x < 34 else -0.3), (3.0, 3.4, 5.0), "eye stripe")
    chain(f, ((ox + 30, oy + 1, 3), (ox + 34, oy - 1, 3), (ox + 39, oy + 1, 3)), 2.0, 2.0, "smile", 3.0, step=4.2)
    for x0, x1, z in ((-24, -30, 4), (-17, -18, -4), (14, 12, 4), (20, 25, -4)):
        chain(f, ((ox + x0, oy + 5, z), (ox + x1, oy + 20, z), (ox + x1 + 1, oy + 33, z)), 5.4, 4.4, "leg", 5.0, step=5.0)
        for d in (-3, 0, 3):
            bar(f, at(ox + x1 + 1 + d, oy + 34, 8), at(ox + x1 + 2 + d, oy + 43, 6), 1.9, 2.4, "hook", 4.6)
    # orangutan
    ox, oy = 58.0, 58.0
    bough(ox, oy + 38)
    chain(f, ((ox - 16, oy + 40, 7), (ox - 20, oy + 18, 6), (ox - 8, oy - 8, 5)), 5.0, 7.4, "long arm", 6.0, step=5.0)
    shape(f, ((-14, -20), (-16, -4), (-8, 10), (6, 10), (15, -2), (14, -18), (2, -26)), ox + 4, oy - 18, 0.95, "orangutan", 8.0, 3.6)
    n = 14
    shape(f, [(14 * math.cos(TAU * i / n), 13 * math.sin(TAU * i / n)) for i in range(n)], ox + 14, oy + 0, 0.95, "wide face", 10.0, 3.2, holes=((-4.4, 3, 2.2), (4.4, 3, 2.2)))
    chain(f, ((ox + 16, oy - 16, 3), (ox + 36, oy - 10, 4), (ox + 44, oy + 14, 4), (ox + 40, oy + 36, 7)), 6.4, 5.0, "long arm", 6.0, step=5.0)
    chain(f, ((ox - 6, oy - 36, 3), (ox - 20, oy - 42, 4), (ox - 28, oy - 32, 4)), 6.0, 5.0, "leg", 5.0, step=5.0)
    chain(f, ((ox + 12, oy - 38, 3), (ox + 20, oy - 48, 4), (ox + 12, oy - 54, 4)), 6.0, 5.0, "leg", 5.0, step=5.0)
    for k in range(6):
        bar(f, at(ox - 11 + 5.6 * k, oy - 40 - 2 * (k % 2), 6), at(ox - 12 + 5.6 * k, oy - 47 - 3 * (k % 2), 6), 2.6, 3.0, "long hair", 4.6)
    # spider monkey
    ox, oy = -58.0, -66.0
    bough(ox, oy + 36)
    chain(f, ((ox + 6, oy + 34, 7), (ox + 1, oy + 45, 4), (ox - 6, oy + 42, 0), (ox - 7, oy + 28, 4), (ox - 1, oy + 14, 3), (ox + 0, oy + 4, 0)), 4.0, 5.0, "tail wound round the bough", 5.0, step=4.8)
    shape(f, ((-8, 8), (8, 8), (11, -6), (8, -20), (-8, -20), (-11, -6)), ox, oy - 4, 1.0, "spider monkey", 7.0, 3.4)
    n = 12
    shape(f, [(9.5 * math.cos(TAU * i / n), 9.5 * math.sin(TAU * i / n)) for i in range(n)], ox + 1, oy - 35, 1.0, "head", 7.0, 2.9, holes=((-3.4, -1, 1.9), (3.4, -1, 1.9)))
    for s in (-1.0, 1.0):
        chain(f, ((ox + s * 9, oy + 2, 3), (ox + s * 24, oy + 10, 4), (ox + s * 34, oy - 2, 4)), 4.0, 3.0, "leg", 4.0, step=4.8)
    chain(f, ((ox + 9, oy - 21, 3), (ox + 24, oy - 32, 4), (ox + 32, oy - 46, 4)), 4.0, 3.0, "arm", 4.0, step=4.8)
    chain(f, ((ox - 9, oy - 21, 3), (ox - 25, oy - 28, 4), (ox - 36, oy - 20, 4)), 4.0, 3.0, "arm", 4.0, step=4.8)
    orb(f, ox + 36, oy - 53, 4.0, 5.4, "fruit")
    # bat
    ox, oy = 60.0, -66.0
    bough(ox, oy + 36)
    for x in (-5, 5):
        bar(f, at(ox + x, oy + 34, 5), at(ox + x, oy + 22, 5), 3.0, 3.4, "foot", 4.8)
    for s in (-1.0, 1.0):
        shape(f, ((2, 22), (12, 18), (19, 4), (17, -16), (8, -30), (4, -12)), ox, oy, 1.0, "folded wing", 7.0, 3.5, flip=s)
    shape(f, ((-8, 6), (8, 6), (9, -4), (14, -20), (4, -11), (-4, -11), (-14, -20), (-9, -4)), ox, oy - 35, 1.0, "bat's face", 9.0, 2.9, holes=((-3.8, -1, 2.0), (3.8, -1, 2.0)))
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "UpsideDownClub": (upside_down_club, "Four that hang about: a sloth by four sets of hooks, an orangutan by its long arms, a spider monkey by its tail and a bat by its toes.", "Only the bat minds being the right way up. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
