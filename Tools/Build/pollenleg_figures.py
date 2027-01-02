#!/usr/bin/env python3
"""A honeybee flying home with pollen, and its hind leg drawn large: a shin fringed with stiff hairs that hold the load."""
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


def packs_its_trousers():
    """How a honeybee carries pollen home: at the upper left the bee side on in flight, facing left, furry chest, striped tail, two wings raised and a fat round ball of pollen on its hind leg; at the lower right that hind leg very large: a broad flat shin fringed on both edges with long stiff curved hairs, the pollen basket, with a great lump of round grains packed between them, a comb of teeth at the joint and the clawed foot below; a flower at the lower left."""
    f = Figure()
    ox, oy = -44.0, 50.0
    Hd = [(-48 + 9.5 * math.cos(TAU * i / 12), 2 + 10 * math.sin(TAU * i / 12)) for i in range(12)]
    shape(f, Hd, ox, oy, 1.0, "head", 1.0, 3.2, holes=((-51, 5, 3.0),))
    shape(f, [(-26 + 14 * math.cos(TAU * i / 14), 6 + 13 * math.sin(TAU * i / 14)) for i in range(14)], ox, oy, 1.0, "furry chest", 6.0, 3.8)
    for i in range(14):
        a = TAU * (i + 0.5) / 14
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        if abs(math.cos(a)) < 0.93:
            f.plate(at(ox - 26, oy + 6) + d * 18.5, NEAR, d, (1.6, 2.4, 5.0), "fur")
    for i, w in enumerate((18, 24, 26, 24, 18, 10)):
        a = math.radians(-8 - 5 * i)
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(ox - 7 + 7.2 * i, oy + 3 - 0.55 * i * i), NEAR, d, (w, 13.0 if i < 5 else 8.0, 5.2), "striped tail")
    for a, L, x in ((64, 44, -24), (38, 34, -16)):
        v = W.unit(RIGHT * math.cos(math.radians(a)) + UP * math.sin(math.radians(a)))
        for u, w in ((0.25, 6), (0.45, 11), (0.65, 14), (0.86, 11)):
            f.plate(at(ox + x, oy + 16) + v * L * u, NEAR, v, (w, 2.2, L * 0.185), "wing")
    for s in (0, 1):
        chain(f, ((ox - 54, oy + 10, 3 * s), (ox - 62 - 3 * s, oy + 17, 3 * s), (ox - 70, oy + 12 - 4 * s, 3 * s)), 2.2, 1.8, "feeler", 2.4, step=4.0)
    for x, z in ((-34, 4), (-26, -4)):
        chain(f, ((ox + x, oy - 7, z), (ox + x - 5, oy - 16, z), (ox + x + 1, oy - 24, z)), 2.8, 1.8, "leg", 3.0, step=4.0)
    chain(f, ((ox - 17, oy - 6, 6), (ox - 10, oy - 17, 7), (ox - 3, oy - 34, 7)), 3.4, 2.2, "hind leg", 3.0, step=4.0)
    shape(f, [(ox - 8 + 7.6 * math.cos(TAU * i / 11), oy - 22 + 8.6 * math.sin(TAU * i / 11)) for i in range(11)], 0, 0, 1.0, "ball of pollen", 6.0, 3.0)
    # the leg, large
    X, Y = 54.0, -6.0
    chain(f, ((X + 28, Y + 74, 0), (X + 15, Y + 58, 0), (X + 4, Y + 44, 0)), 17.0, 11.0, "thigh", 9.0, step=4.8)
    S = [(-5, 40), (5, 41), (12, 20), (19, -8), (22, -34), (-20, -34), (-18, -10), (-12, 18)]
    rim(f, [(X + x, Y + y) for x, y in S], "shin", 4.2, 9.0, step=4.8)
    for s in (-1, 1):
        for i in range(8):
            u = i / 7.0
            b = (X + s * (10 + 12 * u), Y + 22 - 52 * u)
            chain(f, ((b[0], b[1], 4), (b[0] + s * 8, b[1] + 2, 6), (b[0] + s * 14, b[1] - 3, 7)), 1.9, 1.3, "stiff hair", 2.4, step=4.2)
    for i in range(40):
        r = 18.5 * math.sqrt((i + 0.5) / 40)
        a = i * 2.39996
        f.plate(at(X + 1 + 1.0 * r * math.cos(a), Y - 8 + 1.35 * r * math.sin(a), 9 + 7 * math.cos(r / 12.0)), NEAR, RIGHT * math.cos(a) + UP * math.sin(a), (5.0, 5.0, 5.0), "grain of pollen")
    for i in range(8):
        f.plate(at(X - 17.5 + 5.1 * i, Y - 41), NEAR, UP, (2.2, 5.0, 6.4), "comb")
    rim(f, [(X + x, Y + y) for x, y in ((-18, -48), (19, -48), (13, -72), (-9, -72))], "foot", 4.0, 8.0, step=4.8)
    chain(f, ((X + 1, Y - 76, 0), (X - 2, Y - 88, 0)), 6.0, 4.6, "foot", 5.0, step=4.4)
    for s in (-1, 1):
        chain(f, ((X - 2 + 3 * s, Y - 91, 0), (X - 2 + 9 * s, Y - 95, 0), (X - 2 + 8 * s, Y - 101, 0)), 2.8, 1.8, "claw", 3.0, step=3.6)
    # the flower
    chain(f, ((-66, -106, 0), (-62, -80, 0), (-64, -56, 0)), 3.6, 3.0, "stem", 3.6, step=5.0)
    for i in range(10):
        a = TAU * i / 10
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(-64, -42) + d * 17, NEAR, d, (8.0, 2.6, 17.0), "petal")
    shape(f, [(-64 + 8 * math.cos(TAU * i / 10), -42 + 8 * math.sin(TAU * i / 10)) for i in range(10)], 0, 0, 1.0, "heart of the flower", 4.0, 3.0)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "PacksItsTrousers": (packs_its_trousers, "A honeybee flying home with pollen, and its hind leg drawn large: a shin fringed with stiff hairs that hold the load.", "Pockets are for people without knees like these. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
