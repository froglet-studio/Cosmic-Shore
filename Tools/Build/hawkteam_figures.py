#!/usr/bin/env python3
"""Hawks that hunt together."""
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


def hunts_in_company():
    """Harris's hawks hunting as a team: seen from below, four hawks on broad fingered wings, each with a big hooked head and a tail with two bands, close a ring about the crystal; one has let its long legs and claws down and is dropping on a rabbit that sits on the ground beneath with its ears up."""
    f = Figure()
    def soarer(ox, oy, turn, k, hawk):
        c, s_ = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        def q(x, y, z=0.0):
            return at(ox + k * (c * x - s_ * y), oy + k * (s_ * x + c * y), k * z)
        def d(x, y):
            return W.unit(at(c * x - s_ * y, s_ * x + c * y))
        def tile(x, y, z, u, w, t, L, part):
            f.plate(q(x, y, z), NEAR, d(*u), (k * w, k * t, k * L), part)
        for m, w in enumerate((10.0, 14.0, 16.0, 15.0, 12.0, 10.0)):     # body, breast to vent
            tile(0.0, 12.0 - 6.2 * m, 0.0, (0.0, 1.0), w, 0.8 * w, 5.9, "body")
        for g in (-1.0, 1.0):
            for m, (h, y) in enumerate(((21.0, 5.0), (23.0, 5.5), (24.0, 6.5), (23.0, 8.0), (21.0, 10.0), (18.0, 12.5))):
                tile(g * (11.0 + 6.4 * m), y, 0.8 * m, (0.0, 1.0), 6.0, 5.0, h, "wing")
            for m in range(4):                                           # the fingers
                a = math.radians(54.0 - 24.0 * m)
                for j in range(2):
                    r = 6.0 + 8.0 * j
                    tile(g * (46.0 + r * math.cos(a)), 13.0 - 1.6 * m + r * math.sin(a), 5.0, (g * math.cos(a), math.sin(a)), 4.6 - j, 3.0, 7.6, "finger")
        if True:
            for m, w in enumerate((16.0, 19.0, 17.0, 11.0)):
                tile(0.0, 19.0 + 5.2 * m, 0.0, (0.0, 1.0), w, 13.0, 5.0, "hawk")
            for m, w in enumerate((6.0, 4.0)):
                tile(0.0, 39.0 + 5.0 * m, -2.0 * m, (0.0, 1.0), w, 6.0, 4.8, "bill")
            for m, w in enumerate((16.0, 0.0, 21.0, 0.0, 26.0)):         # a banded tail: strips with gaps
                if w:
                    tile(0.0, -27.0 - 5.6 * m, 0.0, (0.0, 1.0), w, 5.0, 6.0, "band")
            f.plate(q(0.0, -40.0, -3.0), NEAR, d(0.0, 1.0), (k * 7.0, k * 3.0, k * 27.0), "shaft")
        if hawk:                                                         # feet thrown forward, either side of the head
            for g in (-1.0, 1.0):
                for m in range(3):
                    tile(g * (11.0 + 1.4 * m), 21.0 + 6.0 * m, 9.0, (0.2 * g, 1.0), 4.4, 4.4, 5.6, "leg")
                for a in (-0.8, 0.0, 0.8):
                    tile(g * 15.0 + 5.0 * a, 40.0, 9.0, (a, 1.0), 3.0, 3.0, 7.0, "claw")
    soarer(-44.0, 84.0, 24.0, 0.66, False)
    soarer(48.0, 90.0, -48.0, 0.66, False)
    soarer(-54.0, 12.0, 66.0, 0.66, False)
    soarer(50.0, -4.0, -212.0, 0.8, True)
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(p + UP * 12.0 + RIGHT * 4.0, n, a, s, part)
    for m in range(17):                                                  # the ground, and the rabbit
        f.plate(at(-88.0 + 11.0 * m, -106.0 + 2.0 * math.sin(0.9 * m)), NEAR, RIGHT, (11.0, 26.0, 10.4), "ground")
    for m, w in enumerate((11.0, 19.0, 25.0, 28.0, 28.0, 25.0, 19.0, 15.0)):
        f.plate(at(-52.0 + 5.4 * m, -99.0 + 0.5 * w), NEAR, RIGHT, (w, 0.7 * w, 5.2), "rabbit")
    for m, w in enumerate((15.0, 18.0, 16.0, 9.0)):
        f.plate(at(-9.0 + 5.2 * m, -74.0 - 0.8 * m), NEAR, RIGHT, (w, 13.0, 5.0), "rabbit")
    for x in (-11.0, -3.0):
        for m in range(3):
            f.plate(at(x - 2.0 * m, -61.0 + 6.4 * m), NEAR, W.unit(at(-0.3, 1.0)), (5.4, 4.0, 6.2), "ear")
    f.plate(at(-1.0, -72.0, 9.0), NEAR, UP, (4.6, 4.6, 4.6), "eye")
    f.plate(at(-56.0, -86.0, 0.0), NEAR, UP, (8.0, 8.0, 8.0), "scut")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HuntsInCompany": (hunts_in_company, "Four Harris's hawks closing in on a rabbit together.", "Most hawks dine alone. These ones bring the family and somebody has to flush. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
