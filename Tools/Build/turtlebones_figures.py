#!/usr/bin/env python3
"""The skeleton of a sea turtle from above: ribs grown broad until they became the shell."""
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




def wears_its_ribs(seed=0):
    """A sea turtle's skeleton from above: a round shell seen as its bones, one line of backbone down the middle and
    eight pairs of ribs broadening until they meet a ring of plates round the edge, dark gaps left near the rim; a skull
    with two great eye holes, long front flippers of finger bones, short back ones, and a stub of tail."""
    f = Figure()
    def rim(a):
        return 58.0 * math.sin(a), -6.0 + 66.0 * math.cos(a) - 3.0 * math.cos(2 * a)
    for i in range(26):
        a, b = TAU * i / 26, TAU * (i + 1) / 26
        (x0, y0), (x1, y1) = rim(a), rim(b)
        f.plate(at((x0 + x1) / 2, (y0 + y1) / 2, -6.0), NEAR, W.unit(at(x1 - x0, y1 - y0)), (8.6, 6.0, math.hypot(x1 - x0, y1 - y0) * 0.9), "rim plate")
    for i in range(16):
        y = 52.0 - 7.6 * i
        if abs(y) > 8.0:
            f.plate(at(0.0, y, 9.0 - 0.002 * y * y), NEAR, UP, (7.6, 6.0, 6.8), "backbone")
    for k in range(8):
        a = math.radians(26.0 + 18.6 * k)
        x1, y1 = rim(a)
        y0 = 44.0 - 13.0 * k
        n = 9
        for s in (-1.0, 1.0):
            for i in range(n):
                q = (i + 0.5) / n
                x, y = 5.0 + (x1 - 9.0) * q, y0 + (y1 - y0) * q
                w = 11.6 if q < 0.62 else 4.2
                if math.hypot(x, y) < 9.0:
                    continue
                d = W.unit(at(s * (x1 - 9.0), y1 - y0))
                f.plate(at(s * x, y, 8.0 - 13.0 * q * q), NEAR, d, (w, 4.0, math.hypot(x1 - 9.0, y1 - y0) / n * 0.92), "rib")
    skull = ((0, 112), (9, 106), (17, 92), (19, 78), (10, 70), (-10, 70), (-19, 78), (-17, 92), (-9, 106))
    shape(f, skull, 0.0, 0.0, 1.0, "skull", 3.0, 3.6, holes=((8.6, 92, 5.2), (-8.6, 92, 5.2)))
    chain(f, ((0, 66), (0, 58)), 5.0, 5.0, "neck", 5.0, step=4.4)
    for s in (-1.0, 1.0):
        chain(f, ((34 * s, 46), (54 * s, 62)), 7.0, 6.6, "arm", 6.0, step=5.2)
        for g in (-3.0, 3.0):
            chain(f, (((57 - g * 0.5) * s, 65 + g), ((68 - g * 0.5) * s, 66 + g)), 4.0, 4.0, "forearm", 4.6, step=5.0)
        for x, y in ((74, 70), (74, 63), (79, 66), (79, 59)):
            f.plate(at(x * s, y), NEAR, UP, (4.6, 5.0, 4.6), "wrist")
        for P in (((82, 68), (98, 58), (112, 34), (116, 6)), ((82, 63), (94, 52), (104, 30), (107, 4)), ((80, 58), (89, 46), (95, 26), (97, 8)), ((76, 58), (82, 44), (86, 28))):
            chain(f, tuple((x * s, y) for x, y in P), 3.6, 2.2, "finger", 3.6, step=6.4)
        chain(f, ((26 * s, -64), (36 * s, -78)), 6.0, 5.0, "leg", 5.4, step=5.0)
        for x, y in ((40, -108), (50, -106), (59, -98), (64, -88)):
            chain(f, ((38 * s, -82), ((38 + x) / 2 * s + 1.0 * s, (-82 + y) / 2), (x * s, y)), 3.2, 2.2, "toe", 3.4, step=5.4)
    chain(f, ((0, -76), (0, -98)), 4.6, 2.4, "tail", 4.6, step=4.8)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WearsItsRibs": (wears_its_ribs, "The skeleton of a sea turtle from above: ribs grown broad until they became the shell.", "It cannot come out. It was never in there; it is the there. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
