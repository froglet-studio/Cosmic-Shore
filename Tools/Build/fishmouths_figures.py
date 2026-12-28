#!/usr/bin/env python3
"""Four fish mouths and what they are for: turned up for flies, straight ahead for fish, underneath for worms and a tube for coral."""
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



def depends_where_dinner_is(seed=0):
    """Four fish heads, all facing right, and where each one's mouth is, with its dinner, two over two: one with the
    mouth turned up, taking a fly from the surface; one with it straight ahead and full of teeth, after a small fish; one
    with it underneath and two feelers, over worms in the mud; and one with a long tube, reaching into coral."""
    f = Figure()

    def water(ox, y):
        for i in range(13):
            if i % 4 != 3:
                f.plate(at(ox - 42 + 7.0 * i, y + 1.4 * (i % 2)), NEAR, RIGHT, (3.0, 8.0, 6.0), "top of the water")

    def fins(ox, oy, top, low):
        """The start of the back fin and the fin behind the gill, so that a head is a fish's."""
        for k in range(4):
            x = ox - 36 + 7.0 * k
            chain(f, ((x + 5, oy + top + 3, 0), (x - 3, oy + top + 19 - 3 * k, 0)), 5.0, 3.6, "back fin", 3.4, step=5.4)
        for k in range(3):
            chain(f, ((ox - 14 + 3 * k, oy + low - 3, 4), (ox - 27 + 5 * k, oy + low - 17 - 2 * k, 6)), 4.8, 4.0, "breast fin", 3.4, step=5.4)
    # up
    ox, oy = -60.0, 48.0
    shape(f, ((-40, 17), (-10, 17), (14, 18), (27, 27), (31, 22), (22, 8), (12, -4), (-6, -15), (-40, -19)), ox, oy, 1.0, "head with its mouth on top", 1.0, 3.6, holes=((8, 9, 6.6),))
    f.plate(at(ox + 8, oy + 9, 2), NEAR, UP, (4.6, 4.0, 4.6), "eye")
    water(ox, oy + 40)
    shape(f, ((-6, 0), (-4, 5), (4, 5), (7, 1), (3, -3), (-4, -3)), ox + 28, oy + 48, 1.0, "fly on the water", 4.0, 2.5)
    for s in (-1.0, 1.0):
        chain(f, ((ox + 27 + s * 2, oy + 53, 0), (ox + 27 + s * 9, oy + 63, 0)), 4.0, 4.8, "fly's wing", 2.0, step=5.0)
    fins(ox, oy, 17, -17)
    # straight
    ox, oy = 50.0, 56.0
    shape(f, ((-40, 21), (-14, 22), (10, 16), (34, 6), (32, 2), (6, 1), (4, -3), (31, -5), (33, -10), (10, -16), (-14, -20), (-40, -19)), ox, oy, 1.0, "head with its mouth in front", 1.0, 3.6, holes=((2, 10, 6.4),))
    f.plate(at(ox + 2, oy + 10, 2), NEAR, UP, (4.6, 4.0, 4.6), "eye")
    for i in range(5):
        x = ox + 10 + 5.2 * i
        f.plate(at(x, oy - 1.0 + 2.6 * (1 if i % 2 else -1), 2), NEAR, UP, (2.0, 3.0, 5.4), "tooth")
    shape(f, ((-9, 0), (-1, 6), (9, 2), (16, 7), (15, -6), (9, -1), (-1, -5)), ox + 50, oy - 1, 1.0, "small fish", 4.0, 2.6)
    fins(ox, oy, 21, -20)
    # under
    ox, oy = -60.0, -66.0
    shape(f, ((-40, 27), (-14, 25), (8, 16), (24, 3), (27, -6), (18, -11), (4, -12), (-14, -14), (-40, -14)), ox, oy, 1.0, "head with its mouth underneath", 1.0, 3.6, holes=((6, 5, 6.4),))
    f.plate(at(ox + 6, oy + 5, 2), NEAR, UP, (4.6, 4.0, 4.6), "eye")
    chain(f, ((ox + 14, oy - 13, 0), (ox + 13, oy - 20, 0), (ox + 6, oy - 21, 0)), 4.4, 4.4, "mouth underneath", 5.0, step=4.4)
    for x, d in ((22, 6), (4, -6)):
        chain(f, ((ox + x, oy - 13, 4), (ox + x + d, oy - 24, 5), (ox + x + 1.4 * d, oy - 32, 5)), 2.4, 1.8, "feeler", 2.4, step=4.8)
    chain(f, ((ox - 44, oy - 38, 0), (ox, oy - 36, 0), (ox + 46, oy - 38, 0)), 6.0, 6.0, "mud", 10.0, step=7.0)
    chain(f, ((ox + 36, oy - 33, 2), (ox + 39, oy - 25, 2), (ox + 34, oy - 19, 2), (ox + 38, oy - 12, 2)), 3.4, 3.0, "worm", 3.4, step=4.4)
    fins(ox, oy, 26, -12)
    # tube
    ox, oy = 46.0, -66.0
    shape(f, ((-36, 26), (-16, 24), (0, 13), (10, 5), (10, -3), (0, -9), (-16, -18), (-36, -20)), ox, oy, 1.0, "head with a tube", 1.0, 3.6, holes=((-6, 6, 6.4),))
    f.plate(at(ox - 6, oy + 6, 2), NEAR, UP, (4.6, 4.0, 4.6), "eye")
    chain(f, ((ox + 11, oy + 1, 0), (ox + 25, oy - 1, 0), (ox + 38, oy - 3, 0)), 7.0, 5.0, "long tube of a mouth", 6.0, step=5.0)
    for x0, y0, pts in ((52, -40, ((50, -22), (43, -12))), (52, -26, ((60, -10), (56, 4), (47, 8))), (58, -14, ((68, -2), (67, 12)))):
        chain(f, [(ox + x0, oy + y0, 0)] + [(ox + a, oy + b, 0) for a, b in pts], 6.4, 5.0, "branch of coral", 6.0, step=5.2)
    fins(ox, oy, 25, -19)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "DependsWhereDinnerIs": (depends_where_dinner_is, "Four fish mouths and what they are for: turned up for flies, straight ahead for fish, underneath for worms and a tube for coral.", "Nobody orders from the wrong shelf. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
