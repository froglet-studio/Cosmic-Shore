#!/usr/bin/env python3
"""A pinch of soil very much enlarged: sand grains, a root with its hairs, a springtail, a mite, a roundworm, a water bear and fungus threads."""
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


def blob(ox, oy, r, seed, n=13):
    return [(ox + r * (1 + 0.13 * math.sin(seed + 2.1 * i) + 0.08 * math.sin(2 * seed + 3.7 * i)) * math.cos(TAU * i / n), oy + r * (1 + 0.13 * math.sin(seed + 2.1 * i)) * math.sin(TAU * i / n)) for i in range(n)]


def a_teaspoon_holds_a_city():
    """A pinch of soil very much enlarged: big rough grains of sand, and a root coming down between them from the top with fine hairs; in the gaps a springtail with its fork folded under its tail, a round mite with eight legs, a roundworm in an S, a water bear with stumpy clawed legs, and threads of a fungus branching from grain to grain."""
    f = Figure()
    G = [(-82, 66, 23, 1.0), (72, 72, 20, 2.0), (-84, -62, 25, 3.1), (84, -8, 20, 4.4), (80, -72, 20, 5.2), (-24, -86, 16, 0.4)]
    for x, y, r, s in G:
        shape(f, blob(x, y, r, s), 0, 0, 1.0, "grain of sand", 3.0, 5.2)
    R = [(-12, 102), (-10, 74), (-14, 50), (-8, 28), (-10, 12)]
    shape(f, [(-23, 102), (-21, 70), (-22, 44), (-17, 24), (-9, 12), (-1, 24), (1, 46), (-1, 72), (0, 102)], 0, 0, 1.0, "root", 3.0, 4.6)
    for i in range(19):
        e = 1 if i % 2 else -1
        y = 96 - 2.9 * i
        L = 17 + 9 * math.sin(i * 2.3)
        u = 5 * math.sin(i * 1.7)
        chain(f, ((-11 + 12 * e, y, 0), (-11 + (12 + 0.55 * L) * e, y + u, 2), (-11 + (12 + L) * e, y + 0.4 * u, 3)), 1.7, 1.2, "root hair", 2.2, step=5.0)
    # springtail, facing right
    ox, oy = 50, 26
    B = [(29, 2), (27, 11), (17, 13), (11, 8), (4, 12), (-10, 12), (-24, 6), (-30, 0), (-24, -5), (-8, -7), (8, -5), (13, -3), (25, -5)]
    beast(f, ox, oy, B, "springtail", (21, 4), 3.6, 3.0, 1.0)
    chain(f, ((ox + 26, oy + 10, 2), (ox + 33, oy + 19, 2), (ox + 42, oy + 19, 2)), 3.0, 2.0, "feeler", 3.0, step=4.0)
    for x in (8, 1, -6):
        chain(f, ((ox + x, oy - 6, 5), (ox + x + 2, oy - 13, 6), (ox + x + 6, oy - 17, 6)), 2.6, 1.8, "leg", 3.0, step=3.6)
    chain(f, ((ox - 26, oy - 5, 3), (ox - 20, oy - 13, 3), (ox - 8, oy - 15, 3)), 3.2, 2.0, "folded fork", 3.0, step=4.0)
    # mite from above
    ox, oy = -62, 4
    shape(f, [(ox + 13 * math.cos(TAU * i / 14), oy + 15 * math.sin(TAU * i / 14)) for i in range(14)], 0, 0, 1.0, "mite", 2.0, 3.2)
    shape(f, [(ox - 5, oy + 14), (ox - 3, oy + 21), (ox + 3, oy + 21), (ox + 5, oy + 14)], 0, 0, 1.0, "mite's mouth", 1.0, 2.8)
    for e in (-1, 1):
        for a, b in ((58, 78), (28, 34), (-14, -24), (-42, -66)):
            p, q = math.radians(a), math.radians(b)
            x1, y1 = ox + e * 22 * math.cos(p), oy + 24 * math.sin(p)
            chain(f, ((ox + e * 13 * math.cos(p), oy + 14 * math.sin(p), 2), (x1, y1, 5), (x1 + e * 10 * math.cos(q), y1 + 10 * math.sin(q), 2)), 3.0, 1.8, "mite's leg", 3.0, step=4.0)
    # roundworm
    W1 = [(-52 + 4.6 * i, -36 + 13 * math.sin(i * 0.55) + 0.2 * i) for i in range(20)]
    chain(f, [(x, y, 2) for x, y in W1[:10]], 3.0, 7.0, "roundworm", 6.0, step=4.4)
    chain(f, [(x, y, 2) for x, y in W1[9:]], 7.0, 2.2, "roundworm", 6.0, step=4.4)
    # water bear, side on
    ox, oy = 26, -64
    B = [(-20, 2), (-17, 9), (-8, 13), (6, 13), (17, 9), (24, 3), (23, -3), (15, -6), (-12, -6), (-19, -3)]
    beast(f, ox, oy, B, "water bear", (18, 3), 2.2, 3.0, 1.0)
    for x in (14, 4, -6, -16):
        chain(f, ((ox + x, oy - 5, 4), (ox + x - 1, oy - 13, 4)), 6.0, 5.0, "stumpy leg", 5.0, step=4.0)
        for c in (-1, 1):
            f.plate(at(ox + x - 1 + 2 * c, oy - 17, 4), NEAR, W.unit(-UP + RIGHT * 0.4 * c), (1.6, 2.0, 5.0), "claw")
    # fungus threads
    for P in ([(-62, -50), (-36, -62), (-14, -66)], [(-36, -62), (-30, -78), (-26, -84)], [(62, -62), (64, -44), (76, -28)], [(64, -44), (50, -38), (38, -20), (20, -12)], [(38, -20), (54, -8), (66, -6)], [(-88, 44), (-94, 14), (-92, -36)], [(-94, 14), (-84, 2), (-84, -8)]):
        chain(f, [(x, y, -4) for x, y in P], 2.4, 1.8, "thread of a fungus", 2.6, step=5.4)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ATeaspoonHoldsACity": (a_teaspoon_holds_a_city, "A pinch of soil very much enlarged: sand grains, a root with its hairs, a springtail, a mite, a roundworm, a water bear and fungus threads.", "Mind where you dig. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
