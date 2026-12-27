"""A hot spring in a snowy cave, with nine monkeys in it up to the neck."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "gettingout"
SEED = 1447
NAME = "Nobody Is Getting Out First"
DESCRIPTION = "A cave half way up a mountain, in January, with a hot spring in it. There are nine monkeys in the water, up to the neck, with folded towels on their heads. The core is the oldest. It is very nice in here. It has been very nice since Tuesday. The trouble is that it is eleven below outside, and somebody will have to get out first, and it is not going to be him. They have talked it over. They all agree that it is supper time, and that everybody has gone rather wrinkled. After you, they say. There is a tenth, on the edge, with one toe in. She came to tell them that something has happened, and that it is quite urgent. She will just get warm first."
ORIGIN = {
    "maker": "a mountain, some snow, and a very good bath",
    "today": "cells crowd in where it is warm, and none of them will be the first to go",
    "needs": "a steaming pool with a ring of small red faces round it, and the snow coming in at the door",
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


def rock(w, open_, rows=28, wide=164):
    """The cave itself: big plates, none of them quite straight."""
    w.part = "rock"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if open_(d):
                continue
            j = math.sin(a * 3.1 + b * 1.7)
            t = W.unit(np.cross(UP, d) + UP * 0.10 * j)
            w.plate(d * (WALL + 6 + 16 * j), W.unit(d + t * 0.20 * j + UP * 0.12 * math.cos(b * 2.3 + a)), t, (math.pi * WALL / rows * 0.88, 24, math.tau * math.cos(la) * WALL / n * 0.90), W.BLUE)


def ledge(w, c, o, down, team=None, wide=2, deep=(-1, 2)):
    """Somewhere to stand, `down` below c."""
    t = np.cross(UP, o)
    w.part = "ledge"
    for i in range(-wide, wide + 1):
        for j in range(deep[0], deep[1] + 1):
            w.plate(c - UP * down + t * 88 * i + o * 76 * j, UP, o, (82, 28, 70), team if team and (i + j) % 3 == 0 else W.BLUE)

DOOR = W.unit(-X * 0.74 + Z * 0.56 + UP * 0.30)


def elder(w):
    """It is not going to be him."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):                                           # very nice since Tuesday
        arc(w, FACE, UP, [(e * (0.28 + 0.16 * math.cos(g)), 0.10 + 0.09 * math.sin(g)) for g in np.linspace(math.pi, 0, 7)], 28, 30, JADE, lift=502)
        arc(w, FACE, UP, [(e * 0.10, 0.36), (e * 0.28, 0.44), (e * 0.48, 0.34)], 40, 32, GOLD, lift=502)
    w.part = "muzzle"
    ball(w, FACE * 452 - UP * 130, 122, UP, W.BLUE, 42, 20)
    for e in (-1, 1):
        w.plate(FACE * 578 - UP * 84 + side * 24 * e, FACE, UP, (22, 14, 16), JADE)
    q = FACE * 588 - UP * 164
    for k in range(-3, 4):
        w.plate(q + side * 27 * k + UP * 2.6 * k * k - FACE * 3.6 * k * k, W.unit(FACE + side * 0.22 * k), side, (15, 16, 27), RUBY)
    w.part = "ear"
    for e in (-1, 1):
        ball(w, side * e * 480 + UP * 40, 64, side, RUBY, 32, 15)
    w.part = "fur"
    for k in range(17):
        g = -0.25 + (math.pi + 0.5) * k / 16
        o = side * math.cos(g) * 0.88 + UP * math.sin(g)
        a = W.unit(FACE * 0.62 + o * 0.80) * 480
        limb(w, [a, a + o * 46 + FACE * 10, a + o * 76 - UP * 14], 46, GOLD, 36, lambda t: 1.1 - 0.9 * t)
    w.part = "towel"
    for j in range(4):
        for i in range(-2, 3):
            for k in range(-1, 2):
                w.plate(UP * (492 + 40 * j) + side * 74 * i + FACE * (74 * k + 20), UP, side, (71, 37, 71), JADE if j % 2 else W.BLUE)


def monkey(w, c, look, size, k, out=False):
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    w.part = "monkey"
    ball(b, p(0, 60), 40, u, GOLD, 16, 11)
    for a in range(3):
        many = (1, 6, 11)[a]
        for i in range(many):
            g = math.tau * i / many
            o = u * math.sin(g) + s * math.cos(g)
            b.plate(p(42 - 3 * a, 58) + o * 13 * a, W.unit(f + o * 0.25 * a), o, (13, 9, 13), RUBY)
    for e in (-1, 1):
        if k % 3:
            for j in (-1, 0, 1):
                b.plate(p(51, 68 - 2.5 * abs(j), 12 * e + 5 * j), f, s, (3.5, 7, 5), JADE)
        else:
            b.plate(p(51, 67, 12 * e), f, u, (6, 7, 8), W.BLUE)
        ball(b, p(4, 62, 41 * e), 9, u, RUBY, 8, 6)
    ball(b, p(47, 46), 12, u, W.BLUE, 9, 7)
    limb(b, [p(0, 24), p(0, -10), p(0, -50)], 34, GOLD, 16, lambda t: 0.8 + 0.35 * t)
    if out:                                                     # she will just get warm first
        for e in (-1, 1):
            limb(b, [p(6, 14, 30 * e), p(28, -6, 24 * e), p(34, 4, -8 * e)], 9, GOLD, 13)
        limb(b, [p(6, -52, 16), p(10, -98, 18)], 11, GOLD, 14)
        limb(b, [p(6, -52, -16), p(46, -62, -18), p(64, -104, -18)], 10, GOLD, 14)
        limb(b, [p(-20, -40), p(-52, -50), p(-66, -10)], 7, GOLD, 13)
    else:
        for j in range(3):
            for i in (-1, 0, 1):
                b.plate(p(0, 104 + 9 * j) + s * 21 * i, u, s, (20, 8, 40), JADE if j % 2 else W.BLUE)


def bath(w):
    y = -330
    w.part = "water"
    for a in range(9):
        R = 540 + 62 * a
        many = int(math.tau * R / 96)
        for k in range(many):
            g = math.tau * (k + 0.5 * (a % 2)) / many
            q = X * R * math.cos(g) + Z * R * math.sin(g) + UP * (y + 12 * math.sin(3 * g + a))
            if (k * 7 + a * 5) % 11 == 0 or np.linalg.norm(q) > 1080:
                continue
            w.plate(q, UP, W.unit(np.cross(UP, q)), (60, 14, math.tau * R / many * 0.94), W.BLUE if (a + k // 2) % 3 else JADE)
    for k in range(8):
        lo = 0.74 - 0.72 * k
        o = at(0, lo)
        monkey(w, o * (820 + 50 * (k % 2)) + UP * (y + 10), W.unit(Z - o * 0.55), 1.75 + 0.2 * (k % 3), k)
    o = W.unit(DOOR * np.array([1, 0, 1]))
    c = o * 880 - UP * 10
    monkey(w, c, W.unit(-o + Z * 0.8), 1.7, 3, True)
    ledge(w, c, o, 192, None, 1, (-1, 1))
    w.part = "steam"
    for k in range(13):
        g = math.tau * (k + 0.3) / 13
        o = X * math.cos(g) + Z * math.sin(g)
        t = np.cross(UP, o)
        r = 690 + 150 * (k % 2)
        a = o * r + UP * (y + 70)
        if o @ Z > 0.72:
            continue
        pts = [a + UP * h + t * 46 * math.sin(h / 74 + k) - o * h * 0.12 for h in range(0, 520, 40)]
        limb(w, pts, 11, W.BLUE, 36, lambda q: 0.5 + 0.9 * math.sin(math.pi * q))
    w.part = "snow"
    side = np.cross(UP, DOOR)
    for k in range(60):
        g = k * 2.39996
        r = 330 * math.sqrt((k + 0.5) / 60)
        q = DOOR * (1080 - 230 * ((k * 0.618) % 1)) + side * r * math.cos(g) + UP * r * math.sin(g)
        for j in range(2):
            v = W.unit(side * math.cos(k + 1.57 * j) + UP * math.sin(k + 1.57 * j))
            w.plate(q, DOOR, v, (9, 9, 44), W.BLUE)


def build(w):
    elder(w)
    bath(w)
    rock(w, lambda d: d @ DOOR > math.cos(0.42 + 0.05 * math.sin(6 * math.atan2(d[1], d @ np.cross(UP, DOOR)))))
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d @ FACE > 0.70 else GOLD if d @ FACE > -0.10 else RUBY if d[1] > 0 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.55, -0.75)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "muzzle", "ear", "towel", "fur", "monkey", "steam", "snow", "water", "ledge", "rock")
    room.open_starts(w)

CUT = ("muzzle",)
SHOTS = {
    "whole": eye(Z * 1040 + X * 30 + UP * 120, -UP * 30, UP, 120),
    "elder": eye(FACE * 1010 + UP * 40, UP * 40, UP, 94),
    "ring": eye(X * 520 + Z * 200 + UP * 200, X * 300 - Z * 900 - UP * 240, UP, 112),
    "edge": eye(X * 160 + Z * 960 + UP * 40, W.unit(DOOR * np.array([1, 0, 1])) * 880 + UP * 60, UP, 86),
    "bathers": eye(-X * 100 + Z * 980 - UP * 100, at(-0.26, 0.6) * 860, UP, 88),
    "back": eye(-Z * 860 + X * 60 + UP * 160, UP * 0, UP, 118),
}
PARTS = {"nucleus": "Volcano", "membrane": "Icicles", "cytoplasm": ("Pinewood", "streams"), "sky": "Wishingwells"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Mass"), ("Harvestman", "Time"), ("Firefly", "Charge"), ("Olm", "Space"))]
HIVES = []
