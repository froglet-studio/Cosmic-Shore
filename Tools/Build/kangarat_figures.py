#!/usr/bin/env python3
"""A kangaroo rat kicking a rattlesnake in the face in mid air."""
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


def one_good_kick():
    """A kangaroo rat getting away from a rattlesnake: at the right the snake, a thick coil lying on the sand with its rattle standing up behind and its neck shot out in an S, mouth wide open with two fangs; at the left, high in the air, the small round rat with a big eye and tiny front paws, its long hind legs flung out straight with both big feet planted on the snake's snout, and its long tail with a brush at the end curving up behind."""
    f = Figure()
    # the rat, leaping up and to the left, seen from the side, looking left
    shape(f, ((-84, 58), (-76, 68), (-66, 73), (-62, 82), (-54, 82), (-51, 72), (-40, 68), (-26, 56), (-18, 40), (-22, 26), (-36, 20), (-52, 26), (-62, 38), (-74, 46), (-84, 50)), 0.0, 0.0, 1.0, "rat", 18.0, 4.2, holes=((-68.0, 62.0, 4.0),))
    for z in (-5.0, 5.0):
        chain(f, ((-60.0, 36.0, z), (-68.0, 30.0, z), (-74.0, 34.0, z)), 3.6, 2.6, "paw", 3.4, step=4.0)
        chain(f, ((-30.0, 24.0, z), (-12.0, 21.0, z), (10.0, 17.0 + 0.4 * z, z)), 10.0, 5.0, "thigh", 6.0, step=5.6)
        chain(f, ((14.0, 27.0 + 0.8 * z, z), (22.0, 5.0 + 0.8 * z, z)), 5.6, 5.0, "foot", 5.0, step=6.0)
    chain(f, ((-20.0, 46.0), (0.0, 58.0), (12.0, 78.0), (6.0, 98.0)), 3.6, 3.4, "tail", 3.4, step=5.4)
    for m, w in enumerate((8.0, 11.0, 9.0, 5.0)):
        f.plate(at(4.0 - 3.6 * m, 101.0 + 4.0 * m), NEAR, W.unit(at(-0.7, 0.8)), (w, 6.0, 5.0), "tail brush")
    # the snake: neck in an S, then three coils side on
    chain(f, ((62.0, 9.0), (74.0, 10.0), (82.0, -2.0), (76.0, -17.0), (58.0, -25.0)), 14.0, 16.0, "snake", 13.0, step=6.0)
    up = ((17, 14), (22, 21), (32, 23), (42, 17), (42, 7), (30, 9), (20, 10))
    lo = ((22, -14), (30, -4), (42, 4), (42, -4), (34, -12), (26, -18))
    shape(f, up, 5.0, -3.0, 1.35, "snake head", 13.0, 3.8, holes=((32.0, 17.0, 2.4),))
    shape(f, lo, 5.0, -3.0, 1.35, "snake jaw", 11.0, 3.8)
    for z in (-3.0, 3.0):
        f.plate(at(35.0, 5.0, z), NEAR, UP, (2.8, 2.6, 9.0), "fang")
    for j, (rx, y) in enumerate(((26.0, -34.0), (36.0, -50.0), (44.0, -66.0))):
        for m in range(26 + 4 * j):
            a = TAU * (m + 0.5) / (26 + 4 * j)
            o = RIGHT * (rx * math.cos(a)) + NEAR * (0.55 * rx * math.sin(a))
            t = W.unit(RIGHT * (-rx * math.sin(a)) + NEAR * (0.55 * rx * math.cos(a)))
            big = 13.5 if (m // 2) % 2 else 10.0                         # diamonds: broad and narrow by turns
            f.plate(at(46.0, y) + o, W.unit(o), t, (big, 9.0, 0.92 * TAU * rx * 0.79 / (26 + 4 * j)), "coil")
    for m in range(6):
        f.plate(at(88.0 + 1.6 * m, -44.0 + 5.4 * m), NEAR, W.unit(at(0.3, 1.0)), (9.0 - 0.8 * m, 7.0, 4.8), "rattle")
    chain(f, ((80.0, -62.0), (87.0, -48.0)), 7.0, 6.0, "tail end", 7.0, step=5.0)
    # sand
    for m in range(18):
        x = -96.0 + 192.0 * (m + 0.5) / 18
        f.plate(at(x, -80.0 + 2.6 * math.sin(0.11 * x)), UP, RIGHT, (34.0, 6.0, 10.0), "sand")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneGoodKick": (one_good_kick, "A kangaroo rat kicking a rattlesnake in the face in mid air.", "It heard the strike coming, and it answered the door with both feet. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
