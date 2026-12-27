"""A cave with a dragon in it, and a princess, and four knights sitting on a bench outside."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, stare, turned

KEY = "sheiswinning"
SEED = 2131
NAME = "She Has Asked Them to Wait"
DESCRIPTION = "It says in the book that there has to be a dragon. The core is the dragon. He carried her off on a Monday, over the hills, with a good deal of roaring, and he put her down in here and stood in front of the door. She said, what do we do now. He did not know. It does not say. She found the board under some bones. She is very good. He is getting better. He has the green ones, and he breathes on them for luck, and he has set fire to two so far. The knights began to come on Thursday. They have all got a horse and a speech. She came to the door, and she said that it was very kind of them, and could they please wait, because it was her move. There are four of them out there now. They have started to compare swords. She is about to take his last one, and he has not seen it."
ORIGIN = {
    "maker": "a story with a page missing",
    "today": "people will do what it says in the book until somebody finds a game",
    "needs": "a dragon with his chin on his claws over an enormous game of draughts, a princess in a pointed hat, and a row of knights waiting",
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


def dirn(x, y):
    """A place on the core's face: x to the side and y up, in radians from the front."""
    s = np.cross(UP, FACE)
    return W.unit((FACE * math.cos(y) + UP * math.sin(y)) * math.cos(x) + s * math.sin(x))


def rock(w, open_, rows=28, wide=164):
    """The cave itself: big plates, none of them quite straight."""
    w.part = "rock"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if open_(d):
                continue
            j = math.sin(a * 3.1 + b * 1.7)
            t = W.unit(np.cross(UP, d) + UP * 0.10 * j)
            w.plate(d * (WALL + 6 + 16 * j), W.unit(d + t * 0.20 * j + UP * 0.12 * math.cos(b * 2.3 + a)), t, (math.pi * WALL / rows * 0.88, 24, math.tau * math.cos(la) * WALL / n * 0.90), W.BLUE)


def person(w, c, look, team, other, k):
    """Somebody with a face. Returns a way to place things on them, and the head."""
    p, f, u, s = loose(c, UP, look)
    q = lambda x, y, z=0.0: p(x * k, y * k, z * k)              # noqa: E731
    turned(w, q(0, -96), UP, [(0, 46 * k), (60 * k, 36 * k), (100 * k, 34 * k), (122 * k, 14 * k)], lambda t, a: team, course=32, pane=34, thick=10)
    h = q(4, 58)
    ball(w, h, 32 * k, UP, other, 22, 10)
    for e in (-1, 1):
        w.plate(h + f * 32 * k + s * 12 * k * e + u * 5 * k, f, UP, (12 * k, 9, 15 * k), RUBY if other != RUBY else JADE)
    w.plate(h + f * 32 * k - u * 13 * k, f, s, (7 * k, 9, 20 * k), RUBY if other != RUBY else JADE)
    return q, f, u, s, h


def dragon(w):
    """He is getting better."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.36 * e, 0.26, ((20, W.BLUE, 40), (56, GOLD, 32), (80, RUBY, 18)), lid=0.2, colour=JADE)
        limb(w, [dirn(0.18 * e, 0.62) * 490, dirn(0.36 * e, 0.60) * 500, dirn(0.58 * e, 0.40) * 490], 19, GOLD, 38)
        limb(w, [dirn(0.62 * e, 0.88) * 470, W.unit(dirn(0.80 * e, 0.92)) * 580, W.unit(dirn(0.86 * e, 1.02)) * 680, W.unit(dirn(0.74 * e, 1.12)) * 760], 36, GOLD, 40, lambda t: 1.2 - 0.95 * t)
        for i in range(3):                                      # frills
            for j in range(4):
                d = W.unit(s * e + UP * (0.34 - 0.40 * i) - f * 0.05)
                w.plate(d * (490 + 44 * j), W.unit(f + UP * 0.2 * (i - 1)), d, (92 - 19 * j, 14, 42), RUBY if j < 3 else GOLD)
    limb(w, [dirn(0, -0.06) * 430, dirn(0, -0.16) * 560, dirn(0, -0.22) * 690], 128, JADE, 48, lambda t: 1.12 - 0.34 * t)
    for e in (-1, 1):
        q = dirn(0, -0.17) * 742 + s * 40 * e + UP * 24
        w.ring(q, W.unit(f + s * 0.3 * e + UP * 0.3), 18, 17, 24, 8, RUBY, fill=0.94)
        limb(w, [dirn(0, -0.32) * 640 + s * 60 * e, dirn(0, -0.40) * 668 + s * 62 * e], 13, W.BLUE, 28, lambda t: 1.2 - 0.9 * t)
    w.part = "spine"
    for i in range(9):
        a = 0.90 + 0.24 * i
        d = f * math.cos(a) + UP * math.sin(a)
        limb(w, [d * 470, d * 540 - np.cross(s, d) * 0, d * 596], 38, GOLD, 34, lambda t: 1.2 - 1.0 * t)
    w.part = "smoke"                                            # for luck
    for i in range(6):
        q = dirn(0, -0.17) * 800 + s * (90 + 34 * i) + UP * (70 + 52 * i)
        w.ring(q, W.unit(UP + s * 0.5), 22 + 7 * i, 18, 13, 10 + 2 * i, W.BLUE, fill=0.94)


BOARD = np.array([0.0, -650.0, 470.0])


def board(w):
    """She found it under some bones."""
    w.part = "board"
    n = W.unit(UP + Z * 0.42)
    b = np.cross(X, n) * -1
    b = W.unit(b)
    for i in range(8):
        for j in range(8):
            w.plate(BOARD + X * 62 * (i - 3.5) + b * 62 * (j - 3.5), n, X, (60, 16, 60), GOLD if (i + j) % 2 else W.BLUE)
    w.part = "piece"
    for team, spots in ((JADE, ((3, 4),)), (RUBY, ((1, 0), (3, 0), (5, 0), (0, 1), (2, 1), (6, 1), (4, 3), (2, 5), (5, 6)))):
        for i, j in spots:
            c = BOARD + X * 62 * (i - 3.5) + b * 62 * (j - 3.5)
            turned(w, c + n * 10, n, [(0, 27), (22, 27), (25, 5)], lambda t, q, team=team: team, course=22, pane=24, thick=8)
    for k in range(7):                                          # the ones that she has taken
        turned(w, BOARD + X * 300 + b * (150 - 46 * k) + n * (8 if k % 2 else 0), n, [(0, 27), (22, 27), (25, 5)], lambda t, q: JADE, course=22, pane=24, thick=8)


def princess(w):
    """She is very good."""
    w.part = "princess"
    c = at(-0.34, 0.86) * 850
    q, f, u, s, h = person(w, c, W.unit(-c * np.array([1, 0, 1]) + Z * 380 + X * -100), RUBY, GOLD, 1.35)
    limb(w, [h + u * 26, h + u * 96 - f * 20, h + u * 190 - f * 52], 44, RUBY, 26, lambda t: 1.0 - 0.92 * t)
    for i in range(6):
        w.plate(h + u * (190 - 26 * i) - f * (56 + 12 * i) - s * 5 * i, W.unit(s + f * 0.4), W.unit(u + f * 0.4), (20 + 3 * i, 7, 27), JADE)
    for e in (-1, 1):
        limb(w, [h + s * 32 * e + u * 20, h + s * 48 * e - u * 30, h + s * 44 * e - u * 96, h + s * 48 * e - u * 140], 14, GOLD, 24)
        limb(w, [q(4, 14, 30 * e), q(36, -10, 40 * e), q(60, 26 if e > 0 else -20, 20 * e)], 12, RUBY, 24)


def knights(w):
    """They have started to compare swords."""
    w.part = "bench"
    for k in range(4):
        lo = 2.30 + 0.27 * k
        c = at(0.02, lo) * 880
        n = W.unit(-c * np.array([1, 0, 1]))
        s = W.unit(np.cross(UP, n))
        for i in (-1, 1):
            for j in (0, 1):
                w.plate(c + s * 58 * i - UP * 88 + n * (24 - 48 * j), UP, s, (45, 18, 112), GOLD)
        limb(w, [c + s * 80 - UP * 98, c + s * 80 - UP * 190], 13, GOLD, 36)
        w.part = "knight"
        team = (JADE, RUBY, GOLD, JADE)[k]
        q, f, u, s, h = person(w, c + UP * 24, W.unit(n + Z * 0.8), W.BLUE, W.BLUE, 1.12)
        turned(w, h - u * 34, UP, [(0, 40), (34, 46), (64, 38), (84, 10)], lambda t, a: W.BLUE if t < 0.86 else team, course=22, pane=28, thick=9, skip=lambda p, h=h, f=f, u=u: abs(float((p - h) @ u) - 4) < 9 and float((p - h) @ f) > 18)
        P_ = [h + u * 48, h + u * 88 - f * 10, h + u * 96 - f * 48, h + u * 60 - f * 82]
        limb(w, P_, 15, team, 22, lambda t: 1.2 - 0.5 * t)
        for i in (-1, 0, 1):                                    # a shield
            for j in (-1, 0, 1):
                if j < 0 and i:
                    continue
                w.plate(q(54, -34 + 28 * j, 26 + 28 * i), f, u, (30, 10, 30), team if (i + j) % 2 else GOLD)
        if k < 3:
            a = q(40, -20, -46)
            w.plate(a + u * 110 + f * 10, f, u, (17, 9, 190), W.BLUE)
            w.plate(a + u * 10 + f * 10, f, s, (13, 14, 66), GOLD)
        w.part = "bench"


def build(w):
    dragon(w)
    board(w)
    princess(w)
    knights(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ Z > -0.3 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.95, -1.30)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "princess", "board", "piece", "knight", "bench", "spine", "smoke", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "board": eye(Z * 960 - UP * 300, BOARD, UP, 88),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
    "knights": eye(Z * 760 - X * 120 + UP * 40, at(0.0, 2.66) * 880, UP, 88),
}
PARTS = {"nucleus": "Rootball", "membrane": "Jousting", "cytoplasm": ("Heraldry", "layers"), "sky": "Stalagmites"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Draco", "element": "Mass", "count": 2},
    {"species": "Salamander", "element": "Time", "count": 4},
    {"species": "Flittermouse", "element": "Charge", "count": 4},
    {"species": "Scarab", "element": "Space", "count": 2},
    {"species": "Fox", "element": "Mass", "count": 3},
]
HIVES = []
