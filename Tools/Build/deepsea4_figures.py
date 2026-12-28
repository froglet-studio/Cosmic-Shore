#!/usr/bin/env python3
"""Four from the deep sea: an anglerfish, a hatchetfish, a gulper eel and a dumbo octopus."""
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


def nobody_put_the_light_on(seed=0):
    """Four animals of the deep sea, two over two: an anglerfish with its lamp out in front of a great toothed mouth; a hatchetfish,
    a silver axe with great eyes and lights along its keel; a gulper eel, all jaw and whip of a tail; and a dumbo octopus with ear fins."""
    f = Figure()
    # anglerfish
    ox, oy = -44.0, 40.0
    shape(f, ((-32, 0), (-26, 18), (-8, 29), (12, 26), (24, 14), (6, 3), (4, -6), (22, -20), (4, -29), (-16, -24), (-28, -12)), ox, oy, 1.0, "round body and open jaws", 1.0, 3.6, holes=((9, 16, 4.0),))
    f.plate(at(ox + 9, oy + 16, 3), NEAR, UP, (3.4, 4.0, 3.4), "small eye")
    for i in range(5):
        t = i / 4
        chain(f, ((ox + 23 - 15 * t, oy + 12 - 8 * t, 4), (ox + 24 - 15 * t, oy + 3 - 6 * t, 4)), 2.2, 1.2, "upper tooth", 2.4, step=4.0)
        chain(f, ((ox + 21 - 15 * t, oy - 19 + 11 * t, 4), (ox + 23 - 15 * t, oy - 8 + 7 * t, 4)), 2.2, 1.2, "lower tooth", 2.4, step=4.0)
    chain(f, ((ox + 4, oy + 28, 0), (ox + 12, oy + 42, 0), (ox + 27, oy + 43, 0), (ox + 35, oy + 33, 0)), 3.0, 2.0, "rod", 2.6, step=4.4)
    orb(f, ox + 37, oy + 27, 0, 4.6, "lamp", 4.0)
    for i in range(5):
        a = math.radians(140 + 20 * i)
        chain(f, ((ox - 30, oy + 0.6 * (i - 2) * 4, 0), (ox - 32 + 20 * math.cos(a), oy + 20 * math.sin(a), 0)), 3.4, 3.0, "tail fin", 2.6, step=4.6)
    chain(f, ((ox - 12, oy - 6, 7), (ox - 20, oy - 12, 9)), 6.0, 5.0, "side fin", 3.0, step=4.4)
    # hatchetfish
    ox, oy = 50.0, 42.0
    beast(f, ox, oy, ((-22, 12), (-14, 20), (6, 24), (22, 20), (30, 12), (26, 2), (18, -14), (4, -24), (-10, -20), (-18, -4)), "body like an axe", (19, 10), 6.4, 3.5)
    f.plate(at(ox + 19, oy + 11, 4), NEAR, UP, (6.4, 5.0, 6.4), "great eye looking up")
    chain(f, ((ox - 20, oy + 10, 0), (ox - 32, oy + 9, 0)), 7.0, 5.0, "waist", 4.0, step=4.2)
    for v in (-1, 1):
        chain(f, ((ox - 33, oy + 9, 0), (ox - 46, oy + 9 + 13 * v, 0)), 5.0, 3.4, "forked tail", 3.0, step=4.4)
    for i in range(7):
        t = i / 6
        x, y = ox + 17 - 30 * t, oy - 19 - 9 * math.sin(math.pi * (0.25 + 0.6 * t))
        chain(f, ((x, y, 3), (x - 1, y - 6, 3)), 2.8, 2.0, "light along the keel", 3.0, step=3.4)
    chain(f, ((ox - 4, oy + 24, 0), (ox - 9, oy + 35, 0)), 6.0, 3.0, "fin on the back", 2.6, step=4.2)
    # gulper eel
    ox, oy = -56.0, -42.0
    shape(f, ((-2, 10), (-2, 19), (10, 25), (34, 25), (50, 19), (50, 14), (30, 16), (10, 11)), ox, oy, 1.0, "thin upper jaw", 0.0, 3.2)
    shape(f, ((-2, 10), (6, 8), (20, 0), (38, -4), (50, -2), (46, -16), (32, -26), (14, -26), (2, -14)), ox, oy, 1.0, "great loose pouch", 0.0, 3.5)
    f.plate(at(ox + 45, oy + 26, 3), NEAR, UP, (3.6, 4.0, 3.6), "tiny eye")
    chain(f, ((ox - 2, oy + 12, 0), (ox - 18, oy + 14, 0), (ox - 32, oy + 4, 0), (ox - 32, oy - 16, 0), (ox - 18, oy - 32, 0), (ox + 4, oy - 38, 0), (ox + 26, oy - 38, 0)), 9.0, 1.8, "whip of a tail", 5.0, step=5.0)
    # dumbo octopus
    ox, oy = 56.0, -44.0
    beast(f, ox, oy, ((-20, 0), (-20, 14), (-12, 26), (0, 30), (12, 26), (20, 14), (20, 0), (0, -5)), "round head", (9, 7), 5.0, 3.5)
    for s in (-1, 1):
        shape(f, ((0, -6), (12, 4), (22, 12), (24, 20), (14, 22), (2, 10)), ox + (15 if s > 0 else -15), oy + 13, 1.0, "fin like an elephant's ear", 2.0, 3.2, flip=float(s))
    for i in range(7):
        x = -18 + 6 * i
        chain(f, ((ox + x, oy - 3, 4), (ox + 1.25 * x, oy - 14, 6), (ox + 1.6 * x, oy - 23, 5), (ox + 1.9 * x, oy - 20, 4)), 5.4, 2.6, "short arm", 3.6, step=4.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NobodyPutTheLightOn": (nobody_put_the_light_on, "Four from the deep sea: an anglerfish, a hatchetfish, a gulper eel and a dumbo octopus.", "One of them brought its own. You do not want to go and see. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
