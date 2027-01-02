#!/usr/bin/env python3
"""Four ways a fish hides: flat on the sand, upright among sea whips, in a hole in the rock and among an anemone's arms."""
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



def nobody_here_but_sand(seed=0):
    """Four ways a fish hides, two over two: a flounder flat on the sand with only its outline and two eyes showing; a
    trumpetfish head down among upright sea whips; a moray with its head out of a hole in the rock; and a clownfish
    tucked among the arms of an anemone."""
    f = Figure()

    def floor(ox, oy, w=46):
        chain(f, ((ox - w, oy - 1, 0), (ox, oy + 1, 0), (ox + w, oy - 1, 0)), 5.4, 5.4, "sea floor", 12.0, step=7.0)
    # flounder from above on sand
    ox, oy = -58.0, 46.0
    outline = ((-42, -2), (-36, 12), (-20, 24), (2, 27), (20, 19), (32, 6), (40, 14), (48, 16), (48, -14), (40, -12), (32, -4), (20, -17), (2, -25), (-20, -22), (-36, -12))
    shape(f, outline, ox, oy, 1.0, "flat fish", 1.0, 3.7, holes=((-27, 8, 5.4), (-24, -7, 5.4)))
    for x, y in ((-27, 8), (-24, -7)):
        f.plate(at(ox + x, oy + y, 4), NEAR, UP, (4.6, 6.0, 4.6), "both eyes on top")
    for i in range(34):
        a = TAU * i / 34
        r = 1.0 + 0.16 * ((i * 7) % 5) / 5
        f.plate(at(ox + 1 + 52 * r * math.cos(a) * 0.98, oy + 1 + 34 * r * math.sin(a), -3), NEAR, UP + RIGHT * math.sin(i), (3.6, 3.6, 3.6), "grain of sand")
    # trumpetfish among whips
    ox, oy = 54.0, 24.0
    for x, h, b in ((-36, 62, 2), (-21, 74, -3), (17, 72, 3), (33, 60, -2)):
        chain(f, ((ox + x, oy + 2, 0), (ox + x + b, oy + 0.5 * h, 0), (ox + x - b, oy + h, 0)), 5.4, 3.6, "sea whip", 5.0, step=5.6)
    shape(f, ((-2, 2), (-4, 16), (-6, 26), (-7, 44), (-6, 60), (-3, 68), (-9, 80), (9, 80), (3, 68), (6, 60), (7, 44), (6, 26), (4, 16), (2, 2)), ox - 2, oy + 3, 1.0, "thin fish head down", 4.0, 2.7, holes=((2, 23, 2.6),))
    for s in (-1.0, 1.0):
        chain(f, ((ox - 2 + s * 7, oy + 62, 0), (ox - 2 + s * 13, oy + 70, 0)), 5.0, 4.0, "small fin", 3.0, step=5.0)
    floor(ox, oy)
    # moray
    ox, oy = -58.0, -52.0
    for y in range(-6, 8):
        for x in (0, 1, 2):
            if -1 <= y <= 2:
                continue
            f.plate(at(ox - 34 + 7.4 * x + 1.6 * math.sin(2.1 * y), oy + 7.0 * y, 3 * math.sin(1.7 * y + x)), NEAR, UP, (7.0, 15.0, 6.6), "rock")
    chain(f, ((ox - 48, oy - 12, 0), (ox - 40, oy + 2, 0), (ox - 26, oy + 5, 0), (ox - 8, oy + 7, 0)), 15.0, 17.0, "moray's neck in the hole", 9.0, step=5.6)
    shape(f, ((-12, -12), (-14, 6), (-4, 16), (14, 19), (32, 14), (42, 8), (40, 5), (18, 2), (17, -2), (39, -5), (40, -9), (28, -14), (8, -16)), ox - 3, oy + 7, 1.0, "moray's head", 1.0, 3.3, holes=((16, 11, 5.0),))
    f.plate(at(ox + 13, oy + 18, 3), NEAR, UP, (4.2, 5.0, 4.2), "eye")
    for i in range(4):
        f.plate(at(ox + 18 + 5 * i, oy + 6.6 - (1.8 if i % 2 else -1.4), 2), NEAR, UP, (1.8, 3.0, 5.0), "tooth")
    # clownfish in an anemone
    ox, oy = 50.0, -72.0
    shape(f, ((-15, 0), (-18, 12), (-22, 20), (22, 20), (18, 12), (15, 0)), ox, oy + 1, 1.0, "anemone's foot", 7.0, 3.4)
    for i in range(15):
        a = math.pi * (0.06 + 0.88 * i / 14)
        z = 9 if i % 2 else -7
        if 5 < i < 10 and i % 2:
            continue
        L = 27 + 5 * (i % 3)
        x0, y0 = ox + 20 * math.cos(a), oy + 23
        chain(f, ((x0, y0, 0.3 * z), (x0 + 0.55 * L * math.cos(a) + 4 * math.sin(2.0 * i), y0 + 0.5 * L * math.sin(a) + 5, z), (x0 + L * math.cos(a), y0 + L * math.sin(a) + 4, z)), 4.4, 5.4, "anemone's arm", 4.0, step=5.2)
    shape(f, ((-14, 0), (-6, 8), (5, 8), (11, 2), (19, 9), (18, -8), (11, -2), (5, -8), (-6, -8)), ox - 2, oy + 45, 1.25, "clownfish", 1.0, 3.0, holes=((-7, 2, 4.4),))
    f.plate(at(ox - 11, oy + 47.5, 3), NEAR, UP, (3.4, 4.0, 3.4), "eye")
    floor(ox, oy - 3)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NobodyHereButSand": (nobody_here_but_sand, "Four ways a fish hides: flat on the sand, upright among sea whips, in a hole in the rock and among an anemone's arms.", "You have been looked at for some time. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
