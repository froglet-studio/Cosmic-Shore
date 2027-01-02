#!/usr/bin/env python3
"""Lacewing eggs, each hung on a thread under a leaf."""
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


def one_thread_each():
    """Lacewing eggs: a long leaf across the top with its midrib, and standing out from its underside a row of nine hair-thin stalks, each with one oval egg at its end; one egg already open and empty; at the right the mother resting on the leaf's edge, a slim body under four tall netted wings held like a tent, with long feelers; and at the left on the leaf an ant hunting along, unable to reach them."""
    f = Figure()
    n = 34
    for m in range(n):                                                    # the leaf, seen a little from below
        x = -100.0 + 200.0 * (m + 0.5) / n
        w = 44.0 * math.sin(math.pi * (0.06 + 0.9 * (m + 0.5) / n)) ** 0.7
        y = 40.0 + 0.0011 * x * x
        for g in (-1.0, 1.0):
            f.plate(at(x, y + 1.6, g * 0.27 * w), W.unit(UP + NEAR * g * 0.12), RIGHT, (0.48 * w, 4.0, 5.6), "leaf")
        f.plate(at(x, y - 1.6, 0.0), NEAR, RIGHT, (4.6, 5.0, 5.6), "midrib")
    for m in range(9):
        x = -66.0 + 14.0 * m
        if abs(x) < 6.0:
            x = 0.0
        long = 40.0 + 7.0 * math.sin(m * 2.1)
        z = 6.0 * math.cos(m * 1.7)
        if abs(x) < 15.0:
            z = 17.0 if m % 2 else -17.0
        for q in range(int(long / 5.0)):
            f.plate(at(x, 36.0 - 5.0 * q - 2.5, z), NEAR, UP, (1.7, 1.7, 4.8), "stalk")
        y = 36.0 - 5.0 * int(long / 5.0)
        ws = (5.6, 8.6, 9.6, 8.6, 5.6) if m != 6 else (5.6, 8.6, 9.6)
        for q, w in enumerate(ws):
            f.plate(at(x, y - 2.0 - 3.4 * q, z), NEAR, UP, (w, w, 3.2), "egg")
        if m == 6:                                                        # hatched: a lid hanging open
            f.plate(at(x + 6.0, y - 13.0, z), NEAR, W.unit(at(1.0, -0.7)), (6.0, 6.0, 2.4), "lid")
    # the mother, hanging on the end of the leaf
    d = W.unit(at(0.42, -1.0))
    p = at(70.0, 30.0, 12.0)
    for l, w in ((-6.0, 7.0), (-1.4, 6.0), (3.4, 7.6), (8.2, 7.6), (13.0, 5.0), (17.8, 4.8), (22.6, 4.8), (27.4, 4.6), (32.2, 4.2), (37.0, 3.6), (41.6, 2.6)):
        f.plate(p + d * l, NEAR, d, (w, w, 4.6), "lacewing")
    s = W.unit(np.cross(d, NEAR))
    if float(s @ RIGHT) < 0:
        s = -s
    for a, long, w0 in ((0.42, 62.0, 15.0), (0.86, 52.0, 13.0)):          # wings: a frame, ribs and dark cells between
        e = W.unit(d * math.cos(a) + s * math.sin(a))
        h = W.unit(np.cross(e, NEAR))
        o = p + d * 6.0
        k = 11
        for m in range(k):
            q = (m + 0.5) / k
            w = w0 * math.sin(math.pi * (0.1 + 0.82 * q)) ** 0.8
            for g in (-1.0, 0.0, 1.0):
                f.plate(o + e * (6.0 + (long - 6.0) * q) + h * (g * 0.5 * w), NEAR, e, (1.8, 2.0, (long - 6.0) / k - 0.3), "wing")
            if m % 2 == 0:
                f.plate(o + e * (6.0 + (long - 6.0) * q) + h * (0.25 * w), NEAR, h, (1.6, 1.8, 0.4 * w), "wing")
                f.plate(o + e * (6.0 + (long - 6.0) * q) - h * (0.25 * w), NEAR, h, (1.6, 1.8, 0.4 * w), "wing")
    for a in (-0.5, 0.15):
        e = W.unit(-d + s * a - RIGHT * 0.3)
        for m in range(8):
            f.plate(p - d * 8.0 + e * (3.0 + 4.4 * m) , NEAR, e, (1.7, 2.0, 4.2), "feeler")
    # the ant on top of the leaf
    for x, y, r in ((-78.0, 60.0, 7.6), (-65.0, 58.0, 4.4), (-55.0, 60.0, 6.0)):
        for m, w in enumerate((0.7, 1.0, 1.0, 0.7)):
            f.plate(at(x + 0.6 * r * (m - 1.5), y), NEAR, RIGHT, (2 * r * w, 1.8 * r * w, 0.6 * r - 0.1), "ant")
    for x, x2 in ((-70.0, -78.0), (-65.0, -65.0), (-60.0, -51.0)):
        for z in (5.0, -5.0):
            chain(f, ((x, 57.0, z), (0.5 * (x + x2) + 1.0, 61.0, 1.6 * z), (x2 + (0.0 if z > 0 else 3.0), 47.0, 2.0 * z)), 2.4, 2.0, "ant leg", 2.6, step=4.0)
    for z in (2.0, -2.0):
        chain(f, ((-51.0, 64.0, z), (-46.0, 71.0, z), (-37.0, 68.0, 2 * z)), 2.0, 1.8, "ant feeler", 2.2, step=4.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneThreadEach": (one_thread_each, "Lacewing eggs, each hung on a thread under a leaf.", "She hangs every egg on a thread of its own. Ants walk past underfoot, and hungry brothers cannot reach hungry brothers. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
