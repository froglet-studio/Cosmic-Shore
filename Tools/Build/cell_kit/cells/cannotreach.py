"""The home of the most frightening animal that there has ever been, on a Saturday morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, box, eye, floor, limb, loose, stare, turned

KEY = "cannotreach"
SEED = 2729
NAME = "He Would Like Some Help with the Bed"
DESCRIPTION = "Everybody runs away. They see the teeth. He is twelve metres long, and the ground shakes, and there are sixty of the teeth, and nobody has ever once stopped to ask him anything. The core is him. He has been trying to make the bed. He has got hold of the one corner, and it is a very good corner now, but to get to the other one he would have to let go of it. His arms are as long as that. He has never clapped. He has an itch, and it is on his nose, and he has had it since the spring. There is a light that he can not turn off. There is a jar up there. There is a hat that he put on once. He would only like somebody to come in, for ten minutes, and he would lie down, and he would shut his mouth. Somebody very small has stopped outside, just now, and has not run. She has got two hands. She is looking at the bed."
ORIGIN = {
    "maker": "sixty teeth, and nobody to talk to",
    "today": "the biggest person in the room may be the one who can not reach",
    "needs": "a dinosaur with a huge toothy jaw and two tiny arms holding a corner of a striped sheet, a bed, a jar on a shelf, a light with a string, and one little visitor in the doorway",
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


def cave(w):
    w.part = "rock"
    rows = 28
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 158)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if d @ Z > 0.76 or d @ DOOR > 0.965 and d[1] > -0.35:
                continue
            j = math.sin(a * 3.1 + b * 1.7)
            w.plate(d * (WALL + 6 + 16 * j), W.unit(d + np.cross(UP, d) * 0.18 * j), W.unit(np.cross(UP, d) + UP * 0.10 * j), (math.pi * WALL / rows * 0.88, 24, math.tau * math.cos(la) * WALL / n * 0.90), W.BLUE)


DOOR = W.unit(np.array([0.80, -0.10, -0.42]))


def rex(w):
    """There are sixty of the teeth."""
    w.part = "eye"
    for e in (-1, 1):
        stare(w, Z, UP, 0.42 * e, 0.36, ((20, RUBY, 36), (54, W.BLUE, 32), (76, GOLD, 16)))
        arc(w, Z, UP, [(0.20 * e, 0.68), (0.40 * e, 0.66), (0.62 * e, 0.52)], 28, 20, RUBY)
        p, d = spot(Z, 0.10 * e, -0.02, 560)
        w.plate(p, d, UP, (20, 16, 28), RUBY)
    w.part = "snout"                                            # it is on his nose
    c = Z * 330 - UP * 170
    for r in range(13):
        t = (r + 0.5) / 13
        for i in range(30):
            g = math.tau * (i + 0.5 * (r % 2)) / 30
            o = X * math.cos(g) * 1.24 + UP * math.sin(g) * 0.60
            q = c + o * 262 * math.cos(math.pi / 2 * t) ** 0.7 + Z * 292 * math.sin(math.pi / 2 * t)
            n = W.unit(X * math.cos(g) / 1.24 * math.cos(math.pi / 2 * t) + UP * math.sin(g) / 0.60 * math.cos(math.pi / 2 * t) + Z * math.sin(math.pi / 2 * t) * 0.9)
            if np.linalg.norm(q) < 462 or abs(g - 3 * math.pi / 2) < 1.38 and n @ UP < -0.12 and False:
                continue
            w.plate(q, n, W.unit(np.cross(n, UP) + X * 0.001), (39, 13, 54 * max(0.30, math.cos(math.pi / 2 * t) ** 0.7)), JADE if g < math.pi else (GOLD if n[1] < -0.45 else JADE))
    w.part = "tooth"
    for i in range(-9, 10):
        g = i / 9 * 1.24
        o = X * math.sin(g) * 325 + Z * (math.cos(g) * 292 + 40)
        q = c + o - UP * 52
        for k in range(2):
            w.plate(q + np.array([0, -14.0 - 25 * k, 0]) if i % 2 == 0 else q + np.array([0, 14.0 + 23 * k, 0]), W.unit(o), X * math.cos(g) - Z * math.sin(g), (24, 12, 34 - 18 * k), W.BLUE)
    w.part = "arm"                                              # his arms are as long as that
    for e in (-1, 1):
        a = np.array([-300.0 * e, -345.0, 250.0])
        limb(w, [a, a + np.array([-52.0 * e, -26, 44]), a + np.array([-18.0 * e, -44, 104])], 25, JADE, 26)
        for k in (-1, 1):
            limb(w, [a + np.array([-18.0 * e, -44, 106]), a + np.array([-18.0 * e + 17 * k, -58, 140])], 8, GOLD, 20, lambda t: 1.2 - 0.8 * t)
    w.part = "spine"
    for k in range(8):
        a = 1.25 + 0.27 * k
        d = UP * math.sin(a) + Z * math.cos(a)
        for i in range(3):
            w.plate(d * (462 + 29 * i), X, d, (62 - 19 * i, 20, 27), GOLD if k % 2 else RUBY)


def bed(w):
    """It is a very good corner now."""
    p, f, u, s = loose(np.array([-560.0, -520.0, 170.0]), UP, W.unit(np.array([-0.3, 0, 1.0])))
    w.part = "bed"
    box(w, p(-20, -70), f, UP, s, (520, 60, 330), GOLD)
    for x in (-270, 230):
        box(w, p(x, 10 if x < 0 else -30), f, UP, s, (34, 230 if x < 0 else 150, 350), GOLD)
    w.part = "sheet"
    for i in range(-6, 6):
        for j in range(-4, 5):
            lift = 150 * max(0, (i + 2) / 8) ** 2 * max(0, (j + 4) / 8) ** 2 + 9 * math.sin(i * 1.7 + j)
            w.plate(p(40 * i, -24 + lift, 37 * j), W.unit(UP - f * 0.10 * max(0, i)), f, (34.5, 10, 37.5), RUBY if j % 2 else W.BLUE)
    w.part = "pillow"
    ball(w, p(-190, 14), 78, UP, W.BLUE, 32, 10, tall=0.5)


def room_things(w):
    """There is a light that he can not turn off."""
    w.part = "lamp"
    c = np.array([-430.0, 590.0, 330.0])
    limb(w, [c + UP * 260 + X * 60, c + UP * 110], 6, JADE, 34)
    turned(w, c, UP, [(120, 24), (90, 62), (0, 128)], lambda t, a: RUBY if int(a / math.tau * 12) % 2 else GOLD, 32, 36, 10)
    ball(w, c + UP * 12, 40, UP, GOLD, 23, 10)
    limb(w, [c + X * 70 - UP * 6, c + X * 72 - UP * 150], 5, GOLD, 27)
    ball(w, c + X * 72 - UP * 166, 14, UP, JADE, 12, 7)
    w.part = "shelf"
    c = np.array([580.0, 390.0, 240.0])
    n = W.unit(-c + UP * 380)
    s = W.unit(np.cross(UP, n))
    box(w, c, s, UP, n, (330, 26, 120), GOLD)
    turned(w, c + UP * 14 + s * 80, UP, [(0, 44), (6, 54), (98, 54), (116, 40)], lambda t, a: JADE, 25, 25, 9)
    turned(w, c + UP * 132 + s * 80, UP, [(0, 48), (22, 48), (26, 10)], lambda t, a: RUBY, 24, 24, 9)
    turned(w, c + UP * 14 - s * 80, UP, [(0, 74), (6, 76), (8, 46), (76, 42), (80, 10)], lambda t, a: RUBY if t < 0.7 else GOLD, 26, 27, 9)
    w.part = "visitor"                                          # she has got two hands
    c = DOOR * 1010 - UP * 60
    look = -DOOR
    s = W.unit(np.cross(UP, look))
    turned(w, c - UP * 120, UP, [(0, 62), (110, 34)], lambda t, a: RUBY if int(t * 4) % 2 else GOLD, 28, 28, 9)
    ball(w, c + UP * 36, 46, UP, GOLD, 24, 10)
    for e in (-1, 1):
        w.plate(c + UP * 42 + look * 48 + s * 17 * e, look, UP, (15, 9, 18), W.BLUE if False else RUBY)
        limb(w, [c - UP * 26 + s * 38 * e, c - UP * 50 + s * 92 * e, c + UP * 14 + s * 124 * e], 13, GOLD, 24)
        ball(w, c + UP * 10 + s * 52 * e, 22, UP, JADE, 15, 8)


def build(w):
    rex(w)
    bed(w)
    room_things(w)
    cave(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ Z > -0.4 else GOLD if d[1] > 0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "tooth", "snout", "arm", "spine", "sheet", "bed", "pillow", "lamp", "shelf", "visitor")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Canopy", "cytoplasm": ("Coin", "clumps"), "sky": "Hecameoverfaint"}
FLORA = [
    {"species": "Cycad", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "TreeFern", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Horsetail", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Fiddlehead", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Pterosaur", "element": "Mass", "count": 3},
    {"species": "Triceratops", "element": "Time", "count": 4},
    {"species": "Ankylosaur", "element": "Charge", "count": 4},
    {"species": "Rhamphorhynchus", "element": "Space", "count": 3},
    {"species": "Dragonfly", "element": "Mass", "count": 3},
]
HIVES = []
