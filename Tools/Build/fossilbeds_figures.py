#!/usr/bin/env python3
"""Four beds of rock and what lies in each: trilobite, ammonite, dinosaur's print, mammoth."""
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




def oldest_at_the_bottom(seed=0):
    """Why the deeper you dig the older it gets: a tall block of rock in four beds, each with what lived then laid in a dark hollow
    in its face: at the bottom a trilobite, above it the coil of an ammonite, above that the three-toed print of a
    dinosaur, and at the top a mammoth with its curling tusks; grass on top of it all."""
    f = Figure()
    W0, H, B = 47.0, 42.0, -66.0
    NX, NY = 34.0, 18.6
    for k in range(4):                                                    # the beds, each with a dark hollow in its face
        y0 = B + k * (H + 3.0)
        st = 4.4
        n, m = round(2 * W0 / st), round(H / st)
        for i in range(n):
            for j in range(m):
                x, y = -W0 + 2 * W0 * (i + 0.5) / n, H * (j + 0.5) / m
                if (abs(x) / NX) ** 3 + (abs(y - H / 2) / NY) ** 3 < 1.0:
                    continue
                f.plate(at(x, y0 + y, 10.0), NEAR, UP, (2 * W0 / n * 0.94, 3.4, H / m * 0.94), "bed %d" % k)
        for s in (-1.0, 1.0):
            for j in range(6):
                for z in (3.0, -5.0):
                    f.plate(at(s * (W0 + 0.6), y0 + H * (j + 0.5) / 6, z), RIGHT * s, UP, (7.4, 3.0, H / 6 * 0.92), "bed %d" % k)
        for i in range(12):
            f.plate(at(-W0 + 2 * W0 * (i + 0.5) / 12, y0 + H + 1.0, 12.6), NEAR, RIGHT, (2.8, 5.0, 2 * W0 / 12 * 0.93), "seam")
    Y = [B + k * (H + 3.0) + H / 2 for k in range(4)]
    # a trilobite, lying on its side in the bed, head to the left
    for i in range(10):
        x = -15.0 + 4.3 * i
        w = 11.5 * (1.0 - 0.055 * i)
        f.plate(at(x, Y[0], 9.0), NEAR, UP, (3.6, 5.0, 6.4 - 0.3 * i), "trilobite")
        for s in (-1.0, 1.0):
            f.plate(at(x + 1.2, Y[0] + s * (4.0 + w / 2), 8.0), NEAR, W.unit(at(0.24, s)), (3.0, 4.0, w * 0.86), "trilobite")
    for i in range(11):
        a = math.pi * (0.5 + (i + 0.5) / 11)
        for r in (8.0, 12.6):
            f.plate(at(-17.0 + r * math.cos(a), Y[0] + 1.18 * r * math.sin(a), 9.0), NEAR, at(-math.sin(a), 1.18 * math.cos(a)), (4.2, 4.6, 1.1 * math.pi * r / 11 * 0.95), "trilobite")
    # an ammonite: a coil with ribs, round the light
    q, a = [], 0.4
    while a < 0.4 + 2.55 * TAU:
        r = 6.2 * math.exp(0.066 * a)
        if r > 17.6:
            break
        q.append((r * math.cos(a), Y[1] + r * math.sin(a), 9.0, r))
        a += 4.0 / r
    for (x0, y0, z, r), (x1, y1, _, _) in zip(q, q[1:]):
        d = at(x1 - x0, y1 - y0)
        f.plate(at((x0 + x1) / 2, (y0 + y1) / 2, z), NEAR, W.unit(d), (0.36 * r * 0.86, 5.0, float(np.linalg.norm(d)) * 0.74), "ammonite")
    # a dinosaur's print: three pointed toes and a heel
    for a, L in ((0.0, 21.0), (0.74, 15.0), (-0.74, 15.0)):
        d = at(math.cos(a), math.sin(a))
        for i in range(4):
            f.plate(at(-10.0, Y[2], 9.0) + d * (6.0 + 5.0 * (a != 0.0) + L * (i + 0.4) / 3.4), NEAR, d, (7.4 - 1.5 * i, 5.0, L / 3.4 * 0.92), "print")
    f.plate(at(-13.0, Y[2], 9.0), NEAR, RIGHT, (9.0, 5.0, 9.0), "print")
    # a mammoth, whole and small, tusks curling
    M = Y[3] - 2.0
    shape(f, ((-20, -10), (-22, 0), (-18, 8), (-8, 11), (2, 11), (8, 15), (15, 16), (20, 11), (21, 3), (20, -6), (18, -13), (15, -13), (15, -3), (10, -4), (9, -15), (3, -15), (2, -6), (-8, -6), (-10, -15), (-17, -15)),
          -2.0, M, 1.0, "mammoth", 2.0, 3.4)
    chain(f, ((19, M + 0, 12), (25, M - 7, 12), (31, M - 6, 12), (32, M + 1, 12)), 3.0, 1.8, "tusk", 3.0, step=3.4)
    top = B + 4 * (H + 3.0)
    for i in range(16):
        x = -44.0 + 5.9 * i
        chain(f, ((x, top, 4.0), (x + 3.0 * math.sin(2.2 * i), top + 9.0 + 4.0 * math.sin(1.3 * i), 4.0)), 3.0, 1.8, "grass", 2.4, step=5.0)
    lit(f, clear=5.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OldestAtTheBottom": (oldest_at_the_bottom, "Four beds of rock and what lies in each: trilobite, ammonite, dinosaur's print, mammoth.", "Dig one hand deeper and lose ten thousand years. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
