#!/usr/bin/env python3
"""Ducklings leaving home, and an elephant at sea."""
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


def just_jump():
    """Wood ducklings leaving home: a tall old trunk at the left with a round hole high up, a duckling looking out of the hole, three more falling one under another with their stubby wings and feet spread, and the mother duck on the water below, looking up."""
    f = Figure()
    X = -56.0
    hole = (X + 6.0, 74.0, 15.0)
    for i in range(8):                                                   # the trunk, upright strips broken round the hole
        x = X - 28.0 + 8.0 * i
        z = 13.0 * math.sqrt(max(0.0, 1.0 - ((x - X) / 34.0) ** 2))
        spans = [(-98.0, 112.0 + 4.0 * math.sin(2.1 * i))]
        if abs(x - hole[0]) < hole[2]:
            h = hole[2] * 1.15 * math.sqrt(1.0 - ((x - hole[0]) / hole[2]) ** 2) + 2.0
            spans = [(-98.0, hole[1] - h), (hole[1] + h, spans[0][1])]
        for u, v in spans:
            n = max(1, round((v - u) / 31.0))
            for m in range(n):
                f.plate(at(x, u + (v - u) * (m + 0.5) / n, z), NEAR, UP, (7.5, 9.0, (v - u) / n * 0.97), "bark")
    chain(f, ((X - 30.0, 60.0), (X - 42.0, 76.0), (X - 44.0, 100.0)), 13.0, 8.0, "limb", 11.0, step=9.0)
    def duckling(x, y, z, a):
        """Spread out in the air, belly down, tilted by a."""
        c, s = math.cos(a), math.sin(a)
        def p(u, v, w=0.0):
            return at(x + c * u - s * v, y + s * u + c * v, z + w)
        e, n = at(c, s), at(-s, c)
        for u, h in ((-8.0, 7.0), (-3.0, 13.0), (2.0, 14.0), (7.0, 11.0)):
            f.plate(p(u, 0.0), NEAR, n, (4.8, 12.0, h), "duckling")
        for u, h in ((11.0, 13.0), (16.0, 12.0)):
            f.plate(p(u, 8.0), NEAR, n, (4.8, 11.0, h), "duckling")
        f.plate(p(22.0, 6.4), NEAR, e, (3.6, 7.0, 6.6), "duckling")
        f.plate(p(14.6, 10.4, 6.6), NEAR, n, (3.2, 2.6, 3.2), "eye")
        for g in (-1.0, 1.0):                                            # stubby wings up, feet down
            f.plate(p(-1.0 + 5.0 * g, 13.0, 3.0 * g), NEAR, W.unit(n + e * 0.7 * g), (6.0, 3.0, 11.0), "wing")
            f.plate(p(-3.0 + 4.6 * g, -11.4, 3.0 * g), NEAR, W.unit(n * -1.0 + e * 0.6 * g), (4.6, 3.0, 8.0), "foot")
    duckling(38.0, 60.0, 4.0, -0.35)
    duckling(20.0, 22.0, 6.0, 0.25)
    duckling(44.0, -14.0, 2.0, -0.15)
    for dx, h in ((-3.6, 12.0), (1.4, 14.0), (6.4, 11.0)):               # the next one, in the doorway
        f.plate(at(hole[0] + dx, hole[1] - 4.0, 18.0), NEAR, UP, (4.8, 9.0, h), "duckling")
    f.plate(at(hole[0] + 12.0, hole[1] - 3.0, 19.0), NEAR, RIGHT, (3.6, 6.0, 6.6), "duckling")
    for i in range(14):                                                  # the pond
        f.plate(at(-84.0 + 13.0 * i, -101.0 + 0.8 * math.sin(2.0 * i)), UP, RIGHT, (52.0, 7.0, 12.2), "water")
    M = at(36.0, -92.0, 8.0)                                             # the mother, looking up
    for dx, b, u in ((-32.0, 8.0, 17.0), (-26.0, 2.0, 18.0), (-20.0, -2.0, 19.0), (-14.0, -3.0, 21.0), (-8.0, -3.0, 22.0), (-2.0, -3.0, 22.0), (4.0, -3.0, 21.0), (10.0, -2.0, 20.0), (16.0, 0.0, 24.0)):
        f.plate(M + at(dx, (b + u) / 2), NEAR, UP, (5.7, 26.0, u - b), "duck")
    for dx, b, u in ((21.6, 12.0, 37.0), (27.0, 23.0, 40.0), (32.4, 25.0, 39.0)):
        f.plate(M + at(dx, (b + u) / 2), NEAR, UP, (5.2, 13.0, u - b), "duck")
    f.plate(M + at(28.6, 34.0, 7.8), NEAR, UP, (3.8, 3.0, 3.8), "eye")
    f.plate(M + at(39.6, 36.0), NEAR, W.unit(at(1.0, 0.4)), (4.6, 8.0, 10.0), "duck")
    f.plate(M + at(22.0, 40.0), NEAR, W.unit(at(-1.0, -0.3)), (4.6, 5.0, 11.0), "duck")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def snorkel_included():
    """An elephant swimming, the sea cut open: the flat top of the water, above it only the crown of the elephant's head and the tip of its trunk held up to breathe, below it the whole great body with legs paddling, and a few small fish."""
    f = Figure()
    S = 34.0                                                             # the surface
    for i in range(15):
        x = -91.0 + 13.0 * i
        f.plate(at(x, S + 1.2 * math.sin(1.7 * i), -8.0), UP, RIGHT, (44.0, 5.0, 12.2), "water")
    for x, b, u in ((-62.0, -26.0, 4.0), (-54.0, -34.0, 13.0), (-46.0, -38.0, 18.0), (-38.0, -40.0, 21.0), (-30.0, -41.0, 22.0), (-22.0, -41.0, 22.0), (-14.0, -40.0, 21.0), (-6.0, -38.0, 20.0), (2.0, -35.0, 21.0), (10.0, -29.0, 24.0)):
        n = 2
        for m in range(n):
            f.plate(at(x, b + (u - b) * (m + 0.5) / n, 6.0), NEAR, UP, (7.6, 42.0, (u - b) / n * 0.98), "elephant")
    for x, b, u in ((18.0, -10.0, 42.0), (26.0, -8.0, 54.0), (34.0, -4.0, 57.0), (42.0, 2.0, 54.0), (49.6, 8.0, 44.0)):
        for m in range(2):
            f.plate(at(x, b + (u - b) * (m + 0.5) / 2, 6.0), NEAR, UP, (7.4, 32.0, (u - b) / 2 * 0.98), "elephant")
    for m, (x, h) in enumerate(((10.0, 26.0), (17.0, 34.0), (24.0, 31.0))):    # the ear, hanging
        f.plate(at(x, 16.0 - 1.0 * m, 25.0), NEAR, W.unit(at(0.12, 1.0)), (6.6, 4.0, h), "ear")
    f.plate(at(41.0, 27.0, 23.6), NEAR, UP, (4.6, 3.0, 4.6), "eye")
    chain(f, ((54.0, 20.0), (68.0, 14.0), (80.0, 24.0), (83.0, 44.0), (80.0, 64.0), (88.0, 76.0)), 13.0, 7.0, "trunk", 11.0, step=6.4, z=6.0)
    f.plate(at(58.0, 6.0, 15.0), NEAR, W.unit(at(1.0, 0.1)), (4.4, 4.4, 20.0), "tusk")
    for pts, z in ((((-50.0, -36.0), (-60.0, -62.0), (-78.0, -82.0)), 18.0), (((-40.0, -40.0), (-32.0, -66.0), (-42.0, -92.0)), -8.0), (((0.0, -34.0), (14.0, -58.0), (6.0, -84.0)), 18.0), (((6.0, -30.0), (30.0, -46.0), (46.0, -68.0)), -8.0)):
        chain(f, pts, 19.0, 15.0, "leg", 16.0, step=8.4, z=z)
    chain(f, ((-66.0, -4.0), (-78.0, -14.0), (-84.0, -32.0)), 4.0, 3.4, "tail", 4.0, z=6.0)
    for x, y in ((66.0, -26.0), (82.0, -44.0), (70.0, -62.0)):
        for dx, h in ((-4.6, 5.0), (0.0, 8.0), (4.6, 6.0)):
            f.plate(at(x + dx, y, 6.0), NEAR, UP, (4.2, 5.0, h), "fish")
        f.plate(at(x - 9.6, y, 6.0), NEAR, UP, (3.4, 3.0, 9.0), "fish")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "JustJump": (just_jump, "Wood ducklings leaping one by one from a hole high in a tree to their mother on the water.", "One day old, and no wings to speak of. Each element is its own plant."),
    "SnorkelIncluded": (snorkel_included, "An elephant swimming, only its brow and the tip of its trunk above the water.", "It swims for hours. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
