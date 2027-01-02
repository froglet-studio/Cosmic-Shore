#!/usr/bin/env python3
"""How a swallow drinks: it flies so low over the pond that its open bill skims a mouthful from the top."""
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


def sips_without_stopping():
    """How a swallow drinks: a swallow flying low over a pond to the right, side on, wings held high, long forked tail streaming, its open bill cutting the top of the water and drawing a line of ripples behind it; two bulrushes at the right edge; under it the pond cut open, with weed and round stones on its bed."""
    f = Figure()
    t = math.radians(-13)
    R = lambda x, y: (-6 + 1.12 * (x * math.cos(t) - y * math.sin(t)), 16 + 1.12 * (x * math.sin(t) + y * math.cos(t)))
    B = [(-36, 2), (-22, 8), (-2, 13), (16, 14), (26, 17), (36, 16), (43, 10), (52, 5), (43, 3), (36, -1), (26, -5), (8, -9), (-12, -7), (-28, -2)]
    beast(f, 0, 0, [R(x, y) for x, y in B], "swallow", R(35, 9), 3.8, 3.4, 1.0)
    p = [R(x, y) for x, y in ((38, 1), (45, -2), (52, -4))]
    chain(f, [(x, y, 0) for x, y in p], 3.4, 2.0, "lower bill", 3.4, step=3.6)
    for s in (0, 1):
        for i in range(11):
            q = i / 10
            r = R(18 - 24 * q, 12 - 2 * q)
            a = math.radians((112 if s == 0 else 78) + 30 * q)
            L = (96 if s == 0 else 74) * (1 - 0.8 * q ** 0.7)
            d = RIGHT * math.cos(a) + UP * math.sin(a)
            n = max(2, round(L / 7))
            for m in range(n):
                f.plate(at(r[0], r[1], 6 if s == 0 else -8) + d * L * (m + 0.5) / n, NEAR, d, (5.4 - 2.0 * m / n, 2.8, L / n * 0.92), "wing")
    for e in (-1, 1):
        P = [R(x, y) for x, y in ((-34, 1), (-50, 3 + 5 * e), (-64, 5 + 10 * e), (-78, 7 + 16 * e))]
        chain(f, [(x, y, 0) for x, y in P], 6.4, 1.8, "long tail feather", 3.4, step=5.0)
    bx, by = R(52, -2)
    wl = by - 3.0
    for i in range(35):
        x = -102 + 6.0 * i
        if abs(x - bx) < 5:
            continue
        f.plate(at(x, wl + (0.0 if x > bx else 1.8 * math.sin(i * 1.4))), NEAR, RIGHT, (4.0, 18.0, 5.8), "top of the pond")
    for k in range(5):
        x = bx - 72 - 12 * k
        w = 5 + 2.2 * k
        for s in (-1, 1):
            f.plate(at(x, wl + 3.4, 9 + 1.5 * k) if s > 0 else at(x, wl + 3.4, -9 - 1.5 * k), UP, W.unit(RIGHT + NEAR * 0.5 * s), (2.6, 3.0, w + 4), "ripple")
    for a, L in ((120, 15), (95, 11), (62, 12)):
        d = RIGHT * math.cos(math.radians(a)) + UP * math.sin(math.radians(a))
        for m in range(2):
            f.plate(at(bx + 3, wl + 2, 4) + d * (4 + L * (m + 0.5) / 2), NEAR, d, (2.6, 3.0, 5.0), "splash")
    for x, h in ((88, 62), (98, 46)):
        chain(f, ((x, wl + 3, 0), (x + 2, wl + h, 0)), 2.8, 2.0, "bulrush", 3.0, step=5.4)
        f.plate(at(x + 2, wl + h + 8), NEAR, UP, (6.0, 6.0, 15.0), "bulrush head")
    for i in range(32):
        x = -92 + 6.0 * i
        f.plate(at(x, -66 + 2.0 * math.sin(i * 0.7)), NEAR, RIGHT, (6.0, 16.0, 5.8), "bed of the pond")
    for x, h in ((-66, 38), (-54, 48), (-42, 32), (52, 40), (64, 30)):
        chain(f, [(x + 4 * math.sin(k * 1.2 + x), -62 + h * k / 6, 0) for k in range(7)], 4.4, 2.0, "water weed", 3.0, step=5.0)
    for x, r in ((-12, 11), (12, 8), (30, 10)):
        shape(f, [(x + 1.2 * r * math.cos(TAU * i / 12), -57 + 0.8 * r * math.sin(TAU * i / 12)) for i in range(12)], 0, 0, 1.0, "stone", 3.0, 4.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SipsWithoutStopping": (sips_without_stopping, "How a swallow drinks: it flies so low over the pond that its open bill skims a mouthful from the top.", "It has never sat down to a drink. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
