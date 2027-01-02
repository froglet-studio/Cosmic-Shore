#!/usr/bin/env python3
"""How coal is made: a swamp forest, its dead trunks under a load of mud, and a thin seam between beds of rock."""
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

def summer_put_by():
    """How coal is made, in three pictures one under the other: a swamp forest of scale trees and tree ferns standing in water with a trunk fallen in it; the same dead wood under a load of mud, pressed by two
    arrows; and a thin dark seam packed between many beds of rock."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * -9, *a, **k)
    W0 = 84
    def bed(y0, h, part, size=8.0, gap=0.9, wob=0.0, thick=16.0):
        n = int(2 * W0 / size)
        for i in range(n):
            x = -W0 + 2 * W0 * (i + 0.5) / n
            f.plate(at(x, y0 + wob * math.sin(0.55 * i)), NEAR, UP, (2 * W0 / n * gap, thick, h), part)
    # the swamp forest
    y0 = 34.0
    bed(y0, 5.0, "water", 7.0, 0.78, 1.2)
    bed(y0 - 9, 6.0, "mud", 9.0)
    def scale_tree(x, h, s):
        chain(f, ((x, y0 + 2, 0), (x, y0 + h, 0)), 7.0 * s, 5.0 * s, "bare trunk", 7.0 * s, step=5.6)
        for g in (-1, 1):
            chain(f, ((x + g, y0 + h, 0), (x + g * 9 * s, y0 + h + 12 * s, 0)), 4.0 * s, 3.0 * s, "fork", 4.0, step=5.0)
            for a in range(-50, 231, 28):
                q = math.radians(a)
                c = at(x + g * 10 * s, y0 + h + 14 * s)
                e = RIGHT * math.cos(q) + UP * math.sin(q)
                f.plate(c + e * 7.0 * s, NEAR, e, (2.0, 2.0, 10.0 * s), "tuft of leaves")
    scale_tree(-66, 50, 1.0)
    scale_tree(-6, 58, 1.1)
    scale_tree(66, 48, 1.0)
    for x, h in ((-36, 26), (32, 28)):
        chain(f, ((x, y0 + 2, 0), (x, y0 + h, 0)), 6.4, 5.0, "trunk of a tree fern", 6.0, step=5.0)
        for a in (12, 48, 90, 132, 168):
            q = math.radians(a)
            P = [(x + 20 * t * math.cos(q), y0 + h + 19 * t * math.sin(q) - 11 * t * t, 0) for t in (0, 0.35, 0.7, 1.0)]
            chain(f, P, 5.6, 2.4, "frond", 2.4, step=4.6)
    chain(f, ((44, y0 + 5, 9), (56, y0 + 9, 9), (70, y0 + 8, 9)), 6.0, 5.0, "fallen trunk", 6.0, step=5.6)
    # under the mud
    y1 = -26.0
    for j in range(3):
        bed(y1 + 17 - 7.4 * j, 6.4, "load of mud", 9.6)
    for i, (x, dy, a) in enumerate(((-72, 0, 6), (-50, 2, -8), (-29, -1, 5), (-8, 1, -4), (14, -1, 9), (36, 2, -6), (57, 0, 5), (75, 1, -7))):
        q = math.radians(a)
        d = RIGHT * math.cos(q) + UP * math.sin(q)
        for k in (-1, 0, 1):
            f.plate(at(x, y1 - 7 + dy, 4.0) + d * 6.4 * k, W.unit(np.cross(d, NEAR)), d, (6.0, 5.0, 5.8), "dead trunk")
    bed(y1 - 16, 6.4, "bed of rock", 9.6)
    # the seam
    y2 = -84.0
    for j, h in enumerate((7.0, 5.0, 8.0)):
        bed(y2 + 26 - 8.6 * j, h, "bed of rock", (11.0, 8.0, 13.0)[j])
    for j in range(2):
        n = 42
        for i in range(n):
            x = -W0 + 2 * W0 * (i + 0.5 * (1 + 0.5 * (j % 2))) / n
            f.plate(at(x, y2 + 0.5 - 4.4 * j, 5.0 * ((i + j) % 2)), W.unit(NEAR + RIGHT * 0.5 * (1 if i % 2 else -1)), UP, (3.6, 12.0, 3.8), "coal")
    for j, h in enumerate((8.0, 5.0)):
        bed(y2 - 12 - 8.4 * j, h, "bed of rock", (13.0, 8.0)[j])
    for y in (18.0, -46.0):
        for x in (-W0 - 13, W0 + 13):
            arrow(f, (x, y + 14, 0), (x, y - 6, 0), 5.0)
    lit(f, clear=12.0, far=170.0)
    del f.plate
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SummerPutBy": (summer_put_by, "How coal is made: a swamp forest, its dead trunks under a load of mud, and a thin seam between beds of rock.", "Three hundred million years of saving, and we had it out in an afternoon. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
