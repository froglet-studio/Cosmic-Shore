"""What a fly can see, on a Sunday, on the kitchen table."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, seen, stare, turned

KEY = "fourthousandofhim"
SEED = 2683
NAME = "There Are Four Thousand of Him"
DESCRIPTION = "She was only going to have a look at the jam. She has four thousand eyes, and it is very useful, and it means that nothing can creep up on her. There was one man. Now there are four thousand men. They have all got the same jumper on. They all stopped breathing at the same moment, and four thousand arms have gone up, and there is a newspaper in every one of them. The core is him, in the ones in the middle. He has got his tongue out, a little bit, at the side. He thinks that he is being very quiet. She has got all the time in the world. That is another thing that they do not know. It takes him about a week to bring it down. She has another bit of jam. She washes her hands. Then she steps to one side, quite slowly, so as not to hurt his feelings, and four thousand men have broken four thousand plates."
ORIGIN = {
    "maker": "a kitchen, a pot of jam, and a Sunday paper",
    "today": "if you look at a thing four thousand ways then none of them is very frightening",
    "needs": "a wall of six-sided windows, every one with the same small angry man in it with his arm up, and the core for the big one in the middle",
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

SIZE = 0.205


def windows(w):
    """They have all got the same jumper on."""
    rows = int(2.3 / (SIZE * 1.5)) + 1
    for j in range(-rows, rows + 1):
        for i in range(-13, 14):
            cx, cy = SIZE * math.sqrt(3) * (i + 0.5 * (j % 2)), SIZE * 1.5 * j
            far = math.hypot(cx, cy)
            if not 0.63 < far < 2.15:
                continue
            place = lambda a, b, r=1030: seen(cx + a * SIZE, cy + b * SIZE, r)     # noqa: E731
            if place(0, 0)[0][2] > 720:
                continue
            w.part = "frame"
            for k in range(6):
                g0, g1 = math.pi / 6 + math.pi / 3 * k, math.pi / 6 + math.pi / 3 * (k + 1)
                if k in (0, 1, 2) or math.hypot(cx + SIZE * 1.7 * math.cos((g0 + g1) / 2), cy + SIZE * 1.7 * math.sin((g0 + g1) / 2)) < 0.63:
                    a, b = place(math.cos(g0), math.sin(g0))[0], place(math.cos(g1), math.sin(g1))[0]
                    m, d = (a + b) / 2, b - a
                    w.plate(m, place(0, 0)[4], W.unit(d), (15, 34, np.linalg.norm(d) * 0.86), W.BLUE)

            def bit(a, b, wide, long, team, way=0.0, lift=0.0):
                p, one, right, up, look = place(a, b)
                o = right * math.cos(way) + up * math.sin(way)
                w.plate(p + look * lift, look, W.unit(o), (wide * SIZE * one, 10, long * SIZE * one * np.linalg.norm(o)), team)

            w.part = "man"
            tall = 0.05 * math.sin(3 * cx + 2 * cy)
            for b, long in ((-0.02, 0.44), (0.13, 0.56), (0.28, 0.52), (0.42, 0.36)):
                bit(-0.05, b + tall, 0.135, long, GOLD)
            bit(-0.05, 0.53 + tall, 0.08, 0.40, RUBY)           # his hair, such as it is
            for e in (-1, 1):
                bit(-0.05 + 0.12 * e, 0.27 + tall, 0.13, 0.11, W.BLUE, lift=14)
                bit(-0.05 + 0.13 * e, 0.39 + tall, 0.05, 0.19, RUBY, -0.5 * e, 14)
            bit(-0.05, 0.08 + tall, 0.05, 0.22, RUBY, lift=14)
            w.part = "jumper"
            for k, (b, long) in enumerate(((-0.24, 0.72), (-0.40, 0.90), (-0.56, 0.84))):
                bit(-0.05, b + tall, 0.145, long, JADE if k % 2 == 0 else RUBY)
            w.part = "paper"                                    # there is a newspaper in every one
            bit(0.44, 0.00 + tall, 0.15, 0.36, JADE, 1.45)
            bit(0.42, 0.44 + tall, 0.17, 0.62, W.BLUE, 2.2, 6)


def him(w):
    """He thinks that he is being very quiet."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.30 * e, 0.12, ((18, RUBY, 32), (50, W.BLUE, 32), (72, JADE, 14)))
        limb(w, [W.unit(Z - X * 0.62 * e + UP * 0.44) * 492, W.unit(Z - X * 0.32 * e + UP * 0.36) * 500, W.unit(Z - X * 0.10 * e + UP * 0.24) * 498], 25, RUBY, 30)
    arc(w, Z, UP, [(-0.26, -0.36), (0.0, -0.33), (0.24, -0.37)], 26, 18, RUBY)
    p, d = spot(Z, -0.20, -0.45, 486)
    for i in range(2):                                          # he has got his tongue out, a little bit
        w.plate(p - UP * 26 * i, d, UP, (44 - 12 * i, 18, 25), JADE)
    w.part = "hair"
    for k in range(9):
        g = (k - 4) * 0.19
        d = W.unit(UP * 0.93 + Z * 0.36 - X * math.sin(g) * 1.2)
        limb(w, [d * 445, d * 520 + X * 14, d * 560 - X * 30], 14, RUBY, 28, lambda t: 1.2 - 0.8 * t)
    w.part = "arm"                                              # it takes him about a week to bring it down
    limb(w, [-X * 430 - UP * 230 + Z * 160, -X * 640 - UP * 130 + Z * 180, -X * 660 + UP * 120 + Z * 190], 46, lambda k, n: JADE if k % 2 else RUBY, 38)
    ball(w, -X * 655 + UP * 180 + Z * 195, 56, UP, GOLD, 26, 11)
    a = W.unit(X * 0.42 + UP * 0.90)
    turned(w, -X * 680 + UP * 130 + Z * 200, a, [(40, 40), (420, 62)], lambda t, f: W.BLUE if int(f / math.tau * 10 + t * 3) % 3 else JADE, 38, 34, 10)


def jam(w):
    """She was only going to have a look."""
    w.part = "jam"
    c = X * 560 - UP * 500 + Z * 400
    turned(w, c, UP, [(0, 40), (8, 84), (120, 90), (142, 70), (160, 72)], lambda t, f: RUBY if 0.25 < t < 0.75 else JADE, 28, 28, 10)
    turned(w, c + UP * 176, UP, [(0, 82), (22, 82), (28, 20)], lambda t, f: GOLD, 24, 26, 10)
    for k, (x, y) in enumerate(((430, -560), (380, -500), (670, -430))):
        ball(w, X * x + UP * y + Z * 440, 24 - 4 * k, UP, RUBY, 14, 8, tall=0.6)


def build(w):
    him(w)
    jam(w)
    windows(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.3 else JADE if d[1] > 0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "hair", "arm", "jam", "man", "paper", "jumper", "frame")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Honeycomb", "cytoplasm": ("Kitchen", "even"), "sky": "Tissue"}
FLORA = [
    {"species": "Horsetail", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.55},
    {"species": "Flytrap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Horsefly", "element": "Mass", "count": 4},
    {"species": "Ant", "element": "Time", "count": 4},
    {"species": "Weaver", "element": "Charge", "count": 4},
    {"species": "Midge", "element": "Space", "count": 2},
    {"species": "Lacewing", "element": "Mass", "count": 3},
]
HIVES = []
