"""All the best paintings in the country, down a slate mine, until it is over."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, eye, floor, limb, loose, picture, stare, line

KEY = "lowertheroad"
SEED = 3037
NAME = "They Had to Lower the Road"
DESCRIPTION = "There was a war, and they were worried about the ceiling. So every painting that there was went down a mine, in the rain, in a biscuit van. They built little brick houses for them inside the mountain, and a railway, and they kept it all at sixty-three degrees. There is one of a king on a horse. It is ever such a big horse. It would not go under the bridge. They let the tyres down, and it would not go under. So they dug up the road. The core is a lady with a small smile. There are four men who look after her. They have a mop, and a kettle, and a thing for the damp. They had never been in a gallery. They have been on nights with her now for three years. They talk to her about their knees. One of them has started to say that the sky in that one over there is all wrong for March."
ORIGIN = {
    "maker": "a war, a van, and a bridge that was half an inch too low",
    "today": "a picture does as much good to the man who sweeps round it as to anybody",
    "needs": "paintings in gold frames of every shape crowded edge to edge all round a rough slate wall, a small railway with a crate on it, four men with a mop and a kettle, and the core for a lady's face in the biggest frame",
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


def skin(w, team, bump=lambda d: 0.0, count=2600, size=(76, 15, 84), hole=lambda d: d @ Z > 0.80, rough=0.10, seed=1, base=1140):
    """The rock itself, in rough plates."""
    r = np.random.default_rng(seed)
    for d in W.fibonacci(count):
        if not hole(d):
            n = W.unit(d + r.normal(0, rough, 3))
            w.plate(d * (base - bump(d)), n, line(n, 5 * d[0] + 3 * d[1]), size, team(d))


def person(w, foot, up, fwd, coat, legs=W.BLUE, k=1.0, arms=((0.7, -0.5), (0.7, -0.5))):
    """Somebody about ninety tall. arms = (forward, up) of each hand from the shoulder."""
    p, f, u, s = loose(foot, up, fwd)
    for e in (-1, 1):
        limb(w, [p(0, 0, 9 * e * k), p(2 * k, 34 * k, 8 * e * k)], 7 * k, legs, 18 * k)
    limb(w, [p(0, 34 * k, 0), p(0, 68 * k, 0)], 14 * k, coat, 18 * k, lambda t: 1.1 - 0.2 * t)
    ball(w, p(2 * k, 84 * k, 0), 11 * k, up, GOLD if coat != GOLD else RUBY, 13 * k, 6 * k)
    for e, (a, b) in zip((-1, 1), arms):
        limb(w, [p(0, 62 * k, 14 * e * k), p(16 * a * k, (62 + 16 * b) * k, 18 * e * k), p(36 * a * k, (62 + 34 * b) * k, 13 * e * k)], 5 * k, coat, 15 * k)

PICTURES = (
    ("BBBBBBB", "BBBGBBB", "BBGGBBB", "BGGGGBB", "RRRRRRR", "JJJJJJJ", "JJBJJJJ"),       # a ship
    ("BBGGGBB", "BGRRRGB", "GRRRRRG", "BGRRRGB", "BBGGGBB", "BBBJBBB", "BBJJBBB"),       # a sunflower
    ("RRRRRRR", "RBBBBBR", "RBGGGBR", "RBGGGBR", "RBBGBBR", "RJJJJJR", "RJJJJJR"),       # somebody's aunt
    ("BBBBBBB", "BBBBRBB", "BJBRRRB", "JJJRRRR", "JJJJJJJ", "GGGGGGG", "GGBBGGG"),       # some hills
    ("BBBBBBB", "RRBBGBB", "RRRJGGB", "RRRJGGG", "JJJJJJJ", "BBBBBBB", "BBBBBBB"),       # a bowl of fruit
    ("BBGBBBB", "BGGGBBB", "BRRRBGG", "BBRRRRR", "BBRRRRB", "BBRBBRB", "JJJJJJJ"),       # a king, on a horse
    ("BBBBGGB", "BBBBGGB", "BBBBBBB", "JBBBBBJ", "JJBBBJJ", "RJJBJJR", "RRJJJRR"),       # the moon over a wood
    ("GGGBGGG", "GBBBBBG", "GBRRRBG", "BBRJRBB", "GBRRRBG", "GBBBBBG", "GGGBGGG"),       # a modern one
)


def hang(w, d, i, px, across, down):
    """Edge to edge."""
    d = W.unit(d)
    side = W.unit(np.cross(UP, d))
    up = np.cross(d, side)
    c = d * 1040
    rows = PICTURES[i % len(PICTURES)]
    w.part = "painting"
    for j in range(down):
        for k in range(across):
            ch = rows[int(j * 7 / down)][int(k * 7 / across)]
            w.plate(c + side * (across / 2 - k - 0.5) * px + up * (down / 2 - j - 0.5) * px, -d, up, (px * 0.96, 10, px * 0.96), TEAM[ch])
    w.part = "frame"
    a, b = across * px / 2 + 13, down * px / 2 + 13
    for e in (-1, 1):
        w.plate(c + up * e * b - d * 9, -d, side, (22, 24, 2 * a + 22), GOLD if i % 3 else RUBY)
        w.plate(c + side * e * a - d * 9, -d, up, (22, 24, 2 * b - 24), GOLD if i % 3 else RUBY)


def gallery(w):
    i = 0
    for la, n, sizes in ((0.02, 21, ((8, 9, 26), (9, 7, 26), (7, 7, 28))), (0.40, 19, ((8, 7, 24), (7, 8, 24), (9, 7, 22))), (-0.36, 19, ((8, 7, 24), (7, 7, 26), (7, 8, 22))), (0.76, 12, ((7, 7, 26), (8, 7, 24)))):
        for k in range(n):
            d = at(la, math.tau * k / n + la)
            if d @ Z > 0.76:
                continue
            across, down, px = sizes[k % len(sizes)]
            hang(w, d, i * 3 + k, px, across, down)
            i += 1


def lady(w):
    """With a small smile."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.24 * e, 0.10, [(20, RUBY, 30), (44, W.BLUE, 24), (62, RUBY, 14)], lid=0.4, colour=GOLD)
        arc(w, FACE, UP, [(e * 0.10, 0.25), (e * 0.24, 0.31), (e * 0.38, 0.25)], 12, 18, RUBY)
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.15, -0.27), (-0.06, -0.30), (0.06, -0.30), (0.17, -0.24)], 20, 20, RUBY)
    w.part = "nose"
    arc(w, FACE, UP, [(0.03, 0.12), (0.05, -0.08), (0.0, -0.12)], 14, 18, RUBY)
    w.part = "great frame"                                      # the biggest one
    for k in range(4):
        a = math.pi / 2 * k
        o = UP * math.cos(a) + side * math.sin(a)
        s = -UP * math.sin(a) + side * math.cos(a)
        for lift, off, team in ((0, 0, GOLD), (26, 30, RUBY), (0, 58, GOLD)):
            for j in range(-7, 8):
                w.plate(o * (456 + off) + s * 68 * j + Z * (60 + lift), Z, s, (28, 30, 64), team)


def men(w):
    """They talk to her about their knees."""
    w.part = "man"
    y = -640.0
    for (x, z), coat, arms in zip(((560, 330), (-600, 300), (-430, 520), (700, -120)), (JADE, RUBY, JADE, RUBY), (((0.9, 0.2), (0.9, -0.2)), ((0.9, 0.6), (0.2, -0.9)), ((0.5, -0.8), (0.9, 0.9)), ((0.3, -0.9), (0.3, -0.9)))):
        foot = np.array([x, y, z], float)
        person(Big(w, foot, 1.9), foot, UP, -foot * np.array([1, 0, 1]), coat, W.BLUE, arms=arms)
        w.part = "man"
    w.part = "mop"
    a = np.array([505.0, y, 262.0])
    limb(w, [a, a + UP * 190 + X * 40 + Z * 40], 6, GOLD, 24)
    for k in range(8):
        f = math.tau * k / 8
        w.plate(a + X * 18 * math.cos(f) + Z * 18 * math.sin(f), W.unit(X * math.cos(f) + Z * math.sin(f) + UP * 0.4), UP, (12, 8, 34), W.BLUE)
    w.part = "kettle"
    k = np.array([-690.0, y + 74, 180.0])
    ball(w, k, 40, UP, JADE, 26, 10, tall=0.85)
    w.ring(k + UP * 50, Z, 24, 8, 8, 10, RUBY, fill=0.9)
    limb(w, [k + X * 38, k + X * 74 + UP * 30], 8, JADE, 16)
    w.plate(k - UP * 50, UP, X, (90, 24, 120), GOLD)


def railway(w):
    w.part = "rail"
    for e in (-1, 1):
        pts = [np.array([(790 + 34 * e) * math.sin(a), -650, (790 + 34 * e) * math.cos(a)]) for a in np.linspace(0, math.tau, 120)]
        w.rod(pts, 9, 14, 56, RUBY, normal=UP, fill=0.95)
    for k in range(66):
        a = math.tau * k / 66
        o = Z * math.cos(a) + X * math.sin(a)
        w.plate(o * 790 - UP * 664, UP, o, (20, 10, 116), W.BLUE)
    w.part = "crate"                                            # it would not go under the bridge
    for a, tall in ((2.55, 210), (2.85, 170), (3.15, 210)):
        o = Z * math.cos(a) + X * math.sin(a)
        s = np.cross(UP, o)
        c = o * 790 - UP * (640 - 40)
        for e in (-1, 1):
            for j in range(5):
                w.plate(c + o * e * 42 + UP * (20 + j * tall / 5), o * e, s, (tall / 5 - 5, 10, 190), GOLD if j != 2 else JADE)
            for q in (-70, 70):
                w.ring(c + s * q + o * 34 * e - UP * 18, o, 18, 8, 10, 9, W.BLUE, fill=0.9)
    w.part = "ground"
    for r in range(610, 940, 70):
        n = int(math.tau * r / 92)
        for k in range(n):
            f = math.tau * (k + 0.5 * ((r // 70) % 2)) / n
            o = Z * math.cos(f) + X * math.sin(f)
            w.plate(o * r - UP * 690, UP, np.cross(UP, o), (66, 14, 87), W.BLUE)


def build(w):
    lady(w)
    gallery(w)
    men(w)
    railway(w)
    skin(w, lambda d: W.BLUE, lambda d: 0, 1700, (62, 14, 124), hole=lambda d: d @ Z > 0.80 or d[1] < -0.62, rough=0.05, base=1150)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: GOLD if d @ FACE > 0.62 and d[1] > -0.62 else RUBY if d[1] > -0.5 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(24):
        f = math.tau * (k + 0.5) / 24
        o = Z * math.cos(f) + X * math.sin(f)
        w.sow(o * 890 - UP * 676, UP, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "nose", "great frame", "man", "mop", "kettle", "painting", "frame", "crate", "rail")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Mudflat", "cytoplasm": ("Procession", "layers"), "sky": "Upforamoment"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Horsefly", "element": "Time", "count": 4},
    {"species": "Weaver", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
    {"species": "Rootvole", "element": "Mass", "count": 3},
]
HIVES = []
