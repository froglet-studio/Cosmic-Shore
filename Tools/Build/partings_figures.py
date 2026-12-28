#!/usr/bin/env python3
"""A comet and a flamingo."""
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


def ground(f, x0, x1, y, part="ground", rows=4, deep=22.0, wave=0.8):
    n = round((x1 - x0) / 7.2)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        for g in range(rows):
            f.plate(at(x, y + wave * math.sin(1.3 * i + 0.8 * g), deep * (0.5 - (g + 0.5) / rows) * 2 / 2 * 1.4), UP, RIGHT, (deep * 1.4 / rows * 0.92, 4.0, (x1 - x0) / n * 0.93), part)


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


def outline(spine, left, right):
    """A closed outline round a spine drawn from the top down, so far out to its left and so far to its right."""
    P = np.array(spine, float)
    a, b = [], []
    for i in range(len(P)):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        d = d / np.linalg.norm(d)
        n = np.array([d[1], -d[0]])                                      # left of the way down
        a.append(tuple(P[i] + n * left[i]))
        b.append(tuple(P[i] - n * right[i]))
    return tuple(a + b[::-1])


def always_away():
    """Why a comet's tail does not follow it, seen from above its path: a long thin loop with the sun near one end, and the comet on it six times, its tail short far out and long close in, and always pointing away from the sun."""
    f = Figure()
    A, C = 76.0, 57.0
    Bb = 46.0
    sx, sy = -14.0, 0.0                                                  # the sun, near one end of the loop
    ox = sx + C * 0.66

    def on(a):
        return ox + A * math.cos(a), sy + Bb * math.sin(a)
    n = 46
    W0 = (math.pi, math.pi * 0.72, math.pi * 1.28, math.pi * 0.42, math.pi * 1.58, 0.0)
    for i in range(n):                                                   # the path, dotted
        a = TAU * (i + 0.5) / n
        x, y = on(a)
        if min(math.hypot(x - on(b)[0], y - on(b)[1]) for b in W0) < 9.0:
            continue
        x2, y2 = on(a + 0.02)
        f.plate(at(x, y), NEAR, W.unit(at(x2 - x, y2 - y)), (2.6, 2.6, 5.4), "path")
    shell(f, at(sx, sy), UP, RIGHT, NEAR, 11.0, 11.0, 11.0, 7, 12, "sun", thick=3.0)
    for i in range(12):
        u = at(math.cos(TAU * i / 12), math.sin(TAU * i / 12))
        f.plate(at(sx, sy) + u * 18.5, NEAR, u, (3.0, 3.0, 6.4), "ray")
    for a in W0:
        x, y = on(a)
        d = np.array([x - sx, y - sy])
        r = float(np.linalg.norm(d))
        d = W.unit(at(*(d / r)))
        e = W.unit(np.cross(d, NEAR))
        L = 56.0 * min(1.0, (36.0 / r) ** 1.05)
        orb(f, x, y, 0.0, 6.2, "head", 2.8)
        for j, (k, m) in enumerate(((-1.0, 0.86), (0.0, 1.0), (1.0, 0.86))):
            u = W.unit(d + e * 0.17 * k)
            q = max(1, round(L * m / 7.0))
            for i in range(q):
                p = at(x, y) + u * (9.0 + L * m * (i + 0.5) / q) + e * k * 2.6
                f.plate(p, NEAR, u, (4.6 - 1.8 * (i + 0.5) / q, 2.8, L * m / q * 0.98), "tail")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def upside_down_supper():
    """How a flamingo eats, in two pictures side by side: standing tall in shallow water with its neck in an S, and the same bird with its neck hung right down and its bent bill upside down in the water."""
    f = Figure()
    B = -78.0

    def bird(cx, down):
        body = ((-25.0, 4.0), (-20.0, 12.0), (-8.0, 16.0), (8.0, 14.0), (24.0, 6.0), (36.0, -3.0), (22.0, -7.0), (6.0, -12.0), (-10.0, -11.0), (-21.0, -5.0))
        by = 6.0
        shape(f, body, cx, by, 1.0, "body", 13.0, 5.0, (), 1.0)
        for x, z, k in ((-1.0, 5.0, 1.0), (5.0, -5.0, -1.0)):            # stilts, with the knob half way
            bar(f, at(cx + x, by - 12.0, z), at(cx + x + 2.0, by - 46.0, z), 3.4, 3.4, "leg", 6.0)
            f.plate(at(cx + x + 2.0, by - 47.0, z), NEAR, UP, (6.0, 6.0, 5.0), "leg")
            bar(f, at(cx + x + 2.0, by - 49.0, z), at(cx + x, B + 3.0, z), 3.2, 3.2, "leg", 6.0)
        if down:
            neck = ((-24.0, 8.0), (-35.0, 12.0), (-44.0, 6.0), (-46.0, -8.0), (-42.0, -24.0), (-39.0, -38.0), (-39.0, -50.0))
            hd = (-38.0, -56.0)
        else:
            neck = ((-23.0, 8.0), (-33.0, 14.0), (-36.0, 26.0), (-28.0, 38.0), (-18.0, 50.0), (-17.0, 64.0), (-25.0, 74.0), (-34.0, 75.0))
            hd = (-39.0, 72.0)
        chain(f, tuple((cx + x, by + y, 0.0) for x, y in neck), 6.6, 5.2, "neck", 6.0, 5.0)
        x, y = cx + hd[0], by + hd[1]
        orb(f, x, y, 0.0, 6.8, "head", 2.8)
        s = -1.0
        bill = ((-6.0, 1.0), (-13.0, 0.0), (-18.0, -5.0), (-20.0, -13.0)) if not down else ((5.0, -5.0), (10.0, -9.0), (18.0, -10.5), (25.0, -7.0))
        chain(f, tuple((x + p, y + q, 0.0) for p, q in bill), 9.4, 5.0, "bill", 6.0, 4.6)
    bird(-28.0, False)
    bird(62.0, True)
    for i in range(30):                                                  # the shallow water
        x = -94.0 + 188.0 * (i + 0.5) / 30
        for g in range(4):
            z = 21.0 - 14.0 * g
            f.plate(at(x, B + 1.4 * math.sin(0.5 * i + 1.2 * g), z), W.unit(UP + RIGHT * 0.2 * math.cos(0.5 * i + 1.2 * g)), RIGHT, (8.0, 3.0, 5.4), "water")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AlwaysAway": (always_away, "Why a comet's tail does not follow it: the comet six times on its long loop round the sun, the tail always pointing away.", "It travels tail first half of the time. Each element is its own plant."),
    "UpsideDownSupper": (upside_down_supper, "How a flamingo eats in two pictures: standing tall with its neck in an S, and with its neck hung down and its bill upside down in the water.", "It has the only table manners that work upside down. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
