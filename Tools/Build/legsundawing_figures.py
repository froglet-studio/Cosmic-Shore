#!/usr/bin/env python3
"""A jacana and his chicks."""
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


def count_the_legs():
    """A father jacana on the lily pads with his chicks tucked under his wing: a bird side on with a round body, a short tail, a slim neck and a pointed beak, standing on two long legs whose toes and claws are longer than its shins; from under the closed wing hang three more pairs of small legs with long toes; big round pads with a slit float beneath, and one more chick runs behind on its own."""
    f = Figure()
    def body(x, y, k, z):
        """side on, beak to the left"""
        p = lambda a, b, c=0.0: at(x + k * a, y + k * b, z + c)
        for a, lo, hi in ((-26.0, 6.0, 26.0), (-19.0, -4.0, 31.0), (-12.0, -10.0, 33.0), (-5.0, -13.0, 33.0), (2.0, -14.0, 32.0), (9.0, -13.0, 30.0), (16.0, -10.0, 27.0), (23.0, -5.0, 23.0), (30.0, 1.0, 19.0), (37.0, 5.0, 14.0)):
            f.plate(p(a, (lo + hi) / 2), NEAR, UP, (6.4 * k, 20.0 * k, (hi - lo) * k), "bird")
        for a, b, w in ((-30.0, 31.0, 13.0), (-33.0, 40.0, 11.0), (-34.0, 49.0, 11.0)):
            f.plate(p(a, b), NEAR, UP, (w * k, 11.0 * k, 8.6 * k), "neck")
        for m, w in enumerate((9.0, 14.0, 14.0, 9.0)):
            f.plate(p(-38.0, 55.6 + 4.6 * m), NEAR, UP, (1.35 * w * k, 13.0 * k, 4.3 * k), "head")
        for m in range(3):
            f.plate(p(-50.0 - 6.0 * m, 60.0 - 0.9 * m), NEAR, RIGHT, ((6.0 - 1.6 * m) * k, 5.0 * k, 5.7 * k), "beak")
        f.plate(p(-40.0, 63.0, 8.0 * k), NEAR, UP, (4.0 * k, 3.0 * k, 4.0 * k), "eye")
        return p
    p = body(4.0, 34.0, 1.0, -6.0)
    for a, lo, hi in ((-10.0, 2.0, 24.0), (-2.0, -7.0, 24.0), (6.0, -9.0, 22.0), (14.0, -6.0, 19.0), (22.0, 0.0, 15.0)):   # the closed wing
        f.plate(p(a, (lo + hi) / 2, 14.0), NEAR, UP, (7.2, 5.0, hi - lo), "wing")
    G = -56.0
    def foot(x, z, k, part):
        for dx, dz, n in ((-1.0, 0.35, 4), (-0.8, -0.5, 4), (-0.45, 0.95, 3), (1.0, 0.1, 4)):
            u = W.unit(RIGHT * dx + NEAR * dz)
            for m in range(n):
                f.plate(at(x, G + 3.0, z) + u * k * (4.0 + 7.0 * m), UP, u, (3.4 * k, 3.0 * k, 6.6 * k), part)
    for hip, knee, toe, z in ((-6.0, -14.0, -26.0, -2.0), (10.0, 20.0, 34.0, -14.0)):    # his own two legs
        chain(f, ((hip, 18.0), (knee, -14.0), (toe, G + 6.0)), 5.0, 4.6, "leg", 5.0, step=8.0, z=z)
        foot(toe, z, 1.0, "leg")
    for m, x in enumerate((-5.0, 4.0, 13.0, 22.0)):                                      # the chicks' legs under the wing
        chain(f, ((x + 2.0, 24.0), (x - 1.0, 12.0), (x + 1.5, -2.0)), 3.0, 2.8, "chickleg", 3.0, step=6.0, z=10.0)
        for d in (-1.0, 0.2, 1.1):
            u = W.unit(at(d, -0.55))
            f.plate(at(x + 1.5, -3.0, 10.0) + u * 4.6, NEAR, u, (2.4, 2.4, 8.0), "chickleg")
    for X, Z, R in ((-30.0, 6.0, 38.0), (42.0, -12.0, 36.0)):                            # the pads
        for r, n in ((0.32, 5), (0.76, 11)):
            for q in range(n):
                a = TAU * (q + 0.5) / n
                if n == 11 and q == 8:
                    continue
                u = RIGHT * math.cos(a) + NEAR * math.sin(a)
                f.plate(at(X, G, Z) + u * R * r, UP, u, (2 * R * r * math.tan(math.pi / n) * 1.0, 3.4, (0.46 if n == 11 else 0.36) * R), "pad")
    c = body(66.0, -14.0, 0.42, 4.0)
    for hip, toe in ((62.0, 54.0), (69.0, 74.0)):
        chain(f, ((hip, -19.0), (toe + 3.0, -34.0), (toe, G + 5.0)), 2.8, 2.6, "chick", 2.8, step=6.0, z=4.0)
        foot(toe, 4.0, 0.5, "chick")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "CountTheLegs": (count_the_legs, "A father jacana with his chicks tucked under his wing, their legs hanging out.", "Ten legs, one bird, and nobody else home. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
