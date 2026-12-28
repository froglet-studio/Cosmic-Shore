#!/usr/bin/env python3
"""Four palms: a leaning coconut, a fan palm in its skirt, a date palm hung with dates, and a bottle palm."""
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

def all_the_leaves_at_the_top():
    """Four palms, two above two: a coconut palm leaning on its beach with long arching feathers and nuts under them; a fan palm, a round head of pleated fans over a shaggy skirt of dead ones;
    a date palm, a stout rough trunk, stiff feathers and hanging bunches of dates; and a bottle palm, its trunk swollen at the foot and only four or five leaves."""
    f = Figure()
    def frond(x, y, a, L, sag, part, z=0.0, leaflet=11.0, w=2.2):
        c, s = math.cos(a), math.sin(a)
        P = [(x + L * t * c, y + L * t * s - sag * t * t, z * t) for t in (0, 0.2, 0.4, 0.6, 0.8, 1.0)]
        chain(f, P, 3.0, 1.6, part, 2.6, step=5.4)
        n = max(4, int(L / 5.2))
        for i in range(1, n + 1):
            t = i / n
            px, py = x + L * t * c, y + L * t * s - sag * t * t
            dx, dy = L * c, L * s - 2 * sag * t
            m = math.hypot(dx, dy)
            dx, dy = dx / m, dy / m
            h = leaflet * (1.0 - 0.55 * abs(2 * t - 0.9))
            for sg in (-1, 1):
                ex, ey = 0.45 * dx - sg * dy, 0.45 * dy + sg * dx
                ey -= 0.35
                e = W.unit(RIGHT * ex + UP * ey)
                f.plate(at(px, py, z * t) + e * h * 0.55, NEAR, e, (w, 2.0, h), "leaflet")
    # coconut
    ox, oy = -56.0, 56.0
    strip(f, ox, oy - 48, "beach", 62.0)
    T = [(ox - 20, oy - 44, 0), (ox - 14, oy - 26, 0), (ox - 3, oy - 6, 0), (ox + 4, oy + 14, 0)]
    chain(f, T, 7.0, 4.6, "leaning trunk", 6.0, step=5.2)
    x, y = ox + 5, oy + 18
    for a, L, sag in ((20, 40, 20), (55, 34, 12), (95, 30, 6), (130, 34, 12), (162, 42, 22), (-12, 34, 22), (192, 34, 22)):
        frond(x, y, math.radians(a), L, sag, "feather leaf")
    for dx, dy in ((-7, -5), (0, -9), (8, -5)):
        orb(f, x + dx, y + dy, 5, 4.6, "coconut", 3.4)
    # fan palm
    ox, oy = 56.0, 56.0
    strip(f, ox, oy - 48, "ground", 50.0)
    chain(f, ((ox, oy - 44, 0), (ox, oy + 10, 0)), 7.6, 6.4, "straight trunk", 7.0, step=5.4)
    for i in range(16):
        q = TAU * i / 16
        o = RIGHT * math.cos(q) + NEAR * math.sin(q)
        for r in range(2):
            f.plate(at(ox, oy + 4 - 9 * r) + o * (8.5 - 1.5 * r), W.unit(o + UP * 0.25), W.unit(-UP + o * 0.35), (3.6, 2.4, 9.5), "skirt of dead leaves")
    for a in range(-24, 205, 38):
        q = math.radians(a)
        hx, hy = ox + 19 * math.cos(q), oy + 15 + 19 * math.sin(q)
        chain(f, ((ox + 4 * math.cos(q), oy + 13 + 4 * math.sin(q), 0), (hx, hy, 0)), 2.4, 2.0, "leaf stalk", 2.4, step=5.0)
        for j in range(-3, 4):
            p = q + math.radians(24 * j)
            e = RIGHT * math.cos(p) + UP * math.sin(p)
            f.plate(at(hx, hy, 1.5 * (j % 2)) + e * 8.6, W.unit(NEAR + 0.3 * (1 if j % 2 else -1) * np.cross(NEAR, e)), e, (3.6, 2.0, 14.0), "pleat of the fan")
    # date palm
    ox, oy = -56.0, -54.0
    strip(f, ox, oy - 48, "ground", 54.0)
    for j in range(10):
        y = oy - 42 + 5.6 * j
        for i in range(6):
            q = TAU * (i + 0.5 * (j % 2)) / 6
            o = RIGHT * math.cos(q) + NEAR * math.sin(q)
            f.plate(at(ox, y) + o * 7.2, W.unit(o + UP * 0.5), UP, (6.6, 3.4, 5.6), "stub of an old leaf")
    x, y = ox, oy + 17
    for a, L, sag in ((8, 38, 7), (38, 38, 3), (66, 35, 0), (92, 33, 0), (118, 35, 0), (145, 38, 3), (173, 38, 7)):
        frond(x, y, math.radians(a), L, sag, "stiff leaf", leaflet=9.0)
    for s in (-1, 1):
        chain(f, ((x + s * 5, y, 3), (x + s * 17, y - 2, 6), (x + s * 22, y - 9, 7)), 2.4, 2.0, "stalk of the dates", 2.4, step=4.6)
        for i in range(12):
            f.plate(at(x + s * (22 + 4.6 * ((i % 3) - 1)), y - 13 - 4.9 * (i // 3), 7 + 2 * (i % 2)), NEAR, UP, (3.6, 4.0, 4.0), "date")
    # bottle palm
    ox, oy = 56.0, -54.0
    strip(f, ox, oy - 48, "ground", 50.0)
    for j, r in enumerate((14, 17, 18.5, 18, 15.5, 11.5, 8, 6, 5.4)):
        n = max(6, round(TAU * r / 7.4))
        for i in range(n):
            q = TAU * (i + 0.5 * (j % 2)) / n
            o = RIGHT * math.cos(q) + NEAR * math.sin(q)
            f.plate(at(ox, oy - 41 + 6.2 * j) + o * r, o, UP, (TAU * r / n * 0.9, 3.4, 5.4), "swollen trunk")
    chain(f, ((ox, oy + 14, 0), (ox, oy + 26, 0)), 7.4, 5.0, "smooth neck", 6.0, step=5.6)
    for a, L, sag in ((22, 34, 16), (62, 32, 4), (118, 32, 4), (158, 34, 16)):
        frond(ox, oy + 28, math.radians(a), L, sag, "one of few leaves", leaflet=11.0, w=2.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AllTheLeavesAtTheTop": (all_the_leaves_at_the_top, "Four palms: a leaning coconut, a fan palm in its skirt, a date palm hung with dates, and a bottle palm.", "None of them is a tree, whatever they tell you. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
