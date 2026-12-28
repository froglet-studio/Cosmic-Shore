#!/usr/bin/env python3
"""A viper and a bird."""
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


def not_a_spider():
    """A spider-tailed viper fishing for birds, all seen from above: at the bottom right a broad arrow of a head with a horn over each eye, then a thick banded body in two wide curves that thins to a thread of a tail at the left; the tail ends in a round lump with four thin scales to each side, just like a fat spider; from the top a small bird with spread wings and a fanned tail comes down on it, beak open."""
    f = Figure()
    H = at(72.0, -26.0)                                                  # the head, pointing up at the bird
    for m, h in enumerate((18.0, 27.0, 34.0, 36.0, 29.0, 19.0, 11.0)):
        f.plate(H + UP * (6.2 * m), NEAR, UP, (h, 14.0, 5.8), "head")
    for g in (-1.0, 1.0):
        f.plate(H + RIGHT * 11.0 * g + UP * 21.0 + NEAR * 9.0, NEAR, UP, (8.0, 5.0, 8.0), "eye")
        for m in range(2):
            f.plate(H + RIGHT * (14.0 + 5.0 * m) * g + UP * (30.0 + 3.4 * m), NEAR, W.unit(at(g, 0.7)), (4.6 - 1.6 * m, 4.0, 6.0), "horn")
    chain(f, ((72.0, -31.0), (72.0, -52.0), (60.0, -74.0), (38.0, -80.0), (20.0, -66.0), (14.0, -44.0), (0.0, -28.0), (-20.0, -30.0), (-28.0, -50.0), (-40.0, -70.0), (-62.0, -72.0), (-74.0, -54.0), (-72.0, -34.0), (-64.0, -16.0)), 21.0, 4.0, "snake", 14.0, step=6.8)
    S = at(-57.0, 0.0)                                                   # the tail's end, a spider to look at
    u = W.unit(at(0.3, 1.0))
    v = W.unit(at(1.0, -0.3))
    for m, w in enumerate((10.0, 17.0, 20.0, 17.0, 9.0)):
        f.plate(S + u * (5.2 * m - 10.0), NEAR, u, (w, 12.0, 4.9), "lure")
    for g in (-1.0, 1.0):
        for a0, a1, b1, a2, b2 in ((9.0, 18.0, 17.0, 32.0, 20.0), (4.0, 9.0, 21.0, 14.0, 32.0), (-2.0, -5.0, 21.0, -10.0, 32.0), (-7.0, -15.0, 17.0, -27.0, 24.0)):
            w0, w1, w2 = S + u * a0 + v * g * 8.0, S + u * a1 + v * g * b1, S + u * a2 + v * g * b2
            for p0, p1 in ((w0, w1), (w1, w2)):
                n = max(1, round(float(np.linalg.norm(p1 - p0)) / 7.0))
                for m in range(n):
                    f.plate(p0 + (p1 - p0) * (m + 0.5) / n, NEAR, W.unit(p1 - p0), (3.0, 3.0, float(np.linalg.norm(p1 - p0)) / n * 0.94), "leg")
    B = at(-10.0, 76.0)                                                  # the bird, coming down on it
    d = W.unit(at(-0.62, -0.78))
    n2 = W.unit(np.cross(d, NEAR))
    for m, w in enumerate((8.0, 14.0, 18.0, 19.0, 16.0, 12.0)):
        f.plate(B + d * (6.0 * m - 14.0), NEAR, d, (w, 0.8 * w, 5.7), "bird")
    for m, w in enumerate((14.0, 13.0)):
        f.plate(B + d * (21.0 + 5.6 * m), NEAR, d, (w, 11.0, 5.4), "birdhead")
    for g in (-1.0, 1.0):
        f.plate(B + d * 25.0 + n2 * 4.0 * g + NEAR * 7.4, NEAR, d, (3.6, 3.0, 3.6), "eye")
        f.plate(B + d * 33.0 + n2 * 2.6 * g, NEAR, W.unit(d + n2 * 0.3 * g), (3.0, 4.0, 8.0), "beak")
        k = W.unit(n2 * g - d * 0.25)
        for m, w in enumerate((17.0, 20.0, 20.0, 17.0, 12.0, 7.0)):
            f.plate(B + d * (2.0 - m) + k * (13.0 + 6.8 * m), NEAR, k, (w, 3.4, 6.5), "wing")
    for b in (-0.5, 0.0, 0.5):
        f.plate(B - d * 24.0 + n2 * 14.0 * b, NEAR, W.unit(-d + n2 * b), (6.0, 3.4, 15.0), "birdtail")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NotASpider": (not_a_spider, "A spider-tailed viper luring a bird with the end of its tail.", "The bird was sure it had seen a spider. That is all it was ever sure of. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
