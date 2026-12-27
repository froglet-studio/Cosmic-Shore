"""The sky as it was drawn by some shepherds, who had had a long night and a good deal of cheese."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, loose, picture, seen

KEY = "supposedbear"
SEED = 2467
NAME = "That Is Supposed to Be a Bear"
DESCRIPTION = "That one is the Bear. You take those seven, and you join them up, and there you are. It does look like a saucepan. Everybody says so. But that was a very old shepherd, and nobody liked to argue, and he had once been frightened by a bear. That one over there is the Goose. That is the Kettle. Those two stars and nothing else are the Small Dog. One of them has a whole hunter out of five dots, and a belt, and he will tell you what is on the end of the sword. They did it because it is dark for a long time up there, and sheep do not say much. The core is the one in the middle that never moves. Everything else goes round it, all night, very slowly, holding on to its name. It has never been put in a picture. It has asked. They said that it is the nail that the pictures hang on."
ORIGIN = {
    "maker": "a long night, and some sheep",
    "today": "people will find a bear in anything",
    "needs": "stars joined up by thin lines into a saucepan, a goose, a kettle and a hunter, each with the outline of what it is supposed to be drawn round it",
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



def place(x, y, turn=0.0):
    """A piece of the sky to draw on, x to the right and y up. Where it is: as in seen(), or as an angle up and an angle round."""
    d = W.unit(seen(x, y)[0]) if turn < 9 else at(x, y)
    r = W.unit(np.cross(UP, d))
    u = np.cross(d, r)
    turn = turn if turn < 9 else turn - 10
    a, b = r * math.cos(turn) + u * math.sin(turn), u * math.cos(turn) - r * math.sin(turn)
    return lambda x, y: W.unit(d + a * x + b * y)


SHAPES = {
    "bear": ([(-0.42, 0.10), (-0.24, 0.16), (-0.08, 0.10), (0.06, 0.04), (0.08, -0.14), (0.32, -0.12), (0.36, 0.08)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3)],
             [(-0.52, 0.12), (-0.40, 0.20), (-0.10, 0.24), (0.14, 0.26), (0.36, 0.22), (0.46, 0.30), (0.52, 0.22), (0.62, 0.10), (0.60, 0.02), (0.46, 0.0), (0.42, -0.16), (0.44, -0.36), (0.32, -0.36), (0.26, -0.18), (0.10, -0.20), (0.06, -0.38), (-0.06, -0.38), (-0.06, -0.14), (-0.22, -0.10), (-0.28, -0.32), (-0.40, -0.32), (-0.42, 0.0), (-0.52, 0.12)]),
    "goose": ([(-0.44, 0.24), (-0.30, 0.22), (-0.10, 0.06), (0.10, 0.0), (0.40, 0.08), (0.12, 0.34), (0.16, -0.26)], [(0, 1), (1, 2), (2, 3), (3, 4), (3, 5), (3, 6)],
              [(-0.52, 0.24), (-0.36, 0.30), (-0.26, 0.26), (-0.12, 0.13), (0.02, 0.12), (0.06, 0.42), (0.22, 0.38), (0.24, 0.12), (0.48, 0.14), (0.44, 0.0), (0.24, -0.08), (0.26, -0.34), (0.10, -0.34), (0.04, -0.10), (-0.14, -0.02), (-0.30, 0.16), (-0.52, 0.24)]),
    "kettle": ([(-0.22, -0.24), (0.22, -0.24), (0.26, 0.04), (0.0, 0.20), (-0.26, 0.04), (0.44, 0.18), (0.0, 0.40)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (2, 5), (4, 6), (6, 2)],
               [(-0.28, -0.30), (0.28, -0.30), (0.33, -0.06), (0.42, 0.10), (0.52, 0.22), (0.44, 0.26), (0.28, 0.12), (0.20, 0.36), (0.0, 0.47), (-0.20, 0.36), (-0.33, 0.06), (-0.28, -0.30)]),
    "hunter": ([(-0.20, 0.30), (0.20, 0.28), (-0.10, 0.02), (0.0, 0.0), (0.10, -0.02), (-0.18, -0.36), (0.20, -0.38), (0.04, -0.20)], [(0, 2), (1, 4), (2, 3), (3, 4), (2, 5), (4, 6), (3, 7), (0, 1)],
               [(-0.08, 0.40), (-0.10, 0.52), (0.0, 0.58), (0.10, 0.52), (0.08, 0.40), (0.28, 0.36), (0.44, 0.20), (0.50, 0.46), (0.36, 0.12), (0.22, 0.18), (0.16, 0.0), (0.28, -0.44), (0.14, -0.44), (0.0, -0.12), (-0.12, -0.44), (-0.26, -0.44), (-0.16, 0.0), (-0.26, 0.10), (-0.50, 0.04), (-0.48, 0.14), (-0.28, 0.36), (-0.08, 0.40)]),
    "dog": ([(-0.12, 0.04), (0.14, -0.02)], [(0, 1)],
            [(-0.26, 0.10), (-0.18, 0.20), (-0.10, 0.12), (0.16, 0.08), (0.28, 0.22), (0.24, 0.0), (0.24, -0.20), (0.16, -0.20), (0.12, -0.06), (-0.04, -0.06), (-0.08, -0.20), (-0.16, -0.20), (-0.16, 0.0), (-0.26, 0.10)]),
}
WHERE = (("bear", -0.90, 0.24, 0.95, 0.08), ("kettle", 0.90, 0.33, 0.88, -0.08), ("goose", 0.92, -0.38, 0.85, 0.0), ("dog", -0.78, -0.42, 0.95, 0.1), ("hunter", 0.0, 1.05, 0.95, 0.0),
         ("dog", 0.12, -0.80, 0.8, -0.1), ("bear", 1.9, 0.3, 1.0, 0.1), ("goose", -1.9, 0.1, 1.0, 0.0), ("hunter", -0.10, 0.30, 1.0, 10.1), ("kettle", 0.05, 2.80, 1.0, 9.9), ("bear", 0.75, 0.95, 0.9, 10.3), ("goose", 0.80, 2.2, 0.9, 10.4))


def join(w, a, b, wide, team, gap):
    """A line on the sky from one place to another, in pieces."""
    long = np.linalg.norm(b - a) * SKY
    n = max(1, round(long / 40))
    for i in range(n):
        p, q = W.unit(a + (b - a) * (i + gap / 2) / n), W.unit(a + (b - a) * (i + 1 - gap / 2) / n)
        w.plate((p + q) / 2 * SKY, W.unit(p + q), W.unit(q - p), (wide, 9, np.linalg.norm(q - p) * SKY), team)


SKY = 1030


def star(w, d, r, team):
    """Eight points, the way that shepherds draw one."""
    a, b = W.tangent_pair(d)
    w.plate(d * (SKY - 16), d, a, (r, 14, r), team)
    for k in range(8):
        o = a * math.cos(math.pi / 4 * k) + b * math.sin(math.pi / 4 * k)
        long = r * (1.5 if k % 2 == 0 else 0.8)
        w.plate(d * (SKY - 16) + o * (r * 0.78 + long / 2), d, o, (r * (0.34 if k % 2 == 0 else 0.26), 9, long), team)


def pictures(w):
    """One of them has a whole hunter out of five dots."""
    taken = []
    for name, la, lo, big, turn in WHERE:
        here = place(la, lo, turn)
        dots, lines, edge = SHAPES[name]
        at_ = [here(x * big, y * big) for x, y in dots]
        w.part = "star"
        for n, d in enumerate(at_):
            star(w, d, (27, 21, 24)[n % 3] * (0.7 + 0.3 * big), GOLD)
            taken.append(d)
        w.part = "line"
        for a, b in lines:
            join(w, W.unit(at_[a] * 0.93 + at_[b] * 0.07), W.unit(at_[a] * 0.07 + at_[b] * 0.93), 9, JADE, 0.12)
        w.part = "supposed"
        for a, b in zip(edge, edge[1:]):
            join(w, here(a[0] * big, a[1] * big), here(b[0] * big, b[1] * big), 12, RUBY, 0.30)
    w.part = "small"                                            # and all the ones that nobody has done anything about
    for i in range(620):
        y = 1 - 2 * (i + 0.5) / 620
        g = i * 2.399963 + 0.3 * math.sin(7.0 * i)
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        if d @ Z > 0.86 or max(d @ t for t in taken) > 0.9975:
            continue
        a, _b = W.tangent_pair(d)
        k = 8 + 9 * abs(math.sin(3.7 * i))
        w.plate(d * (SKY + 40), d, a, (k, 8, k), W.BLUE)


def nail(w):
    """The nail that the pictures hang on."""
    w.part = "nail"
    for la in (-0.9, -0.6, -0.3, 0.0, 0.3, 0.6, 0.9):           # everything goes round it, all night
        many = int(math.tau * 474 * math.cos(la) / 64)
        for i in range(many):
            d = at(la, math.tau * i / many)
            w.plate(d * 474, d, W.unit(np.cross(UP, d)), (17 if la else 30, 14, math.tau * 474 * math.cos(la) / many * 0.72), RUBY if la else GOLD)
    f, s = Z, -X
    for k in range(8):
        g = math.pi / 4 * k
        o = s * math.cos(g) + UP * math.sin(g)
        for m in range(3 if k % 2 else 5):
            d = W.unit(f + o * (0.22 + 0.17 * m))
            w.plate(d * 492, d, W.unit(o - d * (o @ d)), ((54 if k % 2 == 0 else 40) * (1 - 0.18 * m), 14, 74), JADE)
    w.ring(f * 492, f, 40, 8, 60, 15, JADE, fill=0.95)


def flock(w):
    """Sheep do not say much."""
    w.part = "sheep"
    for k in range(13):
        d = at(-0.62 + 0.05 * math.sin(3 * k), math.pi / 2 + 0.483 * k)
        c = d * 940
        f, s = loose(c, UP, np.cross(UP, d) * (1 if k % 3 else -1))[1::2]
        ball(w, c + UP * 34, 34, UP, W.BLUE, 26, 10, tall=0.8)
        ball(w, c + UP * 44 + f * 42, 15, UP, RUBY, 14, 8)
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(c + f * a * 18 + s * b * 13 - UP * 4, s, UP, (8, 8, 26), RUBY)


def build(w):
    nail(w)
    flock(w)
    pictures(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ Z > 0.25 else GOLD if d[1] > 0.05 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "nail", "sheep", "star", "line", "supposed", "small")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Stargazers", "membrane": "Nightwood", "cytoplasm": ("Playroom", "streams"), "sky": "Eyepieces"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Diatom", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "FrostFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.9},
]
FAUNA = [
    {"species": "Bear", "element": "Mass", "count": 4},
    {"species": "Swan", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Scallop", "element": "Space", "count": 4},
    {"species": "Comet", "element": "Mass", "count": 3},
]
HIVES = []
