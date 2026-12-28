#!/usr/bin/env python3
"""Four animals showing off: a peacock's fan, a frigatebird's balloon, a lizard's throat flap and a frog's bubble."""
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




def look_at_me(seed=0):
    """Four show-offs, two above two: a peacock from in front with its fan up, an eye on every feather; a frigatebird with
    its throat blown up like a balloon; a lizard on a stem with a round flap let down under its chin; and a frog with a
    bubble of a throat as big as itself."""
    f = Figure()
    # peacock
    ox, oy = -56.0, 30.0
    for i in range(10):
        d = math.pi * (0.04 + 0.92 * i / 9)
        u = at(math.cos(d), math.sin(d))
        o = at(ox, oy)
        for r1, r2, wd in ((18, 52, 2.4),):
            bar(f, o + u * r1, o + u * (r2 - 7), wd, 3.0, "tail feather", 5.6)
        orb(f, ox + 51 * math.cos(d), oy + 51 * math.sin(d), 0.0, 5.4, "eye of the feather")
    shape(f, ((-11, -14), (-12, 0), (-6, 12), (-4, 30), (4, 30), (6, 12), (12, 0), (11, -14), (0, -20)), ox, oy, 1.0, "peacock", 6.0, 3.5)
    orb(f, ox, oy + 35, 4.0, 5.4, "head")
    for d in (1.2, 1.57, 1.94):
        bar(f, at(ox, oy + 40, 5), at(ox, oy + 40, 5) + at(math.cos(d), math.sin(d)) * 10, 1.6, 2.0, "crown", 4.6)
    for s in (-1.0, 1.0):
        bar(f, at(ox + s * 5, oy - 20), at(ox + s * 5, oy - 32), 2.8, 3.0, "leg", 5.0)
    # frigatebird
    ox, oy = 56.0, 50.0
    shape(f, ((-40, -22), (-30, -4), (-14, 10), (0, 16), (10, 8), (10, -8), (0, -18), (-20, -20)), ox, oy, 1.0, "frigatebird", 6.0, 3.8)
    orb(f, ox + 24, oy - 2, 3.0, 17.0, "balloon", 3.0)
    shape(f, ((-9, -4), (-8, 7), (0, 10), (8, 6), (9, -2)), ox + 11, oy + 23, 1.0, "head", 5.0, 3.0)
    chain(f, ((ox + 21, oy + 26, 0), (ox + 38, oy + 26, 0), (ox + 48, oy + 23, 0), (ox + 48, oy + 16, 0)), 4.4, 3.0, "hooked bill", 4.0, step=4.8)
    for k in (0, 1):
        bar(f, at(ox - 38, oy - 22 - 5 * k), at(ox - 56, oy - 28 - 13 * k), 4.0, 3.0, "forked tail", 5.0)
    bar(f, at(ox - 26, oy - 29), at(ox + 44, oy - 33), 5.0, 6.0, "bough", 6.0)
    # lizard with a flap
    ox, oy = -54.0, -62.0
    bar(f, at(ox - 44, oy - 30), at(ox + 44, oy - 14), 5.6, 6.0, "stem", 6.0)
    chain(f, ((ox - 46, oy - 40, 4), (ox - 42, oy - 14, 3), (ox - 26, oy - 8, 0), (ox - 4, oy + 2, 0), (ox + 8, oy + 16, 0), (ox + 16, oy + 29, 0)), 3.0, 12.0, "lizard", 7.0, step=4.8)
    shape(f, ((-9, -6), (-10, 5), (0, 9), (12, 5), (24, 0), (22, -5), (6, -7)), ox + 24, oy + 36, 1.0, "head", 5.0, 3.1, holes=((3, 3, 2.2),))
    shape(f, [(0, 0)] + [(23 * math.cos(d), 23 * math.sin(d)) for d in [0.10 - 0.262 * i for i in range(8)]], ox + 28, oy + 24, 1.0, "throat flap", 1.0, 3.6)
    for x, y in ((-22, -12), (6, 2)):
        chain(f, ((ox + x, oy + y, 5), (ox + x + 7, oy + y - 7, 6), (ox + x + 3, oy + y - 13, 6)), 3.0, 2.4, "leg", 3.0, step=4.4)
    # frog
    ox, oy = 52.0, -76.0
    shape(f, ((-32, -18), (-32, -4), (-20, 10), (-4, 20), (8, 25), (14, 30), (21, 26), (30, 16), (22, 9), (8, 2), (4, -12), (-6, -18)), ox, oy, 1.0, "frog", 6.0, 3.6, holes=((14, 23, 2.4),))
    orb(f, ox + 24, oy - 6, 3.0, 15.0, "throat bubble", 3.0)
    chain(f, ((ox - 28, oy - 6, 6), (ox - 10, oy - 4, 7), (ox - 24, oy - 20, 7), (ox - 8, oy - 22, 7)), 5.0, 3.6, "hind leg", 4.0, step=4.6)
    bar(f, at(ox + 5, oy - 14), at(ox + 5, oy - 24), 3.6, 4.0, "front leg", 4.6)
    bar(f, at(ox - 40, oy - 27), at(ox + 40, oy - 27), 4.0, 8.0, "ground", 6.4)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NobodyHasLookedYet": (look_at_me, "Four animals showing off: a peacock's fan, a frigatebird's balloon, a lizard's throat flap and a frog's bubble.", "She has seen better. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
