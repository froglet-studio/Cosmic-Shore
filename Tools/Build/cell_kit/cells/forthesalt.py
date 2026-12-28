"""A cave high up in a dead volcano, that was dug out by elephants."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, choose, hull, line

KEY = "forthesalt"
SEED = 2999
NAME = "They Come in the Night for the Salt"
DESCRIPTION = "There is no light at all, so they do it with their feet. They come up through the wood in a line, and the big one goes first, and she puts her trunk down flat on the path and reads it. Then it is inside. They walk in a long way. There is a hole in the floor on the left, and she knows about the hole, and she stands beside it until they have all gone by. The salt is in the wall. They lean, and they push a tusk in, and a bit comes off, and they put it in their mouths and grind it up. You can hear it from outside. They have been doing it for so long that they have made the cave. It goes in as far as two football pitches, and all of it is tooth marks. The core is the next bit. Somebody small has got hold of the wrong end of a tail."
ORIGIN = {
    "maker": "elephants, for a hundred thousand years, a mouthful at a time",
    "today": "anybody can move a mountain who likes the taste of it",
    "needs": "a wide low cave with all its walls scored in threes by tusks, a line of elephants walking right round it trunk to tail with the smallest last, bright salt in the rock, bats, and a hole in the floor",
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


def skin(w, team, bump=lambda d: 0.0, count=2600, size=(76, 15, 84), hole=lambda d: d @ Z > 0.80, rough=0.10, seed=1, base=1140):
    """The rock itself, in rough plates."""
    r = np.random.default_rng(seed)
    for d in W.fibonacci(count):
        if not hole(d):
            n = W.unit(d + r.normal(0, rough, 3))
            w.plate(d * (base - bump(d)), n, line(n, 5 * d[0] + 3 * d[1]), size, team(d))


def person(w, foot, up, fwd, coat, legs=W.BLUE, k=1.0, arms=((0.7, -0.5), (0.7, -0.5))):
    """Somebody about ninety tall. arms = (forward, up) of each hand from the shoulder."""
    p, f, u, s = loose(foot, up, fwd)
    for e in (-1, 1):
        limb(w, [p(0, 0, 9 * e * k), p(2 * k, 34 * k, 8 * e * k)], 7 * k, legs, 18 * k)
    limb(w, [p(0, 34 * k, 0), p(0, 68 * k, 0)], 14 * k, coat, 18 * k, lambda t: 1.1 - 0.2 * t)
    ball(w, p(2 * k, 84 * k, 0), 11 * k, up, GOLD if coat != GOLD else RUBY, 13 * k, 6 * k)
    for e, (a, b) in zip((-1, 1), arms):
        limb(w, [p(0, 62 * k, 14 * e * k), p(16 * a * k, (62 + 16 * b) * k, 18 * e * k), p(36 * a * k, (62 + 34 * b) * k, 13 * e * k)], 5 * k, coat, 15 * k)

rng = np.random.default_rng(41)
LEDGE_Y = -470.0
ALL = [(1.02, 1.18), (0.56, 1.0), (0.10, 1.05), (-0.36, 0.92), (-0.80, 0.98), (-1.24, 0.86), (-1.64, 0.62), (-1.96, 0.44)]
ALL = [(5.35 - 0.62 * i, k * 1.22) for i, (_f, k) in enumerate(ALL)]


def elephant(w, foot, fwd, k, team, busy=0.0):
    """She puts her trunk down flat on the path and reads it."""
    p, f, u, s = loose(foot, UP, fwd)
    q = lambda a, b, c: p(a * k, b * k, c * k)                   # noqa: E731
    w.part = "elephant"
    hull(w, q(0, 150, 0), f, u, [(-105 * k, 20 * k, 20 * k, -6 * k), (-86 * k, 62 * k, 52 * k, 0), (-20 * k, 80 * k, 66 * k, 4 * k), (52 * k, 72 * k, 58 * k, 6 * k), (88 * k, 44 * k, 40 * k, 14 * k)], team, 40 * k, 13 * k)
    for a in (-66, 52):
        for e in (-1, 1):
            limb(w, [q(a + 10 * e, 104, 36 * e), q(a + 14 * e, 52, 37 * e), q(a + 12 * e, 6, 37 * e)], 23 * k, team, 30 * k)
    ball(w, q(122, 186, 0), 50 * k, u, team, 32 * k, 11 * k)
    trunk = [q(160, 176, 0), q(190, 130, 0), q(196, 76, 0), q(204, 30, 0), q(232, 12, 0)] if not busy else [q(160, 180, 0), q(204, 186, 0), q(236, 226, 0), q(262, 268, 0)]
    limb(w, trunk, 17 * k, team, 24 * k, lambda t: 1.15 - 0.55 * t)
    for e in (-1, 1):
        w.part = "ear"
        for a, b, wide, tall in ((104, 196, 40, 74), (74, 188, 34, 88), (48, 176, 26, 62)):
            w.plate(q(a, b, 62 * e + (104 - a) * 0.35 * e), s * e + f * 0.35, u, (wide * k, 8 * k, tall * k), RUBY if team != RUBY else GOLD)
        w.part = "tusk"
        limb(w, [q(152, 158, 24 * e), q(186, 142, 32 * e), q(214, 154, 30 * e)], 7 * k, W.BLUE, 18 * k, lambda t: 1.1 - 0.6 * t)
        w.part = "look"
        w.plate(q(156, 206, 38 * e) + W.unit(f + s * e) * 14 * k, W.unit(f + s * e), u, (17 * k, 8 * k, 17 * k), JADE)
    w.part = "tail"
    limb(w, [q(-104, 170, 0), q(-128, 130, 0), q(-140, 92, 0)], 5 * k, team, 18 * k)


def line_of_them(w):
    """They come up through the wood in a line."""
    for i, (a, k) in enumerate(ALL):
        o = Z * math.cos(a) + X * math.sin(a)
        elephant(w, o * 800 + UP * LEDGE_Y, np.cross(UP, o) * 1.0, k, (GOLD, JADE, GOLD, RUBY, GOLD, JADE, RUBY, GOLD)[i], busy=i in (2, 5))


def path(w):
    w.part = "path"
    for r in range(600, 1040, 72):
        n = int(math.tau * r / 86)
        for k in range(n):
            f = math.tau * (k + 0.5 * ((r // 72) % 2)) / n
            o = Z * math.cos(f) + X * math.sin(f)
            if abs(math.remainder(f - 3.75, math.tau)) < 0.30 and 640 < r < 900:
                continue                                        # she knows about the hole
            w.plate(o * r + UP * (LEDGE_Y - 16 - 6 * ((k * 7) % 3)), UP + o * 0.05, np.cross(UP, o), (68, 16, 80), W.BLUE)


def marks(w):
    """All of it is tooth marks."""
    w.part = "mark"
    for d in W.fibonacci(620):
        if d @ Z > 0.78 or d[1] < -0.40:
            continue
        f = 0.9 * math.sin(4 * d[0] + 2 * d[1]) + 0.8 * math.cos(3 * d[2])
        go = W.unit(line(d, f))
        s = np.cross(go, d)
        salt = math.sin(6 * d[0] + 1) + math.sin(5 * d[1] + 2) + math.sin(6 * d[2]) > 1.25
        for j in (-1, 0, 1):
            w.plate(d * (1086 - 9 * abs(j)) + s * 25 * j, d, W.unit(go + d * 0.12), (10, 12, 92 - 16 * abs(j)), JADE if salt else (GOLD if (int(20 * d[0]) + int(14 * d[2])) % 5 == 0 else RUBY))
    w.part = "bat"
    for d in choose(24, 0.22, lambda d: d[1] > 0.45 and d @ Z < 0.6, 600):
        c = d * 1010
        limb(w, [c, c - UP * 34], 9, RUBY, 17)
        for e in (-1, 1):
            w.plate(c - UP * 16 + X * 13 * e, W.unit(Z + X * e * 0.7), UP, (15, 5, 42), RUBY)


def build(w):
    line_of_them(w)
    path(w)
    marks(w)
    skin(w, lambda d: W.BLUE, lambda d: 30 * math.sin(7 * d[0]) * math.sin(6 * d[1] + 2) * math.sin(5 * d[2]), 2100, (84, 15, 92))
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if math.sin(7 * d[0]) + math.sin(6 * d[1] + 1) + math.sin(7 * d[2] + 2) > 0.55 else GOLD if int(20 + 9 * (d[0] + d[1] * 0.6)) % 4 == 0 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(24):
        f = math.tau * (k + 0.5) / 24
        o = Z * math.cos(f) + X * math.sin(f)
        w.sow(o * 990 + UP * (LEDGE_Y + 2), UP, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "look", "tusk", "ear", "elephant", "tail", "bat", "mark")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Seesaw", "membrane": "Herds", "cytoplasm": ("Trunkcall", "layers"), "sky": "Notafish"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Porcupine", "element": "Time", "count": 2},
    {"species": "Lemur", "element": "Charge", "count": 3},
    {"species": "Leopard", "element": "Space", "count": 4},
    {"species": "Beetle", "element": "Mass", "count": 3},
    {"species": "Hare", "element": "Time", "count": 3},
]
HIVES = []
