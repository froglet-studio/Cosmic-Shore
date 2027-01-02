#!/usr/bin/env python3
"""A silkworm on its leaf, its cocoon cut open, and the moth."""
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


def one_long_thread(seed=0):
    """A silkworm's three lives: at the top the fat ringed caterpillar with a little horn on its tail, eating along the edge
    of a mulberry leaf; at the lower left its cocoon cut open to show the chrysalis curled inside, one thread winding off it;
    at the lower right the moth, broad pale wings, a furry body and two feelers like combs."""
    f = Figure()
    # the leaf: a heart with teeth, its right edge eaten in scallops
    leaf = ((-58, 34), (-40, 26), (-20, 26), (0, 32), (14, 42), (9, 50), (20, 54), (17, 62), (29, 65), (28, 74), (40, 78), (36, 87), (20, 92), (0, 96), (-26, 96), (-48, 92), (-66, 82), (-76, 68), (-72, 54), (-64, 52), (-70, 44))
    shape(f, leaf, -12.0, 8.0, 1.0, "mulberry leaf", 1.0, 5.2)
    chain(f, ((-94, 74, 6), (-60, 74, 7), (-20, 72, 7), (8, 74, 6)), 5.0, 2.6, "midrib", 3.0, step=6.0)
    for x, y0 in ((-58, 92), (-36, 98), (-14, 98), (-60, 52), (-38, 44), (-16, 44)):
        chain(f, ((x - 10, 74, 7), (x + 4, y0, 6)), 2.6, 1.8, "vein", 2.4, step=5.4)
    # the caterpillar, up the right side and bent over the eaten edge
    P = [(88.0, 26.0), (80.0, 40.0), (76.0, 56.0), (74.0, 72.0), (68.0, 88.0), (56.0, 98.0), (42.0, 98.0)]
    n = 13
    for i in range(n):
        q = i / (n - 1) * (len(P) - 1)
        k = min(int(q), len(P) - 2)
        x, y = P[k][0] + (P[k + 1][0] - P[k][0]) * (q - k), P[k][1] + (P[k + 1][1] - P[k][1]) * (q - k)
        d = W.unit(at(P[k + 1][0] - P[k][0], P[k + 1][1] - P[k][1]))
        s = W.unit(np.cross(d, NEAR))
        r = 9.0 + 1.6 * math.sin(math.pi * i / (n - 1)) + (1.2 if i in (9, 10) else 0.0)
        for m in range(10):
            a = TAU * m / 10
            o = s * math.cos(a) + NEAR * math.sin(a)
            f.plate(at(x, y) + o * r, o, d, (0.58 * r, 3.0, 6.6), "silkworm")
        if i in (3, 4, 5, 6, 0):
            g = -1.0 if float(s @ RIGHT) > 0 else 1.0
            for z in (4.0, -4.0):
                f.plate(at(x, y, z) + s * (g * (r + 4.0)), NEAR, s, (5.4, 5.0, 6.0), "stub leg")
    f.plate(at(33.0, 95.0, 0.0), NEAR, UP, (8.0, 12.0, 12.0), "silkworm head")
    f.plate(at(94.0, 20.0, 0.0), NEAR, W.unit(at(1.0, -0.5)), (3.6, 3.6, 13.0), "tail horn")
    # the cocoon, a shell cut open towards you
    cx, cy, A, B = -50.0, -52.0, 40.0, 25.0
    t0 = 0.35
    ex, ey = at(math.cos(t0), math.sin(t0)), at(-math.sin(t0), math.cos(t0))
    for i in range(11):
        l = -1.35 + 0.27 * i
        x, r = A * math.sin(l), B * math.cos(l)
        n = max(5, round(TAU * r / 7.6))
        for k in range(n):
            a = TAU * (k + 0.5 * (i % 2)) / n
            if math.sin(a) > 0.25 and abs(l) < 1.0:
                continue
            o = ey * math.cos(a) + NEAR * math.sin(a)
            nn = W.unit(o * (math.cos(l) / B) + ex * (math.sin(l) / A))
            if math.sin(a) < -0.75 and abs(l) < 1.0:                      # and thin behind, so the inside is dark
                continue
            f.plate(at(cx, cy) + ex * x + o * r, nn, W.unit(np.cross(nn, ex)), (0.27 * math.hypot(A * math.cos(l), B * math.sin(l)) * 0.9, 3.0, TAU * r / n * 0.9), "cocoon")
    for i in range(8):                                                    # the chrysalis: rings, blunt in front, a point behind
        w = (9.0, 14.0, 17.0, 17.6, 16.4, 13.6, 9.6, 5.0)[i]
        f.plate(at(cx, cy, 3.0) + ex * (-19.0 + 5.4 * i), NEAR, ex, (w, 0.8 * w, 4.6), "chrysalis")
    th = [(cx + 34 * math.cos(t0), cy + 34 * math.sin(t0) - 6)]           # the thread, wandering off
    for i in range(1, 60):
        q = i / 59.0
        th.append((-14.0 + 84.0 * q + 9.0 * math.cos(5.2 * TAU * q), -100.0 + 7.0 * math.sin(5.2 * TAU * q)))
    th[0] = (-26.0, -80.0)
    chain(f, th, 1.9, 1.9, "thread", 2.4, step=4.6)
    # the moth, seen from above
    mx, my = 44.0, -42.0
    for g in (-1.0, 1.0):
        shape(f, ((4, 10), (20, 22), (40, 27), (52, 22), (50, 13), (44, 6), (30, -2), (12, -4), (4, -2)), mx, my, 1.0, "moth wing", 1.0, 4.4, flip=g)
        shape(f, ((5, -6), (20, -6), (32, -10), (32, -22), (22, -31), (10, -27), (5, -16)), mx, my, 1.0, "moth wing", 1.0, 4.4, flip=g)
        d = W.unit(at(g * 0.62, 1.0))
        s = W.unit(np.cross(d, NEAR))
        for m in range(6):
            p = at(mx + g * 5.0, my + 24.0, 3.0) + d * (3.0 + 4.0 * m)
            f.plate(p, NEAR, d, (2.0, 2.6, 3.8), "feeler")
            for h in (-1.0, 1.0):
                f.plate(p + s * (4.2 * h) + d * 1.4, NEAR, W.unit(s * h + d * 0.5), (1.6, 2.0, 5.6), "feeler comb")
    for y, w in ((20.0, 10.0), (14.0, 14.0), (8.0, 16.0), (2.0, 15.0), (-4.0, 13.0), (-10.0, 13.6), (-16.0, 13.0), (-22.0, 11.0), (-28.0, 7.6)):
        f.plate(at(mx, my + y, 6.0), NEAR, UP, (w, 11.0, 5.0), "moth body")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneLongThread": (one_long_thread, "A silkworm on its leaf, its cocoon cut open, and the moth.", "The whole cocoon is one thread, the best part of a mile of it, and it was put on from the inside. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
