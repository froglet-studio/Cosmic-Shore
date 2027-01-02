#!/usr/bin/env python3
"""A bee-eater giving its mate a bee, above their holes in the bank."""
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


def mind_the_sting(seed=0):
    """Bee-eaters at their bank: at the right a sandy cliff full of nest holes with a head looking out of one; on a bare
    twig two of the birds, slim, curve-billed and with two long tail pins, and the one passing the other a bee."""
    f = Figure()
    bird = ((-30, 27), (-22, 31), (-12, 30), (-5, 23), (2, 10), (6, -4), (7, -20), (6, -42), (1, -42), (-2, -24), (-8, -18), (-15, -10), (-20, 2), (-22, 14), (-28, 20))
    def bee_eater(cx, cy, flip, k=1.0):
        shape(f, bird, cx, cy, k, "bee-eater", 8.0, 3.9, holes=((-18, 24, 4.6),), flip=flip)
        beak = [(-29, 25), (-37, 24), (-44, 21), (-50, 16)]
        chain(f, [(cx + flip * k * x, cy + k * y, 0.0) for x, y in beak], 6.0, 3.0, "beak", 4.6, step=4.0)
        for x in (2.0, 5.6):                                              # the two tail pins
            chain(f, ((cx + flip * k * x, cy - 40 * k, 0.0), (cx + flip * k * (x + 1.0), cy - 66 * k, 0.0)), 2.6, 1.6, "tail pin", 2.4, step=5.0)
        for z in (12.0, -12.0):                                           # wings folded to a point
            for m in range(6):
                f.plate(at(cx + flip * k * (-4.0 + 1.9 * m), cy + k * (14.0 - 7.4 * m), z), NEAR, W.unit(at(flip * 0.24, -1.0)), (k * (13.0 - 1.7 * m), 2.6, k * 7.0), "wing")
        for x in (-12.0, -6.0):
            f.plate(at(cx + flip * k * x, cy - 20 * k, 4.0), NEAR, UP, (3.4, 6.0, 8.0), "foot")
    bee_eater(-78.0, 44.0, -1.0)
    bee_eater(42.0, 44.0, 1.0)
    # the bee between the two beaks
    bx, by = -18.0, 59.0
    for x, w in ((-7.6, 6.0), (-3.6, 9.0), (0.6, 9.6), (4.8, 9.0), (8.6, 5.0)):
        f.plate(at(bx + x, by, 0.0), NEAR, UP, (2.8, w, w), "bee")
    for a in (0.5, -0.5):
        for m in range(3):
            d = W.unit(at(math.sin(a), 1.0, 0.0))
            f.plate(at(bx, by + 4.0) + d * (3.0 + 5.0 * m), NEAR, d, (4.0 + 1.6 * m, 1.8, 4.7), "bee wing")
    # the twig
    chain(f, ((-96, 16, 0), (-50, 20, 0), (-12, 19, 0), (44, 20, 0), (64, 25, 0)), 6.4, 5.0, "twig", 6.4, step=6.2)
    chain(f, ((-50, 20, 0), (-66, 0, 0), (-70, -22, 0)), 4.4, 2.6, "twig", 4.4, step=5.6)
    chain(f, ((-12, 19, 0), (-20, 0, 0), (-18, -20, 0), (-30, -36, 0)), 4.4, 2.6, "twig", 4.4, step=5.6)
    # the bank: a wall of sand, holes through it
    holes = [(14.0, -44.0), (40.0, -26.0), (66.0, -44.0), (40.0, -64.0), (14.0, -84.0), (66.0, -84.0), (72.0, -4.0)]
    s = 6.4
    for i in range(-2, 15):
        for j in range(-17, 5):
            x, y = s * i, s * j
            edge = -6.0 + 9.0 * math.sin(0.09 * y) if y < -10 else 30.0
            if x < edge or y > 18.0 - 0.0 * x or (y > -14.0 and x < 52.0) or math.hypot(x, y) < 15.0:
                continue
            if any(math.hypot(x - a, y - b) < 9.6 for a, b in holes):
                continue
            f.plate(at(x, y, 2.6 * math.sin(0.12 * y + 0.3 * i)), NEAR, UP, (s * 0.94, 9.0, s * 0.94), "sand bank")
    for a, b in holes:
        for k in range(12):
            t = TAU * k / 12
            f.plate(at(a + 9.0 * math.cos(t), b + 9.0 * math.sin(t), 7.0), NEAR, W.unit(at(-math.sin(t), math.cos(t))), (3.0, 8.0, 4.4), "hole")
    # one looking out
    a, b = holes[3]
    for x, y, w, h in ((0.0, 0.0, 10.0, 9.0), (0.0, 5.0, 7.0, 3.0)):
        f.plate(at(a + x, b + y, 10.0), NEAR, UP, (w, 9.0, h), "head")
    for g in (-1.0, 1.0):
        f.plate(at(a + 3.6 * g, b + 1.6, 16.0), NEAR, UP, (2.2, 3.0, 2.6), "eye")
    chain(f, ((a - 2.0, b - 2.0, 15.0), (a - 10.0, b - 5.0, 20.0), (a - 17.0, b - 11.0, 23.0)), 4.0, 2.0, "beak", 3.4, step=4.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "MindTheSting": (mind_the_sting, "A bee-eater giving its mate a bee, above their holes in the bank.", "First it beats the sting out on the branch. Then it is a present. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
