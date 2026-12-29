"""An ice cave at the bottom of the world, full of penguins, with somebody in it from the other end."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, roll, stare, turned

KEY = "wrongpole"
SEED = 2153
NAME = "He Was Told It Was Straight On"
DESCRIPTION = "There are no penguins where he comes from. The core is a polar bear. He went out for a walk on the ice, and he was told that it was straight on, and it was, and he has walked for two years. He has a suitcase. He has a map, and it has the top of the world on it, and nothing else. They have been very nice about it. The ones who are the right way up came to look at him first. Then he saw that the bits in between them were penguins as well. They are only the other way up. It is the bottom of the world down here, and nobody has ever settled which way that is, so they have split it, half and half, and it turns out that they fit. They have asked him what he eats. He has thought about it, very carefully. He has said that he had something on the way."
ORIGIN = {
    "maker": "the bottom of the world, and a bear who did not turn back",
    "today": "what is between things is also things",
    "needs": "penguins the right way up in violet with penguins upside down in blue in all of the gaps, and a polar bear with a suitcase",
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


PAIRS, UNIT, START = 13, 10, -1.62                              # a pair of penguins is ten squares across and eight up
WIDE = (6.0, 7.0, 7.0, 6.0, 4.0, 3.0, 3.0, 4.0)                 # and the two widths at any height always come to ten


def penguins(w):
    """It turns out that they fit."""
    assert all(a + b == UNIT for a, b in zip(WIDE, reversed(WIDE)))
    cols = PAIRS * UNIT
    for j in range(9):
        for i in range(PAIRS * 2):
            over = i % 2 == 1
            cx, base = 5.0 * i + 2.5 * (j % 2), 8.0 * j
            m, a, _ = roll(cx, base + 4, cols, START)
            if m @ Z > 0.80:
                continue
            team = JADE if over else RUBY
            far = 1050 if over else 1020
            def put(x, y, wide, tall, deep, team, part, lift=0.0, spin=0.0):
                if over:
                    y = 8.0 - y
                d, a, up = roll(cx + x, base + y, cols, START)
                one = far * math.sin(a) * math.tau / cols
                s = np.cross(up, d)
                w.part = part
                w.plate(d * (far - lift * one), d, W.unit(up * math.cos(spin) + s * math.sin(spin)), (wide * one, deep * one, tall * one), team)
            for y in range(8):
                n = 2 if WIDE[y] > 4 else 1
                for k in range(n):
                    put((k - (n - 1) / 2) * WIDE[y] / n, y + 0.5, WIDE[y] / n * 0.96, 0.95, 0.7, team, "penguin")
            for y, x in ((0.9, 3.6), (2.0, 4.2), (3.1, 3.4)):   # a white front
                put(0, y, x, 1.0, 0.4, W.BLUE, "front", 0.65)
            for e in (-1, 1):
                put(0.75 * e, 6.7, 0.8, 0.9, 0.35, W.BLUE, "eye", 0.65)
                put(1.5 * e, -0.05 + 0.3, 1.5, 0.5, 0.5, GOLD, "eye", 0.9)
                put(3.0 * e, 2.6, 0.55, 2.6, 0.4, W.BLUE, "front", 0.65, 0.18 * e)
            put(0, 5.8, 0.9, 0.9, 0.7, GOLD, "eye", 0.9, 0.785)


def bear(w):
    """He had something on the way."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.27 * e, 0.20, ((20, JADE, 42), (52, W.BLUE, 32), (72, RUBY, 18)))
        ball(w, UP * 370 + s * 290 * e + f * 60, 104, UP, GOLD, 40, 20)
        w.ring(UP * 380 + s * 300 * e + f * 150, W.unit(f + s * 0.2 * e), 34, 24, 34, 14, W.BLUE, fill=0.95)
        limb(w, [dirn(0.14 * e, 0.50) * 490, dirn(0.28 * e, 0.60) * 498, dirn(0.44 * e, 0.50) * 488], 14, RUBY, 36)
    d = dirn(0, -0.17)
    turned(w, d * 440, d, [(0, 178), (50, 160), (96, 118), (112, 40)], lambda t, q: GOLD, course=40, pane=44, thick=15)
    ball(w, d * 566 + UP * 46, 42, UP, RUBY, 24, 12)
    limb(w, [d * 566 - s * 74 - UP * 66, d * 574 - UP * 40, d * 566 + s * 74 - UP * 66], 10, RUBY, 26)
    w.part = "scarf"
    for i in range(44):
        g = math.tau * i / 44
        o = X * math.cos(g) + Z * math.sin(g)
        for k in range(2):
            w.plate(o * 420 - UP * (300 + 46 * k), W.unit(o - UP * 0.5), UP, (56, 26, 43), JADE if (i // 2 + k) % 2 else W.BLUE)
    for k in range(7):
        for q in range(3):
            w.plate(f * 480 + s * (90 + 34 * q + 8 * k) - UP * (350 + 42 * k), f, UP, (32, 18, 39), JADE if (k // 2) % 2 else W.BLUE)
    w.part = "case"                                             # he has a suitcase
    c = -s * 640 - UP * 330 + f * 180
    n = W.unit(f + s * 0.25)
    b = W.unit(np.cross(UP, n))
    for i in range(-3, 4):
        for j in range(-2, 3):
            for k in (-1, 1):
                w.plate(c + b * 44 * i + UP * 44 * j + n * 46 * k, n, UP, (41, 14, 41), RUBY if abs(i) != 2 else GOLD)
    for i in range(-3, 4):
        w.plate(c + b * 44 * i + UP * 112, UP, b, (74, 14, 41), RUBY)
    for j in range(-2, 3):
        for e in (-1, 1):
            w.plate(c + b * 156 * e + UP * 44 * j, b, UP, (74, 14, 41), RUBY)
    limb(w, [c + UP * 118 - b * 50, c + UP * 168 - b * 34, c + UP * 168 + b * 34, c + UP * 118 + b * 50], 13, GOLD, 30)
    limb(w, [-s * 420 - UP * 170, -s * 560 - UP * 130 + f * 60, c + UP * 176], 46, GOLD, 40)
    w.part = "map"                                              # and it has the top of the world on it
    c = s * 610 - UP * 190 + f * 260
    n = W.unit(f - s * 0.45 + UP * 0.2)
    b = W.unit(np.cross(UP, n))
    v = np.cross(n, b)
    for i in range(-2, 3):
        m = W.unit(n + b * (0.35 if i % 2 else -0.35))
        for j in range(-2, 3):
            w.plate(c + b * 48 * i + v * 46 * j, m, v, (47, 11, 43), W.BLUE)
    w.ring(c + n * 20, n, 62, 18, 14, 10, JADE, fill=0.94)
    w.ring(c + n * 20, n, 28, 10, 12, 10, JADE, fill=0.94)
    limb(w, [s * 420 - UP * 160, s * 540 - UP * 240 + f * 130, c - v * 110], 46, GOLD, 40)


def build(w):
    bear(w)
    penguins(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "scarf", "case", "map", "penguin", "front", "eye")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Igloo", "membrane": "Biggestsnowman", "cytoplasm": ("Icefloe", "streams"), "sky": "Rookery"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Penguin", "element": "Mass", "count": 3},
    {"species": "Bear", "element": "Time", "count": 4},
    {"species": "Skua", "element": "Charge", "count": 4},
    {"species": "Seal", "element": "Space", "count": 4},
    {"species": "Orca", "element": "Mass", "count": 3},
]
HIVES = []
