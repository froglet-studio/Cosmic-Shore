#!/usr/bin/env python3
"""A dead log cut open: a curled grub, a centipede, a mouse asleep in its nest, toadstools on top and a salamander under it."""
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



def full_house(seed=0):
    """Life in a dead log, its near side cut away: a thick log lying along the ground with bracket fungi and a tuft of
    toadstools on its back, and inside it a fat curled beetle grub in its tunnel, a centipede, a round nest with a
    mouse asleep, and a salamander lying underneath."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + RIGHT * 7.0 - UP * 6.0, *a, **k)
    # the log's edge: bark above and below, a ring-marked end at the right
    for y, w in ((44, 8.0), (-30, 8.0)):
        for i in range(24):
            x = -98 + 7.4 * i
            f.plate(at(x, y + 1.6 * math.sin(1.7 * i), 2 * math.cos(2.3 * i)), NEAR, RIGHT, (w, 12.0, 6.9), "bark")
    for r in (37, 25, 13):
        n = max(8, round(TAU * r / 7.0))
        for i in range(n):
            a = TAU * i / n
            f.plate(at(82 + 0.42 * r * math.cos(a), 7 + r * math.sin(a), 6), NEAR, W.unit(RIGHT * -0.42 * math.sin(a) + UP * math.cos(a)), (3.6, 5.0, TAU * r / n * 0.8), "ring of the cut end")
    chain(f, ((-98, 38, 0), (-104, 22, 0), (-97, 8, 0), (-105, -8, 0), (-99, -26, 0)), 7.0, 7.0, "rotten end", 10.0, step=6.4)
    # on its back
    for x, k in ((-78, 1.0), (-60, 0.75)):
        for j in range(2):
            for m, w in enumerate((30, 22, 11)):
                bar(f, at(x + 3 * j - 0.5 * w * k, 53 + 17 * j + 4.6 * m, 4 - 2 * m), at(x + 3 * j + 0.5 * w * k, 53 + 17 * j + 4.6 * m, 4 - 2 * m), 4.2, 9.0, "bracket fungus", 6.0)
    for x, h in ((18, 36), (38, 52), (56, 30)):
        chain(f, ((x, 49, 0), (x + 1, 49 + h, 0)), 4.0, 3.6, "toadstool's stem", 4.0, step=5.2)
        shape(f, ((-12, 0), (-10, 8), (0, 14), (10, 8), (12, 0)), x + 1, 50 + h, 1.15, "toadstool's cap", 7.0, 2.8)
    # grub in its tunnel
    P = [(-70 + 15 * math.cos(a), 12 + 15 * math.sin(a), 0) for a in [0.5 + 4.6 * i / 14 for i in range(15)]]
    chain(f, P, 10.0, 10.0, "fat curled grub", 9.0, step=5.4)
    orb(f, P[0][0] + 4, P[0][1] - 8, 0, 6.6, "grub's head")
    for k in (2, 3, 4):
        px, py, _ = P[k]
        chain(f, ((-70 + 0.55 * (px + 70), 12 + 0.55 * (py - 12), 3), (-70 + 0.25 * (px + 70), 12 + 0.25 * (py - 12) - 2, 3)), 2.4, 2.0, "grub's leg", 2.4, step=4.0)
    # centipede
    C = [(-38 + 58 * t, 30 + 5 * math.sin(7 * t), 0) for t in [i / 12.0 for i in range(13)]]
    chain(f, C, 5.4, 4.0, "centipede", 4.6, step=4.8)
    for x, y, _ in C:
        for s in (-1.0, 1.0):
            chain(f, ((x, y + s * 3, 0), (x - 2, y + s * 9, 0)), 1.8, 1.4, "centipede's leg", 2.0, step=5.0)
    # nest and mouse
    ring = [(36 + 25 * math.cos(TAU * i / 26), 3 + 21 * math.sin(TAU * i / 26)) for i in range(26)]
    for i, (x, y) in enumerate(ring):
        a = TAU * i / 26
        for d in (0.0, 5.0):
            t = W.unit(at(-math.sin(a) + 0.35 * (1 if (i + d) % 2 else -1) * math.cos(a), math.cos(a) + 0.35 * (1 if (i + d) % 2 else -1) * math.sin(a)))
            f.plate(at(x + d * math.cos(a), y + d * math.sin(a), 1.5 * d), NEAR, t, (2.4, 3.0, 8.6), "grass of the nest")
    shape(f, ((15, -9), (17, 0), (11, 9), (-2, 12), (-11, 8), (-17, -2), (-15, -7), (-6, -10), (4, -11)), 36, 1, 1.0, "mouse asleep", 5.0, 3.1)
    shape(f, ((-4, -3), (-5, 3), (0, 6), (5, 3), (4, -3)), 28, 13, 1.0, "mouse's ear", 2.0, 2.4)
    # salamander beneath
    chain(f, ((44, -48, 0), (22, -45, 0), (-4, -48, 0), (-28, -46, 0), (-52, -49, 0), (-74, -45, 0)), 11.0, 2.6, "salamander", 8.0, step=5.2)
    shape(f, ((-6, -6), (-6, 6), (4, 7), (12, 3), (12, -3), (4, -7)), 50, -47, 1.0, "salamander's head", 1.0, 2.8, holes=((3, 2, 2.4),))
    for x, d in ((30, 7), (-22, -5)):
        chain(f, ((x, -52, 3), (x + d, -60, 6), (x + d + 6, -64, 6)), 3.8, 3.2, "salamander's leg", 3.6, step=4.6)
    chain(f, ((-100, -72, 0), (0, -70, 0), (96, -72, 0)), 7.0, 7.0, "ground", 14.0, step=8.0)
    lit(f, clear=9.0, far=170.0)
    del f.plate
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FullHouse": (full_house, "A dead log cut open: a curled grub, a centipede, a mouse asleep in its nest, toadstools on top and a salamander under it.", "It has never been so lively. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
