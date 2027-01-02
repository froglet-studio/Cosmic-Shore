#!/usr/bin/env python3
"""Four diggers: a dog after its bone, a sea turtle laying eggs, a badger in its sett and a rabbit looking out of its hole."""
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




def mind_the_earth(seed=0):
    """Four diggers, each with the ground cut open, two above two: a dog flinging earth out behind it over a buried bone; a
    sea turtle dropping round eggs into the hole it dug; a badger under the ground at the end of its tunnel; and a
    rabbit sat in the mouth of its burrow, head and ears above the grass."""
    f = Figure()

    def ground(ox, y, a, b, gap=None, rows=1):
        n = round((b - a) / 9.4)
        for r in range(rows):
            for k in range(n):
                x = a + (b - a) * (k + 0.5) / n
                if gap and gap[0] < x < gap[1]:
                    continue
                f.plate(at(ox + x, y - 7.2 * r), NEAR, RIGHT, (6.0, 11.0, (b - a) / n - 0.9), "ground")
    # dog
    ox, oy = -58.0, 56.0
    shape(f, ((-22, 4), (-22, 16), (-10, 18), (8, 6), (18, 0), (18, -10), (6, -8), (-10, 2)), ox, oy + 4, 1.0, "dog", 6.0, 3.4)
    shape(f, ((-9, -4), (-8, 6), (0, 9), (6, 4), (13, -4), (11, -9), (2, -9)), ox + 25, oy - 1, 1.0, "head", 6.0, 2.9, holes=((1, 1, 2.1),))
    chain(f, ((ox + 21, oy + 7, 5), (ox + 14, oy + 2, 7), (ox + 14, oy - 8, 7)), 5.0, 4.4, "ear", 3.4, step=4.4)
    for x in (-20, -13):
        chain(f, ((ox + x, oy + 6, 0), (ox + x - 2, oy - 18, 0)), 5.0, 4.4, "hind leg", 5.0, step=5.0)
    for x, z in ((14, 5), (20, -4)):
        chain(f, ((ox + x, oy - 8, z), (ox + x + 5, oy - 24, z)), 4.4, 4.0, "front paw", 4.4, step=4.8)
    chain(f, ((ox - 22, oy + 18, 0), (ox - 30, oy + 32, 0), (ox - 24, oy + 42, 0)), 4.4, 3.6, "tail", 4.0, step=4.8)
    ground(ox, oy - 24, -58, 56, gap=(6, 36))
    for d in (2.95, 2.7, 2.45):
        for r in (12, 23, 34, 45):
            f.plate(at(ox + 6 + r * math.cos(d), oy - 20 + r * math.sin(d) - 0.004 * r * r), NEAR, at(math.cos(d), math.sin(d)), (5.0, 5.0, 6.0), "flung earth")
    bar(f, at(ox + 10, oy - 39), at(ox + 34, oy - 39), 4.0, 5.0, "bone", 5.0)
    for x in (9, 35):
        for y in (-43, -35):
            orb(f, ox + x, oy + y, 0.0, 3.2, "bone")
    # turtle
    ox, oy = 58.0, 56.0
    shape(f, ((-32, -4), (-26, 10), (-8, 19), (12, 16), (26, 6), (30, -4), (0, -8)), ox + 2, oy + 2, 1.0, "sea turtle", 8.0, 3.7)
    shape(f, ((-8, -5), (-7, 5), (1, 8), (9, 3), (9, -5)), ox + 40, oy + 3, 1.0, "head", 6.0, 2.9, holes=((2, 1, 2.1),))
    chain(f, ((ox + 22, oy - 4, 7), (ox + 30, oy - 10, 8), (ox + 16, oy - 17, 8)), 7.0, 4.4, "front flipper", 3.6, step=4.8)
    chain(f, ((ox - 28, oy - 2, 7), (ox - 40, oy - 12, 7)), 6.4, 5.0, "hind flipper", 3.6, step=4.8)
    ground(ox, oy - 21, -56, 56, gap=(-37, -10))
    rim(f, [(ox - 24 + 20 * math.cos(a), oy - 42 + 17 * math.sin(a)) for a in [math.pi * (0.72 + 1.56 * i / 14) for i in range(15)]], "nest", 4.0, 9.0, closed=False, step=5.4)
    for x, y in ((-24, -52), (-33, -46), (-15, -46), (-24, -41), (-24, -27), (-22, -13)):
        orb(f, ox + x, oy + y, 0.0, 4.4, "egg")
    # badger
    ox, oy = -58.0, -74.0
    ground(ox, oy + 34, -58, 58, gap=(-52, -26))
    chain(f, ((ox - 52, oy + 28, 0), (ox - 48, oy + 4, 0), (ox - 26, oy - 24, 0), (ox + 6, oy - 30, 0)), 4.6, 4.6, "tunnel", 9.0, step=6.0)
    chain(f, ((ox - 26, oy + 28, 0), (ox - 22, oy + 12, 0), (ox - 8, oy + 8, 0)), 4.6, 4.6, "tunnel", 9.0, step=6.0)
    rim(f, [(ox + 24 + 38 * math.cos(a), oy - 10 + 25 * math.sin(a)) for a in [math.pi * (0.86 - 1.6 * i / 18) for i in range(19)]], "sett", 4.6, 9.0, closed=False, step=5.8)
    shape(f, ((-24, -9), (-26, 4), (-12, 12), (8, 10), (16, 2), (14, -9)), ox + 22, oy - 14, 1.0, "badger", 7.0, 3.6)
    for a, b, c, d, w in ((0, 13, 0, -9, 5.4), (-10.5, 9, -6.5, -8, 4.4), (10.5, 9, 6.5, -8, 4.4)):   # its face, white bands with dark between
        bar(f, at(ox + 38 + a, oy - 6 + b, 13), at(ox + 38 + c, oy - 6 + d, 13), w, 4.0, "badger's striped face", 4.4)
    orb(f, ox + 38, oy - 17, 14.0, 3.0, "nose")
    for s in (-1.0, 1.0):
        orb(f, ox + 38 + s * 11, oy + 7, 11.0, 3.0, "small ear")
    for x in (4, 14, 30):
        bar(f, at(ox + x, oy - 24), at(ox + x + 2, oy - 31), 5.0, 6.0, "leg", 4.4)
    for r, w in ((0, 16), (1, 9)):
        for k in range(3 - r):
            f.plate(at(ox - 8 - w + 2 * w * (k + 0.5) / (3 - r), oy + 41 + 6.6 * r), NEAR, RIGHT, (5.6, 10.0, 2 * w / (3 - r) - 1), "spoil heap")
    # rabbit
    ox, oy = 60.0, -74.0
    ground(ox, oy + 8, -56, 56, gap=(-12, 34))
    shape(f, ((-12, -30), (-15, -14), (-9, 4), (0, 10), (9, 6), (14, -10), (13, -28)), ox + 11, oy + 2, 1.0, "rabbit", 7.0, 3.5)
    shape(f, ((-10, -7), (-10, 6), (-2, 11), (7, 8), (15, 1), (14, -6), (4, -10)), ox + 11, oy + 23, 1.05, "rabbit's head", 7.0, 2.9, holes=((3, 2, 2.4),))
    for x, d in ((4, -7), (10, -1)):
        chain(f, ((ox + x, oy + 35, 0), (ox + x + d, oy + 48, 0), (ox + x + d, oy + 62, 0)), 5.6, 4.4, "long ear", 4.0, step=4.8)
    for z in (4.0, 9.0):
        chain(f, ((ox + 19, oy + 6 - z, z), (ox + 28, oy + 10 - 0.4 * z, z), (ox + 36, oy + 13 - 0.4 * z, z)), 4.0, 3.6, "paw on the edge", 4.0, step=4.4)
    chain(f, ((ox - 10, oy + 2, 0), (ox + 2, oy - 14, 0), (ox + 14, oy - 32, 0), (ox + 32, oy - 44, 0), (ox + 54, oy - 42, 0)), 4.6, 4.6, "burrow", 9.0, step=5.8)
    chain(f, ((ox + 36, oy + 2, 0), (ox + 48, oy - 8, 0), (ox + 56, oy - 22, 0)), 4.6, 4.6, "burrow", 9.0, step=5.8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "MindTheEarth": (mind_the_earth, "Four diggers: a dog after its bone, a sea turtle laying eggs, a badger in its sett and a rabbit looking out of its hole.", "Nobody here will fill it in, except the turtle. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
