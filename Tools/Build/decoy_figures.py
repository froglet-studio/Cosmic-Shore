#!/usr/bin/env python3
"""A plover that pretends, and a spider with her young on her back."""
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


def not_really_broken():
    """How a plover saves its eggs, in two pictures, one over the other: below, the plover on the ground dragging one wing as if it were broken, a fox close behind it with its nose out; above, the plover flying off with both wings whole and the fox left looking up."""
    f = Figure()
    def strip(y, x0, x1):
        n = int((x1 - x0) / 8.4)
        for i in range(n):
            for g in range(2):
                f.plate(at(x0 + (x1 - x0) * (i + 0.5) / n, y, 8.0 - 16.0 * g), UP, RIGHT, (15.0, 3.6, (x1 - x0) / n * 0.95), "shore")
    fox = ((-52, 26), (-42, 32), (-35, 38), (-32, 49), (-25, 40), (-17, 34), (-8, 31), (8, 32), (24, 31), (34, 26), (34, 16), (26, 13), (8, 15), (-10, 13), (-18, 17), (-26, 23), (-38, 24), (-50, 22))
    def draw_fox(X, Y, up):
        P = fox if not up else ((-46, 48), (-37, 47), (-30, 52), (-23, 62), (-19, 50), (-14, 40), (-6, 34), (8, 33), (24, 31), (34, 26), (34, 16), (26, 13), (8, 15), (-10, 13), (-19, 18), (-25, 30), (-32, 39), (-45, 43))
        shape(f, P, X, Y, 1.0, "fox", 8.0, 4.4, (), 1.0)
        for x, z, d in ((-14.0, 5.0, -8.0), (-8.0, -5.0, 2.0), (26.0, 5.0, 6.0), (30.0, -5.0, -2.0)):
            chain(f, ((X + x, Y + 17.0, z), (X + x + 0.5 * d, Y + 9.0, z), (X + x + d, Y + 2.0, z)), 5.4, 3.8, "leg", 4.6, 5.0)
        chain(f, ((X + 34.0, Y + 25.0, 0.0), (X + 44.0, Y + 20.0, 0.0), (X + 55.0, Y + 19.0, 0.0), (X + 64.0, Y + 23.0, 0.0)), 7.0, 11.0, "brush", 8.0, 5.4)
    bird = ((-20, 19), (-14, 21), (-12, 25), (-5, 28), (2, 25), (5, 18), (14, 14), (26, 11), (36, 8), (24, 4), (10, 2), (-2, 3), (-9, 9), (-12, 15))
    # below: it drags a wing
    G = -92.0
    strip(G, -100.0, 100.0)
    draw_fox(30.0, G + 2.0, False)
    X = -68.0
    shape(f, bird, X, G + 8.0, 1.25, "plover", 7.0, 4.4, (), 1.0)
    for j in range(6):                                                   # one wing let down, spread along the ground this side
        u = W.unit(at(0.35 + 0.16 * j, -0.10, 1.0 - 0.14 * j))
        f.plate(at(X + 1.0 + 5.0 * j, G + 17.0 - 1.4 * j, 10.0) + u * 14.0, W.unit(np.cross(u, at(1.0, 0.0))), u, (6.4, 2.8, 24.0), "wing")
    for j in range(3):                                                   # the other held up, flapping
        u = W.unit(at(0.5 + 0.35 * j, 1.0, -0.4))
        f.plate(at(X + 4.0 + 4.0 * j, G + 34.0, -5.0) + u * 9.0, NEAR, u, (6.0, 2.8, 16.0), "wing")
    for x in (X - 1.0, X + 5.0):
        bar(f, at(x, G + 10.0), at(x, G + 2.0), 3.0, 3.0, "leg", 6.0)
    # above: gone, and nothing wrong with it
    H = 8.0
    strip(H, -8.0, 104.0)
    draw_fox(42.0, H + 2.0, True)
    X, Y = -60.0, 58.0
    shape(f, bird, X, Y, 1.25, "plover", 6.0, 4.4, (), 1.0)
    for g in (-1.0, 1.0):
        for j in range(6):
            s = 5.0 + 7.2 * j
            c = at(X + 7.0 + 2.6 * j, Y + 22.0, 0.0) + at(0.12, 0.86, 0.5 * g) * s
            f.plate(c, W.unit(np.cross(at(1.0, -0.1), at(0.12, 0.86, 0.5 * g))), W.unit(at(0.12, 0.86, 0.5 * g)), (22.0 - 2.6 * j, 3.0, 7.0), "wing")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def all_aboard():
    """A wolf spider carrying her young, seen from above, head up: a long body in two parts, eight stout legs held out in pairs, two big eyes in front, and the hind part covered all over with a crowd of tiny spiders, each with legs of its own, two of them hanging on by the sides."""
    f = Figure()
    S = 1.0
    front = tuple((15.0 * math.cos(2.0 * math.pi * i / 14), 27.0 + 20.0 * math.sin(2.0 * math.pi * i / 14)) for i in range(14))
    shape(f, front, 0.0, 0.0, 1.0, "front", 6.0, 4.6, (), 1.0)
    for s in (-1.0, 1.0):
        for q in (-1.0, 1.0):
            f.plate(at(5.0 * s, 42.0, 8.0 * q), NEAR * q, UP, (5.4, 4.0, 5.4), "eye")
        chain(f, ((6.0 * s, 47.0, 0.0), (9.0 * s, 55.0, 2.0), (6.0 * s, 62.0, 0.0)), 4.0, 3.4, "feeler", 4.0, 4.6)
        for (x0, y0), (x1, y1), (x2, y2), (x3, y3) in (((12, 38), (34, 60), (46, 86), (42, 108)), ((15, 31), (44, 42), (70, 56), (90, 60)), ((15, 23), (44, 18), (70, 2), (90, -8)), ((12, 15), (40, -4), (58, -46), (62, -86))):
            chain(f, ((x0 * s, y0, 0.0), (x1 * s, y1, 9.0), (x2 * s, y2, 3.0), (x3 * s, y3, -5.0)), 7.0, 3.6, "leg", 5.4, 6.4)
    cy, ax, ay = -38.0, 29.0, 38.0
    hind = tuple((ax * math.cos(2.0 * math.pi * i / 20), cy + ay * math.sin(2.0 * math.pi * i / 20)) for i in range(20))
    shape(f, hind, 0.0, 0.0, 1.0, "hind", 9.0, 5.2, ((0.0, cy + 9.0, 27.0), (0.0, cy - 9.0, 27.0)), 1.0)
    spots = [(0.0, 24.0), (-14.0, 11.0), (13.0, 10.0), (0.0, -2.0), (-16.0, -9.0), (16.0, -10.0), (0.0, -24.0), (-42.0, 10.0), (43.0, -16.0)]
    for i, (x, y) in enumerate(spots):
        for q in (1.0,):                                                 # one layer: two would tangle
            z = 0.0
            c = at(x, cy + y, z)
            b = 0.5 * math.sin(2.3 * i)
            up = at(math.sin(b), math.cos(b)); side = at(math.cos(b), -math.sin(b))
            f.plate(c - up * 2.2, NEAR * q, up, (6.6, 7.0, 6.6), "young")
            f.plate(c + up * 3.0, NEAR * q, up, (4.6, 6.0, 4.6), "young")
            for s in (-1.0, 1.0):
                for k in (-0.8, 0.0, 0.8):
                    u = W.unit(side * s + up * k)
                    f.plate(c + u * 6.8 + up * 1.0, NEAR * q, u, (1.8, 2.4, 6.4), "young")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NotReallyBroken": (not_really_broken, "How a plover saves its eggs: it drags a wing before the fox, and then it flies.", "The best actor on the beach. Each element is its own plant."),
    "AllAboard": (all_aboard, "A wolf spider seen from above, her back covered with her young.", "Count them again. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
