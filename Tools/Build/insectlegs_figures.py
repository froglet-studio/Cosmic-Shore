#!/usr/bin/env python3
"""One insect leg made for four jobs: a grasshopper's to jump, a mantis's to grab, a mole cricket's to dig, a diving beetle's to swim."""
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




def one_leg_four_jobs(seed=0):
    """One insect leg made for four jobs, two above two: a grasshopper's, long and thick at the thigh, to jump; a praying
    mantis's, folded and spiked, to grab; a mole cricket's, a short broad spade with teeth, to dig; and a diving
    beetle's, flat with a fringe of hairs, to swim."""
    f = Figure()
    # grasshopper
    ox, oy = -58.0, 44.0
    shape(f, ((-42, -20), (-38, -8), (-14, 24), (0, 38), (5, 34), (-6, 10), (-28, -20)), ox, oy, 1.0, "thick thigh", 6.0, 3.5)
    bar(f, at(ox + 5, oy + 33), at(ox + 24, oy - 34), 4.0, 4.0, "long shin", 5.6)
    for t in (0.3, 0.45, 0.6, 0.75, 0.9):
        c = at(ox + 5 + 19 * t, oy + 33 - 67 * t)
        bar(f, c + at(3, 1), c + at(10, 5), 1.8, 2.0, "spine", 4.4)
    chain(f, ((ox + 24, oy - 37, 0), (ox + 34, oy - 40, 0), (ox + 46, oy - 38, 0)), 4.0, 3.0, "foot", 4.0, step=4.8)
    # mantis
    ox, oy = 58.0, 44.0
    bar(f, at(ox - 34, oy + 38), at(ox - 30, oy - 26), 6.0, 5.0, "upper arm", 5.6)
    shape(f, ((-32, -30), (-26, -36), (14, -20), (30, 2), (27, 10), (6, -4), (-28, -20)), ox, oy, 1.0, "spiked arm", 6.0, 3.3)
    shape(f, ((30, 4), (28, 14), (-4, 24), (-20, 20), (-2, 14), (22, 4)), ox, oy, 1.0, "folding blade", 5.0, 3.2)
    chain(f, ((ox - 20, oy + 19, 0), (ox - 27, oy + 12, 0)), 3.0, 2.2, "hook", 3.0, step=4.4)
    for x, y in ((-16, -17), (-6, -11), (4, -6), (14, -1)):
        bar(f, at(ox + x, oy + y), at(ox + x - 3, oy + y + 10), 2.2, 2.4, "spike", 4.4)
    # mole cricket
    ox, oy = -58.0, -62.0
    shape(f, ((-40, 26), (-20, 34), (0, 22), (-6, 6), (-30, 8)), ox, oy, 1.0, "short thick arm", 9.0, 3.5)
    shape(f, ((-4, 20), (14, 20), (26, 6), (24, -10), (8, -16), (-8, -8), (-10, 8)), ox, oy, 1.0, "spade", 8.0, 3.5)
    for d, L in ((0.25, 20), (-0.25, 23), (-0.78, 23), (-1.32, 20)):
        a = at(ox + 8 + 19 * math.cos(d), oy + 2 + 18 * math.sin(d))
        u = at(math.cos(d), math.sin(d))
        for t, w in ((0.25, 8.0), (0.6, 5.6), (0.95, 3.0)):
            f.plate(a + u * L * t, NEAR, u, (w, 6.0, 6.4), "digging tooth")
    # diving beetle
    ox, oy = 52.0, -62.0
    shape(f, ((-42, 24), (-34, 32), (-14, 22), (-8, 8), (-16, 4), (-36, 14)), ox, oy, 1.0, "thigh", 7.0, 3.3)
    chain(f, ((ox - 10, oy + 10, 0), (ox + 12, oy + 2, 0), (ox + 44, oy - 20, 0)), 8.0, 4.0, "flat oar", 4.0, step=5.4)
    for k in range(9):
        t = k / 8.0
        x, y = ox - 4 + 46 * t, oy + 8 - 24 * t - 2 * math.sin(math.pi * t)
        for s, d in ((1.0, 0.95), (-1.0, -2.15)):
            u = at(math.cos(d), math.sin(d))
            c = at(x, y) + u * 5
            bar(f, c, c + u * (18 - 7 * abs(t - 0.4)), 1.7, 1.8, "swimming hair", 5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneLegFourJobs": (one_leg_four_jobs, "One insect leg made for four jobs: a grasshopper's to jump, a mantis's to grab, a mole cricket's to dig, a diving beetle's to swim.", "Batteries not included. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
