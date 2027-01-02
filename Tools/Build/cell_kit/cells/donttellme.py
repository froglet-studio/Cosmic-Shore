"""A rock tomb with a sphinx in it who has one riddle, and a queue of people who have heard it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "donttellme"
SEED = 1429
NAME = "No, Don't Tell Me"
DESCRIPTION = "A deep tomb in the rock, on the road to the city. Nobody may go by until they have answered the riddle. The core is the sphinx. She has the one riddle. It is a good one, about legs, and for a thousand years it did very nicely. But somebody got it, and he told his wife. Now there is a queue every morning, and all of them have their hands up. She has asked them to pretend. She does the voice, and she leaves a long pause, and she shuts one eye. What goes on four legs, she says. Man, says a child at the back. She is working on another. It is on the slab, crossed out. It is about an egg, and it is not very good. She had a nose when she started. She sold it."
ORIGIN = {
    "maker": "one good question, and too many people",
    "today": "a cell asks the same question at the door every time, and in the end everything learns the answer",
    "needs": "a queue winding down the wall with its hands up, striped cloth, and two great paws",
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


def ledge(w, c, o, down, team=None, wide=2, deep=(-1, 2)):
    """Somewhere to stand, `down` below c."""
    t = np.cross(UP, o)
    w.part = "ledge"
    for i in range(-wide, wide + 1):
        for j in range(deep[0], deep[1] + 1):
            w.plate(c - UP * down + t * 88 * i + o * 76 * j, UP, o, (82, 28, 70), team if team and (i + j) % 3 == 0 else W.BLUE)


def somebody(w, c, look, coat, size, up=(0, 0), hair=None):
    """A small person. `up` lifts the hands on each side, from 0 (down) to 1 (over the head)."""
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    limb(b, [p(0, -34), p(2, 10), p(2, 42)], 26, coat, 14, lambda t: 1.15 - 0.3 * t)
    ball(b, p(4, 72), 23, u, GOLD if coat != GOLD else JADE, 13, 10)
    for e, h in zip((-1, 1), up):
        limb(b, [p(4, 36, 24 * e), p(16, 20 + 40 * h, 50 * e), p(34, -6 + 110 * h, 52 * e)], 8, coat, 13)
        b.plate(p(27, 78, 9 * e), f, u, (5, 7, 8), RUBY)
        limb(b, [p(0, -40, 13 * e), p(4, -84, 14 * e)], 10, coat, 14)
    if hair:
        turned(b, p(0, 80), u, [(0, 27), (14, 22), (22, 5)], lambda t, q: hair, course=11, pane=13, thick=7)


def sphinx(w):
    """She has the one riddle."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    stare(w, FACE, UP, 0.32, 0.18, [(22, RUBY, 36), (58, W.BLUE, 34), (92, JADE, 30)])
    arc(w, FACE, UP, [(-0.48, 0.18), (-0.32, 0.12), (-0.16, 0.18)], 30, 32, JADE, lift=504)       # she shuts one eye
    for e in (-1, 1):
        arc(w, FACE, UP, [(e * 0.52, 0.18), (e * 0.66, 0.14), (e * 0.78, 0.04)], 26, 28, JADE, lift=500)
        arc(w, FACE, UP, [(e * 0.12, 0.44), (e * 0.32, 0.50), (e * 0.54, 0.42)], 28, 28, JADE, lift=502)
    w.part = "nose"                                             # she sold it
    for i, j in ((-1, 0), (0, 0), (1, 0), (0, 1), (-1, -1), (0, -1), (1, -1), (0, 2)):
        q, m = spot(FACE, 0.075 * i, -0.06 + 0.075 * j, 492)
        w.plate(q, W.unit(m + UP * 0.15 * i + side * 0.12 * j), UP, (33, 14, 33), RUBY)
    w.part = "mouth"
    arc(w, FACE, UP, [(x, -0.40 + 0.35 * x * x) for x in np.linspace(-0.26, 0.26, 6)], 34, 30, RUBY, lift=498)
    w.part = "cloth"
    for k in range(-13, 14):                                    # the striped cloth
        x = 0.125 * k
        o = UP * math.cos(x) + side * math.sin(x)
        for a in range(4):
            q = W.unit(o - FACE * (0.02 + 0.22 * a) + FACE * 0.24) * (506 + 6 * a)
            w.plate(q, W.unit(q), W.unit(np.cross(o, FACE)), (58, 22, 92), (JADE, GOLD)[a % 2])
    for e in (-1, 1):
        for a in range(11):
            wide = 2 + a // 3
            for i in range(wide):
                q = side * e * (508 + 62 * i) - UP * (20 + 48 * a) + FACE * (110 - 4 * a)
                w.plate(q, W.unit(FACE + side * 0.2 * e), UP, (59, 22, 45), (JADE, GOLD)[a % 2])
    limb(w, [FACE * 490 + UP * 330, FACE * 590 + UP * 400, FACE * 600 + UP * 500, FACE * 640 + UP * 530], 26, RUBY, 30, lambda t: 1.15 - 0.4 * t)
    w.part = "beard"
    limb(w, [FACE * 470 - UP * 340, FACE * 500 - UP * 460, FACE * 540 - UP * 580], 46, lambda k, n: JADE if k % 2 else GOLD, 34, lambda t: 0.9 + 0.2 * t)
    w.part = "paw"
    for e in (-1, 1):
        a = side * e * 300
        limb(w, [a - UP * 480 + FACE * 160, a * 1.1 - UP * 560 + FACE * 400, a * 1.15 - UP * 570 + FACE * 700], 92, GOLD, 44, lambda t: 1.1 - 0.15 * t)
        for j in (-1, 0, 1):
            ball(w, a * 1.15 - UP * 580 + FACE * 760 + side * 60 * j, 48, UP, GOLD, 28, 14)
            w.plate(a * 1.15 - UP * 600 + FACE * 818 + side * 60 * j, FACE, UP, (18, 24, 30), RUBY)


def queue(w):
    """All of them with their hands up."""
    for k in range(13):
        lo = 0.72 - 0.405 * k
        la = -0.16 + 0.040 * k
        o = at(0, lo)
        c = at(la, lo) * 890
        w.part = "queue"
        coat = (JADE, RUBY, JADE, RUBY)[k % 4]
        small = k == 11                                         # a child at the back
        somebody(w, c - UP * (30 if small else 0), W.unit(-o + Z * 0.3 + np.cross(UP, o) * 0.3), coat, 0.95 if small else 1.35, (1.05, 1.05) if small else ((1.05, 0) if k % 2 else (0, 1.05)), (GOLD, None, W.BLUE)[k % 3])
        w.part = "step"
        t = np.cross(UP, o)
        for i in range(-2, 3):
            for j in range(-1, 2):
                w.plate(c - UP * (128 if not small else 122) + t * 72 * i + o * 66 * j, UP, o, (69, 30, 63), W.BLUE if j else GOLD)


def tomb(w):
    w.part = "slab"                                             # crossed out
    d = at(-0.02, 2.36)
    n = W.unit(-d + UP * 0.15)
    s = W.unit(np.cross(UP, n))
    v = np.cross(n, s)
    c = d * 850 - UP * 30
    for i in range(-3, 4):
        for j in range(-4, 5):
            w.plate(c + s * 56 * i + v * 56 * j, n, v, (54, 26, 54), W.BLUE)
    for j in range(5):
        for i in range(-4, 5 - (j * 2) % 5):
            w.plate(c + n * 22 + s * 34 * i + v * (170 - 84 * j), n, v, (24 - 6 * ((i * 7 + j) % 3), 14, 24 + 8 * ((i * 3 + j) % 3)), JADE)
        limb(w, [c + n * 40 - s * 150 + v * (164 - 84 * j), c + n * 40 + s * 150 + v * (178 - 84 * j)], 7, RUBY, 34)
    ledge(w, c, W.unit(d * np.array([1, 0, 1])), 262, None, 2, (-1, 1))


def build(w):
    sphinx(w)
    queue(w)
    tomb(w)
    rock(w, lambda d: d[1] > 0.80 + 0.04 * math.sin(6 * math.atan2(d[2], d[0])))
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > 0.12 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.66, -0.62)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "mouth", "cloth", "beard", "paw", "queue", "slab", "step", "ledge", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + X * 20 + UP * 90, UP * 0, UP, 120),
    "sphinx": eye(FACE * 1020 + UP * 60, UP * 0, UP, 94),
    "queue": eye(X * 60 + Z * 1000 + UP * 60, at(-0.04, 0.45) * 880, UP, 92),
    "child": eye(X * 560 + Z * 60 + UP * 220, X * 100 - Z * 940 + UP * 60, UP, 112),
    "slab": eye(X * 160 + Z * 960 + UP * 40, at(-0.06, 2.36) * 850, UP, 84),
    "back": eye(-Z * 860 + X * 60 + UP * 160, UP * 0, UP, 118),
}
PARTS = {"nucleus": "Sphinx", "membrane": "Skulls", "cytoplasm": ("Tomb", "even"), "sky": "Window"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Lion", "element": "Mass", "count": 3},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Camel", "element": "Charge", "count": 4},
    {"species": "Scarab", "element": "Space", "count": 2},
    {"species": "Cobra", "element": "Mass", "count": 2},
]
HIVES = []
