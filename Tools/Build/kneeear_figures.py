#!/usr/bin/env python3
"""A cricket, and one of its front legs very large with the little drum of its ear just under the knee."""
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



def hears_with_its_knees():
    """Where a cricket keeps its ears: above, a cricket side on, facing left, blunt head with an eye, two long feelers curving forward, wings folded on its back, a great bent jumping leg and two thin ones in front; below, in a round frame, one of the front legs very large at the knee, and just under the knee in the shin an oval drum of thin skin, with rings of sound coming in to it from the left."""
    f = Figure()
    B = [(-66, 58), (-62, 70), (-50, 76), (-34, 78), (-6, 77), (28, 72), (58, 62), (70, 56), (56, 50), (24, 44), (-10, 42), (-40, 43), (-58, 47)]
    rim(f, B, "cricket", 4.8, 9.0, step=5.4)
    ringof(f, -54, 63, 4.2, "eye", 3.0, 7.0, 3.6)
    f.plate(at(-54, 63, 0), NEAR, UP, (2.8, 4.0, 2.8), "eye")
    chain(f, ((-38, 76, 1), (-41, 60, 1), (-37, 45, 1)), 3.4, 3.4, "collar", 7.0, step=5.0)
    chain(f, ((-30, 66, 1), (4, 65, 1), (38, 60, 1), (66, 52, 1), (78, 48, 1)), 3.0, 3.0, "folded wing", 6.0, step=5.2)
    chain(f, ((-64, 72, 0), (-80, 81, 0), (-96, 82, 0), (-108, 76, 0)), 2.2, 1.8, "feeler", 3.0, step=5.2)
    chain(f, ((-58, 76, 0), (-70, 92, 0), (-86, 101, 0), (-104, 101, 0)), 2.2, 1.8, "feeler", 3.0, step=5.2)
    chain(f, ((16, 50, 5), (32, 72, 5), (50, 98, 5)), 9.5, 4.6, "thigh of the jumping leg", 6.0, step=5.2)
    chain(f, ((53, 97, 5), (64, 66, 5), (76, 30, 5)), 3.4, 3.0, "shin of the jumping leg", 4.0, step=5.2)
    chain(f, ((77, 27, 5), (90, 25, 5)), 3.0, 2.6, "foot", 4.0, step=5.0)
    chain(f, ((-10, 40, 3), (-2, 50, 4), (8, 28, 4), (16, 26, 4)), 3.0, 2.6, "middle leg", 4.0, step=5.0)
    chain(f, ((-44, 41, 3), (-60, 40, 4), (-66, 26, 4), (-76, 24, 4)), 3.4, 2.8, "front leg", 4.0, step=5.0)
    cx, cy, R = 4, -58, 54
    ringof(f, cx, cy, R, "round frame", 4.4, 12.0, 6.2)
    chain(f, ((-72, 21, 0), (-46, -28, 0)), 2.0, 2.0, "line of the closer look", 2.4, step=5.4)
    chain(f, ((-56, 30, 0), (-20, -7, 0)), 2.0, 2.0, "line of the closer look", 2.4, step=5.4)
    leg = [(45, -28), (30, -20), (14, -17), (3, -21), (-2, -32), (-4, -48), (-4, -66), (-1, -84), (1, -104)]
    leg2 = [(48, -46), (34, -39), (28, -42), (27, -56), (24, -72), (19, -88), (16, -105)]
    chain(f, [(x, y, 0) for x, y in leg], 4.6, 4.6, "front leg at the knee", 10.0, step=5.2)
    chain(f, [(x, y, 0) for x, y in leg2], 4.6, 4.6, "front leg at the knee", 10.0, step=5.2)
    ear = [(11 + 7.6 * math.cos(t), -58 + 15 * math.sin(t)) for t in np.linspace(0, TAU, 15)[:-1]]
    rim(f, ear, "rim of the ear", 3.4, 8.0, step=4.6)
    for j in range(5):
        for i in range(2):
            f.plate(at(8.9 + 4.4 * i, -67 + 4.6 * j, 1), NEAR, UP, (3.9, 2.4, 4.2), "thin skin of the ear")
    for q in range(3):
        r = 20 + 9.5 * q
        chain(f, [(6 - r * math.cos(a), -58 + r * math.sin(a), 0) for a in np.linspace(-0.62, 0.62, 5)], 2.8, 2.8, "sound", 5.0, step=5.0)
    for x, y in ((29, -78), (32, -65), (26, -92)):
        chain(f, ((x - 2, y, 0), (x + 5, y - 5, 0)), 2.2, 1.8, "bristle", 3.0, step=4.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HearsWithItsKnees": (hears_with_its_knees, "A cricket, and one of its front legs very large with the little drum of its ear just under the knee.", "Bends down to listen. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
