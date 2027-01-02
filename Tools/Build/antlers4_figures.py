#!/usr/bin/env python3
"""Four deer and their antlers: a red deer's branches, a moose's hands, a fallow deer's leaves and a reindeer's bows."""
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

def grown_since_spring():
    """Four deer's heads face on, two above two, each with its own antlers: a red deer's tall branching beams with points all the way up; a moose's two broad open hands, over a long heavy nose;
    a fallow deer's, thin below and flat like a leaf above; and a reindeer's long swept bows with one flat blade reaching down over the face."""
    f = Figure()
    def head(ox, oy, w, h, jaw=0.5, ears=((3, -3), (13, 1), (20, -1))):
        pts = [(-w, h * 0.42), (-w * 0.98, h * 0.12), (-w * 0.6, -h * 0.3), (-w * jaw, -h * 0.5), (0, -h * 0.58), (w * jaw, -h * 0.5), (w * 0.6, -h * 0.3), (w * 0.98, h * 0.12), (w, h * 0.42), (0, h * 0.52)]
        shape(f, pts, ox, oy, 1.0, "face", 1.0, 3.4, holes=((-w * 0.58, h * 0.16, 4.2), (w * 0.58, h * 0.16, 4.2), (-w * 0.26, -h * 0.42, 2.0), (w * 0.26, -h * 0.42, 2.0)))
        rim(f, [(ox + x, oy + y) for x, y in pts], "edge of the face", 3.0, 5.0)
        for s in (-1, 1):
            f.plate(at(ox + s * w * 0.58, oy + h * 0.16, 2), NEAR, UP, (3.2, 3.2, 3.2), "eye")
            chain(f, [(ox + s * (w + x), oy + h * 0.3 + y, 0) for x, y in ears], 8.0, 3.0, "ear", 3.0, step=4.6)
    def pts(ox, oy, s, P, z=0.0):
        return [(ox + s * x, oy + y, z) for x, y in P]
    # red deer
    ox, oy = -55.0, 34.0
    head(ox, oy, 11, 40)
    for s in (-1, 1):
        chain(f, pts(ox, oy, s, ((5, 22), (15, 34), (24, 48), (27, 64), (22, 80))), 5.6, 3.0, "beam", 5.0, step=5.0)
        for a, b in (((9, 28), (12, 45)), ((19, 40), (33, 47)), ((25, 52), (40, 62)), ((27, 65), (38, 80))):
            chain(f, pts(ox, oy, s, (a, ((a[0] + b[0]) / 2 + 1.5, (a[1] + b[1]) / 2 - 1), b)), 3.6, 2.0, "point", 3.4, step=4.8)
    # moose
    ox, oy = 55.0, 34.0
    head(ox, oy, 13, 50, 0.8, ((3, -6), (12, -10), (19, -15)))
    chain(f, ((ox, oy - 31, 3), (ox, oy - 40, 3)), 6.0, 3.0, "bell under the chin", 4.0, step=4.4)
    for s in (-1, 1):
        chain(f, pts(ox, oy, s, ((8, 25), (18, 27))), 6.0, 6.0, "beam", 5.0, step=4.8)
        beast(f, ox, oy, [(s * x, y) for x, y in ((18, 23), (30, 22), (42, 30), (46, 44), (40, 54), (30, 50), (22, 38), (17, 31))], "broad hand of an antler", None, 2.0, 3.8, 3.0)
        for a, b in (((44, 30), (52, 26)), ((47, 40), (56, 42)), ((45, 51), (53, 59)), ((38, 55), (40, 66)), ((29, 51), (28, 61))):
            chain(f, pts(ox, oy, s, (a, b)), 4.4, 2.2, "finger of the hand", 3.2, step=4.6)
    # fallow
    ox, oy = -55.0, -78.0
    head(ox, oy, 11, 40)
    for s in (-1, 1):
        chain(f, pts(ox, oy, s, ((5, 22), (14, 32), (21, 42))), 5.0, 4.4, "beam", 4.6, step=4.8)
        chain(f, pts(ox, oy, s, ((9, 27), (10, 41))), 3.4, 2.0, "point", 3.2, step=4.6)
        beast(f, ox, oy, [(s * x, y) for x, y in ((19, 40), (27, 42), (35, 54), (37, 68), (30, 75), (22, 66), (18, 52))], "antler flat as a leaf", None, 2.0, 3.6, 3.0)
        for a, b in (((38, 56), (45, 57)), ((40, 66), (47, 70)), ((36, 74), (40, 81))):
            chain(f, pts(ox, oy, s, (a, b)), 3.4, 2.0, "point at the edge", 3.0, step=4.4)
    # reindeer
    ox, oy = 55.0, -78.0
    head(ox, oy, 12, 40, 0.68)
    for s in (-1, 1):
        chain(f, pts(ox, oy, s, ((5, 22), (18, 30), (32, 40), (39, 54), (34, 70), (23, 80))), 4.6, 2.8, "long bow of a beam", 4.4, step=5.0)
        for a, b in (((38, 56), (48, 62)), ((36, 67), (45, 76)), ((28, 76), (31, 87))):
            chain(f, pts(ox, oy, s, (a, b)), 3.2, 2.0, "point", 3.0, step=4.6)
    chain(f, ((ox + 6, oy + 26, 5), (ox + 4, oy + 38, 8), (ox - 2, oy + 45, 9)), 5.0, 9.0, "blade over the brow", 3.0, step=4.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "GrownSinceSpring": (grown_since_spring, "Four deer and their antlers: a red deer's branches, a moose's hands, a fallow deer's leaves and a reindeer's bows.", "All of it bone, all of it new this year, and all of it on the floor by March. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
