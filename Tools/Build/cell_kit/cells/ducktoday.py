"""A cave with a drawing of a duck on the wall, or it was the last time anybody looked."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, seen

KEY = "ducktoday"
SEED = 2357
NAME = "It Was a Duck a Minute Ago"
DESCRIPTION = "It is a duck. There is the bill, look, and it is looking out to that side. Somebody drew it a long time ago with a burnt stick, and everybody in the family has always known it as the duck. Then a cousin came to stay. The cousin said, what a nice rabbit. They were polite about it. They said, where? And the cousin said that those were the ears. Nobody spoke for a bit. It was a rabbit. It was looking the other way. They could not get it to go back. Grandfather found that if you thought very hard about ponds then it was a duck again, and he called them all in, and when they came it was a rabbit. It has never been seen changing. It has not moved in nine hundred years. The core is the eye. It is the same eye either way, and it does know, and it is not going to say."
ORIGIN = {
    "maker": "a burnt stick, and a cousin",
    "today": "one drawing can be two things, but not at the same time",
    "needs": "one great head on the wall with the core for its eye, which is a duck looking one way and a rabbit looking the other",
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

ZOOM = 0.58                                                     # so that all of it shows from the way in


def here(x, y, radius=1040.0):
    return seen(x, y, radius, zoom=ZOOM)



def reach(x, y, a, b, wide, thin):
    """How far inside a long pointed shape this is."""
    a, b, p = np.array(a), np.array(b), np.array([x, y])
    t = min(1.0, max(0.0, (p - a) @ (b - a) / ((b - a) @ (b - a))))
    return wide + (thin - wide) * t - np.linalg.norm(p - a - (b - a) * t)


def animal(x, y):
    """It is a duck. Those are the ears."""
    head = 0.95 * (1 - math.hypot((x - 0.42) / 1.14, (y - 0.02) / 0.98))
    upper = reach(x, y, (-0.30, 0.34), (-1.95, 0.98), 0.44, 0.17)
    lower = reach(x, y, (-0.30, -0.12), (-2.12, 0.10), 0.40, 0.16)
    neck = max(reach(x, y, (0.75, -0.5), (0.95, -1.1), 0.62, 0.72), reach(x, y, (0.55, -1.75), (1.5, -1.65), 0.75, 0.70))
    mouth = max(reach(x, y, (1.62, 0.06), (1.34, -0.02), 0.09, 0.03), reach(x, y, (-0.62, 0.22), (-2.2, 0.55), 0.02, 0.16))
    return min(max(head, upper, lower, neck), 0.02 - mouth)


def drawing(w):
    """Somebody drew it with a burnt stick."""
    S = 0.082
    for j in range(-38, 39):
        for i in range(-46, 47):
            x, y = (i + 0.5 * (j % 2)) * S * 1.1, j * S
            r = math.hypot(x, y)
            if not 0.52 < r * ZOOM < 2.2:
                continue
            f = animal(x, y)
            p, one, right, up, look = here(x, y)
            if p @ Z > 0.78 * 1040:
                continue
            gx = animal(x + 0.02, y) - animal(x - 0.02, y)
            gy = animal(x, y + 0.02) - animal(x, y - 0.02)
            if 0 < f < 0.085:                                   # the line round it
                w.part = "line"
                o = W.unit(right * -gy + up * gx + right * 1e-6)
                w.plate(p, look, o, (0.060 * one, 0.05 * one, 0.092 * one), RUBY)
            elif f >= 0.085:                                    # and feathers, or fur
                w.part = "fur"
                g = math.atan2(y, x) + 0.3 * math.sin(5 * x)
                w.plate(p, look, W.unit(right * math.cos(g) + up * math.sin(g)), ((0.030 + 0.022 * math.sin(3 * x + 5 * y) ** 2) * one, 0.03 * one, 0.082 * one), GOLD)
            elif (i + 3 * j) % 11 == 0:                         # bare rock
                w.part = "rock"
                w.plate(p, look, W.unit(up), (0.05 * one, 0.02 * one, 0.05 * one), W.BLUE)


def the_eye(w):
    """It does know, and it is not going to say."""
    f = W.unit(Z)
    s = -X
    w.part = "eye"
    for r, team, wide in ((0.10, W.BLUE, 40), (0.24, W.BLUE, 50), (0.40, W.BLUE, 50), (0.60, RUBY, 30), (0.80, GOLD, 40), (1.05, RUBY, 30)):
        many = max(6, int(math.tau * 474 * math.sin(r) / 50))
        for i in range(many):
            g = math.tau * i / many
            d = W.unit(f * math.cos(r) + (s * math.cos(g) + UP * math.sin(g)) * math.sin(r))
            w.plate(d * 474, d, W.unit(np.cross(f, d)), (wide, 15, math.tau * 474 * math.sin(r) / many * 0.95), team)
    d = W.unit(f + s * 0.34 + UP * 0.36)
    ball(w, d * 480, 40, d, GOLD, 24, 11)                       # a light in it


def build(w):
    the_eye(w)
    drawing(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "line", "fur", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Masks", "membrane": "Onetoomanyinthelegs", "cytoplasm": ("Studio", "layers"), "sky": "Holdeverything"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Marram", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Cattail", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Hare", "element": "Mass", "count": 4},
    {"species": "Swan", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Kingfisher", "element": "Space", "count": 4},
    {"species": "Fennec", "element": "Mass", "count": 2},
]
HIVES = []
