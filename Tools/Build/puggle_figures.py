#!/usr/bin/env python3
"""An echidna and its young: an egg in the fold of her belly, a bare one curled there, and a spiny one left in a burrow."""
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


def ring(f, ox, oy, r, part, w=4.4, thick=7.0):
    rim(f, [(ox + r * math.cos(TAU * i / 40), oy + r * math.sin(TAU * i / 40)) for i in range(40)], part, w, thick, step=5.2)


def spiny(f, ox, oy, k, part, spines, rows):
    """An echidna side on, facing right: a low dome of a body, a thin tube of a snout, and spines leaning back."""
    B = [(-46, 4), (-44, 18), (-32, 30), (-12, 37), (10, 35), (27, 26), (36, 19), (44, 13), (54, 9), (68, 5), (68, 2), (54, 3), (44, 3), (36, 0), (20, -3), (-30, -3)]
    beast(f, ox, oy, [(x * k, y * k) for x, y in B], part, (35.5 * k, 12 * k), (5.2 if k > 1 else 3.0), 3.4, 1.0)
    for r in range(rows):
        q = r / max(1, rows - 1)
        for i in range(spines):
            a = math.radians(172 - 128 * (i + 0.5 * (r % 2)) / spines)
            e = 1.0 - 0.36 * q
            x, y = -8 + 42 * e * math.cos(a), 2 + 35 * e * math.sin(a)
            d = W.unit(RIGHT * (math.cos(a) - 0.75) + UP * (math.sin(a) + 0.25))
            f.plate(at(ox + k * x, oy + k * y, 5 + 5 * q) + d * 6 * k, W.unit(NEAR - d * float(NEAR @ d)), d, (3.0, 3.0, 17.0 * k), "spine")


def too_prickly_to_carry():
    """How an echidna brings up its young, in three pictures: above, the mother side on, facing right, a low dome of spines with a thin tube of a snout, an egg in a round fold of her belly; at the lower left the fold very large, with a bare young one curled in it, all snout and small claws; at the lower right the young one with its first short spines, left alone in a burrow under the ground."""
    f = Figure()
    ox, oy = -4.0, 42.0
    spiny(f, ox, oy, 1.25, "mother", 12, 3)
    for x in (-42, -30, 22, 36):
        chain(f, ((ox + x, oy - 2, 5), (ox + x - 2, oy - 15, 5)), 9.0, 7.0, "leg", 8.0, step=5.0)
        for c in (-1, 0, 1):
            f.plate(at(ox + x + 1 + 4 * c, oy - 19, 6), NEAR, W.unit(RIGHT * 0.5 * c - UP), (2.4, 3.0, 7.0), "claw")
    ring(f, ox - 4, oy - 11, 12.0, "fold of the belly", 3.0, 7.0)
    shape(f, [(ox - 4 + 5.4 * math.cos(TAU * i / 12), oy - 11 + 6.4 * math.sin(TAU * i / 12)) for i in range(12)], 0, 0, 1.0, "egg", 2.0, 3.0)
    for i in range(24):
        f.plate(at(-76 + 6.6 * i, oy - 25), NEAR, RIGHT, (4.4, 12.0, 6.2), "ground")
    X, Y = -46.0, -50.0
    ring(f, X, Y, 40.0, "fold, very large", 5.0, 9.0)
    for s in (-1, 1):
        chain(f, ((ox - 4 + 9 * s, oy - 20, 0), (X + 26 * s + 4, Y + 34, 0)), 1.6, 1.6, "line to the large one", 2.0, step=6.0)
    P = [(-8, 28), (-22, 20), (-29, 4), (-26, -14), (-12, -26), (6, -27), (20, -18), (24, -4), (19, 6), (10, 5), (-2, -4), (-11, -9), (-11, -6), (0, 2), (6, 9), (10, 15), (4, 24)]
    P = [(-10, 27), (-24, 17), (-30, 0), (-25, -17), (-10, -27), (8, -26), (20, -16), (21, -6), (13, -4), (6, -11), (-4, -13), (-9, -5), (-7, 2), (1, 2), (13, 0), (27, 3), (27, 7), (13, 10), (8, 20), (0, 27)]
    beast(f, X, Y, P, "young one, bare", (3, 14), 3.4, 3.4, 1.0)
    for x, y, a in ((-1, -2, -30), (10, -6, 40)):
        chain(f, ((X + x, Y + y, 6), (X + x + 7 * math.cos(math.radians(a)), Y + y + 7 * math.sin(math.radians(a)), 6)), 3.4, 2.6, "small claw", 4.0, step=3.6)
    ox, oy = 50.0, -62.0
    H = [(-40, -10), (-44, 6), (-38, 24), (-22, 35), (0, 38), (20, 33), (33, 22), (41, 6), (40, -10), (22, -17), (-20, -17)]
    rim(f, [(ox + x, oy + y) for x, y in H], "burrow wall", 5.6, 11.0, step=5.6)
    for a, b in (((10, 41), (24, 58)), ((26, 33), (40, 50))):
        chain(f, ((ox + a[0], oy + a[1], 0), (ox + b[0], oy + b[1], 0)), 4.6, 4.6, "way out", 9.0, step=5.6)
    spiny(f, ox - 5, oy - 4, 0.5, "young one", 9, 2)
    for x in (-16, 10):
        chain(f, ((ox - 5 + x, oy - 4, 4), (ox - 5 + x, oy - 12, 4)), 5.0, 4.0, "leg", 5.0, step=4.0)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TooPricklyToCarry": (too_prickly_to_carry, "An echidna and its young: an egg in the fold of her belly, a bare one curled there, and a spiny one left in a burrow.", "The day it can stab, it moves out. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
