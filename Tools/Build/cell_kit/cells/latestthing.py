"""The room where the emperor is trying on his new clothes, and everybody has said how nice they are."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, stare, turned

KEY = "latestthing"
SEED = 1831
NAME = "It Is the Very Latest Thing"
DESCRIPTION = "There are two tailors, and they came very well recommended. They have been here for three weeks. They have cut it, and pinned it, and sewed it, and one of them has just bitten off the thread. They say that it is lighter than air. They say that only clever people can see it. The core is the emperor. He has his arms out, and he is looking in all three of the mirrors. He thinks that it may be a little cool under the arms. The Lord Chamberlain is holding up the back of it, very carefully, with both hands. Everybody else is looking at the ceiling, and it is a very nice ceiling. The procession is at ten. There is a small boy by the door who was only sent in with the shoes. He has just put his hand up."
ORIGIN = {
    "maker": "a great deal of money, and nobody wanting to be first",
    "today": "a crowd can agree on a thing that not one of them has seen",
    "needs": "three tall mirrors, two tailors with a needle and nothing in it, a row of empty hangers, and one small hand up",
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


def emperor(w):
    """A little cool under the arms."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.32 * e, 0.16, ((22, JADE, 42), (60, W.BLUE, 30), (84, RUBY, 20)))
        limb(w, [dirn(0.18 * e, 0.42) * 500, dirn(0.36 * e, 0.55) * 508, dirn(0.54 * e, 0.44) * 498], 20, RUBY, 40)
        limb(w, [dirn(0.05 * e, -0.20) * 510, dirn(0.24 * e, -0.26) * 526, dirn(0.44 * e, -0.16) * 520, dirn(0.52 * e, 0.00) * 512], 26, RUBY, 36, lambda t: 1.15 - 0.6 * t)
        d = dirn(0.60 * e, -0.12)
        w.ring(d * 474, d, 34, 44, 16, 8, RUBY, fill=0.93)
    ball(w, dirn(0, -0.04) * 498, 50, UP, GOLD, 26, 13)
    arc(w, FACE, UP, [(-0.20, -0.36), (0, -0.44), (0.20, -0.36)], 28, 22, RUBY)
    w.part = "crown"
    turned(w, UP * 452, UP, [(0, 208), (70, 224)], lambda t, q: JADE, course=36, pane=52, thick=26)
    for i in range(9):
        g = math.tau * (i + 0.25) / 9
        o = X * math.cos(g) + Z * math.sin(g)
        w.plate(UP * 560 + o * 226, o, UP, (58, 22, 74), JADE)
        ball(w, UP * 616 + o * 228, 22, UP, RUBY, 18, 10)
    w.part = "arm"                                              # he has them out
    for e in (-1, 1):
        a = W.unit(X * e - UP * 0.35 + Z * 0.12)
        limb(w, [a * 450, X * e * 590 - UP * 130 + Z * 110, X * e * 740 - UP * 70 + Z * 170], 50, GOLD, 46, lambda t: 1.1 - 0.35 * t)
        for j in range(4):
            q = X * e * 768 - UP * 62 + Z * 178
            w.plate(q + UP * (30 - 20 * j) + X * e * 26, Z, W.unit(X * e + UP * (0.5 - 0.33 * j)), (17, 17, 58), GOLD)
    w.part = "tummy"                                            # and that is all that he has on
    m = dirn(0, -0.98)
    w.ring(m * 474, m, 20, 22, 14, 7, RUBY, fill=0.9)
    for a in range(4):
        n = 22
        for i in range(n):
            g = math.tau * (i + 0.5 * (a % 2)) / n
            d = W.unit(at(0, g) - UP * (2.0 + 0.95 * a))
            w.plate(d * 486, d, W.unit(UP - d * d[1]), (math.tau * 486 * math.sqrt(1 - d[1] ** 2) / n * 0.90, 26, 58), JADE if (i + 2 * a) % 5 == 0 else W.BLUE)      # spots


def mirror(w, lo, team, k):
    """All three of them."""
    d = at(0.06, lo)
    c = d * 930
    n = W.unit(-d + Z * (0.25 if d[2] > -0.6 else 0))
    s = np.cross(UP, n)
    w.part = "mirror"
    P = [c + s * 175 * math.copysign(abs(math.cos(g)) ** 0.5, math.cos(g)) + UP * 300 * math.copysign(abs(math.sin(g)) ** 0.6, math.sin(g)) for g in np.linspace(0, math.tau, 34)]
    limb(w, P, 24, team, 46)
    for x in range(-2, 3):
        for y in range(-4, 5):
            if abs(x) == 2 and abs(y) == 4:
                continue
            w.plate(c + s * 66 * x + UP * 60 * y - n * 6, n, UP, (62, 9, 56), W.BLUE)
    for e in (-1, 1):
        limb(w, [c + s * 150 * e - UP * 280, c + s * 205 * e - UP * 390 + n * 40], 18, team, 38)
    ball(w, c + UP * 340, 34, UP, team, 22, 11)
    w.part = "him"                                              # he is in there as well, from the back
    q = c + n * 22 - UP * 40
    for j, r in enumerate((52, 82, 96, 96, 82, 52)):
        m = 2 if r < 60 else 3
        for i in range(m):
            w.plate(q + UP * (34 * j - 84) + s * (2 * r / m) * (i - (m - 1) / 2), n, UP, (2 * r / m * 0.92, 10, 31), GOLD)
    for i in range(-2, 3):
        w.plate(q + UP * (128 + (12 if i % 2 == 0 else 0)) + s * 28 * i, n, UP, (24, 10, 36), JADE)


def tailors(w):
    """They came very well recommended."""
    for e, lo, coat, hair in ((1, 0.80, RUBY, JADE), (-1, 2.34, JADE, RUBY)):
        w.part = "tailor"
        c = at(-0.20, lo) * 800
        look = W.unit(-X * e * 0.8 + Z * 0.45)
        somebody(w, c, look, coat, 2.7, (0.95, 0.55), hair)
        p, f, u, s = loose(c, UP, look)
        limb(w, [p(150, 130, 130), p(200, 240, 60)], 7, GOLD, 32)                          # a needle, with nothing in it
        w.ring(p(206, 256, 52), s, 15, 8, 8, 7, GOLD, fill=0.9)
        P = [p(60 + 26 * math.cos(g) + 14 * k, 10 - 40 * k * 0.5, 84 * math.sin(g)) for k, g in enumerate(np.linspace(-0.6, 3.6, 9))]
        limb(w, P, 7, GOLD if e > 0 else W.BLUE, 30)            # the tape, which is real
        w.part = "dais"
        for i in range(-2, 3):
            for j in range(-2, 3):
                w.plate(p(70 * i, -258, 70 * j), UP, f, (65, 24, 65), W.BLUE)


def court(w):
    """Looking at the ceiling, and it is a very nice ceiling."""
    for k, (lo, la, coat, up) in enumerate(((3.42, -0.30, JADE, (0, 0)), (3.76, -0.34, GOLD, (0.4, 0)), (4.10, -0.30, RUBY, (0, 0.5)), (5.32, -0.30, JADE, (0.5, 0)), (5.66, -0.34, RUBY, (0, 0.3)), (6.00, -0.30, GOLD, (0, 0)))):
        w.part = "court"
        c = at(la, lo) * 880
        o = W.unit(-c + UP * c[1])
        p, f, u, s = loose(c, W.unit(UP - o * 0.22), o)
        somebody(w, c, o + UP * 0.6, coat, 2.05, up, (RUBY, JADE, GOLD)[k % 3])
        w.ring(c + UP * 88, UP, 62, 30, 15, 14, W.BLUE, fill=0.93)                       # ruffs are in
        w.part = "dais"
        for i in range(-1, 2):
            for j in range(-1, 2):
                w.plate(c - UP * 196 + f * 74 * i + s * 74 * j, UP, s, (69, 24, 69), W.BLUE)
    w.part = "court"                                            # with both hands, very carefully
    c = at(-0.52, 4.71) * 860
    somebody(w, c, Z, GOLD, 2.4, (0.5, 0.5), RUBY)


def boy(w):
    """Only sent in with the shoes."""
    w.part = "boy"
    c = at(-0.66, 1.30) * 890
    look = W.unit(-c * 0.4 + UP * 0.2 + Z * 260)
    somebody(w, c, look, JADE, 1.7, (1.25, 0.0), GOLD)
    p, f, u, s = loose(c, UP, look)
    for e in (-1, 1):
        for j in range(4):
            w.plate(p(70 + 20 * j, -128 + (12 if j == 3 else 0), 80 + 26 * e), UP, f, (22, 18 + (18 if j == 0 else 0), 19), RUBY)


def hangers(w):
    """They are on those, over there."""
    w.part = "hanger"
    P = [at(0.62, lo) * 900 for lo in np.linspace(3.35, 6.07, 22)]
    limb(w, P, 11, GOLD, 60)
    for k in range(9):
        lo = 3.50 + 2.42 * k / 8
        c = at(0.62, lo) * 900
        o = W.unit(-c + UP * c[1])
        s = np.cross(UP, o)
        s = W.unit(s + o * 0.5)
        team = (JADE, RUBY)[k % 2]
        limb(w, [c + UP * 8, c - UP * 40], 6, W.BLUE, 24)
        limb(w, [c - UP * 40, c + s * 78 - UP * 92, c - s * 78 - UP * 92, c - UP * 40], 7, team, 26)


def ceiling(w):
    """Somebody has to look at it."""
    w.part = "ceiling"
    for r, team, many in ((150, GOLD, 12), (300, JADE, 20), (440, RUBY, 28)):
        y = math.sqrt(1085 ** 2 - r ** 2)
        for i in range(many):
            g = math.tau * i / many
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(o * r + UP * y, W.unit(o * r + UP * y), o, (math.tau * r / many * 0.62, 20, 74), team)
    for i in range(8):
        g = math.tau * i / 8
        o = X * math.cos(g) + Z * math.sin(g)
        ball(w, o * 372 + UP * 990, 26, UP, GOLD, 20, 10)


def build(w):
    emperor(w)
    tailors(w)
    boy(w)
    for k, (lo, team) in enumerate(((0.28, GOLD), (2.86, GOLD), (4.71, RUBY))):
        mirror(w, lo, team, k)
    court(w)
    hangers(w)
    ceiling(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.42, -0.86)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "crown", "arm", "tummy", "tailor", "boy", "him", "mirror", "court", "hanger", "ceiling", "dais", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "tailor": eye(at(0.10, 1.35) * 800, at(-0.10, 0.70) * 840, UP, 92),
    "boy": eye(at(-0.20, 1.62) * 1080, at(-0.62, 1.30) * 880, UP, 84),
    "back": eye(X * 620 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "Sewingmachine", "membrane": "Wicker", "cytoplasm": ("Mailroom", "streams"), "sky": "Tissue"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "PeacockSpider", "element": "Time", "count": 4},
    {"species": "Peafowl", "element": "Charge", "count": 2},
    {"species": "Hobby", "element": "Space", "count": 4},
    {"species": "Butterfly", "element": "Mass", "count": 3},
]
HIVES = []
