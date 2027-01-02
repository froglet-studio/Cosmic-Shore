#!/usr/bin/env python3
"""Four reptiles of the old seas: an ichthyosaur, a plesiosaur, a mosasaur and a giant turtle."""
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


def rim(f, pts, part, w=4.4, thick=6.0, z=0.0, step=5.6, closed=True):
    """Only the edge of a shape, so that what is inside shows."""
    P = list(pts) + ([pts[0]] if closed else [])
    chain(f, [(x, y, z) for x, y in P], w, w, part, thick, step=step)



def not_a_dinosaur_among_them(seed=0):
    """Four reptiles of the old seas, two over two, all swimming to the right: an ichthyosaur shaped like a dolphin with
    an upright tail; a plesiosaur with a very long neck, a small head and four paddles; a mosasaur with a long
    crocodile's head and a tail that bends down; and a great flat turtle seen from above."""
    f = Figure()

    def paddle(ox, oy, a, L, w, z=6, part="paddle"):
        c, s = math.cos(a), math.sin(a)
        side = ((0, -0.4 * w), (0.35 * L, -w), (0.8 * L, -0.7 * w), (L, 0), (0.7 * L, 0.6 * w), (0, 0.4 * w))
        shape(f, [(p * c - q * s, p * s + q * c) for p, q in side], ox, oy, 1.0, part, 2.0, 3.0)
    # ichthyosaur
    ox, oy = -58.0, 52.0
    shape(f, ((52, 3), (34, 9), (24, 16), (6, 20), (-14, 14), (-32, 5), (-36, -1), (-30, -4), (-12, -12), (6, -15), (24, -8), (34, 0), (52, -1)), ox, oy, 1.0, "smooth body with a long snout", 1.0, 3.7, holes=((26, 6, 6.2),))
    f.plate(at(ox + 26, oy + 6, 3), NEAR, UP, (5.0, 4.0, 5.0), "very big eye")
    shape(f, ((-8, 0), (-8, 13), (-4, 20), (2, 10), (7, 0)), ox + 2, oy + 20, 1.0, "back fin", 2.0, 2.9)
    shape(f, ((4, 0), (-6, 12), (-15, 26), (-12, 7), (-11, -2), (-13, -12), (-17, -27), (-6, -13)), ox - 36, oy + 2, 1.0, "upright tail", 2.0, 2.9)
    paddle(ox + 14, oy - 12, -2.0, 22, 6)
    paddle(ox - 14, oy - 10, -2.2, 13, 4)
    # plesiosaur
    ox, oy = 50.0, 40.0
    shape(f, ((18, 6), (8, 15), (-10, 17), (-28, 9), (-42, 1), (-28, -7), (-10, -11), (8, -9), (18, -2)), ox - 8, oy, 1.0, "barrel of a body", 7.0, 3.5)
    chain(f, ((ox + 11, oy + 3, 0), (ox + 28, oy + 10, 0), (ox + 38, oy + 26, 0), (ox + 37, oy + 44, 0), (ox + 43, oy + 57, 0)), 8.6, 5.4, "very long neck", 7.0, step=4.8)
    shape(f, ((-6, -3), (-5, 5), (4, 6), (16, 1), (15, -3), (4, -5)), ox + 45, oy + 61, 1.0, "small head", 3.0, 2.6)
    for x, y, a in ((6, -8, -1.15), (-26, -6, -2.0)):
        paddle(ox + x, oy + y, a, 31, 6.4)
    for x, y, a in ((2, 14, 2.2), (-30, 9, 2.6)):
        paddle(ox + x, oy + y, a, 20, 4.6)
    # mosasaur
    ox, oy = -52.0, -58.0
    shape(f, ((54, 2), (52, 7), (38, 10), (28, 14), (10, 17), (-10, 13), (-30, 7), (-31, 0), (-10, -4), (10, -6), (24, -4), (34, -2), (48, -10), (50, -6), (38, 2)), ox, oy, 1.0, "crocodile's head and long body", 1.0, 3.6, holes=((31, 7, 4.8),))
    f.plate(at(ox + 31, oy + 7, 3), NEAR, UP, (3.8, 4.0, 3.8), "eye")
    for k in range(3):
        f.plate(at(ox + 41 + 5 * k, oy - 0.6 - 1.5 * (k % 2), 2), NEAR, UP, (2.0, 3.0, 5.0), "tooth")
    chain(f, ((ox - 32, oy + 3, 0), (ox - 42, oy + 5, 0), (ox - 50, oy - 6, 0), (ox - 52, oy - 22, 0)), 9.0, 5.0, "tail that bends down", 6.0, step=5.0)
    chain(f, ((ox - 42, oy + 9, 0), (ox - 53, oy + 17, 0)), 6.0, 4.0, "tail fin", 3.0, step=5.0)
    paddle(ox + 14, oy - 6, -1.9, 21, 5.4)
    paddle(ox - 17, oy - 3, -2.1, 16, 4.6)
    # turtle from above
    ox, oy = 54.0, -66.0
    shell_edge = [(30 * math.cos(a) - 2, 24 * math.sin(a) * (1 - 0.12 * math.cos(a))) for a in [TAU * i / 18 for i in range(18)]]
    rim(f, [(ox + x, oy + y) for x, y in shell_edge], "edge of the shell", 5.4, 6.0)
    for i in range(7):
        x = -23 + 7.0 * i
        h = 21 * math.sqrt(max(0.0, 1 - (x / 31) ** 2)) - 4
        for s in (-1.0, 1.0):
            chain(f, ((ox + x, oy + s * 3, 2), (ox + x, oy + s * h, 1)), 4.0, 3.0, "rib of the shell", 3.4, step=5.4)
    chain(f, ((ox - 25, oy, 3), (ox + 24, oy, 3)), 4.6, 4.6, "ridge of the back", 4.6, step=5.4)
    shape(f, ((-7, -8), (-7, 8), (4, 9), (14, 4), (18, 0), (14, -4), (4, -9)), ox + 37, oy, 1.0, "hooked head", 3.0, 2.9)
    for s in (-1.0, 1.0):
        paddle(ox + 16, oy + s * 21, s * 2.0, 36, 7.0)
        paddle(ox - 24, oy + s * 16, s * 2.5, 18, 5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NotADinosaurAmongThem": (not_a_dinosaur_among_them, "Four reptiles of the old seas: an ichthyosaur, a plesiosaur, a mosasaur and a giant turtle.", "They are tired of explaining. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
