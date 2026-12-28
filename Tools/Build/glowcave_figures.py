#!/usr/bin/env python3
"""Glowworms fishing with sticky threads from the roof of a cave."""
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


def the_roof_shines():
    """Glowworms in a cave: across the top a rough roof of rock, and all along it small worms lying in slings, each a bright bead of light; from every one hang three long threads strung with evenly spaced drops of glue; near the middle a midge, wings out and legs trailing, has flown into the threads, and below lies still black water with one ripple."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.86 * p, n, a, tuple(0.86 * v for v in s), part)
    top = []
    for m in range(24):
        x = -96.0 + 192.0 * (m + 0.5) / 24
        h = 20.0 + 7.0 * math.sin(m * 1.3) + 4.0 * math.sin(m * 2.9)
        f.plate(at(x, 104.0 - 0.5 * h), NEAR, UP, (7.6, 40.0, h), "roof")
        top.append((x, 104.0 - h))
    for i, m in enumerate((1, 5, 9, 13, 17, 21)):
        x = 0.5 * (top[m][0] + top[m + 1][0]); y = min(top[m][1], top[m + 1][1]) - 5.0
        for q in range(5):                                               # the worm in its sling, tail alight
            f.plate(at(x - 12.0 + 5.4 * q, y - 1.6 * math.sin(math.pi * (q + 0.5) / 5)), NEAR, RIGHT, (4.0, 6.0, 4.9), "worm")
        orb(f, x + 17.0, y, 0.0, 4.4, "light")
        for q, L in ((0, 46.0 + 9.0 * (i % 3)), (1, 74.0 - 8.0 * (i % 2)), (2, 58.0 + 7.0 * ((i + 1) % 3))):
            tx = x - 11.0 + 9.0 * q
            k = int(L // 8.0)
            for d in range(k):
                yy = y - 9.0 - 8.0 * d
                if math.hypot(tx, yy) < 17.5:
                    continue
                f.plate(at(tx, yy, 3.0 * (q - 1)), NEAR, UP, (1.8, 1.8, 7.4), "thread")
                f.plate(at(tx, yy - 3.8, 3.0 * (q - 1) + 2.4), NEAR, W.unit(at(1.0, 1.0)), (4.0, 3.0, 4.0), "drop")
    # the midge, caught
    p = at(18.0, -18.0, 8.0)
    u = W.unit(at(0.5, 1.0))
    s = W.unit(np.cross(u, NEAR))
    for m, w in enumerate((3.4, 5.0, 6.0, 7.4, 5.4)):
        f.plate(p + u * (4.0 * m - 8.0), NEAR, u, (w, 6.0, 3.7), "midge")
    for g in (-1.0, 1.0):
        v = W.unit(s * g - u * 0.25)
        for m, w in enumerate((4.0, 7.0, 7.0, 4.4)):
            f.plate(p + u * 5.0 + v * (5.0 + 4.6 * m), NEAR, v, (w, 2.0, 4.3), "midge wing")
        for d in (-0.2, 0.7):
            f.plate(p + W.unit(s * g - u * (0.8 + d)) * 13.0, NEAR, W.unit(s * g - u * (0.8 + d)), (1.8, 1.8, 13.0), "midge leg")
    for r, w in ((22.0, 3.4), (46.0, 3.0), (74.0, 2.6)):                 # still water, one ripple
        k = 12 + int(r / 4)
        for m in range(k):
            a = TAU * (m + 0.5) / k
            f.plate(RIGHT * (r * 1.15 * math.cos(a)) + NEAR * (0.7 * r * math.sin(a)) + UP * -52.0, UP, W.unit(RIGHT * (-1.15 * math.sin(a)) + NEAR * (0.7 * math.cos(a))), (w, 2.6, TAU * r * 0.92 / k * 0.9), "ripple")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TheRoofShines": (the_roof_shines, "Glowworms fishing with sticky threads from the roof of a cave.", "It looked like the night sky, so the midge flew up to it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
