#!/usr/bin/env python3
"""Four frogs: one on a stem with sticky pads, one all mouth with horns, one in mid leap and one singing."""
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

def all_of_them_wet():
    """Four frogs, two above two: a red-eyed tree frog clinging to an upright stem with round pads on its fingers; a horned frog sitting fat on the ground, all mouth, a point over each eye;
    a frog in full leap with its long back legs stretched out behind; and a frog singing at the water's edge with its throat blown up like a ball."""
    f = Figure()
    def toes(x, y, a0, z=3, n=3, L=7.0, pad=True):
        for k in range(n):
            a = math.radians(a0 + 30 * (k - (n - 1) / 2))
            e = RIGHT * math.cos(a) + UP * math.sin(a)
            f.plate(at(x, y, z) + e * (L * 0.5 + 1), NEAR, e, (2.0, 2.2, L), "finger")
            if pad:
                f.plate(at(x, y, z) + e * (L + 3.4), NEAR, e, (5.0, 2.6, 4.6), "sticky pad")
    # tree frog, from above on a stem
    ox, oy = -55.0, 50.0
    for y0, y1 in ((-52, -30), (35, 57)):
        chain(f, ((ox, oy + y0, -4), (ox, oy + y1, -4)), 13.0, 13.0, "stem", 8.0, step=5.6)
    pts = [(0, 32), (-8, 29), (-13, 21), (-17, 20), (-18, 12), (-12, 9), (-12, -4), (-8, -20), (0, -27), (8, -20), (12, -4), (12, 9), (18, 12), (17, 20), (13, 21), (8, 29)]
    shape(f, pts, ox, oy, 1.0, "slim body", 1.0, 3.4, holes=((-12.5, 15.5, 4.0), (12.5, 15.5, 4.0)))
    rim(f, [(ox + x, oy + y) for x, y in pts], "edge of the frog", 3.0, 5.0)
    for s in (-1, 1):
        f.plate(at(ox + s * 12.5, oy + 15.5, 2), NEAR, UP, (2.0, 3.0, 6.0), "eye")
        chain(f, ((ox + s * 13, oy + 5, 0), (ox + s * 28, oy + 3, 0), (ox + s * 30, oy + 20, 0)), 5.0, 3.4, "arm", 4.0, step=5.0)
        toes(ox + s * 30, oy + 21, 90 - 14 * s)
        chain(f, ((ox + s * 8, oy - 18, 0), (ox + s * 32, oy - 8, 0), (ox + s * 20, oy - 28, 0), (ox + s * 32, oy - 36, 0)), 7.0, 3.4, "folded leg", 4.4, step=5.0)
        toes(ox + s * 32, oy - 37, -90 + 40 * s)
    # horned frog, face on
    ox, oy = 55.0, 46.0
    strip(f, ox, oy - 30, "ground", 88.0)
    pts = [(-36, -16), (-38, 0), (-32, 14), (-26, 22), (-24, 36), (-14, 25), (0, 22), (14, 25), (24, 36), (26, 22), (32, 14), (38, 0), (36, -16), (18, -23), (-18, -23)]
    shape(f, pts, ox, oy, 1.0, "fat body", 1.0, 3.4, holes=((-20, 18, 4.4), (20, 18, 4.4)) + tuple((x, -3 + 0.006 * x * x, 2.2) for x in range(-28, 29, 4)))
    rim(f, [(ox + x, oy + y) for x, y in pts], "edge of the frog", 3.4, 6.0)
    for s in (-1, 1):
        f.plate(at(ox + s * 20, oy + 18, 2), NEAR, UP, (3.4, 3.4, 3.4), "eye")
        chain(f, ((ox + s * 24, oy - 14, 9), (ox + s * 27, oy - 24, 9)), 9.0, 9.0, "short arm", 6.0, step=5.0)
    # leaping frog, side on
    ox, oy = -50.0, -50.0
    pts = [(38, 22), (33, 30), (25, 33), (19, 28), (4, 22), (-12, 8), (-14, 0), (-6, -2), (12, 6), (28, 13)]
    shape(f, pts, ox, oy, 1.0, "stretched body", 1.0, 3.4, holes=((26.5, 24.5, 4.0),))
    rim(f, [(ox + x, oy + y) for x, y in pts], "edge of the frog", 3.4, 6.0)
    f.plate(at(ox + 26.5, oy + 24.5, 2), NEAR, UP, (3.2, 3.2, 3.2), "eye")
    for z, d in ((4, 0), (-4, 8)):
        chain(f, ((ox - 12, oy + 3 + d * 0.4, z), (ox - 27, oy - 4 + d, z), (ox - 40, oy - 20 + d, z), (ox - 52, oy - 28 + d, z)), 10.0, 4.0, "long back leg", 4.6, step=5.0)
        toes(ox - 53, oy - 29 + d, 212, z, 3, 7.0, False)
        chain(f, ((ox + 22, oy + 10 - d * 0.3, z), (ox + 18, oy - 1 - d * 0.3, z), (ox + 10 + d, oy - 7, z)), 5.0, 3.0, "arm tucked in", 3.6, step=4.6)
    # singing frog
    ox, oy = 55.0, -54.0
    strip(f, ox, oy - 24, "water", 88.0)
    pts = [(-34, -14), (-32, 0), (-20, 13), (-4, 24), (4, 34), (14, 36), (22, 28), (26, 20), (12, 12), (6, 0), (8, -16), (-10, -19)]
    shape(f, pts, ox, oy, 1.0, "sitting body", 1.0, 3.4, holes=((10, 27, 4.2),))
    rim(f, [(ox + x, oy + y) for x, y in pts], "edge of the frog", 3.4, 6.0)
    f.plate(at(ox + 10, oy + 27, 2), NEAR, UP, (3.2, 3.2, 3.2), "eye")
    ring = [(ox + 27 + 16 * math.cos(TAU * i / 18), oy + 1 + 16 * math.sin(TAU * i / 18)) for i in range(18)]
    rim(f, ring, "throat blown up like a ball", 4.4, 7.0)
    for j in range(-2, 3):
        w = math.sqrt(max(0.0, 12.0 ** 2 - (5.0 * j) ** 2))
        for i in range(-2, 3):
            if abs(4.8 * i) <= w:
                f.plate(at(ox + 27 + 4.8 * i, oy + 1 + 5.0 * j, 10 - 0.05 * (23 * i * i + 25 * j * j)), W.unit(NEAR * 12 + RIGHT * 4.8 * i + UP * 5.0 * j), UP, (4.4, 3.4, 4.6), "throat blown up like a ball")
    chain(f, ((ox - 22, oy - 6, 6), (ox - 6, oy + 2, 6), (ox - 16, oy - 16, 6), (ox + 2, oy - 18, 6)), 8.0, 4.0, "folded leg", 4.6, step=4.8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AllOfThemWet": (all_of_them_wet, "Four frogs: one on a stem with sticky pads, one all mouth with horns, one in mid leap and one singing.", "The song is about rain. They are all about rain. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
