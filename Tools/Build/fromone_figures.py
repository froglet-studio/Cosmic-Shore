#!/usr/bin/env python3
"""A wolf's grandchildren, and a camel getting up."""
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


def ground(f, x0, x1, y, part="ground", rows=4, deep=22.0, wave=0.8):
    n = round((x1 - x0) / 7.2)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        for g in range(rows):
            f.plate(at(x, y + wave * math.sin(1.3 * i + 0.8 * g), deep * (0.5 - (g + 0.5) / rows) * 2 / 2 * 1.4), UP, RIGHT, (deep * 1.4 / rows * 0.92, 4.0, (x1 - x0) / n * 0.93), part)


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


def outline(spine, left, right):
    """A closed outline round a spine drawn from the top down, so far out to its left and so far to its right."""
    P = np.array(spine, float)
    a, b = [], []
    for i in range(len(P)):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        d = d / np.linalg.norm(d)
        n = np.array([d[1], -d[0]])                                      # left of the way down
        a.append(tuple(P[i] + n * left[i]))
        b.append(tuple(P[i] - n * right[i]))
    return tuple(a + b[::-1])


def arrow(f, a, b, w=5.0, part="arrow"):
    """A plain solid arrow from a to b."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 5.0, w, 3.6, part, 6.0)
    for s in (-1.0, 1.0):
        f.plate(b - d * 5.0 + e * 4.6 * s, NEAR, W.unit(d - e * 0.9 * s), (w * 0.86, 3.6, 14.0), part)


def ball(f, x, y, r, part, thick=3.0):
    shell(f, at(x, y), UP, RIGHT, NEAR, r, r, r, max(4, round(r / 1.9)), max(7, round(r * 1.05)), part, thick=thick)


def ray(f, a, b, part="light", w=2.4, gap=9.0):
    """A dashed line from a to b."""
    a, b = at(*a), at(*b)
    d = b - a
    L = float(np.linalg.norm(d))
    n = max(1, round(L / gap))
    for i in range(n):
        f.plate(a + d * (i + 0.5) / n, NEAR, W.unit(d), (w, 2.4, L / n * 0.72), part)


def from_one_wolf():
    """Where dogs came from: at the top a wolf standing side on, and under it on three lines its grandchildren, a dachshund long and low, a poodle clipped into balls and a bulldog all jaw, an arrow running down to each."""
    f = Figure()
    wolf = ((-46, 6), (-40, 11), (-35, 14), (-33, 22), (-29, 15), (-25, 13), (-16, 9), (0, 10), (16, 9), (25, 6), (33, -2), (44, -9), (47, -16), (38, -13), (26, -8), (26, -18), (23, -28), (24, -38), (17, -38), (17, -27), (14, -16), (4, -9), (-8, -10), (-13, -14), (-14, -26), (-13, -38), (-20, -38), (-21, -26), (-22, -12), (-26, -3), (-32, 3), (-44, 1))
    shape(f, wolf, 2.0, 66.0, 1.05, "wolf", 8.0, 4.6, (), 1.0)
    dachs = ((-34, 6), (-24, 12), (-19, 14), (-14, 10), (-12, 3), (0, 2), (18, 3), (26, 5), (36, 14), (37, 10), (28, -1), (26, -8), (27, -17), (20, -17), (19, -10), (4, -9), (-8, -9), (-9, -17), (-16, -17), (-17, -7), (-20, 0), (-33, 1))
    shape(f, dachs, -58.0, -30.0, 0.98, "dachshund", 7.0, 3.6, (), 1.0)
    for g in (-1.0, 1.0):
        chain(f, ((-76.0, -20.0, 5.6 * g), (-75.0, -28.0, 6.0 * g), (-76.0, -34.0, 6.0 * g)), 5.6, 6.6, "ear", 2.8, 4.0)
    # the poodle, all balls
    X, Y = 2.0, -72.0
    for x, y, r in ((-13.0, 40.0, 6.0), (-5.0, 22.0, 9.0), (19.0, 34.0, 4.6), (-10.0, -8.0, 4.6), (11.0, -8.0, 4.6)):
        orb(f, X + x, Y + y, 0.0, r, "pompom", 2.8)
    chain(f, ((X - 17.0, Y + 37.0, 0.0), (X - 25.0, Y + 35.0, 0.0), (X - 31.0, Y + 34.0, 0.0)), 5.0, 3.4, "muzzle", 4.6, 4.4)
    chain(f, ((X - 11.0, Y + 33.0, 0.0), (X - 8.0, Y + 28.0, 0.0)), 5.0, 5.0, "neck", 4.6, 4.0)
    chain(f, ((X + 2.0, Y + 18.0, 0.0), (X + 8.0, Y + 16.0, 0.0), (X + 13.0, Y + 16.0, 0.0)), 9.0, 9.0, "body", 7.0, 4.4)
    chain(f, ((X + 13.0, Y + 19.0, 0.0), (X + 16.0, Y + 25.0, 0.0), (X + 18.0, Y + 30.0, 0.0)), 2.8, 2.4, "tail", 2.8, 4.0)
    for x0, x1 in ((-9.0, -10.0), (13.0, 11.0)):
        chain(f, ((X + x0, Y + 13.0, 0.0), (X + x1, Y + 4.0, 0.0), (X + x1, Y - 3.0, 0.0)), 3.6, 3.0, "leg", 3.6, 4.4)
        f.plate(at(X + x1 - 2.0, Y - 14.5), UP, RIGHT, (6.0, 2.6, 8.0), "paw")
    bull = ((-26, 10), (-24, 18), (-18, 23), (-11, 22), (-6, 15), (4, 13), (16, 14), (22, 10), (24, 0), (22, -8), (24, -18), (16, -18), (14, -8), (4, -5), (-6, -7), (-8, -18), (-17, -18), (-17, -7), (-20, 0), (-27, 2))
    shape(f, bull, 64.0, -34.0, 1.0, "bulldog", 11.0, 4.2, (), 1.0)
    for g in (-1.0, 1.0):
        f.plate(at(50.0, -12.0, 6.0 * g), W.unit(at(-0.6, 0.8)), W.unit(at(-0.8, -0.6)), (5.0, 2.8, 6.0), "ear")
        f.plate(at(41.0, -32.0, 6.0 * g), NEAR * g, UP, (6.4, 3.0, 7.0), "jowl")
        f.plate(at(43.0, -22.0, 7.0 * g), NEAR * g, UP, (3.4, 3.0, 3.4), "eye")
    for a, b in (((-24.0, 16.0), (-46.0, -4.0)), ((28.0, 18.0), (54.0, -1.0))):
        arrow(f, at(*a), at(*b), 5.4, "arrow")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def back_end_first():
    """How a camel gets up, in three pictures from left to right: lying folded on the sand with its neck up; back legs straight and front knees still on the ground, tipped steeply forward; and standing, high over the sand, one hump on its back."""
    f = Figure()
    G = -62.0
    for i in range(30):
        x = -94.0 + 188.0 * (i + 0.5) / 30
        for g in range(4):
            f.plate(at(x, G - 4.0 + 1.8 * math.sin(0.5 * i + 1.1 * g), 24.0 - 16.0 * g), UP, RIGHT, (14.8, 4.0, 6.0), "sand")

    def torso(cx, cy, tilt):
        """The body with its hump, neck and head; turned about its middle. Gives back where a point of it went."""
        c, s = math.cos(tilt), math.sin(tilt)
        K = 0.88
        rot = lambda p: (cx + K * (c * p[0] - s * p[1]), cy + K * (s * p[0] + c * p[1]))
        back = ((-15, 9), (-8, 17), (-1, 21), (6, 17), (12, 9), (19, 6), (23, -1), (20, -9), (8, -12), (-8, -13), (-18, -11))
        neck = ((-28, -9), (-36, 0), (-38, 11), (-38, 19), (-44, 18), (-51, 19), (-52, 24), (-44, 28), (-37, 31), (-31, 28), (-29, 18), (-27, 8), (-23, 3))
        q = rot((-21.0, -2.0))
        P = [rot(p) for p in back] + [(q[0] + K * (x + 21.0), q[1] + K * (y + 2.0)) for x, y in neck]
        shape(f, P, 0.0, 0.0, 1.0, "camel", 11.0, 3.7, (), 1.0)
        for g in (-1.0, 1.0):
            f.plate(at(q[0] - 10.0, q[1] + 31.0, 3.4 * g), W.unit(at(-1.0, 0.2)), UP, (3.0, 2.4, 4.0), "ear")
        w = rot((22.0, 2.0))
        chain(f, ((w[0], w[1], 0.0), (w[0] + 4.0, w[1] - 7.0, 0.0), (w[0] + 4.0, w[1] - 14.0, 0.0)), 2.8, 3.4, "tail", 2.8, 4.0)
        return rot

    def leg(P, g):
        chain(f, [(x, y, 6.0 * g) for x, y in P], 5.0, 4.0, "leg", 4.6, 4.8)
        x, y = P[-1]
        f.plate(at(x - 2.0, y - 1.0, 6.0 * g), UP, RIGHT, (6.0, 3.0, 7.0), "foot")
    X = (-46.0, 18.0, 74.0)
    torso(X[0], G + 14.0, 0.0)
    for g in (-1.0, 1.0):
        leg(((X[0] - 12.0, G + 8.0), (X[0] - 24.0, G + 3.0), (X[0] - 12.0, G + 2.0)), 1.7 * g)
        leg(((X[0] + 14.0, G + 8.0), (X[0] + 6.0, G + 3.0), (X[0] + 20.0, G + 2.0)), 1.7 * g)
    r = torso(X[1], G + 30.0, 0.5)
    for g in (-1.0, 1.0):
        a, b = r((-14.0, -10.0)), r((15.0, -10.0))
        leg((a, (a[0] - 1.0, G + 3.0), (a[0] + 11.0, G + 2.0)), g)
        leg((b, (b[0] + 4.0, (b[1] + G) / 2 + 3.0), (b[0] + 1.0, G + 2.0)), g)
    r = torso(X[2], G + 52.0, 0.0)
    for g in (-1.0, 1.0):
        for x in (-14.0, 15.0):
            a = r((x, -9.0))
            leg((a, (a[0] + (1.0 if x < 0.0 else 4.0), G + 24.0), (a[0], G + 2.0)), g)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FromOneWolf": (from_one_wolf, "Where dogs came from: a wolf at the top, arrows down, and under it a dachshund, a poodle clipped into balls and a bulldog.", "They all still turn round before lying down. Each element is its own plant."),
    "BackEndFirst": (back_end_first, "How a camel gets up, in three pictures: folded on the sand, tipped forward with its back legs straight and its front knees down, and standing.", "Hold on, and lean the other way. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
