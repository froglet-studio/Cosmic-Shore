"""A tunnel of love at the end of the season, and the one who does the arrows."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, box, eye, floor, limb, loose, mosaic, on_wall, stare, turned

KEY = "ninetimes"
SEED = 1693
NAME = "They Have Been Round Nine Times"
DESCRIPTION = "A tunnel of love, at the fair, on the last night of the season. It is a dark cave made of plaster, with a canal in it, and hearts. The core is the one who does the arrows. He has done two hundred couples since May. He has one arrow left, and he is keeping it. There is a boat with two swans on it, and a boat with nobody in it, and a boat with a man who thought that it was the ghost train. Then there are the two in the blue one. They got in at half past six. They were not going to sit together, it was only that there was a queue. They have been round nine times. Neither of them has said anything yet. He says that he is not needed here. He is just going to put the lights down a little."
ORIGIN = {
    "maker": "a slow boat, the dark, and two shy people",
    "today": "two cells going round together often enough will not need to be introduced",
    "needs": "a canal that goes all the way round with swan boats on it, and hearts on the walls",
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


def somebody(w, c, look, coat, size, up=(0, 0), hair=None):
    """A small person. `up` lifts the hands on each side, from 0 (down) to 1 (over the head)."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    limb(b, [p(0, -34), p(2, 10), p(2, 42)], 26, coat, 14, lambda t: 1.15 - 0.3 * t)
    ball(b, p(4, 72), 23, u, GOLD if coat != GOLD else JADE, 13, 10)
    for e, h in zip((-1, 1), up):
        limb(b, [p(4, 36, 24 * e), p(16, 20 + 40 * h, 50 * e), p(34, -6 + 110 * h, 52 * e)], 8, coat, 13)
        b.plate(p(27, 78, 9 * e), f, u, (5, 7, 8), RUBY)
        limb(b, [p(0, -40, 13 * e), p(4, -84, 14 * e)], 10, coat, 14)
    if hair:
        turned(b, p(0, 80), u, [(0, 27), (14, 22), (22, 5)], lambda t, q: hair, course=11, pane=13, thick=7)


def face(w, c, look, r, skin, ring, shut=False, open_=0):
    """A face on a ball: `open_` is how wide the mouth is."""
    p, f, u, s = loose(c, UP, look)
    ball(w, c, r, UP, skin, max(18, r * 0.36), 14)
    for e in (-1, 1):
        m = W.unit(f + s * 0.40 * e + u * 0.24)
        x = W.unit(np.cross(u, m))
        y = np.cross(m, x)
        q = c + m * (r + 9)
        if shut:
            for j in (-2, -1, 0, 1, 2):
                w.plate(q + x * r * 0.085 * j - y * r * 0.02 * j * j, m, x, (r * 0.07, 10, r * 0.085), ring)
            continue
        for a, team in ((0.06, ring), (0.17, W.BLUE), (0.27, ring)):
            many = max(5, int(round(math.tau * a * r / max(13, r * 0.10))))
            for k in range(many):
                g = math.tau * k / many
                o = x * math.cos(g) + y * math.sin(g)
                w.plate(q + o * a * r, m, o, (math.tau * a * r / many * 0.9, 11, r * 0.095), team)
    m = W.unit(f - u * 0.34)
    q = c + m * (r + 9)
    y = np.cross(m, s)
    if open_:
        many = max(6, int(math.tau * open_ / 18))
        for k in range(many):
            g = math.tau * k / many
            o = s * math.cos(g) + y * math.sin(g)
            w.plate(q + o * open_, m, o, (math.tau * open_ / many * 0.9, 16, r * 0.12), ring)
    else:
        for j in (-2, -1, 0, 1, 2):
            w.plate(q + s * r * 0.12 * j - y * r * -0.02 * j * j, m, s, (r * 0.09, 11, r * 0.115), ring)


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


def cupid(w):
    """He has one arrow left, and he is keeping it."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.31 * e, 0.12, [(24, JADE, 38), (62, W.BLUE, 34), (98, GOLD, 28)])
        arc(w, FACE, UP, [(e * 0.14, 0.46), (e * 0.32, 0.54), (e * 0.50, 0.46)], 26, 30, GOLD, lift=506)
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.24, -0.34), (-0.10, -0.44), (0.10, -0.44), (0.24, -0.34)], 30, 32, GOLD, lift=506)
    w.part = "curl"
    for k in range(15):
        x = 0.19 * (k - 7)
        a = W.unit(UP * math.cos(x) + side * math.sin(x) + FACE * 0.34) * 486
        n = W.unit(a)
        t = W.unit(np.cross(FACE, n))
        pts = [a + n * (46 + (30 + 0) * math.sin(g) * (1 - g / 11)) + t * 34 * math.cos(g) * (1 - g / 11) + FACE * 5 * g for g in (0.0, 0.8, 1.6, 2.4, 3.2, 4.0, 4.8, 5.6, 6.4)]
        limb(w, pts, 17, GOLD, 24)
    w.part = "wing"
    for e in (-1, 1):
        for j in range(4):
            for i in range(5 - j // 2):
                g = 0.20 + 0.30 * i - 0.05 * j
                o = side * e * math.cos(g) + UP * math.sin(g)
                q = side * e * 500 + UP * 60 + FACE * 40 + o * (60 + 76 * j)
                w.plate(q, W.unit(FACE + side * 0.25 * e), o, (54 + 14 * j, 18, 70), JADE if j < 3 else GOLD)
    w.part = "bow"
    c = side * 330 - UP * 470 + FACE * 480
    P = [c + W.unit(side * 0.9 + UP * 0.45) * 250 * x + W.unit(UP * 0.9 - side * 0.45) * y for x, y in ((-1.0, 30), (-0.72, 104), (-0.30, 96), (0, 60), (0.30, 96), (0.72, 104), (1.0, 30))]
    limb(w, P, 21, JADE, 34, lambda t: 1.0)
    limb(w, [P[0], P[-1]], 7, W.BLUE, 40)


def swan_boat(w, lo, coat, riders, k):
    """Mind the step."""
    d = at(0, lo)
    c = d * 830 - UP * 330
    t = np.cross(UP, d) * -1.0
    p, f, u, s = loose(c, UP, t)
    w.part = "boat"
    for x in range(-3, 4):
        half = 104 * math.sqrt(max(0.1, 1 - (x / 4.1) ** 2))
        for e in (-1, 1):
            for y in (0, 1):
                w.plate(p(54 * x, 22 + 50 * y, (half + 10 * y) * e), W.unit(s * e + f * 0.12 * x - u * 0.12), f, (47, 16, 50), coat)
        w.plate(p(54 * x, -6), u, f, (half * 1.7, 14, 50), coat)
    limb(w, [p(200, 40), p(270, 110), p(262, 220), p(196, 290), p(224, 350), p(280, 346)], 33, coat, 30, lambda q: 1.25 - 0.45 * q)
    ball(w, p(268, 350), 40, UP, coat, 26, 11)
    limb(w, [p(300, 342), p(362, 322)], 22, GOLD if coat != GOLD else RUBY, 22, lambda q: 1.1 - 0.7 * q)
    for e in (-1, 1):
        w.plate(p(284, 364, 42 * e), W.unit(s * e + f * 0.3), u, (14, 12, 18), RUBY if coat != RUBY else GOLD)
        for j in range(3):
            w.plate(p(-60 - 62 * j, 120 + 26 * j, 128 * e), W.unit(s * e + u * 0.2), W.unit(f - u * 0.35), (84 - 8 * j, 15, 76), coat)
    w.part = "rider"
    for x, z, dress, hair in riders:
        somebody(w, p(x, 128, z), f, dress, 1.35, (0, 0), hair)


def canal(w):
    """All the way round, and nobody in a hurry."""
    w.part = "water"
    for r, y in ((716, -390), (790, -398), (864, -398), (938, -390)):
        n = int(math.tau * r / 84)
        for k in range(n):
            g = math.tau * (k + 0.5 * (r in (790, 938))) / n
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(o * r + UP * (y + 10 * math.sin(6 * g + r)), W.unit(UP + np.cross(UP, o) * 0.12 * math.cos(6 * g + r)), o, (math.tau * r / n * 0.88, 14, 58), JADE if (k + int(r)) % 7 == 0 else W.BLUE)
    w.part = "bank"
    for r, y, team in ((660, -352, GOLD), (1000, -330, GOLD)):
        n = int(math.tau * r / 96)
        for k in range(n):
            g = math.tau * k / n
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(o * r + UP * y, UP, o, (math.tau * r / n * 0.90, 40, 40), team if k % 2 else W.BLUE)
    swan_boat(w, 0.72, W.BLUE, ((20, -44, JADE, RUBY), (20, 44, GOLD, JADE)), 0)      # the two in the blue one
    swan_boat(w, 2.60, RUBY, ((10, 0, JADE, GOLD),), 1)
    swan_boat(w, 4.00, JADE, (), 2)
    swan_boat(w, 5.35, GOLD, ((-40, 0, RUBY, None),), 3)


HEART = [".rr.rr.", "rrrrrrr", "rrrrrrr", ".rrrrr.", "..rrr..", "...r..."]


def hearts(w):
    w.part = "heart"
    for k, (lo, la, px) in enumerate(((0.40, 0.30, 46), (2.75, 0.30, 46), (3.45, 0.10, 34), (4.02, 0.34, 46), (4.72, 0.10, 34), (5.35, 0.34, 46), (0.0 - 0.18, 0.06, 34))):
        mosaic(w, on_wall(at(la, lo), 1080, UP), HEART, px, {"r": RUBY if k % 3 != 2 else GOLD}, 16)
    w.part = "arrow"                                            # the last one
    d = at(0.24, 2.10)
    a, b = d * 860 - X * 150 - UP * 60, d * 860 + X * 130 + UP * 60
    limb(w, [a, b], 10, GOLD, 34)
    g = W.unit(b - a)
    for i, half in ((0, 34), (1, 20), (2, 8)):
        for e in (-1, 1):
            w.plate(b + g * (18 + 24 * i) + UP * half * 0.6 * e, Z, g, (max(12, half * 1.1), 14, 23), RUBY)
    w.part = "bulb"
    for k in range(30):
        g = math.tau * k / 30
        c = at(0.62 + 0.07 * math.sin(5 * g), g) * 1030
        if c[2] > 780:
            continue
        ball(w, c, 24, UP, (GOLD, JADE, RUBY)[k % 3], 18, 10)


def build(w):
    cupid(w)
    hearts(w)
    canal(w)
    rock(w, lambda d: d[1] > 0.93, rows=30, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d @ FACE > -0.35 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.86, -0.84)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "curl", "bow", "wing", "arrow", "rider", "boat", "heart", "bulb", "water", "bank", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 60, UP * 10, UP, 124),
    "cupid": eye(FACE * 1010 + UP * 30, UP * 30, UP, 106),
    "blue": eye(-X * 100 + Z * 960 + UP * 60, at(-0.22, 0.72) * 830, UP, 94),
    "ghost": eye(X * 200 + Z * 940 + UP * 60, at(-0.22, 2.55) * 830, UP, 94),
    "back": eye(X * 620 + Z * 40 + UP * 330, X * 160 - Z * 900 - UP * 200, UP, 112),
}
PARTS = {"nucleus": "Bud", "membrane": "Kelp", "cytoplasm": ("Volley", "streams"), "sky": "Icecave"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Swan", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Butterfly", "element": "Charge", "count": 4},
    {"species": "Dragonfly", "element": "Space", "count": 4},
    {"species": "TreeFrog", "element": "Mass", "count": 3},
]
HIVES = []
