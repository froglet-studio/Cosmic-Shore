#!/usr/bin/env python3
"""Four bears: a brown bear standing up, a panda with bamboo, a polar bear walking and a black bear cub on a trunk."""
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

def nobody_told_the_panda():
    """Four bears, two over two: a brown bear stood up on its hind legs; a panda sat eating bamboo, dark round its eyes; a polar bear walking
    with its long neck low; and a black bear cub hugging a trunk."""
    f = Figure()
    # brown bear standing
    ox, oy = -54.0, 6.0
    strip(f, ox, oy)
    beast(f, ox, oy, ((-16, 14), (-19, 34), (-17, 54), (-11, 68), (-9, 80), (-2, 89), (9, 90), (17, 84), (29, 81), (31, 72), (26, 69), (14, 68), (13, 58), (17, 40), (14, 22), (10, 13)), "upright body and long face", (11, 80), 3.6, 3.5)
    for x, z in ((-7, 6), (6, -5)):
        orb(f, ox + x, oy + 92, z, 4.6, "round ear", 3.0)
    f.plate(at(ox + 32, oy + 79, 2), NEAR, UP, (5.0, 6.0, 5.6), "nose")
    for x, z in ((-10, 6), (8, -4)):
        chain(f, ((ox + x, oy + 20, z), (ox + x - 1, oy + 9, z), (ox + x + 9, oy + 4, z)), 11.0, 7.0, "hind leg", 8.0, step=5.0)
    for y, z in ((60, 8), (57, -5)):
        chain(f, ((ox + 6, oy + y, z), (ox + 20, oy + y - 14, z + 2), (ox + 31, oy + y - 6, z + 2)), 9.0, 6.0, "arm", 6.0, step=5.0)
        for k in (-3, 0, 3):
            chain(f, ((ox + 32, oy + y - 5 + k, z + 2), (ox + 39, oy + y - 6 + k, z + 2)), 1.8, 1.2, "claw", 2.0, step=4.4)
    # panda
    ox, oy = 52.0, 8.0
    strip(f, ox, oy)
    orb(f, ox - 2, oy + 27, 0, 21.0, "round body", 5.0)
    shape(f, ((-19, -4), (-21, 8), (-14, 19), (0, 22), (14, 19), (21, 8), (19, -4), (8, -12), (-8, -12)), ox - 2, oy + 62, 1.0, "wide face", 6.0, 3.5, holes=((-9, 5, 6.2), (9, 5, 6.2), (0, -4, 2.6)), )
    for x in (-11, 7):
        f.plate(at(ox + x, oy + 67, 9), NEAR, UP, (3.6, 4.0, 3.6), "eye in its dark patch")
    for x in (-20, 16):
        orb(f, ox + x, oy + 82, 1, 7.6, "round ear", 4.4)
    for s in (-1, 1):
        chain(f, ((ox - 2 + s * 13, oy + 13, 10), (ox - 2 + s * 25, oy + 9, 16), (ox - 2 + s * 34, oy + 14, 18)), 12.0, 10.0, "hind leg stuck out", 8.0, step=5.4)
    chain(f, ((ox - 20, oy + 44, 8), (ox - 24, oy + 30, 16), (ox - 9, oy + 34, 22)), 10.0, 8.0, "arm", 7.0, step=5.4)
    chain(f, ((ox + 16, oy + 44, 8), (ox + 25, oy + 33, 16), (ox + 21, oy + 45, 22)), 10.0, 8.0, "arm", 7.0, step=5.4)
    chain(f, ((ox - 12, oy + 28, 26), (ox + 22, oy + 48, 26), (ox + 44, oy + 66, 24)), 4.0, 3.0, "bamboo", 4.0, step=6.0)
    for (x, y), (dx, dy) in (((24, 49), (14, -8)), ((32, 56), (-4, 15)), ((38, 60), (15, -4)), ((44, 66), (3, 14)), ((44, 66), (14, 7))):
        chain(f, ((ox + x, oy + y, 25), (ox + x + dx, oy + y + dy, 25)), 4.6, 2.0, "bamboo leaf", 2.0, step=5.0)
    # polar bear
    ox, oy = -54.0, -92.0
    strip(f, ox, oy)
    legs(f, ox, oy, (-29, -20, 10, 19), 30, 10.0)
    beast(f, ox, oy, ((-36, 32), (-38, 48), (-28, 58), (-8, 57), (12, 55), (24, 60), (34, 64), (42, 62), (56, 53), (56, 48), (42, 47), (32, 46), (22, 38), (12, 30), (-4, 28), (-24, 27)), "long back and long neck", (40, 56), 3.6, 3.8)
    chain(f, ((ox + 32, oy + 64, 4), (ox + 31, oy + 71, 4)), 6.0, 5.0, "small round ear", 3.6, step=4.2)
    f.plate(at(ox + 57, oy + 51, 2), NEAR, UP, (4.6, 5.0, 5.0), "nose")
    chain(f, ((ox - 38, oy + 46, 0), (ox - 43, oy + 40, 0)), 5.0, 4.0, "stub of a tail", 4.0, step=4.4)
    # cub on a trunk
    ox, oy = 56.0, -60.0
    chain(f, ((ox + 20, oy - 46, 0), (ox + 18, oy, 0), (ox + 21, oy + 48, 0)), 13.0, 10.0, "trunk", 10.0, step=6.4)
    chain(f, ((ox + 21, oy + 36, 0), (ox + 36, oy + 44, 0)), 5.0, 3.4, "stub of a branch", 4.0, step=5.2)
    beast(f, ox, oy, ((-16, -30), (-20, -14), (-15, 4), (-6, 12), (6, 10), (11, -4), (12, -20), (4, -32)), "small round body")
    beast(f, ox, oy, ((-12, 13), (-14, 26), (-6, 34), (4, 32), (9, 26), (20, 25), (21, 18), (8, 13)), "head", (3, 26), 3.2, 3.2, 5.0)
    f.plate(at(ox + 22, oy + 23, 3), NEAR, UP, (4.4, 5.0, 4.4), "nose")
    for x in (-10, 0):
        chain(f, ((ox + x, oy + 34, 4), (ox + x - 1, oy + 39, 4)), 5.6, 4.0, "round ear", 4.0, step=4.2)
    for y0, y1 in ((2, 12), (-24, -22)):
        chain(f, ((ox + 5, oy + y0, 9), (ox + 14, oy + y1 - 2, 12), (ox + 25, oy + y1, 10)), 8.0, 6.0, "paw round the trunk", 6.0, step=5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NobodyToldThePanda": (nobody_told_the_panda, "Four bears: a brown bear standing up, a panda with bamboo, a polar bear walking and a black bear cub on a trunk.", "Three of them eat what they are supposed to. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
