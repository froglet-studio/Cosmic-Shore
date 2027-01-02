#!/usr/bin/env python3
"""A cob of maize, and one grain cut open very large: a little plant beside a great store of starch."""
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



def lunch_packed_by_its_mother():
    """What is in a grain of maize: above, a cob lying on its side with its rows of grains, half out of its husk leaves, silk at the tip; below, in a round frame, one grain very large and cut open: broad at the top and narrow at the foot, a thick skin round it, a great store of starch in blocks, and low at the left the small young plant with its shoot pointing up and its root pointing down."""
    f = Figure()
    for j, y in enumerate((-18, -9, 0, 9, 18)):
        for i in range(12):
            x = 34 - 9.2 * i + (4.6 if j % 2 else 0)
            h = 24 * math.sqrt(max(0.0, 1 - max(0.0, (-x - 20) / 50) ** 2))
            if abs(y) < h:
                f.plate(at(x, 72 + y, 0), NEAR, RIGHT, (7.2, 10.0, 7.6), "grain")
    for s in (-1, 1):
        chain(f, ((62, 72 + 6 * s, 0), (44, 72 + 24 * s, 0), (20, 72 + 33 * s, 0), (-6, 72 + 32 * s, 0), (-30, 72 + 40 * s, 0)), 8.0, 3.0, "husk leaf", 6.0, step=5.4)
        chain(f, ((62, 72 + 3 * s, 0), (50, 72 + 12 * s, 0), (42, 72 + 18 * s, 0)), 4.0, 3.0, "husk leaf", 5.0, step=5.2)
    chain(f, ((58, 72, 0), (72, 73, 0), (86, 70, 0)), 9.0, 8.0, "stalk", 8.0, step=5.6)
    for k in range(4):
        q = -0.5 + k / 3
        chain(f, ((-76, 72 + 6 * q, 0), (-88, 72 + 15 * q, 0), (-98, 70 + 30 * q, 0)), 1.8, 1.4, "silk", 2.4, step=4.8)
    cx, cy, R = 0, -62, 55
    ringof(f, cx, cy, R, "round frame", 4.4, 12.0, 6.2)
    chain(f, ((-22, 42, 0), (-46, -24, 0)), 2.0, 2.0, "line of the closer look", 2.4, step=5.4)
    chain(f, ((22, 42, 0), (46, -24, 0)), 2.0, 2.0, "line of the closer look", 2.4, step=5.4)
    G = [(-9, -108), (-22, -92), (-33, -70), (-36, -48), (-28, -32), (-14, -27), (0, -30), (14, -27), (28, -32), (36, -48), (33, -70), (22, -92), (9, -108)]
    rim(f, G, "skin of the grain", 5.0, 10.0, step=5.4)
    rim(f, [(-7, -99), (-18, -86), (-25, -70), (-22, -56), (-12, -58), (-4, -72), (0, -88)], "young plant's room", 3.0, 8.0, step=4.8)
    chain(f, ((-13, -78, 0), (-15, -70, 0), (-16, -62, 0)), 5.6, 3.0, "shoot", 6.0, step=4.6)
    chain(f, ((-12, -82, 0), (-9, -89, 0), (-7, -95, 0)), 4.2, 2.6, "root", 6.0, step=4.4)
    for x in range(-27, 28, 9):
        for y in range(-98, -34, 9):
            edge = float(np.interp(y, [-108, -92, -70, -48, -32], [9, 22, 33, 36, 28])) - 7
            if abs(x) < edge and x > float(np.interp(y, [-99, -88, -72, -58, -50], [0, 7, 4, -5, -40])):
                f.plate(at(x, y, 0), NEAR, UP, (7.0, 9.0, 7.0), "starch")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LunchPackedByItsMother": (lunch_packed_by_its_mother, "A cob of maize, and one grain cut open very large: a little plant beside a great store of starch.", "Enough to get out of the ground on. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
