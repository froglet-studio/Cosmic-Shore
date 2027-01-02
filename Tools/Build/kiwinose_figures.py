#!/usr/bin/env python3
"""A kiwi with its bill in the ground, and the tip of the bill very large: the nostrils are at the very end, just above a worm."""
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



def smells_with_the_far_end():
    """How a kiwi finds a worm in the dark: above, the bird side on, facing right, a round body all shaggy strokes, no wing, no tail, thick legs, a small round head bent low and a very long thin bill stuck in the ground; below, the tip of that bill very large in a round frame, two long halves closed together, coming down into the soil from the upper left, an open nostril near its very end, two curls of scent rising to it from a fat ringed worm that lies in the soil below; two lines lead from the bird's bill to the frame."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * 8, *a, **k)
    # the bird
    bx, by = -30, 62
    for r, n, off in ((25, 17, 0.0), (15, 11, 0.3), (6, 5, 0.0)):
        for i in range(n):
            a = TAU * i / n + off
            p = (bx + r * 1.16 * math.cos(a), by + r * 0.92 * math.sin(a))
            d = W.unit(UP * (-0.9 + 0.25 * math.sin(a)) - RIGHT * 0.62)
            f.plate(at(p[0], p[1], 5 - r * 0.2), NEAR, d, (6.0, 5.0, 11.0), "shaggy feather")
    chain(f, ((-6, 66, 0), (6, 62, 0), (13, 56, 0)), 13.0, 9.0, "neck", 7.0, step=5.0)
    ringof(f, 19, 51, 6.6, "head", 5.0, 8.0, 4.4)
    f.plate(at(20, 52, 0), NEAR, UP, (2.6, 3.0, 2.6), "small eye")
    chain(f, ((26, 45, 0), (38, 30, 0), (47, 14, 0)), 3.6, 2.2, "long bill", 4.0, step=4.8)
    for x, t in ((-34, 0), (-20, 5)):
        chain(f, ((x, 40, -2 + t), (x + 7, 30, -2 + t), (x + 2, 21, -2 + t)), 6.4, 4.6, "thick leg", 6.0, step=4.8)
        chain(f, ((x + 1, 18, t), (x + 16, 17.4, t)), 3.6, 2.6, "toes", 5.0, step=4.8)
    chain(f, [(x, 13 + (1.2 if (x // 6) % 2 else 0), 0) for x in range(-76, 40, 6)], 5.0, 5.0, "ground", 14.0, step=5.6)
    chain(f, ((54, 13, 0), (80, 13, 0)), 5.0, 5.0, "ground", 14.0, step=5.6)
    # the tip of the bill, very large
    cx, cy, R = 0, -64, 48
    ringof(f, cx, cy, R, "round frame", 4.6, 12.0, 6.2)
    chain(f, ((43, 8, 2), (28, -17, 2)), 1.8, 1.8, "line of the closer look", 2.4, step=4.8)
    chain(f, ((52, 7, 2), (49, -44, 2)), 1.8, 1.8, "line of the closer look", 2.4, step=4.8)
    chain(f, [(*p, 0) for p in ((-26, -29), (-6, -36), (12, -47), (25, -62), (28, -74), (22, -79))], 5.6, 5.6, "upper half of the bill", 9.0, step=5.2)
    chain(f, [(*p, 0) for p in ((-36, -45), (-16, -53), (0, -64), (12, -76))], 5.6, 5.6, "upper half of the bill", 9.0, step=5.2)
    chain(f, [(*p, 0) for p in ((-42, -56), (-22, -64), (-6, -76), (3, -86))], 7.0, 4.6, "lower half of the bill", 9.0, step=5.2)
    ringof(f, 15, -65, 5.6, "nostril", 3.4, 9.0, 3.8)
    chain(f, ((-26, -39, 0), (-8, -46, 0), (7, -57, 0)), 3.0, 3.0, "air pipe", 4.0, step=4.8)
    for i in range(9):
        a = i / 8
        h = 9.0 - 3.6 * abs(2 * a - 1) ** 3
        f.plate(at(-22 + 46 * a, -99 + 3 * math.sin(a * 5.4), 0), NEAR, RIGHT, (h, 8.0, 5.2), "ring of the worm")
    for x, s in ((16, 1), (27, -1)):
        chain(f, [(x + 2.4 * s * math.sin(q * 1.5), -92 + q * 3.2, 4) for q in range(5)], 1.8, 1.8, "scent", 2.4, step=3.8)
    del f.plate
    lit(f, clear=7.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SmellsWithTheFarEnd": (smells_with_the_far_end, "A kiwi with its bill in the ground, and the tip of the bill very large: the nostrils are at the very end, just above a worm.", "Every other bird keeps its nose near its eyes. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
