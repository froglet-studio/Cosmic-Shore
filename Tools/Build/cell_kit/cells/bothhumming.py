"""A cave with two sisters in it who have thought of the same song."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, picture, seen

KEY = "bothhumming"
SEED = 2777
NAME = "They Are Both Humming"
DESCRIPTION = "One of them is doing the potatoes. The other one is doing the bit behind the stove that nobody does. They have not said a word since eleven. It is one of those old ones, with no words to it, that you do not know that you know. And it goes out from the one of them in rings, and it goes out from the other one, and they cross. And there are places in the room where the two of them add up, and it is so loud there that the cups are singing. There are places in between where the one goes up just as the other goes down, and it is absolutely quiet, and there is a cat asleep in one. The core is the place in the middle. It is exactly as far from the one as it is from the other, and so it gets everything twice. It had not been going to join in. They have not looked up. In a minute they are both going to do the high bit."
ORIGIN = {
    "maker": "two people who grew up in the same kitchen",
    "today": "it does not take anything away to have somebody on the same note",
    "needs": "rings spreading out from a small singing face at each side until they cross and make a great fan of bright and quiet places over the whole wall, with the core happy in the middle",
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

FROM = 1.12                                                     # how far to each side they are
WAVE = 0.40


def sound(x, y):
    """And they cross."""
    a, b = math.hypot(x - FROM, y + 0.10), math.hypot(x + FROM, y + 0.10)
    if min(a, b) < 0.235:
        return None
    p, q = math.cos(math.tau * a / WAVE), math.cos(math.tau * b / WAVE)
    v = p + q
    side = 1 if a < b else -1
    way = math.atan2(y + 0.10, x - FROM * side) + math.pi / 2
    if v > 0.95:                                                # where the two of them add up
        return "loud", GOLD, way
    if v < -0.95:
        return "deep", RUBY, way, (0.8, 0.8)
    if abs(v) < 0.30:                          # absolutely quiet
        return None
    return ("soft", JADE, way, (0.7, 0.8)) if v > 0 else ("wall", W.BLUE, way, (0.7, 0.7))


def sister(w, e):
    """They have not looked up."""
    c = seen(FROM * e, -0.10, 965)[0]
    look = W.unit(Z * 900 - c)
    s = W.unit(np.cross(UP, look))
    v = np.cross(look, s)
    w.part = "sister"
    ball(w, c, 118, UP, GOLD, 34, 12)
    for k in (-1, 1):
        for i in range(-1, 2):
            w.plate(c + look * 120 + s * (44 * k + 19 * i) + v * (20 - 9 * (i == 0)), look, W.unit(s + v * 0.5 * i), (11, 10, 22), RUBY)
    w.ring(c + look * 120 - v * 38, look, 19, 13, 12, 10, RUBY, fill=0.95)
    team = JADE if e > 0 else RUBY
    for i in range(16):                                         # a scarf round her head
        g = math.pi * (i + 0.5) / 16
        for r in range(3):
            w.plate(c + (s * math.cos(g) + v * math.sin(g)) * (124 - 6 * r) + look * (34 - 44 * r), W.unit(s * math.cos(g) + v * math.sin(g)), look, (24, 12, 42), team if (i + r) % 4 else W.BLUE)
    for i in (-1, 1):
        w.plate(c - v * 128 + s * 26 * i, look, W.unit(s * i - v * 0.8), (22, 12, 52), team)


def middle(w):
    """It gets everything twice."""
    w.part = "face"
    for e in (-1, 1):
        arc(w, Z, UP, [(0.16 * e, 0.08), (0.25 * e, 0.17), (0.35 * e, 0.20), (0.45 * e, 0.17), (0.54 * e, 0.08)], 26, 20, RUBY)
        arc(w, Z, UP, [(0.18 * e, 0.46), (0.36 * e, 0.52), (0.54 * e, 0.42)], 20, 18, RUBY)
        for i in range(-1, 2):
            p, d = spot(Z, (0.62 + 0.07 * i) * e, -0.12, 476)
            w.plate(p, d, W.unit(UP + X * 0.4 * e), (17, 15, 56), GOLD)
    p, d = spot(Z, 0, -0.30, 486)
    w.ring(p, d, 40, 24, 18, 12, RUBY, fill=0.95)
    w.part = "note"
    for x, y, z, k in ((-330, 520, 250, 1.0), (300, 560, 200, 1.2), (-90, 620, 260, 0.85)):
        c = np.array([x, y, z], float)
        ball(w, c, 34 * k, W.unit(UP + X * 0.4), GOLD if k != 1.2 else JADE, 18, 9, tall=0.75)
        limb(w, [c - X * 30 * k, c - X * 30 * k + UP * 128 * k], 7, GOLD if k != 1.2 else JADE, 24)
        for i in range(3):
            w.plate(c - X * (30 + 16 * i) * k + UP * (120 - 22 * i) * k, Z, W.unit(-X - UP), (22 * k, 10, 30 * k), GOLD if k != 1.2 else JADE)
    w.part = "cat"                                              # there is a cat asleep in one
    c = np.array([0.0, -640.0, 420.0])
    for k in range(18):
        g = math.tau * k / 18
        o = X * math.cos(g) + Z * math.sin(g)
        ball(w, c + o * 84, 44, UP, JADE if k % 3 else RUBY, 25, 9) if k % 2 == 0 else None
    h = c + UP * 36 + Z * 66
    ball(w, h, 46, UP, JADE, 24, 10)
    for e in (-1, 1):
        w.plate(h + UP * 50 + X * 26 * e, Z, W.unit(UP + X * 0.3 * e), (26, 13, 32), RUBY)
        w.plate(h + Z * 48 + X * 18 * e + UP * 3, W.unit(Z + UP * 0.1), X, (8, 8, 22), RUBY)


def build(w):
    middle(w)
    for e in (-1, 1):
        sister(w, e)
    picture(w, sound, 0.050, radius=1055)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ Z > 0.0 else RUBY if d[1] > 0 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "sister", "cat", "note", "loud", "deep", "soft")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Stalactites", "cytoplasm": ("Birdsong", "even"), "sky": "Notfinished"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Barley", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "MossCampion", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Morel", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Bee", "element": "Mass", "count": 4},
    {"species": "Hummingbird", "element": "Time", "count": 4},
    {"species": "Rootvole", "element": "Charge", "count": 4},
    {"species": "Cicada", "element": "Space", "count": 4},
    {"species": "Mouse", "element": "Mass", "count": 3},
]
HIVES = []
