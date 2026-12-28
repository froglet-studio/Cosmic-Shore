#!/usr/bin/env python3
"""Four caterpillars: a looper with its back up, a woolly bear, a hawkmoth's with a horn and a puss moth's with two whips."""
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



def four_on_their_way(seed=0):
    """Four caterpillars side on, each on its own twig, all walking right, two over two: a looper with its back arched
    high; a woolly bear covered in long hairs; a hawkmoth's, thick and smooth, with a horn on its tail; and a puss moth's
    with its head reared and two whips for a tail."""
    f = Figure()

    def ring(x, y, h, w, tilt=0.0, part="ring of the body"):
        """One ring: a rounded upright stack, wider than thick."""
        e = UP * math.cos(tilt) + RIGHT * -math.sin(tilt)
        m = max(2, round(h / 5.0))
        for j in range(m):
            q = (j + 0.5) / m * 2 - 1
            f.plate(at(x, y) + e * (0.5 * h * q), W.unit(NEAR + e * 0.7 * q), e, (w * (1 - 0.18 * q * q), 5.0 + 5 * (1 - q * q), h / m * 0.95), part)

    def twig(ox, y):
        chain(f, ((ox - 50, y - 1, 0), (ox, y + 1, 0), (ox + 50, y - 1, 0)), 5.0, 5.0, "twig", 6.0, step=7.0)

    def feet(xs, y, part="foot"):
        for x in xs:
            f.plate(at(x, y, 3), NEAR, UP, (3.4, 4.0, 7.0), part)
    # looper
    ox, oy = -56.0, 26.0
    twig(ox, oy)
    P = [(ox - 32, oy + 12), (ox - 27, oy + 24), (ox - 19, oy + 40), (ox - 6, oy + 52), (ox + 8, oy + 52), (ox + 18, oy + 40), (ox + 24, oy + 25), (ox + 31, oy + 13), (ox + 41, oy + 13)]
    chain(f, [(*p, 0) for p in P], 11.0, 11.0, "arched body", 11.0, step=6.4)
    shape(f, ((-6, -6), (-7, 3), (0, 8), (7, 4), (7, -5)), ox + 47, oy + 14, 1.0, "head", 5.0, 2.8)
    feet((ox - 38, ox - 30), oy + 6)
    feet((ox + 30, ox + 36, ox + 42), oy + 6)
    # woolly bear
    ox, oy = 56.0, 26.0
    twig(ox, oy)
    for i in range(8):
        x, y = ox - 34 + 9.4 * i, oy + 21 + 3 * math.sin(math.pi * i / 7.0)
        ring(x, y, 21 - (4 if i in (0, 7) else 0), 7.2)
        for k in range(7):
            a = math.pi * (0.06 + 0.147 * k)
            c = at(x, y + 2)
            d = W.unit(at(math.cos(a) * 0.55, math.sin(a) + 0.15, 0.3 * (1 if k % 2 else -1)))
            f.plate(c + d * 19.0, W.unit(NEAR - d * float(NEAR @ d)), d, (1.8, 2.0, 17.0 + 3 * (k % 2)), "long hair")
    shape(f, ((-5, -6), (-5, 5), (2, 8), (8, 3), (7, -6)), ox + 43, oy + 18, 1.0, "head", 5.0, 2.8)
    feet([ox - 30 + 11 * i for i in range(7)], oy + 7)
    # hawkmoth's
    ox, oy = -56.0, -96.0
    twig(ox, oy)
    for i in range(8):
        x = ox - 34 + 9.6 * i
        ring(x, oy + 22 + 0.6 * i, 26 - 0.06 * (i - 3) ** 4 * 0.4 - (3 if i == 7 else 0), 8.4, -0.12)
    chain(f, ((ox - 36, oy + 34, 0), (ox - 43, oy + 44, 0), (ox - 53, oy + 52, 0)), 5.4, 2.4, "horn on its tail", 4.6, step=5.0)
    shape(f, ((-5, -8), (-6, 5), (1, 9), (8, 4), (8, -6)), ox + 43, oy + 23, 1.0, "head", 6.0, 2.9)
    feet([ox - 30 + 11 * i for i in range(7)], oy + 7)
    # puss moth's
    ox, oy = 56.0, -96.0
    twig(ox, oy)
    for i, (x, y, h, t) in enumerate(((-30, 15, 13, 0.3), (-21, 19, 20, 0.15), (-12, 23, 26, 0.0), (-3, 25, 30, 0.0), (6, 27, 32, -0.1), (15, 29, 32, -0.25), (24, 33, 32, -0.4))):
        ring(ox + x, oy + y, h, 8.2, t)
    disc = [(13 * math.cos(TAU * i / 12), 13 * math.sin(TAU * i / 12)) for i in range(12)]
    shape(f, disc, ox + 38, oy + 42, 1.0, "round face", 1.0, 3.0, holes=((-3, 4, 2.6), (6, 4, 2.6)))
    for z, d in ((5, 0), (-5, 24)):
        chain(f, ((ox - 35, oy + 17, z), (ox - 44 + 0.4 * d, oy + 30, z), (ox - 48 + d, oy + 46, z), (ox - 44 + 1.5 * d, oy + 60, z)), 3.6, 2.0, "whip of a tail", 3.2, step=5.2)
    feet([ox - 18 + 11 * i for i in range(5)], oy + 7)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourOnTheirWay": (four_on_their_way, "Four caterpillars: a looper with its back up, a woolly bear, a hawkmoth's with a horn and a puss moth's with two whips.", "None of them has seen the wings yet. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
