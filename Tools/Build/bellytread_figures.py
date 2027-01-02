#!/usr/bin/env python3
"""A snake from above, and a length of its belly very large: broad scales like roof tiles that catch on the ground, each pulled by its ribs."""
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



def walks_on_its_ribs():
    """How a snake holds the ground: above, the snake seen from over it, a long body in three easy bends, a spade of a head with a forked tongue at the right, a thin tail at the left; below, in a round frame, a short length of its belly very large from the side, wide flat scales lying one over the next like roof tiles with their free edges pointing back, each edge caught behind a bump in the ground, and above every scale a curved rib that comes down from a row of backbones and pulls it; two thin lines lead from the snake to the frame."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * 14, *a, **k)
    ox, oy = 0, 48
    S = [(x, oy + 15 * math.sin((x + 76) / 22.0)) for x in np.linspace(-76, 58, 60)]
    n = len(S)
    for i in range(n - 1):
        (x0, y0), (x1, y1) = S[i], S[i + 1]
        u = i / (n - 2)
        w = 3.0 + 10.5 * math.sin(min(1.0, u * 1.35) * math.pi * 0.5) - (2.5 if u > 0.9 else 0)
        d = W.unit(RIGHT * (x1 - x0) + UP * (y1 - y0))
        if i % 2 == 0:
            m = W.unit(np.cross(d, NEAR))
            for s in (-1, 1):
                f.plate(at((x0 + x1) / 2, (y0 + y1) / 2, 0) + m * s * w * 0.30, NEAR, W.unit(d + m * s * 0.35), (w * 0.52, 7.0, 5.0), "back of the snake")
    hx, hy = S[-1]
    rim(f, [(hx + 2, hy - 7), (hx + 12, hy - 9.5), (hx + 24, hy - 3), (hx + 26, hy + 2), (hx + 20, hy + 8), (hx + 8, hy + 9), (hx + 1, hy + 5)], "head", 5.0, 9.0, step=4.8)
    chain(f, ((hx + 30, hy, 0), (hx + 39, hy + 0, 0)), 2.2, 2.2, "tongue", 2.6, step=4.4)
    for s in (-1, 1):
        chain(f, ((hx + 41, hy + s, 0), (hx + 49, hy + 5 * s, 0)), 1.8, 1.2, "tongue", 2.4, step=4.0)
    cx, cy, R = 0, -68, 57
    ringof(f, cx, cy, R, "round frame", 4.6, 12.0, 6.2)
    chain(f, ((-9, oy - 9, 2), (cx - 34, cy + 52, 2)), 1.8, 1.8, "line of the closer look", 2.4, step=4.8)
    chain(f, ((13, oy - 25, 2), (cx + 34, cy + 52, 2)), 1.8, 1.8, "line of the closer look", 2.4, step=4.8)
    # backbones, ribs, scales, ground
    for i in range(5):
        x = cx - 34 + 17 * i
        f.plate(at(x, cy + 30, 0), NEAR, RIGHT, (9.0, 11.0, 11.0), "backbone")
        chain(f, ((x + 1, cy + 23, 0), (x + 8, cy + 11, 0), (x + 8, cy - 1, 0), (x + 3, cy - 11, 0)), 3.8, 2.6, "rib", 5.0, step=4.8)
    for i in range(6):
        x = cx - 45 + 17 * i
        if abs(x) < 47:
            chain(f, ((x + 13, cy - 14, 0), (x + 4, cy - 16.5, 0), (x - 6, cy - 21, 0)), 5.0, 5.0, "belly scale", 13.0, step=5.0)
    for i in range(6):
        x = cx - 38 + 15.2 * i
        q = math.hypot(x, 36)
        if q < R - 6:
            f.plate(at(x, cy - 32 - 2 * (i % 2), 0), NEAR, W.unit(RIGHT + UP * 0.4 * (-1) ** i), (8.0, 13.0, 12.0), "stony ground")
    del f.plate
    lit(f, clear=7.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WalksOnItsRibs": (walks_on_its_ribs, "A snake from above, and a length of its belly very large: broad scales like roof tiles that catch on the ground, each pulled by its ribs.", "Two hundred pairs of ribs, and every one a leg. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
