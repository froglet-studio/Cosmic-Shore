#!/usr/bin/env python3
"""A feather, and in a glass beside it the tiny hooks that zip it shut."""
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




def zips_itself_up(seed=0):
    """What holds a feather together: at the left a whole flight feather, a curved quill with its vane, narrow on one side
    and broad on the other, split open in one place; and at the right, in a round glass, a bit of it many times
    larger: two thick slanting barbs, and between them rows of thin hairs, those of the lower one with hooks at the
    end that hold on to those of the upper."""
    f = Figure()
    def quill(q):
        return -66.0 + 17.0 * q * q + 4.0 * q, -108.0 + 216.0 * q
    for i in range(36):
        (x0, y0), (x1, y1) = quill(i / 36.0), quill((i + 1) / 36.0)
        f.plate(at((x0 + x1) / 2, (y0 + y1) / 2, 2.0), NEAR, W.unit(at(x1 - x0, y1 - y0)), (5.6 - 3.6 * i / 36.0, 5.0, 5.8), "quill")
        q = (i + 0.5) / 36.0
        if q < 0.2 or i >= 35:
            continue
        h = math.sin(math.pi * min(1.0, (q - 0.2) / 0.8 * 0.94 + 0.10)) ** 0.5
        for s, w in ((-1.0, 12.0), (1.0, 27.0)):
            gap = s > 0 and 17 <= i <= 18
            if gap:
                continue
            d = W.unit(at(s, 0.75 + (0.35 if s > 0 and 19 <= i <= 21 else 0.0) - (0.35 if s > 0 and 14 <= i <= 16 else 0.0)))
            L = w * h
            n = max(1, round(L / 6.0))
            for j in range(n):
                f.plate(at(*quill(q)) + d * (4.0 + L * (j + 0.5) / n), W.unit(NEAR + 0.15 * s * RIGHT), d, (4.7, 2.4, L / n * 0.95), "vane")
    cx, cy, R = 48.0, 8.0, 52.0
    for i in range(44):                                                   # the glass
        a = TAU * i / 44
        f.plate(at(cx + R * math.cos(a), cy + R * math.sin(a)), NEAR, at(-math.sin(a), math.cos(a)), (5.0, 6.0, TAU * R / 44 * 0.93), "glass")
    for s in (1.0, -1.0):                                                 # from the feather to the glass
        bar(f, at(-30.0, 4.0 + 5.0 * s), at(cx - R * 0.86, cy + 27.0 * s), 2.4, 2.4, "look closer", 6.4)
    d = W.unit(at(1.0, 0.55))
    o = at(-d[1], d[0]) if False else W.unit(np.cross(NEAR, d))
    c = at(cx, cy)
    for g in (-1.0, 1.0):                                                 # two barbs
        L = 37.0
        bar(f, c + o * 24.0 * g - d * L, c + o * 24.0 * g + d * L, 8.0, 7.0, "barb", 6.6)
    for i in range(7):
        t = -31.0 + 10.4 * i
        p = c - o * 19.0 + d * t                                          # hairs with hooks, reaching up
        e = W.unit(o + d * 0.42)
        bar(f, p, p + e * 24.0, 2.6, 2.6, "hooked hair", 5.0)
        top = p + e * 24.0
        f.plate(top + d * 2.6 + o * 1.0, NEAR, W.unit(d + o * 0.1), (2.4, 2.6, 5.0), "hook")
        f.plate(top + d * 5.4 - o * 1.8, NEAR, W.unit(-o + d * 0.2), (2.4, 2.6, 4.6), "hook")
        p = c + o * 19.0 + d * (t + 4.0)                                  # and plain ones, reaching down across them
        e = W.unit(-o * 0.62 + d)
        bar(f, p - NEAR * 5.0, p + e * 21.0 - NEAR * 5.0, 2.6, 2.6, "plain hair", 5.0)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ZipsItselfUp": (zips_itself_up, "A feather, and in a glass beside it the tiny hooks that zip it shut.", "Torn in a storm, mended with one stroke of the beak. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
