#!/usr/bin/env python3
"""Four dogs and their moods: a play bow, standing alert, cringing with its tail tucked, and rolled on its back for a belly rub."""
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




def four_dogs(seed=0):
    """Four dogs and what each is telling you, two above two, all side on facing right: come and play, chest on the ground,
    rump and tail in the air; what was that, stood tall on straight legs, ears up, tail out stiff; sorry, head low, back
    bent, tail tucked under; and rub my belly, flat on its back with four paws in the air."""
    f = Figure()

    def head(ox, oy, lean=0.0, ear="up", mouth=False):
        c, s = math.cos(lean), math.sin(lean)
        pts = [(-9, -7), (-10, 5), (-4, 10), (5, 8), (9, 3), (21, 1), (22, -5), (10, -7), (2, -9)]
        shape(f, [(c * x - s * y, s * x + c * y) for x, y in pts], ox, oy, 1.0, "head", 5.0, 3.2, holes=((c * 3 - s * 2, s * 3 + c * 2, 2.3),))
        a = {"up": ((-6, 11), (-9, 23)), "back": ((-8, 8), (-20, 6)), "down": ((-8, 7), (-15, -8))}[ear]
        p, q = [at(ox + c * x - s * y, oy + s * x + c * y, 3) for x, y in a]
        bar(f, p, q, 6.0, 4.0, "ear", 4.6)
    # play
    ox, oy = -58.0, 40.0
    shape(f, ((-30, 26), (-16, 30), (-2, 18), (14, 2), (18, -8), (8, -12), (-6, -4), (-18, 8), (-30, 12)), ox, oy, 1.0, "dog", 6.0, 3.8)
    for x in (-28, -20):
        chain(f, ((ox + x, oy + 10, 0), (ox + x - 4, oy - 6, 0), (ox + x + 1, oy - 18, 0)), 5.6, 4.4, "leg", 5.0, step=5.2)
    bar(f, at(ox + 8, oy - 17), at(ox + 38, oy - 18), 5.0, 6.0, "leg", 5.4)
    chain(f, ((ox - 32, oy + 28, 0), (ox - 38, oy + 42, 0), (ox - 32, oy + 54, 0)), 5.0, 3.4, "tail", 5.0, step=5.0)
    head(ox + 27, oy + 6, 0.25, "up")
    # alert
    ox, oy = 54.0, 40.0
    shape(f, ((-26, 14), (0, 14), (14, 20), (20, 30), (30, 26), (26, 8), (16, -4), (0, 2), (-22, 0), (-28, 6)), ox, oy, 1.0, "dog", 6.0, 3.8)
    for x, d in ((-24, -3), (-17, 2), (13, 0), (20, 1)):
        chain(f, ((ox + x, oy - 2, 0), (ox + x + d, oy - 22, 0)), 5.4, 4.4, "leg", 5.0, step=5.2)
    bar(f, at(ox - 30, oy + 12), at(ox - 46, oy + 20), 5.0, 4.4, "tail", 5.2)
    head(ox + 28, oy + 42, 0.0, "up")
    # sorry
    ox, oy = -58.0, -78.0
    shape(f, ((-28, 2), (-22, 18), (-6, 24), (10, 16), (20, 6), (16, -4), (2, 2), (-14, 0), (-20, -8)), ox, oy, 1.0, "dog", 6.0, 3.8)
    for x, d in ((-24, 6), (-16, 5), (8, 2), (15, 3)):
        chain(f, ((ox + x, oy - 6, 0), (ox + x + d, oy - 26, 0)), 5.4, 4.4, "leg", 5.0, step=5.2)
    chain(f, ((ox - 31, oy + 6, 0), (ox - 35, oy - 8, 0), (ox - 26, oy - 16, 4), (ox - 6, oy - 14, 5)), 5.0, 3.4, "tail", 5.0, step=5.0)
    head(ox + 27, oy - 4, -0.5, "back")
    # belly up
    ox, oy = 54.0, -88.0
    shape(f, ((-30, -12), (-32, 2), (-20, 10), (4, 12), (20, 8), (22, -6), (14, -13)), ox, oy, 1.0, "dog", 6.0, 3.8)
    for x, d in ((-24, -3), (-15, 5), (6, -4), (14, 4)):
        chain(f, ((ox + x, oy + 13, 0), (ox + x + d, oy + 26, 0), (ox + x + d + 7, oy + 33, 0)), 5.0, 4.0, "leg", 5.0, step=5.0)
    chain(f, ((ox - 35, oy - 10, 0), (ox - 46, oy - 14, 0)), 5.0, 3.4, "tail", 5.0, step=5.0)
    shape(f, [(x, -y) for x, y in ((-9, -7), (-10, 5), (-4, 10), (5, 8), (9, 3), (21, 1), (22, -5), (10, -7), (2, -9))], ox + 32, oy - 5, 0.95, "head", 5.0, 3.2, holes=((3, -2, 2.3),))
    bar(f, at(ox + 28, oy - 15, 2), at(ox + 25, oy - 22, 2), 6.0, 4.0, "ear", 4.6)
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SaysItWithTheTail": (four_dogs, "Four dogs and their moods: a play bow, standing alert, cringing with its tail tucked, and rolled on its back for a belly rub.", "Every one of them is talking. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
