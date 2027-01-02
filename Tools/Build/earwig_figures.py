#!/usr/bin/env python3
"""An earwig mother in her nest, licking her eggs clean one by one."""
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


def turns_every_egg():
    """An earwig mother with her eggs, seen from above in a round hollow under the soil: a long flat brown body in bands with a pair of curved pincers at the tail end, short wing cases, six legs and two long beaded feelers, her head bent over a heap of round eggs, one of them lifted in her jaws; and a wall of clods all round the room, with a narrow way out."""
    f = Figure()
    k = 1.0
    u = W.unit(at(0.45, 1.0))                                             # she lies slanting, head up to the right
    s = W.unit(np.cross(u, NEAR))
    o = at(-34.0, -6.0)
    for l, w, t, part in ((52.0, 11.0, 4.6, "head"), (47.2, 14.0, 4.6, "head"), (42.4, 12.0, 4.4, "head"), (36.6, 17.0, 6.4, "earwig"), (19.0, 19.0, 0.0, "earwig")):
        if t:
            f.plate(o + u * l, NEAR, u, (w, 9.0, t), part)
    for g in (-1.0, 1.0):                                                 # short wing cases
        for m in range(3):
            f.plate(o + u * (30.0 - 5.0 * m) + s * (g * 5.4), NEAR, u, (10.6, 10.0, 4.9), "wing case")
    for m, w in enumerate((17.0, 19.0, 20.5, 21.0, 20.5, 19.0, 17.0, 14.0)):
        f.plate(o + u * (14.0 - 5.4 * m), NEAR, u, (1.15 * w, 9.0, 4.9), "earwig")
    for g in (-1.0, 1.0):                                                 # the pincers
        for m in range(7):
            q = m / 6.0
            b = 2.0 + 8.5 * math.sin(math.pi * (0.18 + 0.78 * q))
            f.plate(o + u * (-29.0 - 4.4 * m) + s * (g * b), NEAR, W.unit(-u + s * (g * 0.8 * math.cos(math.pi * (0.18 + 0.78 * q)))), (5.0 - 2.6 * q, 6.0, 4.6), "pincer")
        for l, q1, q2 in ((38.0, 0.7, 1.4), (31.0, -0.1, -0.5), (23.0, -0.7, -1.4)):
            e1, e2 = W.unit(s * g + u * q1), W.unit(s * g + u * q2)
            p0 = o + u * l + s * (g * 9.0)
            p1, p2 = p0 + e1 * 13.0, p0 + e1 * 13.0 + e2 * 13.0
            for a, b in ((p0, p1), (p1, p2)):
                for m in range(3):
                    f.plate(a + (b - a) * ((m + 0.5) / 3), NEAR, W.unit(b - a), (3.6, 4.0, 4.2), "leg")
        p, d = o + u * 54.0 + s * (g * 4.0), W.unit(u + s * (g * 0.9))
        for m in range(9):                                                # beaded feelers, bowed outward and back
            d = W.unit(d + s * (g * 0.10) - u * 0.09)
            p = p + d * 4.6
            f.plate(p, NEAR, d, (2.8, 3.0, 3.8), "feeler")
    # the eggs: a heap at her head
    def egg(x, y, z, r):
        for m, w in enumerate((0.62, 0.95, 1.0, 0.95, 0.62)):
            f.plate(at(x, y + r * 0.4 * (m - 2), z), NEAR, UP, (1.9 * r * w, 1.7 * r * w, 0.4 * r - 0.1), "egg")
    for x, y, z in ((22.0, 60.0, 2.0), (36.0, 54.0, 0.0), (49.0, 44.0, 2.0), (36.0, 68.0, 0.0), (50.0, 58.0, -2.0), (61.0, 32.0, 0.0), (44.0, 30.0, 0.0), (62.0, 46.0, -2.0), (30.0, 40.0, 4.0), (56.0, 18.0, 0.0)):
        egg(x, y, z, 7.0)
    # the room
    n = 34
    for m in range(n):
        a = TAU * (m + 0.5) / n
        if abs(a - 5.5) < 0.2:
            continue
        r = 86.0 + 4.0 * math.sin(3.1 * m)
        d = at(math.cos(a), math.sin(a))
        for q in range(2):
            f.plate(d * (r + 9.0 * q) + NEAR * (3.0 * math.sin(2.3 * m + q)), NEAR, W.unit(np.cross(d, NEAR)), (8.4, 20.0 + 5.0 * math.sin(1.7 * m), TAU * (r + 9.0 * q) / n - 1.0), "clod")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TurnsEveryEgg": (turns_every_egg, "An earwig mother in her nest, licking her eggs clean one by one.", "All winter she turns them, licks them, counts them. Nobody ever says so. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
