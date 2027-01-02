#!/usr/bin/env python3
"""What is inside a penguin: a long bent neck and a whole folded leg, under one smooth outline."""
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




def knees_and_all(seed=0):
    """What is inside a penguin: its plump outline from the side, facing right, and in it the bones: a skull with a
    sharp bill, a neck in a deep S far longer than it looks, a backbone, a deep keeled breastbone, a stiff flat flipper of
    a wing, and a leg folded at the knee inside the body with only the foot coming out."""
    f = Figure()
    out = ((24, 108), (34, 102), (40, 94), (42, 82), (44, 66), (54, 44), (62, 14), (62, -20), (54, -52), (40, -80), (22, -94), (-6, -96), (-30, -104), (-52, -108), (-36, -90), (-32, -66), (-38, -34), (-36, 4), (-22, 40), (-8, 64), (-2, 84), (4, 100), (14, 108))
    for (x0, y0), (x1, y1) in zip(out, out[1:] + out[:1]):
        bar(f, at(x0, y0, -8.0), at(x1, y1, -8.0), 2.4, 3.0, "outline", 6.0)
    skull = ((8, 94), (16, 103), (28, 102), (36, 95), (52, 93), (70, 86), (68, 84), (50, 86), (34, 84), (18, 84))
    shape(f, skull, 0.0, 0.0, 1.0, "skull", 1.0, 3.4, holes=((26, 95, 4.4),))
    bar(f, at(24.0, 79.0), at(62.0, 81.0), 3.0, 3.6, "lower bill", 5.4)
    S = [(12, 84), (4, 74), (2, 62), (10, 52), (22, 44), (27, 34), (20, 25), (8, 20), (-4, 12), (-10, 0), (-13, -14), (-15, -28), (-16, -42), (-20, -56), (-26, -70), (-33, -84), (-40, -98)]
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(S, S[1:])):
        a, b = at(x0, y0, 2.0), at(x1, y1, 2.0)
        for q in (0.25, 0.75):
            f.plate(a + (b - a) * q, NEAR, W.unit(b - a), (7.0 - 0.18 * i, 6.0, float(np.linalg.norm(b - a)) * 0.46), "backbone")
    keel = ((20, 14), (34, 16), (48, 2), (52, -20), (46, -44), (34, -56), (30, -40), (32, -16))
    shape(f, keel, 0.0, 0.0, 1.0, "breastbone", 0.0, 3.6)
    for i in range(6):
        y = 4.0 - 9.0 * i
        chain(f, ((-10 - 1.0 * i, y, 4), (6, y - 9, 10), (24, y - 7, 9), (31, y - 3, 5)), 2.4, 2.2, "rib", 2.6, step=5.2)
    chain(f, ((-6, 18, 14), (-20, 8, 16)), 7.4, 7.0, "wing's arm", 4.0, step=5.0)
    chain(f, ((-22, 3, 16), (-32, -20, 17)), 9.6, 8.6, "wing's forearm", 4.0, step=5.2)
    chain(f, ((-34, -24, 17), (-42, -46, 18), (-47, -66, 18)), 8.0, 4.0, "wing's hand", 4.0, step=5.4)
    shape(f, ((-22, -46), (-10, -44), (-6, -56), (-20, -72), (-30, -76)), 0.0, 0.0, 1.0, "hip", 3.0, 3.6)
    chain(f, ((-12, -58, 10), (22, -52, 12)), 6.0, 5.6, "thigh", 5.0, step=5.0)
    orb(f, 25.0, -53.0, 12.0, 4.6, "knee")
    chain(f, ((23, -58, 12), (6, -90, 10)), 5.4, 5.0, "shin", 5.0, step=5.0)
    chain(f, ((6, -94, 10), (10, -104, 10)), 7.0, 7.0, "foot bone", 5.0, step=5.0)
    for x, y in ((36, -112), (34, -106), (26, -114)):
        bar(f, at(12.0, -106.0, 10.0), at(x, y, 10.0), 3.4, 3.6, "toe", 5.0)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "KneesAndAll": (knees_and_all, "What is inside a penguin: a long bent neck and a whole folded leg, under one smooth outline.", "It is not short in the leg. It is sitting down, for life, on its feet. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
