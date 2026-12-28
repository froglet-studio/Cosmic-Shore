#!/usr/bin/env python3
"""Young fish living among the threads of a jellyfish."""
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


def under_the_umbrella(seed=0):
    """Young fish living under a jellyfish: a wide bell of meridian strips, a scalloped edge, four frilled arms in the
    middle and a curtain of long thin threads round them, open in front, and there four small fish, all heading one way."""
    f = Figure()
    top = 34.0
    for j in range(7):                                                     # the bell
        e = math.radians(6.0 + 13.0 * j)
        r, y = 56.0 * math.cos(e), top + 44.0 * math.sin(e)
        n = max(6, int(round(TAU * r / 11.0)))
        for i in range(n):
            a = TAU * (i + 0.5 * (j % 2)) / n
            o = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.8
            nrm = W.unit(o * math.cos(e) + UP * math.sin(e) * 1.2)
            f.plate(UP * y + o * r, nrm, W.unit(np.cross(nrm, np.cross(UP + 0.001 * RIGHT, nrm))), (9.6, 4.0, 11.0), "bell")
    for i in range(24):                                                    # the lappets
        a = TAU * i / 24
        o = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.8
        f.plate(UP * (top - 5.0) + o * 57.0, W.unit(o), UP, (11.0, 4.0, 8.0 + 4.0 * (i % 2)), "lappet")
    for i in range(18):                                                    # threads
        a = TAU * (i + 0.5) / 18
        x, z = 50.0 * math.cos(a), 40.0 * math.sin(a)
        if z > 24.0:                                                      # an opening in the curtain, to see who is in
            continue
        l = 96.0 + 14.0 * math.sin(2.3 * i)
        chain(f, [(x + 5.0 * math.sin(0.06 * d + i), top - 12.0 - d, z) for d in np.arange(0.0, l, 11.0)], 2.2, 1.6, "thread", 2.2, step=5.6)
    for i in range(4):                                                     # the arms, frilled
        a = TAU * (i + 0.5) / 4
        x, z = 12.0 * math.cos(a), 12.0 * math.sin(a)
        for m in range(13):
            y = top - 4.0 - 6.2 * m
            w = 12.0 * (1.0 - 0.055 * m)
            f.plate(at(x * (1 + 0.05 * m) + 3.0 * math.sin(1.4 * m + i), y, z), W.unit(NEAR + 0.6 * math.sin(1.9 * m) * RIGHT), UP, (w, 3.0, 5.6), "arm")
    fish = ((-20, 0), (-13, 7), (-2, 9), (9, 4), (14, 3), (23, 11), (20, 0), (23, -11), (14, -3), (9, -4), (-2, -9), (-13, -7))
    for x, y, z in ((-26, -14, 40), (30, -22, 38), (-22, -46, 40), (26, -56, 38)):
        put = f.plate
        f.plate = lambda p, n, a, s, part, z=z: put(p + NEAR * z, n, a, s, part)
        shape(f, fish, x, y, 1.0, "young fish", 2.4, 3.0, holes=((-12.5, 1.6, 2.2),))
        f.plate = put
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "UnderTheUmbrella": (under_the_umbrella, "Young fish living among the threads of a jellyfish.", "Nothing that wants to eat them wants to come in and get them. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
