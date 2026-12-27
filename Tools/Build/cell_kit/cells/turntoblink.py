"""A cave with somebody in it who has a hundred eyes, and most of them are on you."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, roll, stare, turned

KEY = "turntoblink"
SEED = 2333
NAME = "Whose Turn Is It to Blink"
DESCRIPTION = "He was only taken on to watch a cow. The core is Argus. He has a hundred eyes, and they are all over everything, and they are supposed to work in shifts, so that some of them are asleep and the rest of them are looking. It has not been easy to arrange. There is a rota. The ones at the back say that they always get the nights. One of them has something in it. One of them winks, and nobody has asked it to. Four of them fell in love with a moth. When he laughs he has to send out for handkerchiefs. He has not seen the cow since a quarter to three. He knows exactly where it was. He had ninety-one eyes on it. Then all of them, just for a second, looked at you coming in, and when they looked back there was a field. He would like you to say that it was already like that."
ORIGIN = {
    "maker": "a watchman, and a great deal to watch with",
    "today": "it is possible to look at everything and miss the one thing",
    "needs": "eyes in rows all over the wall of the cave, some shut, one winking, one crying, every one looking a different way, and a hook where a cow was tied",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
TEAM = {"J": JADE, "R": RUBY, "G": GOLD, "B": W.BLUE}
FLOOR = 440.0
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
WALL = 1130.0


def at(la, lo):
    return UP * math.sin(la) + (X * math.cos(lo) + Z * math.sin(lo)) * math.cos(la)


def spot(front, x, y, r):
    """A place on the core's face: x to one side and y up, in radians, and the way out from there."""
    side = np.cross(UP, front)
    o = W.unit((front * math.cos(y) + UP * math.sin(y)) * math.cos(x) + side * math.sin(x))
    return o * r, o


def wall(w, team=lambda d: W.BLUE, hole=lambda d: False, rows=40, wide=118):
    w.part = "wall"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not hole(d):
                w.plate(d * (WALL + 12), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.92, 14, math.tau * math.cos(la) * WALL / n * 0.95), team(d))

FACE = W.unit(Z + UP * 0.06)


def dirn(x, y):
    """A place on the core's face: x to the side and y up, in radians from the front."""
    s = np.cross(UP, FACE)
    return W.unit((FACE * math.cos(y) + UP * math.sin(y)) * math.cos(x) + s * math.sin(x))


COLS, START = 15, -1.80


def eyes(w):
    """There is a rota."""
    n = 0
    for j in range(13):
        for i in range(COLS):
            x, y = i + 0.5 * (j % 2), 0.46 * j + 0.2
            d, a, up = roll(x, y, COLS, START)
            if d @ Z > 0.74:
                continue
            n += 1
            s = np.cross(up, d)
            one = 1030 * math.sin(a) * math.tau / COLS
            team, inner = ((GOLD, JADE), (JADE, RUBY), (RUBY, GOLD))[(i + j) % 3]
            asleep = (i * 7 + j * 5) % 9 in (0, 4)
            put = lambda p, q, lift=0.0: d * (1030 - lift * one) + s * p * one + up * q * one      # noqa: E731
            w.part = "lid"
            many = 7
            for e in (-1, 1):                                   # two lids that meet at the corners
                if asleep and e > 0:
                    continue
                for k in range(many):
                    p0, p1 = (-0.43 + 0.86 * t / many for t in (k, k + 1))
                    q0, q1 = (e * 0.23 * (1 - (p / 0.43) ** 2) for p in (p0, p1))
                    g = W.unit(s * (p1 - p0) + up * (q1 - q0))
                    w.plate(put((p0 + p1) / 2, (q0 + q1) / 2), d, g, (0.065 * one, 0.06 * one, math.hypot(p1 - p0, q1 - q0) * 0.95 * one), team)
            w.part = "lash"
            for k in range(5):
                p = -0.28 + 0.14 * k
                e = -1 if asleep else 1
                q = e * 0.23 * (1 - (p / 0.43) ** 2)
                w.plate(put(p * 1.13, q + e * 0.085, 0.03), d, W.unit(up * e + s * p * 1.6), (0.028 * one, 0.04 * one, 0.10 * one), team)
            if asleep:
                continue
            look = np.array([0.10 * math.sin(n * 2.3), 0.035 * math.cos(n * 1.7)])
            w.part = "iris"
            w.ring(put(*look, 0.02), d, 0.125 * one, 10, 0.075 * one, 0.05 * one, inner, fill=0.95)
            w.plate(put(*look, 0.05), d, up, (0.10 * one, 0.05 * one, 0.10 * one), W.BLUE)
            if n % 37 == 5:                                     # one of them has something in it
                w.part = "tear"
                for k in range(3):
                    w.plate(put(0.20 + 0.05 * k, -0.24 - 0.11 * k, 0.10), d, up, (0.07 * one, 0.05 * one, 0.10 * one), JADE)


def argus(w):
    """He had ninety-one eyes on it."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for x, y, rings, lid in ((-0.30, 0.06, ((22, RUBY, 42), (54, W.BLUE, 32), (74, JADE, 18)), None), (0.30, 0.06, ((22, RUBY, 42), (54, W.BLUE, 32), (74, JADE, 18)), None),
                             (0.0, 0.36, ((16, JADE, 32), (42, W.BLUE, 28), (60, RUBY, 14)), None), (-0.42, 0.52, ((14, RUBY, 28), (36, W.BLUE, 26), (52, JADE, 14)), 0.1),
                             (0.42, 0.52, ((14, RUBY, 28), (36, W.BLUE, 26), (52, JADE, 14)), None), (0.0, 0.76, ((12, JADE, 26), (32, W.BLUE, 24), (46, RUBY, 12)), 0.1),
                             (-0.70, 0.22, ((12, JADE, 26), (32, W.BLUE, 24), (46, RUBY, 12)), None), (0.70, 0.22, ((12, JADE, 26), (32, W.BLUE, 24), (46, RUBY, 12)), None)):
        if lid is None:
            stare(w, FACE, UP, x, y, rings)
        else:
            stare(w, FACE, UP, x, y, rings, lid=lid, colour=GOLD)
    turned(w, dirn(0, -0.10) * 440, dirn(0, -0.10), [(0, 44), (38, 40), (64, 28), (72, 8)], lambda t, q: GOLD, course=24, pane=28, thick=10)
    arc(w, FACE, UP, [(-0.22, -0.42), (-0.08, -0.34), (0.08, -0.34), (0.22, -0.42)], 15, 20, RUBY)
    w.part = "rope"                                             # he knows exactly where it was
    c = at(-0.42, 0.62) * 800
    limb(w, [c - UP * 60, c + UP * 110], 20, GOLD, 34)
    w.ring(c + UP * 70 + Z * 26, Z, 34, 14, 16, 12, RUBY, fill=0.94)
    P = [c + UP * 40 + Z * 30, c - UP * 30 + Z * 70 + X * 40, c - UP * 90 + Z * 80 + X * 110, c - UP * 84 + Z * 60 + X * 180]
    limb(w, P, 9, JADE, 26)
    w.ring(P[-1], W.unit(Z + UP * 0.4), 52, 18, 18, 14, JADE, fill=0.94)
    ball(w, P[-1] - UP * 62, 26, UP, GOLD, 18, 9)               # and her bell


def build(w):
    argus(w)
    eyes(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "rope", "iris", "tear", "lid", "lash")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Whosthere", "cytoplasm": ("Leaf", "streams"), "sky": "Overhang"}
FLORA = [
    {"species": "Peacock", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.4},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Fiddlehead", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Bison", "element": "Mass", "count": 4},
    {"species": "PeacockSpider", "element": "Time", "count": 4},
    {"species": "Horsefly", "element": "Charge", "count": 4},
    {"species": "Peafowl", "element": "Space", "count": 2},
    {"species": "Lemur", "element": "Mass", "count": 3},
]
HIVES = []
