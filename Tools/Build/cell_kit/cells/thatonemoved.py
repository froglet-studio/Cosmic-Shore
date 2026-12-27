"""A hall of mirrors at a fair, and a boy who has noticed something about the seventh."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "thatonemoved"
SEED = 1237
NAME = "That One Moved"
DESCRIPTION = "The hall of mirrors, at the back of the fair, for a penny. The core is a boy, and there are ten more of him round the walls. There is a tall one and a wide one. There is one who is all chin. One is upside down, and one is a very long way off and seems to be going. He has put out his tongue, and they have all put out their tongues. He has pulled his ears, and they have all pulled theirs. That was the end of the pennyworth, and he was on his way out when he looked back at the seventh. He has not got his arm up. He is quite sure that he has not got his arm up. It is friendly enough. It is only waving."
ORIGIN = {
    "maker": "a carpenter, some bent glass and a wet Bank Holiday",
    "today": "a cell copies itself, and one time in a great many the copy is not quite right",
    "needs": "a ring of tall frames to fly along, the same face in every one, and an arm coming out of the seventh",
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
WAVER = 6
#       tall   wide  upside down
SHAPES = [(1.45, 0.66, 1), (0.62, 1.45, 1), (1.0, 1.0, -1), (1.35, 1.05, 1), (0.42, 0.42, 1), (0.80, 1.55, 1), (1.05, 1.0, 1), (1.50, 0.50, 1), (0.55, 1.10, -1), (1.20, 1.35, 1)]
PICTURE = (
    "....JJRJJ....",
    "..JJJJRJJJJ..",
    ".JJJJJRJJJJJ.",
    ".RRRRRRRRRRR.",
    "GGGGGGGGGGGGG",
    "GGBBGGGGGBBGG",
    "GBRRBGGGBRRBG",
    "GBRRBGGGBRRBG",
    "GGBBGGRGGBBGG",
    "GGGGGRRRGGGGG",
    "GGGGGGGGGGGGG",
    ".GRRGGGGGRRG.",
    ".GGRRRRRRRGG.",
    "..GGGRRRGGG..",
    "...GGRRRGG...",
    ".....RRR.....",
)
WINK = {5: "GGBBGGGGGGGGG", 6: "GBRRBGGGGGGGG", 7: "GBRRBGGGRRRRG", 8: "GGBBGGRGGGGGG", 13: "..GGGGGGGGG..", 14: "...GGGGGGG...", 15: "............."}


def boy(w):
    """He has not got his arm up."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        n = W.unit(FACE + side * e * 0.36 + UP * 0.16)
        c = n * 484
        for j, (r, team) in enumerate(((26, RUBY), (66, W.BLUE))):
            many = (5, 13)[j]
            for k in range(many):
                g = math.tau * k / many
                o = np.cross(UP, n) * math.cos(g) + UP * math.sin(g)
                w.plate(c + n * (20 - 7 * j) + o * r, n, o, (math.tau * r / many * 0.9, 20, 38), team)
        w.rod([spot(FACE, e * x, y, 512)[0] for x, y in ((0.20, 0.42 + 0.05 * (e > 0)), (0.36, 0.48 + 0.05 * (e > 0)), (0.52, 0.42))], 24, 22, 40, RUBY, normal=lambda q: W.unit(q), fill=0.95)
    w.part = "nose"
    ball(w, spot(FACE, 0, -0.05, 500)[0], 42, UP, RUBY, 24, 14)
    w.part = "mouth"
    for k in range(-4, 5):
        q, m = spot(FACE, 0.070 * k, -0.30 + 0.0068 * k * k, 480)
        w.plate(q, m, W.unit(np.cross(UP, m)), (28, 22, 32), RUBY)
    for j in range(5):                                          # and out it goes
        wide = 1 if j < 4 else 0.6
        for x in (-1, 1):
            q = spot(FACE, 0, -0.36, 486)[0] + FACE * (16 + 24 * j) - UP * (24 * j + 5 * j * j) + side * 26 * x * wide
            w.plate(q, W.unit(UP + FACE * (0.35 + 0.14 * j)), W.unit(FACE - UP * (0.5 + 0.2 * j)), (49 * wide, 20, 36), RUBY)
    w.part = "hat"
    turned(w, UP * 226, UP, [(0, 452), (64, 462), (66, 436), (140, 384), (230, 270), (292, 120)], lambda t, g: RUBY if t < 0.24 or 0.45 < t < 0.60 else JADE, course=54, pane=62, thick=20)
    ball(w, UP * 575, 66, UP, RUBY, 32, 16)
    w.part = "ear"
    for e in (-1, 1):
        s = W.unit(side * e + UP * 0.02) * 478
        for j in range(3):
            for x in (-1, 0, 1):
                w.plate(s + side * e * (18 + 34 * j) + UP * (34 - 5 * j) * x * 1.2, FACE, UP, (32, 24, 38 - 5 * j), GOLD if j else RUBY)
    w.part = "scarf"
    for a in range(3):
        many = 34
        for k in range(many):
            g = math.tau * (k + 0.5 * (a % 2)) / many
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(o * (330 + 34 * a) - UP * (400 + 26 * a), W.unit(o * 0.7 - UP * 0.5), np.cross(UP, o), (44, 24, math.tau * (330 + 34 * a) / many * 0.94), JADE if k % 6 < 3 else RUBY)
    w.part = "arm"                                              # there. Both of them
    for e in (-1, 1):
        a = W.unit(X * e * 0.88 - UP * 0.48) * 500
        limb(w, [a, X * e * 600 - UP * 420 + Z * 60, X * e * 590 - UP * 660 + Z * 150], 46, JADE, 42, lambda t: 1.1 - 0.2 * t)
        ball(w, X * e * 588 - UP * 712 + Z * 166, 46, UP, GOLD, 26, 14)


def mirrors(w):
    """For a penny."""
    for k, (tall, wide, way) in enumerate(SHAPES):
        lo = math.pi / 2 + 0.56 + (math.tau - 1.12) * k / (len(SHAPES) - 1)
        d = at(0.02, lo)
        o = W.unit(d * np.array([1, 0, 1]))
        t = np.cross(UP, o) * -1                                # to the right, as you look at it
        c = o * 1010 + UP * 10
        w.part = "frame"
        H, L = 400, 190
        rim = [np.array((L * math.copysign(abs(math.cos(g)) ** 0.7, math.cos(g)), H * math.copysign(abs(math.sin(g)) ** 0.7, math.sin(g))))
               for g in np.linspace(0, math.tau, 721)]
        far = np.concatenate(([0.0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(rim, rim[1:])])))
        n = 36
        for i in range(n):                                      # even steps along the rim, or the corners come apart
            (x0, y0), (x1, y1) = (rim[int(np.searchsorted(far, far[-1] * v))] for v in (i / n, (i + 1) / n - 1e-9))
            q = c + t * (x0 + x1) / 2 + UP * (y0 + y1) / 2
            q = q * min(1.0, 1120 / np.linalg.norm(q))
            w.plate(q, -o, t * (x1 - x0) + UP * (y1 - y0), (46, 40, far[-1] / n * 0.94), RUBY if k == WAVER else GOLD)
        w.part = "glass"
        for i in range(-2, 3):
            for j in range(-5, 6):
                if (i / 2.9) ** 4 + (j / 5.7) ** 4 < 1:
                    q = c + t * 66 * i + UP * 66 * j + o * 40
                    if np.linalg.norm(q) < 1140:
                        w.plate(q, -o, UP, (63, 10, 63), W.BLUE)
        w.part = "him"
        s = 25.0
        for y, row in enumerate(PICTURE):
            if k == WAVER and y in WINK:
                row = WINK[y]
            for x, ch in enumerate(row):
                if ch == ".":
                    continue
                px = (x - 6) * s * wide
                py = (7.5 - y) * s * tall * 1.15 * way
                if k == 3:                                      # all chin
                    px *= 0.55 + 0.07 * y
                sx = s * wide * ((0.55 + 0.07 * y) if k == 3 else 1)
                if abs(px) > 170:
                    continue
                w.plate(c + t * px + UP * py - o * (6 + (4 if ch != "G" else 0)), -o, UP, (sx * 0.95, 13, s * tall * 1.15 * 0.95), TEAM[ch])
        if k == WAVER:
            w.part = "waving"
            a = c - t * 110 - UP * 200
            limb(w, [a, a - o * 130 - UP * 30, a - o * 210 + UP * 120], 34, JADE, 34)
            h = a - o * 214 + UP * 172
            ball(w, h, 40, UP, GOLD, 24, 13)
            for j in range(4):
                v = W.unit(UP + t * 0.34 * (j - 1.5))
                limb(w, [h + v * 36, h + v * 108], 12, GOLD, 25)


def hall(w):
    w.part = "bulb"                                             # some of them work
    for e in (-1, 1):
        for k in range(54):
            lo = math.tau * k / 54
            d = at(0.50 * e, lo)
            ball(w, d * 1040, 21, -d, (GOLD, RUBY, JADE)[k % 3] if e > 0 else (GOLD, W.BLUE)[k % 2], 20, 13)
    w.part = "stripe"                                           # it is a tent, really
    for a in range(8):
        la = 0.62 + 0.115 * a
        r = 1100 * math.cos(la)
        many = 24
        for k in range(many):
            wide = math.tau * r / many
            if wide < 24 and k % 2:
                continue
            d = at(la, math.tau * (k + 0.5) / many)
            w.plate(d * 1100, d, UP - d * d[1], (wide * 0.95, 14, 118), RUBY if k % 4 < 2 else W.BLUE)
    w.part = "boards"
    for a in range(9):
        la = -0.60 - 0.105 * a
        r = 1100 * math.cos(la)
        many = max(5, int(math.tau * r / 126))
        for k in range(many):
            d = at(la, math.tau * (k + 0.5 * (a % 2)) / many)
            w.plate(d * 1100, d, np.cross(UP, d), (106, 18, math.tau * r / many * 0.95), JADE if (a * 3 + k) % 9 == 0 else W.BLUE)
    w.part = "ticket"
    c = X * 260 + Z * 700 - UP * 690
    n = W.unit(UP + Z * 0.35)
    v = W.unit(np.cross(X, n)) * -1
    A = ("GGGGGGGGG", "GRRGRGRRG", "GRGGRGRGG", "GRGGRGRRG", "GGGGGGGGG")
    for y, row in enumerate(A):
        for x, ch in enumerate(row):
            w.plate(c - X * 26 * (x - 4) + W.unit(np.cross(n, X)) * 26 * (y - 2), n, X, (24, 12, 24), TEAM[ch])


def build(w):
    boy(w)
    mirrors(w)
    hall(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d[1] < 0.55 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and d[1] < 0.5:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.72, -0.72)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1070, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "mouth", "hat", "ear", "scarf", "waving", "him", "arm", "frame", "ticket", "glass", "bulb", "stripe", "boards")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 960 - X * 60 + UP * 60, UP * 0, UP, 116),
    "boy": eye(FACE * 980 + X * 60, UP * 40, UP, 92),
    "mirrors": eye(X * 330 + Z * 700 + UP * 40, X * 860 - Z * 200, UP, 108),
    "waver": eye(X * 130 - Z * 860 + UP * 60, at(0.02, math.pi / 2 + 0.56 + (math.tau - 1.12) * 6 / 9) * 980, UP, 96),
    "round": eye(-X * 660 + Z * 330 + UP * 60, -X * 700 - Z * 760, UP, 108),
    "back": eye(-Z * 760 + UP * 200 + X * 60, UP * 0, UP, 116),
}
PARTS = {"nucleus": "Swings", "membrane": "Impossiblestairs", "cytoplasm": ("Upstairswindows", "layers"), "sky": "Bigtop"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Starling", "element": "Mass", "count": 4},
    {"species": "StagBeetle", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
    {"species": "Weevil", "element": "Mass", "count": 3},
]
HIVES = []
