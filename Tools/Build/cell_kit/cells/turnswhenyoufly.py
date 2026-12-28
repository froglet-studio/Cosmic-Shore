"""A cave with rings on the wall that stand quite still until you move."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor, seen, turned

KEY = "turnswhenyoufly"
SEED = 2393
NAME = "It Goes Round If You Come In"
DESCRIPTION = "It is not switched on. There is no switch. It was made by somebody who had some tiles left over, and he put them up in rings, and gave every tile a tilt, one way in this ring and the other way in the next. And he stepped back to see if they were straight. They turned. He stopped, and they stopped. He took a step forwards, and they turned the other way. He went and got his brother, and the brother stood in the door and said that they were not doing anything. He said, come here, then. He said, no, walk. They were in there until it got dark, two grown men, going backwards and forwards, and saying there it goes. Every tile is glued down. You can go in and out as fast as you like and they will all go round for you, and when you have gone they do not. The core goes round as well, but it always did."
ORIGIN = {
    "maker": "some tiles that were left over",
    "today": "some things only happen if you walk towards them",
    "needs": "rings of tilted tiles round the core, each ring leaning the other way from the last, that seem to turn as you fly at them",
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



def tiles(w):
    """One way in this ring and the other way in the next."""
    for n in range(9):
        r = 0.60 * 1.170 ** n
        many = 30
        size = math.tau * r / many * 0.72
        for i in range(many):
            g = math.tau * (i + 0.5 * (n % 2)) / many
            p, one, right, up, look = seen(r * math.cos(g), r * math.sin(g))
            if p @ Z > 0.78 * 1040:
                continue
            o = W.unit(right * math.cos(g) + up * math.sin(g))  # away from the middle
            t = np.cross(look, o)
            lean = 0.42 if n % 2 else -0.42
            a = o * math.cos(lean) + t * math.sin(lean)
            b = np.cross(look, a)
            k = size * one
            w.part = "tile"
            for e, side, team in ((1, a, GOLD), (-1, a, RUBY), (1, b, GOLD), (-1, b, RUBY)):     # light on two sides and dark on the other two
                along = b if side is a else a
                w.plate(p + side * e * 0.42 * k, look, along, (0.17 * k, 0.16 * k, 0.80 * k), team)
            w.plate(p - look * 0.1 * k, look, a, (0.42 * k, 0.05 * k, 0.42 * k), JADE if n % 2 else W.BLUE)


def always_did(w):
    """The core goes round as well."""
    w.part = "swirl"
    for k in range(10):
        for i in range(22):
            y = -1.30 + 2.6 * (i + 0.5) / 22
            g = math.tau * k / 10 + (0.9 if y > 0 else -0.9) * abs(y)
            d = at(y, g)
            q = at(y + 0.02, math.tau * k / 10 + (0.9 if y > 0 else -0.9) * abs(y + 0.02))
            w.plate(d * 474, d, W.unit(q - d), (16 + 34 * math.cos(y), 15, 56), (JADE, RUBY)[k % 2])


def build(w):
    always_did(w)
    tiles(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ Z < 0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "swirl", "tile")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Zoetrope", "membrane": "Scales", "cytoplasm": ("Filament", "layers"), "sky": "Marbling"}
FLORA = [
    {"species": "Rosette", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.2},
    {"species": "Spire", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Gecko", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Hummingbird", "element": "Space", "count": 4},
    {"species": "Weevil", "element": "Mass", "count": 3},
]
HIVES = []
