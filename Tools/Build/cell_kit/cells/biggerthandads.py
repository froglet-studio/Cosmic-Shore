"""The biggest bubble that anybody has ever blown, and the girl who is still blowing it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, picture, stare, turned

KEY = "biggerthandads"
SEED = 2549
NAME = "She Is Not Going to Stop Now"
DESCRIPTION = "The record is held by a boy called Malcolm. It was the size of a football and it was in the paper. This one went past that a while ago. It went past a pumpkin, and it went past Malcolm. The core is the bubble. It is very pink and it is very nervous. She has got both eyes on it, which means that they have met in the middle. She started with one piece, and then her sister put another one in, and then everybody in the playground turned out their pockets. It has five flavours. It has gone quiet. A teacher has come out, and has thought better of it, and has gone to stand behind the shed. The bubble can see its own face in her eyes and it can see a bee. It would like somebody to say something to the bee."
ORIGIN = {
    "maker": "eleven pieces of gum, and nobody to say stop",
    "today": "the thing you are proudest of can take up the whole of your face",
    "needs": "a girl's face as wide as the wall, with freckles and two bunches and her eyes crossed, the core for the bubble coming out of her mouth, and one bee",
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

ZOOM = 0.72                                                    # so that her eyes show over the top of it


def shine(x, y):
    """Her own bit of light in each eye, and which way she is looking."""
    for e in (-1, 1):
        r = math.hypot(x - 0.90 * e, y - 0.56)
        if r < 0.235:
            if math.hypot(x - 0.90 * e + 0.10 * e, y - 0.56 + 0.075) < 0.095:
                return "eye", RUBY
            return ("eye", JADE) if math.hypot(x - 0.90 * e + 0.08 * e, y - 0.56 + 0.06) < 0.15 else ("white", W.BLUE)
        if r < 0.285:
            return "lash", RUBY
    return None


FRECKLES = [(0.92, 0.10), (1.08, 0.18), (1.04, -0.02), (1.22, 0.08), (1.16, -0.12), (-0.92, 0.12), (-1.06, -0.02), (-1.08, 0.18), (-1.24, 0.06), (-0.98, -0.14)]


def girl(x, y):
    """They have met in the middle."""
    got = shine(x, y)
    if got:
        return got
    face = math.hypot(x / 1.42, (y - 0.10) / 1.32)
    fringe = 0.98 + 0.07 * math.cos(9 * x) - 0.10 * x * x
    if face < 1 and y < fringe:
        for e in (-1, 1):
            if abs(math.hypot((x - 0.88 * e) / 0.36, (y - 0.56) / 0.33) - 1.12) < 0.10 and y > 0.80:
                return "brow", RUBY
        if any(math.hypot(x - a, y - b) < 0.045 for a, b in FRECKLES):
            return "freckle", RUBY
        return "skin", GOLD, 0.0, (0.88, 0.88)
    if math.hypot(x / 1.60, (y - 0.24) / 1.42) < 1 and y > -0.2:
        way = math.atan2(y - 0.2, x) + math.pi / 2
        return "hair", RUBY if int(9 + 7 * math.atan2(y - 0.2, x)) % 3 else JADE, way
    for e in (-1, 1):                                           # two bunches, with a bow on each
        if math.hypot((x - 1.74 * e) / 0.13, (y - 0.42) / 0.17) < 1:
            return "bow", JADE
        t = 0.36 - y
        if 0 < t < 1.25 and abs(x - e * (1.86 + 0.16 * math.sin(2.2 * t))) < 0.24 * math.sin(math.pi * min(1, 0.18 + t / 1.4)):
            return "hair", RUBY if int(9 * (x - e * 0.16 * math.sin(2.2 * t)) + 90) % 3 else JADE, math.pi / 2
    if y < -1.1 and abs(x) < 1.5 - 0.3 * (y + 2.2):
        return "shirt", (JADE, W.BLUE)[int(y * 7 + 90) % 2]
    return "wall", W.BLUE, 0.0, (0.5, 0.5)


def bubble(w):
    """It has gone quiet."""
    w.part = "bubble"
    for e in (-1, 1):
        stare(w, Z, UP, 0.26 * e, 0.12, ((20, RUBY, 38), (58, W.BLUE, 34), (82, JADE, 16)))
        arc(w, Z, UP, [(0.12 * e, 0.44), (0.28 * e, 0.40), (0.44 * e, 0.29)], 22, 18, RUBY)
    arc(w, Z, UP, [(-0.09, -0.27), (0.0, -0.21), (0.09, -0.27), (0.0, -0.33), (-0.09, -0.27)], 20, 18, RUBY)
    for x, y, b in ((-0.62, 0.72, 40), (-0.74, 0.56, 28)):      # the light on it
        o = W.unit(Z * math.cos(x) * math.cos(y) - X * math.sin(x) * math.cos(y) + UP * math.sin(y))
        w.plate(o * 474, o, W.unit(np.cross(UP, o)), (b, 16, b * 2), W.BLUE)


def bee(w):
    """Somebody should say something to it."""
    p, f, u, s = loose(X * -505 + UP * 255 + Z * 420, UP, X * 1.0 + Z * 0.35)
    w.part = "bee"
    for k in range(6):
        r = (17, 27, 32, 31, 25, 14)[k]
        w.ring(p(-46 + 19 * k, 0), f, r, 17, 12, 10, (GOLD, RUBY)[k % 2], fill=0.94)
    ball(w, p(74, 4), 24, u, GOLD, 15, 8)
    for e in (-1, 1):
        w.plate(p(94, 10, 10 * e), f, u, (9, 8, 13), RUBY)
        limb(w, [p(82, 26, 8 * e), p(100, 48, 16 * e)], 3.5, RUBY, 14)
        for i in range(3):
            w.plate(p(6 - 20 * i, 50 + 5 * i, (24 + 14 * i) * e), W.unit(u + s * e * -0.6), W.unit(s * e + u * 0.5 - f * 0.2 * i), (24, 6, 58), JADE)
    w.plate(p(-66, -2), u, f, (7, 7, 24), JADE)


def build(w):
    bubble(w)
    bee(w)
    picture(w, girl, 0.060, zoom=ZOOM)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d @ Z > -0.55 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bubble", "bee", "eye", "white", "lash", "brow", "freckle", "bow", "hair")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Northwind", "cytoplasm": ("Ring", "globes"), "sky": "Itisagoodslide"}
FLORA = [
    {"species": "AirPlant", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Blowball", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
    {"species": "Bee", "element": "Mass", "count": 3},
]
HIVES = []
