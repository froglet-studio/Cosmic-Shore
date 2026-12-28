#!/usr/bin/env python3
"""Two eclipses, the lands coming apart, and an eye."""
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


def three_in_a_line():
    """The two eclipses, one over the other: above, the sun, the moon and the world in a line, the moon's shadow coming to a point on the world; below, the sun, the world and the moon, the moon inside the world's wide shadow."""
    f = Figure()

    def sun(y):
        ball(f, -64.0, y, 19.0, "sun")
        for i in range(14):
            a = TAU * i / 14
            u = at(math.cos(a), math.sin(a))
            f.plate(at(-64.0, y) + u * 26.5, NEAR, u, (3.2, 3.0, 7.0), "flame")

    def shade(x0, y, r0, x1, r1, m):
        """The dark side: solid bars down both edges and slats across."""
        for s in (-1.0, 1.0):
            chain(f, ((x0, y + s * r0, 0.0), (x1, y + s * r1, 0.0)), 2.8, 2.8, "shade", 2.8, 5.4)
        for i in range(1, m):
            q = i / m
            r = r0 + (r1 - r0) * q
            if r > 1.8:
                bar(f, at(x0 + (x1 - x0) * q, y - r), at(x0 + (x1 - x0) * q, y + r), 1.8, 2.0, "slat", 6.0)

    def lands(x, y, r):
        """Two proud patches on the near side, so the world is not just a ball."""
        for a, b, w in ((0.35, 0.5, 6.4), (0.1, 0.3, 6.0), (-0.35, 0.35, 5.0), (0.3, -0.45, 6.0), (-0.1, -0.6, 5.0), (-0.45, -0.3, 4.4)):
            o = W.unit(at(math.sin(b) * math.cos(a), math.sin(a), math.cos(b) * math.cos(a)))
            f.plate(at(x, y) + o * (r + 2.2), o, UP, (w * 1.25, 4.4, w * 1.25), "land")
    Y = 54.0
    sun(Y)
    ball(f, 10.0, Y, 6.6, "moon")
    ball(f, 66.0, Y, 17.0, "world")
    lands(66.0, Y, 17.0)
    for s in (-1.0, 1.0):
        ray(f, (-56.0, Y + 17.5 * s, 0.0), (9.0, Y + 7.6 * s, 0.0))
    shade(14.0, Y, 6.4, 47.0, 1.6, 6)
    Y = -54.0
    sun(Y)
    ball(f, 10.0, Y, 17.0, "world")
    lands(10.0, Y, 17.0)
    ball(f, 70.0, Y, 6.6, "moon")
    for s in (-1.0, 1.0):
        ray(f, (-56.0, Y + 19.0 * s, 0.0), (3.0, Y + 18.0 * s, 0.0))
    shade(17.0, Y, 16.6, 92.0, 11.0, 11)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


NORTH = ((-168, 66), (-125, 70), (-92, 74), (-78, 66), (-62, 58), (-56, 50), (-70, 44), (-80, 30), (-81, 25), (-90, 29), (-97, 22), (-88, 16), (-78, 8), (-92, 13), (-106, 20), (-115, 30), (-124, 42), (-132, 56), (-152, 59))
SOUTH = ((-78, 8), (-60, 9), (-50, 0), (-35, -6), (-40, -22), (-55, -35), (-66, -50), (-73, -54), (-73, -35), (-71, -18), (-81, -5))
AFRICA = ((-17, 15), (-10, 30), (-2, 35), (11, 36), (32, 31), (43, 11), (51, 11), (40, -5), (35, -22), (27, -34), (18, -34), (12, -16), (9, 4), (-8, 5))
ASIA = ((-9, 37), (-9, 43), (0, 49), (8, 55), (5, 61), (18, 70), (40, 67), (70, 73), (105, 77), (140, 73), (178, 67), (160, 59), (142, 54), (130, 42), (121, 38), (121, 28), (108, 18), (103, 3), (98, 13), (90, 22), (79, 8), (72, 19), (60, 25), (57, 17), (45, 13), (35, 32), (28, 38), (14, 40), (3, 42))
AUSTRAL = ((114, -22), (130, -12), (142, -11), (153, -27), (149, -38), (138, -34), (116, -35))
ICE = ((-62, -66), (0, -70), (60, -67), (140, -67), (165, -73), (150, -84), (-60, -84), (-110, -78))


def once_one_land():
    """How the lands came apart, in two maps, one over the other: above, all of them pushed together in one great land with sea all round; below, the same pieces where they are today, the ocean open between them."""
    f = Figure()
    K = 0.50

    def place(poly, y, dx=0.0, dy=0.0, turn=0.0, k=1.0):
        P = np.array(poly, float)
        c = P.mean(0)
        r = np.array([[math.cos(turn), -math.sin(turn)], [math.sin(turn), math.cos(turn)]])
        P = ((P - c) * k @ r.T + c + np.array([dx - 6.0, dy])) * np.array([0.465, K])
        shape(f, tuple(tuple(p) for p in P), 0.0, y, 1.0, "land", 7.0, 4.2, (), 1.0)

    def edge(y):
        for i in range(58):                                              # the edge of the map
            a = TAU * i / 58
            x, z = 92.0 * math.cos(a), 47.0 * math.sin(a)
            f.plate(at(x, y + z), NEAR, W.unit(at(-92.0 * math.sin(a), 47.0 * math.cos(a))), (3.0, 3.0, TAU * math.hypot(92.0 * math.sin(a), 47.0 * math.cos(a)) / 58 * 0.96), "edge")
    Y = 56.0
    edge(Y)
    place(AFRICA, Y, -14.0, 0.0)
    place(SOUTH, Y, 29.0, 0.0, 0.42)
    place(NORTH, Y, 42.0, -4.0, -0.30)
    place(ASIA, Y, -16.0, 6.0, 0.0)
    place(AUSTRAL, Y, -62.0, -36.0, 0.4)
    place(((-20, -46), (10, -50), (40, -44), (52, -58), (30, -74), (-6, -72), (-26, -60)), Y, 0.0, 0.0)
    Y = -56.0
    edge(Y)
    for p in (NORTH, SOUTH, AFRICA, ASIA, AUSTRAL):
        place(p, Y)
    place(ICE, Y, 0.0, -2.0, 0.0, 0.8)
    place(((-52, 82), (-24, 80), (-24, 70), (-44, 61), (-53, 68)), Y)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def far_and_near():
    """How an eye sees far and near, in two pictures, one over the other: above, light from a tree far away, the lens in the eye pulled thin; below, light from a flower close by, the lens gone fat, and in both the light meets at the back of the eye."""
    f = Figure()

    def eye(y, fat):
        cx, R = 54.0, 34.0
        n = 40
        for i in range(n):                                               # the wall, cut through
            a = TAU * (i + 0.5) / n
            if abs(abs(a - math.pi)) < 0.46:
                continue
            o = at(math.cos(a), math.sin(a))
            f.plate(at(cx, y) + o * R, o, np.cross(NEAR, o), (15.0, 4.0, TAU * R / n * 1.0), "wall")
        for i in range(7):                                               # the clear bulge in front
            a = math.pi + (i - 3) * 0.24
            o = at(math.cos(a), math.sin(a))
            f.plate(at(cx - 16.0, y) + o * 21.0, o, np.cross(NEAR, o), (11.0, 2.8, 5.0), "window")
        h, w = (15.0, 4.6) if not fat else (12.5, 10.5)
        lens = tuple((w * math.cos(TAU * i / 14), h * math.sin(TAU * i / 14)) for i in range(14))
        shape(f, lens, cx - 21.0, y, 1.0, "lens", 12.0, 4.0, (), 1.0)
        for s in (-1.0, 1.0):                                            # the cords that hold it
            bar(f, at(cx - 21.0, y + s * (h + 1.5)), at(cx - 23.0, y + s * 26.0), 3.0, 4.0, "cord", 4.0)
        for i in range(5):                                               # and the nerve out of the back
            f.plate(at(cx + 34.0 + 3.6 + 0.8 * i, y - 9.0 - 3.6 * i), NEAR, W.unit(at(0.35, -1.0)), (9.0, 8.0, 3.8), "nerve")
        return cx - 21.0 - w, cx - 21.0 + w, cx + R - 3.0
    Y = 56.0
    a, b, c = eye(Y, False)
    for s in (-1.0, 0.0, 1.0):
        ray(f, (-52.0, Y + 9.0 * s, 0.0), (a - 2.0, Y + 8.0 * s, 0.0))
        ray(f, (b + 2.0, Y + 7.0 * s, 0.0), (c, Y, 0.0))
    x = -76.0                                                            # a small tree, far off
    bar(f, at(x, Y - 22.0), at(x, Y - 2.0), 4.0, 4.0, "trunk", 5.0)
    orb(f, x, Y + 9.0, 0.0, 13.0, "crown", 3.4)
    bar(f, at(x - 14.0, Y - 23.0), at(x + 14.0, Y - 23.0), 6.0, 3.0, "ground", 6.0)
    Y = -56.0
    a, b, c = eye(Y, True)
    x = -44.0                                                            # a flower right in front of it
    for s in (-1.0, 0.0, 1.0):
        ray(f, (x + 15.0, Y + 2.6 * s, 0.0), (a - 2.0, Y + 9.0 * s, 0.0))
        ray(f, (b + 2.0, Y + 8.0 * s, 0.0), (c, Y, 0.0))
    orb(f, x, Y, 0.0, 6.0, "heart", 3.0)
    for i in range(9):
        o = at(math.cos(TAU * i / 9), math.sin(TAU * i / 9))
        f.plate(at(x, Y) + o * 14.0, NEAR, o, (8.4, 3.2, 13.0), "petal")
    chain(f, ((x, Y - 21.0, 0.0), (x + 2.0, Y - 34.0, 0.0), (x - 2.0, Y - 46.0, 0.0)), 3.6, 3.6, "stalk", 3.6, 5.4)
    for s in (-1.0, 1.0):
        f.plate(at(x + 8.0 * s, Y - 34.0 - 2.0 * s), NEAR, W.unit(at(s, 0.55)), (6.4, 2.8, 14.0), "leaf")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ThreeInALine": (three_in_a_line, "The two eclipses: the moon's shadow coming to a point on the world, and below it the moon inside the world's wide shadow.", "It only happens when nobody steps aside. Each element is its own plant."),
    "OnceOneLand": (once_one_land, "How the lands came apart, in two maps: all of them pushed together with sea all round, and the same pieces where they are today.", "They are still moving. So are you. Each element is its own plant."),
    "FarAndNear": (far_and_near, "How an eye sees far and near: light from a distant tree through a thin lens, and light from a close flower through a fat one.", "You did it just now, to read this. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
