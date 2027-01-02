#!/usr/bin/env python3
"""Two water fleas, one plain and one that has grown a helmet and a long spine because hunters are about."""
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


def grows_it_when_needed(seed=0):
    """What a water flea does about danger, two of them side by side: the left with a round head, one great eye, two
    branched arms, a clear oval shell with a gut and a few eggs in it and a short tail spine; the right the same
    animal grown up where hunters are, its head drawn up into a tall pointed helmet and its tail spine long; between
    their feet the hunter, a midge grub with hooked jaws."""
    f = Figure()
    def flea(cx, cy, helmet, spine):
        n = 40
        P = []
        for i in range(n):
            a = TAU * i / n
            P.append((cx + 27.0 * math.cos(a) * (1.0 - 0.12 * math.sin(a)), cy - 16.0 + 35.0 * math.sin(a)))
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]
            f.plate(at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), NEAR, W.unit(at(b[0] - a[0], b[1] - a[1])), (3.6, 7.0, math.hypot(b[0] - a[0], b[1] - a[1]) * 0.93), "shell")
        head = ((-20, 14), (-24, 24), (-23, 34), (-33, 30), (-24, 42), (-14, 50), (-2, 52 + helmet), (8, 48), (17, 36), (20, 22), (18, 12), (0, 17))
        shape(f, head, cx, cy, 1.0, "head", 5.0, 3.6, holes=((-10, 34, 6.0),))
        f.plate(at(cx - 10.0, cy + 34.0, 5.0), NEAR, UP, (6.0, 6.0, 6.0), "eye")
        for g in (-1.0, 1.0):                                             # the swimming arms
            r = (cx + 4.0 + 8.0 * g, cy + 22.0)
            e = (cx + 4.0 + 28.0 * g, cy + 42.0)
            bar(f, at(*r, 8.0), at(*e, 8.0), 5.0, 5.0, "arm", 5.0)
            for d in ((12.0 * g, 14.0), (19.0 * g, 2.0)):
                t = (e[0] + d[0], e[1] + d[1])
                bar(f, at(*e, 8.0), at(*t, 8.0), 3.6, 3.6, "arm", 5.0)
                for k in (-0.5, 0.0, 0.5):
                    v = at(d[0], d[1]) / math.hypot(*d) + k * at(-d[1], d[0]) / math.hypot(*d)
                    f.plate(at(*t, 8.0) + W.unit(v) * 6.0, NEAR, W.unit(v), (1.8, 2.0, 11.0), "bristle")
        chain(f, ((cx - 8, cy + 14, 0), (cx - 12, cy - 2, 0), (cx - 13, cy - 20, 0), (cx - 6, cy - 36, 0), (cx + 4, cy - 42, 0)), 5.0, 4.0, "gut", 4.0, step=4.4)
        for x, y in ((9.0, 4.0), (14.0, -7.0), (8.0, -15.0), (15.0, -20.0)):
            orb(f, cx + x, cy + y, 0.0, 4.4, "egg", 2.2)
        for k in range(4):
            chain(f, ((cx - 14, cy + 6 - 9 * k, 5), (cx - 22, cy + 2 - 9 * k, 5)), 2.8, 2.2, "leg", 2.4, step=4.4)
        chain(f, ((cx + 6, cy - 50, 0), (cx + 8, cy - 50 - spine, 0)), 4.4, 2.2, "tail spine", 3.0, step=5.0)
    flea(-46.0, 18.0, 0.0, 12.0)
    flea(46.0, 6.0, 46.0, 44.0)
    for i in range(12):                                                   # the grub
        q = (i + 0.5) / 12
        f.plate(at(-72.0 + 76.0 * q, -78.0 + 5.0 * math.sin(3.0 * q)), NEAR, W.unit(at(1.0, 0.18 * math.cos(3.0 * q))), (12.0 - 5.0 * q, 9.0 - 3.0 * q, 5.4), "grub")
    for i, w in enumerate((8.0, 11.0, 9.0)):
        f.plate(at(-77.0 - 4.0 * i, -78.0), NEAR, RIGHT, (w, 8.0, 3.7), "grub head")
    chain(f, ((-88, -74, 0), (-96, -78, 0), (-94, -88, 0)), 3.4, 2.4, "jaw", 3.4, step=4.0)
    for k in (-0.5, -0.2, 0.1, 0.4):
        f.plate(at(9.0, -77.0 + 4.0 * k), NEAR, W.unit(at(1.0, 1.6 * k)), (2.0, 2.0, 13.0), "grub tail")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "GrowsItWhenNeeded": (grows_it_when_needed, "Two water fleas, one plain and one that has grown a helmet and a long spine because hunters are about.", "It smells trouble and grows a hat. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
