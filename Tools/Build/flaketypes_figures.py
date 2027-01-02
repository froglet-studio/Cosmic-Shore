#!/usr/bin/env python3
"""Four shapes of snow: a feathered star, a flat plate, a column and a bundle of needles."""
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




def four_kinds_of_flake(seed=0):
    """Snow comes in four plain shapes, two above two: the feathered six-armed star; the flat six-sided plate; the
    column, a stub of a six-sided pencil; and the needles, a crossed bundle of long thin splinters."""
    f = Figure()
    # star
    ox, oy = -58.0, 50.0
    for k in range(6):
        a = math.pi / 2 + TAU * k / 6
        u = at(math.cos(a), math.sin(a))
        c = at(ox, oy)
        bar(f, c + u * 7, c + u * 48, 3.6, 4.0, "arm of the star", 5.4)
        for r, L in ((16, 9), (26, 14), (36, 10)):
            for s in (-1.0, 1.0):
                b = a + s * math.pi / 3
                p = c + u * r + at(math.cos(b), math.sin(b)) * 3.4
                bar(f, p, p + at(math.cos(b), math.sin(b)) * L, 2.6, 3.0, "side branch", 5.0)
    f.plate(at(ox, oy), NEAR, UP, (8.0, 4.0, 8.0), "middle")
    # plate
    ox, oy = 58.0, 50.0

    def hexa(r, a0=0.0):
        return [(ox + r * math.cos(a0 + TAU * k / 6), oy + r * math.sin(a0 + TAU * k / 6)) for k in range(6)]
    rim(f, hexa(44), "flat plate", 6.0, 5.0, step=5.6)
    rim(f, hexa(32), "flat plate", 6.0, 5.0, step=5.4)
    rim(f, hexa(14), "flat plate", 5.0, 5.0, step=5.0)
    for k in range(6):
        a = TAU * (k + 0.5) / 6
        u = at(math.cos(a), math.sin(a))
        bar(f, at(ox, oy) + u * 15, at(ox, oy) + u * 24, 3.0, 4.0, "spoke", 4.6)
    # column
    ox, oy = -50.0, -46.0
    tilt = 0.32
    ax = at(math.cos(tilt), math.sin(tilt) * 0.9, 0.35)
    ax = ax / np.linalg.norm(ax)
    p1 = np.cross(ax, UP)
    p1 = p1 / np.linalg.norm(p1)
    p2 = np.cross(p1, ax)
    R6 = 21.0
    for k in range(6):
        a, b = TAU * k / 6, TAU * (k + 1) / 6
        m = (a + b) / 2
        n = p1 * math.cos(m) + p2 * math.sin(m)
        w = np.cross(n, ax)
        for j in range(8):
            for q in (-0.5, 0.5):
                f.plate(at(ox, oy) + n * R6 * 0.866 + ax * (j - 3.5) * 10.4 + w * q * 9.4, n, ax, (8.6, 3.0, 9.6), "six-sided column")
    for s in (-1.0, 1.0):
        for k in range(6):
            a = TAU * (k + 0.5) / 6
            n = p1 * math.cos(a) + p2 * math.sin(a)
            f.plate(at(ox, oy) + n * 9.5 + ax * s * 42.5, ax * s, n, (8.4, 2.6, 8.4), "end of the column")
    # needles
    ox, oy = 54.0, -50.0
    for i, (d, dx, dy, L) in enumerate(((0.62, 0, 0, 52), (0.78, -9, 5, 40), (0.5, 8, -6, 44), (2.45, 2, 4, 48), (2.3, -6, -6, 38), (1.5, 1, 0, 44))):
        z = -14 + 5.6 * i
        u = at(math.cos(d), math.sin(d))
        c = at(ox + dx, oy + dy, z)
        bar(f, c - u * L, c + u * L, 3.0, 3.6, "needle", 6.2)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourKindsOfFlake": (four_kinds_of_flake, "Four shapes of snow: a feathered star, a flat plate, a column and a bundle of needles.", "Only one of them gets on the cards. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
