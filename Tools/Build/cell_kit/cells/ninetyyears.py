"""A limestone cave, and two people in it who have been trying to hold hands since the ice went."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, stare, turned

KEY = "ninetyyears"
SEED = 1283
NAME = "Another Ninety Years"
DESCRIPTION = "A limestone cave, very old and rather damp. He hangs from the ceiling, and she stands on the floor, and they have been reaching for one another since the ice went. It goes at about an inch in a century. There are ninety years left. The core is a drop of water. It is how they write. He lets it go, and she gets it a second later, and there is a very little more of her than there was. It has got rather a lot to carry this time, because he has been thinking. The couple by the wall met in the middle in the Bronze Age, and have been one post ever since, and nobody has heard them speak. These two think that will not happen to them."
ORIGIN = {
    "maker": "rain, a hill, and a great deal of patience",
    "today": "a cell sends small things across a gap, and waits to see what comes of them",
    "needs": "a roof and a floor that reach for one another, and one clear drop in between",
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


def drop(w):
    """It has got rather a lot to carry."""
    side = np.cross(UP, FACE)
    w.part = "tip"
    turned(w, UP * 250, UP, [(0, 392), (60, 330), (150, 212), (250, 110), (340, 46), (390, 12)], lambda t, f: JADE, course=48, pane=54, thick=18)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.30 * e, 0.10, [(24, RUBY, 38), (62, W.BLUE, 34), (96, GOLD, 28)])
        arc(w, FACE, UP, [(e * 0.14, 0.44), (e * 0.30, 0.47), (e * 0.48, 0.36)], 26, 26, RUBY, lift=500)
    w.part = "mouth"
    arc(w, FACE, UP, [(x, -0.36 + 0.9 * x * x) for x in np.linspace(-0.28, 0.28, 7)], 32, 28, RUBY, lift=498)
    w.part = "cheek"
    for e in (-1, 1):
        for r, wide in ((20, 36), (54, 30)):
            q, m = spot(FACE, 0.52 * e, -0.22, 482)
            many = max(5, int(math.tau * r / 32))
            for k in range(many):
                g = math.tau * k / many
                o = side * math.cos(g) + UP * math.sin(g)
                w.plate(q + o * r, m, o, (math.tau * r / many * 0.9, 18, wide), GOLD)
    w.part = "letter"                                           # it is how they write
    q = FACE * 560 - UP * 250 + side * 400
    n = W.unit(FACE + UP * 0.25 + side * 0.35)
    v = W.unit(UP - n * float(UP @ n))
    A = ("GGGGGGGGGGG", "GRGGGGGGGRG", "GGRGGGGGRGG", "GGGRGRGRGGG", "GGGGRRRGGGG", "GGGGGRGGGGG", "GGGGGGGGGGG")
    for y, row in enumerate(A):
        for x, ch in enumerate(row):
            w.plate(q + np.cross(v, n) * 27 * (5 - x) + v * 27 * (3 - y), n, v, (25, 14, 25), TEAM[ch])
    for e in (-1, 1):
        a = W.unit(side * e * 0.85 - UP * 0.42 + FACE * 0.25) * 490
        limb(w, [a, side * e * 560 - UP * 300 + FACE * 240, q - v * 60 + np.cross(v, n) * 90] if e > 0 else [a, side * e * 590 - UP * 250 + FACE * 200, side * e * 620 - UP * 60 + FACE * 330], 32, JADE, 36, lambda t: 1.1 - 0.3 * t)


def lover(w, up, team, other):
    """Another ninety years."""
    base = -up * 1150                                           # the root of it, and `up` is the way it grows
    side = np.cross(UP, FACE)
    w.part = "lover"
    turned(w, base, up, [(0, 40), (24, 330), (90, 300), (170, 226), (280, 176), (380, 122), (440, 70), (466, 20)], lambda t, f: other if 0.30 < t < 0.36 or 0.52 < t < 0.57 else team, course=42, pane=48, thick=18)
    w.part = "face"
    for e in (-1, 1):
        q = base + up * 300 + Z * 190 + side * e * 62
        for r, tm, wide in ((14, RUBY if team != RUBY else JADE, 26), (38, W.BLUE, 24)):
            many = max(5, int(math.tau * r / 24))
            for k in range(many):
                g = math.tau * k / many
                o = X * math.cos(g) + UP * math.sin(g)
                w.plate(q + Z * (16 if r < 20 else 8) + o * r, W.unit(Z - up * 0.2), o, (math.tau * r / many * 0.9, 14, wide), tm)
    for k in range(-3, 4):
        w.plate(base + Z * 236 + up * 212 + side * 24 * k + UP * 2.6 * k * k, W.unit(Z), X, (18, 16, 22), other)
    w.part = "reach"
    for e in (-1, 1):
        pts = [base + up * 190 + side * e * 200, base + up * 330 + side * e * 520, -up * 520 + side * e * 730 + Z * 60, -up * 250 + side * e * 760 + Z * 130, -up * 128 + side * e * 750 + Z * 150]
        limb(w, pts, 58, lambda k, n: other if k % 7 == 6 else team, 42, lambda t: 1.15 - 0.45 * t)
        h = -up * 92 + side * e * 748 + Z * 154
        ball(w, h - up * 20, 40, UP, team, 24, 13)
        for j in range(-1, 2):                                  # nearly
            limb(w, [h + side * 20 * j, h + up * 42 + side * 30 * j], 11, team, 22)


def cave(w):
    w.part = "post"
    for k in range(13):                                         # everybody else
        lo = math.pi / 2 + 0.95 + (math.tau - 1.9) * k / 12
        o = at(0, lo)
        r = 860 + 60 * math.sin(k * 2.2)
        top = math.sqrt(1140 ** 2 - r * r)
        met = k == 3
        gap = 0 if met else 190 + 130 * math.sin(k * 1.7)
        tone = (JADE, W.BLUE, GOLD, W.BLUE, RUBY)[k % 5] if not met else GOLD
        for e in (-1, 1):
            long = top - gap / 2 + e * (50 * math.cos(k) if not met else 0)
            turned(w, o * r + UP * e * top, -UP * e, [(0, 120), (long * 0.25, 74), (long * 0.7, 50), (long, 42 if met else 8)],
                   (lambda t, f: tone if e > 0 else RUBY) if met else (lambda t, f, tone=tone: tone if int(t * 9) % 3 else W.BLUE), course=52, pane=48, thick=15)
        if met:                                                 # nobody has heard them speak
            for e, tm in ((1, RUBY), (-1, GOLD)):
                for x in (-1, 1):
                    q = o * (r - 76) + UP * (150 * e) + np.cross(UP, o) * x * 24
                    w.plate(q, -o, UP, (22, 14, 9), tm)
                w.plate(o * (r - 74) + UP * (150 * e - 44), -o, UP, (40, 14, 9), tm)
    w.part = "straw"
    for k in range(40):
        d = at(1.35 - 0.75 * ((k * 0.7549) % 1), math.tau * k * 0.5698)
        if d[1] > 0.93:
            continue
        a = d * 1130
        limb(w, [a, a - UP * (90 + 150 * ((k * 0.377) % 1))], 20, JADE if k % 3 == 0 else W.BLUE, 40, lambda t: 1.0 - 0.5 * t)
    w.part = "pool"                                             # with a rim to each
    for k in range(9):
        lo = math.tau * (k + 0.4) / 9
        c = at(-0.92 + 0.07 * (k % 3), lo) * 1010
        n = W.unit(UP - c / 1010 * 0.35)
        R = 118 + 24 * (k % 2)
        w.ring(c, n, R, 30, 40, 22, GOLD if k % 3 else RUBY, fill=0.94)
        for r in (24, 72):
            many = max(5, int(math.tau * r / 46))
            u, v = W.tangent_pair(n)
            for j in range(many):
                g = math.tau * j / many
                o = u * math.cos(g) + v * math.sin(g)
                w.plate(c + o * r, n, o, (math.tau * r / many * 0.92, 9, 42), JADE)


def build(w):
    drop(w)
    lover(w, -UP, GOLD, JADE)
    lover(w, UP, RUBY, GOLD)
    cave(w)
    seen = lambda d: math.sin(4.1 * d[0] + 1.2) + math.sin(4.7 * d[2] - 2 * d[1]) > 1.35 and abs(d[1]) < 0.75
    rock(w, seen)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.38, -0.30)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "cheek", "letter", "tip", "face", "lover", "reach", "post", "pool", "straw", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + X * 30, UP * 10, UP, 122),
    "drop": eye(FACE * 980, UP * 40, UP, 90),
    "he": eye(Z * 960 - UP * 160 + X * 80, UP * 860 + Z * 60, UP, 88),
    "hands": eye(X * 330 + Z * 900 + UP * 40, X * 750 + Z * 150, UP, 80),
    "met": eye(-X * 330 - Z * 560 + UP * 330, at(0, math.pi / 2 + 0.95 + (math.tau - 1.9) * 3 / 12) * 860, UP, 104),
    "back": eye(-Z * 760 + X * 200 + UP * 120, UP * 0, UP, 118),
}
PARTS = {"nucleus": "Meander", "membrane": "Fangs", "cytoplasm": ("Highfive", "clumps"), "sky": "Skylights"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Olm", "Space"), ("Firefly", "Charge"), ("Isopod", "Mass"), ("Harvestman", "Time"))]
HIVES = []
