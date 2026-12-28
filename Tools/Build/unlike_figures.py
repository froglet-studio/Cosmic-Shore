#!/usr/bin/env python3
"""Four mothers above and their young below: butterfly and caterpillar, frog and tadpole, beetle and grub, jellyfish and its stalked cup."""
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




def nothing_like_their_mother(seed=0):
    """Four mothers and what their young look like, each young one below its mother: a butterfly and a caterpillar; a frog
    and a tadpole; a beetle and a fat bent grub; and a jellyfish and the little stalked cup it grows from."""
    f = Figure()

    def arrow_up(x, y):
        bar(f, at(x, y - 9), at(x, y + 5), 3.0, 3.4, "arrow", 4.8)
        for s in (-1.0, 1.0):
            bar(f, at(x, y + 9), at(x + s * 6, y + 2), 3.0, 3.4, "arrow", 4.4)
    # butterfly
    ox, oy = -88.0, 56.0
    for s in (-1.0, 1.0):
        shape(f, ((3, 4), (10, 22), (26, 32), (32, 24), (26, 8), (12, 0)), ox, oy, 0.95, "front wing", 2.0, 3.2, flip=s)
        shape(f, ((3, 0), (14, -2), (25, -10), (22, -24), (10, -25), (4, -12)), ox, oy, 0.95, "hind wing", 2.0, 3.0, flip=s)
        chain(f, ((ox + s * 2, oy + 15, 3), (ox + s * 7, oy + 27, 3), (ox + s * 11, oy + 35, 3)), 1.8, 1.8, "feeler", 2.0, step=4.8)
    bar(f, at(ox, oy - 19, 3), at(ox, oy + 14, 3), 5.0, 6.0, "body", 5.0)
    arrow_up(ox, -6)
    pts = [(ox - 24 + 7.0 * i, -72 + 9 * math.sin(math.pi * max(0, i - 1) / 4.0) * (1 if i < 6 else 0) + 0.8 * i) for i in range(8)]
    for i, (x, y) in enumerate(pts):
        orb(f, x, y, 0.0, 5.8 if i < 7 else 6.6, "caterpillar", 5.0)
        if i in (0, 1, 5, 6):
            bar(f, at(x, y - 6), at(x, y - 11), 2.4, 3.0, "stub leg", 4.4)
    for d in (1.2, 1.8):
        bar(f, at(pts[-1][0], pts[-1][1] + 6), at(pts[-1][0] + 9 * math.cos(d), pts[-1][1] + 6 + 9 * math.sin(d)), 1.8, 2.0, "horn", 4.4)
    # frog from above
    ox, oy = -30.0, 56.0
    shape(f, ((-9, -16), (-12, 0), (-9, 14), (0, 22), (9, 14), (12, 0), (9, -16)), ox, oy, 1.0, "frog", 8.0, 3.0)
    for s in (-1.0, 1.0):
        orb(f, ox + s * 8, oy + 15, 5.0, 3.6, "eye")
        chain(f, ((ox + s * 10, oy + 6, 0), (ox + s * 20, oy + 2, 0), (ox + s * 18, oy + 14, 0)), 3.6, 3.0, "front leg", 3.4, step=4.6)
        chain(f, ((ox + s * 8, oy - 14, 0), (ox + s * 22, oy - 6, 0), (ox + s * 13, oy - 24, 0), (ox + s * 23, oy - 28, 0)), 5.0, 4.0, "folded leg", 4.0, step=4.6)
    arrow_up(ox, -6)
    n = 12
    shape(f, [(11 * math.cos(TAU * i / n), 13 * math.sin(TAU * i / n)) for i in range(n)], ox, -56, 1.0, "tadpole", 9.0, 2.9, holes=((-4, 4, 1.9), (4, 4, 1.9)))
    chain(f, ((ox, -70, 0), (ox + 5, -80, 0), (ox - 4, -91, 0), (ox + 3, -102, 0)), 8.0, 2.6, "tail", 3.4, step=4.8)
    # beetle
    ox, oy = 30.0, 56.0
    for s in (-1.0, 1.0):
        shape(f, ((1, 8), (10, 8), (14, -4), (11, -20), (4, -27), (1, -27)), ox + s * 0.8, oy, 1.0, "wing case", 8.0, 2.8, flip=s)
        for y, dy in ((9, 9), (-2, -1), (-12, -12)):
            chain(f, ((ox + s * 12, oy + y, 0), (ox + s * 21, oy + y + 0.5 * dy, 0), (ox + s * 24, oy + y + dy - 4, 0)), 2.4, 2.0, "leg", 2.6, step=4.6)
        chain(f, ((ox + s * 3, oy + 28, 0), (ox + s * 10, oy + 34, 0)), 2.4, 3.6, "feeler", 2.4, step=4.4)
    shape(f, ((-12, -4), (-10, 6), (10, 6), (12, -4)), ox, oy + 13, 1.0, "shoulders", 7.0, 2.7)
    orb(f, ox, oy + 24, 0.0, 5.4, "head")
    arrow_up(ox, -6)
    for i in range(9):
        a = 2.75 - 3.9 * i / 8 + 0.4
        x, y = ox + 17 * math.cos(a), -74 + 18 * math.sin(a)
        orb(f, x, y, 0.0, 7.6 - 0.42 * abs(i - 5), "fat bent grub", 5.4)
        if i in (0, 1, 2):
            u = at(math.cos(a), math.sin(a))
            bar(f, at(x, y) - u * 7, at(x, y) - u * 13, 1.8, 2.2, "small leg", 4.4)
    # jellyfish
    ox, oy = 88.0, 56.0
    shape(f, ((-25, 0), (-21, 14), (-10, 24), (10, 24), (21, 14), (25, 0)), ox, oy + 8, 1.0, "jellyfish", 12.0, 3.5)
    for k in range(7):
        x = -21 + 7 * k
        chain(f, ((ox + x, oy + 4, 0), (ox + x + 3 * (-1) ** k, oy - 12, 0), (ox + x - 2, oy - 27 + 3 * (k % 2), 0)), 2.2, 1.8, "stinging thread", 2.6, step=5.0)
    arrow_up(ox, -6)
    bar(f, at(ox - 24, -105), at(ox + 24, -105), 6.0, 10.0, "rock", 6.4)
    chain(f, ((ox, -101, 0), (ox, -82, 0)), 4.0, 5.0, "stalk", 4.4, step=4.8)
    shape(f, ((-5, -8), (-12, 7), (12, 7), (5, -8)), ox, -74, 1.0, "cup", 8.0, 2.8)
    for k in range(7):
        d = 0.35 + 2.44 * k / 6
        bar(f, at(ox - 9 + 3 * (6 - k), -65), at(ox - 9 + 3 * (6 - k) + 17 * math.cos(d), -65 + 17 * math.sin(d)), 1.9, 2.2, "small arm", 4.8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NothingLikeTheirMother": (nothing_like_their_mother, "Four mothers above and their young below: butterfly and caterpillar, frog and tadpole, beetle and grub, jellyfish and its stalked cup.", "They have their father's eyes. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
