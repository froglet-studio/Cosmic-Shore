"""A small neat house a long way into the wood, with a fire in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, box, eye, floor, limb, seen, turned

KEY = "notkevin"
SEED = 2857
NAME = "It Is Not Kevin"
DESCRIPTION = "She gets three days to guess, and three guesses a day. That is what he said, and he has been very fair about it. He has written them all up on the wall, so that there can be no argument afterwards. It is not Colin. It is not Dave. She came back on the second day with a list, and she had got most of them from the greengrocer. It is not Tim, or Brian, or Norman. The core is the little man. He is so happy. He has got the kettle on for when it is all over, and he has cleared out the box room, and he has bought a small hat. He is dancing round the fire on one leg, and he is singing a song that he made up himself, and it is a very good song, except that it has his name in it. It is in the last line. It is in all of the last lines. There is a tree by the window with a good broad branch, and somebody is sitting up there in the dark with a pencil. She has stopped him twice, to ask about the spelling."
ORIGIN = {
    "maker": "a room full of straw, and a promise made in a hurry",
    "today": "nobody can keep a secret and a tune",
    "needs": "a dark wall written all over with names, each with a line through it, reels of gold thread and bundles of straw, a fire, and a small man in a tall hat with his eyes shut, singing",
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

FONT = {"K": ("1001", "1010", "1100", "1010", "1001"), "E": ("111", "100", "110", "100", "111"), "V": ("10001", "10001", "01010", "01010", "00100"), "I": ("1", "1", "1", "1", "1"),
        "N": ("1001", "1101", "1011", "1001", "1001"), "C": ("0111", "1000", "1000", "1000", "0111"), "O": ("0110", "1001", "1001", "1001", "0110"), "L": ("100", "100", "100", "100", "111"),
        "D": ("1110", "1001", "1001", "1001", "1110"), "A": ("0110", "1001", "1111", "1001", "1001"), "T": ("111", "010", "010", "010", "010"), "M": ("10001", "11011", "10101", "10001", "10001"),
        "B": ("1110", "1001", "1110", "1001", "1110"), "R": ("1110", "1001", "1110", "1010", "1001"), "S": ("0111", "1000", "0110", "0001", "1110"), "<": ("001", "010", "100", "010", "001"),
        "P": ("1110", "1001", "1110", "1000", "1000"), "G": ("0111", "1000", "1011", "1001", "0111"), "H": ("1001", "1001", "1111", "1001", "1001"), "Y": ("101", "101", "010", "010", "010")}


def word(w, text, x, y, size, team, lean=0.0, radius=1010.0, zoom=0.72):
    """Written on the wall, a small plate for every spot of ink."""
    rows = ["0".join(FONT[c][r] for c in text) for r in range(5)]
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c == "0":
                continue
            a, b = (i - (len(row) - 1) / 2) * size, (2 - j) * size
            u, v = x + a * math.cos(lean) - b * math.sin(lean), y + a * math.sin(lean) + b * math.cos(lean)
            p, one, right, up, look = seen(u, v, radius, zoom=zoom)
            if p[2] < 0.80 * radius and math.hypot(u, v) * zoom > 0.53:
                w.plate(p, look, W.unit(up * math.cos(lean) - right * math.sin(lean)), (size * 0.93 * one * np.linalg.norm(right), 13, size * 0.93 * one * np.linalg.norm(up)), team)

GUESSES = (("KEVIN", -1.33, 0.62, 0.044, RUBY, 0.08), ("COLIN", 1.30, 0.66, 0.041, JADE, -0.10), ("DAVE", -1.50, 0.10, 0.040, JADE, -0.06), ("TIM", 1.38, 0.16, 0.046, RUBY, 0.10), ("BRIAN", -1.38, -0.42, 0.038, RUBY, 0.05),
           ("NORMAN", 1.42, -0.36, 0.037, JADE, 0.04), ("BOB", 0.0, 0.92, 0.044, RUBY, 0.0), ("IAN", -0.72, 0.90, 0.037, JADE, 0.12), ("ALAN", 0.75, 0.93, 0.034, RUBY, -0.10), ("KEITH", -2.10, 0.50, 0.041, JADE, 0.0),
           ("SAM", 2.05, 0.46, 0.044, RUBY, 0.0), ("GREG", -2.15, -0.20, 0.040, RUBY, 0.0), ("BARRY", 2.15, -0.16, 0.037, JADE, 0.0), ("LEO", -2.0, 1.05, 0.042, RUBY, 0.1), ("PHIL", 1.95, 1.08, 0.040, JADE, 0.0))


def names(w):
    """So that there can be no argument afterwards."""
    for text, x, y, size, team, lean in GUESSES:
        w.part = "name"
        word(w, text, x, y, size, team, lean)
        w.part = "struck"                                       # with a line through it
        half = size * (len(text) * 2.4 + 0.6)
        n = max(3, int(2 * half / 0.10))
        for i in range(n):
            t = -half + 2 * half * (i + 0.5) / n
            p, one, right, up, look = seen(x + t * math.cos(lean + 0.10), y + t * math.sin(lean + 0.10), 985, zoom=0.72)
            if p[2] < 780:
                o = right * math.cos(lean + 0.10) + up * math.sin(lean + 0.10)
                w.plate(p, look, W.unit(o), (0.030 * one, 11, 2 * half / n * 0.94 * one * np.linalg.norm(o)), GOLD)


def fire(w):
    """He has got the kettle on."""
    c = seen(-0.10, -0.98, 800, zoom=0.72)[0]
    w.part = "fire"
    for k in range(9):
        g = math.tau * k / 9
        o = X * math.cos(g) + Z * math.sin(g)
        limb(w, [c + o * 80, c + o * 76 + UP * 50, c + o * (24 + 14 * (k % 3)) + UP * (120 + 26 * (k % 3))], 24, RUBY if k % 2 else GOLD, 27, lambda t: 1.2 - 0.9 * t)
    for k in range(5):
        g = math.pi * k / 5
        o = X * math.cos(g) + Z * math.sin(g)
        limb(w, [c - UP * 24 - o * 126, c - UP * 24 + o * 126], 17, JADE, 34)
    w.part = "reel"                                             # a room full of straw
    for x, y, k in ((1.05, -0.86, 1.0), (1.46, -0.90, 0.8), (-1.15, -0.92, 1.0), (-1.56, -0.88, 0.8)):
        q = seen(x, y, 830, zoom=0.72)[0]
        if k == 1.0:
            for e in (-1, 1):
                turned(w, q + UP * 62 * e, UP, [(-9, 40), (-8, 84), (8, 84), (9, 40)], lambda t, a: JADE, 24, 26, 9)
            turned(w, q, UP, [(-50, 60), (50, 60)], lambda t, a: GOLD, 17, 24, 11)
        else:
            for i in range(26):
                g = i * 2.39996
                o = (X * math.cos(g) + Z * math.sin(g)) * 11 * math.sqrt(i)
                w.plate(q + o * (1.35 if i % 2 else 1.0) + UP * (22 if i % 2 else -22), W.unit(o + Z * 0.3), W.unit(UP + o * 0.012), (11, 9, 150), GOLD)
            w.ring(q, UP, 62, 17, 15, 16, RUBY, fill=0.95)


def window(w):
    """Somebody is sitting up there in the dark with a pencil."""
    d = at(0.05, -math.pi / 2 - 1.9)
    c = d * 1040
    s = W.unit(np.cross(UP, d))
    w.part = "window"
    for i in range(-4, 5):
        for j in range(-4, 5):
            if abs(i) == 4 or abs(j) == 4:
                w.plate(c + s * 46 * i + UP * 46 * j, -d, UP, (44, 26, 44), JADE)
    w.part = "queen"
    limb(w, [c + s * 190 - UP * 90, c - s * 190 - UP * 70], 21, RUBY, 36)
    h = c - UP * 20 - d * 10
    turned(w, h - UP * 40, UP, [(0, 48), (60, 26)], lambda t, a: JADE, 28, 26, 10)
    ball(w, h + UP * 50, 34, UP, GOLD, 19, 9)
    for i in range(7):
        g = math.tau * i / 7
        w.plate(h + UP * 92 + (s * math.cos(g) + d * math.sin(g)) * 25, W.unit(s * math.cos(g) + d * math.sin(g)), UP, (19, 9, 30), RUBY)
    limb(w, [h + UP * 10 - d * 30, h + UP * 40 - d * 90 + s * 30], 7, GOLD, 23)


def man(w):
    """He is so happy."""
    w.part = "face"
    for e in (-1, 1):
        arc(w, Z, UP, [(0.14 * e, 0.06), (0.24 * e, 0.17), (0.34 * e, 0.20), (0.44 * e, 0.17), (0.54 * e, 0.06)], 28, 20, RUBY)
        arc(w, Z, UP, [(0.14 * e, 0.34), (0.34 * e, 0.46), (0.54 * e, 0.36)], 24, 20, RUBY)
        limb(w, [W.unit(-X * e + UP * 0.05 + Z * 0.15) * 455, W.unit(-X * e + UP * 0.16 + Z * 0.15) * 535, W.unit(-X * e + UP * 0.34 + Z * 0.12) * 610], 40, GOLD, 32, lambda t: 1.2 - 0.95 * t)
    ball(w, spot(Z, 0, -0.06, 512)[0], 46, UP, RUBY, 24, 10)
    p, d = spot(Z, 0, -0.32, 486)
    w.ring(p, d, 42, 24, 18, 13, RUBY, fill=0.95)
    w.part = "beard"
    for k in range(13):
        x = (k - 6) * 0.115
        p = spot(Z, x, -0.56 + 0.5 * x * x, 486)[0]
        limb(w, [p, p - UP * 80 + Z * 46 + X * 20 * math.sin(k * 2), p - UP * (150 - 9 * abs(k - 6)) + Z * 50 + X * 30 * math.sin(k * 2 + 1)], 22, W.BLUE, 28, lambda t: 1.15 - 0.75 * t)
    w.part = "hat"
    pts = [UP * 420, UP * 530, UP * 640 + X * 30, UP * 730 + X * 110, UP * 770 + X * 210]
    limb(w, pts, 215, JADE, 42, lambda t: 1.12 - 1.02 * t)
    n = 34
    for i in range(n):
        g = math.tau * i / n
        o = X * math.cos(g) + Z * math.sin(g)
        w.plate(UP * 398 + o * 262, W.unit(o + UP * 0.5), np.cross(UP, o), (62, 22, math.tau * 262 / n * 0.94), GOLD)
    ball(w, pts[-1] + X * 30, 34, UP, GOLD, 20, 9)


def build(w):
    man(w)
    fire(w)
    window(w)
    names(w)
    wall(w, hole=lambda d: d @ Z > 0.76, rows=24, wide=190)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.3 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "beard", "hat", "fire", "reel", "queen", "window", "struck", "name")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Knot", "membrane": "Hauntedhouse", "cytoplasm": ("Grain", "even"), "sky": "Murk"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Morel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Tendril", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Weaver", "element": "Mass", "count": 4},
    {"species": "Fox", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
    {"species": "Mouse", "element": "Mass", "count": 3},
]
HIVES = []
