"""A cave full of rather thin rocks, and a very big game of hide and seek."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, eye, floor, limb, loose, turned

KEY = "readyornot"
SEED = 1907
NAME = "Ninety-Eight, Ninety-Nine"
DESCRIPTION = "You get to a hundred, and then you shout. The core is It. It has both hands over its eyes and it is doing it properly, with an elephant after every number. This takes a long time, because the elephant is playing. The elephant is behind a lamp post. The giraffe has found quite a good rock, for the bottom half. The crocodile is being a log, and has been told that there are no logs in caves, and says that this is what makes it clever. The bear is standing behind a curtain and his feet are showing. The ostrich thinks that it has won. There is somebody else as well. It has the same pattern as the wall. It has been here since a different game, a good while ago, and nobody ever came. It can hear the counting. It is ever so pleased."
ORIGIN = {
    "maker": "somebody counting, and not enough rocks",
    "today": "whoever is hidden best is the one who most wants finding",
    "needs": "thin pillars with big animals sticking out on both sides of them, and a face behind two hands",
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


def dirn(x, y):
    """A place on the core's face: x to the side and y up, in radians from the front."""
    s = np.cross(UP, FACE)
    return W.unit((FACE * math.cos(y) + UP * math.sin(y)) * math.cos(x) + s * math.sin(x))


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


def it(w):
    """Doing it properly."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "hand"
    for e in (-1, 1):
        base = dirn(0.36 * e, 0.0) * 505
        n = W.unit(dirn(0.30 * e, 0.10))
        up = W.unit(UP - s * 0.24 * e - n * float((UP - s * 0.24 * e) @ n))
        x = np.cross(up, n)
        for i in range(3):
            for j in range(2):
                w.plate(base + x * (56 * (i - 1)) + up * (54 * j - 60) + n * 14, n, up, (53, 34, 52), JADE)
        for i in range(4):
            for j in range(4):
                w.plate(base + x * (43 * (i - 1.5)) + up * (52 + 50 * j - 9 * abs(i - 1.5)) + n * (18 - 5 * j), n, up, (39, 34, 47), JADE)
        for j in range(3):
            w.plate(base - x * e * (100 + 24 * j) * -1 + up * (-50 + 34 * j) + n * 6, n, W.unit(up + x * 0.7 * e), (38, 32, 44), JADE)
        limb(w, [base - up * 96 + n * 6, dirn(0.72 * e, -0.44) * 560, dirn(1.10 * e, -0.72) * 480], 52, JADE, 46, lambda t: 0.9 + 0.4 * t)
    w.part = "mouth"
    for r, team, wide in ((30, RUBY, 58), (76, RUBY, 28)):
        d = dirn(0, -0.40)
        w.ring(d * 482, d, r, wide, 20, max(6, int(r / 6)), team if r > 50 else W.BLUE, fill=0.93)
    w.part = "hair"
    for i in range(15):
        g = math.tau * i / 15
        o = X * math.cos(g) + Z * math.sin(g)
        limb(w, [UP * 440 + o * 90, UP * 540 + o * 160, UP * 560 + o * 250], 26, RUBY, 40, lambda t: 1.2 - 0.8 * t)


def pillar(w, c, tall, r, team=W.BLUE):
    w.part = "rocks"
    turned(w, c - UP * tall * 0.5, UP, [(0, r * 1.7), (tall * 0.12, r * 1.1), (tall * 0.5, r * 0.85), (tall * 0.9, r * 1.05), (tall, r * 0.5)], lambda t, q: team, course=54, pane=52, thick=13)


def giraffe(w):
    """For the bottom half."""
    c = at(-0.24, 0.42) * 900
    p, f, u, s = loose(c, UP, W.unit(Z * 0.75 - X * 0.65))
    pillar(w, p(120, -60), 300, 62)
    w.part = "giraffe"
    limb(w, [p(-130, 0), p(0, 16), p(90, 26)], 66, GOLD, 40, lambda t: 0.9 + 0.3 * math.sin(math.pi * t))
    limb(w, [p(78, 60), p(104, 190), p(118, 350), p(122, 452)], 36, lambda k, n: GOLD if k % 3 else RUBY, 36, lambda t: 1.25 - 0.5 * t)
    h = p(136, 486)
    ball(w, h, 42, UP, GOLD, 24, 10)
    limb(w, [h + f * 20 - UP * 8, h + f * 92 - UP * 26], 25, GOLD, 26)
    for e in (-1, 1):
        limb(w, [h + s * 16 * e + UP * 34, h + s * 20 * e + UP * 84], 7, RUBY, 24)
        ball(w, h + s * 20 * e + UP * 92, 11, UP, RUBY, 12, 7)
        limb(w, [h + s * 38 * e + UP * 14, h + s * 82 * e + UP * 26], 11, GOLD, 24)
        w.ring(h + W.unit(f * 0.8 + s * 0.62 * e) * 42 + UP * 10, W.unit(f * 0.8 + s * 0.62 * e), 9, 12, 8, 6, RUBY, fill=0.93)
        for x in (-118, 66):
            limb(w, [p(x, -40, 36 * e), p(x, -130, 38 * e), p(x, -214, 38 * e)], 17, GOLD, 32)


def elephant(w):
    """The elephant is behind a lamp post."""
    c = at(-0.14, 2.74) * 890
    p, f, u, s = loose(c, UP, W.unit(Z * 0.8 + X * 0.55))
    w.part = "elephant"
    ball(w, p(-60, 0), 138, UP, RUBY, 46, 15)
    h = p(66, 70)
    ball(w, h, 88, UP, RUBY, 36, 13)
    for e in (-1, 1):
        for r, team in ((42, RUBY), (88, RUBY), (124, GOLD)):
            m = W.unit(f + s * 0.35 * e)
            x = W.unit(np.cross(UP, m))
            many = max(6, int(math.tau * r / 44))
            for i in range(many):
                g = math.tau * i / many
                w.plate(h + s * 168 * e + UP * 10 + (x * math.cos(g) + UP * math.sin(g)) * r, m, x * math.cos(g) + UP * math.sin(g), (math.tau * r / many * 0.92, 14, 43), team)
        m = W.unit(f + s * 0.52 * e + UP * 0.22)
        w.ring(h + m * 90, m, 13, 15, 9, 8, GOLD, fill=0.93)
        for x in (-130, 20):
            limb(w, [p(x, -110, 62 * e), p(x, -210, 64 * e)], 38, RUBY, 36)
    limb(w, [h + f * 76 - UP * 14, h + f * 112 - UP * 100, h + f * 100 - UP * 190, h + f * 144 - UP * 230], 27, RUBY, 32, lambda t: 1.15 - 0.45 * t)
    w.part = "lamp"
    limb(w, [p(228, -230), p(228, 290)], 13, W.BLUE, 40)
    turned(w, p(228, 290), UP, [(0, 22), (62, 48), (76, 54), (104, 6)], lambda t, q: GOLD if t < 0.6 else W.BLUE, course=24, pane=28, thick=9)


def crocodile(w):
    """Being a log."""
    w.part = "crocodile"
    c = at(-0.74, 1.10) * 900
    p, f, u, s = loose(c, UP, W.unit(X * -0.95 + Z * 0.22))
    limb(w, [p(-290, 0, 40), p(-170, 0, 6), p(0, 6), p(110, 4)], 52, JADE, 36, lambda t: 0.22 + 0.95 * math.sin(math.pi * min(t * 0.62, 0.62)))
    for y, long in ((16, 190), (-14, 180)):
        for j in range(4):
            for e in (-1, 1):
                w.plate(p(124 + 48 * j, y, (24 - 3.5 * j) * e), u, f, (44 - 6 * j, 20, 45), JADE)
    for j in range(5):
        for e in (-1, 1):
            w.plate(p(130 + 36 * j, 1, (44 - 6 * j) * e), f, u, (9, 9, 15), W.BLUE)
    for e in (-1, 1):
        ball(w, p(112, 50, 28 * e), 19, UP, JADE, 15, 8)
        w.plate(p(126, 60, 34 * e), W.unit(f + UP * 0.5), UP, (9, 8, 16), RUBY)
        for x in (-110, 50):
            limb(w, [p(x, -18, 46 * e), p(x + 20, -46, 82 * e)], 16, JADE, 24)
    for j in range(9):
        w.plate(p(-210 + 34 * j, 26 + 32 * math.sin(math.pi * (j + 1) / 10)), s, UP, (24, 14, 34), GOLD)
    limb(w, [p(-60, 60), p(-54, 120), p(-20, 150)], 8, JADE, 26)                              # he has put a twig on
    w.plate(p(0, 158), u, f, (24, 7, 44), GOLD)


def bear(w):
    """His feet are showing."""
    c = at(0.02, 3.72) * 930
    o = W.unit(-c + Z * 260)
    s = W.unit(np.cross(UP, o))
    w.part = "curtain"
    limb(w, [c - s * 190 + UP * 214, c + s * 190 + UP * 214], 11, GOLD, 40)
    for i in range(9):
        for j in range(6):
            bulge = 54 * math.cos((i - 4) * 0.36) ** 2 * (1 - 0.08 * j)
            w.plate(c + s * 40 * (i - 4) + UP * (180 - 62 * j) + o * (bulge + (9 if i % 2 else 0)), W.unit(o + s * 0.24 * (1 if i % 2 else -1)), UP, (38, 15, 59), RUBY if i % 2 else JADE)
    w.part = "bear"
    for e in (-1, 1):
        ball(w, c + s * 50 * e - UP * 196 + o * 66, 40, UP, GOLD, 24, 10, tall=0.7)
        for j in (-1, 0, 1):
            w.plate(c + s * (50 * e + 19 * j) - UP * 196 + o * 108, o, UP, (13, 12, 17), RUBY)
        ball(w, c + s * 46 * e + UP * 250 - o * 6, 27, UP, GOLD, 19, 9)


def ostrich(w):
    """It thinks that it has won."""
    w.part = "ostrich"
    c = at(-0.10, 5.28) * 900
    p, f, u, s = loose(c, UP, W.unit(Z * 0.55 + X * 0.8))
    ball(w, p(-20, 40), 86, UP, JADE, 32, 12, tall=0.82)
    for i in range(9):
        g = -0.9 + 1.8 * i / 8
        limb(w, [p(-84, 60, 30 * g), p(-150, 100 + 30 * math.cos(g), 90 * g), p(-186, 70, 130 * g)], 14, GOLD, 30, lambda t: 1.2 - 0.6 * t)
    limb(w, [p(50, 40), p(120, 34), p(146, -60), p(148, -190)], 17, GOLD, 30)
    for e in (-1, 1):
        limb(w, [p(0, -30, 30 * e), p(24, -110, 32 * e), p(-6, -200, 32 * e)], 12, GOLD, 30)
        w.plate(p(16, -206, 32 * e), UP, f, (26, 12, 56), GOLD)
    turned(w, p(148, -222), UP, [(0, 74), (36, 24)], lambda t, q: W.BLUE, course=30, pane=32, thick=11)


def ears(w):
    """Not enough rocks."""
    for i in range(34):
        d = at(-0.95 + 1.75 * ((i * 0.618034) % 1), 0.5 + i * 2.39996)
        if d @ Z > 0.78 or any(d @ at(la, lo) > 0.92 for la, lo in ((-0.24, 0.42), (-0.14, 2.74), (-0.74, 1.10), (0.02, 3.72), (-0.10, 5.28), (0.46, 4.60), (0.1, 0.42))):
            continue
        c = d * 1000
        o = W.unit(-c + Z * 300)
        s = W.unit(np.cross(UP, o))
        u = np.cross(o, s)
        team = (JADE, RUBY, JADE)[i % 3]
        w.part = "stone"
        for j in range(3):
            for m in range(4 - j):
                w.plate(c + s * 46 * (m - (3 - j) / 2) + u * (36 * j - 60), W.unit(o + s * 0.18 * (m - (3 - j) / 2)), s, (34, 30, 43), W.BLUE)
        w.part = "ears"
        q = c + u * 62 - o * 26
        ball(w, q, 36, u, team, 21, 10)
        for e in (-1, 1):
            m = W.unit(o + s * 0.42 * e + u * 0.2)
            w.ring(q + m * 38, m, 9, 11, 9, 6, GOLD, fill=0.93)
            if i % 3 == 0:                                      # rabbits
                limb(w, [q + s * 14 * e + u * 32, q + s * 22 * e + u * 104], 11, team, 26)
            elif i % 3 == 1:                                    # cats
                w.plate(q + s * 23 * e + u * 40, o, W.unit(u + s * 0.4 * e), (25, 11, 36), team)
            else:                                               # mice
                w.ring(q + s * 32 * e + u * 34, o, 13, 24, 9, 7, team, fill=0.93)


def nobody(w):
    """There is somebody else as well."""
    w.part = "nobody"
    c = at(0.46, 4.60) * 1000
    p, f, u, s = loose(c, UP, W.unit(X))
    o = W.unit(-c)
    limb(w, [p(-120, -10), p(0, 26), p(110, 8)], 58, W.BLUE, 36, lambda t: 0.55 + 0.6 * math.sin(math.pi * t))
    ball(w, p(156, 20), 48, UP, W.BLUE, 26, 10)
    w.ring(p(166, 34) + o * 48, o, 17, 20, 12, 9, GOLD, fill=0.93)
    w.plate(p(166, 34) + o * 56, o, UP, (11, 10, 11), RUBY)
    P = [p(-130 - 60 * math.sin(a) * (1 - 0.09 * a), -70 + 62 * math.cos(a) * (1 - 0.09 * a)) for a in np.linspace(0, 7.5, 20)]
    limb(w, P, 13, W.BLUE, 26)
    for x in (-70, 66):
        limb(w, [p(x, -34) + o * 20, p(x + 14, -96) + o * 26], 13, W.BLUE, 26)


def build(w):
    it(w)
    giraffe(w)
    elephant(w)
    crocodile(w)
    bear(w)
    ostrich(w)
    nobody(w)
    ears(w)
    for k, (la, lo, tall, r) in enumerate(((-0.62, 2.02, 260, 44), (-0.50, 3.25, 380, 52), (-0.42, 4.50, 420, 48), (-0.56, 5.75, 300, 46), (0.52, 0.30, 300, 44), (0.56, 2.95, 280, 46), (0.72, 5.3, 300, 40), (0.70, 3.9, 260, 40))):
        pillar(w, at(la, lo) * 930, tall, r, (W.BLUE, JADE, GOLD, RUBY)[k % 4])
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.86, -0.90)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hand", "mouth", "hair", "giraffe", "elephant", "crocodile", "curtain", "bear", "ostrich", "nobody", "ears", "lamp", "stone", "rocks", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "giraffe": eye(at(0.0, 1.15) * 860, at(-0.05, 0.46) * 900, UP, 96),
    "elephant": eye(at(0.0, 1.98) * 860, at(-0.10, 2.70) * 890, UP, 92),
    "back": eye(X * 620 - Z * 100 + UP * 160, -Z * 900 - UP * 20, UP, 112),
}
PARTS = {"nucleus": "Masks", "membrane": "Watchers", "cytoplasm": ("Vespers", "even"), "sky": "Icecave"}
FLORA = [
    {"species": "Heliconia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "BirdOfParadise", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "TravellersPalm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Elephant", "element": "Mass", "count": 4},
    {"species": "Giraffe", "element": "Time", "count": 3},
    {"species": "Ostrich", "element": "Charge", "count": 4},
    {"species": "Draco", "element": "Space", "count": 2},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
