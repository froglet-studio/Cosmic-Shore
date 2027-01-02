#!/usr/bin/env python3
"""A violet, and its ripe pod very large, open in three boats full of seeds that are shot out as the boats dry."""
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



def pinched_out():
    """How a violet throws its seeds: above, a violet with one flower nodding on a hooked stem and two heart-shaped leaves; below, in a round frame, its ripe pod seen from over it, open in three narrow boats like a star with three points, a row of round seeds in each boat, and three seeds shot out between them with streaks behind."""
    f = Figure()
    fx, fy = -20, 84
    for a, r, w in ((1.05, 17, 7), (2.09, 17, 7), (0.1, 16, 6.5), (3.04, 16, 6.5), (-1.57, 20, 10)):
        u, v = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        P = [np.array((fx, fy)) + u * p * r + v * q * w for p, q in ((0.28, 0), (0.6, 0.8), (1.0, 0.9), (1.25, 0), (1.0, -0.9), (0.6, -0.8))]
        shape(f, [(float(p[0]), float(p[1])) for p in P], 0, 0, 1.0, "petal", 1.0, 4.4)
    chain(f, ((fx + 6, fy + 2, -8), (fx + 18, fy + 24, -8), (fx + 32, fy + 18, -8), (fx + 34, fy - 6, -6), (fx + 28, fy - 34, -4), (fx + 22, fy - 58, 0)), 3.2, 3.2, "hooked stem", 4.0, step=5.0)
    for s, lx, ly in ((-1, -66, 40), (1, 58, 44)):
        H = [(0, -20), (-14, -8), (-21, 5), (-18, 16), (-9, 19), (0, 11), (9, 19), (18, 16), (21, 5), (14, -8)]
        t = -s * 0.75
        rim(f, [(lx + x * math.cos(t) - y * math.sin(t), ly + x * math.sin(t) + y * math.cos(t)) for x, y in H], "heart leaf", 4.0, 6.0, step=5.0)
        for q in (-9, 0, 9):
            chain(f, ((lx + q * math.cos(t) * 0.3, ly + q * math.sin(t) * 0.3 - 2, 0), (lx + q * math.cos(t) - 9 * math.sin(t), ly + q * math.sin(t) + 9 * math.cos(t), 0)), 2.2, 2.0, "vein", 3.0, step=4.6)
        chain(f, ((lx - s * 13, ly - 19, 0), (lx - s * 30, 20, 0), (5 + s * 3, 22, 0)), 3.0, 3.0, "leaf stalk", 4.0, step=5.0)
    cx, cy, R = 0, -58, 54
    ringof(f, cx, cy, R, "round frame", 4.4, 12.0, 6.2)
    for i in range(3):
        a = math.pi / 2 + TAU * i / 3
        u, v = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        P = [np.array((cx, cy - 2)) + u * p + v * q for p, q in ((5, 0), (12, 7.5), (24, 9), (36, 5.5), (43, 0), (36, -5.5), (24, -9), (12, -7.5))]
        rim(f, [(float(p[0]), float(p[1])) for p in P], "boat of the pod", 4.0, 10.0, step=5.0)
        for r in (14, 21, 28, 35):
            p = np.array((cx, cy - 2)) + u * r
            f.plate(at(p[0], p[1], 2), NEAR, RIGHT * v[0] + UP * v[1], (4.6, 6.0, 4.6), "seed")
        b = a + math.pi / 3
        c, s = math.cos(b), math.sin(b)
        for o in (-4, 4):
            chain(f, ((cx + 14 * c - o * s, cy - 2 + 14 * s + o * c, 0), (cx + 25 * c - o * s, cy - 2 + 25 * s + o * c, 0)), 2.0, 2.0, "streak", 3.0, step=4.8)
        ringof(f, cx + 34 * c, cy - 2 + 34 * s, 3.9, "seed in the air", 3.4, 6.0, 3.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "PinchedOut": (pinched_out, "A violet, and its ripe pod very large, open in three boats full of seeds that are shot out as the boats dry.", "Squeezed like a pip between two fingers. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
