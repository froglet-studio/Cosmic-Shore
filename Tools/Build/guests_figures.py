#!/usr/bin/env python3
"""Four flowers and the guest each is made for: a foxglove and a bee, a trumpet and a hummingbird, a cactus flower and a bat, a daisy and a butterfly."""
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




def table_for_one(seed=0):
    """Four flowers and who each is made for, two above two: a foxglove with a bee going in; a long red trumpet and a
    hummingbird; a cactus flower at night with a bat at it; and a wide flat daisy with a butterfly on top."""
    f = Figure()
    # foxglove
    ox, oy = -58.0, 48.0
    chain(f, ((ox - 14, oy - 40, 0), (ox - 14, oy, 0), (ox - 10, oy + 44, 0)), 4.4, 2.8, "foxglove's stem", 4.4, step=6.0)
    for y, L, w in ((36, 12, 6), (20, 20, 9), (0, 27, 12), (-23, 33, 14)):
        shape(f, ((0, 3), (0.55 * L, 0.5 * w), (L, 0.62 * w), (L + 3, -0.9 * w), (0.6 * L, -0.6 * w), (0, -3)), ox - 10, oy + y, 1.0, "bell", 6.0, 3.2)
    for y in (28, 8, -14):
        bar(f, at(ox - 17, oy + y), at(ox - 30, oy + y + 7), 5.0, 3.0, "leaf", 5.0)
    bx, by = ox + 36, oy - 32
    for i, w in enumerate((8, 11, 12, 9)):
        f.plate(at(bx + 5.4 * i - 4, by), NEAR, UP, (4.0, 8.0, w), "bee")
    for d in (1.9, 1.3):
        bar(f, at(bx + 3, by + 6), at(bx + 3 + 16 * math.cos(d), by + 6 + 16 * math.sin(d)), 6.4, 2.2, "bee's wing", 4.8)
    # trumpet and hummingbird
    ox, oy = 58.0, 50.0
    shape(f, ((-50, -4), (-50, 4), (-24, 6), (-10, 18), (-7, 0), (-10, -18), (-24, -6)), ox, oy, 1.0, "long trumpet", 7.0, 3.0)
    chain(f, ((ox - 50, oy, 0), (ox - 56, oy - 14, 0), (ox - 50, oy - 36, 0)), 3.4, 3.6, "its stalk", 3.6, step=5.0)
    bar(f, at(ox - 12, oy), at(ox + 15, oy + 1), 2.2, 2.6, "long bill", 5.0)
    orb(f, ox + 20, oy + 2, 0.0, 5.6, "hummingbird's head")
    shape(f, ((-7, 8), (2, 10), (11, 0), (13, -14), (6, -18), (-3, -8)), ox + 27, oy - 9, 1.0, "hummingbird", 7.0, 2.8)
    for k in range(4):
        d = 1.15 - 0.24 * k
        bar(f, at(ox + 30, oy - 3, 3), at(ox + 30, oy - 3, 3) + at(math.cos(d), math.sin(d)) * (36 - 4 * k), 4.6, 2.2, "wing", 5.2)
    for d in (5.0, 5.3):
        bar(f, at(ox + 38, oy - 27), at(ox + 38 + 15 * math.cos(d), oy - 27 + 15 * math.sin(d)), 4.0, 2.6, "tail", 4.8)
    # cactus flower and bat
    ox, oy = -58.0, -84.0
    for x, h in ((-13, -8), (-6.5, -3), (0, -1), (6.5, -3), (13, -8)):
        bar(f, at(ox + x, oy - 34), at(ox + x, oy + h), 5.4, 8.0, "round-topped cactus", 5.6)
    for y in (-28, -18, -8):
        for s in (-1.0, 1.0):
            bar(f, at(ox + s * 18, oy + y), at(ox + s * 26, oy + y + 4), 1.7, 2.0, "spine", 4.4)
    for k in range(5):
        d = 0.5 + 2.14 * k / 4
        bar(f, at(ox + 3 * math.cos(d), oy + 3), at(ox + 19 * math.cos(d), oy + 3 + 14 * math.sin(d)), 6.4, 3.0, "white petal", 5.0)
    cy = oy + 44
    shape(f, ((-7, -10), (-9, 2), (-5, 10), (5, 10), (9, 2), (7, -10)), ox, cy, 1.0, "bat", 7.0, 2.8)
    orb(f, ox, cy - 13, 4.0, 5.4, "bat's head")
    for s in (-1.0, 1.0):
        bar(f, at(ox + s * 5, cy - 9, 4), at(ox + s * 10, cy + 1, 6), 4.0, 2.4, "ear", 4.6)
        shape(f, ((9, 4), (22, 20), (42, 22), (54, 4), (46, 3), (41, -10), (33, 0), (26, -11), (19, -1), (10, -6)), ox, cy, 1.0, "bat's wing", 2.0, 3.6, flip=s)
    bar(f, at(ox, cy - 18, 4), at(ox, cy - 27, 2), 2.0, 2.2, "long tongue", 4.6)
    # daisy and butterfly
    ox, oy = 50.0, -64.0
    chain(f, ((ox - 4, oy - 38, 0), (ox + 2, oy - 22, 0), (ox, oy - 8, 0)), 4.0, 4.0, "daisy's stem", 4.0, step=5.0)
    for s in (-1.0, 1.0):
        for k in range(5):
            bar(f, at(ox + s * (9 + 0.6 * k), oy - 4 + 1.6 * k, 6 - 3 * k), at(ox + s * (43 - 5.4 * k), oy - 9 + 4.4 * k, 6 - 3 * k), 5.4, 3.0, "white petal", 5.4)
    shape(f, ((-14, -3), (-11, 5), (0, 9), (11, 5), (14, -3)), ox, oy + 1, 1.0, "yellow middle", 9.0, 2.7)
    bar(f, at(ox - 6, oy + 14), at(ox + 12, oy + 19), 4.0, 4.4, "butterfly", 4.6)
    chain(f, ((ox - 8, oy + 14, 0), (ox - 9, oy + 9, 0)), 1.8, 1.8, "its straw", 2.0, step=4.0)
    for d in (2.5, 2.1):
        bar(f, at(ox - 7, oy + 16), at(ox - 7 + 14 * math.cos(d), oy + 16 + 14 * math.sin(d)), 1.6, 1.8, "feeler", 4.6)
    shape(f, ((-2, 0), (-10, 24), (4, 36), (17, 30), (14, 12), (6, 0)), ox + 0, oy + 18, 1.0, "wing", 2.0, 3.0)
    shape(f, ((4, 0), (14, 12), (30, 16), (32, 6), (22, -4), (10, -4)), ox + 3, oy + 18, 1.0, "hind wing", 2.0, 2.9)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TableForOne": (table_for_one, "Four flowers and the guest each is made for: a foxglove and a bee, a trumpet and a hummingbird, a cactus flower and a bat, a daisy and a butterfly.", "Booked for the season. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
