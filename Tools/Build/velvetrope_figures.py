#!/usr/bin/env python3
"""A velvet worm tying down a cricket with two ropes of slime."""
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


def two_wet_ropes(seed=0):
    """A velvet worm catching a cricket: a long soft body on two rows of stub legs coming in from the right, two soft
    feelers, and from the sides of its mouth two ropes of slime shot out in loops that cross over a cricket and pin it to
    the ground, head down, one long back leg still kicking."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.9 * p + RIGHT * 10.0 + UP * -14.0, n, a, tuple(0.9 * v for v in s), part)
    P = [(108.0, -56.0), (94.0, -50.0), (78.0, -48.0), (62.0, -49.0), (46.0, -47.0), (32.0, -38.0), (22.0, -22.0), (10.0, -11.0), (-5.0, -13.0)]
    Q = []
    for i in range(8 * 6 + 1):                                            # a smooth line through them
        q = i / 6.0
        k = min(int(q), 7)
        t = q - k
        a, b, c, d = (P[max(0, min(8, k + j))] for j in (-1, 0, 1, 2))
        Q.append(tuple(0.5 * (2 * b[m] + (c[m] - a[m]) * t + (2 * a[m] - 5 * b[m] + 4 * c[m] - d[m]) * t * t + (3 * b[m] - a[m] - 3 * c[m] + d[m]) * t ** 3) for m in (0, 1)))
    n = 25
    for i in range(n):
        j = int(i * 48 / n)
        x, y = Q[j]
        d = W.unit(at(Q[j + 1][0] - x, Q[j + 1][1] - y))
        s = W.unit(np.cross(d, NEAR))
        r = 11.0 * min(1.0, 0.45 + 0.12 * i) * (1.12 if i > 22 else 1.0)
        for k in range(9):
            a = TAU * (k + 0.5 * (i % 2)) / 9
            o = s * math.cos(a) + NEAR * math.sin(a)
            f.plate(at(x, y) + o * r, o, d, (0.66 * r, 3.0, 6.0), "velvet worm")
        if i % 2 and 1 < i < 23:                                               # stub legs with a hook at the end
            for g in (-1.0, 1.0):
                h = W.unit(s * (-1.0 if float(s @ UP) > 0 else 1.0) + NEAR * (0.8 * g))
                f.plate(at(x, y) + h * (r + 4.6), W.unit(NEAR - h * float(NEAR @ h)), h, (6.0, 6.0, 7.6), "stub leg")
                f.plate(at(x, y) + h * (r + 10.4), W.unit(NEAR - h * float(NEAR @ h)), h, (3.4, 3.4, 3.6), "stub leg")
    hx, hy = -14.0, -16.0
    f.plate(at(-9.0, -13.0), NEAR, UP, (9.0, 15.0, 16.0), "face")
    for g in (-1.0, 1.0):                                                 # the two little spouts beside its mouth
        chain(f, ((-10.0, -19.0, 9.0 * g), (-19.0, -24.0, 9.0 * g)), 6.4, 5.0, "spout", 6.0, step=4.6)
    for g in (-1.0, 1.0):
        chain(f, ((hx + 5.0, hy + 11.0, 7.0 * g), (hx + (1.0 if g > 0 else -9.0), hy + 27.0, 10.0 * g), (hx - (8.0 if g > 0 else 22.0), hy + 38.0, 12.0 * g)), 6.4, 3.4, "feeler", 4.4, step=4.6)
    # the two ropes: a wave each, out of step, widening over the cricket
    for g in (-1.0, 1.0):
        n = 46
        R = []
        for i in range(n + 1):
            q = i / n
            x = -21.0 - 76.0 * q
            w = 0.0 if q < 0.3 else 19.0 * min(1.0, (q - 0.3) / 0.25)
            y = -25.0 + 6.5 * g * max(0.0, 1.0 - 2.2 * q) - 26.0 * min(1.0, q / 0.6) + w * math.sin(TAU * 2.6 * (q - 0.3) + (0.0 if g > 0 else math.pi))
            R.append((x, y, 11.0 + 4.0 * g))
        for a, b in zip(R, R[1:]):
            u, v = at(*a), at(*b)
            f.plate(0.5 * (u + v), NEAR, W.unit(v - u), (4.0, 3.6, float(np.linalg.norm(v - u)) * 0.95), "slime rope")
    # the cricket under them, its head to the left
    cr = ((-32, 2), (-31, 11), (-24, 15), (-14, 14), (-6, 12), (10, 11), (28, 5), (33, 0), (26, -5), (8, -9), (-8, -9), (-22, -8), (-29, -5))
    cx, cy = -76.0, -50.0
    shape(f, cr, cx, cy, 0.95, "cricket", 7.0, 4.0, holes=((-25, 7, 4.0),))
    for z, up in ((-7.0, 44.0), (7.0, 36.0)):
        chain(f, ((cx + 6, cy - 2, z), (cx + 26, cy + up - 14, 1.6 * z)), 9.0, 4.0, "thigh", 5.0, step=5.0)
        chain(f, ((cx + 27, cy + up - 14, 1.6 * z), (cx + 42, cy - 16, 1.6 * z)), 2.8, 2.4, "shin", 2.8, step=5.0)
    for x in (-16.0, -6.0):
        for z in (7.0, -7.0):
            chain(f, ((cx + x, cy - 6, z), (cx + x - 6, cy - 16, 2 * z), (cx + x - 9, cy - 22, 2 * z)), 2.8, 2.2, "leg", 2.8, step=4.4)
    for z in (3.0, -3.0):
        chain(f, ((cx - 30, cy + 12, z), (cx - 40, cy + 34, 2 * z), (cx - 38, cy + 58, 3 * z)), 2.2, 1.8, "long feeler", 2.2, step=5.0)
    for m in range(29):
        f.plate(at(-100.0 + 7.2 * m, -72.0 + 2.0 * math.sin(0.6 * m), 0.0), UP, RIGHT, (38.0, 5.0, 6.8), "log")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TwoWetRopes": (two_wet_ropes, "A velvet worm tying down a cricket with two ropes of slime.", "It is soft, slow and half blind, and it lassoes its supper from a foot away. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
