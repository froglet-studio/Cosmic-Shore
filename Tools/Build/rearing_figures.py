#!/usr/bin/env python3
"""Lessons on a wall: the ages of a kangaroo, a penguin and a moss."""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from lifetimes_figures import Wall
from margin_figures import P, body
from plains_figures import hose
from nursery_figures import lit, shell
from wild_figures import ROOM, UP
import world as W

np = W.np


def at(x, y, z=0.0):
    return RIGHT * x + UP * y + NEAR * z


def shape(c, side, ox, oy, k, part, deep=6.0, step=4.7, holes=(), flip=1.0):
    """An outline on the chart at (ox, oy), k times its own size: tiles on both faces, a bright bar along every side."""
    f = c.f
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
        return s and near > 4.4, near
    for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 8.0))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(c.at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), c.N, W.unit(RIGHT * (x1 - x0) + c.V * (y1 - y0)), (4.2, 6.0, L / n * 0.93), part)
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    for i in range(int(min(xs) / step) - 1, int(max(xs) / step) + 2):
        for j in range(int(min(ys) / step) - 1, int(max(ys) / step) + 2):
            x, y = step * (i + 0.5), step * (j + 0.5)
            ok, near = within(x, y)
            if not ok or any(math.hypot(x - ox - flip * k * a, y - oy - k * b) < r for a, b, r in holes):
                continue
            for g in (-1.0, 1.0):
                f.plate(c.at(x, y, g * (2.6 + deep * min(1.0, near / 14.0))), c.N * g, c.V, (step * 0.94, 2.6, step * 0.94), part)


ROO = [(-6, 26), (-3, 33), (-5, 46), (-1, 48), (2, 37), (5, 47), (9, 45), (6, 33), (15, 28), (20, 22), (18, 18), (8, 18), (6, 10), (14, 2), (19, -4), (16, -7), (6, 0), (6, -10), (3, -22), (-4, -30), (14, -34), (22, -34), (22, -38), (-12, -38), (-14, -30), (-24, -34), (-42, -38), (-58, -37), (-58, -34), (-42, -31), (-26, -22), (-24, -8), (-16, 8)]
LEAP = [(30, 28), (30, 36), (24, 48), (28, 50), (34, 40), (36, 50), (40, 49), (40, 36), (50, 32), (55, 26), (53, 22), (42, 22), (36, 14), (40, 4), (44, -2), (41, -5), (32, 2), (24, 0), (12, -8), (0, -22), (-18, -36), (-22, -34), (-10, -14), (-14, 0), (-30, 6), (-48, 16), (-64, 28), (-62, 32), (-44, 24), (-26, 18), (-8, 20), (12, 24)]


def kangaroo_ages():
    """The ages of a kangaroo in a ring: a newborn no bigger than a bean climbing hand over hand up its mother's fur, a joey looking out of the pouch, a young one on its own feet with its head still in the pouch for milk, and one grown and in full leap, a bent arrow from each to the next."""
    f = Figure()
    c = Wall(f)
    c.ring((58.0, -26.0, -112.0, 150.0), 22.0, R=84.0)
    X, V, N = c.at, c.V, c.N
    # the bean, much enlarged, on the fur
    x, y = 0.0, 96.0
    body(f, [X(x - 21.0, y - 13.0, 4.0), X(x - 16.0, y + 2.0, 6.0), X(x - 2.0, y + 12.0, 7.0), X(x + 14.0, y + 14.0, 7.0), X(x + 24.0, y + 8.0, 6.0)], [3.0, 9.0, 11.6, 11.6, 6.0], [3.0, 8.0, 10.0, 10.0, 6.0], 11, 13, "newborn", thick=2.8, skip=lambda p: float((p - X(x, y)) @ N) > 6.0 and math.hypot(float((p - X(x + 15.0, y + 17.0)) @ RIGHT), float((p - X(x + 15.0, y + 17.0)) @ V)) < 3.6)
    for g in (0.0, 1.0):                                         # strong arms, paddles for hind legs
        string(f, [X(x + 8.0 - 8.0 * g, y + 6.0, 8.0), X(x + 14.0 - 12.0 * g, y - 6.0, 10.0), X(x + 24.0 - 14.0 * g, y - 10.0, 5.0)], [5.4, 5.0, 4.6], 0.9, "arm", step=5.0)
    string(f, [X(x - 14.0, y - 4.0, 6.0), X(x - 8.0, y - 13.0, 6.0)], [4.6, 4.0], 0.9, "arm", step=5.0)
    for i in range(11):                                          # fur
        for j in range(3):
            px, py = x - 40.0 + 8.0 * i + 4.0 * (j % 2), y - 14.0 - 9.0 * j
            f.plate(X(px, py, 0.6 * math.sin(i)), N, W.unit(V + RIGHT * (0.35 + 0.12 * math.sin(2.1 * i + j))), (4.0, 2.6, 13.0), "fur")
    # the joey in the pouch
    shape(c, ROO, 100.0, 2.0, 1.12, "mother", deep=8.0, holes=((9.0, 27.0, 3.4),), flip=-1.0)
    px, py = 84.0, -8.0
    head = [(-19, -2), (-17, 4), (-8, 9), (-6, 24), (-1, 25), (1, 11), (6, 11), (9, 25), (14, 22), (10, 6), (10, -6), (-4, -8)]
    shape(c, head, px, py, 1.15, "joey", deep=4.0, holes=((-3.0, 2.0, 3.0),))
    for g in (-1.0, 1.0):                                        # the lip of the pouch
        string(f, [X(px - 14.0, py - 13.0, g * 11.0), X(px + 2.0, py - 19.0, g * 14.0), X(px + 18.0, py - 13.0, g * 14.0)], [5.0, 5.4, 5.0], 0.8, "pouch", step=6.0)
    # milk
    shape(c, ROO, 12.0, -92.0, 1.0, "mother", deep=7.0, holes=((9.0, 27.0, 3.2),), flip=-1.0)
    calf = [(20, 2), (18, 9), (10, 10), (2, 4), (-8, 4), (-20, -4), (-26, -14), (-40, -26), (-39, -29), (-24, -22), (-20, -30), (-4, -30), (-4, -27), (-13, -26), (-10, -18), (2, -12), (4, -20), (8, -20), (7, -10), (12, -2)]
    shape(c, calf, -30.0, -100.0, 1.0, "young", deep=5.0)
    # full grown
    shape(c, LEAP, -100.0, -2.0, 1.0, "grown", deep=8.0, holes=((44.0, 31.0, 3.4),))
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def penguin_ages():
    """The ages of an emperor penguin in a ring: two that bow to each other on the ice, a father alone in the snow with the egg on his feet, a grey ball of a chick on its parent's feet with its beak up for food, and a grown one diving with a string of bubbles behind it, a bent arrow from each to the next."""
    f = Figure()
    c = Wall(f)
    c.ring((52.0, -34.0, -122.0, 142.0), 20.0, R=80.0)
    X, V, N = c.at, c.V, c.N

    def bird(x, y, H, s, bow=0.0, part="penguin", up=None, wing=0.35, feet=True):
        """x, y its middle, H its height, s the way it faces, bow how far its head hangs."""
        u = up if up is not None else V
        d = W.unit(np.cross(N, u)) * -s
        o = X(x, y)
        hs = [H * k for k in (0.07, 0.17, 0.215, 0.20, 0.145, 0.085)]
        ws = [h * 0.86 for h in hs]
        neck = o + u * H * 0.33 + d * H * 0.05
        body(f, [o - u * H * 0.44 - d * H * 0.06, o - u * H * 0.32 - d * H * 0.01, o - u * H * 0.12 + d * H * 0.02, o + u * H * 0.08 + d * H * 0.01, o + u * H * 0.24, neck], hs, ws, max(7, int(H / 6.4)), 14, part, thick=2.8)
        h = neck + W.unit(u * (1.0 - bow) + d * (0.35 + bow)) * H * 0.09
        look = W.unit(d - u * bow * 1.1 + u * 0.16)
        n = np.cross(look, N)
        eye = h + look * H * 0.02 + u * H * 0.015
        shell(f, h, look, W.unit(np.cross(look, N)), N, H * 0.125, H * 0.098, H * 0.092, 6, 11, "head", thick=2.6, skip=lambda p: math.hypot(float((p - eye) @ look), float((p - eye) @ n)) < 2.7)
        string(f, [h + look * H * 0.12, h + look * H * 0.21, h + look * H * 0.31 - u * H * 0.03], [5.4, 4.4, 2.6], 0.8, "beak", step=5.0)
        for g in (-1.0, 1.0):                                    # its flippers
            a = o + u * H * 0.17 + N * g * H * 0.215 - d * H * 0.02
            string(f, [a, a - u * H * 0.18 + N * g * H * wing * 0.16 - d * H * 0.12, a - u * H * 0.33 + N * g * H * wing * 0.12 - d * H * 0.27], [H * 0.13, H * 0.14, H * 0.07], 0.3, "flipper", step=6.4)
            if feet:
                for k in (-0.5, 0.0, 0.5):
                    f.plate(o - u * H * 0.49 + d * H * 0.09 + N * (g * H * 0.09 + k * 6.4), u, W.unit(d + N * k * 0.5), (4.6, 3.4, H * 0.13), "foot")
        return o, u, d
    # the bow
    bird(-27.0, 106.0, 70.0, -1.0, bow=0.35)
    bird(27.0, 106.0, 70.0, 1.0, bow=0.35)
    # the egg
    o, u, d = bird(112.0, 8.0, 86.0, -1.0, bow=0.5)
    shell(f, o - u * 33.0 + d * 21.0, u, d, N, 13.0, 9.6, 9.6, 7, 12, "egg", thick=2.8)
    string(f, [o - u * 12.0 + d * 19.0, o - u * 19.0 + d * 27.0, o - u * 27.0 + d * 31.0], [12.0, 12.0, 8.0], 0.4, "fold", step=5.4)
    # the chick
    o, u, d = bird(10.0, -94.0, 82.0, -1.0, bow=0.72)
    q = o - u * 24.0 + d * 32.0
    shell(f, q, u, d, N, 17.0, 13.0, 13.0, 8, 15, "chick", thick=3.0)
    h = q + u * 20.0 + d * 1.0
    shell(f, h, u, d, N, 9.0, 9.0, 9.0, 6, 11, "chick", thick=2.8, skip=lambda p: math.hypot(float((p - h) @ d) + 1.0, float((p - h) @ u) - 1.0) < 3.0)
    string(f, [h + u * 6.0 - d * 3.0, h + u * 14.0 - d * 6.0], [4.4, 2.6], 0.8, "beak", step=4.4)
    for g in (-1.0, 1.0):
        string(f, [q + u * 6.0 + N * g * 13.0, q - u * 4.0 + N * g * 19.0], [6.0, 4.0], 0.4, "flipper", step=5.4)
        f.plate(q - u * 17.6 + N * g * 6.0 + d * 4.0, u, d, (6.0, 3.0, 9.0), "foot")
    # the dive
    t = W.unit(-V * 0.72 - RIGHT * 0.5)
    bird(-108.0, 0.0, 84.0, 1.0, bow=-0.9, up=t, wing=1.6, feet=False)
    for g in (-1.0, 1.0):
        string(f, [X(-108.0, 0.0) - t * 36.0 + N * g * 6.0, X(-108.0, 0.0) - t * 50.0 + N * g * 8.0], [6.0, 4.6], 0.5, "foot", step=6.0)
    for k in range(9):
        a = X(-108.0, 0.0) - t * (54.0 + 5.4 * k) + np.cross(t, N) * 7.0 * math.sin(2.2 * k)
        r = 2.4 + 0.24 * k
        for g in (-1.0, 1.0):
            f.plate(a + N * g * r * 0.6, N * g, V, (r * 1.7, 2.4, r * 1.7), "bubble")
    # ice under the three that stand
    for cx, cy, half in ((0.0, 68.0, 42.0), (112.0, -37.0, 32.0), (22.0, -137.0, 46.0)):
        n = int(half * 2 / 9.0)
        for k in range(n):
            px = cx - half + 9.0 * (k + 0.5)
            for z in (-14.0, 0.0, 14.0):
                f.plate(X(px, cy - 1.2 * ((k + int(z)) % 2), z), V, RIGHT, (12.6, 4.0, 8.4), "ice")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def moss_ages():
    """The ages of a moss in a ring: one round spore splitting its coat, a green thread that branches along the ground with a bud on it, a leafy shoot like a small fir with a cup at its top, and the same shoot with a tall wire and a capsule at the end of it, its lid off and the dust flying, a bent arrow from each to the next."""
    f = Figure()
    c = Wall(f)
    c.ring((66.0, -20.0, -110.0, 150.0), 26.0, R=82.0)
    X, V, N = c.at, c.V, c.N
    # the spore
    o = X(0.0, 98.0, 4.0)
    shell(f, o, V, RIGHT, N, 17.0, 17.0, 17.0, 8, 17, "spore", thick=3.0, skip=lambda p: abs(float((p - o) @ RIGHT) - 5.0 * math.sin(float((p - o) @ V) * 0.3)) < 3.4 and float((p - o) @ V) > -4.0)
    for k in range(30):                                          # it is covered in little warts
        h = 1.0 - 2.0 * (k + 0.5) / 30
        b = k * math.pi * (3.0 - math.sqrt(5.0))
        u = (RIGHT * math.cos(b) + N * math.sin(b)) * math.sqrt(1.0 - h * h) + V * h
        f.plate(o + u * 20.4, u, W.unit(np.cross(u, V + N * 0.2)), (4.0, 4.4, 4.0), "wart")
    hose(f, [o + V * 14.0, o + V * 27.0 + RIGHT * 4.0, o + V * 34.0 + RIGHT * 17.0], 5.0, 4.4, 4, "thread", around=7)
    # the thread
    def thread(way, r=5.0):
        string(f, way, [r] * len(way), 0.95, "thread", step=8.4)
    y0 = -12.0
    thread([X(56.0, y0), X(80.0, y0 + 5.0), X(106.0, y0 - 2.0), X(136.0, y0 + 3.0)], 6.0)
    for px, way in ((68.0, ((0, 6), (-3, 22), (-14, 40))), (86.0, ((0, 7), (3, 28), (-2, 50), (6, 68))), (87.0, ((-8, 34), (-18, 44), (-20, 56))), (91.0, ((2, 34), (12, 46), (14, 58))), (124.0, ((0, 5), (4, 20), (16, 36))), (76.0, ((0, -3), (4, -18), (-2, -36))), (106.0, ((0, -7), (-5, -20), (4, -32))), (126.0, ((0, -4), (6, -18), (2, -30)))):
        thread([X(px + a, y0 + b) for a, b in way], 4.2)
    b0 = X(107.0, y0 + 16.0)                                     # the bud
    shell(f, b0, V, RIGHT, N, 13.0, 8.0, 8.0, 6, 9, "bud", thick=3.0)

    def shoot(x, y, L, wide):
        """A leafy shoot from its foot: whorls of pointed leaves on a stem."""
        string(f, [X(x, y), X(x + 1.0, y + L * 0.5), X(x, y + L)], [4.6, 4.4, 4.0], 0.95, "stem", step=7.0)
        m = int(L / 9.4)
        for i in range(m):
            q = (i + 0.8) / m
            r = wide * (1.0 - 0.34 * q)
            for k in range(5):
                a = TAU * (k + 0.5 * (i % 2)) / 5 + 0.2
                u = RIGHT * math.cos(a) + N * math.sin(a)
                p = X(x, y + L * q) + u * 3.4
                string(f, [p, p + u * r * 0.55 + V * r * 0.42, p + u * r * 0.86 + V * r * 0.92], [4.4, 4.0, 2.0], 0.4, "leaf", step=6.4)

    def ground(x, y, half):
        """A low cushion of earth and old moss that a shoot stands in."""
        n = int(half * 2 / 8.0)
        for k in range(n):
            px = x - half + 8.0 * (k + 0.5)
            top = 6.0 * (1.0 - ((px - x) / half) ** 2)
            for z in (-10.0, 0.0, 10.0):
                f.plate(X(px, y + top - 0.2 * abs(z), z), W.unit(V - RIGHT * (px - x) / half * 0.4 + N * z * 0.02), RIGHT, (9.0, 6.0, 7.4), "earth")
            if k % 2:
                string(f, [X(px, y + top - 4.0), X(px + 3.0 * math.sin(k), y - 16.0)], [2.6, 2.0], 0.9, "root", step=6.0)
    # the leafy shoots, one with a splash cup, one with a tuft
    shoot(-22.0, -134.0, 62.0, 18.0)
    ground(3.0, -141.0, 52.0)
    shoot(28.0, -134.0, 48.0, 17.0)
    for r, h, m in ((5.0, 0.0, 6), (11.0, 3.0, 10), (17.0, 9.0, 14)):
        for k in range(m):
            b = TAU * k / m
            u = RIGHT * math.cos(b) + N * math.sin(b)
            f.plate(X(28.0, -80.0 + h) + u * r, W.unit(V - u * 0.6), W.unit(u + V * 0.6), (TAU * r / m * 0.84, 2.8, 7.4), "cup")
    # the capsule
    shoot(-104.0, -52.0, 40.0, 17.0)
    ground(-104.0, -59.0, 32.0)
    string(f, [X(-104.0, -14.0), X(-105.0, 20.0), X(-102.0, 44.0), X(-96.0, 54.0)], [3.6, 3.4, 3.4, 4.0], 0.95, "wire", step=7.4)
    d = W.unit(RIGHT * 0.86 + V * 0.42)
    e = W.unit(np.cross(d, N))
    p0 = X(-83.0, 60.0)
    shell(f, p0, d, e, N, 15.0, 9.4, 9.4, 7, 12, "capsule", thick=3.0, hi=1.0, skip=lambda p: float((p - p0) @ d) > 11.0)
    for k in range(10):
        b = TAU * k / 10
        u = e * math.cos(b) + N * math.sin(b)
        f.plate(p0 + d * 15.6 + u * 7.4, W.unit(u - d * 0.3), W.unit(d + u * 0.35), (2.6, 2.4, 6.4), "teeth")
    q0 = p0 + d * 20.0 + V * 21.0                                # its lid, blown off
    shell(f, q0, W.unit(d + V), W.unit(np.cross(W.unit(d + V), N)), N, 8.0, 8.0, 8.0, 4, 9, "lid", thick=2.6, hi=0.55)
    for k in range(26):                                          # the dust
        t = 24.0 + 24.0 * ((k * 0.618) % 1.0)
        b = k * 2.39996
        u = e * math.cos(b) + N * math.sin(b)
        f.plate(p0 + d * t + u * (t - 16.0) * 0.42 * math.sqrt((k % 7 + 1) / 7.0), N, V, (3.4, 3.4, 3.4), "dust")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "KangarooAges": (kangaroo_ages, "The ages of a kangaroo in a ring: a newborn climbing the fur, a joey looking out of the pouch, one back for milk, and one grown and leaping", "Born the size of a bean, with one climb to make and nobody to help. Each element is its own plant."),
    "PenguinAges": (penguin_ages, "The ages of an emperor penguin in a ring: two that bow, a father with the egg on his feet, a chick to feed, and a dive", "He stands two months in the dark on one meal and does not put it down. Each element is its own plant."),
    "MossAges": (moss_ages, "The ages of a moss in a ring: a spore, a branching thread with a bud, leafy shoots, and a capsule letting its dust go", "No root, no flower, no hurry. It was here before any of them. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
