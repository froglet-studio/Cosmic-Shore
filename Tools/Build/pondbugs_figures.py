#!/usr/bin/env python3
"""Four pond insects and one water's top: a skater on it, a boatman hung under it, a beetle with a bubble and a scorpion with a pipe."""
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



def same_roof(seed=0):
    """Pond insects, each with its own way of using the top of the water, which runs across the picture: a pond skater
    standing on it, a water boatman hanging upside down under it with long oars, a diving beetle going down with a
    silver bubble at its tail, and a water scorpion on a weed with its breathing pipe reaching up through it."""
    f = Figure()
    W0 = 44.0
    for i in range(31):
        if i % 5 != 4:
            f.plate(at(-100 + 6.7 * i, W0 + 1.0 * math.sin(1.1 * i)), NEAR, RIGHT, (3.6, 14.0, 6.0), "top of the water")
    # skater
    chain(f, ((-68, W0 + 18, 0), (-48, W0 + 20, 0), (-28, W0 + 18, 0)), 6.0, 6.0, "pond skater", 6.0, step=5.0)
    f.plate(at(-23, W0 + 20), NEAR, UP, (6.4, 6.0, 6.4), "skater's head")
    for x, kx, fx, z in ((-34, -20, -10, 5), (-44, -32, -16, 9), (-50, -66, -96, 8), (-56, -80, -103, -8), (-46, -14, 2, -8)):
        chain(f, ((x, W0 + 18, 0), (kx, W0 + 34, z), (fx, W0 + 5, 1.4 * z)), 2.8, 2.0, "skater's long leg", 2.6, step=5.6)
    # boatman, belly up
    shape(f, ((-24, 4), (-16, 9), (8, 10), (20, 7), (26, 1), (20, -6), (2, -10), (-16, -7)), 54, W0 - 17, 1.0, "boatman on its back", 5.0, 3.2, holes=((20, 1, 3.6),))
    for z, d in ((8, 0), (-6, 12)):
        chain(f, ((54 - d * 0.5, W0 - 22, z), (62 - d, W0 - 40, z), (38 - d, W0 - 62, z)), 4.0, 5.4, "long oar of a leg", 3.4, step=5.2)
    for x in (44, 66):
        chain(f, ((x, W0 - 25, 4), (x + 6, W0 - 33, 5)), 2.6, 2.2, "short leg", 2.6, step=4.6)
    # diving beetle, head down to the left
    d = np.array((-math.cos(0.75), -math.sin(0.75))); c, s = float(d[0]), float(d[1])
    ox, oy = -52.0, -30.0
    body = ((30, 0), (24, 9), (12, 15), (-12, 16), (-28, 9), (-33, 0), (-28, -9), (-12, -14), (12, -13), (24, -8))
    shape(f, [(p * c - q * s, p * s + q * c) for p, q in body], ox, oy, 1.0, "diving beetle", 8.0, 3.6)
    for p0, p1, p2 in (((-4, -13), (-18, -30), (-38, -33)), ((6, -13), (10, -27), (0, -36)), ((16, -11), (25, -22), (24, -32))):
        chain(f, [(ox + p * c - q * s, oy + p * s + q * c, 3) for p, q in (p0, p1, p2)], 3.6, 4.0 if p0[0] < 0 else 2.6, "beetle's leg", 3.2, step=5.0)
    orb(f, ox - 38 * c, oy - 38 * s, 0, 5.6, "silver bubble")
    head = ((33, -8), (33, 8), (41, 7), (45, 0), (41, -7))
    shape(f, [(p * c - q * s, p * s + q * c) for p, q in head], ox, oy, 1.0, "beetle's head", 5.0, 2.8)
    for q in (-5, 5):
        chain(f, [(ox + p * c - w * s, oy + p * s + w * c, 0) for p, w in ((44, q), (54, 2.4 * q))], 2.4, 1.8, "beetle's feeler", 2.4, step=5.0)
    for k, (x, y) in enumerate(((-13, 14), (-9, 25), (-15, 34))):
        f.plate(at(x, y), NEAR, UP + RIGHT, (4.0 - 0.5 * k, 4.0, 4.0 - 0.5 * k), "small bubble")
    # water scorpion on a weed
    chain(f, ((78, -98, -6), (74, -60, -6), (80, -20, -6), (76, 12, -6)), 5.0, 4.0, "weed", 5.0, step=6.0)
    for y, sgn in ((-76, 1), (-44, 1), (-6, 1)):
        chain(f, ((77, y, -6), (77 + 14 * sgn, y + 10, -6)), 5.6, 4.0, "leaf of the weed", 3.0, step=5.4)
    ox, oy = 44.0, -66.0
    shape(f, ((-8, -26), (-12, -8), (-11, 12), (-4, 26), (4, 26), (11, 12), (12, -8), (8, -26), (4, -34), (-4, -34)), ox, oy, 1.0, "water scorpion", 5.0, 3.3)
    chain(f, ((ox, oy + 28, 0), (ox - 14, oy + 66, 0), (ox - 26, W0 + 8, 0)), 3.0, 2.4, "breathing pipe", 3.0, step=5.6)
    for sg in (-1.0, 1.0):
        chain(f, ((ox + sg * 9, oy - 24, 2), (ox + sg * 24, oy - 28, 4), (ox + sg * 17, oy - 45, 4)), 5.0, 3.0, "grasping arm", 4.0, step=5.0)
        for y in (-6, 8):
            chain(f, ((ox + sg * 12, oy + y, 2), (ox + sg * 25, oy + y + 6, 3), (ox + sg * 31, oy + y - 8, 3)), 2.4, 2.0, "thin leg", 2.6, step=5.0)
    chain(f, ((-100, -100, 0), (0, -102, 0), (100, -100, 0)), 6.0, 6.0, "mud", 12.0, step=8.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SameRoof": (same_roof, "Four pond insects and one water's top: a skater on it, a boatman hung under it, a beetle with a bubble and a scorpion with a pipe.", "Everyone comes up for air sooner or later. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
