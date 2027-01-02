#!/usr/bin/env python3
"""A thigh bone cut down its length: a hollow shaft, and in its head thin struts that curve along the lines of the load."""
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



def strong_where_it_counts():
    """How a bone is light and strong: a thigh bone standing upright and cut down its length, the round head at the upper left on its slanting neck, the great knob at the upper right, the shaft a tube with thick walls and nothing in the middle, the two knuckles of the knee below; the head and neck are filled with thin struts in two crossing sets of curves, one from the top of the head down to the inner wall, one arching from the outer wall over into the head; a broad arrow presses down on the head."""
    f = Figure()
    B = [(-60, 72), (-52, 86), (-36, 92), (-20, 86), (-12, 74), (4, 66), (14, 78), (28, 80), (36, 68), (34, 48), (27, 30), (23, 0), (22, -40), (26, -62), (36, -78), (36, -94), (22, -102), (10, -92), (0, -90), (-10, -92), (-22, -102), (-36, -94), (-35, -78), (-24, -62), (-18, -40), (-17, 0), (-20, 24), (-30, 42), (-46, 50), (-58, 58)]
    rim(f, B, "outside of the bone", 5.0, 14.0, step=5.6)
    for s, x0, x1 in ((-1, -9.5, -10), (1, 15, 14.5)):
        chain(f, ((x0 - (1.5 if s < 0 else -3), 26, 0), (x0, 0, 0), (x1, -40, 0), (x1 + 2 * s, -58, 0)), 4.4, 4.4, "thick wall of the shaft", 13.0, step=5.6)
    # pressed struts: a fan from the head down into the inner wall
    for (x0, y0), (x1, y1), (x2, y2) in (((-52, 78), (-38, 58), (-20, 36)), ((-43, 85), (-29, 62), (-14, 34)), ((-33, 86), (-20, 62), (-9, 36)), ((-22, 80), (-11, 58), (-5, 34))):
        chain(f, ((x0, y0, 0), (x1, y1, 0), (x2, y2, 0)), 2.0, 2.0, "strut that is pressed", 9.0, step=5.0)
    # pulled struts: arches from the outer wall over into the head
    for k in range(4):
        P = []
        for q in range(9):
            u = q / 8
            x = 26 - 1.5 * k + (-80 + 9 * k) * u
            y = (34 - 7 * k) + (28 + 2 * k) * math.sin(math.pi * min(1.0, 0.62 * u + 0.02) ) + 6 * u
            P.append((x, y, 1))
        chain(f, P, 2.0, 2.0, "strut that is pulled", 9.0, step=5.0)
    for x, y0, y1 in ((-24, -92, -68), (-14, -86, -62), (0, -84, -64), (14, -86, -62), (26, -92, -68)):
        chain(f, ((x, y0, 0), (x * 0.8, y1, 0)), 2.0, 2.0, "strut at the knee", 9.0, step=5.0)
    for y in (-78, -70):
        chain(f, ((-28, y, 2), (0, y + 2, 2), (28, y, 2)), 2.0, 2.0, "strut at the knee", 9.0, step=5.0)
    chain(f, ((-57, 134, 0), (-47, 106, 0)), 8.0, 8.0, "weight", 7.0, step=5.6)
    for s in (-1, 1):
        d = W.unit(RIGHT * 0.35 + UP * -0.94)
        e = W.unit(np.cross(d, NEAR))
        f.plate(at(-43, 101) + e * 6.0 * s, NEAR, W.unit(d - e * 0.9 * s), (7.0, 7.0, 17.0), "weight")
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "StrongWhereItCounts": (strong_where_it_counts, "A thigh bone cut down its length: a hollow shaft, and in its head thin struts that curve along the lines of the load.", "Mostly nothing, in exactly the right places. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
