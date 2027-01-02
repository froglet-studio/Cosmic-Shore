#!/usr/bin/env python3
"""A mole cricket singing up through the two horns of its burrow."""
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


def sings_through_a_horn(seed=0):
    """A mole cricket singing from the burrow it built: the ground cut open, two horn-shaped mouths side by side at the
    grass, joining in one narrow neck and a round room, a tunnel leading down from it; the cricket in the neck with its
    tail to the horns, its front legs broad toothed shovels, its short wings raised; rings of sound going up."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.88 * p + RIGHT * 0.0 + UP * -36.0, n, a, tuple(0.88 * v for v in s), part)
    g0 = 14.0                                                              # the grass
    def half(y):                                                           # one horn's half width and its middle, by height
        q = max(0.0, min(1.0, (y + 22.0) / (g0 + 22.0)))
        return 6.0 + 13.0 * q ** 1.6, 30.0 * q ** 0.8
    def hollow(x, y):
        if y > -22.0:
            w, c = half(y)
            return abs(abs(x) - c) < w + 3.0
        if y > -34.0:
            return abs(x) < 11.0
        if (x / 40.0) ** 2 + ((y + 56.0) / 29.0) ** 2 < 1.0:
            return True
        return -18.0 < x < 32.0 and y < -66.0
    rnd = np.random.RandomState(5)
    for j in range(17):                                                    # the ground, loose
        for i in range(29):
            x, y = -91.0 + 6.5 * i + 3.0 * (j % 2), g0 - 5.0 - 6.4 * j
            if hollow(x, y) or rnd.rand() < 0.42:
                continue
            f.plate(at(x, y, -4.0), NEAR, UP, (4.0, 5.0, 4.0), "earth")
    def lip(pts, part="tunnel wall"):
        chain(f, [(x, y, z) for x, y, z in pts], 4.6, 4.6, part, 7.0, step=5.0)
    for s in (-1.0, 1.0):
        ys = [g0 - 36.0 * k / 8 for k in range(9)]
        lip([(s * (half(y)[1] + half(y)[0] + 2.0), y, 0.0) for y in ys] + [(s * 10.0, -34.0, 0.0)])
        lip([(s * max(0.0, half(y)[1] - half(y)[0] - 2.0), y, 0.0) for y in ys[:6]])
    ring = []
    for k in range(25):
        a = math.pi / 2 - 0.32 - (TAU - 0.64) * k / 24
        ring.append((40.0 * math.cos(a), -56.0 + 29.0 * math.sin(a), 0.0))
    gap = [k for k, p in enumerate(ring) if -16 < p[0] < 30 and p[1] < -66]
    lip(ring[:gap[0]])
    lip(ring[gap[-1] + 1:])
    lip([(-18.0, -82.0, 0.0), (-16.0, -104.0, 0.0)]); lip([(30.0, -77.0, 0.0), (32.0, -104.0, 0.0)])
    for i in range(30):                                                    # grass, short
        x = -92.0 + 6.4 * i
        if hollow(x, g0 - 2.0):
            continue
        f.plate(at(x, g0, 0.0), UP, RIGHT, (22.0, 4.0, 6.0), "turf")
        for z in (-6.0, 6.0):
            f.plate(at(x + z * 0.3, g0 + 8.0, z), NEAR, W.unit(at(0.25 * math.sin(3.1 * i + z), 1.0)), (2.4, 2.4, 12.0), "grass")
    # the cricket, head down in the room, tail up the neck
    body = ((-6, 26), (6, 26), (8.4, 12), (9, 0), (10, -4), (11, -16), (8, -24), (7, -27), (6, -34), (0, -37), (-6, -34), (-7, -27), (-8, -24), (-11, -16), (-10, -4), (-9, 0), (-8.4, 12))
    shape(f, body, 0.0, -46.0, 0.98, "mole cricket", 9.0, 4.0, holes=((-3.6, -31, 2.2), (3.6, -31, 2.2)))
    for s in (-1.0, 1.0):
        chain(f, ((s * 9.0, -64.0, 10.0), (s * 19.0, -58.0, 11.0)), 6.0, 8.0, "arm", 5.0, step=4.6)
        f.plate(at(s * 24.0, -64.0, 11.0), NEAR, UP, (12.0, 6.0, 13.0), "shovel")
        for m in range(4):
            f.plate(at(s * (19.6 + 3.4 * m), -74.0 + abs(m - 1.5) * 0.8, 10.0), NEAR, UP, (2.0, 4.0, 6.0), "shovel tooth")
        chain(f, ((s * 7.0, -44.0, 8.0), (s * 20.0, -38.0, 11.0), (s * 28.0, -48.0, 11.0)), 4.0, 2.6, "leg", 3.4, step=4.4)
        chain(f, ((s * 3.0, -24.0, 6.0), (s * 5.0, -12.0, 6.0)), 2.4, 1.8, "tail feeler", 2.4, step=4.4)
        chain(f, ((s * 3.0, -82.0, 9.0), (s * 12.0, -90.0 + 8.0 * (s < 0), 10.0)), 2.2, 1.8, "feeler", 2.2, step=4.4)
    for k, r in enumerate((34.0, 50.0, 66.0, 82.0)):                       # the song
        n = 9 + 3 * k
        for i in range(n):
            a = math.radians(38.0 + 104.0 * i / (n - 1))
            f.plate(at(r * math.cos(a), g0 + r * math.sin(a) + 6.0), NEAR, at(-math.sin(a), math.cos(a)), (3.6 + 0.4 * k, 3.6, 0.8 * r * math.radians(104.0) / (n - 1)), "song")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SingsThroughAHorn": (sings_through_a_horn, "A mole cricket singing up through the two horns of its burrow.", "It dug the instrument before it learned the tune, and it can be heard a third of a mile away. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
