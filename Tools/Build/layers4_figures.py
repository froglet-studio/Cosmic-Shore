#!/usr/bin/env python3
"""Four things in layers, cut in half: an onion, a tree trunk, the Earth and an egg."""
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

def one_coat_over_another():
    """Four round things cut in half to show their layers, two over two: an onion with its shoot and its roots; a tree stump with its rings, a rough bark and a crack; the Earth, a solid ball in the middle, a ring
    of melted metal, a broad thick mantle and a thin crust with land standing on it; and an egg, shell, white and round yolk."""
    f = Figure()
    def ring(ox, oy, rx, ry, w, thick, part, a0=0.0, a1=360.0, z=0.0, step=5.4, wob=0.0, pear=0.0):
        n = max(5, round((rx + ry) / 2 * math.radians(a1 - a0) / step))
        for i in range(n):
            q = math.radians(a0 + (a1 - a0) * (i + 0.5) / n)
            k = 1 + wob * math.sin(5 * q)
            p = np.array([rx * k * math.cos(q) * (1 - pear * math.sin(q)), ry * k * math.sin(q)])
            d = W.unit(RIGHT * -rx * math.sin(q) + UP * ry * math.cos(q))
            f.plate(at(ox + p[0], oy + p[1], z), W.unit(np.cross(d, NEAR)), d, (thick, w, (rx + ry) / 2 * math.radians(a1 - a0) / n * 0.9), part)
    # onion
    ox, oy = -54.0, 52.0
    for k, r in enumerate((36, 28.5, 21, 13.5)):
        pts = []
        for i in range(48):
            q = TAU * (i + 0.5) / 48
            top = max(0.0, math.sin(q)) ** 7
            pts.append((ox + r * math.cos(q) * (1 - 0.55 * top), oy - 4 + r * 0.92 * math.sin(q) + 0.42 * r * top))
        rim(f, pts, "skin of the onion" if k == 0 else "layer of the onion", 3.6, 11.0 - k, 0.0, 5.0)
    chain(f, ((ox, oy - 10, 0), (ox, oy + 6, 0)), 5.0, 3.6, "bud in the middle", 5.0, step=5.0)
    for x, h in ((-4, 15), (0, 19), (5, 14)):
        chain(f, ((ox + 0.6 * x, oy + 45, 0), (ox + 2.0 * x, oy + 45 + h, 0)), 4.0, 2.2, "green shoot", 3.0, step=5.0)
    for x in (-10, -5, 0, 5, 10):
        chain(f, ((ox + 0.7 * x, oy - 39, 0), (ox + 1.5 * x, oy - 50, 0)), 1.8, 1.4, "root", 1.8, step=5.0)
    # tree trunk
    ox, oy = 54.0, 52.0
    for i in range(34):
        q = TAU * i / 34
        r = 40 + 1.6 * (i % 2)
        f.plate(at(ox + r * math.cos(q), oy + r * math.sin(q)), W.unit(RIGHT * math.cos(q) + UP * math.sin(q)), W.unit(UP * math.cos(q) - RIGHT * math.sin(q)), (16.0, 6.4, 6.4), "rough bark")
    for r in (32.5, 26.5, 20.5, 14.5, 8.5):
        ring(ox + 1.5, oy - 1, r, r * 0.97, 2.6, 6.0, "ring of a year", 40.0, 388.0, step=5.0, wob=0.02)
    f.plate(at(ox + 1.5, oy - 1), NEAR, UP, (4.0, 6.0, 4.0), "heart of the tree")
    # the Earth
    ox, oy = -54.0, -54.0
    ring(ox, oy, 40, 40, 3.0, 9.0, "thin crust", step=5.4)
    for r in (34.6, 29.2, 24.0):
        ring(ox, oy, r, r, 4.4, 8.0, "mantle", step=5.4)
    ring(ox, oy, 15.4, 15.4, 4.6, 8.0, "outer core", step=5.6)
    orb(f, ox, oy, 0, 6.6, "inner core", 4.4)
    for a0, a1 in ((8, 62), (98, 128), (170, 236), (282, 322)):
        ring(ox, oy, 43.6, 43.6, 4.0, 9.0, "land", a0, a1, step=5.0)
    for a in (24, 33, 42, 196, 206):
        q = math.radians(a)
        e = RIGHT * math.cos(q) + UP * math.sin(q)
        f.plate(at(ox, oy) + e * 49.0, NEAR, e, (4.0, 5.0, 6.6), "mountain")
    # egg
    ox, oy = 54.0, -54.0
    ring(ox, oy, 33, 43, 3.6, 11.0, "shell", pear=0.16, step=5.4)
    ring(ox, oy, 27.0, 36.5, 2.0, 7.0, "skin inside the shell", 0.0, 360.0, pear=0.16, step=5.4)
    orb(f, ox, oy - 4, 0, 15.0, "yolk", 4.4)
    for s in (-1, 1):
        P = [(ox + 2.6 * math.sin(2.2 * i), oy - 4 + s * (19 + 3.2 * i), 0) for i in range(5)]
        chain(f, P, 2.6, 2.6, "twisted cord", 2.6, step=3.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneCoatOverAnother": (one_coat_over_another, "Four things in layers, cut in half: an onion, a tree trunk, the Earth and an egg.", "Only one of them makes you cry. The others take longer. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
