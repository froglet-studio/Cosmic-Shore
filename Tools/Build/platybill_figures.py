#!/usr/bin/env python3
"""How a platypus finds its dinner: eyes shut under the water, and a bill that feels the sparks of a shrimp's muscles."""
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


def eyes_shut_ears_shut():
    """How a platypus finds its dinner: the platypus swimming down to the right under the water, seen from the side, a wide flat bill, eye shut to a line, webbed forefeet spread, a broad flat tail; on the stony bed in front of the bill a shrimp half behind a stone, with rings of small tiles going out from it and touching the bill, which is dotted with small holes."""
    f = Figure()
    t = math.radians(-27)
    R = lambda x, y: (-14 + x * math.cos(t) - y * math.sin(t), 22 + x * math.sin(t) + y * math.cos(t))
    B = [(34, 8), (28, 15), (14, 20), (-10, 23), (-34, 18), (-50, 9), (-60, 11), (-78, 13), (-92, 9), (-95, 0), (-92, -8), (-78, -10), (-60, -8), (-48, -8), (-30, -15), (-8, -17), (14, -13), (28, -7), (34, -3)]
    shape(f, [R(x, y) for x, y in B], 0, 0, 1.0, "platypus", 1.0, 3.8, holes=tuple((*R(18 + 1.9 * i, 8 - 0.5 * i * (i - 4) * -0.5), 1.7) for i in range(5)))
    P = [(35, 8), (44, 9), (56, 10), (65, 7), (68, 2), (65, -3), (54, -5), (42, -5), (35, -3)]
    shape(f, [R(x, y) for x, y in P], 0, 0, 1.0, "bill", 1.0, 2.6, holes=tuple((*R(x, y), 1.5) for x, y in ((43, 2.4), (49, 5.4), (49, -0.6), (55, 2.4), (61, 4.6), (61, 0.2))))
    for (x, y), a0, n, L in (((10, -12), -128, 6, 23), ((12, 18), 62, 5, 17), ((-42, -10), -150, 5, 17)):
        p = R(x, y)
        for i in range(n):
            a = t + math.radians(a0 + 15 * (i - (n - 1) / 2))
            d = RIGHT * math.cos(a) + UP * math.sin(a)
            for m in range(3):
                f.plate(at(p[0], p[1], 6) + d * L * (m + 0.7) / 3, NEAR, d, (2.4 + 1.5 * m, 3.0, L / 3 * 0.92), "webbed foot")
            f.plate(at(p[0], p[1], 6) + d * (L * 1.12 + 1), NEAR, d, (1.6, 2.6, 5.0), "claw")
    # the bed
    for i in range(35):
        x = -100 + 5.9 * i
        f.plate(at(x, -84 + 1.6 * math.sin(i * 1.1)), NEAR, RIGHT, (6.5, 15.0, 5.7), "bed of the stream")
    for ox, oy, r, sd in ((-74, -68, 13, 1.0), (-40, -72, 9, 2.6), (88, -68, 14, 4.0), (10, -74, 7, 0.5)):
        shape(f, [(ox + r * (1.15 + 0.1 * math.sin(sd + 2 * i)) * math.cos(TAU * i / 12), oy + r * 0.85 * math.sin(TAU * i / 12)) for i in range(12)], 0, 0, 1.0, "stone", 3.0, 4.6)
    # the shrimp
    ox, oy = 62, -62
    chain(f, [(ox + x, oy + y, 4) for x, y in ((-15, 2), (-8, 6), (0, 7), (8, 4), (13, -2), (14, -9))], 9.5, 5.0, "shrimp", 7.0, step=3.6)
    for a in (-60, -88, -116):
        d = RIGHT * math.cos(math.radians(a)) + UP * math.sin(math.radians(a))
        f.plate(at(ox + 15, oy - 12, 4) + d * 4, NEAR, d, (3.2, 2.6, 8.0), "tail fan")
    for i in range(5):
        chain(f, ((ox - 10 + 4.4 * i, oy + 1, 5), (ox - 12 + 4.4 * i, oy - 9, 5)), 1.8, 1.4, "leg of the shrimp", 2.4, step=4.4)
    chain(f, ((ox - 16, oy + 4, 5), (ox - 26, oy + 9, 5), (ox - 32, oy + 5, 5)), 1.8, 1.2, "feeler", 2.4, step=4.4)
    for k, r in enumerate((27, 38, 49)):
        n = 6 + 2 * k
        for i in range(n):
            a = math.radians(96 + 66 * i / (n - 1))
            d = RIGHT * math.cos(a) + UP * math.sin(a)
            f.plate(at(ox - 2, oy + 2, 3) + d * r, NEAR, W.unit(RIGHT * -math.sin(a) + UP * math.cos(a)), (2.4, 3.0, 4.4), "ring of electricity")
    for x, y, r in ((36, 70, 3.6), (46, 84, 4.6), (30, 92, 3.4)):
        rim(f, [(x + r * math.cos(TAU * i / 9), y + r * math.sin(TAU * i / 9)) for i in range(9)], "bubble", 2.0, 3.4, step=2.6)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "EyesShutEarsShut": (eyes_shut_ears_shut, "How a platypus finds its dinner: eyes shut under the water, and a bill that feels the sparks of a shrimp's muscles.", "The shrimp only twitched. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
