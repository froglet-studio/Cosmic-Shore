#!/usr/bin/env python3
"""Four things made of the same stuff as our nails: a rhino's horn, a feather, a hoof and a cat's claw."""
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

def keep_them_trimmed():
    """Four things made of the same stuff as our nails, two over two: a rhinoceros's head side on with its two horns; a flight feather with its quill; a horse's foot from in front, the hoof below the hair; and a cat's toe with its hooked claw out."""
    f = Figure()
    # rhino
    ox, oy = -54.0, 46.0
    H = [(-44, 26), (-30, 30), (-22, 28), (-12, 18), (4, 10), (14, 8), (26, 6), (36, 2), (40, -8), (38, -20), (28, -24), (12, -22), (-6, -22), (-20, -28), (-38, -32), (-46, -10)]
    shape(f, H, ox, oy, 1.0, "head of the rhinoceros", 1.0, 3.6, holes=((-3, 3, 4.4), (33, -8, 2.4)))
    f.plate(at(ox - 3, oy + 3, 3), NEAR, UP, (2.6, 4.0, 2.6), "eye")
    shape(f, [(18, 11), (39, 5), (42, 18), (50, 44), (34, 32), (24, 22)], ox, oy, 1.0, "front horn", 5.0, 3.2)
    shape(f, [(-1, 14), (14, 11), (17, 21), (20, 32), (8, 25)], ox, oy, 1.0, "back horn", 5.0, 3.0)
    for x in (-36, -24):
        rim(f, [(ox + x - 4, oy + 30), (ox + x - 5, oy + 40), (ox + x + 1, oy + 47), (ox + x + 5, oy + 39), (ox + x + 4, oy + 30)], "ear", 2.8, 4.0, step=4.4)
    # feather
    ox, oy = 52.0, 46.0
    a = math.radians(62); d = RIGHT * math.cos(a) + UP * math.sin(a); n = np.cross(d, NEAR)
    c = at(ox, oy)
    for i in range(19):
        s = -52 + 5.6 * i
        f.plate(c + d * s, NEAR, d, (3.4 - 0.12 * i, 5.0, 5.4), "quill")
    for i in range(15):
        s = -26 + 5.2 * i
        q = i / 14
        for sg, w in ((1, 11.0), (-1, 21.0)):
            w = w * min(1, 0.45 + q * 2.2) * (1 - max(0, q - 0.7) / 0.3 * 0.72)
            if i in (6,) and sg < 0:
                continue
            f.plate(c + d * (s + 3) + n * sg * (w / 2 + 2.0), NEAR, W.unit(n * sg + d * 0.55), (4.3, 2.4, w * 1.1), "vane")
    # hoof
    ox, oy = -52.0, -52.0
    shape(f, [(-14, 40), (-13, 16), (-19, 5), (-17, -4), (17, -4), (19, 5), (13, 16), (14, 40)], ox, oy, 1.0, "horse's foot", 1.0, 3.6)
    for i in range(9):
        f.plate(at(ox - 18 + 4.5 * i, oy - 7 - 1.6 * (i % 2), 5), NEAR, W.unit(UP + RIGHT * 0.06 * (4 - i)), (2.6, 3.0, 8.0), "hair over the hoof")
    shape(f, [(-21, -13), (-30, -38), (30, -38), (21, -13)], ox, oy, 1.0, "hoof", 5.0, 4.2)
    strip(f, ox + 2, oy - 43, "ground", 74.0)
    # cat's toe
    ox, oy = 50.0, -52.0
    P = [(-46, 32), (-20, 33), (2, 29), (18, 20), (24, 8), (20, -3), (8, -9), (-6, -13), (-20, -11), (-30, -2), (-46, 0)]
    rim(f, [(ox + x, oy + y) for x, y in P], "skin of the toe", 4.0, 7.0, step=5.0, closed=False)
    shape(f, [(-16, -14), (-2, -14), (3, -21), (-3, -29), (-16, -29), (-22, -21)], ox - 8, oy + 1, 1.0, "pad", 5.0, 3.6)
    CL = [(10, 13), (22, 15), (34, 10), (43, -2), (45, -18), (38, -7), (28, -1), (15, -1)]
    shape(f, CL, ox, oy, 1.0, "claw", 5.0, 3.2)
    for x0, x1 in ((-42, -20), (-16, 6)):
        rim(f, [(ox + x0, oy + 20), (ox + x1, oy + 19), (ox + x1, oy + 9), (ox + x0, oy + 10)], "toe bone", 2.4, 4.0, step=4.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "KeepThemTrimmed": (keep_them_trimmed, "Four things made of the same stuff as our nails: a rhino's horn, a feather, a hoof and a cat's claw.", "Only one of the four will let you file it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
