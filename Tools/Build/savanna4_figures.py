#!/usr/bin/env python3
"""Four from the savanna: an elephant, a giraffe, a rhinoceros and a lion."""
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


def everybody_sees_everybody(seed=0):
    """Four animals of the savanna side on, all facing right, two over two on strips of dry grass: an elephant; a giraffe with its
    long neck; a rhinoceros with two horns; and a lion with a great mane and a tufted tail."""
    f = Figure()
    # elephant
    ox, oy = -58.0, 20.0
    strip(f, ox, oy, "dry grass")
    legs(f, ox, oy, (-28, -18, 4, 13), 26, 10.0)
    beast(f, ox, oy, ((-36, 26), (-38, 46), (-30, 62), (-10, 68), (8, 64), (18, 70), (30, 68), (37, 56), (36, 44), (28, 36), (18, 28), (4, 26), (-14, 24)), "great body and round brow", (30, 56), 4.8, 3.9)
    rim(f, [(ox + 9 + x, oy + 50 + y) for x, y in ((-11, 13), (2, 17), (10, 9), (9, -7), (1, -19), (-8, -14), (-13, 0))], "edge of the big ear", w=5.0, thick=5.0, z=12.0, step=5.0)
    chain(f, ((ox + 35, oy + 48, 0), (ox + 42, oy + 34, 0), (ox + 42, oy + 18, 0), (ox + 49, oy + 11, 0)), 9.0, 5.0, "trunk", 7.0, step=5.0)
    chain(f, ((ox + 31, oy + 40, 7), (ox + 40, oy + 33, 9), (ox + 50, oy + 34, 9)), 4.4, 2.4, "tusk", 4.0, step=4.6)
    chain(f, ((ox - 38, oy + 48, 0), (ox - 43, oy + 34, 0), (ox - 42, oy + 24, 0)), 3.0, 3.0, "tail", 2.8, step=5.0)
    # giraffe
    ox, oy = 48.0, 8.0
    strip(f, ox, oy, "dry grass")
    legs(f, ox, oy, (-22, -16, 5, 11), 40, 4.8)
    beast(f, ox, oy, ((-28, 40), (-28, 50), (-18, 57), (0, 63), (10, 74), (17, 96), (20, 108), (27, 112), (36, 107), (42, 101), (39, 96), (30, 97), (27, 86), (20, 62), (16, 46), (8, 40), (-10, 38)), "sloping back and very long neck", (28, 104), 4.0, 3.4)
    for x in (21, 26):
        chain(f, ((ox + x, oy + 111, 3), (ox + x - 1, oy + 119, 3)), 2.6, 3.4, "knobbed horn", 2.8, step=4.4)
    chain(f, ((ox + 19, oy + 107, 4), (ox + 11, oy + 109, 5)), 4.4, 2.4, "ear", 2.8, step=4.4)
    chain(f, ((ox - 28, oy + 50, 0), (ox - 34, oy + 36, 0), (ox - 34, oy + 24, 0)), 2.6, 4.0, "tail", 2.6, step=5.0)
    # rhinoceros
    ox, oy = -58.0, -78.0
    strip(f, ox, oy, "dry grass")
    legs(f, ox, oy, (-28, -19, 2, 11), 20, 8.4)
    beast(f, ox, oy, ((-36, 20), (-38, 36), (-28, 48), (-8, 50), (4, 54), (16, 48), (26, 42), (40, 34), (42, 25), (34, 20), (20, 22), (8, 17), (-16, 16)), "heavy body and low head", (25, 34), 4.6, 3.8)
    shape(f, ((33, 37), (41, 32), (44, 40), (47, 62), (38, 50)), ox, oy, 1.0, "front horn", 1.0, 3.0)
    chain(f, ((ox + 29, oy + 41, 0), (ox + 32, oy + 51, 0)), 6.4, 2.8, "second horn", 4.4, step=4.4)
    chain(f, ((ox + 13, oy + 50, 3), (ox + 13, oy + 60, 3)), 5.0, 3.0, "ear", 3.0, step=4.4)
    # lion
    ox, oy = 54.0, -96.0
    strip(f, ox, oy, "dry grass")
    legs(f, ox, oy, (-28, -21, 5, 12), 24, 6.0)
    beast(f, ox, oy, ((-34, 26), (-34, 40), (-24, 46), (0, 45), (14, 46), (15, 30), (4, 23), (-16, 26)), "long lean body")
    for i in range(18):
        a = TAU * i / 18
        chain(f, ((ox + 24 + 13 * math.cos(a), oy + 47 + 13 * math.sin(a), 6), (ox + 24 + 24 * math.cos(a), oy + 47 + 25 * math.sin(a), 4)), 5.4, 4.0, "mane", 4.0, step=4.8)
    beast(f, ox + 24, oy + 47, ((-10, -8), (-11, 4), (-5, 11), (5, 11), (12, 4), (22, 0), (23, -7), (14, -11), (2, -12)), "face in the mane", (6, 3), 4.0, 3.1, 9.0)
    chain(f, ((ox - 34, oy + 38, 0), (ox - 44, oy + 28, 0), (ox - 44, oy + 14, 0), (ox - 50, oy + 10, 0)), 3.0, 2.8, "tail", 2.8, step=5.0)
    orb(f, ox - 52, oy + 9, 0, 4.6, "tuft of the tail", 3.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "EverybodySeesEverybody": (everybody_sees_everybody, "Four from the savanna: an elephant, a giraffe, a rhinoceros and a lion.", "It is very flat there, and everyone is polite until evening. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
