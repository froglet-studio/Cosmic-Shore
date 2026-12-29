"""The puzzle page at the back of a comic, done as far as seven."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, picture, seen, stare, turned

KEY = "tendifferences"
SEED = 2903
NAME = "There Are Ten Differences"
DESCRIPTION = "They are the same. You would say that they were the same. There is a house on the one side, and there is a house on the other, and a boat, and a tree, and a cat on the roof. There are ten differences. It says so underneath. Somebody has found seven of them, in biro, and then their tea was ready. The core is the twins. It is both of them. They have been in this room for the whole of their lives, one on each side, and people come in, and they look from the one to the other, and back, and they screw up their eyes. That is all that anybody has ever wanted to know about them. He has got a chimney and she has not. He has got the bird. Her cat is awake. There are only ten, and there are a thousand things in there that are just alike, and nobody has ever put a ring round one of those. She likes the boat best. So does he. They have never told anybody, because nobody has asked."
ORIGIN = {
    "maker": "one picture, drawn twice by somebody with a sense of humour",
    "today": "people will look all day for what is different",
    "needs": "the same bright picture on both sides, a house, a tree, a boat, a sun and a cat, turned about like a mirror, with ten small things not the same, seven of them ringed in pen, and a core that is half one twin and half the other",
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


def line(w, pts, wide, team, zoom=0.72, radius=1040.0, step=0.055, gap=0.9, thick=16):
    """A bent line in the picture round the way in: one long plate after another, each lying the way the line goes."""
    pts = [np.array([x, y, 0.0]) for x, y in pts]
    pts = W.resample(pts, step)
    for a, b in zip(pts, pts[1:]):
        m, d = (a + b) / 2, b - a
        if math.hypot(m[0], m[1]) * zoom < 0.52:
            continue
        p, one, right, up, look = seen(m[0], m[1], radius, zoom=zoom)
        if p[2] > 0.80 * radius:
            continue
        o = right * d[0] + up * d[1]
        w.plate(p, look, W.unit(o), (wide * one, thick, np.linalg.norm(o) * one * gap), team)

ZOOM = 0.61


def scene(x, y):
    """The same on the one side as on the other. Nearly."""
    s = 1 if x > 0 else -1
    x = abs(x)
    her = s > 0
    if x < 0.05:
        return ("fold", W.BLUE) if abs(y) > 0.7 else None
    if x > 2.0 or abs(y) > 1.18:
        return ("frame", RUBY) if x < 2.10 and abs(y) < 1.27 else None
    if y < -0.62:                                               # the water, and the boat on it
        a, b = x - 1.25, y + 0.62
        if -0.16 < b + 0.02 and abs(a) < 0.40 + b * 0.9 and b < 0.0:
            return "boat", RUBY
        wave = math.sin(9 * x + 3 * math.sin(2 * y * 5))
        return ("wave", JADE) if abs(y + 0.76 + 0.03 * wave) < 0.032 or abs(y + 0.96 + 0.03 * wave) < 0.032 else ("sea", W.BLUE)
    if -0.62 <= y < 0.0 and abs(x - 1.25) < 0.026:
        return "boat", GOLD
    if -0.55 < y < -0.05 and 1.28 < x < 1.28 + 0.36 * (1 - (y + 0.55) / 0.50):
        return "sail", (RUBY if her and -0.38 < y < -0.24 else GOLD)                       # 1: a stripe on the sail
    if 0.03 <= y < 0.12 and 1.25 < x < 1.42 and not her:
        return "sail", RUBY                                     # 2: a flag
    if math.hypot(x - 1.72, y - 0.84) < 0.17:
        return "sun", GOLD
    g = math.atan2(y - 0.84, x - 1.72)
    r = math.hypot(x - 1.72, y - 0.84)
    if 0.21 < r < 0.31 and math.cos(8 * g) > 0.45 and not (her and -0.4 < g < 0.4):
        return "sun", GOLD                                      # 3: a ray gone
    if math.hypot((x - 1.02) / 0.22, (y - 0.96) / 0.09) < 1 or math.hypot((x - 1.12) / 0.13, (y - 1.03) / 0.10) < 1:
        return "cloud", JADE
    if not her and abs(y - 0.62 - 0.35 * abs(x - 1.34)) < 0.028 and abs(x - 1.34) < 0.13:
        return "bird", RUBY                                     # 4: the bird
    # the house stands nearer the middle, on its own bank
    if 0.72 < x < 1.20 and -0.50 < y < 0.10:
        if 0.90 < x < 1.02 and y < -0.20:
            return "door", (JADE if her else GOLD)              # 5: the door
        if 1.05 < x < 1.15 and -0.12 < y < 0.0:
            return "window", GOLD
        if 0.77 < x < 0.87 and -0.12 < y < 0.0:
            return ("window", GOLD) if not her else ("house", RUBY)                        # 6: a window
        return "house", RUBY
    if 0.10 <= y < 0.42 and abs(x - 0.96) < 0.34 * (1 - (y - 0.10) / 0.34):
        return "roof", JADE
    if not her and 1.08 < x < 1.16 and 0.20 < y < 0.48:
        return "chimney", RUBY                                  # 7: the chimney
    a, b = x - 1.72, y                                          # a tree
    if abs(a) < 0.045 and -0.62 < y < 0.02:
        return "trunk", GOLD
    if math.hypot(a / 0.23, (b - 0.20) / 0.27) < 1:
        fruit = min(math.hypot(a - p, b - q) for p, q in ((-0.10, 0.28), (0.09, 0.32), (0.0, 0.12), (0.11, 0.10)) if not (her and p == 0.0))
        return ("fruit", RUBY) if fruit < 0.036 else ("tree", JADE)                        # 8: an apple
    if y < -0.50:
        return "bank", JADE
    return "sky", W.BLUE, 0.0, (0.60, 0.60)


FOUND = ((1.42, -0.32, 0.17), (-1.35, 0.08, 0.14), (2.00, 0.84, 0.14), (-1.34, 0.66, 0.17), (0.96, -0.36, 0.15), (0.82, -0.06, 0.12), (-1.12, 0.36, 0.15))


def biro(w):
    """Somebody has found seven of them."""
    w.part = "biro"
    for i, (x, y, r) in enumerate(FOUND):
        if x > 1.9:
            x = 1.92
        pts = [(x + r * (1 + 0.10 * math.sin(g + i)) * math.cos(g), y + r * (1 + 0.08 * math.cos(2 * g + i)) * math.sin(g)) for g in np.linspace(0.4 + i, 0.4 + i + math.tau * 1.06, 18)]
        line(w, pts, 0.026, GOLD if i % 2 else RUBY, ZOOM, radius=985, step=0.055)


def cats(w):
    """Her cat is awake."""
    for e in (-1, 1):
        c = seen(0.86 * e, 0.44, 930, zoom=ZOOM)[0]
        w.part = "cat"
        ball(w, c, 38, UP, GOLD, 21, 9, tall=1.1)
        h = c + UP * 56
        ball(w, h, 29, UP, GOLD, 17, 8)
        for q in (-1, 1):
            w.plate(h + UP * 32 + X * 16 * q, Z, UP, (17, 10, 22), GOLD)
            w.plate(h + Z * 29 + X * 11 * q + UP * 3, Z, UP if e > 0 else X, (7, 8, 15), RUBY)                       # 9: her cat is awake
        limb(w, [c - UP * 26 - X * 30 * e, c - UP * 60 - X * 58 * e, c - UP * 20 - X * 88 * e], 9, GOLD, 20)


def twins(w):
    """It is both of them."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.36 * e, 0.10, ((20, RUBY, 34), (54, W.BLUE, 32), (76, RUBY, 14)))
        arc(w, Z, UP, [(0.18 * e, 0.40), (0.36 * e, 0.45), (0.54 * e, 0.39)], 22, 18, RUBY)
        arc(w, Z, UP, [(0.10 * e, -0.33), (0.22 * e, -0.38), (0.34 * e, -0.31)], 24, 18, RUBY)
        for k in range(3):
            p, d = spot(Z, (0.48 + 0.08 * k) * e, -0.13 - 0.04 * (k % 2), 474)
            w.plate(p, d, UP, (15, 13, 15), RUBY)
        p, d = spot(Z, 0.10 * e, -0.08, 480)
        w.plate(p, d, W.unit(UP + X * 0.3 * e), (17, 18, 44), RUBY)
    w.part = "fold"
    for i in range(17):
        a = -1.45 + 2.9 * (i + 0.5) / 17
        d = Z * math.cos(a) + UP * math.sin(a)
        w.plate(d * 476, d, X, (74, 24, 20), W.BLUE)
    w.part = "hair"
    for e in (-1, 1):
        for k in range(6):
            pts = [W.unit(UP * math.cos(q) - X * e * math.sin(q) + Z * (0.40 - 0.16 * k)) * 480 for q in np.linspace(0.10, 1.05 if e < 0 else 1.55, 9)]
            limb(w, pts, 27, RUBY, 38)
    q = W.unit(UP * 0.10 - X + Z * 0.15) * 510                    # 10: a ribbon
    w.part = "ribbon"
    for s in (-1, 1):
        for k in range(2):
            w.plate(q + UP * (28 + 34 * k) * s, W.unit(-X + Z * 0.8), UP, (36 + 24 * k, 15, 32), JADE)
    ball(w, q, 21, UP, GOLD, 15, 8)


def build(w):
    twins(w)
    cats(w)
    biro(w)
    picture(w, scene, 0.060, zoom=ZOOM)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: (GOLD if d[0] > 0 else JADE) if d @ Z > -0.3 else JADE if d[0] > 0 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "hair", "ribbon", "cat", "biro", "sun", "boat", "sail", "house", "roof", "tree")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Comicpage", "cytoplasm": ("Endgame", "even"), "sky": "Window"}
FLORA = [
    {"species": "Willow", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Gull", "element": "Time", "count": 4},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Hare", "element": "Space", "count": 4},
    {"species": "Dragonfly", "element": "Mass", "count": 3},
]
HIVES = []
