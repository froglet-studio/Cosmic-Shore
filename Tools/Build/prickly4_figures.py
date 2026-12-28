#!/usr/bin/env python3
"""Four prickly things: an echidna, a sea urchin, a lionfish and a thistle."""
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



def do_not_hug(seed=0):
    """Four prickly things, two over two: an echidna side on with a thin snout and thick spines; a sea urchin, a ball with long
    needles all round; a lionfish side on with a fan of long back spines and streaming fins; and a thistle, a spiny round head on
    a jagged stem."""
    f = Figure()
    # echidna
    ox, oy = -58.0, 34.0
    chain(f, ((ox - 44, oy - 12, 0), (ox, oy - 10, 0), (ox + 44, oy - 12, 0)), 5.0, 5.0, "ground", 9.0, step=7.0)
    shape(f, ((-34, 8), (-32, 24), (-18, 36), (0, 38), (16, 30), (24, 20), (26, 10), (12, 5), (-20, 4)), ox, oy, 1.0, "low domed body", 1.0, 3.7, holes=((18, 17, 4.8),))
    f.plate(at(ox + 18, oy + 17, 3), NEAR, UP, (3.6, 4.0, 3.6), "eye")
    chain(f, ((ox + 22, oy + 14, 2), (ox + 34, oy + 11, 0), (ox + 48, oy + 4, 0)), 6.0, 3.4, "thin snout", 4.0, step=4.8)
    for i in range(11):
        t = i / 10
        a = math.radians(168 - 118 * t)
        x, y = -4 + 30 * math.cos(a), 10 + 27 * math.sin(a)
        b = a + 0.45
        chain(f, ((ox + x, oy + y, 2), (ox + x + 21 * math.cos(b), oy + y + 21 * math.sin(b), 4)), 4.0, 1.8, "thick spine", 3.4, step=5.0)
    for i in range(6):
        x, y = -24 + 7.0 * i, 20 + 3.0 * math.sin(i * 0.6 + 0.4)
        chain(f, ((ox + x, oy + y, 7), (ox + x - 10, oy + y + 12, 9)), 3.4, 1.8, "thick spine", 3.0, step=5.0)
    for x in (-24, -12, 6, 16):
        chain(f, ((ox + x, oy + 4, 3), (ox + x + 2, oy - 7, 3)), 7.0, 6.0, "short digging leg", 4.0, step=4.6)
    # urchin
    ox, oy = 56.0, 58.0
    orb(f, ox, oy, 0, 19.0, "round shell", 6.0)
    for i in range(20):
        a = TAU * i / 20
        L = 44 if i % 2 == 0 else 36
        chain(f, ((ox + 21 * math.cos(a), oy + 21 * math.sin(a), 0), (ox + L * math.cos(a), oy + L * math.sin(a), 0)), 3.4, 1.4, "needle", 3.0, step=5.2)
    for i in range(9):
        a = TAU * (i + 0.5) / 9
        chain(f, ((ox + 12 * math.cos(a), oy + 12 * math.sin(a), 16), (ox + 27 * math.cos(a), oy + 27 * math.sin(a), 34)), 3.0, 1.4, "needle toward you", 2.8, step=5.2)
    # lionfish
    ox, oy = -56.0, -68.0
    shape(f, ((38, 0), (32, 8), (20, 13), (0, 13), (-20, 6), (-28, 2), (-28, -3), (-18, -7), (0, -12), (20, -11), (33, -5)), ox, oy, 1.0, "striped body", 1.0, 3.6, holes=((25, 3, 4.8),))
    f.plate(at(ox + 25, oy + 3, 3), NEAR, UP, (3.8, 4.0, 3.8), "eye")
    for i in range(9):
        x = 18 - 4.6 * i
        a = math.radians(72 + 6.5 * i)
        L = 33 - 1.0 * abs(i - 4)
        chain(f, ((ox + x, oy + 13 - 0.05 * i * i, 0), (ox + x + L * math.cos(a), oy + 13 + L * math.sin(a), 0)), 3.0, 2.0, "long back spine", 2.8, step=5.2)
    for i in range(7):
        a = math.radians(-150 + 17 * i)
        L = 34 - 1.5 * abs(i - 2)
        chain(f, ((ox + 9, oy - 9, 7), (ox + 9 + 0.6 * L * math.cos(a), oy - 9 + 0.6 * L * math.sin(a), 9), (ox + 9 + L * math.cos(a), oy - 9 + L * math.sin(a), 9)), 3.4, 2.4, "ray of the breast fin", 2.6, step=5.2)
    for i in range(5):
        a = math.pi + math.radians(-36 + 18 * i)
        chain(f, ((ox - 28, oy, 0), (ox - 28 + 21 * math.cos(a), oy + 21 * math.sin(a), 0)), 4.0, 3.4, "tail", 2.6, step=5.2)
    # thistle
    ox, oy = 56.0, -52.0
    orb(f, ox, oy, 0, 14.0, "round prickly cup", 6.0)
    for i in range(11):
        a = math.radians(150 + 24 * i)
        if abs(i - 5) < 1:
            continue
        chain(f, ((ox + 15 * math.cos(a), oy + 15 * math.sin(a), 0), (ox + 24 * math.cos(a), oy + 24 * math.sin(a), 2)), 3.6, 1.6, "prickle of the cup", 3.0, step=5.0)
    for i in range(9):
        a = math.radians(58 + 8 * i)
        chain(f, ((ox + 14 * math.cos(a), oy + 14 * math.sin(a), 0), (ox + 40 * math.cos(a), oy + 38 * math.sin(a), 0)), 3.0, 4.0, "tuft of the flower", 3.4, step=5.2)
    chain(f, ((ox, oy - 19, 0), (ox + 1, oy - 40, 0), (ox, oy - 62, 0)), 5.4, 5.4, "stem", 5.0, step=5.4)
    for y, s in ((-34, 1), (-47, -1)):
        chain(f, ((ox + s * 5, oy + y + 1, 0), (ox + s * 14, oy + y + 5, 0), (ox + s * 29, oy + y + 3, 0)), 6.0, 3.0, "jagged leaf", 3.4, step=5.0)
        for q in (9, 17, 24):
            for v in (-1.0, 1.0):
                chain(f, ((ox + s * q, oy + y + 4 + v * 3, 0), (ox + s * (q + 4), oy + y + 4 + v * 11, 0)), 2.8, 1.4, "thorn of the leaf", 2.4, step=4.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "DoNotHug": (do_not_hug, "Four prickly things: an echidna, a sea urchin, a lionfish and a thistle.", "They do not mind being alone. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
