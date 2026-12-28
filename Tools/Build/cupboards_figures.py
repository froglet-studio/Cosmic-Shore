#!/usr/bin/env python3
"""A woodpecker's cupboards, and wolves in single file."""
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


def larder_door():
    """An acorn woodpecker's store: a broad dead trunk drilled all over with neat round holes in rows, most with an acorn plugged in point first, a few still empty, and the woodpecker clinging to its right side on a stiff tail."""
    f = Figure()
    X = -16.0
    holes = []
    for r in range(7):
        for c in range(4):
            holes.append((X - 30.0 + 20.0 * c + (10.0 if r % 2 else 0.0), -80.0 + 27.0 * r))
    empty = {9, 20}
    for i in range(15):                                                  # the trunk, upright strips broken round every hole
        x = X - 49.0 + 7.0 * i
        z = 16.0 * math.sqrt(max(0.0, 1.0 - ((x - X) / 56.0) ** 2))
        cuts = sorted(y for hx, y in holes if abs(hx - x) < 7.4)
        y0 = -112.0
        for y in cuts + [None]:
            y1 = 113.0 + 5.0 * math.sin(2.4 * i) if y is None else y - 7.6
            n = max(1, round((y1 - y0) / 30.0))
            for m in range(n):
                if y1 - y0 > 3.0:
                    f.plate(at(x, y0 + (y1 - y0) * (m + 0.5) / n, z), W.unit(NEAR + RIGHT * 0.012 * (x - X)), UP, (6.6, 6.0, (y1 - y0) / n * 0.97), "bark")
            if y is not None:
                y0 = y + 7.6
    for k, (x, y) in enumerate(holes):                                   # acorns, the blunt end outward
        if k in empty:
            continue
        z = 16.0 * math.sqrt(max(0.0, 1.0 - ((x - X) / 56.0) ** 2))
        f.plate(at(x, y, z + 4.0), NEAR, UP, (11.4, 13.0, 11.4), "acorn")
    for g, y in ((-1.0, 62.0), (1.0, 84.0)):                             # two broken limbs, so that it is a tree
        chain(f, ((X + 46.0 * g, y), (X + 66.0 * g, y + 14.0), (X + 78.0 * g, y + 34.0)), 17.0, 10.0, "limb", 13.0, step=9.0)
    B = X + 60.0                                                         # the bird, on the trunk's right side, head up, facing in
    for m, (dx, y, w) in enumerate(((18.0, -34.0, 11.0), (20.0, -27.0, 17.0), (21.0, -20.0, 21.0), (21.6, -13.0, 23.0), (21.6, -6.0, 23.0), (21.0, 1.0, 21.0), (20.0, 8.0, 18.0), (18.6, 15.0, 15.0))):
        f.plate(at(B + dx, y, 4.0), NEAR, UP, (w, 18.0, 6.7), "bird")
    for dx, b, u in ((32.0, 27.0, 45.0), (26.0, 22.0, 46.0), (20.0, 20.0, 45.0), (14.0, 21.0, 42.0), (8.4, 23.0, 38.0)):
        f.plate(at(B + dx, (b + u) / 2, 4.0), NEAR, UP, (5.7, 15.0, u - b), "bird")
    f.plate(at(B + 13.0, 34.0, 12.6), NEAR, UP, (5.0, 3.0, 5.0), "eye")
    chain(f, ((B + 6.0, 30.0), (B - 11.0, 30.0)), 5.6, 3.6, "bill", 4.6, z=4.0)
    for m in range(4):                                                   # the tail, a prop against the bark
        f.plate(at(B + 13.0 - 3.6 * m, -42.0 - 8.0 * m, 4.0), NEAR, W.unit(at(-0.42, -1.0)), (10.0 - 1.4 * m, 6.0, 8.4), "tail")
    for y in (-16.0, 0.0):
        chain(f, ((B + 11.0, y), (B - 3.0, y + 5.0)), 3.6, 3.0, "foot", 3.4, z=9.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def in_each_others_steps():
    """A pack of wolves travelling through deep snow, one behind another, seen side on from a little above: three wolves in single file climbing from left to right, each stepping in the last one's prints, the trail of holes running on behind them, and snow in the air."""
    f = Figure()
    def top(x):
        return -50.0 + 0.12 * x + 2.0 * math.sin(0.05 * x)
    for i in range(16):
        x = -92.0 + 12.2 * i
        f.plate(at(x, top(x) - 13.0, 0.0), NEAR, UP, (11.8, 60.0, 26.0), "snow")
    def wolf(x, k, step):
        y = top(x) + 18.0 * k
        z = 16.0
        for dx, b, u in ((-14.0, 0.0, 10.0), (-8.4, -2.0, 12.0), (-2.8, -2.0, 12.0), (2.8, -3.0, 13.0), (8.4, -4.0, 14.0)):
            f.plate(at(x + k * dx, y + k * (b + u) / 2, z), NEAR, UP, (k * 5.3, k * 10.0, k * (u - b)), "wolf")
        for dx, b, u in ((14.0, 6.0, 19.0), (19.4, 7.0, 20.0), (24.8, 7.4, 14.6), (29.8, 7.8, 12.6)):
            f.plate(at(x + k * dx, y + k * (b + u) / 2, z), NEAR, UP, (k * 5.0, k * 8.0, k * (u - b)), "wolf")
        f.plate(at(x + k * 18.0, y + k * 23.4, z), NEAR, UP, (k * 4.4, k * 3.0, k * 7.0), "ear")
        chain(f, ((x - k * 17.0, y + k * 7.0), (x - k * 27.0, y + k * 1.0), (x - k * 33.0, y - k * 6.0)), 5.4 * k, 3.6 * k, "tail", 4.4 * k, z=z)
        for dx, s, dz in ((9.0, step, 4.0), (6.0, -step, -4.0), (-10.0, -step, 4.0), (-13.0, step, -4.0)):
            chain(f, ((x + k * dx, y - k * 2.0), (x + k * (dx + 2.6 * s), y - k * 9.0), (x + k * (dx + 5.0 * s), y - k * 17.0)), 4.0 * k, 3.4 * k, "leg", 3.6 * k, step=5.6, z=z + dz * k)
    for x, k, s in ((-64.0, 0.9, 1.0), (-4.0, 0.94, -1.0), (57.0, 1.0, 1.0)):
        wolf(x, k, s)
    for x, y in ((-78.0, 14.0), (-48.0, 24.0), (-20.0, 14.0), (14.0, 28.0), (44.0, 18.0), (74.0, 36.0), (-68.0, 48.0), (-34.0, 54.0), (-2.0, 62.0), (30.0, 58.0), (60.0, 68.0), (92.0, 60.0)):   # snow in the air, six arms to a flake
        for a in (0.0, 1.0472, 2.0944):
            f.plate(at(x, y, 0.0), NEAR, at(math.sin(a + 0.3), math.cos(a + 0.3)), (2.2, 2.2, 11.0), "flake")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LarderDoor": (larder_door, "An acorn woodpecker at its store, a dead trunk drilled full of holes with an acorn in nearly each.", "Fifty thousand cupboards, one key. Each element is its own plant."),
    "InEachOthersSteps": (in_each_others_steps, "Wolves travelling in single file through deep snow.", "Only the first one is tired. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
