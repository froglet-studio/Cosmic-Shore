#!/usr/bin/env python3
"""A bat closing its mouth on nothing but the tail of a luna moth."""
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


def wrong_end_again():
    """A luna moth getting away from a bat: above, the moth seen from behind with its broad wings open, a round window in each and two long twisted tails trailing far below them; under it a bat coming up from in front, wings spread like an umbrella with the fingers showing, big ears, a square open mouth; and the bat's teeth have closed on nothing but the tip of the right-hand tail."""
    f = Figure()
    for g in (-1.0, 1.0):
        fore = ((3, 84), (14, 94), (36, 104), (62, 106), (80, 100), (70, 88), (60, 74), (44, 64), (20, 60), (4, 62))
        shape(f, [(g * x, y) for x, y in fore], 0.0, 0.0, 1.0, "forewing", 4.6, 4.4, holes=((g * 42.0, 86.0, 5.0),))
        hind = ((4, 60), (20, 58), (42, 60), (50, 50), (44, 38), (36, 28), (24, 30), (12, 42))
        shape(f, [(g * x, y) for x, y in hind], 0.0, 0.0, 1.0, "hindwing", 4.6, 4.4, holes=((g * 30.0, 47.0, 4.4),))
        end = (34.0, -27.0) if g > 0 else (52.0, -28.0)
        chain(f, ((g * 30.0, 28.0), (g * 36.0, 10.0), (g * 33.0, -8.0), (g * end[0], end[1])), 9.0, 6.0, "tail", 4.0, step=5.6)
        for m in range(4):
            u = W.unit(at(g * 0.8, 1.0))
            f.plate(at(g * 4.0, 92.0) + u * (3.0 + 4.2 * m), NEAR, u, (6.0 - 1.0 * m, 3.0, 3.6), "feeler")
    f.plate(at(-51.0, -33.0), NEAR, UP, (9.0, 4.0, 6.0), "tail")
    for m, w in enumerate((8.0, 10.0, 11.0, 11.0, 9.0, 7.0)):
        f.plate(at(0.0, 88.0 - 6.4 * m, 2.0), NEAR, UP, (w, 11.0, 6.0), "body")
    # the bat, its mouth at the tip of the right tail
    bx, by = 34.0, -56.0
    P = lambda x, y: (bx + x, by + y)
    head = ((-11, 0), (-13, 10), (-15, 24), (-8, 16), (0, 14), (8, 16), (15, 24), (13, 10), (11, 0), (7, -8), (-7, -8))
    shape(f, head, bx, by + 4.0, 1.0, "bat head", 11.0, 3.2, holes=((-6.4, 6.0, 2.6), (6.4, 6.0, 2.6), (0.0, -3.0, 4.0)))
    for m, w in enumerate((15.0, 18.0, 16.0, 12.0, 8.0)):
        f.plate(at(bx, by - 9.0 - 6.4 * m), NEAR, UP, (w, 11.0, 6.0), "bat body")
    for g, k in ((-1.0, 1.15), (1.0, 0.92)):
        Q = lambda x, y: (bx + g * k * x, by + y)
        chain(f, (Q(9, -10), Q(28, 2), Q(46, 12)), 5.0, 4.0, "arm", 4.4, step=5.6)
        for (x1, y1), (x2, y2) in (((62, 2), (72, -16)), ((50, -10), (54, -30)), ((34, -16), (33, -36))):
            chain(f, (Q(46, 12), Q(x1, y1), Q(x2, y2)), 3.0, 2.4, "finger", 3.0, step=6.0)
        web = ((8, -10), (28, 0), (45, 10), (60, 0), (70, -14), (62, -16), (53, -28), (44, -26), (33, -34), (22, -28), (10, -32))
        shape(f, [(g * k * x, y) for x, y in web], bx, by, 1.0, "wing", 2.6, 6.4)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WrongEndAgain": (wrong_end_again, "A bat closing its mouth on nothing but the tail of a luna moth.", "It heard the tails twisting and it was quite sure. It was very nearly right. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
