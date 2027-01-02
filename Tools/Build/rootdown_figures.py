#!/usr/bin/env python3
"""A sprouting bean upright and turned on its side, and the tip of each root very large: grains of starch lie on whatever wall is lowest."""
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



def starch_falls_first():
    """How a root finds down, in two pictures side by side, each a sprouting bean with two small leaves above and the tip of its root very large in a round frame below: at the left the bean's root hangs straight down, and in the frame the cells of the tip have their heavy grains of starch lying in a heap on their floors; at the right the bean has been turned on its side, its root goes out level and then begins to bend down, and in the frame the root points to the right, its cells lying on their sides, and the grains have rolled to what is now the lowest wall."""
    f = Figure()
    for s in (-1, 1):
        X = 56 * s
        # the bean
        rim(f, [(X + x - (16 if s > 0 else 0), 74 + y) for x, y in ((-20, 0), (-14, 12), (0, 15), (14, 12), (20, 0), (12, -9), (0, -5), (-12, -9))], "bean", 4.2, 10.0, step=4.8)
        chain(f, ((X, 68, 3), (X + 1, 54, 2), (X, 38, 0), (X, 24, 0)) if s < 0 else ((X + 2, 72, 3), (X + 18, 73, 2), (X + 32, 71, 0), (X + 42, 64, 0), (X + 45, 52, 0), (X + 45, 40, 0)), 4.6, 3.0, "root", 5.0, step=5.0)
        P = ((X, 88), (X - 1, 100), (X, 110)) if s < 0 else ((X - 36, 76), (X - 46, 80), (X - 48, 92))
        chain(f, [(x, y, 2) for x, y in P], 3.6, 3.2, "shoot", 4.6, step=4.6)
        lx, ly = P[-1]
        for q in (-1, 1):
            rim(f, [(lx, ly), (lx + 7 * q, ly + 9), (lx + 18 * q, ly + 11), (lx + 14 * q, ly + 2)], "first leaf", 2.8, 4.0, step=4.2)
        # the tip, very large
        cx, cy, R, n = X, -42, 46.0, 46
        for i in range(n):
            a = TAU * i / n
            d = RIGHT * math.cos(a) + UP * math.sin(a)
            f.plate(at(cx, cy) + d * R, NEAR, np.cross(d, NEAR), (4.4, 12.0, TAU * R / n * 0.93), "round frame")
        def T(u, v):
            """Along the root (v toward its tip) into the frame: down at the left, to the right at the right."""
            return (cx + u, cy - v) if s < 0 else (cx + v, cy + u)
        rim(f, [T(*q) for q in ((-25, -34), (-25, 6), (-19, 24), (-8, 36), (8, 36), (19, 24), (25, 6), (25, -34))], "tip of the root", 3.4, 10.0, step=4.8, closed=False)
        for k in (-1, 1):
            for j in range(2):
                u0, v0 = 10.5 * k, -19 + 28 * j
                C = [T(u0 - 8.5, v0 - 12.5), T(u0 + 8.5, v0 - 12.5), T(u0 + 8.5, v0 + 12.5), T(u0 - 8.5, v0 + 12.5)]
                rim(f, C, "cell of the root's tip", 2.2, 9.0, step=4.4)
                x, y = T(u0, v0)
                low = min(q[1] for q in C)
                half = max(q[0] for q in C) - x - 4.4
                for i in range(3 if s < 0 else 5):
                    f.plate(at(x - half + 2 * half * (i + 0.5) / (3 if s < 0 else 5), low + 4.2, 0), NEAR, W.unit(UP + RIGHT * math.sin(i)), (3.8, 7.0, 3.8), "grain of starch")
                for i in range(3):
                    f.plate(at(x - 3.6 + 3.6 * i, low + 8.6, 0), NEAR, W.unit(UP + RIGHT * math.cos(i)), (3.6, 7.0, 3.6), "grain of starch") if s < 0 or i < 2 else None
        a, b = ((X, 22), (cx, cy + R + 4)) if s < 0 else ((X + 45, 36), (cx + 30, cy + R - 4))
        chain(f, ((a[0] - 3, a[1], 0), (b[0] - 20, b[1] - 2, 0)), 1.6, 1.6, "line of the closer look", 2.0, step=5.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "StarchFallsFirst": (starch_falls_first, "A sprouting bean upright and turned on its side, and the tip of each root very large: grains of starch lie on whatever wall is lowest.", "It asks the grains which way is down. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
