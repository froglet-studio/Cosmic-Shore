#!/usr/bin/env python3
"""How a moth finds its mate in the dark: her scent goes down the wind, and he zigzags up it on feathery feelers."""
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




def strip(f, ox, y, part="ground", w=44.0):
    chain(f, ((ox - w, y - 1, 0), (ox, y + 1, 0), (ox + w, y - 1, 0)), 5.0, 5.0, part, 10.0, step=7.0)


def legs(f, ox, oy, xs, top, w, part="leg"):
    """Legs from the height top down to the ground, near ones in front and far ones behind."""
    for k, x in enumerate(xs):
        z = 7 if k % 2 else -7
        chain(f, ((ox + x, oy + top, z), (ox + x - 1, oy + 0.5 * top, z), (ox + x + 1, oy + 5, z)), w, 0.8 * w, part, 0.8 * w, step=5.2)


def beast(f, ox, oy, pts, part, eye=None, r=4.4, step=3.6, deep=1.0):
    """A whole outline filled in, with a hole for an eye and a lone tile in it."""
    shape(f, pts, ox, oy, 1.0, part, deep, step, holes=((eye[0], eye[1], r),) if eye else ())
    if eye:
        f.plate(at(ox + eye[0], oy + eye[1], 3), NEAR, UP, (3.3, 4.0, 3.3), "eye")

def she_is_upwind():
    """How a moth finds its mate in the dark: at the upper right a female moth hangs in the air, and from the tip of her tail a plume of scent, a cone of small dots, drifts away down the wind to the left, wider and thinner as it goes; at the lower left a male
    flies up it with great feathery feelers, and the line of his way zigzags from one edge of the plume to the other, tighter and tighter, up to her."""
    f = Figure()
    def moth(cx, cy, k, a, spread, comb):
        c, s = math.cos(a), math.sin(a)
        R = lambda x, y: (cx + k * (x * c - y * s), cy + k * (x * s + y * c))
        for x, w in ((-14, 4), (-9, 6), (-4, 7), (2, 7.4), (8, 6)):
            u, v = R(x, 0)
            f.plate(at(u, v, 4), NEAR, RIGHT * c + UP * s, (w * k, 5.0, 5.2 * k), "body of the moth")
        for sg in (-1, 1):
            FW = [(9, 2), (12, 20), (12, 44 * spread), (-1, 41 * spread), (-7, 20), (-3, 2)]
            HW = [(-6, 3), (-10, 21), (-6, 34 * spread), (-19, 32 * spread), (-27, 18), (-18, 3)]
            for W0, n in ((FW, "fore wing"), (HW, "hind wing")):
                shape(f, [R(x, sg * y) for x, y in W0], 0.0, 0.0, 1.0, n, 1.0, 3.3)
            m = 7
            for i in range(m):
                q = (i + 0.5) / m
                x, y = 11 + 20 * q, sg * (2 + 11 * q)
                u, v = R(x, y)
                d = W.unit(RIGHT * (20 * c - sg * 11 * s) + UP * (20 * s + sg * 11 * c)); n = np.cross(d, NEAR)
                f.plate(at(u, v, 4), NEAR, d, (1.6, 2.4, 2.9 * k), "feeler")
                if comb:
                    for e in (-1, 1):
                        f.plate(at(u, v, 4) + n * e * 3.4 * k, NEAR, W.unit(n * e + d * 0.5), (1.1, 1.8, (6.4 - 3.4 * q) * k), "comb of the feeler")
    # the female, tail to the left
    moth(68, 48, 0.95, math.radians(12), 0.9, False)
    # the male
    A = math.radians(33)
    moth(-62, -46, 1.0, A, 1.0, True)
    # plume
    X0, Y0 = 46.0, 43.0
    X1, Y1 = -92.0, 6.0
    L = math.hypot(X1 - X0, Y1 - Y0)
    ux, uy = (X1 - X0) / L, (Y1 - Y0) / L
    n = 0
    for i in range(22):
        t = 2 + 5.4 * i
        if t > L:
            break
        w = 3 + 0.27 * t
        m = 1 + int(w / 9)
        for j in range(-m, m + 1):
            v = w * (j + 0.35 * math.sin(i * 2.3 + j)) / (m + 0.4)
            if (i + j) % 2 and i > 3:
                continue
            f.plate(at(X0 + ux * t - uy * v, Y0 + uy * t + ux * v), NEAR, UP, (3.4 - 0.008 * t, 3.0, 3.4 - 0.008 * t), "scent on the wind")
    # the way he goes
    Z = []
    T = [112, 98, 82, 66, 51, 38, 27, 18]
    for i, t in enumerate(T):
        w = (4 + 0.25 * t) * (1 if i % 2 else -1)
        Z.append((X0 + ux * t - uy * w, Y0 + uy * t + ux * w, 7))
    chain(f, [(-40, -28, 7)] + Z[1:], 1.7, 1.7, "way he flies", 2.4, step=5.4)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SheIsUpwind": (she_is_upwind, "How a moth finds its mate in the dark: her scent goes down the wind, and he zigzags up it on feathery feelers.", "One whiff, two miles, and he is already on his way. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
