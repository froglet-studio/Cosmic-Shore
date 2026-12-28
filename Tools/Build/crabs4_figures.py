#!/usr/bin/env python3
"""Four crabs from above: a fiddler, a spider crab, a coconut crab and a horseshoe crab."""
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



def sideways_club(seed=0):
    """Four crabs from above, two over two: a fiddler with one claw as big as itself; a spider crab with a pear of a body and
    very long thin legs; a coconut crab, long and heavy with thick claws; and a horseshoe crab, a smooth helmet with a
    long spike for a tail."""
    f = Figure()

    def legs(ox, oy, rows, w=3.6):
        for s in (-1.0, 1.0):
            for (x0, y0), (x1, y1), (x2, y2) in rows:
                chain(f, ((ox + s * x0, oy + y0, 0), (ox + s * x1, oy + y1, 2), (ox + s * x2, oy + y2, 0)), w, 0.6 * w, "leg", 3.0, step=5.0)

    def claw(x, y, a, k, part="claw", z=3, flip=1.0):
        c, s = math.cos(a), math.sin(a)
        P = ((-4, -5), (-5, 3), (3, 9), (12, 10), (22, 7), (13, 3.4), (12, 0.6), (21, -2), (12, -6), (3, -8))
        shape(f, [(p * c - flip * q * s, p * s + flip * q * c) for p, q in P], x, y, k, part, z, 3.0)
    # fiddler
    ox, oy = -56.0, 52.0
    shape(f, ((-20, 12), (0, 14), (20, 12), (22, 6), (14, -10), (0, -14), (-14, -10), (-22, 6)), ox, oy, 1.0, "square shell", 4.0, 3.6)
    legs(ox, oy, (((20, 4), (32, 9), (41, -2)), ((18, -1), (30, 0), (38, -13)), ((15, -7), (26, -10), (31, -24)), ((10, -11), (17, -20), (19, -33))))
    for s in (-1.0, 1.0):
        chain(f, ((ox + s * 6, oy + 14, 4), (ox + s * 7, oy + 25, 6)), 2.4, 2.4, "eye stalk", 2.4, step=5.0)
        f.plate(at(ox + s * 7, oy + 28, 6), NEAR, UP, (4.4, 4.0, 4.4), "eye")
    chain(f, ((ox - 17, oy + 11, 3), (ox - 30, oy + 18, 4), (ox - 31, oy + 26, 5)), 5.4, 5.4, "arm", 5.0, step=5.0)
    claw(ox - 27, oy + 33, 0.32, 1.75, "claw as big as the crab", 7)
    chain(f, ((ox + 17, oy + 11, 3), (ox + 25, oy + 17, 4), (ox + 19, oy + 21, 5)), 3.0, 2.4, "small feeding claw", 3.0, step=5.0)
    # spider crab
    ox, oy = 58.0, 50.0
    shape(f, ((0, 21), (-6, 13), (-13, 2), (-13, -8), (-6, -15), (6, -15), (13, -8), (13, 2), (6, 13)), ox, oy, 1.0, "pear of a body", 4.0, 3.4)
    legs(ox, oy, (((11, 5), (27, 24), (45, 13)), ((13, 0), (32, 8), (50, -10)), ((12, -7), (30, -9), (43, -30)), ((8, -13), (19, -23), (26, -44))), 3.4)
    for s in (-1.0, 1.0):
        chain(f, ((ox + s * 7, oy + 12, 2), (ox + s * 14, oy + 32, 4), (ox + s * 6, oy + 45, 4)), 3.8, 3.4, "long arm", 3.4, step=5.0)
        chain(f, ((ox + s * 6, oy + 46, 4), (ox + s * 1.5, oy + 56, 4)), 2.6, 1.6, "thin claw", 2.4, step=4.6)
        chain(f, ((ox + s * 2, oy + 21, 3), (ox + s * 5, oy + 28, 3)), 2.2, 1.6, "horn", 2.4, step=4.0)
    # coconut crab
    ox, oy = -56.0, -60.0
    shape(f, ((0, 22), (-8, 16), (-11, 6), (-14, 0), (-11, -6), (11, -6), (14, 0), (11, 6), (8, 16)), ox, oy, 1.0, "front of the shell", 4.0, 3.5)
    for i, w in enumerate((13, 15, 14, 11, 7)):
        rim(f, [(ox + 1.0 * w * math.cos(a), oy - 12 - 6.4 * i + 3.0 * math.sin(a)) for a in (math.pi, 0.0)], "band of the hind body", 5.4, 7.0, z=3.0, step=5.4, closed=False)
    legs(ox, oy, (((12, 6), (30, 18), (44, 4)), ((13, 0), (33, 2), (46, -16)), ((12, -5), (28, -12), (36, -32))), 5.4)
    for s in (-1.0, 1.0):
        chain(f, ((ox + s * 9, oy + 14, 3), (ox + s * 22, oy + 26, 4), (ox + s * 20, oy + 32, 5)), 6.4, 7.0, "thick arm", 6.0, step=5.0)
        claw(ox + s * 17, oy + 35, math.pi / 2 + s * 0.5, 0.95, "thick claw", 5, s)
        chain(f, ((ox + s * 3, oy + 22, 3), (ox + s * 6, oy + 36, 4), (ox + s * 9, oy + 50, 4)), 2.0, 1.4, "feeler", 2.0, step=5.0)
    # horseshoe crab
    ox, oy = 50.0, -46.0
    P = [(27 * math.cos(a), 27 * math.sin(a)) for a in [math.pi * i / 12 for i in range(13)]] + [(-27, -9), (-22, -21), (-15, -8), (15, -8), (22, -21), (27, -9)]
    shape(f, P, ox, oy, 1.0, "smooth helmet of a shell", 3.0, 3.8, holes=((-13, 6, 5.0), (13, 6, 5.0)))
    for s in (-1.0, 1.0):
        f.plate(at(ox + s * 13, oy + 6, 6), NEAR, UP, (3.6, 4.0, 5.0), "eye on the shell")
        for i in range(4):
            chain(f, ((ox + s * (14.6 - 2.4 * i), oy - 14 - 5.0 * i, 2), (ox + s * (23 - 2.6 * i), oy - 21 - 5.4 * i, 2)), 2.6, 1.4, "side spine", 2.6, step=4.6)
    shape(f, ((-14, -11), (14, -11), (10, -24), (5, -34), (-5, -34), (-10, -24)), ox, oy, 1.0, "hind shell", 3.0, 3.4)
    chain(f, ((ox, oy - 36, 3), (ox, oy - 56, 3), (ox, oy - 74, 3)), 4.0, 1.8, "tail like a spike", 3.6, step=5.2)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SidewaysClub": (sideways_club, "Four crabs from above: a fiddler, a spider crab, a coconut crab and a horseshoe crab.", "One of them is no crab at all, and nobody has liked to say. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
