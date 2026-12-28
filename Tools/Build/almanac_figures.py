#!/usr/bin/env python3
"""Almanac: the ages of an apple, one tree through its year, and the sea from top to bottom."""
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


def apple_ages():
    """The ages of an apple in a ring: a pip, a young tree with four leaves on its roots, a grown tree in flower, and an apple cut in half with its core and pips, a bent arrow from each to the next."""
    f = Figure()
    c = Wall(f)
    A, N, V = c.at, c.N, c.V
    c.ring((52.0, -36.0, -120.0, 142.0), 26.0)
    p0 = A(0.0, 106.0)                                           # the pip
    n = 14
    for i in range(n):
        t = (i + 0.5) / n
        r = 15.0 * math.sin(math.pi * t ** 0.72) ** 0.9 + 0.8
        m = max(4, int(TAU * r / 6.0))
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            u = RIGHT * math.cos(a) + N * math.sin(a) * 0.6
            f.plate(p0 + V * (24.0 - 48.0 * t) + u * r, W.unit(u + V * 0.3 * (0.5 - t)), V, (TAU * r / m * 0.9, 2.8, 3.3), "pip")
    x, y = 110.0, 2.0                                            # the young tree
    string(f, [A(x, y - 18.0), A(x + 2.0, y + 4.0), A(x - 1.0, y + 30.0)], [5.4, 4.6, 3.4], 0.95, "stem", step=5.4)
    for h, a, L in ((-2.0, 28.0, 27.0), (6.0, 154.0, 27.0), (18.0, 48.0, 25.0), (26.0, 128.0, 25.0)):
        c.leaf(A(x, y + h), a, L, 15.0, "leaf")
    for k in range(5):
        g = k - 2.0
        string(f, [A(x, y - 19.0), A(x + 7.0 * g, y - 29.0), A(x + 11.0 * g, y - 42.0 + 3.0 * abs(g))], [4.0, 3.0, 1.8], 0.9, "root", step=5.4)
    x, y = 0.0, -108.0                                           # the tree in flower
    hose(f, [A(x, y - 40.0), A(x + 1.0, y - 24.0), A(x, y - 8.0)], 8.0, 6.0, 7, "trunk", around=11)
    for a, L in ((150.0, 34.0), (118.0, 36.0), (62.0, 36.0), (30.0, 34.0), (90.0, 32.0)):
        v = RIGHT * math.cos(math.radians(a)) + V * math.sin(math.radians(a))
        string(f, [A(x, y - 9.0) + v * 4.0, A(x, y - 7.0) + v * L], [5.0, 3.0], 0.9, "bough", step=5.6)
    for k in range(17):                                          # flowers, five petals each
        a = k * 2.39996
        r = 8.6 * math.sqrt(k + 0.6)
        o = A(x + r * 1.30 * math.cos(a), y + 16.0 + r * 0.72 * math.sin(a), 11.0 * math.cos(r / 38.0 * 1.4))
        for j in range(5):
            b = TAU * j / 5 + k
            v = RIGHT * math.cos(b) + V * math.sin(b)
            f.plate(o + v * 4.6, W.unit(N - v * 0.3), v, (4.8, 2.0, 5.6), "blossom")
    x, y, R = -104.0, 2.0, 37.0                                  # half an apple, its cut face to us
    edge = lambda a: R * (1.0 + 0.05 * math.cos(2 * a)) * (1.0 - 0.24 * math.exp(-((a - math.pi / 2) / 0.30) ** 2) - 0.10 * math.exp(-((a + math.pi / 2) / 0.26) ** 2)) * (1.0 - 0.06 * math.sin(-a))
    for k in range(38):                                          # the skin
        a = -math.pi + TAU * (k + 0.5) / 38
        p, q = [A(x + edge(b) * math.cos(b), y + edge(b) * math.sin(b)) for b in (a - 0.05, a + 0.05)]
        v = W.unit(q - p)
        f.plate((p + q) / 2, W.unit(np.cross(N, v)), v, (11.0, 3.4, TAU * R / 38 * 0.92), "skin")
    for i in range(-6, 7):                                       # the flesh, with a room for the core
        for k in range(-7, 7):
            px, py = 5.8 * i, 5.8 * k + 1.0
            rr, a = math.hypot(px, py), math.atan2(py, px)
            if rr > edge(a) - 5.4:
                continue
            core = abs(px) / 13.0 + 0.0
            if core < 1.0 and abs(py + 1.0) < 16.0 * math.sqrt(max(0.0, 1.0 - core * core)):
                continue
            if abs(px) < 2.0 and py > 0:
                continue
            f.plate(A(x + px, y + py, -1.0), N, V, (5.3, 2.6, 5.3), "flesh")
    for g in (-1.0, 1.0):                                        # two pips
        shell(f, A(x + 5.6 * g, y - 2.0, 0.0), V, RIGHT, N, 8.0, 3.6, 3.0, 5, 7, "pip", thick=2.2)
    string(f, [A(x, y + 27.0), A(x + 2.0, y + 40.0), A(x + 7.0, y + 50.0)], [4.4, 3.8, 3.8], 0.9, "stalk", step=5.0)
    c.leaf(A(x + 5.0, y + 42.0), 18.0, 27.0, 14.0, "leaf")
    lit(f, clear=20.0, far=160.0)
    return f.finish(38.0, heart=8.0)


def four_seasons():
    """One tree four times over, two above two: bare with snow along its boughs, in blossom, in full leaf, and letting its leaves go, with a heap of them at its foot."""
    f = Figure()

    def tree(o, seed):
        """The same bones each time; returns the ends of the boughs."""
        hose(f, [o, o + UP * 13.0 + RIGHT * 1.0, o + UP * 27.0], 6.8, 5.0, 6, "trunk", around=10)
        for k in range(5):
            a = TAU * k / 5 + 0.3
            u = RIGHT * math.cos(a) + NEAR * math.sin(a)
            string(f, [o + u * 6.0 + UP * 2.0, o + u * 14.0 - UP * 3.0], [5.0, 3.0], 0.9, "root", step=5.0)
        ends = []
        for a, L, z in ((158.0, 37.0, 3.0), (126.0, 41.0, -5.0), (90.0, 42.0, 4.0), (54.0, 41.0, -4.0), (22.0, 37.0, 5.0)):
            v = RIGHT * math.cos(math.radians(a)) + UP * math.sin(math.radians(a))
            r = o + UP * 27.0 + v * 5.0
            m = r + v * L * 0.5 + UP * 2.0 + NEAR * z
            string(f, [r, m], [6.0, 4.6], 0.95, "bough", step=5.4)
            for g in (-1.0, 1.0):
                w = RIGHT * math.cos(math.radians(a + 24.0 * g)) + UP * math.sin(math.radians(a + 24.0 * g))
                q = m + w * L * 0.52 + NEAR * z * g
                string(f, [m, q], [3.8, 2.2], 0.95, "bough", step=5.4)
                ends.append((m, w, q))
        return ends
    o = at(-60.0, 32.0)                                          # winter
    for m, w, q in tree(o, 0):
        for i in range(3):
            p = m + (q - m) * (0.22 + 0.32 * i)
            f.plate(p + UP * 4.2, W.unit(UP - w * float(UP @ w) + UP * 0.3), W.unit(w - UP * 0.4 * float(w @ UP)), (6.4, 3.4, 6.4), "snow")
    for k in range(26):
        a, r = k * 2.39996, 7.0 * math.sqrt(k + 2.5)
        f.plate(o + RIGHT * r * math.cos(a) * 1.15 + NEAR * r * math.sin(a) * 0.9 - UP * (6.0 + 0.003 * r * r), UP, RIGHT, (9.0, 3.4, 9.0), "snow")
    for k in range(9):
        a = k * 2.39996
        f.plate(o + at(46.0 * math.cos(a) * (0.6 + 0.4 * ((k * 0.37) % 1.0)), 58.0 + 26.0 * math.sin(a), 14.0 * math.cos(k)), NEAR, W.unit(UP + RIGHT), (4.0, 2.6, 4.0), "flake")
    o = at(60.0, 32.0)                                           # spring
    for j, (m, w, q) in enumerate(tree(o, 1)):
        for i, p in enumerate((m + (q - m) * 0.35, m + (q - m) * 0.95)):
            s = W.unit(np.cross(NEAR, w)) * (1.0 if (i + j) % 2 else -1.0)
            h = p + s * 6.0 + NEAR * 4.0
            for k in range(5):
                b = TAU * k / 5 + j
                v = RIGHT * math.cos(b) + UP * math.sin(b)
                f.plate(h + v * 4.8, W.unit(NEAR - v * 0.3), v, (5.0, 2.0, 6.0), "blossom")
    for g in (-1.0, 1.0):                                        # two spring flowers in the grass
        r = o + RIGHT * 27.0 * g - UP * 4.0
        string(f, [r, r + UP * 11.0], [2.6, 2.4], 0.9, "stem", step=5.0)
        for k in range(3):
            v = W.unit(UP + RIGHT * 0.5 * (k - 1))
            f.plate(r + UP * 11.0 + v * 5.0, NEAR, v, (3.6, 2.2, 7.0), "petal")
    for k in range(9):
        f.plate(o + at(-40.0 + 10.0 * k, -6.0, 6.0 * math.cos(k * 2.0)), UP, RIGHT, (12.0, 3.0, 9.0), "grass")
    o = at(-60.0, -88.0)                                         # summer
    tree(o, 2)
    for i in range(9):
        t = (i + 0.5) / 9
        y = math.cos(math.pi * t)
        r = math.sin(math.pi * t)
        m = max(5, int(TAU * r * 42.0 / 9.4))
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            u = RIGHT * math.cos(a) * r * 42.0 + NEAR * math.sin(a) * r * 30.0 + UP * y * 32.0
            u = u * (1.0 + 0.07 * math.sin(3.0 * a + 2.0 * i))
            if y < -0.62:
                continue
            f.plate(o + UP * 57.0 + u, W.unit(u), W.unit(UP + RIGHT * 0.3), (8.6, 3.0, 8.6), "leaf")
    for k in range(9):
        f.plate(o + at(-40.0 + 10.0 * k, -6.0, 6.0 * math.cos(k * 2.0)), UP, RIGHT, (12.0, 3.0, 9.0), "grass")
    o = at(60.0, -88.0)                                          # autumn
    for j, (m, w, q) in enumerate(tree(o, 3)):
        if j % 2 == 0:
            f.plate(q + w * 5.0, W.unit(NEAR + UP * 0.2), W.unit(w - UP * 0.6), (5.0, 2.2, 7.4), "leaf")
    for k in range(15):                                          # leaves coming down
        a = k * 2.39996
        x = 47.0 * ((k * 0.618) % 1.0) * (1.0 if k % 2 else -1.0)
        f.plate(o + at(x, 8.0 + 4.0 * k, 12.0 * math.cos(a)), W.unit(NEAR + RIGHT * 0.5 * math.sin(a) + UP * 0.4 * math.cos(a)), W.unit(RIGHT * math.cos(a) + UP * math.sin(a)), (5.0, 2.2, 7.4), "leaf")
    for k in range(34):                                          # and the heap
        a, r = k * 2.39996, 6.6 * math.sqrt(k + 2.0)
        f.plate(o + RIGHT * r * math.cos(a) * 1.2 + NEAR * r * math.sin(a) * 0.9 - UP * (5.0 - 4.0 * math.cos(k * 1.7)), W.unit(UP + RIGHT * 0.5 * math.sin(k) + NEAR * 0.4 * math.cos(k * 1.3)), W.unit(RIGHT + NEAR * math.sin(k)), (5.6, 2.4, 8.0), "leaf")
    lit(f, clear=20.0, far=160.0)
    return f.finish(38.0, heart=8.0)


def way_down():
    """The sea from top to bottom: a dolphin leaping out of the waves, a turtle in the light, a sperm whale with its great square head, an angler fish with its lamp, and on the floor a smoking chimney with tube worms."""
    f = Figure()

    def eye(e0, r):
        return lambda p: math.hypot(float((p - e0) @ RIGHT), float((p - e0) @ UP)) < r
    wave = lambda x, r=0: 90.0 + 7.5 * math.sin(x * 0.115)
    for row in range(3):                                         # the waves
        for k in range(17):
            x = -76.0 + 9.4 * k
            s = 0.86 * math.cos(x * 0.115)
            f.plate(at(x, wave(x, row), 18.0 - 18.0 * row), W.unit(UP - RIGHT * s), W.unit(RIGHT + UP * s), (13.0, 3.0, 9.6), "wave")
    ps = [at(-56.0, 106.0), at(-46.0, 118.0), at(-29.0, 129.0), at(-9.0, 132.0), at(8.0, 127.0), at(18.0, 118.0)]      # the dolphin
    e = at(8.0, 129.0)
    body(f, ps, [2.8, 5.0, 8.4, 9.4, 8.6, 5.6], [2.6, 4.4, 7.0, 8.0, 7.4, 5.0], 17, 13, "dolphin", thick=2.4, skip=eye(e, 2.8))
    string(f, [at(19.0, 117.0), at(27.0, 109.0)], [5.0, 3.0], 0.95, "beak", step=4.6)
    string(f, [at(-22.0, 139.0), at(-28.0, 147.0), at(-36.0, 150.0)], [9.0, 6.0, 2.6], 0.7, "fin", step=4.8)
    for g in (-1.0, 1.0):
        string(f, [at(-57.0, 104.0, 2.0 * g), at(-64.0, 99.0, 10.0 * g)], [7.0, 4.4], 0.7, "fluke", step=5.0)
        string(f, [at(-4.0, 122.0, 7.0 * g), at(-13.0, 111.0, 10.0 * g)], [7.0, 3.4], 0.7, "fin", step=5.0)
    o = at(42.0, 57.0)                                           # the turtle, from above and a little on its side
    tn, tu = W.unit(NEAR * 0.86 + UP * 0.5), W.unit(RIGHT * 0.96 + UP * 0.28)
    tn = W.unit(tn - tu * float(tn @ tu))
    ts = W.unit(np.cross(tn, tu))
    shell(f, o, tn, tu, ts, 8.0, 21.0, 16.0, 8, 22, "shell", thick=3.0)
    shell(f, o + tu * 28.0, tu, tn, ts, 7.4, 5.0, 5.4, 5, 9, "turtle", thick=2.4)
    for g in (-1.0, 1.0):
        string(f, [o + tu * 13.0 + ts * 12.0 * g, o + tu * 11.0 + ts * 23.0 * g, o - tu * 4.0 + ts * 33.0 * g], [8.0, 8.0, 4.0], 0.6, "flipper", step=5.2)
        string(f, [o - tu * 17.0 + ts * 9.0 * g, o - tu * 27.0 + ts * 15.0 * g], [6.0, 4.4], 0.6, "flipper", step=5.0)
    y = 4.0                                                      # the sperm whale, a box of a head
    ps = [at(-70.0, y + 6.0), at(-54.0, y + 3.0), at(-30.0, y), at(0.0, y), at(26.0, y + 1.0), at(56.0, y + 2.0), at(66.0, y + 2.0)]
    e = at(13.0, y - 8.0)
    body(f, ps, [3.0, 6.4, 14.0, 18.4, 19.4, 18.4, 14.0], [3.0, 5.4, 11.0, 14.0, 14.0, 13.0, 10.0], 24, 18, "whale", thick=3.0,
         skip=lambda p: eye(e, 3.6)(p) or (float(p @ RIGHT) > 18.0 and abs(float(p @ UP) - y + 12.6) < 2.6))
    string(f, [at(17.0, y - 21.0), at(34.0, y - 23.0), at(52.0, y - 20.0)], [7.0, 6.0, 4.0], 0.95, "jaw", step=5.6)
    for g in (-1.0, 1.0):
        string(f, [at(-70.0, y + 6.0), at(-79.0, y + 13.0, 7.0 * g), at(-88.0, y + 22.0, 17.0 * g)], [9.0, 10.0, 5.0], 0.6, "fluke", step=5.2)
        string(f, [at(6.0, y - 14.0, 12.0 * g), at(-3.0, y - 24.0, 16.0 * g)], [9.0, 6.0], 0.6, "fin", step=5.2)
    for k in range(4):
        f.plate(at(-25.0 - 7.0 * k, y + 16.4 - 2.0 * k), NEAR, UP, (5.4, 3.0, 5.0), "ridge")
    o = at(-44.0, -60.0)                                         # the angler
    e = o + at(3.0, 9.0)
    gape = lambda p: float((p - o) @ RIGHT) > 5.0 and abs(float((p - o) @ UP) + 4.0) < 0.62 * (float((p - o) @ RIGHT) - 4.0)
    shell(f, o, UP, RIGHT, NEAR, 20.0, 25.0, 16.0, 14, 24, "angler", thick=3.0, skip=lambda p: eye(e, 3.8)(p) or gape(p))
    for k in range(5):
        x = 7.0 + 3.6 * k
        for z in (-1.0, 1.0):
            r = 13.0 * math.sqrt(max(0.05, 1.0 - (x / 23.0) ** 2))
            for s in (-1.0, 1.0):
                f.plate(o + at(x, -4.0 + s * (0.62 * (x - 4.0) - 3.4), z * r), W.unit(RIGHT), UP, (2.0, 2.0, 6.0), "tooth")
    string(f, [o + at(7.0, 18.0), o + at(12.0, 31.0), o + at(26.0, 33.0), o + at(33.0, 24.0)], [3.0, 2.8, 2.6, 2.4], 0.95, "rod", step=5.0)
    shell(f, o + at(35.0, 17.0), UP, RIGHT, NEAR, 5.4, 5.4, 5.4, 4, 9, "lamp", thick=2.4)
    for k in range(3):
        v = W.unit(-RIGHT + UP * 0.5 * (k - 1))
        for i in range(2):
            f.plate(o - RIGHT * 23.0 + v * (4.0 + 8.0 * i), NEAR, v, (5.0 + i, 2.4, 7.4), "tail")
    y = -124.0                                                   # the floor
    for i in range(-8, 9):
        for k in range(-1, 2):
            f.plate(at(9.6 * i, y + 3.0 * math.sin(i * 1.3 + k), 10.0 * k), UP, RIGHT, (9.0, 4.0, 9.0), "floor")
    for i in range(8):                                           # the chimney
        r = 15.0 - 1.0 * i + 1.4 * math.sin(i * 2.0)
        for k in range(10):
            a = TAU * (k + 0.5 * (i % 2)) / 10
            u = RIGHT * math.cos(a) + NEAR * math.sin(a)
            f.plate(at(32.0, y + 6.0 + 5.6 * i) + u * r, u, UP, (TAU * r / 10 * 0.95, 4.0, 5.2), "chimney")
    for k in range(3):
        string(f, [at(27.0 + 5.0 * k, y + 51.0), at(31.0 + 6.0 * k, y + 60.0), at(23.0 + 8.0 * k, y + 70.0), at(29.0 + 10.0 * k, y + 80.0)], [5.0, 6.0, 6.0, 5.0], 0.5, "smoke", step=5.4)
    for k in range(9):                                           # tube worms
        x, z, h = -52.0 + 7.4 * (k % 5) + 3.0 * (k // 5), 7.0 - 14.0 * (k // 5), 20.0 + 8.0 * math.sin(k * 2.1)
        string(f, [at(x, y + 5.0, z), at(x + 1.5, y + 5.0 + h, z)], [4.6, 4.4], 0.95, "tube", step=5.4)
        for j in range(3):
            v = W.unit(UP + RIGHT * 0.7 * (j - 1))
            f.plate(at(x + 1.5, y + 7.0 + h, z) + v * 5.0, NEAR, v, (3.0, 2.4, 7.0), "plume")
    lit(f, clear=18.0, far=165.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AppleAges": (apple_ages, "a ring of bent arrows, and between them a brown drop, a stick with four leaves, a round head of white flowers, and something cut in half with two eyes in its middle",
        "There is an orchard in the part you throw away. Each element is its own plant."),
    "FourSeasons": (four_seasons, "the same tree four times: with white on its arms, with flowers, with a full head, and with its hat coming off",
        "It has never gone anywhere, and it has never been the same. Each element is its own plant."),
    "WayDown": (way_down, "one thing under another: a leaper over the waves, a paddling shield, a great square head, a grin with a lamp, and a smoking chimney",
        "Halfway down, somebody turns off the sun. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
