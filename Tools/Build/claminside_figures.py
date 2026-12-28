#!/usr/bin/env python3
"""What is inside a clam in the sand: the shell in outline, two breathing pipes up to the water, a foot, gills, heart and gut."""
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




def a_house_with_a_snorkel(seed=0):
    """What is inside a clam in the sand: a shell side on, drawn as an edge with its beak at the top left, two breathing
    pipes stretched up out of it side by side to the open water, a tongue of a foot pushed down into the sand; inside, a
    gill like a comb, a small heart over it, a stomach with a looped gut, and the two muscles that shut the door."""
    f = Figure()
    edge = [(58 * math.cos(t) * (1.0 + 0.08 * math.cos(t)), 42 * math.sin(t) - 8) for t in [math.pi * 0.36 + TAU * 0.93 * i / 30 for i in range(31)]]
    rim(f, edge, "shell", 6.0, 11.0, closed=False)
    chain(f, ((-20, 36, 2), (-30, 42, 2), (-38, 38, 2)), 8.0, 5.0, "beak of the shell", 9.0, step=4.8)
    # the pipes
    for x0, dx, top in ((29.0, 10.0, 104.0), (47.0, 16.0, 100.0)):
        for s0 in (-1.0, 1.0):
            chain(f, ((x0 + s0 * 7, 22, 0), (x0 + dx * 0.4 + s0 * 6.4, 60, 0), (x0 + dx + s0 * 6.4, top, 0)), 3.4, 3.4, "pipe", 7.0, step=5.6)
        for k in (-1.0, 0.0, 1.0):
            bar(f, at(x0 + dx + 5 * k, top + 3), at(x0 + dx + 9 * k, top + 11), 1.8, 2.4, "fringe", 4.6)
    # the sand
    for x in range(-88, 92, 8):
        if 26 < x < 76:
            continue
        f.plate(at(x, 72 + 1.4 * math.sin(0.4 * x)), NEAR, RIGHT, (4.4, 12.0, 7.2), "sand")
    # the foot
    rim(f, ((-34, -46), (-46, -72), (-48, -92), (-38, -98), (-20, -84), (0, -56)), "foot", 4.4, 8.0, closed=False)
    # inside
    for i in range(10):
        x = -20 + 6.4 * i
        bar(f, at(x, -9, 2), at(x + 4, -42 + 0.05 * (x - 8) ** 2 * 0.25, 2), 2.6, 4.0, "gill", 5.6)
    chain(f, ((-26, -6, 2), (42, -6, 2)), 3.4, 3.4, "gill", 4.0, step=6.0)
    for x, y in ((-46, 0), (50, 4)):
        rim(f, [(x + 5.0 * math.cos(TAU * i / 9), y + 10.0 * math.sin(TAU * i / 9)) for i in range(9)], "muscle that shuts the shell", 3.0, 7.0, step=5.0)
    shape(f, [(11 * math.cos(TAU * i / 10), 8 * math.sin(TAU * i / 10)) for i in range(10)], -18.0, 9.0, 1.25, "stomach", 4.0, 3.4)
    chain(f, ((-4, 8, 2), (6, 3, 2), (18, 6, 2), (26, 12, 2), (36, 15, 2)), 3.0, 3.0, "gut", 4.0, step=4.6)
    orb(f, 12, 17, 0.0, 5.0, "heart")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HouseWithASnorkel": (a_house_with_a_snorkel, "What is inside a clam in the sand: the shell in outline, two breathing pipes up to the water, a foot, gills, heart and gut.", "Water comes down one pipe and goes up the other. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
