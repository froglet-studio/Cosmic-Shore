"""A roulette wheel, going round, with a good deal of money on it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, seen, stare

KEY = "hasnotdecided"
SEED = 2657
NAME = "It Has Not Decided"
DESCRIPTION = "They have all gone quiet. It was very loud a moment ago. There is a man who has put his watch on red. There is a lady who always has the seventeen, because of a dog that she had. There is a very young man with somebody else's wages, and he has shut his eyes. The core is the ball. It is ivory, and it is about the size of a pea, and it did not ask for this. It goes the one way and the wheel goes the other, and everything goes past, red, black, red, black, and all of the faces, and all of them want something. It has never understood why they shout at it. They seem to think that it knows. It would go in all of them if it could. It is slowing down now. It always feels sorry about this part. There is one green one. Nobody has put anything on the green one. It does look nice and quiet in there."
ORIGIN = {
    "maker": "a croupier who has seen it all, and a great many people who have not",
    "today": "luck is only a ball that would rather not say",
    "needs": "a great wheel of red and black pockets with one green, gold spokes, towers of chips at the corners, and the long path of the ball winding in towards it",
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

ZOOM = 0.56
SPIN = 0.16


def wheel(w):
    """Red, black, red, black."""
    slots = 37
    for k in range(5):
        r = 1.03 + 0.105 * k
        for i in range(slots * (1 if k < 1 else 2)):
            m = slots * (1 if k < 1 else 2)
            g = SPIN + math.tau * (i + 0.5) / m
            s = i if k < 1 else i // 2
            team = GOLD if s == 0 else (RUBY, JADE)[s % 2]
            p, one, right, up, look = seen(r * math.cos(g), r * math.sin(g), 1040 - 12 * k, zoom=ZOOM)
            if p[2] > 800:
                continue
            o = -right * math.sin(g) + up * math.cos(g)
            w.part = "zero" if s == 0 else "pocket"
            w.plate(p, look, W.unit(o), (0.097 * one, 14, math.tau * r / m * 0.86 * one * np.linalg.norm(o)), W.BLUE if k == 3 and s else team)
    for i in range(slots):                                      # the little walls
        g = SPIN + math.tau * i / slots
        for k in range(3):
            r = 1.00 + 0.11 * k
            p, one, right, up, look = seen(r * math.cos(g), r * math.sin(g), 1012, zoom=ZOOM)
            w.part = "fret"
            w.plate(p, look, W.unit(right * math.cos(g) + up * math.sin(g)), (0.016 * one, 36, 0.104 * one), GOLD)
    for r, wide, team, n, deep in ((1.575, 0.05, GOLD, 74, 985), (1.70, 0.17, W.BLUE, 60, 1000), (1.90, 0.17, W.BLUE, 66, 990), (2.04, 0.06, GOLD, 80, 970)):
        for i in range(n):
            g = math.tau * (i + 0.5) / n
            p, one, right, up, look = seen(r * math.cos(g), r * math.sin(g), deep, zoom=ZOOM)
            if p[2] < 800:
                o = -right * math.sin(g) + up * math.cos(g)
                w.part = "rim" if team == GOLD else "track"
                w.plate(p, look, W.unit(o), (wide * one, 14, math.tau * r / n * 0.93 * one * np.linalg.norm(o)), team)
    w.part = "stud"                                             # what it bounces off
    for i in range(8):
        g = math.tau * (i + 0.5) / 8
        p, one, right, up, look = seen(1.80 * math.cos(g), 1.80 * math.sin(g), 950, zoom=ZOOM)
        if p[2] < 800:
            for a in range(-1, 2):
                for b in range(-1, 2):
                    if abs(a) + abs(b) < 2:
                        w.plate(p + (W.unit(right) * a + W.unit(up) * b) * 0.052 * one, look, W.unit(right + up), (0.05 * one, 16, 0.05 * one), RUBY if i % 2 else JADE)


def path(w):
    """It is slowing down now."""
    w.part = "path"
    for i in range(64):
        t = i / 63
        g = 1.05 + 1.62 * math.tau * t
        r = 1.86 - 0.18 * t - (0.10 * abs(math.sin(8 * t * math.pi)) if t > 0.66 else 0) - 0.36 * max(0, t - 0.8)
        p, one, right, up, look = seen(r * math.cos(g), r * math.sin(g), 905, zoom=ZOOM)
        if p[2] < 700:
            o = -right * math.sin(g) + up * math.cos(g)
            w.plate(p, look, W.unit(o), ((0.018 + 0.028 * t) * one, 12, 0.085 * one), W.BLUE if i % 2 else JADE)


def spokes(w):
    """The brass bit in the middle, that somebody has to polish."""
    w.part = "spoke"
    for k in range(4):
        g = SPIN + math.pi / 4 + math.pi / 2 * k
        o = X * math.cos(g) + UP * math.sin(g)
        limb(w, [o * 455 - Z * 210, o * 560 - Z * 250, o * 640 - Z * 290], 24, GOLD, 32, lambda t: 1.1 - 0.4 * t)
        ball(w, o * 668 - Z * 300, 38, UP, GOLD, 24, 10)


def chips(w):
    """Somebody else's wages."""
    for k, (x, y, z, n) in enumerate(((-560, -540, 330, 7), (-690, -470, 230, 4), (560, -540, 330, 5), (690, -470, 230, 9), (450, -600, 440, 3), (-450, -600, 440, 4))):
        for i in range(n):
            c = np.array([x + 5 * math.sin(3 * i + k), y - 90 + 27 * i, z + 5 * math.cos(5 * i)], float)
            w.part = "chip"
            team = (RUBY, GOLD, JADE)[(k + i // 3) % 3]
            w.ring(c, UP, 54, 23, 14, 14, lambda j: team, fill=0.92) if False else None
            for j in range(12):
                g = math.tau * j / 12
                o = X * math.cos(g) + Z * math.sin(g)
                w.plate(c + o * 50, o, UP, (25, 13, 23), W.BLUE if j % 4 == 0 else team)
        for j in range(-1, 2):
            w.plate(c + UP * 9 + X * 28 * j, UP, X, (70 if j == 0 else 48, 8, 26), team)


def ivory(w):
    """It did not ask for this."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.33 * e, 0.12, ((22, RUBY, 38), (60, W.BLUE, 34), (84, GOLD, 16)))
        arc(w, Z, UP, [(0.14 * e, 0.52), (0.33 * e, 0.45), (0.50 * e, 0.32)], 22, 18, RUBY)
    arc(w, Z, UP, [(-0.18, -0.36), (-0.06, -0.31), (0.06, -0.36), (0.18, -0.30)], 24, 18, RUBY)


def build(w):
    ivory(w)
    chips(w)
    spokes(w)
    path(w)
    wheel(w)
    wall(w, hole=lambda d: d @ Z > 0.74 or -d @ Z > 0.45, rows=30, wide=160)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ Z > -0.2 else RUBY if d[1] > 0 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "chip", "spoke", "path", "stud", "zero", "fret", "rim", "pocket")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Suits", "cytoplasm": ("Onewheel", "clumps"), "sky": "Leavingtown"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.0},
    {"species": "Trumpet", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Fox", "element": "Mass", "count": 4},
    {"species": "PeacockSpider", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Hare", "element": "Space", "count": 4},
    {"species": "Firefly", "element": "Mass", "count": 3},
]
HIVES = []
