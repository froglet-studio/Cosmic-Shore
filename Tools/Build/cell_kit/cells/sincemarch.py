"""Four thousand dominoes, standing on end, on the inside of a cave."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, seen, stare, turned

KEY = "sincemarch"
SEED = 2789
NAME = "He Has Been at It Since March"
DESCRIPTION = "There are four thousand of them. He started in March. He has done it in his socks. He has not sneezed since Easter. The core is the man, and he has the last one in his hand, and he is about to put it down. They go round and round the whole cave in one long line, in and out, and there is a bridge, and there is a bit that he is rather proud of with stairs. There is somebody coming from the paper. All that has to happen now is nothing. The cat has not seen what the fuss is about. She has been very good, on the whole. She has watched him the whole time, from the ledge, with her front feet together. There is one just by her, at the very beginning, and it is so nicely balanced, and it is so exactly the size of a paw. She only wants to see if it moves. It moves. He has not turned round. He can hear something. It sounds like rain."
ORIGIN = {
    "maker": "a great deal of patience, and one cat",
    "today": "a thing can take a year to stand up and be at its best while it falls",
    "needs": "one line of dominoes winding round the wall from the floor to the roof, the top half gone over in a bright wave and the rest still standing, with a cat at one end and a man at the other",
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


def path():
    """In and out, round and round, in one long line."""
    out, g, la = [], 0.0, 1.16
    while la > -1.16:
        out.append((la + 0.030 * math.sin(6 * g), g))
        g += 52 / (1095 * math.cos(la))
        la -= 0.145 * 52 / (1095 * math.cos(la)) / math.tau
    return out


def dominoes(w):
    """It sounds like rain."""
    way = path()
    n = len(way)
    front = int(n * 0.56)
    for i, (la, g) in enumerate(way[:-1]):
        d = at(la, g)
        if d @ Z > 0.80:
            continue
        go = W.unit(at(*way[i + 1]) - d)
        side = np.cross(d, go)
        inn = -d
        lean = 1.36 if i < front - 26 else 0.0 if i >= front else 1.36 * (front - i) / 26
        tall = W.unit(inn * math.cos(lean) + go * math.sin(lean))
        face = W.unit(np.cross(side, tall))
        c = d * 1112 + tall * 48
        down = lean > 0.9
        w.part = "fallen" if down else "falling" if lean else "standing"
        band = int((math.degrees(g) + 1080 * (1.2 - la)) // 40) % 3
        team = (RUBY, GOLD, JADE)[band] if lean else W.BLUE
        w.plate(c, face, tall, (66, 13, 92), team)
        if lean and i % 2 == 0:                                 # you can see the spots now
            w.part = "spot"
            for k in (-1, 1):
                w.plate(c - face * 12 + tall * 23 * k + side * 13 * k, face, tall, (13, 7, 13), W.BLUE)


def cat(w):
    """She only wants to see if it moves."""
    c = W.unit(np.array([-0.50, 0.56, -0.05])) * 830
    look = W.unit(Z + X * 0.1)
    s = X
    w.part = "cat"
    ball(w, c - UP * 70, 96, UP, RUBY, 36, 12, tall=1.25)
    h = c + UP * 86 + look * 30
    ball(w, h, 74, UP, RUBY, 30, 11)
    for e in (-1, 1):
        for k in range(2):
            w.plate(h + UP * (72 + 22 * k) + s * 42 * e, look, UP, (44 - 22 * k, 16, 24), RUBY)
        w.ring(h + look * 74 + s * 28 * e + UP * 10, look, 17, 10, 12, 10, GOLD, fill=0.95)
        w.plate(h + look * 78 + s * 28 * e + UP * 10, look, UP, (8, 9, 22), JADE)
        for k in (-1, 0, 1):
            w.plate(h + look * 70 + s * 74 * e - UP * (16 + 11 * k), look, W.unit(s * e + UP * 0.2 * -k), (5, 6, 60), W.BLUE)
    w.plate(h + look * 78 - UP * 16, look, s, (12, 9, 16), GOLD)
    limb(w, [c + s * 36 + look * 60 - UP * 60, c + s * 110 + look * 90 - UP * 20, c + s * 182 + look * 96 + UP * 6], 21, RUBY, 28)
    ball(w, c + s * 200 + look * 96 + UP * 8, 28, UP, GOLD, 18, 9)
    limb(w, [c - UP * 150 - look * 30, c - UP * 190 - s * 120, c - UP * 120 - s * 210, c - UP * 30 - s * 190], 17, RUBY, 28)
    w.part = "ledge"
    for i in range(-3, 4):
        w.plate(c - UP * 200 + s * 74 * i, UP, look, (70, 26, 190), W.BLUE)


def man(w):
    """He has done it in his socks."""
    w.part = "face"
    for e in (-1, 1):
        c, d = spot(Z, 0.33 * e, 0.12, 478)
        stare(w, Z, UP, 0.33 * e, 0.12, ((16, RUBY, 34), (58, W.BLUE, 32), (80, RUBY, 14)))
        arc(w, Z, UP, [(0.14 * e, 0.50), (0.32 * e, 0.60), (0.52 * e, 0.52)], 24, 20, RUBY)
    p, d = spot(Z, 0, -0.32, 486)
    w.ring(p, d, 22, 18, 16, 10, RUBY, fill=0.95)
    w.part = "sweat"
    for x, y in ((0.70, 0.40), (-0.74, 0.22), (0.76, 0.02)):
        p, d = spot(Z, x, y, 490)
        for k in range(3):
            w.plate(p - UP * 17 * k, d, UP, (12 + 9 * k, 12, 16), JADE)
    w.part = "hand"
    c = np.array([300.0, -330.0, 520.0])
    limb(w, [np.array([430.0, -470.0, 330.0]), np.array([420.0, -450.0, 440.0]), c + X * 60 - UP * 50], 38, JADE, 30)
    for k in range(3):
        limb(w, [c + X * 50 + UP * (24 * k - 40), c + X * 6 + Z * 26 + UP * (22 * k - 30)], 13, GOLD, 24)
    w.plate(c - X * 8, W.unit(Z + X * 0.3), UP, (74, 18, 140), W.BLUE)
    for k in (-1, 1):
        for j in (-1, 1):
            w.plate(c - X * 8 + W.unit(Z + X * 0.3) * 14 + UP * 35 * k + X * 16 * j * k, W.unit(Z + X * 0.3), UP, (16, 8, 16), RUBY)


def build(w):
    man(w)
    cat(w)
    dominoes(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.3 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "sweat", "hand", "cat", "ledge", "falling", "fallen", "spot")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Basalt", "membrane": "Dominoes", "cytoplasm": ("Roost", "clumps"), "sky": "Lastoneforthebus"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Earthstar", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Earwig", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Mouse", "element": "Space", "count": 4},
    {"species": "Beetle", "element": "Mass", "count": 3},
]
HIVES = []
