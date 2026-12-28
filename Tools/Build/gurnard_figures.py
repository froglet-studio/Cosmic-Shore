#!/usr/bin/env python3
"""A flying gurnard with its great fins open, and walking with them shut."""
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


def opens_its_fans(seed=0):
    """A flying gurnard two ways: above, seen from over it with both its huge round fins thrown open like fans, ribbed and
    spotted, its body no more than their handle; below, side on, fins folded, walking along the sand on its finger rays."""
    f = Figure()
    ox, oy = 0.0, 56.0                                                    # the shoulders
    R = 78.0
    for s in (-1.0, 1.0):
        A = [math.radians(a) for a in range(62, -66, -9)]
        for i, a in enumerate(A):
            r = R * (1.0 if -40 < math.degrees(a) < 45 else 0.9)
            d = W.unit(at(s * math.cos(a), math.sin(a)))
            n = 9
            for m in range(n):                                            # a rib
                q = (m + 0.5) / n
                f.plate(at(ox + s * 9.0, oy, 4.0) + d * (8.0 + (r - 8.0) * q), NEAR, d, (2.6, 4.4, (r - 8.0) / n * 0.95), "rib")
            if i + 1 == len(A):
                continue
            b = 0.5 * (a + A[i + 1])                                      # the skin between two ribs, with dark spots left out
            e = W.unit(at(s * math.cos(b), math.sin(b)))
            r = min(r, R * (1.0 if -40 < math.degrees(A[i + 1]) < 45 else 0.9)) - 2.0
            m = 0
            x = 22.0
            while x < r:
                w = 2 * x * math.sin(math.radians(4.5)) - 3.4
                if w > 0.8 and not ((m + 2 * (i % 2)) % 4 == 2):
                    f.plate(at(ox + s * 9.0, oy, 1.0) + e * x, NEAR, e, (w, 2.4, 6.6), "fan")
                x += 7.0
                m += 1
    body = ((0, 108), (8, 106), (13, 98), (15, 84), (14, 66), (11, 46), (7, 28), (4, 18), (-4, 18), (-7, 28), (-11, 46), (-14, 66), (-15, 84), (-13, 98), (-8, 106))
    shape(f, body, ox, 0.0, 1.0, "body", 8.0, 4.6)
    for s in (-1.0, 1.0):                                                 # eyes at the sides of its head
        orb(f, s * 12.0, 96.0, 8.0, 5.0, "eye", 2.2)
        chain(f, ((s * 1.0, 20, 0), (s * 9.0, 8, 0), (s * 17.0, 0.0, 0)), 7.0, 5.0, "tail", 3.0, step=5.0)
    # below: side on, on its fingers
    gx, gy = -6.0, -72.0
    side = ((-58, 0), (-57, 8), (-50, 15), (-38, 20), (-22, 21), (0, 17), (24, 11), (44, 6), (56, 14), (66, 20), (62, 4), (66, -12), (55, -6), (44, -3), (22, -8), (0, -11), (-24, -13), (-44, -11), (-54, -6))
    shape(f, side, gx, gy, 1.0, "gurnard", 8.0, 4.4, holes=((-43, 8, 5.4),))
    for x, l in ((-24, 26), (-16, 22)):                                   # the two loose rays and the back fin
        chain(f, ((gx + x, gy + 20, 0), (gx + x + 7, gy + 20 + l, 0)), 3.0, 2.2, "back fin", 2.6)
    for m in range(6):
        x = -4 + 6.0 * m
        f.plate(at(gx + x, gy + 24 - 1.2 * m, 0), NEAR, W.unit(at(0.25, 1.0)), (4.6, 2.6, 16.0 - 1.2 * m), "back fin")
    for z in (12.0, -12.0):                                               # the big fin shut, laid back along the side
        for a, l in ((0.12, 46.0), (-0.02, 52.0), (-0.16, 46.0)):
            d = W.unit(at(1.0, a))
            for m in range(6):
                f.plate(at(gx - 24.0, gy - 1.0 + 12 * a, z) + d * (l * (m + 0.5) / 6), NEAR, d, (4.8, 2.8, l / 6 * 0.94), "shut fan")
        for a in (-0.75, -0.25, 0.3):                                     # the fingers it walks on
            chain(f, ((gx - 32, gy - 12, z * 0.7), (gx - 32 + 22 * a, gy - 21, z), (gx - 32 + 30 * a, gy - 33, z)), 3.4, 2.4, "finger", 2.8, step=4.6)
    for m in range(24):
        x = -84 + 7.2 * m
        f.plate(at(x, gy - 37.0 + 1.6 * math.sin(m * 0.9), 0), UP, RIGHT, (30.0 if m % 2 else 24.0, 4.0, 6.8), "sand")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OpensItsFans": (opens_its_fans, "A flying gurnard with its great fins open, and walking with them shut.", "On most days it walks about the sand on its fingers. Frighten it, and it is suddenly three times the fish. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
