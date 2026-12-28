#!/usr/bin/env python3
"""Four larders: a shrike's thorn twig, a leopard's kill up a tree, a mole's room of worms and a honeycomb."""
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




def for_later(seed=0):
    """Four larders, two above two: a shrike beside its thorn twig with a beetle and a lizard stuck on the thorns; a
    leopard's antelope hung over a bough with the leopard above it; a mole in its tunnel by a chamber full of worms; and
    a bee at a comb, some cells capped, with a drop of honey hanging."""
    f = Figure()
    # shrike
    ox, oy = -58.0, 52.0
    chain(f, ((ox - 50, oy - 26, 0), (ox - 10, oy - 18, 0), (ox + 24, oy - 6, 0), (ox + 50, oy + 14, 0)), 4.4, 3.4, "thorn twig", 5.0, step=5.6)
    for x, y, d in ((-38, -22, 1.9), (-2, -15, 1.7), (14, -10, 1.5), (36, 4, 1.8), (46, 12, 0.8), (6, -14, -1.4), (-24, -22, -1.6), (30, 0, -1.2)):
        bar(f, at(ox + x, oy + y), at(ox + x, oy + y) + at(math.cos(d), math.sin(d)) * 13, 2.2, 2.6, "thorn", 5.0)
    shape(f, ((-10, -14), (-13, 0), (-6, 14), (6, 20), (14, 14), (12, 0), (4, -12)), ox - 26, oy + 4, 1.0, "shrike", 6.0, 3.3)
    shape(f, ((-9, -6), (-9, 5), (-1, 9), (7, 5), (8, -3), (0, -8)), ox - 17, oy + 28, 1.0, "head", 6.0, 2.9, holes=((2, 1, 2.3),))
    chain(f, ((ox - 9, oy + 29, 0), (ox - 1, oy + 27, 0), (ox + 1, oy + 22, 0)), 3.4, 2.6, "hooked bill", 4.0, step=4.0)
    chain(f, ((ox - 34, oy - 8, 0), (ox - 46, oy - 16, 0), (ox - 54, oy - 22, 0)), 5.0, 4.0, "tail", 3.4, step=5.0)
    orb(f, ox + 14, oy + 6, 0.0, 6.0, "beetle")
    for s in (-1.0, 1.0):
        for d in (0.5, 0.0, -0.5):
            bar(f, at(ox + 14 + s * 7, oy + 6 + 5 * d), at(ox + 14 + s * 14, oy + 6 + 13 * d), 1.8, 2.0, "beetle's leg", 4.4)
    chain(f, ((ox + 38, oy + 40, 4), (ox + 34, oy + 28, 4), (ox + 38, oy + 14, 4), (ox + 32, oy + 0, 4), (ox + 38, oy - 18, 4)), 6.0, 2.4, "lizard", 4.4, step=4.8)
    for y, s in ((30, -1), (30, 1), (14, -1), (14, 1)):
        bar(f, at(ox + 36 + 4 * s, oy + y, 4), at(ox + 36 + 13 * s, oy + y - 5, 4), 2.6, 2.6, "lizard's leg", 4.4)
    # leopard
    ox, oy = 58.0, 54.0
    chain(f, ((ox + 58, oy - 48, 0), (ox + 56, oy - 20, 0), (ox + 58, oy + 40, 0)), 10.0, 8.0, "tree", 9.0, step=6.4)
    chain(f, ((ox + 52, oy - 4, 0), (ox + 0, oy + 2, 0), (ox - 48, oy + 4, 0)), 6.4, 4.6, "bough", 7.0, step=6.0)
    shape(f, ((-26, 0), (-28, 10), (-14, 14), (6, 13), (20, 12), (24, 4), (16, 0)), ox + 6, oy + 5, 1.0, "leopard", 6.0, 3.4, holes=((-16, 7, 2.0), (-6, 8, 2.0), (4, 6, 2.0), (12, 7, 2.0)))
    shape(f, ((-9, 4), (-10, 13), (-4, 9), (4, 9), (10, 13), (9, 4), (6, -5), (-6, -5)), ox + 34, oy + 18, 1.0, "leopard's face", 10.0, 2.8, holes=((-4, 2, 1.9), (4, 2, 1.9)))
    chain(f, ((ox - 20, oy + 10, 3), (ox - 32, oy - 4, 8), (ox - 31, oy - 24, 8), (ox - 38, oy - 32, 8)), 4.4, 3.6, "leopard's tail", 4.0, step=5.0)
    chain(f, ((ox - 6, oy + 4, 9), (ox - 6, oy - 14, 9)), 4.4, 4.0, "leg hanging", 4.0, step=4.8)
    shape(f, ((-5, 8), (5, 8), (8, -8), (4, -20), (-6, -18), (-8, -4)), ox + 16, oy - 12, 1.0, "antelope", 7.0, 3.2)
    for x, d in ((9, -6), (13, -2), (20, 2), (24, 5)):
        chain(f, ((ox + x, oy - 30, 0), (ox + x + d, oy - 46, 0)), 2.6, 2.2, "antelope's leg", 3.0, step=4.8)
    # mole
    ox, oy = -58.0, -72.0
    for k in range(13):
        if abs(k - 3) > 1:
            f.plate(at(ox - 58 + 9.4 * k, oy + 36), NEAR, RIGHT, (6.0, 12.0, 8.6), "ground")
    for r, w in ((0, 19), (1, 13), (2, 6)):
        for k in range(4 - r):
            f.plate(at(ox - 30 - w + 2 * w * (k + 0.5) / (4 - r), oy + 42 + 6.4 * r), NEAR, RIGHT, (5.6, 10.0, 2 * w / (4 - r) - 1), "molehill")
    chain(f, ((ox - 60, oy + 12, 0), (ox - 20, oy + 10, 0), (ox + 6, oy + 6, 0)), 4.4, 4.4, "tunnel roof", 9.0, step=6.0)
    chain(f, ((ox - 60, oy - 22, 0), (ox - 20, oy - 24, 0), (ox + 6, oy - 20, 0)), 4.4, 4.4, "tunnel floor", 9.0, step=6.0)
    n = 20
    rim(f, [(ox + 32 + 27 * math.cos(a), oy - 8 + 27 * math.sin(a)) for a in [math.pi * (0.86 - 1.72 * i / 18) for i in range(19)]], "larder", 4.4, 9.0, closed=False, step=5.6)
    shape(f, ((-24, -8), (-25, 6), (-10, 11), (8, 9), (22, 2), (26, -4), (12, -9)), ox - 32, oy - 9, 1.0, "mole", 8.0, 3.4)
    for d in (-0.5, -0.1, 0.3, 0.7):
        bar(f, at(ox - 20, oy - 15, 9), at(ox - 20, oy - 15, 9) + at(math.cos(d), math.sin(d)) * 14, 3.0, 3.0, "spade of a hand", 4.8)
    bar(f, at(ox - 57, oy - 8), at(ox - 66, oy - 3), 3.0, 3.0, "tail", 4.6)
    for k, (x, y, a) in enumerate(((20, -20, 0.1), (40, -22, 0.0), (24, -8, 0.4), (44, -8, -0.3), (30, 4, 0.2))):
        pts = [(ox + x - 8 + 4.4 * i, oy + y + 3.4 * math.sin(1.7 * i + k) + a * 4 * i, 3 * (-1) ** k) for i in range(5)]
        chain(f, pts, 2.8, 2.4, "worm", 3.0, step=4.4)
    # bees
    ox, oy = 60.0, -72.0
    for i, (q, r) in enumerate(((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2))):
        cx, cy = ox - 26 + 26.0 * q + 13.0 * (r % 2), oy + 26 - 22.5 * r
        pts = [(cx + 13.6 * math.cos(TAU * k / 6 + math.pi / 6), cy + 13.6 * math.sin(TAU * k / 6 + math.pi / 6)) for k in range(6)]
        rim(f, pts, "wax", 3.0, 9.0, step=6.6)
        if i in (0, 3, 4, 7):
            shape(f, [(9.4 * math.cos(TAU * k / 6 + math.pi / 6), 9.4 * math.sin(TAU * k / 6 + math.pi / 6)) for k in range(6)], cx, cy, 1.0, "honey", 4.0, 3.2)
    for r, y in ((2.4, -36), (4.4, -43), (3.4, -50)):
        orb(f, ox + 1, oy + y, 0.0, r, "drop of honey")
    bx, by = ox + 44, oy - 44
    for k, r in enumerate((4.4, 6.0, 5.4, 4.0)):
        orb(f, bx - 12 + 9.0 * k, by - 1.4 * k, 4.0, r, "bee")
    for d in (1.2, 1.9):
        bar(f, at(bx, by + 6, 4), at(bx, by + 6, 4) + at(math.cos(d), math.sin(d)) * 18, 6.0, 2.4, "bee's wing", 5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ForLater": (for_later, "Four larders: a shrike's thorn twig, a leopard's kill up a tree, a mole's room of worms and a honeycomb.", "The worms are still alive. Sorry. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
