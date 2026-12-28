#!/usr/bin/env python3
"""Four of the coral reef: a clownfish in its anemone, a sea turtle, a seahorse holding on and an octopus."""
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

def low_rent_nice_view():
    """Four of the coral reef, two over two: a clownfish among the arms of its anemone; a sea turtle swimming, seen from above; a seahorse with its tail
    round a stalk; and an octopus with its arms curling."""
    f = Figure()
    # clownfish
    ox, oy = -54.0, 58.0
    for k in range(9):
        x = -38 + 9.5 * k
        h = 27 - 0.011 * (x) ** 2 + 4 * math.sin(2.1 * k)
        chain(f, ((ox + 0.72 * x, oy - 34, 0), (ox + 0.95 * x, oy - 30 + 0.5 * h, 0), (ox + 1.12 * x + 3 * math.sin(k), oy - 32 + h, 0)), 5.6, 4.4, "anemone's arm", 4.0, step=5.0)
    chain(f, ((ox - 30, oy - 40, 0), (ox + 30, oy - 40, 0)), 8.0, 8.0, "anemone's foot", 8.0, step=6.0)
    oy += 22
    for pts, eye in ((((17, 9), (24, 7), (31, 0), (30, -5), (22, -10), (17, -11)), None), (((-6, 13), (11, 13), (11, -13), (-6, -12)), None), (((-23, 6), (-12, 12), (-12, -11), (-23, -6)), None)):
        shape(f, pts, ox, oy, 1.0, "body between white bands", 1.0, 3.2, holes=((23, 1, 3.2),))
    f.plate(at(ox + 23, oy + 1, 3), NEAR, UP, (3.0, 4.0, 3.0), "eye")
    shape(f, ((-28, 3), (-41, 13), (-42, 0), (-41, -13), (-28, -3)), ox, oy, 1.0, "round tail", 0.0, 3.4)
    chain(f, ((ox - 12, oy + 17, 0), (ox - 2, oy + 21, 0), (ox + 11, oy + 18, 0)), 6.0, 5.0, "back fin", 3.0, step=5.0)
    chain(f, ((ox + 6, oy - 3, 7), (ox - 3, oy - 7, 11)), 8.0, 7.0, "breast fin", 2.6, step=4.6)
    # turtle
    ox, oy = 52.0, 58.0
    shape(f, ((0, 27), (13, 23), (20, 10), (19, -7), (10, -22), (0, -29), (-10, -22), (-19, -7), (-20, 10), (-13, 23)), ox, oy, 1.0, "shell", 7.0, 5.2)
    beast(f, ox, oy, ((-6, 31), (-8, 40), (-3, 47), (3, 47), (8, 40), (6, 31)), "head", None, 4.0, 3.2, 3.0)
    for s in (-1, 1):
        chain(f, ((ox + s * 17, oy + 21, 0), (ox + s * 33, oy + 24, 1), (ox + s * 43, oy + 8, 2), (ox + s * 45, oy - 6, 2)), 13.0, 4.0, "long fore flipper", 3.4, step=5.0)
        chain(f, ((ox + s * 14, oy - 20, 0), (ox + s * 24, oy - 32, 1)), 9.0, 5.0, "hind flipper", 3.4, step=5.0)
    # seahorse
    ox, oy = -52.0, -70.0
    body = ((-4, 30), (3, 20), (6, 6), (2, -8), (-4, -19), (-5, -29), (2, -37), (11, -36), (13, -28), (7, -25))
    n = 22
    P = np.array(body, float)
    L = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))))
    for i in range(n):
        s = L[-1] * (i + 0.5) / n
        x, y = np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1])
        x1, y1 = np.interp(min(L[-1], s + 1), L, P[:, 0]), np.interp(min(L[-1], s + 1), L, P[:, 1])
        d = W.unit(RIGHT * (x1 - x + 1e-6) + UP * (y1 - y))
        w = 5.0 + 17.0 * math.exp(-((s - 24) / 15) ** 2)
        f.plate(at(ox + x, oy + y), W.unit(np.cross(d, NEAR)), d, (min(w, 14.0) * 0.8, w, L[-1] / n * 0.86), "ringed body")
    beast(f, ox, oy, ((-10, 34), (-10, 46), (-2, 52), (7, 49), (12, 43), (26, 40), (26, 35), (11, 35), (3, 31)), "horse's head", (3, 43), 3.4, 3.1, 3.0)
    for k in range(3):
        chain(f, ((ox - 6 + 4 * k, oy + 53, 0), (ox - 9 + 5 * k, oy + 61, 0)), 2.6, 1.6, "crown", 2.4, step=4.4)
    for k in range(4):
        chain(f, ((ox - 6, oy + 13 - 5 * k, 0), (ox - 18, oy + 16 - 6 * k, 0)), 2.4, 2.4, "back fin", 2.4, step=4.6)
    chain(f, ((ox + 22, oy - 48, 0), (ox + 17, oy - 30, -9), (ox + 24, oy - 4, -9)), 4.0, 2.4, "stalk it holds", 3.0, step=5.4)
    chain(f, ((ox + 17, oy - 30, -9), (ox + 34, oy - 12, -9)), 3.0, 2.0, "side stalk", 2.6, step=5.4)
    strip(f, ox + 4, oy - 48, w=34.0)
    # octopus
    ox, oy = 54.0, -48.0
    orb(f, ox, oy + 22, 0, 17.0, "round soft head", 5.0)
    for s in (-1, 1):
        orb(f, ox + s * 9, oy + 9, 13, 4.6, "raised eye", 3.4)
    for k in range(4):
        for s in (-1, 1):
            r = (11, 22, 33, 41)[k]
            y = (-44, -40, -28, -10)[k]
            z = (14, 8, 2, -4)[k]
            chain(f, ((ox + s * (4 + 3 * k), oy + 4, z * 0.7), (ox + s * (0.62 * r + 3), oy - 10 + 3 * k, z), (ox + s * r, oy + y + 12, z), (ox + s * (r + 6), oy + y, z), (ox + s * (r + 11), oy + y + 5, z), (ox + s * (r + 8), oy + y + 11, z)), 8.0, 2.4, "curling arm", 5.0, step=4.8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LowRentNiceView": (low_rent_nice_view, "Four of the coral reef: a clownfish in its anemone, a sea turtle, a seahorse holding on and an octopus.", "The neighbours sting, which keeps the rent down. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
