#!/usr/bin/env python3
"""A bird with a crossed bill."""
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


def bent_for_the_job():
    """A crossbill at work: a stout bird side on, gripping a big hanging fir cone, its bill's two tips crossed over each other and pushed in under a scale; the cone's scales overlap like roof tiles, two of them prised open and a winged seed spinning down below."""
    f = Figure()
    chain(f, ((-90.0, 92.0), (-40.0, 96.0), (10.0, 92.0), (70.0, 98.0)), 8.0, 5.0, "twig", 8.0, step=11.0)
    for x, a in ((-70.0, -0.5), (-40.0, 0.3), (-22.0, -0.4), (72.0, 0.4), (60.0, -0.3)):   # needles
        for m in range(3):
            d = at(math.sin(a + 0.35 * m), -math.cos(a + 0.35 * m))
            f.plate(at(x + 5.0 * m, 90.0) + d * 9.0, NEAR, d, (2.4, 2.4, 15.0), "needle")
    chain(f, ((44.0, 92.0), (44.0, 78.0)), 6.0, 6.0, "twig", 6.0, step=8.0)
    for r in range(11):                                                  # the cone, scale over scale
        y = 70.0 - 13.4 * r
        R = 27.0 * math.sin(math.pi * (0.2 + 0.74 * r / 10.0)) ** 0.7
        n = max(6, round(TAU * R / 15.0))
        for m in range(n):
            a = TAU * (m + 0.5 * (r % 2)) / n
            o = at(math.cos(a), 0.0, math.sin(a))
            if r == 4 and math.cos(a) < -0.7:                      # where the bill has prised
                u = W.unit(o * 1.0 - UP * 0.35)
                f.plate(at(44.0, y) + o * (R + 5.0), W.unit(np.cross(u, NEAR)), u, (12.0, 3.4, 15.0), "openscale")
                continue
            u = W.unit(-UP + o * 0.32)
            f.plate(at(44.0, y) + o * R, W.unit(o + UP * 0.32), u, (TAU * R / n * 0.93, 3.6, 16.5), "scale")
    B = (-37.0, 14.0)                                                     # the bird
    for x, lo, hi in ((-32.0, -17.0, -3.0), (-25.6, -22.0, 8.0), (-19.2, -25.0, 16.0), (-12.8, -26.0, 22.0), (-6.4, -25.0, 28.0), (0.0, -22.0, 33.0), (6.4, -16.0, 36.0), (12.8, -6.0, 36.0)):
        n = 2 if hi - lo > 44.0 else 1
        for m in range(n):
            h = (hi - lo) / n
            f.plate(at(B[0] + x + 9.0, B[1] + lo + h * (m + 0.5)), NEAR, UP, (6.2, 0.62 * min(hi - lo, 50.0), h * 0.985), "bird")
    for x, lo, hi in ((6.0, 37.0, 55.0), (12.0, 36.0, 60.0), (18.0, 34.0, 61.0), (24.0, 34.0, 58.0), (30.0, 37.0, 52.0)):
        f.plate(at(B[0] + x - 4.0, B[1] + (lo + hi) / 2 + 3.0), NEAR, UP, (5.8, 24.0, hi - lo), "head")
    f.plate(at(B[0] + 18.0, B[1] + 51.0, 13.6), NEAR, UP, (4.8, 3.0, 4.8), "eye")
    chain(f, ((B[0] + 29.0, B[1] + 48.0), (B[0] + 42.0, B[1] + 47.0), (B[0] + 53.0, B[1] + 24.0)), 11.0, 3.4, "bill", 6.0, step=6.0, z=4.0)     # the upper half, hooked down
    chain(f, ((B[0] + 28.0, B[1] + 34.0), (B[0] + 41.0, B[1] + 30.0), (B[0] + 53.0, B[1] + 52.0)), 9.0, 3.4, "bill", 6.0, step=6.0, z=-4.0)    # the lower, hooked up across it
    for m in range(6):                                                   # the folded wing
        f.plate(at(B[0] + 13.0 - 7.0 * m, B[1] + 8.0 - 6.4 * m, 17.0), NEAR, W.unit(at(-0.85, -0.6)), (17.0 - 1.9 * m, 5.0, 9.0), "wing")
    for g in (-0.35, 0.05):                                              # a notched tail
        d = W.unit(at(-0.9, -0.62 + g))
        for m in range(3):
            f.plate(at(B[0] - 24.0, B[1] - 13.0) + d * (6.0 + 9.4 * m), NEAR, d, (6.6, 5.0, 9.0), "tail")
    for y in (-24.0, -6.0):                                              # feet on the cone
        chain(f, ((B[0] + 14.0, B[1] - 20.0), (B[0] + 32.0, y - 6.0), (B[0] + 54.0, y - 1.0)), 5.0, 3.4, "leg", 4.4, step=7.0, z=12.0 if y < -10 else -12.0)
    S = at(4.0, -52.0)                                                  # the seed and its one wing, falling
    d = W.unit(at(-0.8, 0.6))
    f.plate(S, NEAR, d, (8.0, 6.0, 10.0), "seed")
    for m in range(3):
        f.plate(S + d * (10.0 + 8.0 * m), NEAR, d, (8.0 + 3.0 * math.sin(1.2 * m), 2.4, 7.6), "seed")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BentForTheJob": (bent_for_the_job, "A crossbill on a hanging fir cone, its crossed bill pushed in under a scale and a winged seed falling.", "It is not a mistake, it is a key. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
