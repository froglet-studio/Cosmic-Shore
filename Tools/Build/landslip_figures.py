#!/usr/bin/env python3
"""A landslide in two pictures: a wet hillside with its trees upright, and the same hill with a bite out and its trees leaning."""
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



def the_hill_sits_down(seed=0):
    """How a landslide happens, in two pictures one over the other: above, a steep hillside with fir trees standing
    on it and rain falling hard; below, the same hill with a curved bite out of its top, the slice that was there slid down with
    its trees leaning over backwards, and a tongue of loose blocks spread at its foot."""
    f = Figure()
    rnd = np.random.default_rng(5)

    def fir(x, y, tilt, k=1.0):
        c, s = math.cos(tilt), math.sin(tilt)
        t = lambda a, b: (x + k * (a * c - b * s), y + k * (a * s + b * c))
        chain(f, [(*t(0, 0), 0), (*t(0, 8), 0)], 4.0, 4.0, "trunk", 4.0, step=4.4)
        side = [t(*p) for p in ((-10, 7), (-4, 16), (-7, 16), (0, 32), (7, 16), (4, 16), (10, 7))]
        shape(f, side, 0, 0, 1.0, "fir tree", 1.0, 3.2)
    # above: whole slope
    oy = 22.0
    shape(f, ((-100, 0), (-100, 52), (-66, 52), (30, 0)), 0, oy, 1.0, "hillside", 7.0, 5.0)
    shape(f, ((34, 0), (30, 6), (100, 6), (100, 0)), 0, oy, 1.0, "flat ground", 7.0, 2.6)
    for x in (-84, -46, -8):
        fir(x, oy + (54 if x < -66 else 52 - 52 * (x + 66) / 96.0 + 2), 0.0, 1.25)
    for i in range(20):
        x, y = -88 + 9.6 * i, oy + 118 - 9 * (i % 3) - 0.12 * (x_ := -88 + 9.6 * i) - (16 if x_ > 10 else 0)
        bar(f, at(x, y), at(x - 5, y - 13), 2.8, 3.0, "rain", 6.6)
    # below: the bite, the slid slice, the tongue
    oy = -96.0
    shape(f, ((-100, 0), (-100, 66), (-80, 66), (-76, 46), (-66, 28), (-50, 14), (-30, 5), (-14, 0)), 0, oy, 1.0, "hill with a bite out of it", 7.0, 4.6)
    shape(f, ((-66, 40), (-34, 46), (-2, 22), (14, 4), (-8, 6), (-28, 11), (-46, 20), (-58, 30)), 2, oy + 2, 1.0, "slice that slid", 7.0, 4.2)
    fir(-50, oy + 48, 0.5, 1.2)
    fir(-8, oy + 36, 0.8, 1.2)
    for i in range(46):
        q = rnd.random() ** 0.8
        x = 18 + 80 * q
        top = 25 * (1 - q) + 5
        a = rnd.uniform(-0.7, 0.7)
        f.plate(at(x, oy + rnd.uniform(1, top), rnd.uniform(-8, 8)), NEAR, UP * math.cos(a) + RIGHT * math.sin(a), (7.4, 6.4, 6.4), "loose block")
    arrow(f, (24, oy + 62, 0), (60, oy + 38, 0), 5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TheHillSitsDown": (the_hill_sits_down, "A landslide in two pictures: a wet hillside with its trees upright, and the same hill with a bite out and its trees leaning.", "It had been standing all day. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
