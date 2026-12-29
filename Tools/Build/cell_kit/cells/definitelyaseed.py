"""A robbers' cave with the door shut, and somebody on the inside who has forgotten the word."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, box, eye, floor, limb, loose, stare, turned

KEY = "definitelyaseed"
SEED = 1543
NAME = "It Is Definitely a Seed"
DESCRIPTION = "A cave full of treasure. It has a stone door, and the door opens if you say the right word to it. The core is the door. He has been a door for a long time and he takes it seriously. There is a man in here. He knew the word when he came in. He had it all the way up the hill. He filled eleven sacks, and then he went to go home, and it had gone. It is a seed. He is quite sure about that. He has tried poppy. He has tried caraway, and mustard, and he has had a long go at pumpkin. The door says that he is not allowed to give hints. There are forty jars along the wall, and there is somebody in every one of them, and they have all got a hand over their mouth."
ORIGIN = {
    "maker": "gold, dust, and one small word",
    "today": "a cell will only open to the right word, and it will not tell you if you are getting warm",
    "needs": "a cave of treasure with a great round stone face for a door, and jars with eyes in them",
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


def door(w):
    """Not allowed to give hints."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.30 * e, 0.16, [(24, JADE, 38), (62, W.BLUE, 34), (94, GOLD, 28)], lid=0.40, colour=RUBY)
    w.part = "mouth"                                            # shut
    arc(w, FACE, UP, [(-0.30, -0.30), (0.30, -0.30)], 30, 34, GOLD, lift=506)
    for e in (-1, 1):
        arc(w, FACE, UP, [(e * 0.34, -0.22), (e * 0.34, -0.38)], 28, 34, GOLD, lift=506)
    w.part = "nose"
    limb(w, [FACE * 478 + UP * 60, FACE * 524 - UP * 20, FACE * 548 - UP * 80], 38, RUBY, 34, lambda t: 0.8 + 0.5 * t)
    w.part = "frame"                                            # a great round stone in a ring of studs
    for r, wide, team in ((548, 96, W.BLUE), (640, 70, GOLD)):
        many = int(math.tau * r / 84)
        for k in range(many):
            g = math.tau * (k + 0.5) / many
            o = side * math.cos(g) + UP * math.sin(g)
            w.plate(o * r - FACE * 60, FACE, o, (math.tau * r / many * 0.94, 74, wide * 0.92), team)
    for k in range(18):
        g = math.tau * k / 18
        o = side * math.cos(g) + UP * math.sin(g)
        ball(w, o * 548 + FACE * 6, 25, UP, JADE, 17, 10)
    w.part = "hinge"
    for y in (-1, 1):
        for j in range(3):
            w.plate(-side * (600 + 60 * j) + UP * 250 * y + FACE * 6, FACE, side, (84, 30, 56), JADE)


def man(w):
    """He had it all the way up the hill."""
    d = at(0, 2.30)
    c = d * 830 - UP * 60
    look = W.unit(-d + Z * 0.8)
    w.part = "man"
    somebody(w, c, look, JADE, 2.1, (0.75, 0.3), RUBY)
    p, f, u, s = loose(c, UP, look)
    w.part = "seed"                                             # poppy, caraway, mustard, pumpkin
    for k in range(4):
        q = p(40, 330, 0) + s * 84 * (2 * (k % 2) - 1) - u * 84 * (2 * (k // 2) - 1)
        ax = W.unit(u + s * 0.4 * (-1) ** k)
        limb(w, [q - ax * 52, q + ax * 52], (34, 24, 42, 30)[k], (GOLD, JADE, GOLD, JADE)[k], 20, lambda t: 0.25 + 1.0 * math.sin(math.pi * (0.06 + 0.8 * t)))
        for e in (-1, 1):                                       # not that one
            w.plate(q + f * (62 + 12 * e), f, W.unit(u + s * e), (15, 10, 140), RUBY)
    ledge(w, c, d, 194, None, 2, (-1, 2))
    w.part = "sack"
    for k in range(4):
        o = at(0, 2.80 + 0.17 * k)
        turned(w, o * (900 - 50 * (k % 2)) - UP * 330, UP, [(0, 46), (24, 66), (76, 60), (104, 24), (124, 40)], lambda t, q, k=k: W.BLUE if t > 0.72 else (RUBY, JADE)[k % 2], course=24, pane=30, thick=12)
        for n in range(9):
            g, r = n * 2.39996, 14 * math.sqrt(n)
            w.plate(o * (900 - 50 * (k % 2)) - UP * (198 + 0.2 * r) + X * r * math.cos(g) + Z * r * math.sin(g), UP, X, (22, 9, 22), GOLD)


def hoard(w):
    w.part = "jar"
    for k in range(13):                                         # there is somebody in every one of them
        lo = 0.72 - 0.285 * k
        d = at(0, lo)
        q = d * (910 - 60 * (k % 2)) - UP * (330 - 20 * (k % 2))
        h = 190 + 36 * math.sin(k * 2.2)
        team = (JADE, GOLD, RUBY)[k % 3]
        turned(w, q, UP, [(0, 46), (h * 0.25, 86), (h * 0.55, 92), (h * 0.86, 58), (h, 74)], lambda t, g, team=team: W.BLUE if 0.42 < t < 0.52 else team, course=32, pane=38, thick=14)
        look = W.unit(-d + Z * 0.35)
        s = np.cross(UP, look)
        up = 34 + 26 * math.sin(k * 1.9)
        c = q + UP * (h + up)
        ball(w, c, 44, UP, (RUBY, JADE, GOLD)[k % 3], 22, 11)
        for e in (-1, 1):
            m = W.unit(look + s * 0.36 * e + UP * 0.2)
            w.plate(c + m * 54, m, UP, (15, 10, 21), W.BLUE)
            w.plate(c + m * 65, m, UP, (7, 9, 10), RUBY if k % 3 else JADE)
        if k % 2:                                               # a hand over their mouth
            limb(w, [c + s * 46 - UP * 42 + look * 30, c + look * 60 - UP * 20 + s * 20], 12, (RUBY, JADE, GOLD)[k % 3], 20)
        ledge(w, q, d, 20, None, 1, (0, 1))
    w.part = "heap"                                             # eleven sacks, and it does not look any less
    for c0, n in ((at(-0.62, 3.75) * 900, 200), (at(-0.62, -1.75) * 900, 200), (at(-0.66, 1.15) * 900, 90)):
        flat = W.unit(np.array([c0[0], 0, c0[2]]))
        for k in range(n):
            r, g = 17 * math.sqrt(k), k * 2.39996
            q = c0 + X * r * math.cos(g) + Z * r * math.sin(g) + UP * (170 * math.exp(-(r / 120) ** 2) + 5 * math.sin(k))
            if 500 < np.linalg.norm(q) < 1090:
                w.plate(q, W.unit(UP + (X * math.cos(g) + Z * math.sin(g)) * 0.6 + X * 0.2 * math.sin(k * 3.0)), X, (29, 10, 29), GOLD)
    w.part = "lamp"
    for k in range(5):
        d = at(0.55, 0.9 - 1.15 * k)
        q = d * 860
        limb(w, [q + UP * 40, q + UP * (math.sqrt(max(0, 1110 ** 2 - q[0] ** 2 - q[2] ** 2)) - q[1])], 6, GOLD, 34)
        turned(w, q - UP * 44, UP, [(0, 12), (24, 48), (56, 40), (84, 12)], lambda t, g, k=k: (RUBY, JADE)[k % 2], course=22, pane=24, thick=10)


def build(w):
    door(w)
    man(w)
    hoard(w)
    rock(w, lambda d: d @ at(0.80, -0.6) > math.cos(0.22), rows=30, wide=150)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d @ FACE > -0.3 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.92, -0.92)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "nose", "frame", "hinge", "man", "seed", "jar", "sack", "lamp", "heap", "ledge", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 70, UP * 0, UP, 122),
    "door": eye(FACE * 1020 + UP * 40, UP * 0, UP, 104),
    "man": eye(X * 180 + Z * 970 + UP * 40, at(0.04, 2.30) * 840, UP, 92),
    "jars": eye(-X * 180 + Z * 970 - UP * 20, at(-0.12, 0.50) * 880, UP, 96),
    "round": eye(X * 620 + Z * 60 + UP * 100, X * 260 - Z * 900 - UP * 60, UP, 112),
    "back": eye(-X * 560 - Z * 420 + UP * 60, X * 500 - Z * 860 - UP * 160, UP, 112),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Brambles", "cytoplasm": ("Samara", "clumps"), "sky": "Murk"}
FLORA = [
    {"species": "Heliconia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "BirdOfParadise", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "TravellersPalm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Scarab", "element": "Mass", "count": 2},
    {"species": "Gecko", "element": "Time", "count": 4},
    {"species": "Macaw", "element": "Charge", "count": 4},
    {"species": "Ant", "element": "Space", "count": 4},
    {"species": "Cobra", "element": "Mass", "count": 2},
]
HIVES = []
