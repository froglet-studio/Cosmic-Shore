"""A king on a card, and the other king, who is him, and who has his head where the feet should be."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor, near_line, picture, seen

KEY = "neverwrongwayup"
SEED = 2437
NAME = "He Is Never the Wrong Way Up"
DESCRIPTION = "There are two of him, and they are joined at the sash. Whichever way you put him down there is one who is sitting up nicely with his crown on, and there is one with all the blood going to his head. They have never met. Each of them has heard the other one, down there, breathing. For five hundred years they have both been quite sure which of them is the right way up. It is me, says the king. It is obviously me, says the king. He would like to have some feet. He has had it explained to him that it was feet or this, and that this was thought to be more useful. The knave is just the same. The queen says that she has never noticed. The core is the button that holds the pair of them together, and it is the only one who has seen both of their faces. It says that there is nothing in it."
ORIGIN = {
    "maker": "a card table, and somebody who got tired of turning them over",
    "today": "there is no up until somebody picks you up",
    "needs": "a great playing card with a king at the top and the same king at the bottom, and the core for the clasp in the middle",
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

ZOOM = 0.58                                                     # so that all of it shows from the way in


def here(x, y, radius=1040.0):
    return seen(x, y, radius, zoom=ZOOM)



def suit(x, y, r):
    """A heart."""
    x, y = abs(x) / r, y / r
    return math.hypot(x - 0.48, y - 0.30) < 0.52 or (y < 0.36 and y > -1.0 and x < 0.98 * (y + 1.0) / 1.30)


def letter(x, y):
    """K, as you would expect."""
    return min(near_line(x, y, ((-1.12, 1.62), (-1.12, 1.30))), near_line(x, y, ((-0.94, 1.62), (-1.10, 1.46), (-0.94, 1.30))))


def king(x, y):
    """It is obviously me, says the king."""
    if y < 0:
        got = king(-x, -y - 1e-6)
        return got
    if abs(x) > 1.36 or y > 1.92:
        return None
    if abs(x) > 1.27 or y > 1.83:
        return "edge", GOLD
    m, e = abs(x), 1 if x > 0 else -1
    if letter(x, y) < 0.045:
        return "suit", RUBY
    if suit(x + 1.05, y - 1.08, 0.14):
        return "suit", RUBY
    if y > 1.40 and m < 0.62:                                   # the crown
        if y < 1.52:
            return "crown", RUBY if int((x + 9.05) / 0.123) % 2 else GOLD
        return ("crown", GOLD) if y < 1.60 + 0.24 * abs(math.cos(x * math.pi / 0.41)) else ("card", W.BLUE)
    if math.hypot(x / 0.44, (y - 1.02) / 0.52) < 1 and y > 0.80:            # his face
        if abs(m - 0.19) < 0.062 and abs(y - 1.14) < 0.045:
            return "face", W.BLUE
        if abs(m - 0.19) < 0.13 and 1.245 < y < 1.31:
            return "face", RUBY
        if m < 0.05 and 0.98 < y < 1.12:
            return "face", RUBY
        if 0.86 < y < 0.93 and m < 0.30:                        # and a moustache on it
            return "face", JADE
        return "face", GOLD
    if m < 0.66 - 0.10 * abs(math.sin(9 * y)) and 0.46 < y < 1.40 and (m > 0.40 or y < 0.95):
        return "beard", JADE, e * (1.1 if m > 0.3 else 0.2)     # his beard, and his hair, which curls the same on both sides
    if abs(m - 0.95) < 0.045 and x > 0 and 0.62 < y < 1.72:     # a sword behind his ear, as usual
        return "sword", JADE
    if x > 0 and abs(y - 0.62) < 0.05 and abs(x - 0.95) < 0.17:
        return "sword", RUBY
    if y < 0.72 and m < 0.86:                                   # and his good coat
        return "coat", (RUBY, GOLD, RUBY, W.BLUE)[int((m + 0.8 * y + 9) / 0.115) % 4], 0.0
    return "card", W.BLUE


def clasp(w):
    """It is the only one who has seen both of their faces."""
    s = -X
    w.part = "clasp"
    for r, team in ((0.62, RUBY), (0.76, GOLD), (0.90, RUBY)):
        many = int(math.tau * 474 * math.sin(r) / 50)
        for i in range(many):
            g = math.tau * i / many
            d = Z * math.cos(r) + (s * math.cos(g) + UP * math.sin(g)) * math.sin(r)
            w.plate(d * 474, d, W.unit(np.cross(Z, d)), (52, 16, math.tau * 474 * math.sin(r) / many * 0.94), team)
    for i in range(-5, 6):                                      # with a heart on it, whichever way you look
        for j in range(-5, 6):
            x, y = i * 0.084, j * 0.084
            if suit(x * (1 if y > 0 else -1), y if y > 0 else -y, 0.36) or (abs(x) < 0.10 and abs(y) < 0.1):
                d = W.unit((Z * math.cos(y) + UP * math.sin(y)) * math.cos(x) + s * math.sin(x))
                w.plate(d * 474, d, UP - d * (UP @ d), (37, 16, 37), RUBY)


def pack(w):
    """The rest of the pack are behind him and say nothing."""
    w.part = "pack"
    for k in range(20):
        d = at(0.62 * math.sin(2.4 * k), math.pi / 2 + 1.75 + 0.146 * k)
        c = d * (820 + 60 * (k % 3))
        a = W.unit(UP * math.cos(0.5 * k) + np.cross(UP, d) * math.sin(0.5 * k))
        a = W.unit(a - d * (a @ d))
        b = np.cross(d, a)
        for i in range(-1, 2):
            for j in range(-2, 3):
                w.plate(c + b * i * 40 + a * j * 40, d, a, (37, 9, 37), ((W.BLUE, JADE) if abs(j) == 2 or i else (GOLD, RUBY))[(i + j) % 2])


def build(w):
    clasp(w)
    pack(w)
    picture(w, king, 0.0615, near=0.49, zoom=ZOOM)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "clasp", "pack", "edge", "suit", "crown", "face", "beard", "sword", "coat", "card")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Crowns", "membrane": "Thisisyourcard", "cytoplasm": ("Coronation", "clumps"), "sky": "Highplace"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "Fritillary", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Allium", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Lion", "element": "Mass", "count": 3},
    {"species": "Hornet", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
    {"species": "Swan", "element": "Mass", "count": 3},
]
HIVES = []
