#!/usr/bin/env python3
"""A gulper eel with its mouth shut, and with it open."""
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


def mostly_mouth(seed=0):
    """A gulper eel in two pictures, one over the other: above, swimming shut, a slip of a fish that is all tail, with a
    long thin jaw and a tiny eye right at its nose; below, the same eel with its mouth opened like a balloon, wider than all
    the rest of it, and four shrimps going in; at the end of each whip of a tail a small light."""
    f = Figure()
    def tail(P, w0):
        chain(f, P, w0, 2.2, "eel", 0.8 * w0, step=5.2)
        x, y = P[-1]
        for k in range(6):
            a = TAU * k / 6
            f.plate(at(x, y) + at(math.cos(a), math.sin(a)) * 5.0, NEAR, at(math.cos(a), math.sin(a)), (2.4, 3.0, 5.0), "tail light")
    def curve(x0, y0, L, amp, turns, drop, n=30):
        return [(x0 + L * i / n, y0 + drop * i / n + amp * (0.25 + 0.75 * i / n) * math.sin(TAU * turns * i / n)) for i in range(n + 1)]
    # shut
    shut = ((-94, 66), (-90, 71), (-82, 74), (-66, 74), (-46, 74), (-26, 73), (-26, 62), (-34, 58), (-50, 59), (-70, 61), (-88, 63))
    shape(f, shut, 0.0, 0.0, 1.0, "eel", 5.0, 3.8, holes=((-85, 69, 3.0),))
    chain(f, ((-90, 65, 8), (-62, 64.5, 9), (-36, 66, 8)), 1.8, 1.8, "jaw line", 2.6, step=5.0)
    tail(curve(-24.0, 67.0, 112.0, 11.0, 1.4, 10.0), 10.0)
    # open: the skull a thin rod on top, the lower jaw a thin rod below, a bag of skin between them
    jx, jy = 14.0, -40.0                                                  # the hinge, far back
    up, lo = (-78.0, 4.0), (-62.0, -100.0)
    chain(f, ((up[0], up[1], 0), (-34, -10, 0), (jx, jy, 0)), 7.0, 9.0, "skull", 8.0, step=5.6)
    for a in range(9):                                                    # the small head and eye at the very tip
        t = TAU * a / 9
        f.plate(at(-76.0 + 7.0 * math.cos(t), 9.0 + 6.0 * math.sin(t)), NEAR, at(-math.sin(t), math.cos(t)), (3.0, 7.0, 4.6), "head")
    f.plate(at(-76.0, 9.0, 0.0), NEAR, UP, (4.0, 9.0, 4.0), "eye")
    chain(f, ((lo[0], lo[1], 0), (-20, -84, 0), (jx, jy, 0)), 5.0, 8.0, "jaw", 6.0, step=5.6)
    # the bag: hoops from the hinge to the lips, open at the lips
    A, B, H = at(*up), at(*lo), at(jx, jy)
    for i, q in enumerate((0.16, 0.3, 0.44, 0.58, 0.72, 0.86, 1.0)):
        a, b = H + (A - H) * q, H + (B - H) * q
        c, v = 0.5 * (a + b), 0.5 * (a - b)
        r = float(np.linalg.norm(v))
        v = v / r
        n = max(8, round(TAU * r / 7.4))
        out = W.unit(c - H)
        for k in range(n):
            t = TAU * (k + 0.5 * (i % 2)) / n
            o = v * math.cos(t) + NEAR * math.sin(t)
            if math.sin(t) > 0.3 and q > 0.5 and q < 1.0:                 # a gap on the near side to see the shrimps through
                continue
            g = W.unit(np.cross(o, out))
            f.plate(c + v * (r * math.cos(t)) + NEAR * (0.62 * r * math.sin(t)), W.unit(o), g, (13.0 if q < 1.0 else 6.0, 2.6, TAU * r * 0.84 / n * 0.92), "lip" if q == 1.0 else "bag")
    tail(curve(18.0, -40.0, 72.0, 13.0, 1.15, 24.0, 24), 12.0)
    # shrimps going in
    for cx, cy, k, t in ((-94.0, -34.0, 1.0, 0.1), (-100.0, -62.0, 0.9, -0.1), (-60.0, -46.0, 1.0, 0.2), (-40.0, -58.0, 0.85, -0.2)):
        for i in range(8):
            a = 2.5 - 0.42 * i + t
            f.plate(at(cx + k * 9.0 * math.cos(a), cy + k * 9.0 * math.sin(a), 6.0), NEAR, at(-math.sin(a), math.cos(a)), (k * (6.6 - 0.5 * i), 4.0, k * 3.6), "shrimp")
        for g in (0.3, 0.8):
            f.plate(at(cx - k * 11.0, cy + k * (9.0 + 8.0 * g), 6.0), NEAR, W.unit(at(-0.6, g)), (1.4, 1.6, k * 13.0), "shrimp feeler")
        for i in range(3):
            f.plate(at(cx - k * 2.0 + 3.0 * i, cy + k * 1.0, 6.0), NEAR, W.unit(at(-0.3, -1.0)), (1.4, 1.6, k * 7.0), "shrimp leg")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "MostlyMouth": (mostly_mouth, "A gulper eel with its mouth shut, and with it open.", "Down there supper comes by once a month or so. It would be silly to have a mouth it did not fit in. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
