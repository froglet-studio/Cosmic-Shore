#!/usr/bin/env python3
"""Four animals that glow: a firefly, an anglerfish, a glow-worm on a stem and a deep-sea squid."""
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




def brings_its_own_light(seed=0):
    """Four animals that make light, two above two: a firefly with its tail lit; an anglerfish and its lamp on a rod; a
    glow-worm on a grass stem, shining upward; and a deep-sea squid with lamps at the tips of its arms. The light is drawn
    as short beams all round the lamp."""
    f = Figure()

    def glow(x, y, r0, r1, n=10, z=0.0, a0=0.0, a1=TAU):
        for k in range(n):
            a = a0 + (a1 - a0) * (k + (0.5 if a1 - a0 < 6 else 0.0)) / n
            bar(f, at(x + r0 * math.cos(a), y + r0 * math.sin(a), z), at(x + r1 * math.cos(a), y + r1 * math.sin(a), z), 2.0, 2.2, "beam", 5.0)
    # firefly
    ox, oy = -58.0, 46.0
    shape(f, ((4, -8), (2, 6), (16, 12), (30, 10), (36, 0), (28, -9)), ox, oy, 1.0, "firefly", 8.0, 3.2)
    shape(f, ((0, -6), (0, 6), (8, 8), (15, 2), (13, -6)), ox + 37, oy - 1, 1.0, "head", 8.0, 2.7, holes=((7, 1, 2.1),))
    shape(f, ((2, -8), (2, 6), (-10, 5), (-22, 0), (-24, -6), (-14, -11)), ox, oy, 1.0, "lit tail", 11.0, 2.9)
    for k, d in enumerate((1.35, 1.75)):
        chain(f, ((ox + 22, oy + 11, 3), (ox + 22 + 24 * math.cos(d), oy + 11 + 24 * math.sin(d), 5), (ox + 18 + 46 * math.cos(d + 0.25), oy + 10 + 46 * math.sin(d + 0.25), 6)), 4.0, 7.0, "wing", 3.0, step=5.0)
    for x in (10, 20, 30):
        chain(f, ((ox + x, oy - 10, 0), (ox + x - 4, oy - 20, 0), (ox + x - 1, oy - 27, 0)), 2.0, 1.8, "leg", 2.4, step=4.8)
    chain(f, ((ox + 48, oy + 5, 0), (ox + 56, oy + 14, 0), (ox + 64, oy + 15, 0)), 1.8, 1.6, "feeler", 2.2, step=4.8)
    glow(ox - 11, oy - 3, 17, 27, 9, 0.0, 1.9, 5.5)
    # anglerfish
    ox, oy = 58.0, 38.0
    shape(f, ((-30, 12), (-14, 26), (10, 28), (30, 14), (38, 0), (30, -16), (8, -28), (-16, -26), (-34, -14), (-26, -10), (-8, -8), (-2, 0), (-10, 6)), ox, oy, 1.0, "anglerfish", 12.0, 3.8, holes=((-9, 17, 2.8),))
    for k in range(5):
        bar(f, at(ox - 27 + 5 * k, oy + 10 - 0.9 * k, 3), at(ox - 27 + 5 * k, oy + 2 - 0.4 * k, 3), 1.9, 2.4, "tooth", 5.0)
        bar(f, at(ox - 30 + 5 * k, oy - 11 + 0.4 * k, 3), at(ox - 30 + 5 * k, oy - 3 + 0.3 * k, 3), 1.9, 2.4, "tooth", 5.0)
    for d in (0.5, 0.0, -0.5):
        bar(f, at(ox + 39, oy), at(ox + 39 + 17 * math.cos(d), oy + 17 * math.sin(d)), 5.0, 3.4, "tail", 5.0)
    chain(f, ((ox - 4, oy + 29, 0), (ox - 12, oy + 44, 0), (ox - 30, oy + 46, 0), (ox - 40, oy + 34, 0)), 2.8, 2.2, "rod", 3.0, step=5.0)
    orb(f, ox - 42, oy + 27, 0.0, 5.0, "lamp")
    glow(ox - 42, oy + 27, 9, 16, 9)
    # glow-worm
    ox, oy = -54.0, -64.0
    chain(f, ((ox - 14, oy - 44, 0), (ox - 6, oy, 0), (ox + 6, oy + 28, 0), (ox + 30, oy + 40, 0)), 4.6, 3.0, "grass stem", 4.0, step=6.0)
    pts = [(ox - 14 + 1.9 * i, oy - 26 + 6.0 * i) for i in range(8)]
    for i, (x, y) in enumerate(pts):
        w = 5.0 + 9.0 * math.sin(math.pi * (i + 1.4) / 9.5)
        f.plate(at(x, y, 7), NEAR, at(0.3, 0.95), (w, 8.0, 5.2), "glow-worm")
    for i in (1, 2, 3):
        for s in (-1.0, 1.0):
            bar(f, at(pts[i][0] + s * 6, pts[i][1], 6), at(pts[i][0] + s * 14, pts[i][1] - 4, 4), 1.8, 2.0, "leg", 4.8)
    x, y = pts[-1]
    glow(x + 1, y + 1, 10, 18, 9, 9.0, -0.9, 3.7)
    # squid
    ox, oy = 56.0, -60.0
    shape(f, ((-9, 2), (-10, 18), (-5, 36), (0, 44), (5, 36), (10, 18), (9, 2)), ox, oy, 1.0, "squid", 9.0, 3.4)
    for s in (-1.0, 1.0):
        shape(f, ((5, 38), (20, 30), (18, 18), (8, 20)), ox, oy, 1.0, "fin", 4.0, 3.0, flip=s)
    shape(f, ((-9, 0), (9, 0), (8, -12), (-8, -12)), ox, oy, 1.0, "head", 9.0, 2.8, holes=((-4.6, -6, 2.1), (4.6, -6, 2.1)))
    for i, x in enumerate((-30, -18, -6, 6, 18, 30)):
        chain(f, ((ox + 0.25 * x, oy - 14, 0), (ox + 0.8 * x, oy - 24, 1), (ox + x, oy - 38 + 0.14 * abs(x), 2)), 3.2, 2.4, "arm", 3.4, step=4.8)
        if i in (0, 2, 3, 5):
            yy = oy - 42 + 0.14 * abs(x)
            f.plate(at(ox + 1.03 * x, yy, 2), NEAR, UP, (5.0, 5.0, 5.0), "lamp")
            glow(ox + 1.03 * x, yy, 5, 10, 5, 2.0, math.pi + 0.1, TAU - 0.1)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BringsItsOwnLight": (brings_its_own_light, "Four animals that glow: a firefly, an anglerfish, a glow-worm on a stem and a deep-sea squid.", "One says come here to a friend, one to its dinner. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
