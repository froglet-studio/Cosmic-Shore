#!/usr/bin/env python3
"""Four diatoms in their glass shells: a round one, a boat, one with three corners and a zigzag chain."""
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



def glass_houses(seed=0):
    """Four diatoms, one-celled algae in shells of glass, as a microscope shows them, two over two: a round one with spokes
    and rows of pores; a long boat with ribs either side of its seam; a three-cornered one; and a chain of cells joined
    corner to corner in a zigzag."""
    f = Figure()
    # round
    ox, oy = -56.0, 54.0
    for r, w, n in ((44, 5.0, 40), (30, 3.0, 28), (11, 3.4, 11)):
        for i in range(n):
            a = TAU * i / n
            f.plate(at(ox + r * math.cos(a), oy + r * math.sin(a)), NEAR, at(-math.sin(a), math.cos(a)), (w, 6.0, TAU * r / n * 0.92), "ring of the glass lid")
    for i in range(24):
        a = TAU * i / 24
        for r0, r1 in (((14, 27), (33, 41)) if i % 2 == 0 else ((33, 41),)):
            bar(f, at(ox + r0 * math.cos(a), oy + r0 * math.sin(a)), at(ox + r1 * math.cos(a), oy + r1 * math.sin(a)), 2.2, 4.0, "spoke", 6.0)
    f.plate(at(ox, oy), NEAR, UP, (6.0, 5.0, 6.0), "middle knob")
    # boat, slanted
    ox, oy = 52.0, 48.0
    a0 = math.radians(62)
    c, s = math.cos(a0), math.sin(a0)
    T = lambda u, v: (ox + u * c - v * s, oy + u * s + v * c)
    half = lambda u: 17.0 * (1 - (abs(u) / 54.0) ** 2.2)
    P = [T(u, half(u)) for u in range(-54, 55, 6)] + [T(u, -half(u)) for u in range(48, -54, -6)]
    rim(f, P, "edge of the glass boat", 4.0, 6.0)
    for d in (-1.0, 1.0):
        A, B = T(d * 5, 0), T(d * 48, 0)
        bar(f, at(*A), at(*B), 2.8, 5.0, "seam down the middle", 6.0)
        for i in range(8):
            u = d * (7 + 5.2 * i)
            for q in (-1.0, 1.0):
                h = half(u) - 3
                if h > 4:
                    A, B = T(u, q * 3), T(u, q * h)
                    bar(f, at(*A), at(*B), 2.4, 3.6, "rib", 5.4)
    f.plate(at(ox, oy), NEAR, at(c, s), (9.0, 5.0, 7.0), "knot in the seam")
    # three corners
    ox, oy = -56.0, -60.0
    R = lambda a: 34.0 + 9.0 * math.cos(3 * (a - math.pi / 2))
    for k, w in ((1.0, 5.0), (0.62, 3.0)):
        rim(f, [(ox + k * R(a) * math.cos(a), oy + k * R(a) * math.sin(a)) for a in [TAU * i / 36 for i in range(36)]], "edge of the three-cornered lid", w, 6.0, step=5.2)
    for i in range(30):
        a = TAU * i / 30
        r = R(a)
        bar(f, at(ox + 0.70 * r * math.cos(a), oy + 0.70 * r * math.sin(a)), at(ox + 0.92 * r * math.cos(a), oy + 0.92 * r * math.sin(a)), 2.0, 3.6, "short rib", 5.0)
    for i in range(3):
        a = math.pi / 2 + TAU * i / 3
        orb(f, ox + 37 * math.cos(a), oy + 37 * math.sin(a), 4, 4.4, "knob in the corner")
        for r in (0, 7, 14):
            f.plate(at(ox + r * math.cos(a), oy + r * math.sin(a), 1), NEAR, at(math.cos(a), math.sin(a)), (3.4, 4.0, 3.4), "pore")
    # zigzag chain
    px, py = 6.0, -76.0
    up = True
    for i in range(7):
        a = math.radians(64 if up else -64)
        L, W = 40.0, 8.4
        d, e = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        if not up:
            e = -e
        o = np.array((px, py))
        mid = o + d * L / 2
        P = [mid + d * (u * L / 2) + e * (v * W / 2) for u, v in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
        rim(f, [(float(p[0]), float(p[1])) for p in P], "glass box of one cell", 2.8, 6.0, step=5.2)
        for u in (-0.5, 0.0, 0.5):
            q = mid + d * (u * L / 2)
            f.plate(at(float(q[0]), float(q[1])), NEAR, at(float(d[0]), float(d[1])), (3.2, 4.0, 3.2), "green grain")
        px, py = [float(v) for v in o + d * L + np.array((3.4, 0.0))]
        up = not up
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "GlassHouses": (glass_houses, "Four diatoms in their glass shells: a round one, a boat, one with three corners and a zigzag chain.", "They made one breath in five of yours. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
