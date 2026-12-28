"""A front room, at a quarter past four, with the tea out, and something in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, eye, floor, limb, picture, seen, turned

KEY = "nobodymentioned"
SEED = 2423
NAME = "Nobody Has Mentioned It"
DESCRIPTION = "They have been very good about it. They have talked about the weather. They have talked about the bypass. Mrs Pell said that it was close in here, and then she went red, and somebody quickly passed the sugar. The wallpaper has gone at one end, where it leaned. There is a tail in the hall. The vicar had to come in by the window, and he said that what a good idea it was, and that he often did. The core is the elephant. It did not mean to be a difficulty. It was only passing, and the door was open, and it has got as far as it can go. It would be glad if somebody would say something. It has been holding a cup and saucer for forty minutes and it does not take sugar. It has decided to count to a hundred, and then it is going to bring it up itself."
ORIGIN = {
    "maker": "a small front room and an open door",
    "today": "the biggest thing here is the one that nobody has said",
    "needs": "an elephant's face that fills the end of the cave, with its trunk coming right out into the room to hold a teacup",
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

ZOOM = 0.69                                                     # so that all of it shows from the way in


def here(x, y, radius=1040.0):
    return seen(x, y, radius, zoom=ZOOM)



def elephant(x, y):
    """It did not mean to be a difficulty."""
    m, e = abs(x), 1 if x > 0 else -1
    head = math.hypot(x / 1.02, (y - 0.30) / 1.18)
    ear = math.hypot((m - 1.52) / 0.86, (y - 0.20 + 0.18 * (m - 1.5)) / 1.18)
    if math.hypot(m - 0.70, (y - 0.42) * 1.15) < 0.085:
        return "eye", W.BLUE
    if math.hypot(m - 0.70, (y - 0.42) * 1.35) < 0.185:
        return "eye", GOLD
    if abs(y - 0.72 + 0.35 * (m - 0.7) ** 2) < 0.05 and abs(m - 0.70) < 0.26:
        return "line", RUBY, -0.2 * e, (0.8, 1)
    if head < 1:
        if head > 0.93:
            return "line", RUBY, math.atan2(y - 0.3, x) + math.pi / 2
        return "skin", JADE, 0.10 * e * math.sin(5 * y), (0.94, 0.94)
    if ear < 1:
        if ear > 0.92:
            return "line", RUBY, math.atan2(y - 0.2, m - 1.52) * e + math.pi / 2
        if ear < 0.66:
            return "ear", RUBY if int((m * 1.0 + y * 0.4) / 0.11) % 2 else GOLD, 1.2 * e, (0.9, 0.95)
        return "skin", JADE, math.atan2(y - 0.2, m - 1.52) * e, (0.9, 0.95)
    if y < -1.02:                                               # the skirting board
        return "wood", GOLD if y < -1.12 else RUBY, 0, (0.75, 1.0)
    s = (x + 9) % 0.44 / 0.44                                   # and the wallpaper
    if abs(s - 0.5) < 0.13:
        return "paper", W.BLUE, math.pi / 4, (0.85, 0.85)
    if s < 0.10 or s > 0.90:
        return "paper", GOLD, math.pi / 2, (0.35, 1.0)
    return None


def trunk(w):
    """It has been holding a cup and saucer for forty minutes."""
    s = -X
    P = [Z * 455 + UP * 60, Z * 520 - UP * 90, Z * 560 - UP * 260, Z * 600 - UP * 420, Z * 690 - UP * 500 + s * 60, Z * 780 - UP * 440 + s * 150, Z * 800 - UP * 330 + s * 200]
    w.part = "trunk"
    limb(w, P, 96, JADE, 34, lambda t: 1.0 - 0.66 * t)
    w.part = "tusk"
    for e in (-1, 1):
        a = Z * 440 + s * e * 215 - UP * 150
        limb(w, [a, a + Z * 110 - UP * 110 + s * e * 40, a + Z * 240 - UP * 130 + s * e * 60, a + Z * 340 - UP * 60 + s * e * 50], 30, GOLD, 30, lambda t: 1.0 - 0.8 * t)
    cup(w, Z * 800 - UP * 296 + s * 206, 1.5, RUBY)
    w.part = "brow"
    for k in range(4):                                          # it is thinking about something to say
        arc(w, Z, UP, [(-0.42 + 0.03 * k, 0.40 + 0.17 * k), (0, 0.46 + 0.17 * k), (0.42 - 0.03 * k, 0.40 + 0.17 * k)], 18, 16, RUBY, 40, 474)


def cup(w, c, big, team):
    """There is tea in it."""
    w.part = "cup"
    turned(w, c, UP, [(0, 40 * big), (6 * big, 48 * big)], lambda t, f: GOLD, 14 * big, 24 * big, 7)
    turned(w, c + UP * 10 * big, UP, [(0, 16 * big), (14 * big, 28 * big), (44 * big, 34 * big)], lambda t, f: team if t < 0.7 else GOLD, 15 * big, 20 * big, 7)


def tea(w):
    """They have talked about the bypass."""
    for k in range(7):
        d = at(-0.50 - 0.06 * (k % 2), -math.pi / 2 + 0.56 * (k - 3))
        c = d * 900
        w.part = "table"
        w.ring(c, UP, 44, 9, 50, 12, RUBY, fill=0.95)
        w.ring(c, UP, 88, 14, 36, 12, GOLD, fill=0.95)
        limb(w, [c - UP * 12, c - UP * 120], 11, RUBY, 34)
        cup(w, c + UP * 14 + X * 42, 1.0, (JADE, RUBY)[k % 2])
        cup(w, c + UP * 14 - X * 42, 1.0, (RUBY, JADE)[k % 2])


def build(w):
    trunk(w)
    tea(w)
    picture(w, elephant, 0.078, zoom=ZOOM)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > 0.1 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "trunk", "tusk", "brow", "cup", "table", "eye", "line", "ear", "skin", "wood", "paper")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Weddingcake", "membrane": "Teacupstorm", "cytoplasm": ("Laundry", "even"), "sky": "Seaside"}
FLORA = [
    {"species": "Palm", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.0},
    {"species": "Wisteria", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Acacia", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Elephant", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Weaver", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
