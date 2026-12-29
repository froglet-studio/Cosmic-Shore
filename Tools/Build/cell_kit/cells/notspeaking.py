"""A cave with two people in it, nose to nose, or else with something in the middle that you could put flowers in."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor, seen

KEY = "notspeaking"
SEED = 2371
NAME = "They Are Not Speaking, or It Is a Vase"
DESCRIPTION = "It has been a long afternoon. They are standing very close together, and neither of them is going to be the first to look away. She has said what she had to say. He has said that he heard her the first time. It is so quiet that you can hear the vase. There is a vase. It is a handsome one, with a good wide foot, and it has been in the family since the beginning. It might be what they are having the words about. When you look at the vase then you cannot find the people at all. There is only some dark on either side of it. When you look at the people then there is no vase, and there is only the gap between them, which is exactly the shape of everything that they are not saying. The core is right in the middle of it. It is hoping that somebody will bring some flowers."
ORIGIN = {
    "maker": "two people and what is between them",
    "today": "the space between two things has a shape as well",
    "needs": "two huge faces on the wall that look at one another across the core, and a vase made of the gap between them",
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


EDGE = ((1.7, 1.22), (1.085, 1.202), (0.992, 1.177), (0.905, 0.979), (0.806, 0.867), (0.62, 0.805), (0.446, 0.818), (0.341, 0.867), (0.273, 0.892), (0.124, 0.718),
        (0.0, 0.582), (-0.043, 0.57), (-0.081, 0.619), (-0.105, 0.768), (-0.161, 0.78), (-0.211, 0.694), (-0.26, 0.706), (-0.291, 0.799), (-0.329, 0.718), (-0.384, 0.731), (-0.434, 0.83), (-0.521, 0.756), (-0.62, 0.768), (-0.694, 0.892), (-0.744, 1.14), (-0.899, 1.214), (-1.085, 1.239), (-1.7, 1.24))


def gap(y):
    """Exactly the shape of everything that they are not saying."""
    ys = [a for a, _ in reversed(EDGE)]
    return float(np.interp(y, ys, [b for _, b in reversed(EDGE)]))


def faces(w):
    S = 0.050
    for j in range(-34, 35):
        y = j * S
        h = gap(y)
        # the vase
        n = max(2, int(round(2 * h / 0.080)))
        for i in range(n):
            x = -h + 2 * h * (i + 0.5) / n
            if math.hypot(x, y) < 0.53:
                continue
            p, one, right, up, look = seen(x, y, 985)
            w.part = "vase"
            band = j in (-13, -12, 12, 13)
            w.plate(p, look, W.unit(right), (S * 0.90 * one, 0.036 * one, 2 * h / n * 0.96 * one), RUBY if band else GOLD)
        for e in (-1, 1):                                       # and whoever is on either side of it
            back = 1.62 * math.sqrt(max(0.0, 1 - ((y - 0.15) / 1.05) ** 2)) if y > -0.55 else 1.42
            x = h + 0.022
            while x < back:
                wide = 0.075 if x < h + 0.35 else 0.10
                hair = y > 0.56 + 0.25 * (x - 0.95) or x > 1.32 + 0.06 * math.sin(6 * y)
                p, one, right, up, look = seen(e * (x + wide / 2), y, 1060)
                x += wide
                if p @ Z > 0.80 * 1060:
                    continue
                w.part = "hair" if hair else "face"
                if not hair and math.hypot(x - 1.09, (y - 0.19) * 1.7) < 0.13:
                    continue
                lean = 0.5 * e if hair else 0.0
                w.plate(p, look, W.unit(right + up * lean), (S * (0.62 if hair else 0.88) * one, 0.04 * one, wide * 0.95 * one), W.BLUE if hair else JADE)
    w.part = "eye"
    for e in (-1, 1):
        for x, y, long, tall, team in ((1.03, 0.19, 0.085, 0.09, RUBY), (1.05, 0.36, 0.24, 0.05, RUBY), (1.44, 0.03, 0.08, 0.20, RUBY), (0.87, -0.272, 0.13, 0.024, RUBY)):
            p, one, right, up, look = seen(e * x, y, 1010)
            w.plate(p, look, W.unit(right), (tall * one, 0.04 * one, long * one), team)


def middle(w):
    """It is hoping that somebody will bring some flowers."""
    w.part = "belt"
    for la, team in ((-0.75, RUBY), (-0.55, JADE), (0.55, JADE), (0.75, RUBY)):
        many = int(math.tau * 474 * math.cos(la) / 60)
        for i in range(many):
            d = at(la, math.tau * i / many)
            w.plate(d * 474, d, np.cross(UP, d), (44, 15, math.tau * 474 * math.cos(la) / many * 0.95), team)
    for i in range(22):                                         # a pattern of waves, as you would have on a vase
        g = math.tau * i / 22
        for a, b in (((-0.28, 0), (0.0, 0.5)), ((0.0, 0.5), (0.28, 0)), ((0.12, 0.72), (-0.16, 0.98))):
            p, q = (at(la, g + k * math.tau / 22) * 474 for la, k in (a, b))
            w.plate((p + q) / 2, W.unit(p + q), W.unit(q - p), (17, 14, np.linalg.norm(q - p) * 0.9), RUBY)


def build(w):
    middle(w)
    faces(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d @ Z > -0.4 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "belt", "eye", "vase", "face", "hair")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Stalactites", "cytoplasm": ("Sunworship", "clumps"), "sky": "Parting"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Wisteria", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Weaver", "element": "Charge", "count": 4},
    {"species": "Flittermouse", "element": "Space", "count": 4},
    {"species": "Bee", "element": "Mass", "count": 3},
]
HIVES = []
