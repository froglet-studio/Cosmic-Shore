"""The back window of a bus, on a wet night, from the inside, after somebody has had a finger to it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, loose, near_line, picture, seen

KEY = "smileontheglass"
SEED = 2417
NAME = "Somebody Drew a Smile on It"
DESCRIPTION = "It is number forty-four and it is all steamed up. There are nineteen people on it and they have all been breathing. You cannot see a thing. So somebody has put a finger on the window. You have to do it, you know, it is not a thing that you decide. First there were two eyes, and then a mouth, and it was a good mouth, a bit higher on one side. And the lights came in at it. The whole town is going by out there in the wet, all gold, and it can only come in where the smile is. Then she got off at the library. The next person moved up, and looked at it for four stops, and gave it a heart. Somebody has done a cat. It is all beginning to run at the edges now. The core is the nose. That is a real one. There is a man out there in the rain, and he would very much like the bus to stop."
ORIGIN = {
    "maker": "nineteen people breathing, and one finger",
    "today": "you see out through the marks that somebody else has left",
    "needs": "a wall of fine drops with a huge smiling face, a heart and a cat rubbed clear in it, and gold street light shining through the lines",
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

ZOOM = 0.66                                                     # so that all of it shows from the way in


def here(x, y, radius=1040.0):
    return seen(x, y, radius, zoom=ZOOM)


EYES = (((-0.80, 0.52), (-0.78, 0.98)), ((0.80, 0.58), (0.78, 1.02)))
MOUTH = tuple((1.25 * math.sin(t), -0.12 - 0.88 * math.cos(t) + 0.10 * math.sin(t)) for t in np.linspace(-1.15, 1.15, 13))
HEART = tuple((1.60 + 0.019 * 16 * math.sin(t) ** 3, 0.45 + 0.019 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.linspace(0, math.tau, 23))
CAT = (((-1.85, 0.25), (-1.88, 0.95), (-1.72, 0.76), (-1.50, 0.76), (-1.34, 0.95), (-1.32, 0.25), (-1.58, 0.08), (-1.85, 0.25)), ((-1.70, 0.55), (-1.69, 0.62)), ((-1.49, 0.55), (-1.50, 0.62)), ((-1.68, 0.32), (-1.59, 0.38), (-1.50, 0.32)))
FINGER = [(q, 0.105) for q in EYES] + [(MOUTH, 0.105), (HEART, 0.065)] + [(q, 0.050) for q in CAT]
RUN = ((-0.80, 0.50, 0.46), (0.80, 0.56, 0.62), (-0.80, -0.70, 0.62), (0.20, -0.98, 0.50), (1.00, -0.50, 0.80), (1.60, 0.15, 0.62), (-1.33, 0.22, 0.46), (-1.82, 0.20, 0.9))


def clear(x, y):
    """How far this is from anywhere that a finger has been, less the width of the finger."""
    return min(near_line(x, y, q) - r for q, r in FINGER)


def steam(x, y):
    """They have all been breathing."""
    for a, top, long in RUN:                                    # it is beginning to run
        if abs(x - a) < 0.045 and top - long < y < top:
            return None
    if clear(x, y) < 0.02:
        return None
    k = math.sin(41.3 * x + 17.9 * y) * math.sin(23.1 * y - 31.7 * x)
    s = 0.72 + 0.26 * abs(k)
    return "steam", JADE if math.sin(1.7 * x - 0.9) + math.sin(2.1 * y + x) > 1.15 else W.BLUE, 0.8 * k, (s, s)


def town(w):
    """The whole town is going by out there in the wet, all gold."""
    S = 0.066
    w.part = "light"
    for j in range(-34, 35):
        for i in range(-36, 37):
            x, y = i * S, j * S
            if math.hypot(x, y) * ZOOM < 0.53 or clear(x, y) > -0.004:
                continue
            p, one, right, up, look = here(x, y, 1078)
            if p @ Z < 0.8 * 1078:
                w.plate(p, look, W.unit(right), (S * 0.96 * one, 0.02 * one, S * 0.96 * one), RUBY if clear(x, y) > -0.0 else GOLD)
    w.part = "drip"
    for a, top, long in RUN:
        for k in range(int(long / 0.09)):
            p, one, right, up, look = here(a, top - 0.05 - 0.09 * k, 1060)
            w.plate(p, look, W.unit(up), (0.030 * one, 0.02 * one, 0.075 * one), GOLD)
        p, one, right, up, look = here(a, top - long, 1020)
        ball(w, p, 0.052 * one, W.unit(up), JADE, 24, 10, tall=1.35)


def nose(w):
    """He would very much like the bus to stop."""
    s = -X
    w.part = "nose"
    for r, team in ((0.0, RUBY), (0.15, RUBY), (0.29, RUBY), (0.43, RUBY), (0.57, GOLD), (0.71, GOLD)):
        many = max(1, int(math.tau * 474 * math.sin(r) / 58))
        for i in range(many):
            g = math.tau * i / many
            d = Z * math.cos(r) + (s * math.cos(g) + UP * math.sin(g)) * math.sin(r)
            w.plate(d * 474, d, W.unit(np.cross(Z, d) + s * 1e-6), (62, 16, math.tau * 474 * math.sin(r) / many * 0.94 if r else 60), team)
    for e in (-1, 1):                                           # squashed up against it
        d = W.unit(Z * 0.80 + s * e * 0.30 - UP * 0.50)
        w.ring(d * 480, d, 26, 8, 22, 18, W.BLUE, fill=0.95)


def seats(w):
    """Nineteen people, and they are all looking at their feet."""
    w.part = "seat"
    for k in range(6):
        d = at(-0.60 - 0.05 * (k % 2), -math.pi / 2 + 0.52 * (k - 2.5))
        c = d * 930
        _p, f, _u, s = loose(c, UP, -d)
        w.plate(c + UP * 46, f, UP, (96, 20, 118), RUBY if k % 2 else GOLD)
        w.plate(c - UP * 22 + f * 48, UP, f, (96, 18, 84), RUBY if k % 2 else GOLD)
        w.plate(c + UP * 116, f, s, (12, 24, 104), JADE)


def build(w):
    nose(w)
    seats(w)
    town(w)
    picture(w, steam, 0.066, zoom=ZOOM)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d @ Z > 0 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "nose", "seat", "light", "drip", "steam")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Youmissedthecorner", "cytoplasm": ("Fare", "clumps"), "sky": "Windowopen"}
FLORA = [
    {"species": "GhostBells", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.2},
    {"species": "Frogspawn", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "StarMoss", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Sundew", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Spore", "element": "Charge", "count": 4},
    {"species": "Midge", "element": "Space", "count": 2},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
