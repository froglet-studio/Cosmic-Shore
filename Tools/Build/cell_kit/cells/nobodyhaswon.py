"""A cave where two people play noughts and crosses, and it has always been a draw."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, roll, stare

KEY = "nobodyhaswon"
SEED = 2143
NAME = "Nobody Has Ever Won"
DESCRIPTION = "They began when the ice went. The core is Nought. Cross lives on the other side of the cave, and Cross goes first, and they play one game every morning on whatever bit of the wall is left. Nobody has ever won. If you both know what you are doing then nobody can. There are sixteen ways for it to come out like that, and they have had all of them, and they are all up here if you want to look. They do not say much. Cross says, your go. Nought says, well, well. This morning Cross made a mistake. It is the first one in nine thousand years. There is a game up there with one square still empty, and it is hers, and it would be three in a row. Nought saw it at once. She has been looking the other way for an hour now, and saying that it is ever so hard, and could she have a bit longer."
ORIGIN = {
    "maker": "two people, a wall, and a lot of mornings",
    "today": "there are things that it is better not to win",
    "needs": "hundreds of noughts and crosses in rows all over the wall, a round nought with a face, and a cross with one",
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


COLS, ROWS, START = 11, 6, -1.75
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
OPEN = (9, 3)                                                   # the game with one square left


def draws():
    """There are sixteen ways for it to come out like that."""
    from itertools import combinations
    full = []
    for five in combinations(range(9), 5):
        b = ["x" if i in five else "o" for i in range(9)]
        if not any(b[p] == b[q] == b[r] for p, q, r in LINES):
            full.append(b)
    assert len(full) == 16
    return full


def games(w):
    every, many = draws(), 0
    for j in range(ROWS):
        for i in range(COLS):
            m, a, _ = roll(i + 0.5, j + 0.5, COLS, START)
            if m @ Z > 0.80:
                continue
            b = every[many % 16]
            many += 1
            left = (i, j) == OPEN
            if left:                                            # she could have the bottom right, and three in a row
                pass
                b = ["o", "x", "x", "x", "o", "x", "o", "x", " "]
            def put(x, y, wide, tall, deep, team, part, spin=0.0):
                d, a, up = roll(i + 0.5 + x, j + 0.5 + y, COLS, START)
                one = 985 * math.sin(a) * math.tau / COLS
                s = np.cross(up, d)
                w.part = part
                w.plate(d * 985, d, W.unit(up * math.cos(spin) + s * math.sin(spin)), (wide * one, deep * one, tall * one), team)
            for e in (-1, 1):
                for k in (-1, 0, 1):
                    put(0.135 * e, 0.27 * k, 0.026, 0.25, 0.03, JADE if left else W.BLUE, "line")
                    put(0.27 * k, 0.135 * e, 0.25, 0.026, 0.03, JADE if left else W.BLUE, "line")
            for n, mark in enumerate(b):
                x, y = 0.27 * (n % 3 - 1), 0.27 * (1 - n // 3)
                if mark == "x":
                    for e in (-1, 1):
                        put(x, y, 0.045, 0.24, 0.05, RUBY, "mark", 0.785 * e)
                elif mark == "o":
                    for k in range(6):
                        g = math.tau * k / 6
                        put(x + 0.080 * math.sin(g), y + 0.080 * math.cos(g), 0.086, 0.042, 0.05, GOLD, "mark", g)


def nought(w):
    """It is ever so hard."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.29 * e - 0.04, 0.12, ((22, RUBY, 42), (58, W.BLUE, 32), (82, JADE, 18)), lid=0.15, colour=GOLD)
        limb(w, [dirn(0.12 * e, 0.50) * 490, dirn(0.30 * e, 0.60) * 498, dirn(0.48 * e, 0.52) * 488], 14, JADE, 38)
    limb(w, [dirn(-0.10, -0.32) * 500, dirn(0.0, -0.35) * 504, dirn(0.12, -0.32) * 500], 14, RUBY, 30)
    limb(w, [dirn(0.02, 0.02) * 500, dirn(0.05, -0.12) * 516, dirn(-0.02, -0.14) * 500], 13, GOLD, 28)
    w.part = "ring"                                             # she is a nought, all the way round
    a, b = s, UP
    for r, team in ((620, GOLD), (668, GOLD)):
        for i in range(56):
            g = math.tau * i / 56
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(o * r, f, o, (r * math.tau / 56 * 0.94, 60, 44), team)
    w.part = "hand"                                             # could she have a bit longer
    limb(w, [s * 690 - UP * 60, s * 740 - UP * 190 + f * 120, s * 560 - UP * 290 + f * 330, s * 300 - UP * 250 + f * 500], 30, JADE, 42)
    limb(w, [s * 330 - UP * 210 + f * 500, s * 262 - UP * 90 + f * 560], 15, W.BLUE, 26)


def cross(w):
    """Your go."""
    w.part = "cross"
    c = at(-0.28, 2.46) * 850
    n = W.unit(-c * np.array([1, 0.4, 1]) + Z * 520)
    b = W.unit(np.cross(UP, n))
    u = np.cross(n, b)
    for e in (-1, 1):
        v = W.unit(u + b * 0.8 * e)
        x = np.cross(n, v)
        for k in range(-4, 5):
            if k == 0 and e > 0:
                continue
            for q in (-1, 1):
                w.plate(c + v * 42 * k + x * 21 * q, n, v, (39, 44, 40), RUBY)
    for e in (-1, 1):
        w.ring(c + b * 36 * e + u * 30 + n * 36, n, 16, 11, 24, 10, W.BLUE, fill=0.95)
        ball(w, c + b * 36 * e + u * 30 + n * 44, 10, UP, JADE, 9, 6)
    limb(w, [c - b * 34 - u * 30 + n * 34, c - u * 42 + n * 36, c + b * 34 - u * 30 + n * 34], 7, GOLD, 20)


def build(w):
    nought(w)
    cross(w)
    games(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > 0.2 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "ring", "hand", "cross", "mark", "line", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "cross": eye(Z * 860 - X * 160, at(-0.24, 2.46) * 850, UP, 84),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Labyrinths", "cytoplasm": ("Ash", "streams"), "sky": "Recitals"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Longhorn", "element": "Mass", "count": 4},
    {"species": "StagBeetle", "element": "Time", "count": 4},
    {"species": "Gecko", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
