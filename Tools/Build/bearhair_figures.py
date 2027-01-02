#!/usr/bin/env python3
"""A polar bear, and its fur very large: clear hollow hairs on dark skin, with sunlight running down inside one."""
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


def not_white_at_all():
    """Why a polar bear is not white: above, the bear walking to the right side on, a long neck, small ears, heavy legs, drawn as an edge with a sun over it; below, a piece of its skin very large, cut open: a dark floor of close tiles, a thick layer of fat in loose round cells under it, and standing out of the skin seven tall clear hairs, each a hollow tube of two thin walls with nothing inside, closed at the tip; sunlight comes down on one of them as a dashed line, runs along inside the tube and ends at the dark skin."""
    f = Figure()
    B = [(-70, 28), (-62, 40), (-40, 46), (-16, 44), (6, 44), (24, 48), (32, 54), (36, 50), (52, 45), (58, 40), (50, 35), (34, 34), (24, 26), (24, 6), (32, 2), (12, 2), (8, 18), (-22, 18), (-26, 2), (-46, 2), (-44, 16), (-54, 16), (-60, 2), (-76, 2)]
    rim(f, [(x - 6, y + 36) for x, y in B], "polar bear", 4.2, 9.0, step=5.0)
    f.plate(at(34, 81, 3), NEAR, UP, (3.4, 4.0, 3.4), "eye")
    f.plate(at(52, 77, 4), NEAR, UP, (4.4, 4.4, 4.4), "nose")
    # sun
    for i in range(12):
        a = TAU * i / 12
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(84, 70) + d * 10, NEAR, np.cross(d, NEAR), (3.2, 4.0, 5.0), "sun")
        f.plate(at(84, 70) + d * 18, NEAR, d, (2.6, 3.0, 6.4), "sun")
    # skin: a dark floor
    for r in range(2):
        chain(f, ((-92, -66 - 6 * r, 0), (92, -66 - 6 * r, 0)), 5.6, 5.6, "dark skin", 24.0, step=5.6)
    for r in range(2):
        for i in range(13):
            x, y = -84 + 14 * i + 7 * (r % 2), -83 - 12 * r
            if x > 90:
                continue
            rim(f, [(x + 5.0 * math.cos(TAU * j / 6), y + 5.0 * math.sin(TAU * j / 6)) for j in range(6)], "cell of fat", 2.0, 5.0, step=4.8)
    # hollow hairs, leaning a little
    for k in range(7):
        x = -78 + 26 * k
        top = (x + 9, 14 + 5 * math.sin(2.1 * k))
        for s in (-1, 1):
            chain(f, ((x + 5 * s, -62, 0), (x + 3 + 5 * s, -30, 0), (top[0] + 4.2 * s, top[1], 0), (top[0] + 2, top[1] + 9, 0)), 2.6, 2.2, "wall of a hollow hair", 6.0, step=5.2)
    # light: from the sun into the sixth hair and down it
    P = [(72, 48), (66, 34), (61, 18), (61, 4), (58, -14), (56, -32), (53, -50)]
    for (x, y), (x2, y2) in zip(P, P[1:]):
        d = W.unit(RIGHT * (x2 - x) + UP * (y2 - y))
        f.plate(at((x + x2) / 2, (y + y2) / 2, 5), NEAR, d, (3.2, 3.2, 9.0), "sunlight")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NotWhiteAtAll": (not_white_at_all, "A polar bear, and its fur very large: clear hollow hairs on dark skin, with sunlight running down inside one.", "Clear hair, dark skin, and nobody the wiser. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
