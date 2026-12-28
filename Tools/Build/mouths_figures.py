#!/usr/bin/env python3
"""Four insects' heads and what each eats with: a beetle's jaws, a butterfly's rolled tongue, a mosquito's needle and a fly's sponge."""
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




def knife_fork_straw(seed=0):
    """Four insects' heads and the tool each eats with, two above two: a beetle's jaws like pincers, with a bite of leaf; a
    butterfly's long tongue rolled up like a watch spring; a mosquito's needle, straight down into skin; and a fly's
    sponge on the end of its folding trunk."""
    f = Figure()

    def head(ox, oy, r, part, eye):
        n = 14
        shape(f, [(r * math.cos(TAU * i / n), 0.92 * r * math.sin(TAU * i / n)) for i in range(n)], ox, oy, 1.0, part, 1.0, 3.2, holes=(eye,))
    # beetle jaws, from above
    ox, oy = -62.0, 34.0
    shape(f, ((-24, -12), (-26, 6), (-16, 18), (16, 18), (26, 6), (24, -12)), ox, oy, 1.0, "beetle's head", 8.0, 3.5)
    for s in (-1.0, 1.0):
        shape(f, ((4, 17), (18, 19), (28, 34), (25, 52), (8, 62), (13, 48), (15, 38), (8, 30)), ox, oy, 1.0, "toothed jaw", 5.0, 3.4, flip=s)
        chain(f, ((ox + s * 25, oy + 6, 0), (ox + s * 37, oy + 14, 0), (ox + s * 42, oy + 28, 0)), 3.0, 4.4, "feeler", 3.0, step=5.0)
        orb(f, ox + s * 21, oy + 1, 6.0, 4.2, "eye")
    # butterfly
    ox, oy = 28.0, 50.0
    head(ox, oy, 17, "butterfly's head", (3, 3, 4.6))
    for d, L in ((1.45, 40), (1.05, 42)):
        e = at(ox, oy) + at(math.cos(d), math.sin(d)) * L
        bar(f, at(ox, oy) + at(math.cos(d), math.sin(d)) * 18, e, 2.2, 2.2, "clubbed feeler", 5.2)
        orb(f, float(e @ RIGHT), float(e @ UP), 0.0, 3.2, "club")
    pts = []
    n = 34
    for i in range(n + 1):
        a = 2.9 - 2.35 * TAU * i / n
        r = 26 - 21 * i / n
        pts.append((ox + 26 + r * math.cos(a), oy - 26 + r * math.sin(a), 0))
    chain(f, [(ox + 4, oy - 15, 0)] + pts, 3.4, 2.6, "rolled tongue", 3.2, step=5.0)
    # mosquito
    ox, oy = -58.0, -42.0
    head(ox, oy, 14, "mosquito's head", (3, 2, 4.0))
    shape(f, ((-9, -6), (-26, -4), (-34, 8), (-24, 20), (-8, 12)), ox - 4, oy + 2, 1.0, "its hump", 7.0, 3.2)
    bar(f, at(ox + 6, oy - 13), at(ox + 10, oy - 66), 2.6, 2.6, "needle", 5.4)
    for s, d in ((1.0, 0.35), (1.0, -0.15)):
        a, b = at(ox + 13, oy + 3), at(ox + 13, oy + 3) + at(math.cos(d), math.sin(d)) * 30
        bar(f, a, b, 1.9, 2.0, "feathery feeler", 5.0)
        for t in (0.35, 0.6, 0.85):
            c = a + (b - a) * t
            bar(f, c + UP * 3, c + UP * 9, 1.5, 1.8, "hair", 4.4)
            bar(f, c - UP * 3, c - UP * 9, 1.5, 1.8, "hair", 4.4)
    for k in range(9):
        x = ox - 34 + 9.6 * k
        if abs(x - ox - 9) > 5:
            f.plate(at(x, oy - 50), NEAR, RIGHT, (6.0, 12.0, 8.8), "skin")
    # fly
    ox, oy = 48.0, -40.0
    n = 16
    shape(f, [(23 * math.cos(TAU * i / n), 22 * math.sin(TAU * i / n)) for i in range(n)], ox, oy, 1.0, "fly's head", 1.0, 3.4, holes=((7, 5, 8.6),))
    n = 9
    for i in range(n):
        a = TAU * i / n
        f.plate(at(ox + 7 + 4.6 * math.cos(a), oy + 5 + 4.6 * math.sin(a), 2), NEAR, UP, (2.6, 4.0, 2.6), "facet of the big eye")
    chain(f, ((ox + 6, oy - 21, 0), (ox + 14, oy - 34, 0), (ox + 5, oy - 48, 0)), 7.0, 7.0, "folding trunk", 6.0, step=5.0)
    shape(f, ((-18, -9), (-14, 3), (14, 3), (18, -9)), ox + 5, oy - 55, 1.0, "sponge", 9.0, 3.2)
    bar(f, at(ox - 22, oy - 71), at(ox + 34, oy - 71), 3.4, 9.0, "table", 6.0)
    for s in (0.0, 1.0):
        bar(f, at(ox + 22, oy + 12 - 7 * s), at(ox + 34, oy + 17 - 8 * s), 2.2, 2.4, "short feeler", 4.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "KnifeForkStraw": (knife_fork_straw, "Four insects' heads and what each eats with: a beetle's jaws, a butterfly's rolled tongue, a mosquito's needle and a fly's sponge.", "Elbows off the table. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
