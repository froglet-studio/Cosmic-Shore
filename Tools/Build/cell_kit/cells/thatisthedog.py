"""The front of a fridge, with a picture on it, done in crayon, by somebody who is four."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, eye, floor, near_line, picture, seen, stare, turned

KEY = "thatisthedog"
SEED = 2477
NAME = "That One Is the Dog"
DESCRIPTION = "This is our house. It has got a door. This is Mum, and this is you, you have got big hands because you were waving. That is the dog. He is bigger than the house because he was nearer. That is grass. It goes along the bottom. That is sky, it goes along the top, and there is nothing in between, because you can look for yourself, there isn't. The core is the sun. It has a face because it was a nice day. It used the whole of the yellow. It is always in the middle, and it always has eleven spokes, and it has been on the fridge since March, under the magnet that looks like a strawberry. The man from the bank came round and stood in front of it for quite a while. He said that he used to be able to do that. He asked who the one was with no arms. That is Granny. She has got her arms behind her back because she has brought something."
ORIGIN = {
    "maker": "a fridge, and somebody who is four",
    "today": "the thing that you love best is the biggest",
    "needs": "a child's crayon picture on the wall of the cave, with the core for its sun, a house with smoke, a family with big hands and an enormous dog",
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

LINES = (
    # part, team, how thick, points
    ("house", RUBY, 0.030, ((-1.18, -0.42), (-1.18, 0.10), (-0.94, 0.42), (-0.70, 0.10), (-0.70, -0.42), (-1.18, -0.42))), ("house", RUBY, 0.026, ((-1.20, 0.10), (-0.68, 0.10))),
    ("house", GOLD, 0.026, ((-1.00, -0.42), (-1.00, -0.18), (-0.86, -0.18), (-0.86, -0.42))), ("house", JADE, 0.024, ((-1.12, -0.10), (-1.12, 0.02), (-1.01, 0.02), (-1.01, -0.10), (-1.12, -0.10))),
    ("house", JADE, 0.024, ((-0.86, -0.10), (-0.86, 0.02), (-0.76, 0.02), (-0.76, -0.10), (-0.86, -0.10))), ("house", RUBY, 0.026, ((-0.82, 0.28), (-0.82, 0.46), (-0.75, 0.46), (-0.75, 0.20))),
    ("smoke", W.BLUE, 0.026, ((-0.78, 0.50), (-0.74, 0.56), (-0.80, 0.60), (-0.86, 0.55), (-0.80, 0.52), (-0.70, 0.60), (-0.74, 0.68), (-0.84, 0.70), (-0.88, 0.62))),
    # Mum
    ("mum", JADE, 0.026, tuple((0.74 + 0.085 * math.cos(t), 0.20 + 0.085 * math.sin(t)) for t in np.linspace(0, math.tau, 11))), ("mum", JADE, 0.030, ((0.74, 0.11), (0.62, -0.26), (0.86, -0.26), (0.74, 0.11))),
    ("mum", JADE, 0.024, ((0.70, -0.27), (0.70, -0.44), (0.65, -0.45))), ("mum", JADE, 0.024, ((0.79, -0.27), (0.79, -0.44), (0.84, -0.45))), ("mum", JADE, 0.024, ((0.56, 0.02), (0.74, 0.03), (0.90, 0.08))),
    ("mum", GOLD, 0.024, ((0.64, 0.14), (0.62, 0.30), (0.74, 0.33), (0.86, 0.30), (0.84, 0.14))),
    # you
    ("you", RUBY, 0.026, tuple((1.06 + 0.080 * math.cos(t), 0.34 + 0.080 * math.sin(t)) for t in np.linspace(0, math.tau, 11))), ("you", RUBY, 0.030, ((1.06, 0.26), (1.06, -0.12), (0.97, -0.42), (0.92, -0.42))),
    ("you", RUBY, 0.026, ((1.06, -0.12), (1.15, -0.42), (1.20, -0.42))), ("you", RUBY, 0.026, ((0.94, 0.20), (1.06, 0.10), (1.19, 0.28))),
    *(("you", RUBY, 0.020, ((1.19, 0.28), (1.19 + 0.11 * math.cos(g), 0.28 + 0.11 * math.sin(g)))) for g in (0.1, 0.7, 1.3, 1.9, 2.5)),
    # and that one is the dog
    ("dog", GOLD, 0.040, ((-0.60, -0.92), (-0.60, -0.52), (0.34, -0.52), (0.34, -0.92))), ("dog", GOLD, 0.036, ((-0.44, -0.92), (-0.44, -0.70), (0.18, -0.70), (0.18, -0.92))),
    ("dog", GOLD, 0.036, ((0.34, -0.56), (0.52, -0.50), (0.78, -0.52), (0.80, -0.70), (0.56, -0.76), (0.34, -0.70))), ("dog", RUBY, 0.034, ((0.44, -0.51), (0.40, -0.66), (0.48, -0.70))),
    ("dog", GOLD, 0.034, ((-0.60, -0.56), (-0.76, -0.46), (-0.72, -0.60), (-0.86, -0.54))), ("dog", RUBY, 0.030, ((0.62, -0.60), (0.64, -0.60))),
)


def scribble(x, y):
    """It goes along the bottom. It goes along the top."""
    r = math.hypot(x, y)
    if y > 0.86 + 0.05 * math.sin(9 * x):
        return ("sky", W.BLUE, 0.75, (0.62, 1.1)) if math.sin(31 * (x - y) + 2 * math.sin(3 * x)) > -0.5 else None
    if y < -0.96 + 0.05 * math.sin(13 * x):
        return ("grass", JADE, 1.35, (0.5, 1.15)) if math.sin(53 * x + 3 * y) > -0.6 else None
    g = math.atan2(y, x) / math.tau * 11                        # eleven spokes
    if 0.545 < r < 0.80 and abs(g - round(g)) * math.tau / 11 * r < 0.030 and y > -0.45:
        return "spoke", GOLD, math.atan2(y, x), (1.05, 1.0)
    for part, team, wide, pts in LINES:
        if near_line(x, y, pts) < wide:
            return part, team
    if -1.18 < x < -0.70 and -0.42 < y < 0.10 and math.sin(48 * (x + 0.8 * y)) > 0.45:      # and coloured in, mostly
        return "house", RUBY, 0.75, (0.45, 1.1)
    if -0.58 < x < 0.32 and -0.70 < y < -0.54 and math.sin(48 * (x + 0.8 * y)) > 0.1:
        return "dog", GOLD, 0.75, (0.45, 1.1)
    if 1.34 < x < 1.62 and near_line(x, y, ((1.48, -0.42), (1.48, 0.16))) < 0.10 + 0.05 * (y < -0.1):       # Granny
        return "granny", JADE if y > 0.0 else W.BLUE, 0.75
    if math.hypot(x - 1.48, y - 0.30) < 0.10:
        return "granny", GOLD
    return None


def sun(w):
    """It has a face because it was a nice day."""
    f, s = Z, -X
    w.part = "sun"
    for e in (-1, 1):
        stare(w, f, UP, 0.34 * e, 0.16, ((20, W.BLUE, 38), (48, RUBY, 22)))
        for k in range(3):
            arc(w, f, UP, [(e * (0.50 + 0.10 * k), 0.38 + 0.05 * k), (e * (0.54 + 0.12 * k), 0.50 + 0.04 * k)], 14, 14, RUBY)
        w.ring(W.unit(f + s * e * 0.62 - UP * 0.22) * 478, W.unit(f + s * e * 0.62 - UP * 0.22), 34, 9, 30, 13, RUBY, fill=0.9)
    arc(w, f, UP, [(-0.46, -0.20), (-0.26, -0.40), (0.0, -0.47), (0.26, -0.40), (0.46, -0.20)], 34, 18, RUBY)


def magnets(w):
    """The one that looks like a strawberry."""
    w.part = "magnet"
    for x, y, kind in ((-1.02, 0.80, 0), (1.04, 0.78, 1)):
        p, one, right, up, look = seen(x, y, 970)
        up = W.unit(up)
        turned(w, p - up * 60 + look * 10, up, [(0, 8), (40, 40), (84, 50), (104, 34)], lambda t, f: RUBY if kind == 0 else GOLD, 24, 24, 10)
        w.ring(p + up * 48 + look * 10, up, 24, 7, 30, 9, JADE, fill=0.8)
    w.part = "crayon"
    for k in range(9):                                          # and they are all over the floor
        d = at(-0.62, math.pi / 2 + 0.9 + 0.56 * k)
        c = d * 900
        g = W.unit(np.cross(UP, d) * math.cos(1.3 * k) + W.unit(d - UP * (d @ UP)) * math.sin(1.3 * k))
        team = (RUBY, JADE, GOLD, W.BLUE)[k % 4]
        turned(w, c - g * 110, g, [(0, 24), (170, 24), (174, 20), (220, 6)], lambda t, f: team if t < 0.10 or t > 0.72 or 0.35 < t < 0.42 else (W.BLUE if team != W.BLUE else GOLD), 30, 26, 9)


def build(w):
    sun(w)
    magnets(w)
    picture(w, scribble, 0.044, far=2.0, brick=True)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.1 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "sun", "magnet", "crayon", "spoke", "house", "smoke", "mum", "you", "dog", "granny", "sky", "grass")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Masks", "membrane": "Canopy", "cytoplasm": ("Petal", "even"), "sky": "Nursery"}
FLORA = [
    {"species": "Tulip", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Butterfly", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
    {"species": "Bee", "element": "Mass", "count": 3},
]
HIVES = []
