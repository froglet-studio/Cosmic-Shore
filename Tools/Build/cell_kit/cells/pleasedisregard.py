"""The inside of a bottle, a long way out, with a letter in it that has been in there for sixty years."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "pleasedisregard"
SEED = 1549
NAME = "Please Disregard"
DESCRIPTION = "The inside of a bottle, half way under, and nowhere near anything. The core is a letter. It is a short one. It says help, and it says where, and there is a map with a tree on it. The man who wrote it threw it as far as he could, and then a ship came, that same Thursday, for something else. He had a very nice life. He had a shop. The letter does not know any of that. It has been sixty years, and it has kept itself dry, and it has kept its corners straight, and every night it goes over what it is going to say. There is a crab in here who can read. She has read it. She has seen a good many of these. She says that it is a lovely letter, and that whoever gets it will come at once."
ORIGIN = {
    "maker": "glass, salt water, and good handwriting",
    "today": "some messages in a body are carried a very long way to a door that has already been opened",
    "needs": "a green glass room half under the sea, with a cork at the top and fish looking in",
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


def ledge(w, c, o, down, team=None, wide=2, deep=(-1, 2)):
    """Somewhere to stand, `down` below c."""
    t = np.cross(UP, o)
    w.part = "ledge"
    for i in range(-wide, wide + 1):
        for j in range(deep[0], deep[1] + 1):
            w.plate(c - UP * down + t * 88 * i + o * 76 * j, UP, o, (82, 28, 70), team if team and (i + j) % 3 == 0 else W.BLUE)

PORTS = [at(la, lo) for la, lo in ((-0.34, 0.42), (-0.52, 3.05), (-0.30, -0.55), (-0.62, -1.60), (-0.26, 4.02))]


def letter(w):
    """It has kept its corners straight."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.32 * e, 0.20, [(26, RUBY, 38), (64, W.BLUE, 34), (98, JADE, 28)])
        arc(w, FACE, UP, [(e * 0.14, 0.50), (e * 0.32, 0.60), (e * 0.50, 0.58)], 26, 30, JADE, lift=506)
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.14, -0.14), (0, -0.18), (0.14, -0.14)], 26, 30, RUBY, lift=506)
    w.part = "line"                                             # a short one
    for j, (a, b) in enumerate(((-0.52, 0.50), (-0.50, 0.28), (-0.46, 0.44))):
        y = -0.36 - 0.13 * j
        x = a
        k = 0
        while x < b:
            wide = 0.05 + 0.07 * ((k * 0.618 + j * 0.3) % 1)
            q, m = spot(FACE, x + wide / 2, y, 500)
            w.plate(q, m, np.cross(UP, m), (18, 22, wide * 500 * 0.9), RUBY)
            x += wide + 0.035
            k += 1
    w.part = "fold"                                             # rolled up, and tied round the middle of its back
    for e in (-1, 1):
        for k in range(26):
            y = -430 + 34 * k
            m = W.unit(side * e * 0.94 - FACE * 0.30)
            if abs(y) > 400:
                continue
            q = m * math.sqrt(500 ** 2 - y * y) + UP * y
            w.plate(q + m * 14, m, UP, (74, 30, 32), GOLD if k % 6 else RUBY)
    w.part = "ribbon"
    for k in range(48):
        g = math.tau * k / 48
        d = W.unit(side * math.cos(g) + (UP * 0.10 - FACE) * math.sin(g))
        if d @ FACE > 0.52:
            continue
        w.plate(d * 508, d, UP, (70, 24, 60), JADE)
    for e in (-1, 1):
        for j in range(4):
            a = W.unit(-FACE + side * e * (0.14 + 0.13 * j) + UP * (0.16 - 0.08 * j)) * (530 + 12 * j)
            w.plate(a, -FACE, side, (52, 26, 58), JADE)


def crab(w):
    """She has read it."""
    d = at(0, 2.32)
    c = d * 830 - UP * 170
    look = W.unit(-d + Z * 0.9)
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, 2.1)
    w.part = "crab"
    turned(b, p(0, -26), u, [(0, 34), (12, 58), (26, 66), (40, 54), (50, 24)], lambda t, q: RUBY, course=14, pane=17, thick=9)
    for e in (-1, 1):
        limb(b, [p(40, 18, 18 * e), p(44, 48, 20 * e)], 5, RUBY, 12)
        ball(b, p(46, 58, 20 * e), 12, u, W.BLUE, 9, 7)
        b.plate(p(62, 58, 20 * e), f, u, (8, 5, 9), RUBY)
        for i in range(-1, 2):                                  # reading glasses
            for j in (-1, 1):
                b.plate(p(66, 58 + 14 * j, 20 * e + 11 * i), f, s, (4.5, 6, 10.5), GOLD)
        for i in range(3):
            limb(b, [p(-14 + 16 * i, -8, 60 * e), p(-20 + 22 * i, 14, 88 * e), p(-26 + 30 * i, -44, 104 * e)], 5, RUBY, 14)
        a = p(44, -4, 52 * e)
        limb(b, [a, p(66, 4, 78 * e), p(84, 34, 74 * e)], 9, RUBY, 14)
        for j in (-1, 1):
            limb(b, [p(86, 40, 74 * e), p(92, 62, (74 + 15 * j) * e), p(94, 86, (74 + 8 * j) * e)], 10, RUBY, 13, lambda t: 1.3 - 0.8 * t)
    ledge(w, c, d, 112, None, 3, (-1, 2))
    w.part = "map"                                              # a map with a tree on it
    d2 = at(0.10, 0.74)
    c2 = d2 * 860
    n = W.unit(-d2 + Z * 0.7)
    s2 = np.cross(UP, n)
    v = np.cross(n, s2)
    rows = ("...........", ".....JJ.JJ.", "....JJJJJJJ", "...JJ.RJ.JJ", ".....R.....", ".....R.....", "....RR.....", "..GGGGGGG..", ".GGGGGGGGG.", "...........")
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            w.plate(c2 + s2 * 35 * (i - 5) - v * 35 * (j - 4.5), n, v, (33.5, 13, 33.5), {".": W.BLUE, "J": JADE, "G": GOLD, "R": RUBY}[ch])
    for i in range(-6, 7):
        for e in (-1, 1):
            w.plate(c2 + s2 * 34 * i + v * 192 * e, n, s2, (22, 22, 33), GOLD)
    for j in range(-5, 6):
        for e in (-1, 1):
            w.plate(c2 + s2 * 216 * e + v * 32 * j, n, v, (22, 22, 31), GOLD)


def fish(w, c, look, size, coat):
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    limb(b, [p(-60, 0), p(-20, 0), p(30, 0), p(62, 0)], 40, coat, 14, lambda t: 0.42 + 0.95 * math.sin(math.pi * (0.10 + 0.72 * t)))
    for e in (-1, 1):
        for j in range(3):
            b.plate(p(-72 - 13 * j, (9 + 13 * j) * e, 0), s, W.unit(-f + u * e), (20, 6, 24), coat)
        for a, team in ((0, RUBY), (1, W.BLUE)):
            b.plate(p(40, 12, (34 + (4 if a == 0 else 0)) * e), W.unit(s * e + f * 0.4), u, (9 if a == 0 else 21, 5, 9 if a == 0 else 21), team)


def bottle(w):
    """Half way under."""
    w.part = "neck"
    for j in range(4):
        r, y = (400, 330, 300, 290)[j], (985, 1040, 1080, 1120)[j]
        many = int(math.tau * r / 72)
        for k in range(many):
            g = math.tau * (k + 0.5 * (j % 2)) / many
            o = X * math.cos(g) + Z * math.sin(g)
            q = o * r + UP * y
            if np.linalg.norm(q) < 1140:
                w.plate(q, o, UP, (math.tau * r / many * 0.95, 28, 40), JADE)
    w.part = "cork"
    turned(w, UP * 900, UP, [(0, 60), (8, 214), (90, 226), (180, 232)], lambda t, q: GOLD if int(q * 9 + t * 5) % 4 else RUBY, course=44, pane=54, thick=24)
    w.part = "sea"
    for k in range(84):                                         # nowhere near anything
        g = math.tau * k / 84
        o = X * math.cos(g) + Z * math.sin(g)
        for j in range(2):
            y = 40 - 74 * j + 26 * math.sin(9 * g + 0.8 * j)
            w.plate(o * 1060 + UP * y, o, UP, (70, 26, 46), (JADE, W.BLUE)[j])
    w.part = "port"
    for d in PORTS:
        t, v = W.tangent_pair(d)
        many = 22
        for k in range(many):
            g = math.tau * k / many
            o = t * math.cos(g) + v * math.sin(g)
            w.plate(d * 1040 + o * 214, W.unit(d - o * 0.4), o, (math.tau * 214 / many * 0.94, 26, 40), JADE)
    w.part = "fish"
    for k, d in enumerate(PORTS):                               # looking in
        fish(w, d * 985, W.unit(-d * 0.55 + np.cross(UP, d) * (-1) ** k), 1.25, (GOLD, RUBY)[k % 2])
    w.part = "shell"
    for k in range(9):
        d = at(-0.95 + 0.10 * (k % 3), 0.7 * k)
        q = d * 1000
        limb(w, [q - X * 20, q + X * 14 + UP * 34, q - X * 8 + UP * 60], 34, (GOLD, RUBY, JADE)[k % 3], 24, lambda t: 1.3 - 1.0 * t)


def build(w):
    letter(w)
    crab(w)
    bottle(w)
    wall(w, hole=lambda d: d[1] > 0.88 or any(d @ p > math.cos(0.185) for p in PORTS), rows=36, wide=136)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > 0.0 else RUBY if d[1] > -0.1 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.66, -1.02)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "line", "ribbon", "fold", "crab", "map", "fish", "port", "cork", "neck", "sea", "shell", "ledge", "wall")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1030 + UP * 80, UP * 20, UP, 122),
    "letter": eye(FACE * 1020 + UP * 40, UP * 10, UP, 100),
    "crab": eye(X * 180 + Z * 960 + UP * 40, at(-0.14, 2.30) * 830, UP, 92),
    "map": eye(-X * 180 + Z * 960 + UP * 40, at(0.08, 0.74) * 860, UP, 92),
    "round": eye(X * 600 + Z * 60 + UP * 60, X * 300 - Z * 900 - UP * 100, UP, 112),
    "cork": eye(Z * 900 + X * 200 - UP * 200, UP * 700 - Z * 100, UP, 104),
}
PARTS = {"nucleus": "Typewriter", "membrane": "Bottles", "cytoplasm": ("Minnow", "streams"), "sky": "Heavysea"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Koi", "element": "Mass", "count": 2},
    {"species": "Crab", "element": "Time", "count": 4},
    {"species": "Seahorse", "element": "Charge", "count": 2},
    {"species": "Gull", "element": "Space", "count": 4},
    {"species": "Octopus", "element": "Mass", "count": 3},
]
HIVES = []
