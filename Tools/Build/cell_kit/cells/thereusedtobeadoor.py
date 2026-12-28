"""A castle at midnight, and the part of the wall that he always goes through."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "thereusedtobeadoor"
SEED = 5009
NAME = "There Used to Be a Door There"
DESCRIPTION = "He has walked down this passage every night for four hundred and ten years. He starts at the clock and he goes past the armour, and he turns left at the lady with the ruff, and he goes in at the door. In 1782 somebody bricked up the door. Nobody told him. It is not as if it makes a difference. He goes through it just the same, but he does get bits. There is a good deal of wall in him by now. And then they put in the stairs, so for some of the way he is only there from the knees up. On Fridays there is a party with a guide, who says that this is the coldest part of the castle, and everybody says ooh, and he says ooh as well, as he had not known that. A small girl at the back can see him. She has given him a mint. It has fallen through and he is very touched. The core is him. He is under his sheet. He has come out on this side with his arms up, and he was going to say boo, but it is only you."
ORIGIN = {
    "maker": "a builder who did not ask",
    "today": "if it goes cold then say good evening",
    "needs": "tall castle walls with a round hole knocked in the shape of a person with his arms up and bricks all flying slowly out of it, long passages with arches, suits of armour in a row with one of them leaning, portraits in frames all looking the same way, a grandfather clock at midnight, a staircase that goes nowhere, candles in brackets, a party of people with a guide holding up an umbrella and one small girl looking the other way, bats, a cobweb, a cat with its back up, and in the middle a large ghost in a sheet with round eyes and a round mouth",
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

def courses(w, team, lo=-math.pi / 2, hi=math.pi / 2, base=1126, tall=82, wide=86, thick=16, hole=lambda d: False, bump=lambda d: 0.0):
    """Rock in level courses."""
    rows = max(2, int((hi - lo) * base / tall))
    for i in range(rows):
        la = lo + (hi - lo) * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * base / wide))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z < 0.80 and not hole(d):
                w.plate(d * (base - bump(d)), d, np.cross(UP, d), (tall * 0.93, thick, wide * 0.93), team(d, i, k))


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def round_eye(w, x, y, rings, lift=505):
    """Rings laid on the core's face, from the outside in: (radius, width, team)."""
    p, n = spot(FACE, x, y, lift)
    for R, b, t in rings:
        w.ring(p, n, R, 24, b, max(6, int(math.tau * R / 30)), t)


def coat(w, colour, count=1150, r=496, size=(37, 14, 50), along=lambda d: np.cross(UP, d) + 1e-3 * X):
    """The core's own skin: colour(x, y, d) gives a team or None, x and y in radians on its face."""
    side = np.cross(UP, FACE)
    for d in W.fibonacci(count):
        y = math.asin(max(-1.0, min(1.0, d @ UP)))
        x = math.atan2(d @ side, d @ FACE)
        t = colour(x, y, d)
        if t is not None:
            g = along(d)
            w.plate(d * r, d, W.unit(g - d * (g @ d)), size, t)


def ghost(w):
    """It is only you."""
    w.part = "sheet"
    n = 52
    for k in range(n):                                               # the sheet hangs in folds
        a = math.tau * k / n
        low = -0.96 - 0.16 * math.sin(4 * a)
        for q in range(23):
            la = 1.50 + (low - 1.50) * q / 22
            c = math.cos(la)
            if c * 490 * math.tau / n < 15 and k % 4:
                continue
            d = at(la, a)
            x, y = d @ X, d[1]
            if d @ FACE > 0:
                if any(math.hypot((x - 0.32 * e) / 0.20, (y - 0.22) / 0.24) < 1 for e in (-1, 1)) or math.hypot(x / 0.19, (y + 0.27) / 0.21) < 1:
                    continue
            fold = 20 * math.cos(math.tau * k / 4) * min(1, max(0, 1.1 - la) / 1.6)
            w.plate(d * (497 + fold), W.unit(d), UP - d * d[1], (max(16, c * 490 * math.tau / n * (0.92 if c * 490 * math.tau / n > 15 else 3.4)), 14, 56), W.BLUE if k % 4 == 2 or q == 20 else JADE)
    w.part = "eye"
    for e in (-1, 1):
        p, n_ = spot(FACE, 0.32 * e, 0.22, 520)
        w.ring(p, n_, 96, 28, 26, 19, GOLD)
        p, n_ = spot(FACE, 0.32 * e + 0.02, 0.20, 470)
        ball(w, p, 34, UP, RUBY, 21, 14)
    w.part = "mouth"
    p, n_ = spot(FACE, 0, -0.27, 520)
    w.ring(p, n_, 92, 28, 26, 17, RUBY)
    w.part = "arm"
    for e in (-1, 1):
        b = X * 480 * e + UP * 40 + FACE * 200
        P = [b, b + X * 100 * e + UP * 60 + FACE * 60, b + X * 160 * e + UP * 190 + FACE * 70, b + X * 150 * e + UP * 300 + FACE * 50]
        w.rod(P, 104, 74, 48, JADE, normal=FACE, taper=lambda t: 1.15 - 0.45 * t)
        for q in range(4):
            c = b + X * (108 + 20 * q) * e + UP * (0 + 74 * q) + FACE * 118
            w.rod([c, c - UP * (110 - 14 * q)], 40, 13, 50, W.BLUE if q % 2 else GOLD, normal=FACE, taper=lambda t: 1.1 - 0.4 * t)
    w.part = "bit"                                                   # there is a good deal of wall in him
    for i in range(15):
        d = at(-0.5 + 1.1 * abs(math.sin(2.3 * i)), 2.399 * i)
        if d @ FACE > 0.80:
            continue
        w.plate(d * 526, d, W.unit(np.cross(d, UP) + UP * 0.5 * math.sin(i)), (30, 30, 54), RUBY)


HOLE = W.unit(np.array([0.80, 0.03, -0.60]))


def gone(d):
    """The shape of him in the wall."""
    s = W.unit(np.cross(UP, HOLE))
    x, y = d @ s, d[1] - HOLE[1]
    if d @ HOLE < 0:
        return False
    return math.hypot(x / 0.15, (y - 0.20) / 0.16) < 1 or (abs(x) < 0.19 + 0.05 * math.sin(20 * y) and -0.42 < y < 0.10) or any(math.hypot((x - 0.27 * e) / 0.09, (y - 0.20 - 0.0) / 0.20) < 1 for e in (-1, 1))


def castle(w):
    w.part = "wall"
    courses(w, lambda d, i, k: W.BLUE, lo=-0.92, hi=0.98, base=1146, tall=84, wide=112, hole=gone)
    w.part = "brick"
    s = W.unit(np.cross(UP, HOLE))
    for i in range(34):
        t = 0.12 + 0.88 * ((i * 0.618) % 1)
        g = 2.399 * i
        c = HOLE * (1080 - 420 * t) + (s * math.cos(g) + UP * math.sin(g)) * (70 + 190 * t) + UP * 30
        w.plate(c, W.unit(HOLE + s * math.sin(2 * i) + UP * math.cos(3 * i)), W.unit(s + UP * math.sin(i)), (34, 30, 62), GOLD if i % 3 else RUBY)
    w.part = "arch"
    for i in range(13):
        a = math.tau * (i + 0.5) / 13
        if math.sin(a) > 0.80 or on_(a, 0, 1) @ HOLE > 0.87:
            continue
        o, sd = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        for e in (-1, 1):
            for q in range(10):
                w.plate(on_(a, -500 + 62 * q, 980) + sd * 196 * e, o, UP, (42, 48, 57), RUBY if q in (0, 9) else W.BLUE)
        for k in range(13):
            g = math.pi * k / 12
            r = 196 * (1 - 0.0 * k)
            w.plate(on_(a, 130 + 250 * math.sin(g), 980 - 40 * math.sin(g)) + sd * r * math.cos(g), o, sd * math.sin(g) * 0.8 - UP * math.cos(g), (40, 46, 50), RUBY if k % 3 == 0 else W.BLUE)
        w.part = "candle"
        c = on_(a + math.tau / 26, 60, 930)
        w.rod([c + o * 40 - UP * 60, c - UP * 50, c - UP * 14], 13, 13, 34, GOLD, normal=sd)
        w.rod([c, c + UP * 52], 18, 18, 44, W.BLUE, normal=o)
        w.rod([c + UP * 58, c + UP * 100], 24, 20, 38, GOLD, normal=o, taper=lambda t: 1.2 - 1.0 * t)
        w.part = "arch"


def inside(w):
    w.part = "portrait"                                              # all looking the same way
    for i, a in enumerate((0.24, 2.90, 3.62, 4.10, 4.60, 5.80)):
        o, s = on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        c = on_(a, 360 + 20 * math.sin(3 * i), 900)
        for e in (-1, 1):
            for q in range(4):
                w.plate(c + s * 84 * e + UP * (-84 + 56 * q), o, UP, (28, 24, 52), GOLD)
            for q in range(3):
                w.plate(c + UP * 122 * e + s * (-56 + 56 * q), o, s, (28, 24, 52), GOLD)
        ball(w, c + UP * 24, 40, UP, W.BLUE, 20, 10)
        w.ring(c - UP * 28, W.unit(UP - o * 0.2), 50, 14, 26, 11, (RUBY, JADE)[i % 2])
        w.plate(c - UP * 74, o, s, (56, 20, 118), (JADE, RUBY)[i % 2])
        for e in (-1, 1):
            w.plate(c + UP * 32 - o * 40 + s * (16 * e + 9), o, UP, (10, 9, 13), GOLD)
    w.part = "armour"
    for i, a in enumerate((0.52, 0.02, 2.62, 3.12, 3.86, 4.36, 4.86, 5.36)):
        o, s = -on_(a, 0, 1), on_(a + math.pi / 2, 0, 1)
        up = W.unit(UP + s * (0.42 if i == 1 else 0.0))              # one of them is leaning
        c = on_(a, -520, 830)
        for e in (-1, 1):
            w.rod([c + s * 26 * e, c + s * 24 * e + up * 120], 32, 30, 38, W.BLUE, normal=o)
            w.rod([c + s * 70 * e + up * 226, c + s * 82 * e + up * 130], 28, 26, 38, W.BLUE, normal=o)
            ball(w, c + s * 62 * e + up * 236, 25, up, JADE, 15, 9)
        for q in range(3):
            w.ring(c + up * (146 + 36 * q), up, 42 + 7 * q, 32, 14, 10, W.BLUE if q != 1 else JADE)
        for q, R in enumerate((30, 33, 26)):
            w.ring(c + up * (268 + 24 * q), up, R, 21, 12, 9, W.BLUE)
        w.plate(c + up * 288 + o * 38, o, s, (10, 10, 44), RUBY)
        w.rod([c + up * 336, c + up * 372 - o * 24, c + up * 366 - o * 62], 24, 14, 32, RUBY, normal=s)
        w.rod([c + s * 104, c + s * 104 + up * 350], 12, 12, 52, GOLD, normal=o)
    w.part = "clock"
    c = np.array([-690.0, -480.0, 330.0])
    o = W.unit(np.array([0.85, 0, 0.5]))
    s = np.cross(UP, o)
    for q in range(8):
        W_ = 118 if q in (0, 6, 7) else 82
        for e in (-1, 1):
            w.plate(c + UP * (24 + 48 * q) + s * W_ / 2 * e, s, UP, (62, 14, 45), RUBY)
        w.plate(c + UP * (24 + 48 * q) - o * 30, o, UP, (W_ - 12, 13, 45), RUBY)
    w.ring(c + UP * 336 + o * 22, o, 50, 18, 13, 16, GOLD)
    w.rod([c + UP * 336 + o * 32, c + UP * 372 + o * 32], 9, 9, 32, JADE, normal=o)
    w.rod([c + UP * 230 + o * 10, c + UP * 110 + o * 10], 9, 9, 36, GOLD, normal=o)
    w.ring(c + UP * 88 + o * 10, o, 22, 13, 18, 9, GOLD)
    w.part = "party"
    for i in range(8):
        c = np.array([-230.0 - 62 * (i % 4) , -690.0 - 8 * (i % 2), 540.0 + 94 * (i // 4)])
        g = W.unit(np.array([0.3, 0, -1.0]))
        person(w, c, UP, g, (GOLD, JADE, RUBY)[i % 3], legs=W.BLUE, k=1.35, arms=((0.3, 0.2), (0.3, 0.2)))
    c = np.array([-150.0, -680.0, 480.0])
    person(w, c, UP, W.unit(np.array([-0.8, 0, 0.6])), RUBY, legs=JADE, k=1.6, arms=((2.6, 0.1), (0.4, 0.2)))
    w.rod([c + UP * 150 + X * 28, c + UP * 330 + X * 34], 10, 10, 44, GOLD, normal=Z)
    for q, R in enumerate((78, 50, 20)):
        w.ring(c + UP * (300 + 20 * q) + X * 34, UP, R, 14, 28, max(6, int(math.tau * R / 34)), GOLD if q % 2 else JADE)
    w.part = "small girl"
    c = np.array([240.0, -690.0, 700.0])
    person(w, c, UP, W.unit(np.array([-0.45, 0.0, -0.9])), GOLD, legs=RUBY, k=1.5, arms=((1.5, 0.0), (0.3, 0.2)))
    w.plate(c + UP * 100 + np.array([-50.0, 0, -98.0]), Z, UP, (20, 14, 20), JADE)
    w.part = "bat"
    for i in range(16):
        a = 2.6 + 0.30 * i
        c = on_(a, 640 + 60 * math.sin(2.3 * i), 560 + 60 * math.sin(3.1 * i))
        f = W.unit(on_(a + math.pi / 2, 0.1, 1))
        s = W.unit(np.cross(UP, f))
        w.rod([c - f * 20, c + f * 22], 22, 20, 21, RUBY, normal=UP)
        for e in (-1, 1):
            w.rod([c + s * 14 * e, c + s * 50 * e + UP * 26, c + s * 92 * e - UP * 4], 42, 8, 40, RUBY if i % 2 else JADE, normal=UP, taper=lambda t: 1.15 - 0.6 * t)


def build(w):
    ghost(w)
    castle(w)
    inside(w)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "sheet", "eye", "mouth", "arm", "bit", "wall", "brick", "arch", "candle", "portrait", "armour", "clock", "party", "small girl", "bat")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Gaslights", "cytoplasm": ("Haunting", "whorl"), "sky": "Timeofitslife"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
