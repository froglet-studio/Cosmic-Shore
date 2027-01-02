#!/usr/bin/env python3
"""A snail at a leaf, and its tongue very large: a ribbon that runs like a belt, covered in rows of small bent teeth."""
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



def ten_thousand_teeth():
    """What a snail eats with, in two parts: above, the snail side on, facing left, coiled shell, two long eye stalks and two short feelers, its mouth down on the notched edge of a leaf; below, in a round frame, its tongue very large: a broad ribbon curling over at the top like a belt over a wheel, covered from side to side in rows of small pointed teeth, all bent the same way."""
    f = Figure()
    chain(f, ((-58, 44, 0), (-50, 34, 0), (-20, 30, 0), (20, 30, 0), (52, 30, 0), (76, 27, 0)), 10.0, 4.6, "foot", 9.0, step=5.2)
    chain(f, ((-46, 38, 0), (-54, 54, 0), (-58, 62, 0)), 11.0, 9.0, "neck", 9.0, step=5.0)
    for x, y in ((-72, 86), (-60, 90)):
        chain(f, ((-59, 66, 1), (0.5 * (x - 59) - 0, 0.5 * (y + 66), 1), (x, y, 1)), 2.6, 2.2, "eye stalk", 3.0, step=4.6)
        f.plate(at(x, y + 3, 1), NEAR, UP, (4.6, 4.6, 4.6), "eye")
    for q in (0, 1):
        chain(f, ((-64, 56 - 5 * q, 1), (-73, 53 - 6 * q, 1)), 2.0, 1.6, "short feeler", 2.4, step=4.4)
    P = []
    for i in range(52):
        a = -1.9 + 0.30 * i
        r = 38 * math.exp(-0.047 * i)
        P.append((12 + r * math.cos(a) * 1.02, 70 + r * math.sin(a), 3 + 0.12 * i))
    chain(f, P, 9.5, 3.4, "coiled shell", 9.0, step=5.0)
    rim(f, [(-66, 40), (-74, 46), (-78, 38), (-84, 42), (-96, 34), (-92, 18), (-74, 10), (-52, 16), (-46, 24), (-56, 28), (-58, 34), (-66, 32)], "bitten leaf", 3.2, 4.0, step=4.6)
    # the tongue
    cx, cy, R = 10, -52, 58.0
    ringof(f, cx, cy, R, "round frame", 5.0, 13.0)
    for a, b in (((-52, 30), (cx - 50, cy + 32)), ((-42, 28), (cx + 6, cy + 59))):
        chain(f, ((a[0], a[1], 7), (b[0], b[1], 7)), 1.6, 1.6, "line of the closer look", 2.0, step=5.8)
    # a belt, running up the face then over a wheel at the top and down behind
    for r in range(6):
        y = cy + 30 - 13.4 * r
        for i in range(5):
            x = cx + 13.0 * (i - 2) + (3.0 if r % 2 else -3.0)
            k = 1.15 if i == 2 else 0.95
            f.plate(at(x, y, 3), W.unit(NEAR + UP * 0.35), UP, (8.4 * k, 3.6, 4.4), "small bent tooth")
            f.plate(at(x - 0.6, y - 5.0 * k, 5), W.unit(NEAR + UP * 0.6), W.unit(UP * -1 + NEAR * 0.5), (5.0 * k, 3.2, 5.0), "small bent tooth")
            f.plate(at(x - 1.2, y - 9.4 * k, 8), W.unit(NEAR + UP * 0.8), W.unit(UP * -1 + NEAR * 0.7), (2.4, 2.8, 4.4), "small bent tooth")
    for k in range(5):
        chain(f, ((cx - 36, cy + 38 + 0.5 * k, -4 - 5 * k), (cx + 36, cy + 38 + 0.5 * k, -4 - 5 * k)), 4.4, 4.4, "ribbon turning over", 4.0, step=6.0) if k in (0, 2, 4) else None
    for s in (-1, 1):
        chain(f, ((cx + 33 * s, cy - 40, -2), (cx + 36 * s, cy - 4, -2), (cx + 33 * s, cy + 28, -6)), 3.6, 3.6, "edge of the ribbon", 8.0, step=5.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TenThousandTeeth": (ten_thousand_teeth, "A snail at a leaf, and its tongue very large: a ribbon that runs like a belt, covered in rows of small bent teeth.", "When the front ones wear out, the next row moves up. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
