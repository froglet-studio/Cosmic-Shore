#!/usr/bin/env python3
"""Four ways to lay: a ladybird's cluster on a leaf, a mosquito's raft, a shield bug's lidded barrels and a mantis's case of foam."""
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



def laid_with_care(seed=0):
    """Four ways insects lay their eggs, two over two: a ladybird's in a standing cluster of pointed ovals on a leaf
    with the ladybird beside them; a mosquito's in a raft on the water, the wrigglers hanging below; a shield bug's as
    neat rows of little lidded barrels; and a mantis's in a case of foam wrapped round a twig."""
    f = Figure()

    def egg(x, y, z, w, h, part, tilt=0.0):
        side = [(w * math.cos(a) * (1 - 0.22 * math.sin(a)), h * math.sin(a)) for a in [TAU * i / 8 for i in range(8)]]
        c, s = math.cos(tilt), math.sin(tilt)
        side = [(p * c - q * s, p * s + q * c) for p, q in side]
        for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
            f.plate(at(x + 0.5 * (x0 + x1), y + 0.5 * (y0 + y1), z), NEAR, at(x1 - x0, y1 - y0), (2.8, 5.0, 0.94 * math.hypot(x1 - x0, y1 - y0)), part)
        f.plate(at(x, y, z + 1.6), NEAR, at(-s, c), (w * 1.05, 4.0, h * 1.25), part)
    # ladybird
    ox, oy = -54.0, 24.0
    chain(f, ((ox - 44, oy - 2, 0), (ox, oy + 2, 0), (ox + 44, oy - 2, 0)), 7.0, 7.0, "leaf from its edge", 14.0, step=7.0)
    for i in range(5):
        egg(ox - 36 + 10.0 * i, oy + 17, 0, 4.4, 10.5, "pointed egg", 0.06 * (2 - i))
    for i in range(4):
        egg(ox - 31 + 10.0 * i, oy + 34, -7, 4.4, 9.5, "pointed egg", 0.05 * (1.5 - i))
    dome = [(15 * math.cos(a), 19 * math.sin(a)) for a in [math.pi * i / 9 for i in range(10)]]
    shape(f, dome, ox + 30, oy + 9, 1.0, "ladybird", 5.0, 3.2, holes=((-6, 9, 2.7), (5, 11, 2.7)))
    chain(f, ((ox + 45, oy + 14, 0), (ox + 50, oy + 14, 0)), 8.0, 7.0, "ladybird's head", 7.0, step=4.0)
    for x in (22, 30, 38):
        f.plate(at(ox + x, oy + 7, 3), NEAR, UP, (2.8, 3.0, 5.0), "ladybird's foot")
    # mosquito raft
    ox, oy = 48.0, 46.0
    for i in range(9):
        q = (i - 4) / 4.0
        egg(ox + 8.0 * (i - 4), oy + 18 + 5 * q * q, 0, 3.4, 10.0, "egg of the raft", -0.16 * q)
    for i in range(13):
        if i % 4 != 3:
            f.plate(at(ox - 42 + 7.0 * i, oy + 3), NEAR, RIGHT, (3.0, 9.0, 6.0), "skin of the water")
    for x, s in ((-24, 1), (2, -1), (27, 1)):
        chain(f, ((ox + x, oy - 1, 0), (ox + x + 5 * s, oy - 12, 0), (ox + x + 1 * s, oy - 23, 0), (ox + x + 7 * s, oy - 32, 0)), 3.4, 5.6, "wriggler", 4.0, step=4.8)
        f.plate(at(ox + x + 8 * s, oy - 37), NEAR, UP, (8.4, 6.0, 6.4), "wriggler's head")
    # barrels
    ox, oy = -54.0, -84.0
    for r in range(3):
        for c in range(5):
            x, y = ox - 34 + 17.0 * c + 4.0 * r, oy + 4 + 23.0 * r
            for s in (-1.0, 1.0):
                chain(f, ((x + s * 5.4, y - 8, -4 * r), (x + s * 6.8, y, -4 * r), (x + s * 5.4, y + 8, -4 * r)), 2.6, 2.6, "barrel egg", 5.0, step=6.0)
            for d in (-8.6, 0.0, 8.0):
                f.plate(at(x, y + d, 1 - 4 * r), NEAR, UP, (9.6, 5.0, 2.8 if d else 5.0), "barrel egg")
            f.plate(at(x + (4 if (r, c) in ((2, 1), (1, 3)) else 0), y + (15.5 if (r, c) in ((2, 1), (1, 3)) else 11.6), 1 - 4 * r), NEAR, UP + RIGHT * (0.8 if (r, c) in ((2, 1), (1, 3)) else 0.0), (12.0, 6.4, 2.4), "round lid")
    # mantis case
    ox, oy = 44.0, -56.0
    chain(f, ((ox - 14, oy - 48, -5), (ox - 6, oy, -5), (ox - 9, oy + 44, -5)), 5.6, 4.4, "twig", 6.0, step=6.4)
    for i in range(10):
        q = (i + 0.5) / 10 * 2 - 1
        w = 25 * (1 - 0.75 * abs(q) ** 2.4)
        y = oy + 31 * q
        m = max(2, round(2 * w / 6.4))
        for j in range(m):
            p = (j + 0.5) / m * 2 - 1
            f.plate(at(ox - 2 + w * p, y - 5 * abs(p), 10 * math.sqrt(max(0, 1 - p * p))), W.unit(NEAR + RIGHT * 0.8 * p), UP, (2 * w / m * 0.92, 4.0, 4.0), "case of foam")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LaidWithCare": (laid_with_care, "Four ways to lay: a ladybird's cluster on a leaf, a mosquito's raft, a shield bug's lidded barrels and a mantis's case of foam.", "Then most of them leave. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
