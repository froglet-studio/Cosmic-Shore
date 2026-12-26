"""An ogre's cave, on a wet night, with a knight in the pot."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "wantssalt"
SEED = 1291
NAME = "It Wants Salt"
DESCRIPTION = "An ogre's cave, on a wet night. The knight came to slay him. But it was raining, and he was soaked through, and the ogre said that there was hot water if he wanted it. So he has got in. He has kept the helmet on, out of politeness. He thinks that it is the best bath he has ever had. There are carrots in it, which must be how they do it here. The core is the ogre. He has had a taste, and he cannot put a finger on it, but it wants something. They are getting on extremely well. The knight has asked if there is any soap, and the ogre has said that he will just look in the book."
ORIGIN = {
    "maker": "rain, and a misunderstanding",
    "today": "some of what a cell takes in was not meant to stay, and does very well there",
    "needs": "a pot as big as a house, things to hang from the roof, and a large green face with a spoon",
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


def rock(w, open_, rows=28, wide=164):
    """The cave itself: big plates, none of them quite straight."""
    w.part = "rock"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if open_(d):
                continue
            j = math.sin(a * 3.1 + b * 1.7)
            t = W.unit(np.cross(UP, d) + UP * 0.10 * j)
            w.plate(d * (WALL + 6 + 16 * j), W.unit(d + t * 0.20 * j + UP * 0.12 * math.cos(b * 2.3 + a)), t, (math.pi * WALL / rows * 0.88, 24, math.tau * math.cos(la) * WALL / n * 0.90), W.BLUE)

POT = X * 90 - UP * 640 + Z * 560


def ogre(w):
    """It wants something."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.27 * e, 0.24, [(20, RUBY, 34), (54, W.BLUE, 30), (82, RUBY, 24)], lid=0.0 if e > 0 else 0.4, colour=JADE)
    arc(w, FACE, UP, [(x, 0.46 + 0.10 * abs(x) + (0.10 if x > 0.1 else 0)) for x in np.linspace(-0.55, 0.55, 9)], 56, 40, RUBY, lift=506)
    w.part = "nose"
    ball(w, spot(FACE, 0, 0.02, 540)[0], 82, UP, JADE, 32, 16)
    for e in (-1, 1):
        w.plate(spot(FACE, 0, 0.02, 540)[0] + FACE * 78 + side * 30 * e - UP * 26, W.unit(FACE - UP * 0.4), UP, (24, 14, 28), RUBY)
    w.part = "mouth"
    arc(w, FACE, UP, [(x, -0.38 + 0.25 * x) for x in np.linspace(-0.42, 0.42, 9)], 40, 30, RUBY, lift=496)
    for e in (-1, 1):
        a = spot(FACE, 0.32 * e, -0.38 + 0.08 * e, 510)[0]
        limb(w, [a, a + UP * 60 + FACE * 26, a + UP * 118 + FACE * 26 + side * 16 * e], 27, GOLD, 28, lambda t: 1.1 - 0.75 * t)
    w.part = "ear"
    for e in (-1, 1):
        a = side * e * 470 + UP * 60
        limb(w, [a, a + side * e * 130 + UP * 50, a + side * e * 270 + UP * 130], 74, lambda k, n: JADE, 38, lambda t: 1.1 - 0.85 * t)
        w.ring(a + side * e * 118 - UP * 60, FACE, 40, 14, 14, 12, GOLD, fill=0.94)
    w.part = "hair"
    for k in range(5):
        a = W.unit(UP + side * 0.13 * (k - 2) + FACE * 0.1) * 476
        limb(w, [a, a + UP * 90 + side * 20 * (k - 2), a + UP * 150 + side * 70 * (k - 2)], 22, RUBY, 34, lambda t: 1.1 - 0.7 * t)
    w.part = "arm"
    a = W.unit(-X * 0.93 - UP * 0.36) * 500
    p1, h = -X * 740 - UP * 230 + Z * 160, -X * 470 - UP * 120 + Z * 640
    limb(w, [a, p1, h], 74, JADE, 46, lambda t: 1.1 - 0.25 * t)
    ball(w, h, 62, UP, JADE, 32, 15)
    b = W.unit(X * 0.93 - UP * 0.36) * 500
    p2, g = X * 760 - UP * 170 + Z * 60, X * 700 + UP * 210 + Z * 330
    limb(w, [b, p2, g], 74, JADE, 46, lambda t: 1.1 - 0.25 * t)
    ball(w, g, 62, UP, JADE, 32, 15)
    limb(w, [g + UP * 40, g + UP * 130 + X * 6], 19, JADE, 30)       # and he cannot put a finger on it
    w.part = "spoon"
    e0, e1 = h - X * 150 - UP * 150, h + X * 230 + UP * 70 + Z * 10
    w.rod([e0 + (e1 - e0) * t for t in np.linspace(0, 1, 9)], 26, 26, 50, GOLD, normal=Z, fill=0.95)
    turned(w, e1 + X * 62 - UP * 66, UP, [(0, 20), (14, 56), (44, 74), (66, 80)], lambda t, q: GOLD, course=24, pane=28, thick=12)


def pot(w):
    w.part = "pot"
    turned(w, POT - UP * 190, UP, [(0, 60), (20, 180), (90, 262), (180, 276), (250, 246), (270, 262), (290, 264)],
           lambda t, q: GOLD if t > 0.90 else RUBY, course=42, pane=48, thick=18)
    for e in (-1, 1):
        w.ring(POT + X * e * 292 + UP * 30, Z, 52, 20, 18, 14, GOLD, fill=0.94)
    w.part = "soup"
    for r in range(4):
        many = max(5, int(math.tau * (32 + 58 * r) / 60))
        for k in range(many):
            g = math.tau * (k + 0.5 * (r % 2)) / many
            o = X * math.cos(g) + Z * math.sin(g)
            q = o * (32 + 58 * r)
            if np.linalg.norm(q - X * 20) > 66:
                w.plate(POT + q + UP * 62, UP, o, (math.tau * (32 + 58 * r) / many * 0.92, 12, 52), W.BLUE)
    w.part = "knight"                                           # the best he has ever had
    c = POT + X * 20 + UP * 120
    look = W.unit(Z * 0.8 + X * 0.25 + UP * 0.1)
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, 1.9)
    limb(b, [p(0, -34), p(0, 4), p(0, 26)], 34, GOLD, 15, lambda t: 1.0 - 0.3 * t)
    turned(b, p(4, 26), u, [(0, 22), (6, 29), (34, 30), (52, 22), (60, 6)], lambda t, q: W.BLUE, course=11, pane=13, thick=8)
    for x in range(-2, 3):
        b.plate(p(36, 50, 9 * x), W.unit(f + s * 0.2 * x), s, (6, 7, 7), RUBY)
    for y in range(2):
        for x in range(-1, 2):
            b.plate(p(37, 40 - 7 * y, 9 * x), W.unit(f + s * 0.2 * x), s, (3, 6, 6), RUBY)
    limb(b, [p(0, 90), p(-14, 118), p(-46, 122), p(-62, 100)], 10, RUBY, 13, lambda t: 1.2 - 0.5 * t)
    for e in (-1, 1):
        limb(b, [p(0, 12, 30 * e), p(14, -2, 60 * e), p(20, 34, 76 * e) if e > 0 else p(10, -6, 104 * e)], 10, GOLD, 14)
    b.plate(p(22, 48, 78), f, s, (14, 14, 40), RUBY)            # he brought his own brush
    for x in range(-2, 3):
        b.plate(p(22, 61, 78 + 8 * x), f, u, (10, 5, 5), JADE)
    w.part = "carrot"
    for k in range(6):
        g = math.tau * k / 6 + 0.5
        o = X * math.cos(g) + Z * math.sin(g)
        a = POT + o * 178 + UP * 72
        go = W.unit(UP * 0.7 + np.cross(UP, o) * (0.7 if k % 2 else -0.7))
        limb(w, [a, a + go * 80], 24, GOLD, 26, lambda t: 0.6 + 0.6 * t)
        for j in range(3):
            v = W.unit(go + W.tangent_pair(go)[0] * 0.5 * (j - 1))
            w.rod([a + go * 84, a + go * 84 + v * 54], 12, 9, 26, JADE, normal=o, fill=0.95)
    w.part = "bubble"
    for k in range(9):
        q = POT + X * (170 * math.cos(k * 2.4)) + Z * (150 * math.sin(k * 2.4)) + UP * (130 + 34 * k)
        ball(w, q, 20 + 9 * (k % 3), UP, W.BLUE, 18, 9)
    w.part = "fire"
    for k in range(13):
        g = math.tau * k / 13
        o = X * math.cos(g) + Z * math.sin(g)
        a = POT + o * 210 - UP * 236
        limb(w, [a, a + UP * 70 + o * 40, a + UP * (120 + 34 * (k % 3)) + o * 24], 26, (GOLD, RUBY)[k % 2], 30, lambda t: 1.1 - 0.85 * t)


def larder(w):
    w.part = "hung"
    for k in range(15):
        lo = math.pi / 2 + 0.75 + (math.tau - 1.5) * k / 14
        d = at(0.66 + 0.10 * (k % 2), lo)
        top = d * 1110
        long = 170 + 70 * ((k * 0.7549) % 1)
        w.rod([top, top - UP * long], 9, 9, 44, W.BLUE, normal=X, fill=0.95)
        q = top - UP * (long + 50)
        if k % 3 == 0:                                          # onions, on a string
            for j in range(3):
                turned(w, q - UP * (96 * j + 10), UP, [(0, 8), (12, 38), (38, 46), (64, 24), (84, 6)], lambda t, g: GOLD, course=24, pane=29, thick=11)
        elif k % 3 == 1:                                        # a ham
            limb(w, [q + UP * 40, q, q - UP * 80, q - UP * 150], 60, RUBY, 34, lambda t: 0.35 + 1.0 * math.sin(math.pi * min(1, t * 1.05)) ** 0.8)
        else:                                                   # herbs. It says so on the label
            for j in range(9):
                g = math.tau * j / 9
                o = X * math.cos(g) + Z * math.sin(g)
                w.rod([q + UP * 40, q - UP * 40 + o * 34, q - UP * 130 + o * 62], 22, 11, 42, JADE, normal=o, fill=0.94)
    w.part = "armour"                                           # drying
    o = at(0, -0.62)
    t = np.cross(UP, o)
    c = o * 900 - UP * 40
    w.rod([c - t * 230 + UP * 190, c + t * 230 + UP * 190], 22, 22, 60, GOLD, normal=UP, fill=0.95)
    turned(w, c - UP * 60, UP, [(0, 70), (90, 92), (200, 110), (230, 60)], lambda a, g: W.BLUE if int(a * 7) % 3 else GOLD, course=34, pane=40, thick=13)
    for e in (-1, 1):
        limb(w, [c + t * 190 * e + UP * 180, c + t * 196 * e - UP * 60], 34, W.BLUE, 36)
        limb(w, [c + t * 196 * e - UP * 70, c + t * 196 * e - UP * 130 - o * 60], 30, GOLD, 30)
    w.part = "book"
    o = at(0, 3.55)
    t = np.cross(UP, o)
    c = o * 860 + UP * 40
    for e in (-1, 1):
        m = W.unit(-o + t * 0.28 * e + UP * 0.35)
        v = W.unit(UP - m * float(UP @ m))
        h = np.cross(v, m)
        for i in range(3):
            for j in range(4):
                w.plate(c + t * 118 * e + h * 66 * (i - 1) + v * 66 * (j - 1.5), m, v, (62, 14, 62), W.BLUE)
        for j in range(4):
            w.plate(c + t * 118 * e + v * (84 - 50 * j) + m * 14, m, h, (14, 10, 150 - 50 * (j == 3)), RUBY if j or e > 0 else GOLD)
    for i in range(-2, 3):
        for j in range(0, 3):
            w.plate(o * (850 + 78 * j) + t * 92 * i - UP * 130, UP, o, (86, 26, 72), GOLD)


def build(w):
    ogre(w)
    pot(w)
    larder(w)
    door = W.unit(-X * 0.86 - Z * 0.10 + UP * 0.02)
    rock(w, lambda d: d @ door > math.cos(0.36 + 0.05 * math.sin(5 * math.atan2(d[1], d[2]))) or d[1] > 0.965)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ FACE > -0.1 else (RUBY if d[1] < 0.2 else GOLD))
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.26, -0.40)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "mouth", "knight", "carrot", "soup", "spoon", "pot", "ear", "hair", "arm", "bubble", "fire", "hung", "armour", "book", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 - X * 60 + UP * 60, -UP * 90, UP, 118),
    "ogre": eye(FACE * 1010 + UP * 120, UP * 40, UP, 92),
    "knight": eye(X * 330 + Z * 950 - UP * 160, POT + UP * 130, UP, 84),
    "larder": eye(-X * 420 - Z * 560 - UP * 200, X * 300 - Z * 800 + UP * 500, UP, 104),
    "book": eye(-X * 300 - Z * 700 + UP * 260, at(0, 3.55) * 860 + UP * 40, UP, 104),
    "back": eye(-Z * 860 + X * 60 - UP * 60, UP * 40, UP, 116),
}
PARTS = {"nucleus": "Rootball", "membrane": "Fangs", "cytoplasm": ("Kitchen", "clumps"), "sky": "Stormfront"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Rootvole", "element": "Mass", "count": 4},
    {"species": "Fox", "element": "Time", "count": 4},
    {"species": "Weevil", "element": "Charge", "count": 4},
    {"species": "TreeFrog", "element": "Space", "count": 4},
    {"species": "Owl", "element": "Mass", "count": 3},
]
HIVES = []
