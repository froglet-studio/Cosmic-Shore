"""A cave where they have only ever seen shadows, and one of them has been outside."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, box, eye, floor, limb, loose, mosaic, on_wall, stare, turned

KEY = "preferredthe"
SEED = 1657
NAME = "We Preferred the Rabbit"
DESCRIPTION = "A cave with a fire in it, and a very long bench. The people on the bench have been watching the wall all their lives. It is shadows. There is a rabbit, and a dog, and a sort of swan. They have favourites. The core is one of them, and he has just got back. He got up, and went and had a look outside, and nobody had ever done that. He says that it is bigger. He says that there is a thing up there, and you cannot look at it, and it is on nearly all day. He says that the rabbit is hands. There has been a silence. He has gone a very funny colour, and he has got sand in everything. They have asked him, quite kindly, if he would mind sitting down, because it is the swan next."
ORIGIN = {
    "maker": "a fire, a wall, and a pair of hands",
    "today": "a cell only ever knows the outside by the marks that it makes on the wall",
    "needs": "a long bench of people looking at a wall, big shadow shapes on it, and a fire behind",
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


def back(w):
    """He says that it is bigger."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):                                           # where the glasses were
        stare(w, FACE, UP, 0.31 * e, 0.14, [(26, RUBY, 40), (68, W.BLUE, 36), (108, W.BLUE, 36), (138, JADE, 24)])
        arc(w, FACE, UP, [(e * 0.14, 0.56), (e * 0.32, 0.62), (e * 0.52, 0.50)], 28, 30, GOLD, lift=506)
    w.part = "mouth"
    q, m = spot(FACE, 0, -0.36, 498)
    y = np.cross(m, side)
    for a, team in ((74, GOLD), (38, W.BLUE)):
        many = int(math.tau * a / 32)
        for k in range(many):
            g = math.tau * k / many
            o = side * math.cos(g) * 1.35 + y * math.sin(g)
            w.plate(q + o * a, m, W.unit(o), (32, 24, 36), team)
    w.part = "nose"
    ball(w, FACE * 516 - UP * 50, 46, UP, GOLD, 26, 14)         # it is going to peel
    w.part = "hat"                                              # he has been to the seaside
    turned(w, UP * 372, UP, [(0, 540), (26, 420), (60, 300), (150, 286), (240, 210), (262, 60)], lambda t, a: JADE if 0.42 < t < 0.56 else GOLD, course=50, pane=58, thick=18)
    w.part = "arm"                                              # as big as this
    for e in (-1, 1):
        b = side * 760 * e + UP * 190 + FACE * 170
        limb(w, [side * 440 * e - UP * 170, side * 690 * e - UP * 170 + FACE * 90, b], 42, RUBY, 36)
        for k in range(5):
            g = -0.9 + 0.45 * k
            limb(w, [b, b + (UP * math.cos(g) + side * math.sin(g)) * 96], 15, RUBY, 28)


RABBIT = ["..x....x..", "..xx..xx..", "..xx..xx..", "...xxxx...", "..xxxxxx..", "..xoxxox..", "..xxxxxx..", "...xxxx...", "..xxxxxx..", ".xxxxxxxx.", ".xxxxxxxx."]
DOG = ["..xx........", ".xxxxx......", "xxxxxxxxx...", "xxxxoxxxxxxx", ".xxxxxxxxxxx", "..xxxxxxx...", "..xxxxxxxxx.", "..xxxxx.....", ".xxxxxx.....", ".xxxxxx....."]
SWAN = ["......xxx.", ".....xxoxx", "....xx..xx", "....xx....", ".....xx...", ".xx...xx..", "xxxxxxxxx.", "xxxxxxxxxx", ".xxxxxxxx.", "...xxxx..."]


def shadows(w):
    """They have favourites."""
    for lo, la, pic, team, px in ((0.52, 0.14, RABBIT, JADE, 44), (2.66, 0.16, SWAN, GOLD, 44), (3.90, 0.16, DOG, JADE, 46), (5.30, 0.16, RABBIT, RUBY, 46)):
        w.part = "shadow"
        mosaic(w, on_wall(at(la, lo), 1080, UP), pic, px, {"x": team, "o": W.BLUE}, 16)


def bench(w):
    """All their lives."""
    w.part = "bench"
    n = 74
    for k in range(n):
        g = math.tau * k / n
        o = X * math.cos(g) + Z * math.sin(g)
        for r in (770, 826):
            w.plate(o * r - UP * 420, UP, o, (math.tau * r / n * 0.92, 26, 50), W.BLUE)
    for k in range(17):
        g = math.tau * (k + 0.5) / 17
        o = X * math.cos(g) + Z * math.sin(g)
        if o[2] > 0.93:
            continue                                            # his place
        w.part = "watcher"
        t = np.cross(UP, o)
        look = W.unit(o + t * 0.2 * math.sin(k)) if k % 5 else -o
        somebody(w, o * 800 - UP * 262, look, (JADE, RUBY, W.BLUE, GOLD)[k % 4], 1.55, (0.0, 0.8) if k % 4 == 1 else (0, 0), (RUBY, None, GOLD, JADE)[k % 4])


def fire(w):
    """The rabbit is hands."""
    c = -Z * 800 - UP * 120
    w.part = "fire"
    for k in range(17):
        g = 2.39996 * k
        r = 17 * math.sqrt(k + 0.4)
        b = c + X * math.cos(g) * r + Z * math.sin(g) * r
        h = 250 - 2.4 * r
        limb(w, [b, b + UP * h * 0.5 + X * 22 * math.sin(k * 2), b + UP * h], 24, GOLD if k % 3 else RUBY, 34, lambda t: 1.3 - 1.05 * t)
    w.part = "log"
    for k in range(5):
        g = math.pi * k / 5
        o = X * math.cos(g) + Z * math.sin(g)
        limb(w, [c - o * 130 - UP * 20, c + o * 130 - UP * 20], 20, W.BLUE, 44)
    ledge(w, c, -Z, 60, None, 1, (-1, 1))
    w.part = "hands"                                            # up on the little wall
    q = -Z * 760 + X * 330 + UP * 60
    for e in (-1, 1):
        limb(w, [q - UP * 170 + X * 50 * e, q + X * 24 * e], 32, JADE, 32)
        limb(w, [q + X * 22 * e, q + UP * 110 + X * 40 * e], 15, JADE, 28)
    ball(w, q + UP * 10, 56, UP, JADE, 26, 12)


def build(w):
    back(w)
    shadows(w)
    fire(w)
    bench(w)
    rock(w, lambda d: d @ at(0.86, 4.0) > 0.965, rows=30, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d @ FACE > -0.3 else JADE if d[1] > 0.0 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.98, -0.90)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "nose", "hat", "arm", "shadow", "hands", "fire", "log", "watcher", "bench", "ledge", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 40, UP * 70, UP, 124),
    "back": eye(FACE * 1010 + UP * 20, UP * 50, UP, 106),
    "rabbit": eye(-X * 180 + Z * 940 + UP * 40, at(0.06, 0.60) * 1000, UP, 92),
    "swan": eye(X * 180 + Z * 940 + UP * 40, at(0.06, 2.58) * 1000, UP, 92),
    "fire": eye(X * 740 + Z * 40 + UP * 160, X * 160 - Z * 860 - UP * 60, UP, 112),
}
PARTS = {"nucleus": "Rootball", "membrane": "Veins", "cytoplasm": ("Drop", "clumps"), "sky": "Hearth"}
FLORA = [
    {"species": "GlowThreads", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Earthstar", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Morel", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Space"), ("Firefly", "Charge"), ("Isopod", "Mass"), ("Harvestman", "Time"))]
HIVES = []
