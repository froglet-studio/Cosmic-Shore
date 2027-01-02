#!/usr/bin/env python3
"""A dragonfly from above, and one wing cut across: a zigzag of thin plates with whirls of air turning in the hollows."""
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


def ringof(f, cx, cy, R, part, w=4.4, th=12.0, step=6.2):
    n = round(TAU * R / step)
    for i in range(n):
        a = TAU * i / n
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(cx, cy) + d * R, NEAR, np.cross(d, NEAR), (w, th, TAU * R / n * 0.93), part)



def crumpled_on_purpose():
    """Why a dragonfly's wing is folded like a paper fan, in two parts: above, the dragonfly from over it, two great eyes, a thick chest, a long thin jointed tail and four long netted wings held straight out, each with a dark cell near its tip; below, one wing cut across very large: not a smooth curve but a zigzag of thin plates with a bead of a vein at every corner, small whirls of air caught turning in the hollows, and two long lines of air passing over the top as if the hollows were filled in."""
    f = Figure()
    X, Y = 0, 62
    for s in (-1, 1):
        for q in range(8):
            a = TAU * q / 8
            d = RIGHT * math.cos(a) + UP * math.sin(a)
            f.plate(at(X + 5.6 * s, Y + 32, 2) + d * 4.6, NEAR, np.cross(d, NEAR), (4.0, 6.0, 3.6), "great eye")
        for (r0, r1), t0, t1, h in (((16, 14), 34, 40, 17), ((3, 0), 4, -6, 21)):
            y0, y1 = Y + r1, Y + r1 + (t1 - t0) * 0.5
            W1 = [(X + 6 * s, y0 + 3), (X + 40 * s, y0 + 8 + 0.4 * (t1 - t0)), (X + 78 * s, y0 + 6 + (t1 - t0)), (X + 86 * s, y0 + (t1 - t0)), (X + 78 * s, y0 - 6 + (t1 - t0)), (X + 40 * s, y0 - 0.4 * h + 0.4 * (t1 - t0)), (X + 6 * s, y0 - 4)]
            rim(f, W1, "wing", 2.8, 3.6, step=4.8)
            for i in range(1, 6):
                x = 6 + 13.0 * i
                g = (t1 - t0) * x / 80
                chain(f, ((X + x * s, y0 + 5.0 + 0.6 * g, 0), (X + (x + 2) * s, y0 - 4.6 + 0.6 * g, 0)), 1.5, 1.5, "vein", 2.0, step=4.6)
            f.plate(at(X + 72 * s, y0 + 3.6 + (t1 - t0), 2), NEAR, RIGHT, (4.4, 4.0, 8.0), "dark cell")
    chain(f, ((X, Y + 24, 3), (X, Y + 2, 3)), 11.0, 9.0, "chest", 9.0, step=5.0)
    chain(f, ((X, Y - 1, 2), (X, Y - 44, 2)), 4.6, 4.0, "jointed tail", 5.0, step=5.4)
    for a, b in (((40, Y - 14), (-84, -2)), ((48, Y - 14), (86, -2))):
        chain(f, ((a[0], a[1], 5), (b[0], b[1], 5)), 1.6, 1.6, "line of the closer look", 2.0, step=6.4)
    # the cut
    Z = [(-88, -52), (-76, -34), (-62, -58), (-46, -34), (-30, -58), (-12, -38), (8, -56), (28, -42), (50, -54), (92, -50)]
    chain(f, [(x, y, 0) for x, y in Z], 4.0, 3.2, "folded plate", 15.0, step=5.6)
    for x, y in Z[:-1]:
        for q in range(6):
            a = TAU * q / 6
            d = RIGHT * math.cos(a) + UP * math.sin(a)
            f.plate(at(x, y) + d * 4.0, NEAR, np.cross(d, NEAR), (3.0, 17.0, 3.8), "vein at the corner")
    for x, y, r in ((-61, -42, 5.6), (-29, -42, 5.6), (8, -43, 5.0), (-46, -52, 5.0), (-12, -54, 5.0)):
        P = [(x + r * (1 - 0.06 * i) * math.cos(0.75 * i), y + r * (1 - 0.06 * i) * math.sin(0.75 * i), 3) for i in range(8)]
        chain(f, P, 1.8, 1.4, "whirl of air", 2.4, step=3.6)
    for k in range(2):
        chain(f, ((-98, -40 + 11 * k, 2), (-78, -24 + 11 * k, 2), (-40, -19 + 9 * k, 2), (10, -26 + 9 * k, 2), (60, -38 + 9 * k, 2)), 2.4, 2.4, "passing air", 3.0, step=6.0)
        arrow(f, (60, -38 + 9 * k, 2), (92, -42 + 9 * k, 2), 2.6, "passing air")
    chain(f, ((-98, -62, 2), (-40, -72, 2), (20, -70, 2), (60, -64, 2)), 2.4, 2.4, "passing air", 3.0, step=6.0)
    arrow(f, (60, -64, 2), (92, -60, 2), 2.6, "passing air")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "CrumpledOnPurpose": (crumpled_on_purpose, "A dragonfly from above, and one wing cut across: a zigzag of thin plates with whirls of air turning in the hollows.", "The air smooths it over by itself. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
