"""A cave that is to let, with somebody showing two bears round it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, turned

KEY = "deepcupboard"
SEED = 2137
NAME = "It Has a Great Deal of Character"
DESCRIPTION = "The core is the agent. He has a bow tie, and a clipboard, and he does not say that it is damp. He says that it has its own water. It is a lovely light cave, at noon, if you stand just here. It is handy for the river. This would be the sleeping end, and that would be the other sleeping end. The bears have only come to look. She has asked about the roof. He has thought it best to begin with the floor. They would want it from October, and they are very quiet. She likes it. You can tell, because she has not said anything. He has gone to see whether a honey jar would go on the shelf. There is one thing, and the agent will come to it. He has been standing in front of it since they came in. It is a very small door, and there is a light on behind it, and somebody in there has put up a sign that says no bears."
ORIGIN = {
    "maker": "a cave with nobody in it, or so it says",
    "today": "damp is a word for people who do not want to sell you something",
    "needs": "a round agent with a bow tie and an enormous smile, two bears looking up at the roof, labels on everything, and a small door with a light on",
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


def agent(w):
    """He does not say that it is damp."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.30 * e, 0.18, ((22, RUBY, 42), (60, W.BLUE, 32), (84, JADE, 18)))
        limb(w, [dirn(0.12 * e, 0.46) * 490, dirn(0.30 * e, 0.58) * 498, dirn(0.50 * e, 0.50) * 488], 14, RUBY, 38)
    arc(w, FACE, UP, [(-0.44, -0.10), (-0.24, -0.33), (0, -0.40), (0.24, -0.33), (0.44, -0.10)], 24, 24, RUBY)
    for i in range(7):                                          # all of his teeth
        x = -0.30 + 0.10 * i
        d = dirn(x, -0.13 - 0.13 * (1 - (x / 0.34) ** 2))
        w.plate(d * 476, d, UP, (42, 16, 48), W.BLUE)
    for e in (-1, 1):
        limb(w, [dirn(0.03 * e, -0.02) * 506, dirn(0.16 * e, 0.0) * 512, dirn(0.27 * e, 0.06) * 500], 15, JADE, 30, lambda t: 1.2 - 0.8 * t)
    w.part = "tie"
    c = f * 470 - UP * 330
    for e in (-1, 1):
        for i in range(4):
            for j in range(-2, 3):
                if abs(j) > 0.8 + 0.7 * i:
                    continue
                w.plate(c + s * e * (44 + 40 * i) + UP * 34 * j, W.unit(f + s * 0.2 * e), UP, (38, 18, 32), JADE if (i + j) % 2 else GOLD)
    ball(w, c + f * 8, 34, UP, RUBY, 24, 9)
    w.part = "hat"
    turned(w, UP * 380 + f * 20, W.unit(UP + s * 0.14), [(0, 330), (12, 250), (14, 210), (110, 220), (128, 150)], lambda t, q: RUBY if t < 0.62 else JADE, course=46, pane=54, thick=16)
    w.part = "clipboard"
    a = s * 610 - UP * 130 + f * 210
    n = W.unit(f - s * 0.5 + UP * 0.2)
    b = W.unit(np.cross(UP, n))
    v = np.cross(n, b)
    for i in (-1, 0, 1):
        for j in (-2, -1, 0, 1, 2):
            w.plate(a + b * 50 * i + v * 46 * j, n, v, (48, 13, 44), JADE)
            if j < 2:
                w.plate(a + b * 46 * i + v * (42 * j - 4) + n * 14, n, b, (9, 7, 38 if i < 1 else 20), W.BLUE)
    limb(w, [a + v * 110 - b * 34 + n * 14, a + v * 110 + b * 34 + n * 14], 13, GOLD, 30)
    limb(w, [s * 440 - UP * 180, s * 530 - UP * 230 + f * 80, a - v * 40 - b * 70], 30, GOLD, 34)


def bear(w, c, look, team, k, up=0.5):
    p, f, u, s = loose(c, UP, look)
    q = lambda x, y, z=0.0: p(x * k, y * k, z * k)              # noqa: E731
    turned(w, q(0, -110), UP, [(0, 60 * k), (60 * k, 78 * k), (120 * k, 66 * k), (160 * k, 34 * k)], lambda t, a: team, course=36, pane=38, thick=11)
    h = q(10, 82)
    ball(w, h, 52 * k, UP, team, 27, 11)
    m = W.unit(f + u * up)
    limb(w, [h + m * 36 * k, h + m * 78 * k], 25 * k, GOLD if team != GOLD else JADE, 22, lambda t: 1.1 - 0.3 * t)
    ball(w, h + m * 84 * k + u * 8 * k, 12 * k, UP, W.BLUE, 11, 7)
    for e in (-1, 1):
        ball(w, h + u * 42 * k + s * 40 * k * e, 19 * k, UP, team, 15, 8)
        w.plate(h + W.unit(m + s * 0.45 * e + u * 0.35) * 54 * k, W.unit(m + s * 0.45 * e + u * 0.35), UP, (11 * k, 9, 13 * k), RUBY if team != RUBY else GOLD)
        limb(w, [q(0, -112, 36 * e), q(10, -150, 38 * e), q(40, -152, 38 * e)], 21 * k, team, 28)
    return q, f, u, s, h


def bears(w):
    """She has not said anything."""
    def spot(la, lo, r):
        c = at(la, lo) * r
        return c, W.unit(-c * np.array([1, 0, 1]) + Z * 460)
    w.part = "bear"
    q, f, u, s, h = bear(w, *spot(-0.08, 0.56, 840), RUBY, 1.25, 0.7)      # she has asked about the roof
    turned(w, h + u * 50, UP, [(0, 74), (8, 40), (44, 38), (50, 8)], lambda t, a: GOLD, course=24, pane=30, thick=8)
    for i in range(3):
        ball(w, h + u * 66 + f * 44 + s * (22 * i - 22), 13, UP, JADE, 11, 7)
    limb(w, [q(0, 26, 58), q(30, -6, 74), q(50, -36, 50)], 21, RUBY, 28)
    limb(w, [q(0, 26, -58), q(30, -6, -74), q(50, -36, -50)], 21, RUBY, 28)
    turned(w, q(56, -84, 0), UP, [(0, 30), (52, 38)], lambda t, a: GOLD, course=24, pane=26, thick=8)
    q, f, u, s, h = bear(w, *spot(-0.52, 0.92, 850), JADE, 1.1, 0.1)
    limb(w, [q(0, 26, 58), q(20, 70, 80), q(30, 130, 70)], 19, JADE, 28)
    limb(w, [q(0, 26, -58), q(30, -4, -70), q(54, -20, -40)], 19, JADE, 28)
    j = q(32, 156, 66)                                          # whether a honey jar would go on the shelf
    turned(w, j, UP, [(0, 28), (14, 38), (44, 38), (56, 28), (66, 32)], lambda t, a: GOLD if t < 0.8 else RUBY, course=18, pane=24, thick=8)


def label(w, c, team):
    """It says shelf."""
    n = W.unit(-c * np.array([1, 0.3, 1]) + Z * 420)
    s = W.unit(np.cross(UP, n))
    u = np.cross(n, s)
    limb(w, [c + u * 60, c + u * 130], 4, W.BLUE, 26)
    for i in range(-2, 3):
        for j in (-1, 0, 1):
            w.plate(c + s * 38 * i + u * 34 * j, n, s, (32, 9, 36), team)
    for i in range(-2, 3):
        w.plate(c + s * 34 * i + n * 11, n, u, (9, 7, 26 + 8 * (i % 2)), W.BLUE)


def cave_(w):
    """This would be the sleeping end."""
    w.part = "label"
    for i, (la, lo) in enumerate(((0.46, 0.62), (0.56, 2.32), (-0.72, 2.28), (0.30, 3.72), (0.10, 4.71), (0.34, 5.66))):
        label(w, at(la, lo) * 900, (GOLD, JADE, RUBY)[i % 3])
    w.part = "shelf"
    for la, lo in ((-0.05, 1.06), (0.02, 3.8), (-0.30, 5.5)):
        d = at(la, lo)
        s = W.unit(np.cross(UP, d))
        for i in range(-2, 3):
            w.plate(d * 1010 + s * 60 * i, UP, s, (110, 20, 57), W.BLUE)
    w.part = "drip"                                             # it has its own water
    for i, (la, lo) in enumerate(((0.95, 0.9), (1.0, 2.3), (0.9, 3.9), (0.95, 5.3), (0.80, 1.9))):
        d = at(la, lo)
        limb(w, [d * 1080, d * 1080 - UP * 120, d * 1080 - UP * 210], 40, W.BLUE, 34, lambda t: 1.2 - 1.0 * t)
        for k in range(3):
            q = d * 1080 - UP * (250 + 90 * k)
            if np.linalg.norm(q) > 560:
                turned(w, q, UP, [(-12, 5), (0, 14), (14, 11), (36, 3)], lambda t, a: JADE, course=13, pane=13, thick=5)
    w.part = "door"                                             # there is one thing
    c = at(-0.08, 2.64) * 1000
    n = W.unit(-c * np.array([1, 0, 1]) + Z * 380)
    s = np.cross(UP, n)
    for i in range(-2, 3):
        for j in range(6):
            if j == 5 and abs(i) == 2:
                continue
            lit = abs(i) < 2 and j in (3, 4)
            w.plate(c + s * 40 * i + UP * (44 * j - 120), n, UP, (38, 14, 42), GOLD if lit else RUBY)
    P = [c + s * 118 * x + UP * y + n * 6 for x, y in ((-1, -146), (-1, 60), (-0.72, 130), (0, 158), (0.72, 130), (1, 60), (1, -146))]
    limb(w, P, 15, JADE, 36)
    ball(w, c + s * 62 - UP * 40 + n * 18, 11, UP, GOLD, 10, 6)
    a = c + s * 190 - UP * 30 + n * 30                          # it says no bears
    ball(w, a, 34, UP, JADE, 20, 9)
    for e in (-1, 1):
        ball(w, a + UP * 30 + s * 26 * e, 13, UP, JADE, 11, 7)
    w.ring(a + n * 42, n, 60, 24, 12, 15, RUBY, fill=0.95)
    w.plate(a + n * 46, n, W.unit(UP + s), (15, 10, 116), RUBY)
    limb(w, [a - UP * 70, a - UP * 170], 8, GOLD, 32)


def build(w):
    agent(w)
    bears(w)
    cave_(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.3 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.60, -1.10)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "tie", "hat", "clipboard", "bear", "door", "label", "drip", "shelf", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "bears": eye(Z * 940 - UP * 120, at(-0.24, 0.72) * 850, UP, 88),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
    "door": eye(Z * 860 - X * 160, at(-0.08, 2.64) * 1000, UP, 84),
}
PARTS = {"nucleus": "Igloo", "membrane": "Bottles", "cytoplasm": ("Mouse", "layers"), "sky": "Stalagmites"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Bear", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Weevil", "element": "Space", "count": 4},
    {"species": "Tumbleweed", "element": "Mass", "count": 3},
]
HIVES = []
