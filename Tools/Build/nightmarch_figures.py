#!/usr/bin/env python3
"""The nightly march of the sea: by day the small deep creatures hide near the bottom, by night they rise to the waves."""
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


def up_for_supper():
    """The greatest journey on the earth, made every night, in two halves side by side, the sea cut open: at the left day, a sun above, the upper water empty and a lantern fish with lights along its belly, a jellyfish and a shrimp far down near the bottom; at the right night, a moon and stars above and the same three risen to just below the waves; between the halves one long arrow up and one long arrow down."""
    f = Figure()
    for i in range(35):
        f.plate(at(-100 + 5.9 * i, 56 + 2.0 * math.sin(i * 0.9)), NEAR, RIGHT, (2.8, 14.0, 5.7), "top of the water")
        f.plate(at(-100 + 5.9 * i, -102 + 2 * math.sin(i * 1.3)), NEAR, RIGHT, (5.0, 14.0, 5.7), "deep sea floor")

    def small(x, y, d=1):
        P = [(20, 0), (12, 8), (-1, 10), (-13, 4), (-23, 10), (-21, 0), (-23, -10), (-13, -4), (-1, -9), (12, -7)]
        rim(f, [(x + d * u, y + v) for u, v in P], "lantern fish", 3.0, 6.0, step=4.4)
        f.plate(at(x + d * 11, y + 2.4), NEAR, UP, (3.6, 3.6, 3.6), "eye")
        for i in range(4):
            f.plate(at(x + d * (6 - 5 * i), y - 3.2, 2), NEAR, UP, (2.0, 2.4, 2.0), "light")

    def bell(x, y):
        chain(f, [(x + 13 * math.cos(math.radians(g)), y + 13 * math.sin(math.radians(g)), 0) for g in range(0, 181, 20)] + [(x + 13, y, 0)], 3.4, 3.4, "jellyfish", 9.0, step=4.4)
        for e in (-8, 0, 8):
            chain(f, ((x + e, y - 3, 0), (x + e * 1.2 + 2.5, y - 12, 0), (x + e, y - 22, 0)), 2.2, 1.6, "arm", 2.4, step=4.4)

    def shrimp(x, y, d=1):
        chain(f, [(x + d * 11 * math.cos(math.radians(g)), y + 11 * math.sin(math.radians(g)), 0) for g in range(20, 211, 21)], 6.4, 3.4, "shrimp", 5.0, step=3.8)
        for e in (0, 4):
            chain(f, ((x + d * 11, y + 5 + e, 0), (x + d * 21, y + 9 + 2 * e, 0)), 1.6, 1.3, "feeler", 2.0, step=4.4)
        for e in (-4, 0, 4):
            f.plate(at(x + e, y + 1), NEAR, UP, (1.6, 2.0, 7.0), "leg")
    for s, y in ((-1, -48), (1, 32)):
        small(80 * s, y, -s)
        bell(43 * s, y - 2)
        shrimp(82 * s, y - 32, -s)
    arrow(f, (-20, -26, 0), (-20, 40, 0), 5.0)
    arrow(f, (20, -30, 0), (20, -88, 0), 5.0)
    shape(f, [(-60 + 14 * math.cos(TAU * i / 14), 92 + 14 * math.sin(TAU * i / 14)) for i in range(14)], 0, 0, 1.0, "sun", 3.0, 3.6)
    for i in range(10):
        d = RIGHT * math.cos(TAU * i / 10) + UP * math.sin(TAU * i / 10)
        f.plate(at(-60, 92) + d * 22, NEAR, d, (2.4, 3.0, 7.0), "ray")
    M = [(52 + 15 * math.cos(math.radians(a)), 92 + 15 * math.sin(math.radians(a))) for a in range(60, 301, 24)] + [(57 + 11.8 * math.cos(math.radians(a)), 92 + 11.8 * math.sin(math.radians(a))) for a in range(282, 77, -24)]
    shape(f, M, 0, 0, 1.0, "moon", 2.0, 2.8)
    for x, y in ((24, 84), (78, 98), (84, 78)):
        f.plate(at(x, y), NEAR, W.unit(UP + RIGHT), (4.0, 2.6, 4.0), "star")
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "UpForSupper": (up_for_supper, "The nightly march of the sea: by day the small deep creatures hide near the bottom, by night they rise to the waves.", "The longest commute on the planet, twice a day. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
