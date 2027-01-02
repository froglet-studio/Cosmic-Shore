#!/usr/bin/env python3
"""A bear that waits for rain, and a crow with a twig."""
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


def just_add_water():
    """What a water bear does about drought, in two pictures side by side, each with its cause above: at the left a sun over it, and it is shrunk to a small wrinkled barrel with its legs drawn in; at the right rain falling, and it is plump and walking, eight stubby legs with claws and a round snout."""
    f = Figure()
    for i in range(15):                                                  # the moss it lives in
        x = -91.0 + 13.0 * i
        f.plate(at(x, -98.0 + 1.2 * math.sin(1.9 * i)), NEAR, UP, (12.4, 46.0, 14.0), "ground")
    orb(f, -58.0, 62.0, 0.0, 15.0, "sun", 3.4)
    for i in range(12):
        d = at(math.cos(TAU * i / 12), math.sin(TAU * i / 12))
        f.plate(at(-58.0, 62.0) + d * 26.0, NEAR, d, (4.4, 3.4, 12.0), "ray")
    for x, y, r in ((28.0, 78.0, 13.0), (46.0, 86.0, 17.0), (66.0, 80.0, 14.0)):
        puffs(f, x, y, 0.0, r, "cloud", 9.0)
    for k, (x, y) in enumerate(((20.0, 54.0), (36.0, 60.0), (54.0, 54.0), (72.0, 60.0), (28.0, 34.0), (46.0, 38.0), (64.0, 34.0), (82.0, 38.0), (36.0, 16.0), (56.0, 14.0), (74.0, 16.0))):
        f.plate(at(x, y), NEAR, W.unit(at(-0.14, 1.0)), (3.4, 3.4, 12.0), "rain")
    D = at(-58.0, -72.0, 4.0)                                            # dried: a barrel in folds
    for m, (x, h) in enumerate(((-17.0, 15.0), (-11.4, 22.0), (-5.8, 25.0), (0.0, 26.0), (5.8, 25.0), (11.4, 21.0), (17.0, 14.0))):
        f.plate(D + at(x, 0.0), NEAR, UP, (5.2, 24.0 - 4.0 * (m % 2), h - 3.0 * (m % 2)), "tun")
    A = at(36.0, -42.0, 4.0)                                             # awake, walking to the right: four fat rolls, each with its own legs, and a blunt round snout
    for c, h in ((-39.0, 34.0), (-18.0, 42.0), (4.0, 44.0), (26.0, 38.0)):
        for m, k in enumerate((0.84, 1.0, 0.84)):
            f.plate(A + at(c + 7.0 * (m - 1), 0.5 * h * (k - 1.0) * -0.2), NEAR, UP, (6.8, 36.0 * k, h * k), "bear")
    for x, h in ((41.0, 27.0), (47.6, 22.0), (53.6, 14.0)):
        f.plate(A + at(x, -1.0), NEAR, UP, (6.0, h, h), "snout")
    f.plate(A + at(43.0, 5.0, 14.6), NEAR, UP, (4.4, 3.0, 4.4), "eye")
    for z in (12.0, -12.0):
        for c, a in ((-41.0, -0.5), (-18.0, -0.1 if z > 0 else 0.25), (4.0, 0.12 if z > 0 else -0.2), (26.0, 0.4)):
            d = at(math.sin(a), -math.cos(a))
            P = A + at(c, -17.0, z)
            for m, w in enumerate((14.0, 12.0, 10.0)):
                f.plate(P + d * (3.0 + 7.0 * m), NEAR, d, (w, w, 6.8), "leg")
            for g in (-1.0, 0.0, 1.0):
                c1 = W.unit(d + RIGHT * 0.35 * g)
                f.plate(P + d * 22.0 + c1 * 4.0 + RIGHT * 3.0 * g, NEAR, c1, (2.2, 2.2, 8.0), "claw")
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def right_tool():
    """A New Caledonian crow at work: a dead log cut open along its length to show a tunnel in the wood with a fat grub in it, and stood on the log a crow, side on, with a long thin twig held in its bill, the twig's end down the hole and touching the grub."""
    f = Figure()
    put = f.plate                                                        # the whole scene stands higher, clear of the crystal at the bird's neck
    f.plate = lambda p, *rest: put(p + UP * 13.0, *rest)
    H = 38.0                                                             # where the hole comes up
    for i in range(16):                                                  # the log, cut open
        x = -96.0 + 12.8 * i
        for u, v in (((-106.0, -76.0), (-56.0, -30.0)) if 0.0 < x < 78.0 and abs(x - H) > 7.0 else ((-106.0, -76.0),) if abs(x - H) <= 7.0 else ((-106.0, -69.0), (-68.0, -30.0))):
            f.plate(at(x, (u + v) / 2 + 0.8 * math.sin(2.2 * i)), NEAR, UP, (12.2, 44.0 - 2.0 * (i % 2), (v - u) * 0.98), "log")
    for m, r in enumerate((9.0, 12.0, 13.0, 13.0, 12.0, 10.0)):          # the grub
        f.plate(at(10.0 + 6.0 * m, -68.0 + 1.2 * math.sin(m)), NEAR, UP, (5.2, 14.0, r), "grub")
    f.plate(at(46.4, -68.0), NEAR, UP, (5.4, 9.0, 8.0), "grub")
    C = at(-24.0, -14.0, 0.0)                                            # the crow, facing right, leaning over
    for x, b, u in ((-34.0, 8.0, 18.0), (-27.0, 5.0, 24.0), (-20.0, 3.0, 29.0), (-13.0, 2.0, 33.0), (-6.0, 2.0, 37.0), (1.0, 4.0, 41.0), (8.0, 8.0, 45.0), (15.0, 15.0, 49.0)):
        f.plate(C + at(x, (b + u) / 2), NEAR, UP, (6.7, 24.0, u - b), "crow")
    for x, b, u in ((21.6, 27.0, 54.0), (27.6, 30.0, 55.0), (33.4, 31.0, 53.0), (38.6, 33.0, 49.0)):
        f.plate(C + at(x, (b + u) / 2), NEAR, UP, (5.6, 17.0, u - b), "crow")
    f.plate(C + at(33.0, 45.0, 9.8), NEAR, UP, (4.6, 3.0, 4.6), "eye")
    for m, h in enumerate((11.0, 8.6, 6.0)):
        f.plate(C + at(45.0 + 6.4 * m, 39.0 - 1.6 * m), NEAR, UP, (6.0, 7.0 - m, h), "bill")
    for m in range(5):                                                   # wing folded, and the tail
        f.plate(C + at(-26.0 + 8.0 * m, 14.0 + 4.0 * m, 13.6), NEAR, W.unit(at(-1.0, -0.42)), (11.0 - 0.6 * abs(m - 2), 3.4, 11.0), "wing")
        f.plate(C + at(-41.0 - 6.4 * m, 10.0 - 3.0 * m), NEAR, W.unit(at(-1.0, -0.45)), (11.0, 9.0, 6.8), "tail")
    for x, z in ((-10.0, 7.0), (0.0, -7.0)):
        chain(f, ((-24.0 + x, -11.0), (-24.0 + x - 4.0, -20.0), (-24.0 + x + 2.0, -29.0)), 4.6, 4.0, "leg", 4.4, step=6.0, z=z)
    bar(f, at(30.0, 42.0, 2.0), at(46.0, -58.0, 2.0), 3.2, 3.2, "twig", 9.0)
    del f.plate
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "JustAddWater": (just_add_water, "A water bear in drought, shrunk to a barrel, and in rain, plump and walking.", "It can wait thirty years for the kettle. Each element is its own plant."),
    "RightTool": (right_tool, "A crow fishing a grub out of a log with a twig.", "It trims them to length. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
