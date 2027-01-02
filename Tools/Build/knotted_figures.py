#!/usr/bin/env python3
"""An ear cut open, and a weaver bird's nest in three steps."""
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


def three_small_bones():
    """An ear cut open, seen from in front: at the left the big outer ear with its folds, a tunnel leading in from it to a thin slanting skin, behind the skin three small bones in a chain, the last with its foot against a snail of a tube that winds two and a half turns, and over the snail three hoops standing at right angles to one another; from the snail a nerve goes off to the right."""
    f = Figure()
    # the outer ear: a rim, an inner fold and a lobe
    rim = ((-62, -14), (-70, 2), (-74, 24), (-82, 40), (-94, 46), (-102, 36), (-103, 12), (-98, -14), (-92, -40), (-82, -56), (-70, -54), (-65, -40))
    P = [(x + 14.0, y + 6.0) for x, y in rim]
    for a, b in zip(P, P[1:]):
        bar(f, at(*a), at(*b), 7.0, 12.0, "ear", 6.4)
    chain(f, ((-75.0, 34.0, 2.0), (-80.0, 16.0, 2.0), (-75.0, -8.0, 2.0), (-68.0, -30.0, 2.0)), 4.6, 4.6, "ear", 7.0, 6.0)
    # the tunnel, a tube open at the front
    for i in range(5):
        x = -49.0 + 7.4 * i
        for k in range(5):
            a = 0.5 * math.pi + 0.55 + (2.0 * math.pi - 1.1) * k / 4
            o = UP * math.cos(a - 0.5 * math.pi) - NEAR * abs(math.sin(a - 0.5 * math.pi))
            f.plate(at(x, 1.0) + W.unit(o) * 13.0, W.unit(o), RIGHT, (10.0, 3.0, 7.0), "tunnel")
    # the drum: a slanting skin
    for i in range(6):
        f.plate(at(-17.0 + 1.6 * i, -13.0 + 5.4 * i), W.unit(at(-1.0, 0.3)), W.unit(at(0.3, 1.0)), (16.0, 2.6, 5.2), "drum")
    # hammer, anvil, stirrup
    chain(f, ((-9.0, 4.0, 0.0), (-3.0, 18.0, 0.0), (0.0, 27.0, 0.0)), 4.0, 7.6, "hammer", 6.0, 5.4)
    chain(f, ((6.0, 29.0, 0.0), (13.0, 24.0, 0.0), (16.0, 13.0, 0.0)), 8.0, 3.6, "anvil", 6.0, 5.4)
    for g in (-1.0, 1.0):
        chain(f, ((19.0, 10.0, 0.0), (24.0, 10.0 + 5.0 * g, 0.0), (30.0, 10.0 + 5.0 * g, 0.0)), 2.8, 2.8, "stirrup", 4.0, 4.4)
    f.plate(at(32.5, 10.0), RIGHT, UP, (8.0, 3.0, 15.0), "stirrup")
    # the snail
    for i in range(34):
        q = i / 33.0
        a = 2.5 + 2.0 * math.pi * 2.5 * q
        r = 27.0 * (1.0 - 0.80 * q)
        w = 11.0 * (1.0 - 0.62 * q)
        c = at(62.0 + r * math.cos(a), -20.0 + r * math.sin(a), 9.0 * q)
        f.plate(c, NEAR, W.unit(at(-math.sin(a), math.cos(a))), (w * 0.92, 7.0, max(3.0, 2.0 * math.pi * 2.5 * r / 33 * 0.95)), "snail")
    # three hoops
    for m, (c, u, v) in enumerate(((at(52.0, 42.0), RIGHT, UP), (at(70.0, 34.0, 0.0), W.unit(RIGHT * 0.5 + NEAR), UP), (at(48.0, 26.0, 2.0), RIGHT, W.unit(NEAR + UP * 0.35)))):
        n = 14
        for i in range(n):
            a = 2.0 * math.pi * i / n
            d = u * -math.sin(a) + v * math.cos(a)
            o = u * math.cos(a) + v * math.sin(a)
            f.plate(c + o * 15.0, np.cross(u, v) if m == 0 else o, d, (4.4, 4.4, 6.2), "hoop")
    for j in range(3):                                                   # the nerve
        chain(f, ((84.0, -8.0 - 6.0 * j, 0.0), (92.0, -5.0 - 5.0 * j, 0.0), (98.0, -2.0 - 5.0 * j, 0.0)), 3.6, 3.6, "nerve", 5.0, 6.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=7.0)


def ties_with_its_beak():
    """How a weaver bird makes its nest, in three pictures from left to right under one bough: first a ring of grass hung from a twig with the bird holding on in it; then the ring grown on one side into half a ball; then the whole ball closed, with a tube for a door hanging down and the bird below looking up."""
    f = Figure()
    for i in range(22):
        f.plate(at(-97.0 + 9.2 * i, 78.0 + 3.0 * math.sin(0.5 * i), 0.0), UP, RIGHT, (9.0, 9.0, 8.6), "bough")
    def bird(X, Y, g, a):
        c, s = math.cos(a), math.sin(a)
        side = ((-24, -5), (-23, 1), (-10, 4), (0, 9), (8, 12), (14, 10), (24, 5), (14, 3), (10, -5), (0, -9), (-10, -6))
        shape(f, tuple((x * c - y * s, x * s + y * c) for x, y in side), X, Y, 1.12, "bird", 4.0, 3.2, ((9.0, 6.6, 2.0),), g)
    # one: a ring
    X, Y = -68.0, 26.0
    chain(f, ((X, 74.0, 0.0), (X, Y + 25.0, 0.0)), 3.6, 3.6, "twig", 4.0, 6.0)
    for k in range(20):
        a = 2.0 * math.pi * k / 20
        for z in (-3.0, 3.0):
            f.plate(at(X + 23.0 * math.cos(a), Y + 25.0 * math.sin(a), z), at(math.cos(a), math.sin(a)), W.unit(at(-math.sin(a), math.cos(a), 0.4 * z / 3.0)), (4.6, 4.0, 7.8), "ring")
    bird(X + 3.0, Y - 10.0, 1.0, 0.5)
    # two: half a ball;  three: all of it
    for X, first, last in ((-2.0, 0, 6), (64.0, 0, 11)):
        chain(f, ((X, 74.0, 0.0), (X, Y + 27.0, 0.0)), 3.6, 3.6, "twig", 4.0, 6.0)
        for m in range(12):                                              # meridians, from the left round to the right
            if not first <= m <= last:
                continue
            b = math.pi * (m + 0.5) / 12
            for k in range(9):
                a = math.pi * (k + 0.5) / 9
                o = RIGHT * (-math.cos(b) * math.sin(a)) + NEAR * (math.sin(b) * math.sin(a)) + UP * math.cos(a)
                d = RIGHT * (-math.cos(b) * math.cos(a)) + NEAR * (math.sin(b) * math.cos(a)) - UP * math.sin(a)
                f.plate(at(X, Y) + o * 26.0, o, W.unit(d + np.cross(o, d) * (0.5 if (m + k) % 2 else -0.5)), (6.4 * max(0.35, math.sin(a)), 3.0, 8.6), "ball")
        if last > 6:
            for i in range(5):                                           # the door
                for k in range(6):
                    a = 2.0 * math.pi * k / 6
                    o = RIGHT * math.cos(a) + NEAR * math.sin(a)
                    f.plate(at(X + 14.0, Y - 24.0 - 7.0 * i) + o * 8.0, o, UP, (7.4, 2.8, 6.4), "door")
            bird(X - 14.0, -58.0, 1.0, 0.75)
        else:
            for k in range(14):                                          # the ring it began with
                a = 2.0 * math.pi * k / 14
                f.plate(at(X + 5.0, Y + 27.0 * math.sin(a), 0.0) + NEAR * (24.0 * math.cos(a)), RIGHT, W.unit(UP * math.cos(a) - NEAR * math.sin(a)), (5.0, 4.0, 10.0), "ring")
            bird(X + 12.0, Y - 42.0, 1.0, 0.95)
    lit(f, clear=12.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ThreeSmallBones": (three_small_bones, "An ear cut open: the tunnel, the drum, three small bones, the snail and the three hoops.", "The whole world, through a door as wide as a pea. Each element is its own plant."),
    "TiesWithItsBeak": (ties_with_its_beak, "A weaver bird's nest three times: a ring of grass, half a ball, and the whole of it with a door.", "It begins with one knot. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
