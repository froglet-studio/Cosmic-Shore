"""A phoenix at home, with everything scorched up to the same height."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "notthegoodchair"
SEED = 1327
NAME = "Not the Good Chair"
DESCRIPTION = "A cave with a phoenix in it, on a quiet evening. It happens about every five hundred years, and it has never once been convenient. He has given up on curtains. The core is the phoenix. He is an old bird now, and a bit thin on top, and he keeps himself in seven tidy jars along the wall, with the dates on. He was just reading. And now he has got that feeling, in the feet, and it is going up. The newts from next door have been very good about it. They have made a line, and they pass the bucket along. He would like to say something to mark the occasion. All that he can think of is that somebody ought to move the chair."
ORIGIN = {
    "maker": "an egg, a fire, and an egg",
    "today": "a cell gives way to a new cell, and the new one finds the old one's things about",
    "needs": "two great wings of flame going up on each side, and jars, and a line of newts",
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


def ledge(w, c, o, down, team=None, wide=2, deep=(-1, 2)):
    """Somewhere to stand, `down` below c."""
    t = np.cross(UP, o)
    w.part = "ledge"
    for i in range(-wide, wide + 1):
        for j in range(deep[0], deep[1] + 1):
            w.plate(c - UP * down + t * 88 * i + o * 76 * j, UP, o, (82, 28, 70), team if team and (i + j) % 3 == 0 else W.BLUE)


def phoenix(w):
    """He has got that feeling."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.33 * e, 0.16, [(22, RUBY, 36), (60, W.BLUE, 34), (94, JADE, 26)])
        arc(w, FACE, UP, [(e * 0.16, 0.44), (e * 0.33, 0.52), (e * 0.52, 0.46)], 30, 28, RUBY, lift=502)
    w.part = "beak"
    limb(w, [FACE * 450 - UP * 20, FACE * 560 - UP * 40, FACE * 650 - UP * 100, FACE * 680 - UP * 190], 92, JADE, 38, lambda t: 1.05 - 0.88 * t)
    limb(w, [FACE * 450 - UP * 150, FACE * 540 - UP * 190, FACE * 590 - UP * 250], 50, JADE, 34, lambda t: 1.05 - 0.6 * t)
    w.part = "crest"                                            # a bit thin on top
    for k in range(7):
        x = 0.22 * (k - 3)
        a = W.unit(UP * math.cos(x) + side * math.sin(x)) * 476
        long = 330 - 34 * abs(k - 3)
        limb(w, [a, a + UP * long * 0.4 + side * 40 * x, a + UP * long * 0.75 + side * 200 * x + X * 20 * (-1) ** k, a + UP * long + side * 260 * x], 42, GOLD if k % 2 else RUBY, 40, lambda t: 1.2 * math.sin(math.pi * (0.28 + 0.68 * t)))
    w.part = "wing"
    for e in (-1, 1):
        s = side * e * 470 - UP * 130 - FACE * 40
        for k in range(9):                                      # and it is going up
            g = -0.55 + 0.235 * k
            go = side * e * math.cos(g) + UP * math.sin(g)
            long = 330 + 150 * math.sin(math.pi * (k + 1.5) / 11)
            mid = s + go * long * 0.55 + Z * 60
            tip = s + go * long + UP * 90 + Z * 90
            tip *= min(1.0, 1110 / np.linalg.norm(tip))
            limb(w, [s + go * 60, mid, tip], 46, lambda i, n, k=k: (GOLD if i > n * 0.62 else RUBY) if k % 2 else (JADE if i < n * 0.2 else GOLD), 42, lambda t: 0.72 + 0.62 * t if t < 0.6 else 1.09 - 2.1 * (t - 0.6))
    w.part = "ruff"
    for a in range(4):
        many = 24
        for k in range(many):
            g = math.tau * (k + 0.5 * (a % 2)) / many
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(o * (330 + 26 * a) - UP * (390 + 40 * a), W.unit(o * 0.8 - UP * 0.35), W.unit(UP + o * 0.4), (74, 18, 78), RUBY if (k + a) % 2 else GOLD)
    w.part = "glasses"                                          # he was just reading
    c = -X * 330 - UP * 560 + Z * 560
    for e in (-1, 1):
        w.ring(c + X * 62 * e, W.unit(Z + UP * 0.5), 46, 11, 11, 13, JADE, fill=0.94)
    w.rod([c - X * 18, c + UP * 12, c + X * 18], 10, 10, 18, JADE, normal=Z, fill=0.95)


def newt(w, c, look, team, size, bucket):
    """Very good about it."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    w.part = "newt"
    limb(b, [p(-70, -52), p(-34, -58), p(-8, -34), p(0, 6), p(4, 42)], 24, team, 14, lambda t: 0.3 + 0.9 * math.sin(math.pi * (0.12 + 0.6 * t)))
    limb(b, [p(4, 56), p(22, 62), p(40, 60)], 22, team, 11, lambda t: 1.05 - 0.4 * t)
    for e in (-1, 1):
        ball(b, p(20, 82, 14 * e), 10, u, W.BLUE, 8, 6)
        b.plate(p(30, 83, 15 * e), f, u, (5, 5, 5), RUBY)
        limb(b, [p(2, 26, 18 * e), p(20, 20, 36 * e), p(30, 30, 56 * e)], 7, team, 12)
        limb(b, [p(-6, -34, 16 * e), p(12, -48, 24 * e), p(20, -62, 24 * e)], 8, team, 12)
    if bucket:
        q = p(36, 4, 58)
        turned(b, q, u, [(0, 6), (3, 17), (36, 24), (39, 25)], lambda t, g: JADE if team != JADE else GOLD, course=11, pane=13, thick=7)
        b.rod([q + u * 38 + s * 22, q + u * 58, q + u * 38 - s * 22], 5, 5, 14, RUBY, normal=f, fill=0.94)
        for j in range(3):
            b.plate(q + u * 42 + (f * math.cos(2.1 * j) + s * math.sin(2.1 * j)) * 8, u, f, (13, 6, 13), W.BLUE)


def home(w):
    for k in range(5):                                          # and they pass it along
        lo = 0.98 - 0.44 * k
        o = at(0, lo)
        c = o * 860 - UP * (250 - 34 * k)
        newt(w, c, -o * 0.7 + np.cross(UP, o) * -0.7, (JADE, GOLD, JADE, RUBY, JADE)[k], 1.65, k % 2 == 0)
        ledge(w, c, o, 118, None, 1, (-1, 1))
    for k in range(7):                                          # with the dates on
        lo = 2.25 + 0.27 * k
        o = at(0, lo)
        t = np.cross(UP, o)
        c = o * 900 - UP * 330
        w.part = "jar"
        turned(w, c, UP, [(0, 20), (6, 70), (60, 94), (130, 88), (160, 56), (176, 60)], lambda a, f, k=k: (GOLD, JADE)[k % 2] if not 0.42 < a < 0.60 else W.BLUE, course=30, pane=36, thick=13)
        turned(w, c + UP * 182, UP, [(0, 66), (22, 54), (36, 16), (52, 20), (62, 5)], lambda a, f: RUBY, course=22, pane=28, thick=11)
        for j in range(k % 4 + 1):
            w.plate(c - o * 104 + UP * 74 + t * 17 * (j - k % 4 / 2), -o, UP, (8, 9, 34), RUBY)
        ledge(w, c, o, 24, None, 1, (0, 1))
    w.part = "chair"                                            # somebody ought to move it
    o = at(0, 2.30)
    c = o * 850 + UP * 160
    p, f, u, s = loose(c, UP, W.unit(-o + X * 0.3))
    for i in range(-2, 3):
        for j in range(-2, 3):
            w.plate(p(j * 40, 0, i * 44), u, f, (41, 40, 37), RUBY)
            w.plate(p(-104, 60 + 42 * (j + 2), i * 44), f, u, (41, 34, 39), RUBY if (i + j) % 2 else GOLD)
    for e in (-1, 1):
        limb(w, [p(-90, 66, 122 * e), p(90, 66, 122 * e)], 30, RUBY, 34)
        for x in (-80, 84):
            limb(w, [p(x, -30, 92 * e), p(x, -100, 100 * e)], 13, GOLD, 30)
    ledge(w, c, o, 122, None, 2, (-1, 2))
    w.part = "soot"                                             # all up to the same height
    for k in range(52):
        g = math.tau * k / 52
        d = at(0.40 + 0.05 * math.sin(k * 1.7) + 0.04 * math.sin(k * 0.6), g)
        w.plate(d * 1112, d, UP - d * d[1], (math.tau * 1112 * math.cos(0.40) / 52 * 0.94, 14, 90 + 50 * abs(math.sin(k * 2.3))), RUBY)


def build(w):
    phoenix(w)
    home(w)
    rock(w, lambda d: d[1] > 0.80 + 0.05 * math.sin(6 * math.atan2(d[2], d[0])))
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > 0.05 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.66, -0.72)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1080, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "beak", "crest", "newt", "chair", "jar", "glasses", "wing", "ruff", "ledge", "soot", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 - X * 30 + UP * 60, UP * 30, UP, 120),
    "phoenix": eye(FACE * 1010 + UP * 40, UP * 60, UP, 96),
    "newts": eye(X * 60 + Z * 980 - UP * 60, at(-0.25, 0.70) * 880, UP, 84),
    "chair": eye(X * 60 + Z * 960 + UP * 330, at(0.18, 2.30) * 860, UP, 76),
    "jars": eye(-X * 460 - Z * 0 - UP * 60 + Z * 560, at(-0.30, 3.0) * 900, UP, 104),
    "back": eye(-Z * 860 + X * 60 + UP * 260, UP * 40, UP, 118),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Knitting", "cytoplasm": ("Ash", "streams"), "sky": "Hearth"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Salamander", "element": "Mass", "count": 4},
    {"species": "Peafowl", "element": "Time", "count": 2},
    {"species": "WeaverBird", "element": "Charge", "count": 4},
    {"species": "Macaw", "element": "Space", "count": 4},
    {"species": "Weevil", "element": "Mass", "count": 3},
]
HIVES = []
