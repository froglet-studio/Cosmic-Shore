#!/usr/bin/env python3
"""A sturgeon over the stones: bony shields in rows, a shark's tail, and four feelers hanging before its mouth."""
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

def old_in_armour():
    """A sturgeon over the river bed: side on, facing right, a long body with a row of bony shields along its back and another along its flank; a long upturned snout with four feelers hanging before the
    small mouth beneath it; one back fin far down near the tail and a tail whose upper half is much longer; below it stones, and two worms the feelers have found."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * 24 + RIGHT * 12, *a, **k)
    top = [(-78, 20), (-60, 21), (-40, 24), (-14, 27), (14, 27), (36, 25), (52, 22), (66, 15), (80, 13), (92, 17)]
    bot = [(92, 13), (78, 6), (62, -1), (50, -4), (32, -6), (10, -7), (-16, -4), (-42, 4), (-62, 11), (-78, 14)]
    body = top + bot
    row = [(-58 + 10.6 * i, 13 - 0.075 * (i * 10.6) + 0.0004 * (i * 10.6) ** 2, 2.7) for i in range(9)]
    shape(f, body, 0, 0, 1.0, "long body", 1.0, 3.4, holes=((55, 12, 4.6),) + tuple(row))
    rim(f, body, "edge of the body", 3.4, 8.0, step=5.0)
    orb(f, 55, 12, 0, 2.2, "small eye", 2.4)
    chain(f, ((42, 22, 4), (38, 10, 5), (42, -3, 4)), 3.4, 3.4, "gill cover", 3.4, step=4.4)
    def along(x, P):
        for a, b in zip(P, P[1:]):
            if a[0] <= x <= b[0]:
                t = (x - a[0]) / (b[0] - a[0])
                return a[1] + t * (b[1] - a[1])
        return P[-1][1]
    for i in range(12):
        x = -48 + 8.2 * i
        y = along(x, top) + 5.6
        f.plate(at(x, y), W.unit(NEAR + UP * 0.2), W.unit(UP * 0.85 - RIGHT * 0.5), (8.4, 6.0, 8.4), "shield on its back")
    for x, y, r in row:
        f.plate(at(x, y, 3), NEAR, W.unit(UP + RIGHT * 0.5), (3.6, 4.0, 3.6), "shield on its flank")
    for P, n in (([(-76, 18), (-92, 34), (-112, 48), (-104, 30), (-94, 18), (-100, 6), (-106, 0), (-90, 4), (-78, 14)], "tail with a long upper half"), ([(-46, 27), (-54, 42), (-66, 44), (-62, 30), (-60, 24)], "back fin near the tail"),
                 ([(-48, 0), (-58, -14), (-68, -14), (-60, 4)], "fin under the tail"), ([(26, -7), (12, -22), (-4, -26), (4, -9)], "chest fin")):
        shape(f, P, 0, 0, 1.0, n, 2.0, 3.6)
        rim(f, P, "edge of a fin", 2.8, 4.0, step=5.0)
    for i, x in enumerate((68, 74, 80, 86)):
        y = 2 + (x - 68) * 0.55
        chain(f, ((x, y, 3 - 2 * (i % 2)), (x + 1, y - 9, 3), (x - 2, y - 18, 3)), 2.8, 1.8, "feeler", 2.6, step=4.0)
    chain(f, ((60, -4, 4), (62, -10, 5), (56, -11, 5)), 4.4, 3.4, "mouth beneath", 4.0, step=4.0)
    for i in range(17):
        x = -98 + 12.6 * i
        r = 6.0 + 2.6 * ((i * 7) % 5) / 4
        orb(f, x, -46 + 1.4 * ((i * 3) % 4), 0, r, "stone", 3.8)
    for x in (70, 40):
        chain(f, ((x - 9, -33, 4), (x - 4, -28, 5), (x + 2, -33, 5), (x + 8, -28, 4)), 3.6, 2.4, "worm", 3.2, step=4.0)
    lit(f, clear=9.0, far=170.0)
    del f.plate
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OldInArmour": (old_in_armour, "A sturgeon over the stones: bony shields in rows, a shark's tail, and four feelers hanging before its mouth.", "It has worn the same coat since the dinosaurs. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
