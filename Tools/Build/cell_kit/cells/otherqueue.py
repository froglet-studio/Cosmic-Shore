"""A queue that goes round and round the inside of a cave until it gets to the middle."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, roll, stare, turned

KEY = "otherqueue"
SEED = 2213
NAME = "Is This the Queue for the Other Queue"
DESCRIPTION = "It starts outside. It goes four times round, and people have brought sandwiches. The core is a small girl, and she is at the front. She has been in it since she was a baby. Her mother had the place before her, and her grandmother before that, and there was a man in the family who is supposed to have seen the door. Everybody is very good about it. Nobody pushes. If you have to go off for a minute then somebody will keep your place, and will mention it for years. This morning she turned round, and she asked the lady behind her what it was for. The lady said, well. Then she asked the man behind. It is going back along the line now. You can hear it go. It has been round twice already, and nobody has said anything yet, but some of them have started to look at their shoes."
ORIGIN = {
    "maker": "a line, and everybody joining the end of it",
    "today": "if there are enough people in front of you, you do not ask",
    "needs": "a long spiral of people standing in line on the inside of the cave, every one with a hat, and a small girl at the front with her hand up",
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


COLS, START, PITCH = 27, -1.75, 2.45                            # so many to a turn, and the next turn just over their heads


def queue(w):
    """Nobody pushes."""
    many = 0
    for n in range(-14, 150):
        x = n + 0.18 * math.sin(n * 2.1)
        d, a, up = roll(x, PITCH * n / COLS, COLS, START)
        if d @ Z > 0.66:
            break
        s = np.cross(up, d)
        one = 1000 * math.sin(a) * math.tau / COLS
        w.part = "line"
        w.plate(d * 1060, d, s, (0.20 * one, 0.12 * one, 0.92 * one), W.BLUE)
        many += 1
        v = W.unit(-up * 0.86 - d * 0.50)                       # they stand with their heads to the middle
        tall = (1.0, 0.82, 1.1, 0.92, 0.62)[n % 5] * one
        wide = (0.25, 0.32, 0.22, 0.28, 0.20)[(n * 3) % 5] * one
        team, other = ((GOLD, RUBY), (JADE, GOLD), (RUBY, JADE))[n % 3]
        c = d * 1040
        w.part = "body"
        limb(w, [c + v * 0.10 * one, c + v * 0.45 * tall, c + v * 0.95 * tall], wide, team, 0.24 * one, lambda t: 1.15 - 0.45 * t)
        h = c + v * (tall + 0.24 * one)
        w.part = "head"
        ball(w, h, 0.29 * one, v, other, 0.24 * one, 0.07 * one)
        face = W.unit(-d - up * 0.2)
        for e in (-1, 1):
            w.plate(h + face * 0.31 * one + s * 0.10 * e * one, face, v, (0.12 * one, 0.05 * one, 0.16 * one), W.BLUE)
        w.part = "hat"
        t = h + v * 0.20 * one
        kind = n % 4
        if kind == 0:
            turned(w, t, v, [(0, 0.34 * one), (0.05 * one, 0.20 * one), (0.36 * one, 0.20 * one)], lambda q, g: team, course=0.18 * one, pane=0.2 * one, thick=0.06 * one)
        elif kind == 1:
            ball(w, t + v * 0.16 * one, 0.10 * one, v, team, 0.09 * one, 0.05 * one)
        elif kind == 2:
            limb(w, [t, t + v * 0.30 * one, t + v * 0.42 * one + s * 0.12 * one], 0.16 * one, team, 0.14 * one, lambda q: 1.2 - 0.9 * q)
        else:
            w.ring(t, v, 0.22 * one, 9, 0.12 * one, 0.10 * one, team, fill=0.94)
        w.part = "bag"
        if n % 3 == 1:                                          # people have brought sandwiches
            b = c + v * 0.32 * one + s * 0.40 * one
            w.plate(b, s, v, (0.30 * one, 0.18 * one, 0.24 * one), other)
            w.rod([b + v * 0.15 * one, c + v * 0.62 * tall + s * 0.20 * one], 0.07 * one, 0.05 * one, 0.16 * one, team, normal=face, fill=0.9)


def girl(w):
    """She asked the lady behind her what it was for."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.28 * e, 0.10, ((24, JADE, 42), (62, W.BLUE, 32), (86, RUBY, 18)))
        limb(w, [dirn(0.12 * e, 0.44) * 490, dirn(0.28 * e, 0.54) * 498, dirn(0.46 * e, 0.44) * 488], 13, RUBY, 36)
        for k in range(3):                                      # and two bunches
            ball(w, s * e * (500 + 76 * k) + UP * (230 - 66 * k), 62 - 9 * k, UP, RUBY, 32, 15)
        w.ring(s * e * 452 + UP * 216, W.unit(s * e + UP * 0.3), 44, 14, 18, 14, JADE, fill=0.94)
    m = dirn(0, -0.32)
    w.ring(m * 474, m, 26, 16, 22, 12, RUBY, fill=0.94)
    turned(w, dirn(0, -0.08) * 440, dirn(0, -0.08), [(0, 34), (30, 30), (46, 9)], lambda t, q: GOLD, course=20, pane=24, thick=10)
    w.part = "hair"
    for i in range(-9, 10):
        a = 0.105 * i
        limb(w, [W.unit(UP + s * math.sin(a) * 1.0 + f * 0.86) * 474, W.unit(UP + s * math.sin(a) * 1.1) * 478, W.unit(UP + s * math.sin(a) - f * 0.9) * 470], 24, RUBY, 46)
    w.part = "hand"                                             # she has put her hand up
    P = [-s * 400 - UP * 260 + f * 60, -s * 640 - UP * 200 + f * 160, -s * 690 + UP * 90 + f * 190, -s * 640 + UP * 330 + f * 170]
    limb(w, P, 38, JADE, 44)
    c = P[-1] + UP * 40
    ball(w, c, 46, UP, GOLD, 26, 13)
    for k in range(4):
        g = 0.30 * (k - 1.5)
        limb(w, [c + UP * 40, c + (UP * math.cos(g) + s * math.sin(g)) * 122], 12, GOLD, 30)


def build(w):
    girl(w)
    queue(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > 0.0 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "hair", "hand", "head", "bag", "body", "hat", "line")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Labyrinths", "cytoplasm": ("Endgame", "even"), "sky": "Slowcoaches"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Penguin", "element": "Mass", "count": 3},
    {"species": "Koala", "element": "Time", "count": 4},
    {"species": "Horsefly", "element": "Charge", "count": 4},
    {"species": "Ladybird", "element": "Space", "count": 2},
    {"species": "Ant", "element": "Mass", "count": 3},
]
HIVES = []
