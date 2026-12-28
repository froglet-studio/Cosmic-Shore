#!/usr/bin/env python3
"""Rain, snow, sleet and hail side by side, each falling out of its own cloud."""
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



def depends_on_the_trip(seed=0):
    """Rain, snow, sleet and hail, four clouds side by side with what falls out of each: long drops; six-armed flakes;
    drops above that turn to small solid beads halfway down; and big lumps of ice, cut to show their rings, bouncing off
    the ground."""
    f = Figure()

    def cloud(ox, oy, deep=0):
        side = [(-22, 0), (-25, 8), (-18, 15), (-11, 17), (-4, 25), (7, 24), (12, 17), (20, 15), (25, 7), (22, 0)]
        side = [(x, y * (1.0 + 0.5 * deep)) for x, y in side]
        shape(f, side, ox, oy, 0.98, "cloud", 7.0, 3.8)

    def flake(x, y, r, a0):
        for i in range(3):
            a = a0 + math.pi * i / 3
            bar(f, at(x - r * math.cos(a), y - r * math.sin(a), i), at(x + r * math.cos(a), y + r * math.sin(a), i), 2.6, 2.6, "arm of a flake", 6.0)
            for s in (-1.0, 1.0):
                px, py = x + s * r * 0.62 * math.cos(a), y + s * r * 0.62 * math.sin(a)
                for d in (-1.0, 1.0):
                    b = a + (0 if s > 0 else math.pi) + d * 0.9
                    bar(f, at(px, py, i), at(px + 0.4 * r * math.cos(b), py + 0.4 * r * math.sin(b), i), 2.0, 2.4, "side arm of a flake", 6.0)

    def drop(x, y, k=1.0):
        for dy, w, h in ((8.4, 1.8, 3.4), (5.2, 3.2, 3.0), (2.2, 4.8, 3.0), (-0.9, 6.2, 3.1), (-3.8, 4.4, 2.6)):
            f.plate(at(x, y + k * dy), NEAR, UP, (k * w, 1.4 + k * 0.8 * w, k * h), "raindrop")
    for i in range(4):
        ox = -78.0 + 52.0 * i
        cloud(ox, 66, 1 if i == 3 else 0)
    # rain
    for x, y in ((-93, 44), (-77, 50), (-63, 40), (-86, 18), (-70, 10), (-94, -10), (-78, -18), (-62, -14), (-87, -46), (-70, -42)):
        drop(x, y)
    # snow
    for x, y, r, a in ((-39, 42, 11, 0.2), (-14, 32, 10, 0.5), (-34, 6, 10, 0.0), (-14, -22, 11, 0.3), (-39, -34, 10, 0.6)):
        flake(x, y, r, a)
    # sleet
    for x, y in ((12, 48), (27, 42), (39, 50), (18, 24), (34, 20)):
        drop(x, y)
    for x, y in ((12, -4), (28, -8), (40, 0), (16, -28), (33, -32), (22, -50), (41, -52), (8, -54)):
        f.plate(at(x, y), NEAR, UP + RIGHT, (6.4, 6.4, 6.4), "frozen bead")
    # hail
    for x, y, r in ((68, 44, 9), (90, 24, 11), (66, -2, 11), (88, -28, 12)):
        for q in (1.0, 0.52):
            n = max(6, round(TAU * r * q / 5.4))
            for i in range(n):
                a = TAU * i / n
                f.plate(at(x + r * q * math.cos(a), y + r * q * math.sin(a)), NEAR, at(-math.sin(a), math.cos(a)), (3.2, 5.0, TAU * r * q / n * 0.9), "ring of a hailstone")
    chain(f, ((64, -58, 0), (69, -45, 0), (76, -40, 0), (83, -46, 0), (86, -56, 0)), 2.0, 2.0, "bounce", 2.0, step=6.0)
    f.plate(at(60, -58), NEAR, UP + RIGHT * 0.4, (9.0, 8.0, 9.0), "hailstone")
    chain(f, ((-104, -68, 0), (0, -66, 0), (104, -68, 0)), 6.0, 6.0, "ground", 12.0, step=8.0)
    for i in range(9):
        f.plate(at(-46 + 5.6 * i, -61, 0), NEAR, RIGHT, (4.0 + 1.6 * math.sin(math.pi * i / 8), 9.0, 5.2), "snow lying")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "DependsOnTheTrip": (depends_on_the_trip, "Rain, snow, sleet and hail side by side, each falling out of its own cloud.", "All of it set out as water. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
