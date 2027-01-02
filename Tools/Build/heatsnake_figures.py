#!/usr/bin/env python3
"""How a rattlesnake finds a mouse in the dark: a pit before each eye that feels its warmth."""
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

def sees_you_are_warm():
    """How a rattlesnake finds a mouse in the dark: at the left the snake's head side on, large, facing right, mouth shut, forked tongue out, a slit eye and in front of it a deep round pit; its neck runs down to a coil with a rattle; three broken lines run from the
    pit to a mouse sitting at the lower right, all filled in, with two rings of warmth round it; a thin moon and stars above."""
    f = Figure()
    # head
    ox, oy = -50.0, 30.0
    H = [(-40, 4), (-34, 20), (-20, 27), (-4, 26), (12, 20), (28, 15), (42, 8), (46, 0), (42, -7), (24, -9), (6, -10), (-10, -13), (-26, -14), (-38, -8)]
    M = [(x, -2.2 + 0.05 * (x - 20), 1.7) for x in np.arange(-14, 42, 2.4)]
    shape(f, H, ox, oy, 1.0, "head of the snake", 1.0, 3.3, holes=[(4, 12, 6.0), (24, 6, 4.4)] + M)
    f.plate(at(ox + 4, oy + 12, 3), NEAR, UP, (2.0, 4.0, 7.6), "slit of the eye")
    rim(f, [(ox + 24 + 5.0 * math.cos(TAU * i / 10), oy + 6 + 5.0 * math.sin(TAU * i / 10)) for i in range(10)], "lip of the pit", 1.8, 4.0, z=3, step=3.0)
    chain(f, ((ox + 47, oy - 3, 0), (ox + 56, oy - 5, 0)), 1.8, 1.8, "tongue", 2.4, step=4.0)
    for s in (-1, 1):
        chain(f, ((ox + 56, oy - 5, 0), (ox + 63, oy - 5 + 4.5 * s, 0)), 1.4, 1.2, "fork of the tongue", 2.4, step=4.0)
    # neck and coil
    N = []
    for i in range(25):
        q = i / 24
        a = math.radians(95 + 150 * q)
        N.append((ox - 26 + 25 * math.cos(a) * 0.86 + 12 * q * q, oy - 23 + 27 * math.sin(a), -3))
    N += [(-55, -25, -3), (-47, -34, -3), (-46, -46, -3)]
    chain(f, N, 17.0, 17.0, "neck", 9.0, step=4.4)
    for w, y in ((46, -84), (38, -70)):
        for i in range(17):
            a = math.pi * (1 + (i + 0.5) / 17)
            d = W.unit(-RIGHT * w * math.sin(a) + UP * 9 * math.cos(a))
            f.plate(at(-46 + w * math.cos(a), y + 9 * math.sin(a), -9 * math.sin(a)), NEAR, d, (12.0, 6.0, w * math.pi / 17 * 0.72 + 1.2), "coil")
    for i in range(24):
        a = TAU * i / 24
        d = W.unit(-RIGHT * 27 * math.sin(a) + UP * 8 * math.cos(a))
        f.plate(at(-46 + 27 * math.cos(a), -54 + 8 * math.sin(a), -8 * math.sin(a)), NEAR, d, (9.0 if math.sin(a) < 0.2 else 5.0, 6.0, 5.6), "top of the coil")
    chain(f, ((0, -86, 0), (7, -80, 0), (10, -70, 0), (10, -60, 0)), 7.0, 5.0, "tail", 6.0, step=4.6)
    for i in range(5):
        f.plate(at(10.4 + 0.3 * i, -54 + 4.2 * i, 0), NEAR, UP, (7.4 - 0.8 * i, 6.0, 3.4), "rattle")
    # mouse
    mx, my = 62.0, -52.0
    B = [(-24, -2), (-19, 6), (-10, 11), (0, 14), (10, 16), (21, 11), (26, 1), (25, -10), (17, -15), (-6, -15), (-12, -8)]
    shape(f, B, mx, my, 1.0, "warm mouse", 5.0, 3.2, holes=((-14, 3, 2.6),))
    rim(f, [(mx - 6 + 6 * math.cos(TAU * i / 12), my + 17 + 6.4 * math.sin(TAU * i / 12)) for i in range(12)], "ear of the mouse", 2.6, 4.0, step=3.6)
    chain(f, ((mx + 25, my - 11, 0), (mx + 36, my - 14, 0), (mx + 40, my - 6, 0)), 2.4, 1.4, "tail of the mouse", 2.6, step=4.4)
    for r in (39, 52):
        m = round(TAU * r / 9)
        for i in range(m):
            a = TAU * i / m
            x, y = mx + 2 + r * math.cos(a), my + 2 + r * 0.86 * math.sin(a)
            if x < 20 and y < -40 or y < -92:
                continue
            f.plate(at(x, y), NEAR, UP * math.cos(a) - RIGHT * math.sin(a), (1.8, 2.4, 4.6), "ring of warmth")
    # lines
    for e in (-9, 0, 9):
        chain(f, ((ox + 31, oy + 6 + e * 0.25, 2), (mx - 26 + 0.6 * e, my + 14 + e, 2)), 1.6, 1.6, "warmth felt by the pit", 2.4, step=8.0)
    P = [(12 * math.cos(math.radians(d)), 12 * math.sin(math.radians(d))) for d in range(60, 301, 24)] + [(4.4 + 10 * math.cos(math.radians(d)), 10 * math.sin(math.radians(d))) for d in range(280, 79, -25)]
    rim(f, [(60 + x, 60 + y) for x, y in P], "moon", 2.6, 4.0, step=4.0)
    for x, y in ((24, 66), (88, 44), (36, 40)):
        for a in range(4):
            a = math.pi / 4 + a * math.pi / 2
            f.plate(at(x + 3.2 * math.cos(a), y + 3.2 * math.sin(a)), NEAR, RIGHT * math.cos(a) + UP * math.sin(a), (1.6, 2.4, 5.0), "star")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SeesYouAreWarm": (sees_you_are_warm, "How a rattlesnake finds a mouse in the dark: a pit before each eye that feels its warmth.", "Switching off the lamp was not the clever move the mouse thought. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
