#!/usr/bin/env python3
"""An anglerfish and the tiny male that has grown onto her."""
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


def never_lets_go():
    """A pair of deep-sea anglerfish, side on: the wife a great round lump of a fish with a huge gaping mouth full of long needles, a tiny eye, small fins, and a rod on her forehead with a glowing bulb at the end; and her husband, a slip of a fish a tenth of her size, hanging by his mouth from her belly, where he has grown fast."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.84 * p + RIGHT * 6.0, n, a, tuple(0.84 * v for v in s), part)
    B = ((-24, 26), (-10, 20), (14, 18), (38, 24), (58, 38), (76, 44), (96, 34), (92, 54), (98, 74), (78, 64), (62, 74), (44, 90), (20, 100), (-4, 100), (-26, 92), (-42, 80), (-52, 66), (-40, 64), (-22, 60), (-14, 52), (-18, 42), (-34, 34), (-48, 30), (-40, 24))
    shape(f, B, -14.0, -2.0, 1.0, "wife", 24.0, 5.2, holes=((-20.0, 77.0, 6.4),))
    for m in range(5):                                                   # needles, up and down
        f.plate(at(-60.0 + 8.6 * m, 54.0 - 0.8 * m, 5.0 * (m % 2)), NEAR, W.unit(at(0.12, -1.0)), (3.0, 3.6, 14.0 - 1.0 * m), "tooth")
        f.plate(at(-57.0 + 8.0 * m, 39.0 + 2.6 * m, -5.0 * (m % 2)), NEAR, W.unit(at(-0.1, 1.0)), (3.0, 3.6, 12.0 - 1.0 * m), "tooth")
    chain(f, ((-30.0, 94.0), (-38.0, 110.0), (-58.0, 114.0), (-74.0, 102.0)), 3.6, 2.8, "rod", 3.6, step=5.4)
    orb(f, -77.0, 95.0, 0.0, 6.4, "lure")
    for m in range(4):
        f.plate(at(26.0 + 5.4 * m, 52.0 - 3.0 * m, 14.0), NEAR, W.unit(at(1.0, 0.3 - 0.3 * m)), (4.4, 3.0, 17.0), "fin")
    # the husband, hanging by his mouth
    u = W.unit(at(0.42, -1.0)); s = W.unit(np.cross(u, NEAR))
    p = at(18.0, 12.0)
    for m, w in enumerate((5.0, 9.0, 11.6, 11.6, 9.4, 6.6, 4.4)):
        f.plate(p + u * (4.0 * m), NEAR, u, (w, 8.0, 3.7), "husband")
    for g in (-1.0, 1.0):
        v = W.unit(u + s * (0.75 * g))
        for m, w in enumerate((3.4, 5.0)):
            f.plate(p + u * 27.0 + v * (3.0 + 4.4 * m), NEAR, v, (w, 3.0, 4.2), "husband's tail")
        f.plate(p + u * 13.0 + s * (g * 8.6), NEAR, W.unit(s * g + u * 0.8), (4.0, 2.6, 6.6), "husband's fin")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NeverLetsGo": (never_lets_go, "An anglerfish and the tiny male that has grown onto her.", "He found her in the dark, once. He was not going to risk it twice. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
