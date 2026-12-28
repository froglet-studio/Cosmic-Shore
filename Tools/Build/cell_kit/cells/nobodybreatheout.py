"""The inside of a tin of sardines, which is very full and quite polite."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, eye, floor, limb, picture, seen, stare

KEY = "nobodybreatheout"
SEED = 2621
NAME = "Whose Elbow Is That"
DESCRIPTION = "There were nine places. They were very good about it. The big ones went in first, and then the others went in the other way round, so that everybody has got somebody's tail to look at. It is snug. Nobody has said anything about the smell. The one by the wall got in last and he would like it known that he can only move his eyes. The core is an olive. It is that sort of tin. It was put in for a treat, and it does not know anybody, and it has got the best place and it feels bad about that. It has said that it would be happy to stand. They all said no, no, you stay there. That was in March. Every so often somebody says, whose elbow is that, and nobody has one. Now there is a noise at the top. It is a sort of a creak. There is a bit of light coming, and it is rolling back, and everybody is trying to look as if they had only just sat down."
ORIGIN = {
    "maker": "a very small boat and a very good day",
    "today": "it is not so bad when it is everybody",
    "needs": "nine great fish lying head to tail across the wall with their eyes wide open, a lid rolled back on its key, and a slice of lemon, round an olive that feels bad about the room it takes",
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

ROW = 0.262


def fish(x, y):
    """Everybody has got somebody's tail to look at."""
    j = math.floor(y / ROW + 0.5)
    v = (y - j * ROW) / ROW
    way = 1 if j % 2 else -1
    u = x * way + 0.10 * math.sin(j * 2.3)                      # 1.2 is the nose
    if abs(x) > 1.62 or abs(j) > 5:
        return ("tin", JADE if abs(x) < 1.76 and abs(j) <= 6 else W.BLUE) if abs(x) < 1.95 else None
    high = 0.47 * min(1.0, max(0.0, (1.27 - u) / 0.42)) ** 0.55 * min(1.0, max(0.30, (u + 1.75) / 1.0)) if u > -1.15 else 0.10 + 1.05 * (-1.15 - u)
    if abs(v) > high or u < -1.52:
        return None
    if u < -1.15:
        return "tail", (JADE, RUBY)[j % 2]
    if 0.62 < u < 0.68 + 0.5 * v * v:
        return "gill", GOLD
    if u > 0.68:
        if v < -0.16 and u > 1.02:                              # it has nothing to say
            return "jaw", W.BLUE
        return "head", (JADE, RUBY)[j % 2]
    if v > 0.26:
        return "back", (JADE, RUBY)[j % 2]
    if v < -0.30:
        return "belly", GOLD, 0.0, (0.8, 0.8)
    return "scale", W.BLUE if int((u + 9) / 0.112 + 0.5 * math.floor((v + 2) / 0.18)) % 3 else (JADE, RUBY)[j % 2]


def eyes(w):
    """He can only move his eyes."""
    for j in range(-4, 5):
        way = 1 if j % 2 else -1
        x, y = (0.90 - 0.10 * math.sin(j * 2.3)) * way, j * ROW + 0.015
        p, one, right, up, look = seen(x, y, 985)
        w.part = "eye"
        w.ring(p, look, 0.080 * one, 0.036 * one, 20, 13, GOLD, fill=0.95)
        for i in range(-1, 2):
            w.plate(p + W.unit(up) * 0.034 * one * i, look, W.unit(right), (0.031 * one, 10, (0.10 if i == 0 else 0.075) * one), W.BLUE)
        q = W.unit(UP * 260 - p)                                # and they are all looking at the light
        q = q - look * (q @ look)
        w.plate(p + look * 20 + W.unit(q) * 0.022 * one, look, W.unit(right), (0.058 * one, 16, 0.058 * one), RUBY)


def lid(w):
    """It is a sort of a creak."""
    c = UP * 700 + Z * 330
    w.part = "lid"
    n, pts = 58, []
    for i in range(n + 1):
        t = i / n
        g = 6.6 * math.pi * t
        r = 26 + 104 * t
        pts.append(c + Z * r * math.cos(g) + UP * r * math.sin(g))
    for a, b in zip(pts, pts[1:]):
        d = W.unit(b - a)
        for k in range(-6, 7):
            w.plate((a + b) / 2 + X * 76 * k, np.cross(d, X), X, (np.linalg.norm(b - a) * 0.92, 9, 72), JADE if k % 2 else W.BLUE)
    w.part = "key"
    limb(w, [c - X * 510, c - X * 620], 15, GOLD, 30)
    w.ring(c - X * 690, Z, 62, 22, 22, 18, GOLD, fill=0.95)
    limb(w, [c + X * 510, c + X * 560], 15, GOLD, 30)


def olive(w):
    """It has said that it would be happy to stand."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.34 * e, 0.16, ((20, RUBY, 36), (56, W.BLUE, 32), (80, GOLD, 18)))
        arc(w, Z, UP, [(0.14 * e, 0.54), (0.32 * e, 0.49), (0.50 * e, 0.36)], 24, 18, RUBY)
    w.part = "stuffing"                                         # it is stuffed, and it was hoping not to talk about it
    for k, (r, many) in enumerate(((0.0, 1), (0.10, 7), (0.19, 13))):
        for i in range(many):
            g = math.tau * i / many
            p, d = spot(Z, r * math.cos(g), -0.38 + r * math.sin(g) * 0.8, 482 - 8 * k)
            w.plate(p, d, W.unit(np.cross(UP, d) * math.cos(g) + UP * math.sin(g)), (40, 22, 40), RUBY if k < 2 else GOLD)


def lemon(w):
    """It is that sort of tin."""
    w.part = "lemon"
    for c, n in ((X * 690 + UP * 330 + Z * 300, W.unit(-X * 0.4 + Z)), (-X * 640 - UP * 400 + Z * 330, W.unit(X * 0.5 + UP * 0.4 + Z))):
        a, b = W.tangent_pair(n)
        w.ring(c, n, 118, 20, 14, 26, GOLD, fill=0.95)
        for i in range(9):
            for r, wide in ((34, 15), (60, 31), (86, 46)):
                g = math.tau * (i + 0.5) / 9
                o = a * math.cos(g) + b * math.sin(g)
                w.plate(c + o * r, n, o, (wide, 10, 23), GOLD)


def build(w):
    olive(w)
    lemon(w)
    lid(w)
    eyes(w)
    picture(w, fish, 0.056, thick=0.045)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ Z > -0.2 else GOLD if d[1] > 0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "stuffing", "lemon", "eye", "key", "lid", "tin", "gill")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Shoal", "cytoplasm": ("Wonkywheel", "layers"), "sky": "Abyss"}
FLORA = [
    {"species": "Halimeda", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "TubeWorm", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Frogspawn", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Minnow", "element": "Mass", "count": 4},
    {"species": "Eel", "element": "Time", "count": 3},
    {"species": "Pike", "element": "Charge", "count": 4},
    {"species": "Krill", "element": "Space", "count": 4},
    {"species": "Crab", "element": "Mass", "count": 3},
]
HIVES = []
