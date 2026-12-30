"""A mime who is stuck in a glass box, and an audience who are having a lovely evening."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, eye, floor, limb, loose, stare, turned

KEY = "whatawonderful"
SEED = 1901
NAME = "He Is Very Good, Isn't He"
DESCRIPTION = "He does the one with the wind. He does the one with the rope. Everybody has seen him do the box, and he comes to the end of it and climbs out, and there is a bow, and they all go home. This is the box. It is a real one. It came down on him on Tuesday in the middle of the wind. He has looked for the edges, and there are edges. He has knocked. They loved the knocking. He has pointed at the box, and at himself, and then at the door, and a woman in the second row laughed so much that she had to be taken outside. The core is the mime. He has never said a word on a stage in thirty-one years, and he does not think that he could start now. They are on their feet. They are throwing flowers. Every one of them lands on the lid."
ORIGIN = {
    "maker": "thirty-one years of practice",
    "today": "a thing pretended well enough can no longer ask for help",
    "needs": "a white-gloved face in a great glass box, palms flat on the panes, with rows of people clapping all round and roses on the lid",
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


HALF = 640.0


def mime(w):
    """He does not think that he could start now."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.31 * e, 0.12, ((22, RUBY, 42), (64, W.BLUE, 36), (92, JADE, 20)))
        for y, b in ((0.40, 0.085), (-0.20, 0.07)):              # the long points over and under
            for i in range(3):
                d = dirn(0.31 * e, y + (0.10 * i if y > 0 else -0.10 * i))
                w.plate(d * 480, d, UP, (40 - 12 * i, 20, 44), JADE)
        limb(w, [dirn(0.14 * e, 0.66) * 492, dirn(0.32 * e, 0.62) * 498, dirn(0.48 * e, 0.44) * 490], 13, RUBY, 38)
    arc(w, FACE, UP, [(-0.13, -0.40), (0, -0.34), (0.13, -0.40)], 44, 24, RUBY)
    arc(w, FACE, UP, [(-0.11, -0.47), (0, -0.50), (0.11, -0.47)], 34, 24, RUBY)
    w.part = "beret"
    turned(w, UP * 400 - Z * 60, W.unit(UP - Z * 0.24), [(0, 330), (40, 400), (84, 380), (120, 250), (132, 60)], lambda t, q: RUBY, course=56, pane=70, thick=20)
    limb(w, [UP * 520 - Z * 90, UP * 580 - Z * 104], 18, RUBY, 28)
    w.part = "stripe"
    for a in range(4):
        la = -0.78 - 0.20 * a
        n = int(math.tau * 482 * math.cos(la) / 58)
        for i in range(n):
            d = at(la, math.tau * i / n)
            w.plate(d * 478, d, W.unit(np.cross(UP, d)), (62, 20, math.tau * 480 * math.cos(la) / n * 0.95), JADE if a % 2 else W.BLUE)
    w.part = "hand"                                             # flat on the panes
    for e in (-1, 1):
        c = f * 560 + s * 395 * e - UP * 20
        limb(w, [s * 440 * e - UP * 215, s * 520 * e - UP * 200 + f * 210, c - UP * 112 - f * 4], 40, JADE, 40, lambda t: 1.1 - 0.25 * t)
        for i in range(2):
            for j in range(2):
                w.plate(c + s * (46 * i - 23) + UP * (46 * j - 60), f, UP, (44, 30, 44), GOLD)
        for i in range(4):
            x = -36 + 24 * i
            for j in range(3):
                w.plate(c + s * (x * 1.12 + x * 0.10 * j) + UP * (22 + 34 * j - 4 * abs(i - 1.5)), f, UP, (21, 26, 32), GOLD)
        for j in range(3):
            w.plate(c - s * e * (54 + 20 * j) + UP * (-44 + 22 * j), f, W.unit(-s * e + UP), (24, 26, 28), GOLD)


def glass(w):
    """He has looked for the edges, and there are edges."""
    w.part = "glass"
    H = HALF
    ax = (X, UP, Z)
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3
        for e in (-1, 1):
            for g in (-1, 1):
                for t in range(20):
                    q = ax[j] * H * e + ax[k] * H * g + ax[i] * H * (2 * (t + 0.5) / 20 - 1)
                    w.plate(q, W.unit(ax[j] * e + ax[k] * g), ax[i], (34, 22, H / 10 * 0.95), JADE)
    w.part = "shine"                                            # two strokes across a corner, which is how you draw glass
    for a, b in ((X, Z), (-X, Z), (Z, X), (Z, -X), (-Z, X), (-Z, -X)):
        for r, m in ((300, 5), (380, 3)):
            c = a * H * 0.985 + b * r * 0.92 + UP * r * 0.92
            go = W.unit(UP - b)
            for i in range(m):
                w.plate(c + go * 48 * (i - (m - 1) / 2), a, go, (14, 8, 45), W.BLUE)


def clapping(w):
    """They loved the knocking."""
    def person(c, look, team, other, k, up=UP):
        p, f, u, s = loose(c, up, look)
        w.part = "crowd"
        limb(w, [p(0, -70), p(0, -10), p(0, 44)], 34, team, 30, lambda t: 1.15 - 0.35 * t)
        h = p(2, 84)
        ball(w, h, 33, up, other, 20, 9)
        for e in (-1, 1):
            w.plate(h + f * 32 + s * 12 * e + u * 6, f, u, (8, 8, 11), RUBY if other != RUBY else JADE)
            limb(w, [p(0, 34, 36 * e), p(34, 14, 48 * e), p(62, 46 + 14 * math.sin(k), 14 * e)], 9, team, 26)
            w.plate(p(70, 58 + 14 * math.sin(k), 9 * e), s, u, (22, 10, 28), other)
        w.plate(h + f * 32 - u * 13, f, s, (9, 8, 18), RUBY if other != RUBY else JADE)
        if k % 4 == 1:
            turned(w, h + u * 26, u, [(0, 48), (5, 28), (34, 25), (37, 4)], lambda t, q: team, course=16, pane=24, thick=7)
        elif k % 4 == 2:
            for i in range(5):
                g = math.pi * i / 4
                w.plate(h + s * 34 * math.cos(g) + u * 34 * math.sin(g) - f * 6, W.unit(s * math.cos(g) + u * math.sin(g)), f, (22, 12, 44), team)
    k = 0
    for la, n, r in ((-0.44, 15, 1010), (-0.06, 17, 1050), (0.34, 15, 1030)):
        for i in range(n):
            lo = math.pi / 2 + math.tau * (i + 0.5) / n
            if abs(math.sin((lo - math.pi / 2) / 2)) < 0.15 or (la == -0.06 and abs(math.sin((lo - math.pi / 2) / 2)) < 0.24):
                continue
            d = at(la, lo)
            c = d * r
            team = (JADE, RUBY, GOLD)[(i + int(la * 10)) % 3]
            person(c, W.unit(-d + UP * d[1] + Z * 0.45), team, GOLD if team != GOLD else JADE, k)
            k += 1
    w.part = "row"
    for la, r in ((-0.44, 1010), (-0.06, 1050), (0.34, 1030)):
        y = math.sin(la) * r - 90
        q = math.cos(la) * r
        n = int(math.tau * q / 118)
        for i in range(n):
            lo = math.pi / 2 + math.tau * (i + 0.5) / n
            if abs(math.sin((lo - math.pi / 2) / 2)) < (0.21 if la == -0.06 else 0.12):
                continue
            o = at(0, lo)
            for j in (0, 1):
                w.plate(o * (q - 38 + 74 * j) + UP * y, UP, np.cross(UP, o), (70, 20, math.tau * q / n * 0.94), W.BLUE)


def flowers(w):
    """Every one of them lands on the lid."""
    w.part = "rose"
    for i in range(26):
        g = i * 2.39996
        r = 560 * math.sqrt((i + 0.6) / 26)
        c = UP * (HALF + 24) + X * r * math.cos(g) + Z * r * math.sin(g)
        o = X * math.cos(g * 3) + Z * math.sin(g * 3)
        limb(w, [c - o * 10, c - o * 120], 6, JADE, 38)
        ball(w, c + o * 14, 24, o, RUBY if i % 3 else GOLD, 15, 9)
        w.plate(c - o * 62 + np.cross(UP, o) * 20, UP, W.unit(np.cross(UP, o) - o * 0.4), (16, 7, 34), JADE)
    for i in range(9):                                          # and there are more on the way
        d = at(0.80 + 0.12 * math.sin(i * 2), math.tau * i / 9 + 0.35)
        c = d * 960
        o = W.unit(-d + UP * 0.5)
        limb(w, [c - o * 10, c - o * 110], 6, JADE, 38)
        ball(w, c + o * 14, 25, o, RUBY, 15, 9)


def hall(w):
    w.part = "wall"
    rows = 22
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(4, int(round(math.tau * math.cos(la) * WALL / 158)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            w.plate(d * (WALL + 10), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.92, 22, math.tau * math.cos(la) * WALL / n * 0.93), W.BLUE)


def build(w):
    mime(w)
    clapping(w)
    glass(w)
    flowers(w)
    hall(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.80, -0.86)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "beret", "hand", "stripe", "glass", "crowd", "rose", "shine", "row", "wall")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "crowd": eye(at(0.10, 1.15) * 860, at(-0.06, 0.30) * 1000, UP, 92),
    "lid": eye(Z * 500 + UP * 1000 + X * 200, UP * 640, UP, 100),
    "back": eye(X * 700 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "Puppetshow", "membrane": "Honeycomb", "cytoplasm": ("Confetti", "even"), "sky": "Curtainup"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Siskin", "element": "Mass", "count": 4},
    {"species": "Hopper", "element": "Time", "count": 4},
    {"species": "Hare", "element": "Charge", "count": 4},
    {"species": "Jerboa", "element": "Space", "count": 4},
    {"species": "Butterfly", "element": "Mass", "count": 3},
]
HIVES = []
