"""The bottom of a wall, on a bad afternoon."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, box, eye, floor, limb, loose, seen, stare, turned

KEY = "askthehorses"
SEED = 2851
NAME = "Whose Idea Was It to Send the Horses"
DESCRIPTION = "He had a great fall. Everybody knows that part. The king was told, and the king was very upset, and he said, send all the men. And they said, yes, sir. And he said, and send all the horses. Nobody liked to say anything. So here they all are. The men are not a lot of use, because they are soldiers. But they have at least got thumbs. The core is the egg. He is being very brave, and he has said several times that he can feel his toes, and he has not got toes. The horses have been given the glue. They are doing their best. One of them has got a piece stuck to his hoof, and he has put his other hoof on it to hold it still, and now they are both stuck. One is holding the book. He has it upside down. There is a piece over there that does not seem to go anywhere. It has a bit of sky on it. The egg says, honestly, it only hurts when he laughs, and nobody laughs, and he looks up at the wall, and he says, you do get a lovely view."
ORIGIN = {
    "maker": "a wall, an egg, and an order from the top",
    "today": "it is good of them to come, even the ones with hooves",
    "needs": "a high brick wall all the way round, a cracked egg in a bow tie with pieces of shell hanging in the air about him, and horses holding brushes, glue pots and a book",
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


def bricks(w):
    """You do get a lovely view."""
    w.part = "brick"
    rows = 30
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        if la > 0.88:
            continue
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 205)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if d @ Z > 0.78:
                continue
            w.plate(d * (WALL + 6 + 10 * math.sin(a * 5 + b * 3)), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.86, 24, math.tau * math.cos(la) * WALL / n * 0.92), W.BLUE if (a * 7 + b * 3) % 9 else RUBY)
    w.part = "top"                                              # this is where he sat
    n = 42
    for i in range(n):
        d = at(0.93, math.tau * i / n)
        w.plate(d * 1080, W.unit(d - UP * 0.3), W.unit(np.cross(UP, d)), (66, 40, math.tau * math.cos(0.93) * 1080 / n * 0.92), JADE)


def horse(w, c, f, team, mane, k=1.0, holds="brush"):
    """They are doing their best."""
    p, f, u, s = loose(c, UP, f)
    limb(w, [p(-120 * k, 0), p(0, -8 * k), p(110 * k, 4)], 66 * k, team, 38 * k)
    limb(w, [p(96 * k, 30 * k), p(150 * k, 120 * k), p(168 * k, 190 * k)], 42 * k, team, 32 * k, lambda t: 1.2 - 0.35 * t)
    limb(w, [p(150 * k, 214 * k), p(212 * k, 196 * k), p(272 * k, 158 * k)], 38 * k, team, 28 * k, lambda t: 1.15 - 0.35 * t)
    for e in (-1, 1):
        w.plate(p(150 * k, 266 * k, 22 * k * e), f, u, (22 * k, 15, 46 * k), team)
        w.plate(p(200 * k, 218 * k, 40 * k * e), s * e, f, (24 * k, 11, 26 * k), W.BLUE)
        w.plate(p(204 * k, 218 * k, 48 * k * e), s * e, f, (12 * k, 9, 13 * k), mane)
        for x in (-104, 84):
            if x > 0 and e == 1:
                continue
            limb(w, [p(x * k, -40 * k, 34 * k * e), p((x + 12) * k, -128 * k, 36 * k * e), p(x * k, -206 * k, 36 * k * e)], 19 * k, team, 28 * k)
            w.plate(p((x + 5) * k, -226 * k, 36 * k * e), u, f, (46 * k, 24, 52 * k), W.BLUE)
    for i in range(7):
        w.plate(p((112 + 6 * i) * k, (86 + 28 * i) * k), s, W.unit(u - f * 0.5), (34 * k, 13, 26 * k), mane)
    limb(w, [p(-176 * k, 20 * k), p(-222 * k, -20 * k), p(-230 * k, -110 * k)], 21 * k, mane, 26 * k)
    limb(w, [p(100 * k, -30 * k, 40 * k), p(178 * k, -20 * k, 46 * k), p(226 * k, 40 * k, 40 * k)], 19 * k, team, 28 * k)
    h = p(238 * k, 62 * k, 38 * k)
    if holds == "brush":
        limb(w, [h - u * 60 * k, h + u * 40 * k], 9 * k, W.BLUE, 25 * k)
        box(w, h + u * 66 * k, f, u, s, (56 * k, 44 * k, 26 * k), mane)
    elif holds == "book":                                       # he has it upside down
        for e in (-1, 1):
            for i in range(2):
                w.plate(h + s * (30 + 34 * i) * k * e + u * 34 * k, W.unit(-f + s * 0.35 * e), u, (33 * k, 12, 112 * k), W.BLUE if i == 0 else mane)
    else:
        for i in range(3):
            for j in range(2):
                w.plate(h + u * (34 * j + 10) * k + s * 34 * k * (i - 1), W.unit(-f + s * 0.25 * (i - 1)), u, (32 * k, 12, 32 * k), GOLD)


def everybody(w):
    """Send all the men. And send all the horses."""
    w.part = "horse"
    for x, y, r, f, team, mane, k, holds in ((-1.30, 0.06, 820, (-0.8, 0, -0.5), JADE, RUBY, 1.0, "brush"), (1.34, 0.12, 820, (0.8, 0, -0.5), RUBY, JADE, 1.0, "book"),
                                             (1.00, -0.72, 800, (0.9, 0, -0.2), JADE, GOLD, 0.72, "piece"), (-0.98, -0.76, 800, (-0.9, 0, -0.2), RUBY, GOLD, 0.72, "piece")):
        horse(w, seen(x, y, r, zoom=0.72)[0], np.array(f, float) * np.array([-1, 1, 1]) * -1.0, team, mane, k, holds)
    w.part = "man"                                              # but they have at least got thumbs
    for x, y, team in ((-0.62, 0.92, RUBY), (0.62, 0.94, JADE), (0.0, -0.98, RUBY)):
        c = seen(x, y, 830, zoom=0.72)[0]
        turned(w, c, UP, [(-70, 34), (40, 42), (60, 20)], lambda t, a, team=team: team if int(t * 5) % 3 else W.BLUE, 28, 26, 9)
        ball(w, c + UP * 92, 30, UP, GOLD, 18, 8)
        turned(w, c + UP * 110, UP, [(0, 34), (74, 38), (80, 8)], lambda t, a, team=team: JADE if team == RUBY else RUBY, 28, 24, 9)
        for e in (-1, 1):
            limb(w, [c + UP * 34 + X * 40 * e, c + UP * 60 + X * 90 * e, c + UP * 124 + X * 100 * e], 11, team, 23)


def shell(w):
    """There is a piece over there that does not seem to go anywhere."""
    w.part = "shell"
    for i, (x, y, r) in enumerate(((0.92, 0.62, 640), (-0.95, 0.60, 650), (0.84, -0.42, 640), (-0.88, -0.36, 640), (0.05, 0.93, 640), (1.36, 0.70, 760))):
        d = W.unit(seen(x, y, 900, zoom=0.72)[0])
        c = d * r
        n = W.unit(d + 0.5 * np.array([math.sin(i * 3), math.cos(i * 2), 0.8]))
        a, b = W.tangent_pair(n)
        for p in range(-2, 3):
            for q in range(-2, 3):
                if (p * p + q * q + (p * 3 + q * 5 + i) % 4) < 6:
                    w.plate(c + a * 31 * p + b * 31 * q - n * 2.6 * (p * p + q * q), W.unit(n + (a * p + b * q) * 0.10), b, (30, 13, 30), GOLD if i != 5 else JADE)


def egg(w):
    """He can feel his toes, and he has not got toes."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.31 * e, 0.12, ((20, RUBY, 34), (54, W.BLUE, 32), (76, JADE, 14)))
        arc(w, Z, UP, [(0.13 * e, 0.50), (0.31 * e, 0.47), (0.49 * e, 0.36)], 24, 20, RUBY)
    arc(w, Z, UP, [(-0.22, -0.24), (-0.08, -0.29), (0.08, -0.24), (0.24, -0.29)], 22, 18, RUBY)
    w.part = "crack"
    for pts in (((0.0, 1.10), (0.10, 0.92), (-0.04, 0.78), (0.10, 0.62)), ((0.95, 0.65), (0.72, 0.55), (0.76, 0.36), (0.58, 0.26)), ((-1.0, 0.40), (-0.78, 0.36), (-0.74, 0.12), (-0.58, 0.02)), ((-0.7, 0.95), (-0.52, 0.78), (-0.58, 0.60))):
        arc(w, Z, UP, list(pts), 14, 16, JADE, lift=476)
    w.part = "tie"
    c, d = spot(Z, 0, -0.62, 500)
    b = W.unit(UP - d * (UP @ d))
    for e in (-1, 1):
        for i in range(3):
            w.plate(c + X * (34 + 33 * i) * e, d, X, (44 + 24 * i, 20, 31), RUBY if i != 1 else GOLD)
    ball(w, c + d * 6, 25, UP, JADE, 17, 9)


def build(w):
    egg(w)
    shell(w)
    everybody(w)
    bricks(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.4 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "crack", "tie", "shell", "horse", "man", "top", "brick")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Castlekeep", "cytoplasm": ("Farriery", "clumps"), "sky": "Downabitleftabit"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Barley", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Zebra", "element": "Mass", "count": 4},
    {"species": "Siskin", "element": "Time", "count": 4},
    {"species": "Hare", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
    {"species": "Butterfly", "element": "Mass", "count": 3},
]
HIVES = []
