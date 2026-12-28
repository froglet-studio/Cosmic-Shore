#!/usr/bin/env python3
"""One curl four times: a snail's shell, a fern unrolling, a ram's horn and a chameleon's tail."""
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




def round_it_goes(seed=0):
    """The same curl four times, two above two: a snail's shell; the crozier of a young fern; a ram's horn on its head; and a
    chameleon's tail."""
    f = Figure()

    def curl(x, y, r0, r1, turns, a0, w0, w1, part, thick=7.0, hand=1.0, z=0.0):
        n = int(26 * turns)
        pts = []
        for i in range(n + 1):
            t = i / n
            r = r0 + (r1 - r0) * t
            a = a0 + hand * TAU * turns * t
            pts.append((x + r * math.cos(a), y + r * math.sin(a), z))
        chain(f, pts, w0, w1, part, thick, step=4.8)
        return pts[-1]
    # snail
    ox, oy = -58.0, 46.0
    curl(ox - 6, oy + 12, 2.0, 25.0, 2.35, 0.0, 4.0, 9.6, "snail's shell", 10.0, hand=-1.0)
    shape(f, ((-50, -4), (-24, 2), (16, 2), (28, 8), (33, 22), (43, 23), (47, 13), (40, -2), (28, -6)), ox, oy - 17, 1.0, "snail", 5.0, 3.1)
    for d in (0.5, 1.1):
        o = at(ox + 40, oy + 4)
        u = at(math.cos(d), math.sin(d))
        bar(f, o, o + u * 15, 2.2, 2.4, "eye stalk", 4.8)
        f.plate(o + u * 17, NEAR, UP, (4.0, 4.0, 4.0), "eye")
    # fern
    ox, oy = 58.0, 44.0
    e = curl(ox - 2, oy + 16, 2.0, 23.0, 1.9, 0.3, 3.6, 7.0, "crozier", 6.0)
    chain(f, ((e[0], e[1], 0), (ox + 24, oy - 4, 0), (ox + 20, oy - 20, 0), (ox + 14, oy - 36, 0)), 7.0, 7.6, "fern's stalk", 6.0, step=5.0)
    for i in range(15):
        a = 0.6 + 4.6 * i / 14
        u = at(math.cos(a), math.sin(a))
        c = at(ox - 2, oy + 16)
        bar(f, c + u * 28, c + u * (34 + 1.5 * (i % 2)), 3.4, 3.0, "folded frond", 4.8)
    for y, s in ((-6, 1), (-16, 1), (-26, 1), (-22, -1), (-32, -1)):
        bar(f, at(ox + 18 + 4.0 * s, oy + y), at(ox + 18 + 13.0 * s, oy + y + 5), 3.4, 3.0, "folded frond", 4.8)
    bar(f, at(ox - 34, oy - 39), at(ox + 44, oy - 39), 4.0, 11.0, "ground", 7.0)
    # ram
    ox, oy = -54.0, -72.0
    shape(f, ((-22, -34), (-26, -8), (-18, 18), (0, 26), (14, 22), (34, 2), (38, -10), (32, -17), (20, -14), (10, -18), (4, -34)), ox, oy, 1.0, "ram", 1.0, 3.5, holes=((17, 8, 3.2),))
    curl(ox - 8, oy + 2, 3.0, 24.0, 1.45, 3.6, 4.0, 12.0, "ram's horn", 9.0, hand=-1.0, z=11.0)
    for k in range(5):
        orb(f, ox - 27 - 1.0 * k, oy + 8 - 9.6 * k, 0.0, 5.0, "wool")
    # chameleon
    ox, oy = 58.0, -66.0
    chain(f, ((ox - 52, oy - 10, 0), (ox, oy - 8, 0), (ox + 54, oy - 3, 0)), 5.6, 4.4, "branch", 5.6, step=6.0)
    shape(f, ((-14, 0), (-14, 10), (0, 22), (16, 22), (24, 12), (22, 2), (6, -2)), ox, oy, 1.0, "chameleon", 7.0, 3.2)
    shape(f, ((-8, -6), (-12, 12), (-6, 20), (2, 12), (14, 5), (19, -1), (14, -8), (2, -9)), ox + 34, oy + 14, 1.0, "crowned head", 1.0, 2.7, holes=((4, 2, 3.4),))
    f.plate(at(ox + 38, oy + 16, 7), NEAR, UP, (3.0, 3.0, 3.0), "turret eye")
    for x, tx in ((-8, -13), (18, 24)):
        chain(f, ((ox + x, oy + 2, 5), (ox + 0.5 * (x + tx) + 5, oy - 1, 7), (ox + tx, oy - 7, 6)), 4.4, 4.0, "gripping leg", 4.0, step=4.6)
    e = curl(ox - 32, oy - 26, 2.0, 17.0, 1.75, 2.4, 3.0, 6.4, "tail", 5.4, hand=-1.0, z=4.0)
    chain(f, (e, (ox - 20, oy + 2, 3), (ox - 11, oy + 6, 1)), 6.4, 7.0, "tail", 5.4, step=4.8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "RoundItGoes": (round_it_goes, "One curl four times: a snail's shell, a fern unrolling, a ram's horn and a chameleon's tail.", "And where it stops. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
