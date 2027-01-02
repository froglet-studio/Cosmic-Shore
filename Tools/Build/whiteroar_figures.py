#!/usr/bin/env python3
"""An avalanche."""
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


def slowly_then_at_once():
    """An avalanche coming down a mountain: a three-pointed peak cut like a slab, thick snow still lying on its top as far as a sharp broken step, below the step bare rock and blocks of snow sliding, and at the foot a great billowing cloud made of round puffs."""
    f = Figure()
    peak = ((-104, -88), (-98, -48), (-89, -6), (-82, 26), (-70, 24), (-52, 62), (-44, 78), (-34, 64), (-14, 34), (8, 12), (30, -14), (52, -38), (78, -60), (100, -72), (94, -88))
    shape(f, peak, 0.0, 0.0, 1.0, "rock", 7.0, 8.6, (), 1.0)
    def along(P, w, thick, part, step, side):
        for (x0, y0), (x1, y1) in zip(P, P[1:]):
            a, b = at(x0, y0), at(x1, y1)
            l = float(np.linalg.norm(b - a)); d = (b - a) / l; n = np.cross(NEAR, d)
            n = n if n[1] > 0 else -n
            k = max(1, int(l / step))
            for i in range(k):
                f.plate(a + (b - a) * ((i + 0.5) / k) + n * side, n, d, (w, thick, l / k * 0.95), part)
    along(((-82, 26), (-70, 24), (-52, 62), (-44, 78), (-34, 64), (-16, 37)), 28.0, 11.0, "snow", 8.4, 8.0)
    f.plate(at(-44.0, 88.0), UP, RIGHT, (24.0, 9.0, 13.0), "snow")
    for i, (x, y, a) in enumerate(((-2.0, 34.0, 0.3), (13.0, 22.0, 0.9), (4.0, 48.0, 1.2), (24.0, 14.0, 0.2))):     # slabs on the move
        f.plate(at(x, y, 6.0 * (-1) ** i), W.unit(at(math.sin(a), math.cos(a), 0.2)), W.unit(np.cross(at(math.sin(a), math.cos(a), 0.2), NEAR)), (15.0, 7.0, 10.0), "slab")
    for cx, cy, r in ((36.0, 6.0, 13.0), (55.0, -8.0, 18.0), (76.0, -30.0, 21.0), (50.0, 22.0, 9.0), (80.0, 2.0, 11.0), (95.0, -52.0, 12.0)):   # the cloud: puffs
        for i in range(int(6 + 0.62 * r * r / 6.0)):
            k = int(6 + 0.62 * r * r / 6.0)
            z = 1.0 - (2.0 * i + 1.0) / k
            q = 2.39996 * i
            o = at(math.sqrt(1 - z * z) * math.cos(q), z, math.sqrt(1 - z * z) * math.sin(q))
            e = np.cross(o, NEAR + UP * 0.3); e = W.unit(e)
            f.plate(at(cx, cy, 6.0) + o * r, o, e, (7.4, 3.4, 7.4), "cloud")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SlowlyThenAtOnce": (slowly_then_at_once, "An avalanche: the snow broken off in a step below the peak, and a billowing cloud of it going down.", "All winter to gather, a minute to go. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
