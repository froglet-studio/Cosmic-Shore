#!/usr/bin/env python3
"""Four caddis fly houses: of sand, of twigs, of leaves and of snail shells."""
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


def whatever_is_lying_about(seed=0):
    """Four caddis fly houses, two above two, each a tube with the grub's dark head and six legs out at the left end: one
    of sand grains, one of twigs laid crossways like a log cabin, one of squares cut from leaves, one of little snail shells."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.9 * p + RIGHT * 8.0 + UP * 0.0, n, a, tuple(0.9 * v for v in s), part)
    rng = np.random.default_rng(4)
    def tube(cx, cy, tilt):
        c, s = math.cos(tilt), math.sin(tilt)
        d, u = at(c, s), at(-s, c)
        def p(x, y, z=0.0):
            return at(cx, cy, z) + d * x + u * y
        # the grub: head, shoulders, legs
        for x, w in ((-38.0, 9.0), (-33.6, 11.4)):
            for a in range(8):
                o = u * math.cos(TAU * a / 8) + NEAR * math.sin(TAU * a / 8)
                f.plate(at(cx, cy) + d * x + o * (w / 2), o, d, (0.42 * w, 2.4, 4.2), "grub head")
        f.plate(p(-42.0, -0.5), NEAR, u, (4.0, 7.0, 7.0), "grub head")
        for x in (-29.0, -25.0):
            f.plate(p(x, 0.0), NEAR, u, (3.4, 10.0, 11.0), "grub")
        for i, x in enumerate((-33.0, -29.5, -26.0)):
            for z in (6.0, -6.0):
                a, b, e = p(x, -4.0, z), p(x - 5.0 + 2.0 * i, -13.0, 1.7 * z), p(x - 12.0 + 3.0 * i, -19.0, 1.7 * z)
                for q, r in ((a, b), (b, e)):
                    v = W.unit(r - q)
                    f.plate(0.5 * (q + r), W.unit(NEAR - v * float(NEAR @ v)), v, (2.6, 2.6, float(np.linalg.norm(r - q)) * 0.95), "leg")
        return p, d, u
    # sand: a slightly bent horn of small grains
    p, d, u = tube(-48.0, 46.0, 0.06)
    for i in range(13):
        x, r = -20.0 + 4.7 * i, 12.6 - 0.42 * i
        n = round(TAU * r / 5.2)
        for k in range(n):
            a = TAU * (k + 0.5 * (i % 2)) / n
            o = u * math.cos(a) + NEAR * math.sin(a)
            w = rng.uniform(3.4, 5.0)
            f.plate(p(x, -0.0016 * (x + 20) ** 2) + o * (r + rng.uniform(-0.4, 0.8)), o, W.unit(d + u * rng.uniform(-0.5, 0.5) - o * float(o @ u) * 0.0), (w, 3.6, w), "sand grain")
    # twigs: laid across, corner over corner
    p, d, u = tube(48.0, 46.0, -0.05)
    for i in range(12):
        x = -19.0 + 5.4 * i
        for k in range(4):
            a = TAU * k / 4 + 0.39 * i
            o = u * math.cos(a) + NEAR * math.sin(a)
            t = W.unit(np.cross(o, d))
            f.plate(p(x, 0.0) + o * 11.0 + t * rng.uniform(-3.0, 3.0), o, t, (4.4, 4.4, 26.0 + rng.uniform(-3.0, 5.0)), "twig")
    # leaves: three-sided, big squares laid like tiles
    p, d, u = tube(-48.0, -46.0, -0.05)
    for i in range(5):
        x, r = -14.0 + 12.6 * i, 13.0 - 1.1 * i
        for k in range(3):
            a = math.pi / 2 + TAU * k / 3 + 0.35
            o = u * math.cos(a) + NEAR * math.sin(a)
            t = W.unit(np.cross(o, d))
            for g in (-1.0, 1.0):
                f.plate(p(x + (3.0 if g > 0 else 0.0), 0.0) + o * (0.62 * r + 1.2 * (i % 2)) + t * (g * 0.62 * r), W.unit(o + d * 0.12), d, (1.16 * r, 2.2, 13.6), "leaf piece")
    # shells: small spirals stuck on all round
    p, d, u = tube(48.0, -46.0, 0.05)
    for i, (x, y) in enumerate(((-11.0, 6.0), (6.0, -7.0), (22.0, 6.5), (39.0, -4.0), (-10.0, -13.0), (40.0, 14.0), (6.0, 13.0), (23.0, -14.0))):
        big = 0.92 if i < 4 else 0.62
        for z in (1.0, -1.0):
            c, o = p(x, y, z * (13.0 if i < 4 else 8.0)), NEAR * z
            for m in range(15):                                           # a coil, higher at its middle
                b = 0.62 * m + i
                r = big * (1.0 + 0.74 * m)
                e = d * math.cos(b) + u * math.sin(b)
                f.plate(c + e * r + o * (0.34 * big * (14 - m)), W.unit(o + e * 0.4), W.unit(np.cross(e, o)), (big * (2.2 + 0.24 * m), 3.6, big * (1.2 + 0.44 * m)), "snail shell")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WhateverIsLyingAbout": (whatever_is_lying_about, "Four caddis fly houses: of sand, of twigs, of leaves and of snail shells.", "Each of them spins the same silk and picks up what the stream has left it. Some of the snails were still in. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
