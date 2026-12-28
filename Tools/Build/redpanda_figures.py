#!/usr/bin/env python3
"""A red panda standing on its hind legs with its arms in the air."""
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


def stands_up_tall(seed=0):
    """A red panda making itself big: upright on its hind legs, face on, both arms thrown up over its head with the claws
    out; a broad masked face with big pointed ears, a round belly and a long thick ringed tail curling out to one side."""
    f = Figure()
    head = ((0, 26), (14, 26), (20, 31), (24, 40), (32, 46), (41, 44), (45, 35), (42, 23), (45, 10), (44, -2), (34, -12), (18, -18), (0, -20), (-18, -18), (-34, -12), (-44, -2), (-45, 10), (-42, 23), (-45, 35), (-41, 44), (-32, 46), (-24, 40), (-20, 31), (-14, 26))
    hx, hy = 0.0, 56.0
    shape(f, head, hx, hy, 1.0, "head", 9.0, 4.4, holes=((-16, 7, 5.6), (16, 7, 5.6), (-33, 33, 5.4), (33, 33, 5.4), (-29, -4, 3.6), (29, -4, 3.6), (-25, -9, 3.0), (25, -9, 3.0)))
    for g in (-1.0, 1.0):                                                 # white brows, cheeks and the dark tear lines beside the nose
        for x, y, a, w, l in ((14, 18, 0.25, 5.0, 11.0), (37, 1, -1.2, 8.0, 12.0), (8, -9, -0.9, 7.0, 10.0)):
            f.plate(at(hx + g * x, hy + y, 15.0), NEAR, W.unit(at(g * math.cos(a), math.sin(a))), (w, 3.4, l), "white patch")
        for k in range(3):
            f.plate(at(hx + g * 22.0, hy - 8.0 - 3.6 * k, 14.0), NEAR, W.unit(at(g, 0.15 - 0.25 * k)), (1.3, 1.6, 17.0), "whisker")
    f.plate(at(hx, hy - 1.0, 17.5), NEAR, RIGHT, (5.0, 5.0, 8.4), "nose")
    # body: a pear, dark in front
    body = ((-20, 30), (-26, 14), (-32, -8), (-36, -34), (-34, -56), (-24, -70), (-8, -74), (8, -74), (24, -70), (34, -56), (36, -34), (32, -8), (26, 14), (20, 30), (0, 33))
    shape(f, body, 0.0, 0.0, 1.0, "body", 12.0, 5.0)
    for g in (-1.0, 1.0):
        # arms up and out, three flat bands wide, paws open
        P = ((22.0, 20.0), (50.0, 26.0), (68.0, 46.0), (70.0, 76.0))
        for off in (-4.6, 4.6):
            chain(f, [(g * (x + off * (0.2 if i < 1 else 0.7)), y - off * (0.9 if i < 2 else 0.35), 0.0) for i, (x, y) in enumerate(P)], 9.0, 9.0, "arm", 11.0, step=6.2)
        for i in range(5):
            a = math.radians(-48 + 24 * i)
            d = at(g * math.sin(a), math.cos(a))
            f.plate(at(g * 70.0, 81.0) + d * 8.0, NEAR, d, (5.0, 8.0, 9.0), "paw")
            f.plate(at(g * 70.0, 81.0) + d * 16.5, NEAR, d, (2.0, 3.0, 7.6), "claw")
        f.plate(at(g * 70.0, 83.0, 0.0), NEAR, UP, (11.0, 9.0, 9.0), "paw")
        for x, w in ((14.0, 9.0), (22.0, 9.0), (30.0, 9.0)):              # hind feet, flat on the ground
            f.plate(at(g * x, -80.0, 5.0), NEAR, UP, (w - 0.6, 20.0, 9.0), "foot")
            f.plate(at(g * x, -86.0, 15.0), NEAR, UP, (2.0, 7.0, 5.0), "claw")
    # the tail: fat rings, every other one a size smaller, out to the right and up at the end
    T = [(34.0, -58.0), (50.0, -66.0), (67.0, -67.0), (83.0, -60.0), (95.0, -46.0), (100.0, -28.0), (97.0, -10.0), (87.0, 6.0)]
    n = 17
    for m in range(n):
        q = (m + 0.5) / n * (len(T) - 1)
        i = min(int(q), len(T) - 2)
        c = at(T[i][0] + (T[i + 1][0] - T[i][0]) * (q - i), T[i][1] + (T[i + 1][1] - T[i][1]) * (q - i), -4.0)
        d = W.unit(at(T[i + 1][0] - T[i][0], T[i + 1][1] - T[i][1]))
        s = W.unit(np.cross(d, NEAR))
        r = 15.0 * (1.0 - 0.5 * max(0.0, m / n - 0.7) / 0.3)
        if m % 2:
            f.plate(c, NEAR, d, (1.1 * r, 1.1 * r, 6.0), "tail dark ring")
            continue
        for k in range(8):
            a = TAU * k / 8
            o = s * math.cos(a) + NEAR * math.sin(a)
            f.plate(c + o * r, o, d, (0.78 * r, 3.0, 6.8), "tail ring")
    for m in range(20):                                                   # a mossy bough to stand on
        f.plate(at(-76.0 + 7.6 * m, -91.0 - 0.02 * m * m, 4.0), UP, RIGHT, (30.0, 6.0, 7.2), "bough")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "StandsUpTall": (stands_up_tall, "A red panda standing on its hind legs with its arms in the air.", "This is it being as frightening as it can. Do try to look worried. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
