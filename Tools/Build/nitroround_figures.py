#!/usr/bin/env python3
"""How nitrogen goes round: out of the air into the knots on a clover's roots, into a rabbit, into the soil, and back."""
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




def strip(f, ox, y, part="ground", w=44.0):
    chain(f, ((ox - w, y - 1, 0), (ox, y + 1, 0), (ox + w, y - 1, 0)), 5.0, 5.0, part, 10.0, step=7.0)


def legs(f, ox, oy, xs, top, w, part="leg"):
    """Legs from the height top down to the ground, near ones in front and far ones behind."""
    for k, x in enumerate(xs):
        z = 7 if k % 2 else -7
        chain(f, ((ox + x, oy + top, z), (ox + x - 1, oy + 0.5 * top, z), (ox + x + 1, oy + 5, z)), w, 0.8 * w, part, 0.8 * w, step=5.2)


def beast(f, ox, oy, pts, part, eye=None, r=4.4, step=3.6, deep=1.0):
    """A whole outline filled in, with a hole for an eye and a lone tile in it."""
    shape(f, pts, ox, oy, 1.0, part, deep, step, holes=((eye[0], eye[1], r),) if eye else ())
    if eye:
        f.plate(at(ox + eye[0], oy + eye[1], 3), NEAR, UP, (3.3, 4.0, 3.3), "eye")


def borrowed_from_the_air():
    """How nitrogen goes round: at the top a cloud with a bolt of lightning, and pairs of joined balls loose in the air; under them at the left a clover with three-part leaves standing on the ground and its roots below hung with round knots; at the right a rabbit eating a leaf, its droppings behind it, and under it an earthworm in the soil; arrows go from the air down to the knots, from the droppings down into the soil, back along it to the roots, and up to the air again."""
    f = Figure()
    # cloud and bolt
    O = [(-30, 76), (-32, 84), (-24, 92), (-12, 92), (-4, 100), (12, 100), (20, 93), (31, 91), (34, 82), (28, 76)]
    shape(f, O, 0, 0, 1.0, "cloud", 1.0, 4.4)
    for a, b in (((4, 73), (-3, 56)), ((-3, 56), (9, 55)), ((9, 55), (0, 34))):
        bar(f, at(*a), at(*b), 5.0, 5.0, "lightning", 5.0)
    for x, y, a in ((-66, 84, 20), (-88, 62, 70), (-30, 62, -30), (58, 78, 10), (84, 60, 60)):
        d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]) * 5.2
        for s in (-1, 1):
            shape(f, [(x + s * d[0] * 1.15 + 6.0 * math.cos(TAU * i / 12), y + s * d[1] * 1.15 + 6.0 * math.sin(TAU * i / 12)) for i in range(12)], 0, 0, 1.0, "pair of nitrogen", 3.0, 2.8)
    # ground
    for i in range(34):
        x = -99 + 6.0 * i
        f.plate(at(x, -18 + 0.8 * math.sin(i)), NEAR, RIGHT, (5.0, 14.0, 5.8), "ground")
    # clover
    ox = -52
    chain(f, ((ox, -16, 0), (ox - 2, 6, 0), (ox - 1, 24, 0)), 3.6, 2.6, "stem", 4.0)
    chain(f, ((ox, -12, 0), (ox - 14, 0, 0), (ox - 24, 6, 0)), 3.0, 2.2, "stem", 3.6)
    chain(f, ((ox, -12, 0), (ox + 14, 2, 0), (ox + 20, 8, 0)), 3.0, 2.2, "stem", 3.6)
    for cx, cy, k in ((ox - 1, 27, 1.0), (ox - 27, 3, 0.75), (ox + 24, 4, 0.75)):
        for a in (90, 208, -28):
            t = math.radians(a)
            d, n = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
            for u, w in ((4.0, 5.0), (8.6, 10.0), (13.2, 12.6), (17.4, 10.0)):
                q = np.array([cx, cy]) + k * d * u
                f.plate(at(float(q[0]), float(q[1]), 2), NEAR, RIGHT * float(n[0]) + UP * float(n[1]), (4.3 * k, 3.0, w * k), "leaf of the clover")
    for pts in (((ox, -22), (ox - 2, -50), (ox + 1, -84)), ((ox - 1, -32), (ox - 16, -46), (ox - 28, -68)), ((ox, -30), (ox + 14, -46), (ox + 22, -70)), ((ox - 1, -56), (ox - 10, -70), (ox - 14, -86))):
        chain(f, [(x, y, 0) for x, y in pts], 3.8, 1.8, "root", 4.0, step=5.0)
    for x, y in ((ox - 7, -40), (ox + 6, -54), (ox - 22, -46), (ox - 21, -64), (ox + 9, -34), (ox + 24, -54), (ox + 6, -74), (ox - 20, -78)):
        for u in (-1, 0, 1):
            f.plate(at(x + 3.1 * u, y, 4), NEAR, UP, (2.9, 6.0, 8.6 - 3.2 * abs(u)), "knot on the root")
    # rabbit facing left
    P = [(-32, 20), (-29, 27), (-21, 32), (-16, 32), (-13, 27), (-8, 25), (4, 28), (18, 27), (29, 18), (33, 6), (30, -2), (4, -2), (-14, -2), (-15, 5), (-18, 11), (-26, 13)]
    beast(f, 56, -12, P, "rabbit", (-23, 24), 4.2, 3.2, 1.0)
    for x, a in ((-19, 98), (-14, 78)):
        d = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        chain(f, ((56 + x, 20, 0), (56 + x + 12 * d[0], 20 + 12 * d[1], 0), (56 + x + 25 * d[0], 20 + 25 * d[1], 0)), 5.6, 3.6, "ear", 4.0, step=4.4)
    orb(f, 56 + 35, -4, 0, 5.0, "tail")
    chain(f, ((56 - 34, 7, 0), (56 - 44, 3, 0)), 3.0, 5.0, "leaf in its mouth", 3.0, step=4.0)
    for x, y in ((88, -13), (95, -13), (91.5, -9)):
        f.plate(at(x + 4, y, 6), NEAR, UP, (4.6, 5.0, 4.6), "dropping")
    # worm
    chain(f, [(30 + 4.0 * i, -46 + 6 * math.sin(i * 0.75), 2) for i in range(14)], 6.4, 4.0, "earthworm", 6.0, step=3.6)
    # arrows
    arrow(f, (-94, 40, 0), (-94, -46, 0), 4.0)
    arrow(f, (96, -26, 0), (96, -62, 0), 4.0)
    arrow(f, (84, -76, 0), (-14, -76, 0), 4.0)
    arrow(f, (98, 10, 0), (98, 46, 0), 4.0)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BorrowedFromTheAir": (borrowed_from_the_air, "How nitrogen goes round: out of the air into the knots on a clover's roots, into a rabbit, into the soil, and back.", "Nobody gets to keep it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
