#!/usr/bin/env python3
"""A ladybird standing guard over the cocoon of the wasp that grew up inside it."""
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


def guards_its_killer(seed=0):
    """A ladybird standing over the cocoon of the wasp that grew inside it: the ladybird side on, a high dome with round
    wasp just out, thread-waisted, its feelers up."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.88 * p + RIGHT * 9.0 + UP * -6.0, n, a, tuple(0.88 * v for v in s), part)
    cx, cy, R = -22.0, 22.0, 46.0
    for j in range(9):                                                     # the dome
        e = math.radians(4.0 + 9.6 * j)
        n = max(4, int(round(TAU * R * math.cos(e) / 7.4)))
        for i in range(n):
            a = TAU * (i + 0.5 * (j % 2)) / n
            o = (RIGHT * math.cos(a) + NEAR * math.sin(a)) * math.cos(e) + UP * math.sin(e)
            q = at(cx, cy) + RIGHT * (o @ RIGHT) * R * 1.12 + UP * (o @ UP) * R * 0.86 + NEAR * (o @ NEAR) * R * 0.74
            sx, sy = (o @ RIGHT), (o @ UP)
            if any((sx - u) ** 2 + (sy - v) ** 2 < 0.026 for u, v in ((-0.42, 0.62), (0.12, 0.3), (0.2, 0.76), (0.62, 0.42), (-0.5, 0.18))):
                continue
            f.plate(q, W.unit(o), W.unit(np.cross(o, UP)), (6.4, 4.0, 6.6), "wing case")
    for i in range(16):                                                    # the rim
        a = TAU * i / 16
        f.plate(at(cx, cy - 1.0) + RIGHT * 52.0 * math.cos(a) + NEAR * 34.0 * math.sin(a), UP, W.unit(-RIGHT * 52.0 * math.sin(a) + NEAR * 34.0 * math.cos(a)), (6.0, 4.0, 15.0), "rim")
    for x, r in ((-55.0, 15.0), (-68.0, 11.0)):                            # collar and head
        for k in range(8):
            a = TAU * (k + 0.5) / 8
            o = UP * math.sin(a) + NEAR * math.cos(a)
            f.plate(at(cx + x, cy + 2.0) + o * r * 0.8, W.unit(o), RIGHT, (r * 0.62, 5.0, 11.0), "head")
    for z in (6.0, -6.0):
        chain(f, ((cx - 74.0, cy + 6.0, z), (cx - 84.0, cy + 14.0, 1.6 * z), (cx - 88.0, cy + 10.0, 2 * z)), 3.0, 3.4, "feeler", 3.0, step=4.4)
    # the cocoon, wound and fuzzy
    kx, ky = -22.0, -34.0
    for i in range(9):
        q = (i + 0.5) / 9
        x, r = kx - 32.0 + 64.0 * q, 17.0 * math.sin(math.pi * (0.1 + 0.8 * q)) ** 0.6
        for k in range(11):
            a = TAU * (k + 0.5 * (i % 2)) / 11
            o = UP * math.sin(a) + NEAR * math.cos(a)
            f.plate(at(x, ky) + o * r, o, W.unit(RIGHT + 0.5 * np.cross(o, RIGHT)), (3.6, 3.0, 9.0), "cocoon")
            if (i + k) % 3 == 0:
                f.plate(at(x, ky) + o * (r + 5.0), np.cross(o, RIGHT), W.unit(o + 0.3 * RIGHT), (1.8, 1.8, 7.0), "fuzz")
    for x, dx in ((-34.0, -14.0), (0.0, 1.0), (32.0, 14.0)):               # legs round it
        for z in (1.0, -1.0):
            chain(f, ((cx + x, cy - 5.0, 20.0 * z), (cx + x + 1.3 * dx, cy - 28.0, 36.0 * z), (cx + x + 0.9 * dx, cy - 66.0, 30.0 * z), (cx + x + 1.5 * dx, cy - 73.0, 32.0 * z)), 6.4, 4.0, "leg", 5.0, step=5.6)
    # the wasp, just out
    wx, wy = 62.0, -26.0
    for x, y, w, l in ((0, 6, 11, 10), (-10, 11, 9.5, 8), (11, 1, 3.4, 9), (21, -1, 7.6, 8), (29, -4, 7.4, 8), (37, -8, 5.0, 8), (44, -12, 2.6, 7)):
        f.plate(at(wx + x * 0.8, wy + y), NEAR, W.unit(at(1.0, -0.3)), (w, w * 0.8, l * 0.86), "wasp")
    for z in (5.0, -5.0):
        chain(f, ((wx - 11, wy + 16, 0.6 * z), (wx - 17, wy + 27, 1.4 * z), (wx - 24, wy + 34, 2 * z)), 2.2, 1.8, "wasp feeler", 2.2, step=4.4)
        for x in (-6.0, 0.0, 6.0):
            chain(f, ((wx + x, wy + 1, z), (wx + 1.8 * x, wy - 8, 2.4 * z), (wx + 2.0 * x, wy - 21, 2.8 * z)), 2.6, 2.0, "wasp leg", 2.6, step=4.6)
        for m in range(4):
            f.plate(at(wx + 4 + 7.0 * m, wy + 17 + 5.0 * m, 1.5 * z), W.unit(NEAR + 0.2 * UP), W.unit(at(1.0, 0.62)), (7.0 + 1.2 * m, 1.8, 7.6), "wasp wing")
    for m in range(28):                                                    # the leaf
        x = -96.0 + 7.0 * m
        w = 74.0 * math.sin(math.pi * (0.1 + 0.8 * m / 27)) ** 0.7
        for s in (-1.0, 1.0):
            f.plate(at(x, -56.0 + 1.5 * math.sin(0.5 * m), s * (w * 0.25 + 2.0)), UP, RIGHT, (w * 0.5, 3.6, 6.4), "leaf")
        f.plate(at(x, -53.0 + 1.5 * math.sin(0.5 * m), 0.0), UP, RIGHT, (3.6, 5.0, 6.8), "midrib")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "GuardsItsKiller": (guards_its_killer, "A ladybird standing guard over the cocoon of the wasp that grew up inside it.", "Somebody else is doing the thinking. Some of them even get better afterwards. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
