#!/usr/bin/env python3
"""A kite and a bush fire."""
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


def carries_the_fire():
    """A firehawk spreading a bush fire: at the left dry grass is on fire, tall ragged flames with smoke rolling off them; over the middle a black kite flies to the right, side on, wings up, forked tail behind, a long stick in its feet whose end is burning; at the right the grass still stands unburnt, and a mouse is already leaving it."""
    f = Figure()
    G = -92.0
    for m in range(18):
        f.plate(at(-93.0 + 11.0 * m, G - 5.0), NEAR, RIGHT, (8.0, 36.0, 10.4), "ground")
    def flame(x, y, h, w, z=0.0, part="flame"):                          # one tongue, leaning and thinning
        n = max(3, round(h / 6.0))
        for m in range(n):
            t = (m + 0.5) / n
            ww = w * (math.sin(math.pi * min(1.0, 0.25 + 0.75 * t)) ** 0.8 + 0.12)
            f.plate(at(x + 0.15 * h * math.sin(4.2 * t), y + h * t, z), NEAR, W.unit(at(0.6 * math.cos(4.2 * t), 1.0)), (ww, 0.7 * ww, h / n * 0.94), part)
    for x, h, w in ((-90.0, 38.0, 16.0), (-70.0, 64.0, 22.0), (-46.0, 48.0, 19.0), (-24.0, 30.0, 14.0)):
        flame(x, G + 1.0, h, w)
    for x, y, r in ((-66.0, -14.0, 8.0), (-78.0, 4.0, 11.0), (-90.0, 26.0, 13.0)):
        puffs(f, x, y, 0.0, r, "smoke", 7.0)
    for m in range(9):                                                   # grass not yet alight
        x = 34.0 + 8.0 * m
        for s in (-1.0, 0.3):
            h = 26.0 + 8.0 * math.sin(2.3 * m + s)
            for j in range(4):
                t = (j + 0.5) / 4
                f.plate(at(x + s * 9.0 * t * t, G + 1.0 + h * t), NEAR, W.unit(at(s * 0.7 * t, 1.0)), (3.4 - 1.6 * t, 3.0, h / 4 * 0.94), "grass")
    d = W.unit(at(1.0, 0.1))                                             # the kite
    o = at(-14.0, 50.0)
    for m, w in enumerate((8.0, 13.0, 18.0, 21.0, 22.0, 21.0, 18.0, 15.0, 15.0, 13.0)):
        f.plate(o + d * (6.4 * m - 20.0), NEAR, d, (w, 0.8 * w, 6.1), "kite")
    f.plate(o + d * 43.0 - UP * 1.0, NEAR, W.unit(at(1.0, -0.3)), (7.0, 6.0, 6.0), "bill")
    f.plate(o + d * 46.6 - UP * 5.4, NEAR, W.unit(at(0.3, -1.0)), (4.6, 4.6, 5.0), "bill")
    f.plate(o + d * 34.0 + UP * 3.0 + NEAR * 8.0, NEAR, UP, (4.6, 4.0, 4.6), "eye")
    for s in (-1.0, 1.0):                                                # the forked tail
        for m in range(5):
            f.plate(o - d * (26.0 + 6.4 * m) + UP * s * (3.0 + 1.9 * m), NEAR, W.unit(at(-1.0, 0.3 * s - 0.1)), (7.4 + 0.5 * m, 4.0, 6.4), "tail")
    for u0, z, x0 in ((at(-0.6, 1.0), 9.0, 0.0), (at(0.7, 1.0), -9.0, 8.0)):   # two raised wings
        u = W.unit(u0)
        for m, w in enumerate((20.0, 23.0, 25.0, 25.0, 23.0, 20.0, 15.0)):
            f.plate(o + d * x0 + UP * 13.0 + u * (6.4 * m) + NEAR * z, NEAR, u, (w, 4.0, 6.2), "wing")
        for a in (-0.5, 0.0, 0.5):
            v = W.unit(u + W.unit(np.cross(u, NEAR)) * a)
            f.plate(o + d * x0 + UP * 13.0 + u * 47.0 + v * 8.0 + NEAR * z, NEAR, v, (4.0, 3.0, 12.0), "finger")
    for x in (4.0, 13.0):
        for m in range(2):
            f.plate(o + at(x, -14.0 - 5.6 * m, 4.0), NEAR, UP, (4.4, 4.4, 5.4), "leg")
    K = o + at(17.0, -29.0)                                               # the stick, alight at its front end
    v = W.unit(at(1.0, 0.12))
    for m in range(11):
        f.plate(K + v * (6.4 * (m - 5)) + NEAR * 4.0, NEAR, v, (5.4, 5.4, 6.0), "stick")
    e = K + v * 38.0
    flame(float(e @ RIGHT) + 2.0, float(e @ UP) - 2.0, 36.0, 17.0, 4.0)
    for m, w in enumerate((6.0, 10.0, 13.0, 13.0, 10.0, 7.0)):           # a mouse going
        f.plate(at(0.0 + 4.6 * m, G + 7.0, 6.0), NEAR, RIGHT, (w, w, 4.4), "mouse")
    f.plate(at(17.0, G + 15.0, 6.0), NEAR, UP, (6.0, 3.0, 6.0), "mouse")
    chain(f, ((-2.0, G + 4.0, 6.0), (-10.0, G + 3.0, 10.0), (-18.0, G + 6.0, 14.0)), 2.6, 2.2, "mouse", 2.6, step=5.4)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "CarriesTheFire": (carries_the_fire, "A black kite carrying a burning stick to fresh grass.", "Fire drives lunch out into the open. When it stops, somebody has to give it a lift. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
