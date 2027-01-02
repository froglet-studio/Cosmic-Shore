#!/usr/bin/env python3
"""Honeypot ants hanging from the ceiling of their nest, bellies full, and two workers below."""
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




def living_jars(seed=0):
    """Honeypot ants at home: a broken slab of earth for a ceiling, and from it hang four ants by their feet, each a small
    head and chest under a belly blown up round as a grape; below, on the floor, a worker of the usual size reaches up to
    the lowest one, mouth to mouth."""
    f = Figure()
    ceil = ((-88, 112), (88, 112), (88, 98), (62, 92), (40, 97), (14, 90), (-14, 96), (-44, 91), (-66, 97), (-88, 93))
    shape(f, ceil, 0.0, 0.0, 1.0, "ceiling", 8.0, 4.6)
    def hanging(x, y, r, z, s):
        """Its feet at the ceiling, its chest under them, its belly the jar below; its head leans to side s."""
        c = at(x, y, z)
        for i in range(3):
            for g in (-1.0, 1.0):
                top = at(x - s * 8 + 10 * (i - 1) , 97, z + 6 * g)
                knee = at(x - s * 6 + 13 * (i - 1), y + 17, z + 9 * g)
                bar(f, top, knee, 2.4, 2.8, "leg", 5.0)
                bar(f, knee, at(x + 5 * (i - 1), y + 3, z + 3 * g), 2.4, 2.8, "leg", 5.0)
        orb(f, x - 6 * s * 0.0, y, z, 6.4, "chest")
        orb(f, x + 14 * s, y + 3, z, 7.4, "head")
        for g in (-1.0, 1.0):
            chain(f, ((x + 19 * s, y + 7, z + 3 * g), (x + 25 * s, y + 15, z + 5 * g), (x + 33 * s, y + 12, z + 6 * g)), 2.4, 1.8, "feeler", 2.6, step=4.6)
        f.plate(at(x - 2 * s, y - 9, z), NEAR, UP, (4.6, 4.6, 5.0), "waist")
        n = max(5, round(math.pi * r / 7.6))
        for i in range(n):                                                # the jar, dark plates parted by bright skin
            t = math.pi * (i + 0.5) / n
            R = r * math.sin(t)
            m = max(5, round(TAU * R / 7.8))
            for j in range(m):
                a = TAU * (j + 0.5 * (i % 2)) / m
                o = UP * math.cos(t) + (RIGHT * math.cos(a) + NEAR * math.sin(a)) * math.sin(t)
                f.plate(at(x - 2 * s, y - 12 - r, z) + o * r, o, W.unit(np.cross(o, RIGHT * -math.sin(a) + NEAR * math.cos(a))), (TAU * R / m * 0.88, 2.8, math.pi * r / n * (0.5 if i in (1, 3) and n > 6 else 0.9)), "honey belly")
    hanging(-64.0, 62.0, 18.0, 0.0, 1.0)
    hanging(-13.0, 56.0, 21.0, -10.0, -1.0)
    hanging(34.0, 60.0, 19.0, 6.0, 1.0)
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(p + UP * 27.0, n, a, s, part)
    floor = ((-88, -112), (88, -112), (88, -99), (50, -96), (10, -99), (-30, -95), (-60, -99), (-88, -96))
    shape(f, floor, 0.0, 0.0, 1.0, "floor", 8.0, 4.6)
    # the worker, on the floor, reared up
    orb(f, 58, -84, 0, 11.0, "worker's belly")
    f.plate(at(47, -77), NEAR, UP, (4.4, 4.4, 5.0), "waist")
    chain(f, ((44, -76, 0), (32, -64, 0)), 8.0, 7.4, "chest", 7.0, step=5.0)
    orb(f, 26, -55, 0, 8.0, "head")
    for g in (-1.0, 1.0):
        chain(f, ((22, -49, 3 * g), (16, -36, 6 * g), (24, -27, 8 * g)), 2.6, 1.8, "feeler", 2.6, step=4.6)
        bar(f, at(20, -57, 3 * g), at(14, -52, 2 * g), 3.0, 3.0, "jaw", 4.4)
        for x0, y0, x1, y1, x2, y2 in ((44, -78, 50, -66, 62, -99), (40, -74, 28, -80, 24, -97), (34, -68, 16, -72, 8, -84)):
            bar(f, at(x0, y0, 4 * g), at(x1, y1, 11 * g), 2.8, 3.0, "leg", 5.0)
            bar(f, at(x1, y1, 11 * g), at(x2, y2, 15 * g), 2.4, 2.8, "leg", 5.0)
    # another worker walks in from the left
    orb(f, -72, -76, 0, 10.0, "worker's belly")
    chain(f, ((-60, -78, 0), (-46, -76, 0)), 7.4, 7.4, "chest", 7.0, step=5.0)
    orb(f, -36, -74, 0, 7.6, "head")
    for g in (-1.0, 1.0):
        chain(f, ((-32, -68, 3 * g), (-26, -58, 6 * g), (-16, -62, 8 * g)), 2.6, 1.8, "feeler", 2.6, step=4.6)
        for x0, x1, x2 in ((-58, -66, -74), (-53, -52, -52), (-47, -38, -28)):
            bar(f, at(x0, -78, 4 * g), at(x1, -66, 11 * g), 2.8, 3.0, "leg", 5.0)
            bar(f, at(x1, -66, 11 * g), at(x2, -97, 15 * g), 2.4, 2.8, "leg", 5.0)
    del f.plate
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LivingJars": (living_jars, "Honeypot ants hanging from the ceiling of their nest, bellies full, and two workers below.", "The pantry is on shift until spring. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
