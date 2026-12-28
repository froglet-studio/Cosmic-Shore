#!/usr/bin/env python3
"""Four nuts: an acorn in its cup, a chestnut in a split burr, a peanut pod opened, and half a walnut."""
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

def bring_your_own_hammer():
    """Four nuts, two over two: an acorn in its scaly cup; a chestnut looking out of a split prickly burr; a peanut pod opened down its length with two nuts lying in it; and half a
    walnut in its shell, crinkled like a brain."""
    f = Figure()
    # acorn
    ox, oy = -52.0, 50.0
    beast(f, ox, oy, ((-19, 4), (-19, -14), (-12, -30), (-3, -37), (0, -43), (3, -37), (12, -30), (19, -14), (19, 4)), "smooth nut", None, 4.0, 4.0, 9.0)
    for j, (y, r) in enumerate(((7, 24), (14, 22), (21, 17), (27, 10))):
        n = max(5, round(TAU * r / 8.5))
        for i in range(n):
            q = TAU * (i + 0.5 * (j % 2)) / n
            o = RIGHT * math.cos(q) + NEAR * math.sin(q)
            f.plate(at(ox, oy + y) + o * r, W.unit(o + UP * (0.15 + 0.5 * j)), W.unit(UP - o * 0.5 * j), (TAU * r / n * 0.86, 4.6, 8.4), "scale of the cup")
    chain(f, ((ox, oy + 31, 0), (ox + 3, oy + 42, 0), (ox + 11, oy + 49, 0)), 5.0, 4.0, "stalk", 5.0, step=5.0)
    # chestnut in its burr
    ox, oy = 54.0, 48.0
    for a in range(0, 360, 15):
        if 50 < a < 130:
            continue
        q = math.radians(a)
        f.plate(at(ox + 26 * math.cos(q), oy + 26 * math.sin(q)), W.unit(RIGHT * math.cos(q) + UP * math.sin(q)), W.unit(UP * math.cos(q) - RIGHT * math.sin(q)), (9.0, 5.0, 6.4), "burr")
        chain(f, ((ox + 30 * math.cos(q), oy + 30 * math.sin(q), 0), (ox + 42 * math.cos(q + 0.04), oy + 42 * math.sin(q + 0.04), 0)), 2.6, 1.2, "prickle", 2.6, step=5.4)
        if a % 30 == 0:
            chain(f, ((ox + 29 * math.cos(q + 0.13), oy + 29 * math.sin(q + 0.13), 8), (ox + 37 * math.cos(q + 0.1), oy + 37 * math.sin(q + 0.1), 14)), 2.4, 1.2, "prickle", 2.4, step=5.4)
    beast(f, ox, oy, ((-19, -9), (-19, 4), (-11, 15), (-2, 21), (0, 29), (2, 21), (11, 15), (19, 4), (19, -9), (10, -16), (-10, -16)), "shiny chestnut", None, 4.0, 3.6, 8.0)
    # peanut
    ox, oy = -52.0, -54.0
    out = []
    for i in range(44):
        q = TAU * i / 44
        c, s = math.cos(q), math.sin(q)
        r = 41 * abs(c) ** 0.85 * (1 if c > 0 else -1)
        w = (22 - 6.5 * math.exp(-(r / 12) ** 2)) * abs(s) ** 0.7 * (1 if s > 0 else -1)
        out.append((ox + r * 0.94 - w * 0.34, oy + w * 0.94 + r * 0.34))
    rim(f, out, "wrinkled pod", 5.4, 11.0, 0.0, 5.6)
    for i in range(0, 44, 3):
        x, y = out[i]
        d = W.unit(RIGHT * (x - ox) + UP * (y - oy))
        f.plate(at(x, y) + d * 4.6, d, UP, (4.0, 3.6, 4.0), "bump of the pod")
    for v in (-20, 20):
        cx, cy = ox + v * 0.94, oy + v * 0.34
        orb(f, cx, cy, 0, 11.4, "nut", 4.0)
    # walnut
    ox, oy = 54.0, -56.0
    out = [(ox + 32 * math.cos(q) * (1 + 0.05 * math.cos(2 * q)), oy + 37 * math.sin(q) + (5 if abs(math.sin(q)) > 0.97 and math.sin(q) > 0 else 0)) for q in [TAU * i / 34 for i in range(34)]]
    rim(f, out, "hard shell", 5.6, 12.0, 0.0, 6.0)
    chain(f, ((ox, oy + 27, 0), (ox, oy, 0), (ox, oy - 27, 0)), 3.0, 3.0, "wall down the middle", 8.0, step=5.6)
    for s in (-1, 1):
        for row, (y, a, w) in enumerate(((21, 7, 11), (12, 7, 17), (2, 6, 20), (-8, 7, 19), (-18, 7, 15), (-26, 6, 9))):
            n = 5
            P = [(ox + s * (a + w * i / n), oy + y + (3.4 if i % 2 else -2.0), 2.0 + 2.6 * math.sin(math.pi * i / n)) for i in range(n + 1)]
            chain(f, P, 6.4, 5.4, "crinkled kernel", 8.0, step=5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BringYourOwnHammer": (bring_your_own_hammer, "Four nuts: an acorn in its cup, a chestnut in a split burr, a peanut pod opened, and half a walnut.", "One of them is a bean and hopes nobody asks. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
