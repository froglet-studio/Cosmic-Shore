#!/usr/bin/env python3
"""Four of the garden: a snail, a robin singing, a ladybird on its leaf and an earthworm half out of its hole."""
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

def one_of_them_is_dinner():
    """Four of the garden, two over two: a snail on the ground with its eyes out; a robin on the handle-shaped twig of a bush, singing; a ladybird from above on a
    leaf; and an earthworm half out of its hole."""
    f = Figure()
    # snail
    ox, oy = -54.0, 22.0
    strip(f, ox, oy)
    beast(f, ox, oy, ((-42, 5), (-30, 12), (-8, 15), (12, 17), (22, 27), (33, 30), (38, 24), (35, 14), (28, 6), (6, 5)), "soft foot and head", None, 4.0, 3.2)
    n = 34
    for i in range(n):
        t = i / (n - 1)
        q = math.radians(-60) + 2.45 * TAU * t
        r = 26.0 * (1 - t) ** 0.9 + 1.5
        x, y = ox - 10 + r * math.cos(q), oy + 38 + r * math.sin(q)
        w = 2.0 + 0.36 * r
        f.plate(at(x, y, 10 * (t - 0.3)), NEAR, W.unit(RIGHT * -math.sin(q) + UP * math.cos(q)), (w, 5.0 + 0.5 * r, max(3.0, min(7.0, 0.42 * r))), "coiled shell")
    for x0, x1, z in ((30, 36, 3), (34, 45, -3)):
        chain(f, ((ox + x0, oy + 30, z), (ox + x1, oy + 46, z)), 2.8, 2.2, "eye stalk", 2.8, step=4.6)
        orb(f, ox + x1 + 1, oy + 49, z, 2.8, "eye", 2.0)
    # robin
    ox, oy = 54.0, 52.0
    beast(f, ox, oy, ((-26, -6), (-22, 8), (-12, 18), (-4, 28), (6, 33), (16, 30), (20, 22), (20, 8), (16, -6), (6, -16), (-10, -16)), "round body and head", (10, 24), 3.4, 3.5, 4.0)
    chain(f, ((ox + 21, oy + 28, 0), (ox + 29, oy + 32, 0)), 3.4, 1.8, "open beak", 2.6, step=4.4)
    chain(f, ((ox + 21, oy + 23, 0), (ox + 28, oy + 21, 0)), 3.0, 1.6, "open beak", 2.6, step=4.4)
    shape(f, ((6, 16), (17, 18), (17, 6), (13, -5), (5, -8), (2, 4)), ox, oy, 1.0, "red breast", 8.0, 3.2)
    chain(f, ((ox - 24, oy - 4, 0), (ox - 42, oy - 16, 0)), 8.0, 5.0, "tail", 3.4, step=5.0)
    chain(f, ((ox - 1, oy + 8, 8), (ox - 14, oy, 9), (ox - 28, oy - 8, 7)), 9.0, 3.0, "folded wing", 3.4, step=5.0)
    for x in (-4, 5):
        chain(f, ((ox + x, oy - 17, 3), (ox + x + 1, oy - 30, 3)), 2.0, 2.0, "thin leg", 2.4, step=4.8)
    chain(f, ((ox - 42, oy - 38, 0), (ox, oy - 33, 0), (ox + 44, oy - 36, 0)), 6.0, 4.4, "twig", 5.0, step=5.8)
    for x, y, a in ((-28, -36, 230), (-12, -35, 300), (24, -34, 310), (38, -36, 40)):
        q = math.radians(a)
        chain(f, ((ox + x, oy + y, 0), (ox + x + 8 * math.cos(q), oy + y + 8 * math.sin(q), 0), (ox + x + 17 * math.cos(q), oy + y + 17 * math.sin(q), 0)), 7.0, 3.0, "leaf", 2.4, step=5.4)
    # ladybird on a leaf
    ox, oy = -52.0, -54.0
    rim(f, [(ox + x, oy + y) for x, y in ((0, 48), (22, 30), (33, 6), (28, -18), (12, -36), (0, -44), (-12, -36), (-28, -18), (-33, 6), (-22, 30))], "edge of the leaf", 3.4, 3.4, -6.0, 5.4)
    chain(f, ((ox, oy - 45, -6), (ox - 3, oy - 58, -6)), 3.4, 3.0, "leaf stalk", 3.4, step=5.0)
    for s in (-1, 1):
        for y, dy in ((28, 8), (-24, 6)):
            chain(f, ((ox + s * 3, oy + y - 3, -6), (ox + s * (18 if y > 0 else 20), oy + y - 3 + dy * 0.4, -6)), 1.8, 1.4, "leaf vein", 2.0, step=5.0)
        shape(f, ((1.6, 14), (11, 12), (19, 2), (18, -10), (9, -20), (1.6, -22)), ox, oy, 1.0, "wing case", 9.0, 2.9, holes=((8, 6, 4.2), (13, -5, 4.2), (6, -14, 4.2)), flip=s)
        for x0, y0, x1, y1 in ((16, 8, 26, 14), (20, -3, 30, -4), (16, -14, 25, -20)):
            chain(f, ((ox + s * x0, oy + y0, 0), (ox + s * x1, oy + y1, 0)), 2.6, 1.8, "leg", 2.4, step=4.6)
        chain(f, ((ox + s * 4, oy + 26, 3), (ox + s * 10, oy + 33, 3)), 1.8, 2.4, "feeler", 2.0, step=4.4)
    shape(f, ((-9, 16), (-7, 23), (0, 26), (7, 23), (9, 16)), ox, oy, 1.0, "head", 4.0, 3.0)
    # earthworm
    ox, oy = 54.0, -74.0
    for x0, x1 in ((-44, -12), (6, 44)):
        chain(f, ((ox + x0, oy, 0), (ox + x1, oy + 2, 0)), 6.0, 6.0, "ground", 12.0, step=6.0)
    for x, y, r in ((-18, 6, 5.0), (-11, 9, 4.0), (10, 8, 5.0), (17, 5, 4.0)):
        orb(f, ox + x, oy + y, 0, r, "crumb of soil", 3.0)
    W0 = ((-3, -30), (-4, -10), (-2, 12), (4, 30), (17, 38), (31, 32), (38, 18), (47, 12))
    P = np.array(W0, float)
    L = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))))
    n = 40
    for i in range(n):
        s = L[-1] * (i + 0.5) / n
        x, y = np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1])
        x1, y1 = np.interp(s + 0.8, L, P[:, 0]), np.interp(s + 0.8, L, P[:, 1])
        x0, y0 = np.interp(s - 0.8, L, P[:, 0]), np.interp(s - 0.8, L, P[:, 1])
        d = W.unit(RIGHT * (x1 - x0) + UP * (y1 - y0))
        w = 12.5 if 22 <= i <= 25 else 9.6 * (1.0 if i < 34 else 1.0 - 0.09 * (i - 33))
        f.plate(at(ox + x, oy + y), W.unit(np.cross(d, NEAR)), d, (w, w, L[-1] / n * 0.74), "ring of the worm")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneOfThemIsDinner": (one_of_them_is_dinner, "Four of the garden: a snail, a robin singing, a ladybird on its leaf and an earthworm half out of its hole.", "Invite all four and you will only need three chairs. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
