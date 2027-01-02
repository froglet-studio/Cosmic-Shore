#!/usr/bin/env python3
"""Four that drink through a straw: an elephant, a butterfly, a hummingbird and a mosquito."""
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




def strip(f, ox, y, part="ground", w=44.0):
    chain(f, ((ox - w, y - 1, 0), (ox, y + 1, 0), (ox + w, y - 1, 0)), 5.0, 5.0, part, 10.0, step=7.0)


def legs(f, ox, oy, xs, top, w, part="leg"):
    """Legs from the height top down to the ground, near ones in front and far ones behind."""
    for k, x in enumerate(xs):
        z = 7 if k % 2 else -7
        chain(f, ((ox + x, oy + top, z), (ox + x - 1, oy + 0.5 * top, z), (ox + x + 1, oy + 5, z)), w, 0.8 * w, part, 0.8 * w, step=5.2)


def beast(f, ox, oy, pts, part, eye=None, r=4.4, step=3.6, deep=1.0):
    """A whole outline filled in, with a hole for an eye and a lone tile in it."""
    shape(f, pts, ox, oy, 1.0, part, deep, step, holes=((eye[0], eye[1], r),) if eye else ())
    if eye:
        f.plate(at(ox + eye[0], oy + eye[1], 3), NEAR, UP, (3.3, 4.0, 3.3), "eye")

def no_need_for_a_cup():
    """Four that drink through a straw, two over two: an elephant's head side on with its trunk down in a pool; a butterfly with its tongue unrolled into a flower; a hummingbird hanging in the air, its needle of a bill in a long bell of a flower; and a mosquito standing on skin with its
    beak in and its belly full."""
    f = Figure()
    # elephant
    ox, oy = -62.0, 52.0
    H = [(-34, -24), (-36, 4), (-32, 24), (-18, 34), (-6, 31), (4, 37), (18, 33), (26, 22), (28, 8), (37, -4), (43, -18), (44, -37), (33, -37), (32, -20), (25, -11), (14, -15), (2, -18), (-14, -25)]
    E = [(-24, 20), (-14, 24), (-3, 20), (1, 9), (-1, -3), (-7, -13), (-17, -17), (-26, -8), (-28, 6), (-27, 14)]
    G = []
    for (x0, y0), (x1, y1) in zip(E, E[1:] + E[:1]):
        n = max(1, round(math.hypot(x1 - x0, y1 - y0) / 1.8))
        G += [(x0 + (x1 - x0) * q / n, y0 + (y1 - y0) * q / n, 1.7) for q in range(n)]
    shape(f, H, ox, oy, 1.0, "head of the elephant", 1.0, 3.4, holes=[(14, 13, 5.0)] + G)
    f.plate(at(ox + 14, oy + 13, 3), NEAR, UP, (2.8, 4.0, 2.8), "eye")
    chain(f, [(ox + x, oy + y, 5) for x, y in ((12, -16), (17, -25), (27, -28))], 4.0, 2.6, "tusk", 3.6, step=4.4)
    for i in range(12):
        f.plate(at(ox + 4 + 5.4 * i, oy - 33 + (1.2 if i % 2 else -1.2)), NEAR, RIGHT, (2.2, 6.0, 5.0), "water") if abs(i - 6.4) > 1.2 else None
    # butterfly
    ox, oy = 52.0, 56.0
    for dx, dy, r in ((-10, 16, 17), (-13, -8, 12)):
        P = [(dx + r * 1.0 * math.cos(TAU * i / 14), dy + r * math.sin(TAU * i / 14)) for i in range(14)]
        shape(f, P, ox - 6, oy, 1.0, "wing", 1.0, 3.8, holes=((dx, dy, 3.6),))
    chain(f, ((ox - 14, oy - 10, 5), (ox + 4, oy, 5), (ox + 12, oy + 4, 5)), 3.6, 5.0, "body of the butterfly", 5.0, step=4.0)
    orb(f, ox + 16, oy + 6, 4, 3.4, "head of the butterfly", 3.0)
    for a in (74, 48):
        a = math.radians(a)
        chain(f, ((ox + 17, oy + 9, 4), (ox + 17 + 17 * math.cos(a), oy + 9 + 17 * math.sin(a), 4)), 1.2, 1.2, "feeler", 2.0, step=4.4)
        f.plate(at(ox + 17 + 19 * math.cos(a), oy + 9 + 19 * math.sin(a), 4), NEAR, UP, (2.6, 2.6, 2.6), "knob of the feeler")
    chain(f, [(ox + x, oy + y, 4) for x, y in ((19, 4), (27, 4), (32, -2), (33, -12))], 1.6, 1.6, "tongue of the butterfly", 2.6, step=4.0)
    for i in range(7):
        a = math.radians(6 + 28 * i)
        d = RIGHT * math.cos(a) + UP * math.sin(a) * 0.55
        for r, w in ((8, 5.0), (14, 6.0)):
            f.plate(at(ox + 33, oy - 21) + W.unit(d) * r * (1 if abs(math.cos(a)) > 0.5 else 0.72), NEAR, W.unit(d), (w, 3.0, 5.6), "petal")
    chain(f, ((ox + 33, oy - 24, 0), (ox + 32, oy - 38, 0)), 3.0, 3.0, "stalk", 3.0, step=5.0)
    # hummingbird
    ox, oy = -68.0, -54.0
    B = [(27, 19), (23, 27), (15, 30), (7, 27), (3, 19), (-3, 10), (-10, -3), (-18, -17), (-30, -36), (-20, -35), (-15, -39), (-8, -24), (4, -14), (14, -3), (18, 7), (23, 13)]
    shape(f, B, ox, oy, 1.0, "body of the hummingbird", 1.0, 3.2, holes=((16, 20, 4.8),))
    f.plate(at(ox + 16, oy + 20, 3), NEAR, UP, (2.6, 4.0, 2.6), "eye")
    chain(f, ((ox + 28, oy + 21, 0), (ox + 56, oy + 22, 0)), 2.6, 1.6, "bill like a needle", 3.0, step=4.8)
    for k, a in enumerate((108, 120, 132, 144, 156)):
        a = math.radians(a); d = RIGHT * math.cos(a) + UP * math.sin(a)
        for j in range(5):
            f.plate(at(ox + 1, oy + 8, 5) + d * (3 + 7.0 * j) * (1 - 0.06 * k), NEAR, d, (3.0 + 1.3 * j, 2.4, 6.6), "wing of the hummingbird")
    T = [(74, 27), (60, 24.5), (48, 28), (42, 34)]
    U = [(74, 17), (60, 17.5), (48, 14), (42, 8)]
    for Q in (T, U):
        chain(f, [(ox + x, oy + y, 0) for x, y in Q], 3.6, 3.6, "bell of the flower", 7.0, step=4.4)
    chain(f, ((ox + 75, oy + 22, 0), (ox + 82, oy + 14, 0), (ox + 83, oy - 6, 0)), 3.4, 3.4, "flower stalk", 3.4, step=4.8)
    # mosquito
    ox, oy = 62.0, -52.0
    strip(f, ox, oy - 28, "skin", 74.0)
    BL = [(-2, 6), (-12, 9), (-26, 4), (-34, -6), (-30, -14), (-18, -12), (-6, -2)]
    shape(f, BL, ox, oy, 1.0, "full belly", 1.0, 3.2)
    orb(f, ox + 5, oy + 7, 0, 6.0, "chest of the mosquito", 4.0)
    orb(f, ox + 14, oy + 1, 0, 3.6, "head of the mosquito", 3.0)
    chain(f, ((ox + 17, oy - 3, 0), (ox + 24, oy - 24, 0)), 1.6, 1.4, "beak in the skin", 2.6, step=4.4)
    for x0, xk, yk, x1 in ((2, -14, 28, -32), (5, 0, 26, -10), (9, 26, 24, 36)):
        chain(f, ((ox + x0, oy + 6, 4), (ox + xk, oy + yk, 6), (ox + x1, oy - 23, 4)), 1.5, 1.2, "leg of the mosquito", 2.4, step=5.0)
    for j in range(6):
        f.plate(at(ox - 1 - 5.6 * j, oy + 13 + 1.6 * j, 3), NEAR, W.unit(-RIGHT + UP * 0.28), (4.6 - 0.5 * abs(j - 2), 1.8, 5.2), "wing of the mosquito")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NoNeedForACup": (no_need_for_a_cup, "Four that drink through a straw: an elephant, a butterfly, a hummingbird and a mosquito.", "Three of them say thank you. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
