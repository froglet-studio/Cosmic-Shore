#!/usr/bin/env python3
"""A frog with a passenger, and a beetle that drinks the fog."""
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


def drinks_the_fog():
    """How a desert beetle drinks: on the crest of a dune, a beetle standing on its head, its back end high in the air, long legs braced; long streaks of fog blowing in from the right, drops hanging on its back and running down to its mouth."""
    f = Figure()
    for i in range(12):
        x = -84.0 + 14.0 * i
        t = -46.0 + 16.0 * math.exp(-((x + 14.0) / 46.0) ** 2) - 0.12 * abs(x + 14.0)
        f.plate(at(x, (t - 92.0) / 2), NEAR, UP, (13.4, 46.0, t + 92.0), "sand")
    d = W.unit(at(-0.72, -0.70))                                         # toward its head
    e = W.unit(np.cross(d, NEAR))
    if e[1] < 0:
        e = -e
    B = at(-14.0, 22.0)
    def body(s, up, lo, w, part, along=6.6):
        f.plate(B + d * s + e * (up - lo) / 2, NEAR, d, (up + lo, w, along), part)
    for s, up, lo in ((-34.0, 7.0, 5.0), (-27.0, 14.0, 8.0), (-20.0, 18.0, 10.0), (-13.0, 20.6, 11.0), (-6.0, 21.4, 11.0), (1.0, 20.0, 11.0), (8.0, 16.4, 10.0)):
        body(s, up, lo, 1.2 * up + 8.0, "beetle")
    body(15.6, 12.0, 9.0, 20.0, "beetle", 7.0)
    body(22.6, 10.0, 8.0, 17.0, "beetle", 6.0)
    body(29.4, 8.0, 7.0, 15.0, "head", 6.4)
    f.plate(B + d * 29.0 + e * 1.6 + NEAR * 8.6, NEAR, d, (3.4, 2.4, 3.4), "eye")
    for z in (3.0, -3.0):
        chain(f, [tuple((B + d * a + e * b)[:2]) for a, b in ((31.0, 4.0), (40.0, 9.0), (46.0, 17.0))], 2.6, 2.0, "feeler", 2.4, step=5.0, z=z)
    for z in (13.0, -13.0):
        for (a, b), k, (x, y) in (((16.0, -7.0), (-56.0, -4.0), (-60.0, -37.0)), ((4.0, -9.0), (-26.0, -10.0), (-24.0, -30.0)), ((-10.0, -9.0), (20.0, 4.0), (22.0, -38.0))):
            p = B + d * a + e * b
            chain(f, (tuple(p[:2]), k, (x + (4.0 if z < 0 else 0.0), y)), 4.0, 2.8, "leg", 4.0, step=6.0, z=z)
    for s, h in ((-24.0, 16.0), (-11.0, 21.0), (2.0, 19.4), (15.0, 12.6), (27.0, 8.4)):    # drops on the back, running down to the mouth
        c = B + d * s + e * (h + 5.0)
        for m, w in enumerate((4.4, 8.0, 5.6)):
            f.plate(c + e * 3.4 * (1 - m), NEAR, e, (w, w, 3.2), "drop")
    for m, (y, x0, L) in enumerate(((96.0, 26.0, 66.0), (80.0, 44.0, 52.0), (64.0, 34.0, 60.0), (48.0, 52.0, 44.0), (32.0, 44.0, 50.0))):    # the fog, long soft streaks
        n = round(L / 9.0)
        for q in range(n):
            f.plate(at(x0 + 9.0 * q, y + 2.4 * math.sin(1.2 * q + 2.0 * m), 5.0 * math.sin(2.1 * m)), NEAR, RIGHT, (6.6 - 3.2 * abs(2.0 * q / (n - 1) - 1.0), 12.0, 8.6), "fog")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "DrinksTheFog": (drinks_the_fog, "A desert beetle standing on its head on a dune while fog turns to drops on its back.", "It never rains here, so it stands on its head. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
