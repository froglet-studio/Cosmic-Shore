"""What a melon sees when it is put down on the little window at the till."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, picture, seen, stare, turned

KEY = "baggingarea"
SEED = 2659
NAME = "Please Wait for Somebody"
DESCRIPTION = "It has been over the red light four times. It has been over it slowly. It has been turned round, and rubbed on a sleeve, and shown to it upside down. The till has said that it does not know what that is. It said so quite loudly. The core is a melon. It has not got any stripes. Everything else in the basket has stripes, the soup has them, and the string has them, and the little cake has them twice, and it went beep, and it was all right. The melon thought that it had been going to a party. Now there is a lamp on a stick, and it has gone red, and there are nine people. One of them has sighed. There is a girl coming with a key, but she has stopped to talk to a man about some eggs. It would like to say what it is. It is round. It is yellow. It has come such a long way to be here."
ORIGIN = {
    "maker": "a clever machine, and a field with the sun on it",
    "today": "you can be perfectly good and still not come up on the list",
    "needs": "tall stripes thick and thin right round the wall with their numbers along the bottom, one red line of light across them, a lamp on a stick, and a round yellow melon with nothing to show",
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

ZOOM = 0.80
CODE = "1101001100110100101111001110100100110111010011010110010001101011001110100110110010100111"
DIGIT = {"0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001", "5": "111100111001111", "6": "111100111101111", "7": "111001001001001", "8": "111101111101111", "9": "111101111001111"}
WORD = "0701465120394"


def stripes(x, y):
    """Everything else in the basket has stripes."""
    i = math.floor(x / 0.058 + len(CODE) / 2)
    if not 0 <= i < len(CODE):
        return "edge", W.BLUE, 0.0, (0.5, 0.5)
    if -0.885 < y < -0.66:                                      # the numbers, for if it goes wrong
        a = (x + 1.95) / 0.30
        k, u = math.floor(a), a - math.floor(a)
        if 0 <= k < 13 and u < 0.62:
            r, c = math.floor((-0.66 - y) / 0.045), math.floor(u / 0.62 * 3)
            if 0 <= r < 5 and DIGIT[WORD[k]][r * 3 + c] == "1":
                return "digit", GOLD
        return None
    if y < -0.885:
        return None
    if CODE[i] == "1":
        return "stripe", JADE if i % 13 else RUBY
    return None


def light(w):
    """It has been over it slowly."""
    w.part = "line"
    for i in range(80):
        x = -2.3 + 4.6 * (i + 0.5) / 80
        if abs(x) * ZOOM < 0.50:
            continue
        for y, wide in ((0.16, 0.058),):
            p, one, right, up, look = seen(x, y, 985, zoom=ZOOM)
            if p[2] < 850:
                w.plate(p, look, W.unit(right), (wide * one, 16, 0.054 * one * np.linalg.norm(right)), RUBY)
    w.part = "fan"                                              # from the little window underneath
    for k in range(-6, 7):
        if k == 0:
            continue
        a = -UP * 1010 + Z * 60 + X * 9 * k
        o = W.unit(X * 0.135 * k + UP * 0.72 + Z * 0.62)
        for i in range(9):
            q = a + o * (60 + 74 * i)
            if np.linalg.norm(q) > 505:
                w.plate(q, np.cross(o, X), o, (7, 7, 56), RUBY)
    w.part = "window"
    for i in range(-4, 5):
        for j in range(-3, 4):
            edge = abs(i) == 4 or abs(j) == 3
            w.plate(-UP * 1060 + X * 62 * i + Z * (62 * j + 60), UP, X, (59, 26 if edge else 10, 59), GOLD if edge else RUBY if (i + j) % 2 == 0 else W.BLUE)


def stick(w):
    """It has gone red."""
    w.part = "lamp"
    c = -X * 610 + Z * 330
    limb(w, [c - UP * 690, c + UP * 250], 14, JADE, 42)
    turned(w, c + UP * 250, UP, [(0, 40), (10, 58), (116, 58), (126, 44), (134, 12)], lambda t, a: RUBY, 27, 30, 11)
    for i in range(3):
        w.ring(c + UP * 310, UP, 96 + 34 * i, 11, 9, 20 + 6 * i, GOLD, fill=0.5)


def basket(w):
    """And it was all right."""
    w.part = "soup"
    c = X * 620 - UP * 430 + Z * 330
    turned(w, c, UP, [(0, 60), (4, 84), (170, 84), (174, 60)], lambda t, a: GOLD if t < 0.22 or t > 0.80 else RUBY if int(a / math.tau * 24) % 2 else W.BLUE, 30, 22, 10)
    w.part = "string"
    ball(w, X * 640 - UP * 160 + Z * 300, 66, W.unit(UP + X * 0.4), lambda o: JADE if int(o[1] * 9 + o[0] * 7 + 40) % 3 else GOLD, 22, 10)
    w.part = "cake"
    c = X * 760 + UP * 60 + Z * 200
    turned(w, c, UP, [(0, 40), (52, 58)], lambda t, a: GOLD if int(a / math.tau * 20) % 2 else RUBY, 28, 18, 9)
    ball(w, c + UP * 74, 52, UP, W.BLUE, 24, 10, tall=0.7, skip=lambda o: o[1] < -0.3)
    ball(w, c + UP * 122, 17, UP, RUBY, 13, 8)


def melon(w):
    """It is round. It is yellow."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.33 * e, 0.10, ((22, RUBY, 38), (60, W.BLUE, 34), (84, JADE, 16)))
        arc(w, Z, UP, [(0.14 * e, 0.50), (0.32 * e, 0.44), (0.50 * e, 0.30)], 22, 18, RUBY)
    arc(w, Z, UP, [(-0.20, -0.42), (-0.08, -0.33), (0.08, -0.33), (0.20, -0.42)], 24, 18, RUBY)
    w.part = "net"                                              # and that is not stripes, it has asked
    for k in range(12):
        for e in (-1, 1):
            pts = [at(la, math.tau * k / 12 + e * 0.52 * (la + 1.2)) * 474 for la in np.linspace(-1.2, 1.2, 17)]
            for a, b in zip(pts, pts[1:]):
                m = W.unit(a + b)
                if m @ Z < 0.45:
                    w.plate(m * (474 + 9 * e), m, W.unit(b - a), (11, 12, np.linalg.norm(b - a) * 0.93), W.BLUE)
    limb(w, [UP * 440, UP * 520 + X * 10, UP * 560 + X * 60], 26, JADE, 28, lambda t: 1.1 - 0.4 * t)


def build(w):
    melon(w)
    stick(w)
    basket(w)
    light(w)
    picture(w, stripes, 0.0452, zoom=ZOOM, far=2.0, size=1.0)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > 0.1 else JADE if d[1] > 0.35 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "net", "lamp", "soup", "string", "cake", "line", "fan", "window", "digit")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Itpicksupeverything", "cytoplasm": ("Harvest", "globes"), "sky": "Itsaideverytenminutes"}
FLORA = [
    {"species": "Heliconia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "PixieCup", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Cocoa", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Weevil", "element": "Mass", "count": 4},
    {"species": "Toucan", "element": "Time", "count": 4},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Ladybird", "element": "Space", "count": 2},
    {"species": "Ant", "element": "Mass", "count": 3},
]
HIVES = []
