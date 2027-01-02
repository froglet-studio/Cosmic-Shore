#!/usr/bin/env python3
"""A hoatzin chick climbing back to its nest with the claws on its wings."""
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




def two_claws_to_a_wing(seed=0):
    """A hoatzin chick climbing home: the chick from in front of a slanting branch over water, clambering up it, both
    small wings reaching forward with two hooked claws on each, big feet holding on, a head with a spiky crest; above,
    at the branch's end, a loose nest of sticks with the parent bird on it, long neck and a tall crest of quills."""
    f = Figure()
    A, B = at(-92.0, -66.0, -6.0), at(88.0, -14.0, -6.0)
    d = W.unit(B - A)
    o = W.unit(np.cross(NEAR, d))
    for i in range(24):                                                   # the branch
        q = (i + 0.5) / 24
        for j in range(3):
            f.plate(A + (B - A) * q + o * (6.0 * (j - 1)) + NEAR * (3.0 - 3.0 * abs(j - 1)), W.unit(NEAR + o * 0.6 * (j - 1)), d, (6.0, 3.6, 7.4), "branch")
    body = ((-40, -8), (-34, 8), (-18, 18), (0, 21), (14, 19), (22, 24), (32, 32), (44, 34), (53, 28), (62, 21), (52, 18), (43, 14), (34, 6), (26, -4), (12, -12), (-10, -17), (-30, -16))
    a = 0.80
    k0 = 1.25
    def turn(p):
        return (k0 * (p[0] * math.cos(a) - p[1] * math.sin(a)), k0 * (p[0] * math.sin(a) + p[1] * math.cos(a)))
    X, Y = -46.0, 5.0
    ex, ey = turn((43, 26))
    shape(f, [turn(p) for p in body], X, Y, 1.0, "chick", 11.0, 4.0, holes=((ex, ey, 5.0),))
    f.plate(at(X + ex, Y + ey, 6.0), NEAR, UP, (4.0, 4.0, 4.0), "eye")
    for i in range(5):                                                    # its crest
        x, y = turn((34 + 3 * i, 34))
        b = a + 1.9 - 0.24 * i
        bar(f, at(X + x, Y + y), at(X + x + 15 * math.cos(b), Y + y + 15 * math.sin(b)), 2.6, 2.4, "crest", 5.0)
    sx, sy = turn((14, 2))
    for z, u, v in ((13.0, 1.0, 0.0), (-9.0, 1.12, 18.0)):                # the two small wings with their claws
        P = [(X + sx, Y + sy, z), (X + sx + 26 * u, Y + sy + 2 + v, z), (X + sx + 50 * u, Y + sy - 12 + v, z)]
        chain(f, P, 11.0, 8.0, "wing", 4.0, step=5.0)
        for i in range(8):                                                # stubs of feather
            q = (i + 0.5) / 8
            m = 2.0 * q
            p, g = (P[0], P[1]) if m < 1.0 else (P[1], P[2])
            m %= 1.0
            x, y = p[0] + (g[0] - p[0]) * m, p[1] + (g[1] - p[1]) * m
            bar(f, at(x, y - 5.0, z), at(x - 5.0, y - 19.0 + 8.0 * q, z), 4.0, 2.0, "feather", 4.8)
        x, y = P[2][0], P[2][1]
        for m in (0.0, 1.0):                                              # two hooks at the bend
            chain(f, ((x - 7 * m, y + 6 * m, z + 3), (x + 13 - 6 * m, y + 6 + 9 * m, z + 3), (x + 23 - 6 * m, y + 1 + 9 * m, z + 3), (x + 25 - 6 * m, y - 11 + 9 * m, z + 3)), 5.4, 2.2, "claw", 4.4, step=4.4)
    for x0, z in ((-20, 9.0), (-4, -7.0)):                                # its feet on the branch
        k = [turn((x0, -12)), turn((x0 - 4, -26 - 0.3 * x0))]
        chain(f, [(X + x, Y + y, z) for x, y in k], 6.0, 4.6, "leg", 4.6, step=4.6)
        fx, fy = k[1]
        for j in range(3):
            b = 0.28 + 0.4 * (j - 1)
            chain(f, ((X + fx, Y + fy, z), (X + fx + 13 * math.cos(b), Y + fy + 13 * math.sin(b), z), (X + fx + 15 * math.cos(b - 0.8), Y + fy + 15 * math.sin(b - 0.8) - 2, z)), 3.0, 2.0, "toe", 3.0, step=4.0)
    for i in range(26):                                                   # the nest
        b = 2.39996 * i
        r = 6.0 + 17.0 * ((i * 7) % 26) / 26.0
        c = at(72.0 + r * math.cos(b), 6.0 - 0.012 * (24.0 - r) ** 2 * 2.0 + 0.3 * r, 0.7 * r * math.sin(b))
        t = W.unit(at(math.cos(b + 1.3), 0.25 * math.sin(3.0 * i), math.sin(b + 1.3)))
        bar(f, c - t * 13.0, c + t * 13.0, 3.0, 3.0, "nest", 6.4)
    parent = ((46, 46), (54, 56), (68, 60), (78, 62), (74, 74), (72, 84), (66, 90), (56, 88), (50, 86), (56, 96), (66, 100), (78, 97), (84, 88), (88, 76), (94, 62), (92, 50), (78, 42), (60, 41))
    shape(f, parent, 2.0, -28.0, 1.0, "parent", 8.0, 4.0, holes=((66, 95, 3.6),))
    f.plate(at(68.0, 67.0, 5.0), NEAR, UP, (3.0, 3.4, 3.0), "parent's eye")
    for i in range(6):
        b = 0.75 + 0.27 * i
        bar(f, at(76.0 - 1.6 * i, 70.0), at(76.0 - 1.6 * i + 20 * math.cos(b), 70.0 + 20 * math.sin(b)), 2.4, 2.4, "parent's crest", 5.0)
    for j, y in enumerate((-90.0, -100.0)):                                # the water it dropped into
        for i in range(24):
            x = -92.0 + 8.0 * i
            f.plate(at(x, y + 3.0 * math.sin(0.09 * x + j)), NEAR, RIGHT, (3.4, 3.4, 7.4), "water")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TwoClawsToAWing": (two_claws_to_a_wing, "A hoatzin chick climbing back to its nest with the claws on its wings.", "Fall in the river, climb home, say nothing. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
