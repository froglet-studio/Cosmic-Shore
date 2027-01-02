#!/usr/bin/env python3
"""Lemmings in their tunnels under the snow, and the owl on top of it."""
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


def winter_underneath(seed=0):
    """What lemmings do all winter: a deep bank of snow cut open, and under it tunnels, a round nest of grass with two
    lemmings asleep in it and a third running along the bottom to its food; on top, a snowy owl that cannot see them."""
    f = Figure()
    def top(x):
        return 34.0 + 4.0 * math.sin(x * 0.045 + 0.6)
    paths = [((-90, -76), (-60, -80), (-20, -78), (20, -80), (60, -76), (90, -80)), ((-56, -78), (-60, -56), (-48, -40), (-30, -26)), ((60, -76), (66, -50), (56, -26), (60, 0), (68, 20), (70, 40))]
    rad = (15.0, 9.0, 8.0)
    nest = (-24.0, -22.0, 27.0)
    def off(x, y):
        best = 1e9
        for P, r in zip(paths, rad):
            for (x0, y0), (x1, y1) in zip(P, P[1:]):
                q = min(1.0, max(0.0, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2)))
                best = min(best, math.hypot(x - x0 - q * (x1 - x0), y - y0 - q * (y1 - y0)) - r)
        return min(best, math.hypot(x - nest[0], y - nest[1]) - nest[2], math.hypot(x, y) - 13.0)
    s = 6.4
    for i in range(-14, 15):
        for j in range(-15, 8):
            x, y = s * i, s * j
            if y > top(x) - 6.0 or y < -92.0:
                continue
            d = off(x, y)
            if d < 3.2:
                continue
            if d < 9.0:                                                   # the lip of a tunnel, thick and forward
                f.plate(at(x, y, 4.0), NEAR, UP, (s * 0.94, 12.0, s * 0.94), "lip")
            elif (i + j) % 2 == 0 or y > top(x) - 13.0:                   # loose snow behind
                f.plate(at(x, y, -2.0), NEAR, UP, (s * 0.8, 3.0, s * 0.8), "snow")
    for i in range(29):
        x = -89.6 + 6.4 * i
        if abs(x - 70.0) < 10.0:
            continue
        f.plate(at(x, top(x), 0.0), W.unit(at(-0.18 * math.cos(x * 0.045 + 0.6), 1.0)), RIGHT, (30.0, 4.4, 6.2), "crust")
    for i in range(27):                                                   # the ground, with moss and grass in the tunnel
        x = -90 + 7.0 * i
        f.plate(at(x, -98.0, 0.0), UP, RIGHT, (26.0, 6.0, 6.6), "ground")
    for x in (-88, 40, 47, 54, 80, 87):
        chain(f, ((x, -95, 2), (x + 2, -86, 2), (x + 5, -78, 2)), 3.0, 1.8, "grass", 2.2, step=4.4)
    for r, n in ((24.0, 26), (19.0, 20)):                                 # the nest: rings of grass, crossed
        for k in range(n):
            a = TAU * k / n
            o = RIGHT * math.cos(a) + UP * math.sin(a)
            t = W.unit(np.cross(o, NEAR))
            f.plate(at(nest[0], nest[1], 3.0) + o * r, NEAR, W.unit(t + o * (0.4 if k % 2 else -0.4)), (2.4, 5.0, 8.6), "nest")
    def lemming(cx, cy, k, flip, legs):
        side = ((-25, -7), (-22, -1), (-15, 5), (-11, 8), (-9, 14), (-4, 14), (-2, 10), (6, 12), (15, 9), (20, 2), (21, -6), (15, -11), (-10, -11), (-20, -10))
        shape(f, side, cx, cy, k, "lemming", 7.0, 3.4, holes=((-13, 0, 3.4),), flip=flip)
        chain(f, ((cx + flip * k * 21, cy - k * 7, 0), (cx + flip * k * 28, cy - k * 9, 0)), 3.0, 2.0, "tail", 3.0, step=3.6)
        for g in (1.0, -1.0, 0.0):
            f.plate(at(cx - flip * k * 27.0, cy - k * (8.0 - 5.0 * g), 5.0), NEAR, W.unit(at(-flip, 0.5 * g)), (1.4, 1.6, 7.0), "whisker")
        if legs:
            for x, a in ((-11, -0.7), (-5, 0.3), (10, -0.4), (16, 0.7)):
                f.plate(at(cx + flip * k * x, cy - k * 14.5, 5.0), NEAR, W.unit(at(flip * a, -1.0)), (3.6, 4.0, 8.0), "foot")
    lemming(-23.0, -22.0, 0.82, 1.0, False)
    lemming(4.0, -77.0, 1.0, -1.0, True)
    lemming(-62.0, -77.0, 1.0, 1.0, True)
    # the owl on the crust
    ox, oy = -30.0, 72.0
    owl = ((-10, 38), (0, 41), (10, 38), (17, 30), (18, 20), (22, 8), (23, -8), (18, -24), (9, -33), (-9, -33), (-18, -24), (-23, -8), (-22, 8), (-18, 20), (-17, 30))
    shape(f, owl, ox, oy, 1.0, "owl", 10.0, 4.4, holes=((-7, 25, 4.6), (7, 25, 4.6)))
    for s2 in (-1.0, 1.0):
        for k in range(9):
            a = TAU * k / 9
            o = RIGHT * math.cos(a) + UP * math.sin(a)
            f.plate(at(ox + s2 * 7.0, oy + 25.0, 13.5) + o * 5.8, NEAR, W.unit(np.cross(o, NEAR)), (2.2, 2.6, 4.0), "eye ring")
        for j in range(4):
            f.plate(at(ox + s2 * (6.0 + 1.0 * j), oy + 6.0 - 7.5 * j, 14.5), NEAR, RIGHT, (2.4, 2.4, 7.0), "bar")
        for t in (-3.5, 0.0, 3.5):
            f.plate(at(ox + s2 * 8.0 + t, oy - 34.0, 10.0), NEAR, UP, (2.6, 5.0, 7.0), "talon")
    f.plate(at(ox, oy + 17.0, 17.5), NEAR, UP, (5.0, 5.0, 9.0), "beak")
    for s2 in (-1.0, 1.0):                                                # wings folded down its sides
        for j in range(5):
            f.plate(at(ox + s2 * (15.5 - 0.5 * abs(j - 1)), oy + 8.0 - 7.4 * j, 15.0), NEAR, W.unit(at(-0.12 * s2, -1.0)), (5.6 - 0.6 * j, 3.0, 7.0), "wing")
    # a young fir bowed with snow, and flakes coming down
    for k in range(5):
        y, w = 42.0 + 12.0 * k, 27.0 - 5.2 * k
        for s2 in (-1.0, 1.0):
            chain(f, ((44.0, y + 10.0, 0.0), (44.0 + s2 * 0.6 * w, y + 5.0, 0.0), (44.0 + s2 * w, y - 4.0, 0.0)), 8.0, 5.0, "fir", 9.0, step=5.6)
    f.plate(at(44.0, 104.0, 0.0), NEAR, UP, (5.0, 5.0, 12.0), "fir")
    for x, y, r in ((4.0, 100.0, 11.0), (80.0, 72.0, 11.0), (-76.0, 96.0, 11.0), (-80.0, 58.0, 9.0), (12.0, 66.0, 8.0), (78.0, 108.0, 9.0)):
        for m in range(6):
            a = TAU * m / 6 + math.pi / 6
            d = at(math.cos(a), math.sin(a))
            f.plate(at(x, y) + d * (0.56 * r), NEAR, d, (2.0, 2.4, 0.8 * r), "flake")
            for g in (-1.0, 1.0):
                e = at(math.cos(a + 0.8 * g), math.sin(a + 0.8 * g))
                f.plate(at(x, y) + d * (0.6 * r) + e * (0.24 * r), NEAR, e, (1.6, 2.0, 0.36 * r), "flake")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WinterUnderneath": (winter_underneath, "Lemmings in their tunnels under the snow, and the owl on top of it.", "The snow is a roof, a quilt and a secret. Upstairs somebody is listening very hard. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
