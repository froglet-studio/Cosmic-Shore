#!/usr/bin/env python3
"""An oak gall cut open, with the wasp grub inside it."""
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


OAK = ((0, -46), (5, -34), (18, -34), (24, -26), (17, -18), (12, -15), (26, -12), (33, -2), (24, 7), (14, 8), (25, 14), (28, 25), (18, 31), (11, 29), (14, 40), (6, 49),
       (-6, 49), (-14, 40), (-11, 29), (-18, 31), (-28, 25), (-25, 14), (-14, 8), (-24, 7), (-33, -2), (-26, -12), (-12, -15), (-17, -18), (-24, -26), (-18, -34), (-5, -34))


def round_room(seed=0):
    """An oak gall cut in half on its twig: two lobed oak leaves above, under them a ball with a thick wall of rays, and in
    the small round room at its middle a fat grub curled up. Beside it a whole one with a hole in it and the wasp that left."""
    f = Figure()
    chain(f, ((-86, 72), (-50, 66), (-12, 62), (30, 66), (62, 58), (86, 62)), 10.0, 6.0, "twig", 8.0)
    def leaf(cx, cy, k, turn):
        c, s = math.cos(turn), math.sin(turn)
        pts = [(c * x - s * y, s * x + c * y) for x, y in OAK]
        shape(f, pts, cx, cy, k, "oak leaf", 2.0, 5.0)
        def p(x, y, z=6.0):
            return (cx + k * (c * x - s * y), cy + k * (s * x + c * y), z)
        chain(f, (p(0, -54), p(0, 0), p(0, 42)), 4.4, 2.4, "midrib", 3.0)
        for y, x in ((-26, 17), (-4, 24), (20, 19)):
            for g in (-1, 1):
                chain(f, (p(0, y - 7), p(g * x, y + 1)), 2.4, 1.8, "vein", 2.2, step=5.0)
    leaf(-52.0, 112.0, 1.12, 0.45)
    leaf(34.0, 114.0, 1.12, -0.3)
    # the cut gall round the crystal
    C = 0.0, -4.0
    chain(f, ((-6, 62), (-3, 54), (0, 48)), 9.0, 9.0, "stalk", 7.0, step=5.0)
    for ring, (r, w) in enumerate(((52.0, 5.6),)):
        n = 44
        for k in range(n):
            a = TAU * k / n
            o = RIGHT * math.cos(a) + UP * math.sin(a)
            for z in (1.0, -7.0):
                f.plate(at(*C, z) + o * r, o, W.unit(np.cross(o, NEAR)), (8.0, 4.0, TAU * r / n * 0.94), "rind")
    n = 30
    for k in range(n):                                                    # the wall: long rays, dark between
        a = TAU * (k + 0.5) / n
        o = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(*C, 0.0) + o * 43.0, NEAR, o, (4.4, 7.0, 13.0), "wall")
    n = 36
    for k in range(n):
        a = TAU * k / n
        o = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(*C, 1.0) + o * 34.4, o, W.unit(np.cross(o, NEAR)), (9.0, 2.6, TAU * 34.4 / n * 0.94), "room")
    for lat in (-0.5, -0.95, -1.3):                                      # the ball behind the cut
        r, m = 52.0 * math.cos(lat), max(8, round(34 * math.cos(lat)))
        for k in range(m):
            a = TAU * k / m
            o = (RIGHT * math.cos(a) + UP * math.sin(a)) * math.cos(lat) + NEAR * math.sin(lat)
            f.plate(at(*C, 0.0) + o * 52.0, o, W.unit(np.cross(o, NEAR)), (15.0, 3.4, TAU * r / m * 0.94), "ball")
    # the grub, curled round the crystal in its room, its head almost at its tail
    n = 15
    for k in range(n):
        q = (k + 0.5) / n
        a = math.radians(-50.0 - 285.0 * q)
        o = RIGHT * math.cos(a) + UP * math.sin(a)
        w = 13.0 * (0.42 + 0.58 * math.sin(math.pi * (0.1 + 0.62 * q)))
        for g in (-1.0, 0.0, 1.0):
            f.plate(at(*C, 5.0 + 3.0 * (1 - abs(g))) + o * (22.5 + g * w / 3.0), W.unit(NEAR + o * (0.7 * g)), W.unit(np.cross(o, NEAR)), (w / 3.0 - 0.1, 8.0, 5.4 + 0.5 * g), "grub")
    e = math.radians(-34.0)
    orb(f, C[0] + 23.0 * math.cos(e), C[1] + 23.0 * math.sin(e), 6.0, 6.4, "grub head", 2.4)
    # a whole one, with the hole its owner left by
    orb(f, 66.0, 4.0, 0.0, 19.0, "small gall", 3.0)
    chain(f, ((68, 58), (67, 40), (66, 24)), 5.0, 5.0, "stalk", 5.0)
    for k in range(12):
        a = TAU * k / 12
        o = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(64.0, 0.0, 19.5) + o * 6.4, NEAR, W.unit(np.cross(o, NEAR)), (2.8, 3.0, 3.3), "way out")
    # the wasp: small round head, humped back, a waist, a big shiny tail, two pairs of wings up
    wx, wy = 58.0, -44.0
    shape(f, ((-26, 2), (-24, 9), (-17, 11), (-12, 7), (-8, 11), (0, 15), (8, 11), (10, 3), (14, 4), (20, 12), (31, 12), (39, 3), (38, -9), (27, -14), (16, -8), (11, -3), (4, -6), (-6, -6), (-13, -1), (-20, -4)),
          wx, wy, 0.86, "wasp", 5.0, 3.6, holes=((-20, 4, 3.4),))
    for z, tip in ((6.0, 1.0), (-6.0, 0.9)):
        w = [(0, 12), (12, 30), (32, 42), (44, 38), (40, 28), (22, 17)]
        P = [(wx + 0.86 * tip * a, wy + 0.86 * tip * b) for a, b in w]
        for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
            chain(f, ((x0, y0, z), (x1, y1, z)), 2.2, 2.2, "wing", 2.0, step=5.0)
        chain(f, ((wx, wy + 10, z), (wx + 32 * tip, wy + 30 * tip, z)), 1.8, 1.6, "wing", 1.8, step=5.0)
    for x, x2 in ((-6, -15), (1, 1), (6, 18)):
        for z in (4.0, -4.0):
            chain(f, ((wx + x, wy - 4, z), (wx + 0.6 * (x + x2), wy - 12, 2 * z), (wx + x2 + (2 if z < 0 else 0), wy - 26, 2 * z)), 2.4, 1.8, "leg", 2.4, step=4.4)
    for z in (3.0, -3.0):
        chain(f, ((wx - 21, wy + 8, z), (wx - 28, wy + 19, z), (wx - 40, wy + 20, 2 * z)), 2.0, 1.8, "feeler", 2.0, step=4.4)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "RoundRoom": (round_room, "An oak gall cut open, with the wasp grub inside it.", "A wasp too small to notice asks the oak for a house, and the oak builds it, walls and larder and all. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
