#!/usr/bin/env python3
"""A firefly on a grass stem with its lamp lit, and another drawing its signal through the air."""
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




def says_it_with_light(seed=0):
    """Fireflies: a big one side on, standing on a bent grass stem, a flat shield over its head, long wing cases, six
    short legs, two feelers, and the end of its body bare and shining, with rays all round it; a small one flying
    lower down leaves a dotted line of its flashes through the air, like a hook, over and over."""
    f = Figure()
    chain(f, ((-92, -104, 0), (-84, -50, 0), (-66, -14, 0), (-34, 4, 0), (10, 12, 0), (56, 10, 0), (96, -4, 0)), 7.0, 3.0, "grass stem", 4.0, step=6.4)
    chain(f, ((-90, -84, 0), (-98, -50, 0), (-104, -30, 0), (-106, -8, 0)), 5.4, 2.4, "grass", 3.0, step=6.0)
    # the beetle, standing on the stem, head to the right
    U = 20.0
    shield = ((30, 44), (34, 56), (46, 62), (60, 58), (68, 48), (62, 40), (46, 38))
    case = ((30, 42), (30, 56), (14, 62), (-8, 62), (-28, 54), (-42, 42), (-48, 34), (-30, 36), (-8, 38), (12, 40))
    shape(f, shield, 0.0, U, 1.0, "shield", 7.0, 3.8)
    shape(f, case, 0.0, U + 2.0, 1.0, "wing case", 8.0, 4.2)
    orb(f, 60.0, U + 34.0, 0.0, 6.4, "head")
    f.plate(at(62.0, U + 35.0, 8.0), NEAR, UP, (4.4, 4.0, 4.4), "eye")
    for s in (0.0, 1.0):
        chain(f, ((65, U + 36, 3), (78, U + 46 - 8 * s, 4), (92, U + 48 - 18 * s, 4)), 2.6, 1.6, "feeler", 2.4, step=3.8)
    shape(f, ((28, 40), (30, 30), (18, 22), (0, 19), (-14, 18), (-14, 38), (8, 38)), 0.0, U - 2.0, 1.0, "belly", 6.0, 3.8)
    shape(f, ((-20, 38), (-20, 17), (-34, 15), (-50, 17), (-60, 24), (-58, 32), (-46, 34)), 0.0, U - 2.0, 1.0, "lamp", 6.0, 6.0)
    for x, d in ((48, 8), (34, 2), (20, -5)):                             # legs, reaching up to the stem
        chain(f, ((x, U + 26, 9), (x + d, U + 18, 14), (x + 2.2 * d, U + 4, 14), (x + 2.6 * d + 5, U - 5, 10)), 3.6, 2.0, "leg", 3.0, step=4.6)
    c = at(-42.0, U + 24.0)
    for i in range(9):                                                    # the light it throws
        a = math.pi * (0.62 + 0.86 * i / 8.0)
        d = at(math.cos(a), math.sin(a))
        L = 24.0 if i % 2 else 34.0
        bar(f, c + d * 26.0, c + d * (26.0 + L), 5.0, 2.4, "light", 7.0)
    # the small one and the line of its flashes
    for k in range(3):
        for i in range(9):
            q = i / 8.0
            f.plate(at(-46.0 + 38.0 * k + 27.0 * q, -78.0 + 6.0 * k + 26.0 * q * q - 14.0 * math.sin(math.pi * q)), NEAR, UP, (4.8, 3.0, 4.8), "flash")
    X, Y = 78.0, -46.0
    chain(f, ((X - 10, Y - 4, 0), (X + 12, Y + 4, 0)), 7.6, 6.0, "small firefly", 6.0, step=4.4)
    for s in (-1.0, 1.0):
        chain(f, ((X + 4, Y + 2, 0), (X - 2 + 6 * s, Y + 22, 0)), 5.0, 3.6, "small wing", 2.0, step=4.4)
    f.plate(at(X - 14.0, Y - 6.0), NEAR, UP, (8.0, 7.0, 8.0), "small lamp")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SaysItWithLight": (says_it_with_light, "A firefly on a grass stem with its lamp lit, and another drawing its signal through the air.", "Same hook, same hour, until somebody down there answers. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
