#!/usr/bin/env python3
"""A puffin's head twice: the broad banded bill of summer, and the slim plain one of winter with its plates dropped off."""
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


def head(f, ox, oy, summer):
    """A puffin's head side on, facing right, as an edge; the summer bill is deep, banded and bright, the winter one slim."""
    top, bot = (26, -16) if summer else (15, -8)
    H = [(20, top), (14, 32), (-2, 42), (-22, 42), (-38, 30), (-46, 8), (-48, -16), (-54, -38), (8, -38), (8, -28), (18, bot)]
    rim(f, [(ox + x, oy + y) for x, y in H], "head of the puffin", 4.6, 9.0, step=5.2)
    # dark crown and collar, the pale cheek left open
    shape(f, [(12, 31), (-2, 38), (-21, 38), (-34, 27), (-41, 8), (-34, 6), (-22, 24), (6, 28)], ox, oy, 1.0, "dark crown", 5.0, 4.2)
    shape(f, [(-43, -18), (-48, -34), (4, -34), (4, -28), (-26, -24)], ox, oy, 1.0, "dark collar", 5.0, 4.2)
    rim(f, [(ox - 6 + 5.6 * math.cos(TAU * i / 9), oy + 14 + 5.0 * math.sin(TAU * i / 9)) for i in range(9)], "eye", 2.6, 6.0, z=2, step=3.6)
    f.plate(at(ox - 6, oy + 14, 2), NEAR, UP, (3.4, 4.0, 3.4), "eye")
    if summer:
        chain(f, ((ox - 11, oy + 22, 4), (ox - 5, oy + 27, 4), (ox + 1, oy + 22, 4)), 3.4, 3.4, "horn over the eye", 5.0, step=3.8)
        chain(f, ((ox - 20, oy + 10, 2), (ox - 32, oy + 4, 2)), 2.0, 2.0, "crease behind the eye", 3.0, step=4.0)
        B = [(24, 28), (40, 30), (56, 22), (68, 6), (70, -4), (60, -4), (44, -14), (24, -18)]
        rim(f, [(ox + x, oy + y) for x, y in B], "bill", 4.2, 10.0, step=4.8)
        for x0, hi, lo in ((31, 23, -11), (45, 21, -7), (54, 16, -2)):
            for i in range(9):
                u = i / 8
                y = lo + (hi - lo) * u
                f.plate(at(ox + x0 + 5 * math.sin(math.pi * u), oy + y, 3), NEAR, UP, (5.4, 5.0, (hi - lo) / 8 * 0.94), "bright plate")
        chain(f, ((ox + 26, oy + 2, 6), (ox + 48, oy + 1, 6), (ox + 66, oy - 1, 6)), 2.2, 2.0, "line of the mouth", 3.0, step=4.2)
        for i in range(6):
            a = TAU * i / 6
            f.plate(at(ox + 17 + 4 * math.cos(a), oy - 3 + 4 * math.sin(a), 6), NEAR, RIGHT * math.cos(a) + UP * math.sin(a), (3.4, 4.0, 4.0), "rosette at the corner of the mouth")
    else:
        B = [(22, 15), (36, 16), (50, 10), (60, 0), (52, -2), (38, -7), (22, -9)]
        rim(f, [(ox + x, oy + y) for x, y in B], "bill", 3.6, 8.0, step=4.4)
        chain(f, ((ox + 24, oy + 3, 6), (ox + 42, oy + 2, 6), (ox + 56, oy + 0, 6)), 2.0, 1.8, "line of the mouth", 3.0, step=4.2)


def summer_face():
    """A puffin's bill in summer and in winter, the head twice, side on, facing right: at the upper left, under a sun, the bill deep and three-cornered with broad bright bands, a rosette at the corner of the mouth and a small horn over the eye; at the lower right, under falling snow, the same head with a slim plain bill, and the bright plates lying dropped below it."""
    f = Figure()
    head(f, -50, 42, True)
    head(f, 44, -40, False)
    for i in range(12):
        a = TAU * i / 12
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(62, 78) + d * 11, NEAR, np.cross(d, NEAR), (3.4, 4.0, 5.4), "sun")
        f.plate(at(62, 78) + d * 20, NEAR, d, (2.8, 3.0, 7.0), "sun")
    chain(f, ((34, 72, 0), (44, 74, 0)), 2.0, 2.0, "ray", 2.0, step=4.0)
    for x, y in ((62, 18), (84, 10), (98, 26), (94, -14), (106, -34), (46, 14)):
        for i in range(3):
            a = math.pi * i / 3
            f.plate(at(x, y, 1.6 * i - 1.6), NEAR, RIGHT * math.cos(a) + UP * math.sin(a), (1.8, 1.5, 9.0), "snowflake")
    for x, y, g in ((76, -66, 0.3), (92, -72, -0.5), (104, -62, 0.9)):
        chain(f, [(x + 12 * math.cos(g + t), y + 9 * math.sin(g + t), 0) for t in (0.0, 0.5, 1.0, 1.5, 2.0)], 4.6, 4.6, "plate dropped", 4.0, step=4.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SummerFace": (summer_face, "A puffin's head twice: the broad banded bill of summer, and the slim plain one of winter with its plates dropped off.", "The best bit comes off when nobody is looking. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
