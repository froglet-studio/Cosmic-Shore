#!/usr/bin/env python3
"""A boxer crab with a stinging anemone held up in each claw."""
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


def puts_up_its_flowers(seed=0):
    """A boxer crab from in front: a small six-sided shell with two eyes on short stalks, four walking legs on each
    side bent at the knee, and its two thin claws held up and out like a boxer's fists, each gripping a sea anemone
    by the stalk, a little column with a wheel of tentacles waving on top."""
    f = Figure()
    shell = ((-26, 14), (-34, 2), (-30, -12), (-16, -22), (0, -24), (16, -22), (30, -12), (34, 2), (26, 14), (12, 20), (0, 18), (-12, 20))
    shape(f, shell, 0.0, 34.0, 1.0, "shell", 12.0, 4.0, holes=((-10, -10, 0.1),))
    for g in (-1.0, 1.0):
        chain(f, ((11 * g, 54, 6), (13 * g, 64, 8)), 3.6, 3.6, "eye stalk", 3.6, step=4.4)
        orb(f, 13.0 * g, 70.0, 8.0, 4.6, "eye", 2.6)
        for i in range(3):
            f.plate(at((3.0 + 5.0 * i) * g, 16.0, 9.0), NEAR, UP, (3.6, 4.0, 8.0), "mouth")
        # the arm, up and out, and the little claw
        chain(f, ((30 * g, 40, 8), (52 * g, 30, 14), (62 * g, 44, 16), (59 * g, 58, 16)), 7.0, 6.0, "arm", 6.0, step=5.0)
        for h in (-1.0, 1.0):
            chain(f, ((59 * g, 58, 16), ((59 + 8 * h) * g, 66, 16), ((59 + 5 * h) * g, 76, 16)), 4.0, 3.0, "claw", 4.0, step=4.4)
        # the anemone: a column and a wheel of tentacles
        for j in range(3):
            r = 5.6 + 1.6 * j
            for i in range(6):
                a = TAU * (i + 0.5 * (j % 2)) / 6
                o = at(math.cos(a), 0.0, math.sin(a))
                f.plate(at(59.0 * g, 72.0 + 6.4 * j, 16.0) + o * r, o, UP, (TAU * r / 6 * 0.86, 2.6, 5.8), "anemone")
        for i in range(18):
            a = TAU * i / 18
            e = (0.95, 0.45)[i % 2]
            c = at(59.0 * g, 90.0, 16.0) + 8.0 * at(math.cos(a), 0.0, math.sin(a))
            d = W.unit(at(math.cos(a) * math.sin(e), math.cos(e), math.sin(a) * math.sin(e)))
            m = c + 13.0 * d
            bar(f, c, m, 3.4, 3.0, "tentacle", 6.4)
            bar(f, m, m + 9.0 * W.unit(d + 0.5 * at(math.cos(a), -0.2, math.sin(a))), 2.8, 2.6, "tentacle", 6.4)
        for i in range(4):                                                # the walking legs
            z = 6.0 - 7.0 * i
            x0, y0 = 30.0 - 3.0 * i, 24.0 - 3.0 * i
            kx, ky = 62.0 - 11.0 * i, 14.0 - 10.0 * i
            ex, ey = 76.0 - 17.0 * i, -34.0
            chain(f, ((x0 * g, y0, z), (kx * g, ky + 8.0, z * 1.4)), 7.0, 6.0, "leg", 5.0, step=5.4)
            chain(f, ((kx * g, ky + 8.0, z * 1.4), ((kx + 6.0) * g, ky - 10.0, z * 1.5), (ex * g, ey, z * 1.6)), 5.4, 2.4, "leg", 4.4, step=5.4)
    for m in range(24):
        f.plate(at(-87.0 + 7.6 * m, -40.0 + 1.6 * math.sin(1.7 * m)), UP, RIGHT, (64.0, 5.0, 7.0), "sand")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "PutsUpItsFlowers": (puts_up_its_flowers, "A boxer crab with a stinging anemone held up in each claw.", "Small, and it has a bunch of flowers that hurts. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
