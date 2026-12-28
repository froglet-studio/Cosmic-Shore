#!/usr/bin/env python3
"""A snake with its forked tongue spread over a mouse's trail, more scent on one tip than the other."""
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




def which_side_is_stronger(seed=0):
    """Why a snake's tongue is forked, seen from above: a snake winding up the picture, its head at the top with a long
    tongue out, split into two tips spread wide; before it a trail of small footprints of a mouse goes off to the right,
    and dots of scent hang about it, thick by the right tip, none by the left; at the end of the trail the mouse."""
    f = Figure()
    pts = []
    for i in range(61):
        q = i / 60.0
        pts.append((-46.0 + 34.0 * math.sin(2.35 * math.pi * q) * (1.0 - 0.45 * q) + 22.0 * q, -108.0 + 132.0 * q))
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
        q = i / 60.0
        d = W.unit(at(x1 - x0, y1 - y0))
        e = W.unit(np.cross(d, NEAR))
        w = 3.0 + 13.0 * min(1.0, 2.6 * q) * (1.0 - 0.32 * max(0.0, q - 0.72) / 0.28)
        L = math.hypot(x1 - x0, y1 - y0)
        for g in (-1.0, 0.0, 1.0):
            if g == 0.0 and i % 4 == 2:
                continue
            f.plate(at((x0 + x1) / 2, (y0 + y1) / 2, 5.0 - 4.0 * abs(g)) + e * g * w * 0.42, W.unit(NEAR + e * g * 0.7), d, (w * 0.40, 4.0, L * 0.94), "snake")
    hx, hy = pts[-1]
    a = 0.12
    def tr(x, y):
        return (hx + x * math.cos(a) + y * math.sin(a), hy - x * math.sin(a) + y * math.cos(a))
    head = [tr(*p) for p in ((-6, -2), (-13, 6), (-14, 15), (-9, 27), (-4, 34), (4, 34), (9, 27), (14, 15), (13, 6), (6, -2))]
    e1, e2 = tr(-7.6, 21), tr(7.6, 21)
    shape(f, head, 0.0, 0.0, 1.0, "head", 6.0, 3.6, holes=(e1 + (3.6,), e2 + (3.6,)))
    for x, y in (e1, e2):
        f.plate(at(x, y, 6.0), NEAR, UP, (3.0, 4.0, 3.0), "eye")
    m = [tr(0, 36) + (0.0,), tr(0, 52) + (0.0,)]
    chain(f, m, 3.6, 3.4, "tongue", 3.0, step=4.4)
    for s in (-1.0, 1.0):
        chain(f, (tr(1.4 * s, 53) + (0.0,), tr(8 * s, 62) + (0.0,), tr(17 * s, 68) + (0.0,)), 3.0, 1.8, "tongue tip", 3.0, step=4.0)
    trail = [(26.0 + 58.0 * q, 78.0 - 6.0 * q - 70.0 * q * q) for q in (i / 7.0 for i in range(8))]
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(trail, trail[1:])):      # the mouse's prints, in pairs
        d = W.unit(at(x1 - x0, y1 - y0))
        e = W.unit(np.cross(d, NEAR))
        for g in (-1.0, 1.0):
            p = at(x0, y0) + e * 5.4 * g + d * 2.2 * g
            f.plate(p, NEAR, d, (3.8, 3.0, 4.0), "print")
            for h in (-0.6, 0.0, 0.6):
                f.plate(p + d * 4.6 + e * 3.4 * h, NEAR, W.unit(d + e * h), (1.5, 2.4, 3.0), "print")
    for i in range(26):                                                   # the scent, thicker nearer the trail
        k = 2.39996 * i
        x, y = 16.0 + 30.0 * (i / 26.0) ** 0.8 + 6.0 * math.cos(k), 92.0 - 34.0 * ((i * 7) % 26) / 26.0 + 5.0 * math.sin(k)
        f.plate(at(x, y, 8.0 * math.sin(1.7 * i)), NEAR, UP, (2.4, 2.4, 2.4), "scent")
    X, Y = 84.0, -14.0                                                    # the mouse, going away
    shape(f, ((0, -22), (-5, -17), (-8, -8), (-11, 3), (-9, 13), (0, 17), (9, 13), (11, 3), (8, -8), (5, -17)), X, Y, 1.0, "mouse", 7.0, 3.4)
    for s in (-1.0, 1.0):
        orb(f, X + 8.4 * s, Y - 9.0, 5.0, 4.2, "ear")
    chain(f, ((X, Y + 18, 0), (X + 7, Y + 28, 0), (X + 1, Y + 40, 0)), 2.6, 1.6, "mouse tail", 2.6, step=4.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SmellsLeftAndRight": (which_side_is_stronger, "A snake with its forked tongue spread over a mouse's trail, more scent on one tip than the other.", "Two tips, two answers, and it turns toward the louder one. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
