#!/usr/bin/env python3
"""A pistol shrimp's claw cocked and snapped: a jet, a bubble that bursts with a flash, and a fish knocked over."""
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


def claw(f, ox, oy, gap):
    """A pistol shrimp's great claw side on, pointing right: a swollen hand with a fixed finger below, and a thumb hinged on top, raised gap degrees."""
    H = [(-40, -6), (-38, 12), (-24, 20), (-6, 19), (4, 10), (8, 3), (24, 0), (36, 2), (35, -6), (18, -14), (-6, -19), (-28, -18)]
    shape(f, H, ox, oy, 1.0, "great claw", 7.0, 4.2)
    t = math.radians(gap)
    T = [(0, -2), (2, 7), (14, 9), (28, 7), (37, 1), (34, -3), (20, 0), (10, -2)]
    shape(f, [(2 + x * math.cos(t) - y * math.sin(t), 11 + x * math.sin(t) + y * math.cos(t)) for x, y in T], ox, oy, 1.0, "thumb", 5.0, 3.6)
    chain(f, ((ox - 40, oy + 2, 0), (ox - 54, oy - 4, 0), (ox - 62, oy - 16, 0)), 9.0, 7.0, "arm", 8.0, step=4.6)


def louder_than_it_looks():
    """How a pistol shrimp shoots, in two pictures one over the other: above, its one great claw side on with the thumb cocked wide open; below, the claw snapped shut, a jet of water shot forward from it as three long streaks, a bubble at the end of the jet with rays of light all round it, and beyond it a small fish tipped over, stunned; at the upper right the whole small shrimp, one claw as big as its body."""
    f = Figure()
    claw(f, -40, 52, 72)
    claw(f, -40, -44, 4)
    for y, a, b in ((-42, 6, 26), (-48, 4, 24), (-36, 8, 24)):
        chain(f, ((a, y, 0), (b, y, 0)), 2.6, 2.2, "jet", 3.0, step=5.0)
    bx, by = 46.0, -42.0
    rim(f, [(bx + 9.5 * math.cos(TAU * i / 14), by + 9.5 * math.sin(TAU * i / 14)) for i in range(14)], "bubble", 3.2, 6.0, step=4.2)
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(bx, by) + d * (18.5 + 1.5 * (i % 2)), NEAR, d, (2.6, 3.0, 9.0 if i % 2 else 6.0), "flash")
    t = math.radians(118)
    F = [(-14, 0), (-8, 6), (2, 7.4), (10, 4), (14, 0), (10, -4), (2, -7), (-8, -5)]
    R = lambda x, y: (x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t))
    e = R(8, 1.6)
    beast(f, 84, -44, [R(x, y) for x, y in F], "stunned fish", e, 2.2, 2.8, 1.0)
    for s in (-1, 1):
        a, b = R(-13, 0), R(-22, 7 * s)
        chain(f, ((84 + a[0], -44 + a[1], 0), (84 + b[0], -44 + b[1], 0)), 3.4, 4.0, "tail of the fish", 3.0, step=3.6)
    # the whole shrimp
    X, Y = 56.0, 44.0
    for i in range(8):
        a = math.radians(100 + 17 * i)
        d = RIGHT * -math.sin(a) + UP * math.cos(a)
        f.plate(at(X + 14 + 26 * math.cos(a) * 1.25, Y - 6 + 22 * math.sin(a)), NEAR, d, (15.0 - 1.0 * i, 9.0, 6.6), "ring of the shrimp")
    for s in (-1, 0, 1):
        f.plate(at(X - 8 + 5 * s, Y - 28 - 2 * abs(s)), NEAR, W.unit(-UP + RIGHT * 0.5 * s), (4.0, 3.0, 11.0), "tail fan")
    shape(f, [(X + x, Y + y) for x, y in ((10, 6), (10, 23), (24, 26), (38, 18), (44, 12), (34, 4), (22, 2))], 0, 0, 1.0, "head and back", 5.0, 3.6, holes=((X + 33, Y + 15, 2.4),))
    shape(f, [(X + x, Y + y) for x, y in ((30, -2), (34, 5), (46, 5), (58, 0), (57, -5), (46, -4), (56, -10), (42, -13), (32, -10))], 0, 0, 1.0, "its one great claw", 5.0, 3.4)
    for i in range(4):
        chain(f, ((X + 14 + 5 * i, Y + 1, 3), (X + 9 + 6 * i, Y - 10, 3), (X + 11 + 6 * i, Y - 20, 3)), 2.2, 1.6, "leg", 2.4, step=4.4)
    for y in (30, 38):
        chain(f, ((X + 38, Y + 19, 0), (X + 48, Y + y - 4, 0), (X + 60, Y + y - 6, 0)), 1.8, 1.4, "feeler", 2.2, step=4.6)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LouderThanItLooks": (louder_than_it_looks, "A pistol shrimp's claw cocked and snapped: a jet, a bubble that bursts with a flash, and a fish knocked over.", "It has never had to say anything twice. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
