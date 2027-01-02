#!/usr/bin/env python3
"""Four ways to hide: a tortoise in its shell, a stick insect on a twig, a clownfish in an anemone and a hare in the grass."""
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




def nobody_here(seed=0):
    """Four ways to hide, two above two: a tortoise drawn into its shell with only its face left out; a stick insect along a twig; a clownfish deep
    among the arms of an anemone; and a hare behind the grass with only its ears and eyes showing."""
    f = Figure()
    # tortoise
    ox, oy = -58.0, 46.0
    shape(f, ((-42, -12), (-38, 6), (-24, 21), (0, 28), (24, 21), (38, 6), (42, -12)), ox, oy, 1.0, "shell", 12.0, 3.5)
    bar(f, at(ox - 48, oy - 15), at(ox + 44, oy - 15), 5.0, 14.0, "rim", 6.0)
    for x in (-27, 27):
        bar(f, at(ox + x - 6, oy - 21, 5), at(ox + x + 6, oy - 21, 5), 5.0, 7.0, "tucked foot", 5.4)
    shape(f, ((-8, -6), (-8, 5), (3, 9), (12, 5), (14, -2), (7, -7)), ox + 50, oy - 5, 1.15, "head drawn in", 8.0, 2.6, holes=((5, 2, 2.0),))
    bar(f, at(ox - 54, oy - 27), at(ox + 54, oy - 27), 3.4, 10.0, "ground", 7.0)
    # stick insect, from above, along an upright twig
    ox, oy = 60.0, 50.0
    chain(f, ((ox + 22, oy - 38, 0), (ox + 25, oy, 0), (ox + 18, oy + 46, 0)), 5.0, 3.6, "twig", 5.0, step=6.0)
    for x, y, d in ((24, -20, 0.3), (24, 14, 0.5), (18, 46, 1.5), (-24, -30, 2.6)):
        if x < 0:
            continue
        o = at(ox + x, oy + y)
        u = at(math.cos(d), math.sin(d))
        bar(f, o, o + u * 12, 2.4, 2.8, "side twig", 5.0)
        v = np.cross(u, NEAR)
        for t, w in ((15, 6), (20, 10), (25, 8), (30, 4)):
            f.plate(o + u * t, NEAR, v, (4.6, 2.6, w), "leaf")
    chain(f, ((ox - 8, oy - 36, 6), (ox - 6, oy, 7), (ox - 7, oy + 32, 6)), 4.0, 4.4, "stick insect", 4.6, step=5.6)
    shape(f, ((-4, -4), (-4, 4), (0, 7), (4, 4), (4, -4)), ox - 7, oy + 38, 1.0, "head", 8.0, 2.4)
    for s in (-1.0, 1.0):
        chain(f, ((ox - 7 + s * 2, oy + 45, 6), (ox - 7 + s * 7, oy + 56, 6)), 1.5, 1.4, "feeler", 2.0, step=5.0)
        for y, dy, tip in ((22, 14, 26), (2, 3, 4), (-8, -12, -26)):
            chain(f, ((ox - 6 + s * 3, oy + y, 6), (ox - 6 + s * 16, oy + y + dy, 7), (ox - 6 + s * 27, oy + y + tip - dy * 0.2, 4)), 2.2, 1.7, "long leg", 2.4, step=5.0)
    # clownfish in the anemone
    ox, oy = -58.0, -70.0
    shape(f, ((-22, -34), (-28, -15), (28, -15), (22, -34)), ox, oy, 1.0, "anemone", 12.0, 5.0)
    for k in range(10):
        t = (k - 4.5) / 4.5
        s = 1.0 if t > 0 else -1.0
        if abs(t) < 0.4:
            pts = ((ox + 24 * t, oy - 15, 6), (ox + 26 * t, oy - 8, 8))
        else:
            pts = ((ox + 28 * t, oy - 15, 0), (ox + 34 * t + s * 2, oy + 6, 1), (ox + 38 * t + s * 1, oy + 38 - 12 * (abs(t) - 0.5), 0))
        chain(f, pts, 5.0, 4.2, "arm of the anemone", 4.6, step=5.0)
        orb(f, pts[-1][0], pts[-1][1] + 3, pts[-1][2], 3.4, "arm's tip")
    shape(f, ((-2, 13), (7, 12), (17, 1), (8, -10), (-2, -12)), ox + 4, oy + 12, 1.0, "clownfish", 9.0, 2.8, holes=((10, 3, 2.3),))
    shape(f, ((-15, -5), (-15, 5), (-7, 11), (-7, -10)), ox + 5, oy + 12, 1.0, "clownfish past its white band", 9.0, 2.7)
    for d in (2.5, 3.8):
        bar(f, at(ox - 12, oy + 12, 3), at(ox - 12 + 13 * math.cos(d), oy + 12 + 10 * math.sin(d), 3), 5.0, 5.0, "tail", 4.6)
    bar(f, at(ox - 4, oy + 26), at(ox + 8, oy + 25), 3.4, 3.4, "fin", 4.6)
    # hare behind the grass
    ox, oy = 58.0, -72.0
    for s in (-1.0, 1.0):
        shape(f, ((3, 0), (4, 20), (9, 36), (14, 38), (15, 20), (11, 0)), ox, oy + 10, 1.0, "long ear", 6.0, 3.0, flip=s)
    shape(f, ((-14, 10), (-17, -2), (-13, -14), (13, -14), (17, -2), (14, 10), (0, 14)), ox, oy, 1.0, "hare's face", 9.0, 3.1, holes=((-8, 2, 2.6), (8, 2, 2.6)))
    for k in range(17):
        x = -48 + 6 * k
        h = 20 + 7 * (k % 3) - (6 if 5 <= k <= 11 else -8)
        lean = 0.10 * (x / 10) + 2.0 * (-1) ** k
        chain(f, ((ox + x, oy - 34, 7), (ox + x + lean, oy - 34 + h, 9)), 4.4, 2.6, "grass", 2.6, step=5.2)
    bar(f, at(ox - 54, oy - 37), at(ox + 54, oy - 37), 4.0, 14.0, "ground", 7.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NobodyHere": (nobody_here, "Four ways to hide: a tortoise in its shell, a stick insect on a twig, a clownfish in an anemone and a hare in the grass.", "You did not see four animals. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
