#!/usr/bin/env python3
"""Four with a sail on the back: a dimetrodon, a spinosaurus, a sailfish and a basilisk lizard."""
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

def wind_not_included():
    """Four that carry a sail on their backs, two over two: a dimetrodon, low and sprawling with a high fan of spines; a spinosaurus on two legs with a long jaw and a
    long low sail; a sailfish with its bill and its great back fin up; and a crested basilisk lizard on a branch."""
    f = Figure()
    def sail(ox, oy, base, tops, part="sail"):
        """Spines from the base line up to the tops, with skin between."""
        for (bx, by), (tx, ty) in zip(base, tops):
            chain(f, ((ox + bx, oy + by, 0), (ox + tx, oy + ty, 0)), 2.6, 1.8, "spine of the sail", 2.8, step=5.0)
        for (b0, t0), (b1, t1) in zip(zip(base, tops), zip(base[1:], tops[1:])):
            for u in np.arange(0.12, 0.93, 0.2):
                x0, y0 = b0[0] + (t0[0] - b0[0]) * u, b0[1] + (t0[1] - b0[1]) * u
                x1, y1 = b1[0] + (t1[0] - b1[0]) * u, b1[1] + (t1[1] - b1[1]) * u
                w = math.hypot(x1 - x0, y1 - y0) - 3.6
                h = 0.17 * 0.5 * (math.hypot(t0[0] - b0[0], t0[1] - b0[1]) + math.hypot(t1[0] - b1[0], t1[1] - b1[1]))
                if w > 1.5:
                    f.plate(at(ox + 0.5 * (x0 + x1), oy + 0.5 * (y0 + y1)), NEAR, UP, (w, 2.0, h), part)
    # dimetrodon
    ox, oy = -54.0, 14.0
    strip(f, ox, oy)
    beast(f, ox, oy, ((-28, 14), (-26, 24), (-6, 29), (12, 28), (22, 30), (34, 28), (44, 21), (43, 15), (28, 15), (16, 14), (-8, 12)), "low body and big head", (32, 23), 3.0, 3.3)
    chain(f, ((ox - 28, oy + 19, 0), (ox - 40, oy + 12, 0), (ox - 50, oy + 8, 0)), 9.0, 3.0, "tail", 6.0, step=5.0)
    B = [(-26 + 5.4 * i, 28 + 1.0 * math.sin(i)) for i in range(9)]
    T = [(-30 + 6.6 * i, 30 + 46 * math.sin(math.pi * (0.14 + 0.76 * i / 8))) for i in range(9)]
    sail(ox, oy, B, T)
    for x, z, v in ((14, 7, 1), (-20, 7, -1)):
        chain(f, ((ox + x, oy + 18, z), (ox + x + 7 * v, oy + 13, z + 7), (ox + x + 5 * v, oy + 5, z + 9)), 7.0, 5.0, "sprawling leg", 5.0, step=4.8)
    # spinosaurus
    ox, oy = 52.0, 10.0
    strip(f, ox, oy, w=48.0)
    beast(f, ox, oy, ((-20, 32), (-16, 44), (0, 49), (12, 52), (18, 62), (24, 68), (30, 67), (46, 60), (46, 56), (28, 58), (25, 50), (20, 38), (6, 28), (-10, 26)), "body and long jaw", (26, 64), 2.6, 3.3)
    chain(f, ((ox - 18, oy + 38, 0), (ox - 34, oy + 34, 0), (ox - 48, oy + 37, 0)), 11.0, 3.0, "tail", 7.0, step=5.0)
    B = [(-20 + 4.8 * i, 41 + 1.3 * i) for i in range(8)]
    T = [(-23 + 5.4 * i, 46 + 1.0 * i + 32 * math.sin(math.pi * (0.13 + 0.74 * i / 7))) for i in range(8)]
    sail(ox, oy, B, T)
    for x, z in ((-6, 7), (3, -7)):
        chain(f, ((ox + x, oy + 32, z), (ox + x + 7, oy + 20, z), (ox + x - 2, oy + 11, z), (ox + x + 7, oy + 5, z)), 11.0, 5.0, "hind leg", 7.0, step=5.0)
    chain(f, ((ox + 19, oy + 42, 5), (ox + 26, oy + 33, 7), (ox + 33, oy + 34, 7)), 5.0, 3.0, "arm", 4.0, step=4.8)
    # sailfish
    ox, oy = -54.0, -58.0
    beast(f, ox, oy, ((-32, 0), (-14, 7), (8, 9), (22, 6), (30, 1), (22, -5), (6, -8), (-14, -5)), "slim body", (23, 1), 2.6, 3.0)
    chain(f, ((ox + 29, oy + 2, 0), (ox + 52, oy + 5, 0)), 3.6, 1.4, "bill", 3.0, step=5.0)
    B = [(17 - 5.4 * i, 10 - 0.5 * i) for i in range(8)]
    T = [(16 - 6.6 * i, 14 + (30 if 0 < i < 7 else 13) * math.sin(math.pi * (0.22 + 0.6 * i / 7))) for i in range(8)]
    sail(ox, oy, B, T)
    for s in (-1, 1):
        chain(f, ((ox - 33, oy + s, 0), (ox - 42, oy + 13 * s, 0), (ox - 45, oy + 22 * s, 0)), 6.0, 2.4, "forked tail", 2.8, step=5.0)
    chain(f, ((ox + 6, oy - 8, 2), (ox - 6, oy - 20, 3)), 4.0, 2.0, "belly fin", 2.6, step=4.8)
    # basilisk
    ox, oy = 52.0, -84.0
    chain(f, ((ox - 46, oy + 1, 0), (ox, oy + 4, 0), (ox + 44, oy + 9, 0)), 7.0, 5.0, "branch", 7.0, step=6.0)
    beast(f, ox, oy, ((-20, 12), (-18, 21), (-2, 26), (8, 33), (13, 41), (22, 43), (33, 38), (33, 34), (20, 32), (14, 22), (4, 13), (-8, 11)), "slim body", (22, 38), 2.4, 3.0)
    chain(f, ((ox + 15, oy + 45, 0), (ox + 7, oy + 52, 0), (ox - 2, oy + 53, 0)), 9.0, 4.0, "crest on its head", 3.0, step=5.0)
    B = [(-17 + 4.6 * i, 23 + 0.9 * i) for i in range(5)]
    T = [(-20 + 5.2 * i, 26 + 1.0 * i + 17 * math.sin(math.pi * (0.16 + 0.7 * i / 4))) for i in range(5)]
    sail(ox, oy, B, T)
    chain(f, ((ox - 19, oy + 16, 0), (ox - 34, oy + 14, -2), (ox - 48, oy - 8, -2), (ox - 44, oy - 28, -2)), 6.0, 2.0, "long tail", 4.0, step=5.2)
    B = [(-27, 18), (-32, 18), (-37, 15)]
    T = [(-26, 29), (-34, 30), (-43, 24)]
    sail(ox, oy, B, T)
    for x, v in ((12, 1), (-13, -1)):
        chain(f, ((ox + x, oy + 17, 6), (ox + x + 9 * v, oy + 18, 9), (ox + x + 7 * v, oy + 9, 9)), 4.6, 3.0, "leg", 3.6, step=4.8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WindNotIncluded": (wind_not_included, "Four with a sail on the back: a dimetrodon, a spinosaurus, a sailfish and a basilisk lizard.", "Not one of them has ever been seen to use it for sailing. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
