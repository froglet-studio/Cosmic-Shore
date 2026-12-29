"""The inside of the moon, with the man who works it, and a cow."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, box, eye, floor, limb, loose, stare, turned

KEY = "nightoff"
SEED = 1669
NAME = "The Cow Was an Accident"
DESCRIPTION = "The inside of the moon. The core is the man in it. It is steady work. He opens the shutter a bit more every night for two weeks, and then he shuts it a bit more every night for two weeks, and nobody has ever written in to say that it was well done. He has a stove, and a lantern, and a dog. He used to pull the sea in with the big rope, twice a day, and he still does. The cow was an accident. She said that she had only meant to go over. She came in by the window with one hoof up and an expression, and that was in the spring. She has settled in very well. She has got the chair. There were some people here once, on the roof, in big boots. They did not knock. He had put the kettle on."
ORIGIN = {
    "maker": "a shutter, a rope, and some company",
    "today": "something in a cell opens and shuts to a timetable, and tides in other places go by it",
    "needs": "a round room with craters bulging in, a crescent shutter, a rope to the sea, and a cow in an armchair",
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


def man(w):
    """It is steady work."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.31 * e, 0.12, [(22, RUBY, 36), (58, W.BLUE, 34), (92, JADE, 28)])
        arc(w, FACE, UP, [(e * 0.10, 0.44), (e * 0.32, 0.50), (e * 0.52, 0.34)], 50, 36, W.BLUE, lift=508)
    w.part = "nose"
    limb(w, [FACE * 470 - UP * 40, FACE * 580 - UP * 90], 52, GOLD, 30)
    ball(w, FACE * 590 - UP * 92, 56, UP, GOLD, 28, 14)
    w.part = "moustache"
    for e in (-1, 1):
        a = FACE * 508 - UP * 170
        limb(w, [a + side * 20 * e, a + side * 130 * e - UP * 20 - FACE * 10, a + side * 250 * e + UP * 40 - FACE * 80], 44, W.BLUE, 32, lambda t: 1.15 - 0.7 * t)
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.16, -0.50), (0, -0.54), (0.16, -0.50)], 26, 30, RUBY, lift=506)
    w.part = "cap"                                              # a nightcap, in two colours
    turned(w, UP * 330, UP, [(0, 400), (64, 400), (150, 330), (260, 210), (330, 130)], lambda t, a: W.BLUE if t < 0.2 else RUBY if int(t * 9) % 2 else JADE, course=42, pane=54, thick=18)
    limb(w, [UP * 640, UP * 740 - side * 60, UP * 740 - side * 200, UP * 600 - side * 340, UP * 440 - side * 420], 96, lambda k, n: RUBY if k % 2 else JADE, 44, lambda t: 1.15 - 0.85 * t)
    ball(w, UP * 390 - side * 440, 50, UP, GOLD, 26, 13)


def cow(w):
    """She has got the chair."""
    d = at(0, 2.32)
    c = d * 850 - UP * 60
    look = W.unit(-d + Z * 1.0)
    p, f, u, s = loose(c, UP, look)
    w.part = "cow"
    ball(w, c, 92, UP, lambda o: RUBY if math.sin(o[0] * 5 + 1) + math.sin(o[1] * 6) + math.sin(o[2] * 5) > 0.8 else W.BLUE, 32, 14)
    limb(w, [p(50, -24), p(134, -40)], 58, RUBY, 28)
    for e in (-1, 1):
        w.plate(p(146, -30, 24 * e), f, u, (15, 14, 20), GOLD)
        m = W.unit(f * 0.7 + s * 0.55 * e + u * 0.45)
        w.plate(c + m * 112, m, UP, (24, 14, 34), GOLD)
        limb(w, [p(0, 54, 78 * e), p(0, 60, 160 * e)], 26, RUBY, 26, lambda t: 1.2 - 0.6 * t)
        limb(w, [p(10, 88, 42 * e), p(16, 140, 70 * e), p(20, 178, 54 * e)], 13, GOLD, 24, lambda t: 1.2 - 0.6 * t)
    ball(w, p(-30, -200), 122, UP, lambda o: RUBY if math.sin(o[0] * 5) + math.sin(o[1] * 5 + 2) + math.sin(o[2] * 6) > 0.7 else W.BLUE, 38, 14)
    for e in (-1, 1):
        limb(w, [p(60, -150, 80 * e), p(150, -170 + 40 * e, 90 * e), p(210, -130 + 60 * e, 70 * e)], 27, W.BLUE, 28)
        limb(w, [p(60, -290, 60 * e), p(200, -290, 80 * e), p(230, -230, 80 * e)], 30, W.BLUE, 30)
    w.part = "chair"
    box(w, p(-190, -160), f, u, s, (70, 440, 330), JADE)
    for e in (-1, 1):
        box(w, p(-20, -250, 176 * e), f, u, s, (270, 80, 60), JADE)
    ledge(w, c, d, 350, None, 2, (-1, 2))


def dog(w):
    """And a dog."""
    d = at(0, 0.80)
    c = d * 850 - UP * 190
    p, f, u, s = loose(c, UP, W.unit(-d + Z * 0.9))
    b = Big(w, c, 1.9)
    w.part = "dog"
    limb(b, [p(-50, 0), p(0, 4), p(44, 14)], 26, GOLD, 14)
    ball(b, p(66, 48), 27, u, GOLD, 14, 10)
    limb(b, [p(86, 42), p(110, 38)], 12, GOLD, 12)
    ball(b, p(114, 42), 8, u, RUBY, 9, 7)
    for e in (-1, 1):
        limb(b, [p(62, 66, 18 * e), p(58, 50, 34 * e), p(62, 26, 38 * e)], 8, RUBY, 12)
        b.plate(p(88, 58, 11 * e), f, u, (6, 8, 9), RUBY)
        for x in (-38, 34):
            limb(b, [p(x, -20, 15 * e), p(x, -62, 16 * e)], 8, GOLD, 13)
    limb(b, [p(-70, 10), p(-92, 40), p(-90, 66)], 7, GOLD, 13)
    ledge(w, c, d, 138, None, 2, (-1, 1))
    w.part = "lantern"
    q = d * 900 + UP * 230
    limb(w, [q + UP * 120, q + UP * 330], 9, W.BLUE, 34)
    turned(w, q - UP * 90, UP, [(0, 40), (20, 70), (180, 70), (210, 24)], lambda t, a: GOLD if 0.25 < t < 0.75 else JADE, course=30, pane=34, thick=12)


def moon(w):
    """Craters bulge in, from this side."""
    C = [(at(la, lo), r) for lo, la, r in ((3.35, 0.10, 0.30), (4.05, -0.34, 0.24), (5.05, 0.06, 0.34), (5.75, -0.30, 0.22), (0.10, 0.20, 0.24), (4.40, 0.52, 0.24), (3.10, -0.60, 0.22), (1.57, -0.74, 0.26), (0.30, -0.66, 0.22), (2.9, 0.66, 0.20), (5.9, 0.66, 0.20))]
    w.part = "crater"
    for k, (d, r) in enumerate(C):
        t = np.cross(UP, d)
        v = np.cross(d, t)
        team = (JADE, W.BLUE, RUBY, W.BLUE)[k % 4]
        for a, y in ((1.0, 1100), (0.80, 1052), (0.58, 1026), (0.32, 1016)):
            n = max(5, int(math.tau * r * a * 1060 / 64))
            for b in range(n):
                g = math.tau * b / n
                o = t * math.cos(g) + v * math.sin(g)
                q = W.unit(d + o * math.tan(r * a))
                w.plate(q * y, W.unit(q - o * (0.9 if a > 0.7 else 0.3)), o, (math.tau * r * a * 1060 / n * 0.9, 18, r * 200), team if a > 0.7 or a < 0.4 else W.BLUE)
    rock_like(w, C)


def rock_like(w, C):
    w.part = "wall"
    for a in range(30):
        la = -math.pi / 2 + math.pi * (a + 0.5) / 30
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 128)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if any(float(d @ c) > math.cos(r * 1.0) for c, r in C) or window(d):
                continue
            w.plate(d * (WALL + 12), d, np.cross(UP, d), (math.pi * WALL / 30 * 0.90, 22, math.tau * math.cos(la) * WALL / n * 0.92), W.BLUE)


def window(d):
    """A thin new moon of sky, over the front."""
    a = float(d @ W.unit(UP * 0.80 + Z * 0.60))
    b = float(d @ W.unit(UP * 0.93 + Z * 0.36))
    return a > 0.86 and b < 0.93


def shutter(w):
    """A bit more every night."""
    c = W.unit(UP * 0.93 + Z * 0.36)
    t, v = W.tangent_pair(c)
    w.part = "shutter"
    for a in range(5):
        r = 0.08 + 0.072 * a
        n = max(6, int(math.tau * r * 1060 / 78))
        for b in range(n):
            g = math.tau * b / n
            o = t * math.cos(g) + v * math.sin(g)
            q = W.unit(c + o * math.tan(r))
            w.plate(q * 1052, q, o, (math.tau * r * 1052 / n * 0.92, 20, 68), GOLD if a == 4 else W.BLUE)
    w.part = "rope"                                             # twice a day
    limb(w, [UP * 1090 - X * 420 + Z * 60, UP * 640 - X * 560 + Z * 260, UP * 40 - X * 640 + Z * 420, -UP * 540 - X * 560 + Z * 440, -UP * 860 - X * 420 + Z * 420], 24, GOLD, 36)


def build(w):
    man(w)
    cow(w)
    dog(w)
    shutter(w)
    moon(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > -0.3 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.80, -0.92)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "moustache", "mouth", "cap", "cow", "chair", "dog", "lantern", "rope", "shutter", "crater", "ledge", "wall")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 0, UP * 50, UP, 124),
    "man": eye(FACE * 1010 + UP * 20, UP * 60, UP, 106),
    "cow": eye(X * 220 + Z * 940 + UP * 0, at(-0.14, 2.34) * 850, UP, 92),
    "dog": eye(-X * 200 + Z * 940 + UP * 20, at(-0.06, 0.78) * 860, UP, 94),
    "craters": eye(X * 640 + Z * 40 + UP * 60, X * 260 - Z * 900 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "Armillary", "membrane": "Moons", "cytoplasm": ("Overhead", "clumps"), "sky": "Moonring"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Bison", "element": "Mass", "count": 4},
    {"species": "Lacewing", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Comet", "element": "Space", "count": 4},
    {"species": "Hare", "element": "Mass", "count": 3},
]
HIVES = []
