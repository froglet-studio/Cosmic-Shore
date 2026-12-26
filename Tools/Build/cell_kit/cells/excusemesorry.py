"""An eclipse, seen by everybody, and what the moon thinks about it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, seen, stare

KEY = "excusemesorry"
SEED = 2677
NAME = "He Will Be Out of the Way in a Minute"
DESCRIPTION = "He only wanted to get past. He was going along in the way that he does, and he looked round, and it was all quiet. The birds had stopped. Every single person that there is was looking at him. They were in fields, and on roofs, and in the road, and they had cardboard glasses on. The core is the moon. He is in front of the sun. He did not know. You cannot see it from where he is, it is just behind him and it is terribly warm, and he had thought that it was only that he was blushing. He has said sorry. He has said that he will be out of the way in a minute. And nobody was cross. They were crying, some of them. An old man had taken his hat off. Down on the ground, under all of the trees, there were hundreds of tiny suns with a bite out of them. He has gone a bit slower, just at the end. He thinks that it may have been for him."
ORIGIN = {
    "maker": "a very small moon in exactly the right place",
    "today": "sometimes the best thing that you ever do is get in the way",
    "needs": "a dark shy moon with a crown of white and gold streamers standing out all round it, one bright bead at its edge, little crescents over everything, and rows of people in cardboard glasses",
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

ZOOM = 0.74


def crown(w):
    """It is just behind him and it is terribly warm."""
    for i in range(116):                                        # the streamers, long ones by the middle and short ones at the ends
        g = math.tau * i / 116
        long = 0.34 + 0.62 * abs(math.cos(g)) ** 1.5 + 0.20 * math.sin(5 * g + 1) * math.sin(3 * g) + 0.16 * ((i * 37) % 7) / 6
        bend = 0.22 * math.sin(2 * g)
        n = max(3, int(long / 0.088))
        for k in range(n):
            t = (k + 0.5) / n
            r = 0.73 + long * t
            q = g + bend * t * t * 0.5
            x, y = r * math.cos(q), r * math.sin(q)
            p, one, right, up, look = seen(x, y, 1030 - 16 * (i % 2), zoom=ZOOM)
            if p[2] > 780:
                continue
            o = right * math.cos(q + bend * t) + up * math.sin(q + bend * t)
            w.part = "ray"
            w.plate(p, look, W.unit(o), (0.030 * (1.12 - 0.85 * t) * one, 12, long / n * 0.93 * one * np.linalg.norm(o)), GOLD if i % 4 else JADE)
    w.part = "flare"                                            # and little pink fires round the edge
    for k, g in enumerate((0.55, 1.35, 2.2, 3.5, 4.1, 5.2)):
        o = X * math.cos(g) + UP * math.sin(g)
        s = np.cross(Z, o)
        h = 74 + 26 * (k % 3)
        limb(w, [o * 462 - s * 48, o * (462 + h) - s * 40, o * (474 + h) + s * 26, o * 462 + s * 48], 11, RUBY, 24)
    w.part = "bead"                                             # the last bit of it, or the first
    o = W.unit(-X * math.cos(0.72) + UP * math.sin(0.72))
    ball(w, o * 520, 52, UP, GOLD, 27, 11)
    for i in range(12):
        g = math.tau * i / 12
        d = X * math.cos(g) + UP * math.sin(g)
        w.plate(o * 520 + d * (104 if i % 2 else 124), Z, d, (12, 9, 52 if i % 2 else 88), GOLD)


def crescents(w):
    """Hundreds of tiny suns with a bite out of them."""
    w.part = "crescent"
    n = 0
    for i, d in enumerate(W.fibonacci(230)):
        if d @ Z > 0.72 or d[1] > 0.80:
            continue
        x, y = -d[0] / max(0.05, 0.95 - d[2]) / ZOOM, d[1] / max(0.05, 0.95 - d[2]) / ZOOM
        if d[2] < -0.2 and math.hypot(x / 1.85, y / 1.25) < 1:
            continue
        a = W.unit(np.cross(UP, d))
        b = np.cross(d, a)
        r = 30 + 13 * (i % 4)
        for k in range(7):
            g = -0.9 + 1.8 * k / 6 + 2.4
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(d * 1068 + o * r, d, np.cross(d, o), (r * 0.42 * (1 - 0.72 * abs(k - 3) / 3) + 3, 11, r * 0.30), (GOLD, JADE, RUBY)[i % 3])
        n += 1


def people(w):
    """They had cardboard glasses on."""
    for r in range(3):
        for i in range(30 - 3 * r):
            g = math.tau * (i + 0.5 * (r % 2)) / (30 - 3 * r)
            la = -0.62 - 0.19 * r
            d = at(la, g)
            if d @ Z > 0.74:
                continue
            c = d * (965 - 10 * r)
            look = W.unit(UP * 0.9 - d * 0.7)
            s = W.unit(np.cross(UP, d))
            k = (i * 5 + r) % 4
            team = (JADE, RUBY, GOLD, JADE)[k]
            w.part = "person"
            ball(w, c, 42, UP, team, 26, 9)
            limb(w, [c - UP * 46, c - UP * 104], 30, (RUBY, GOLD, JADE, GOLD)[k], 30)
            v = np.cross(look, s)
            w.part = "glasses"
            for e in (-1, 1):
                w.plate(c + look * 47 + s * 19 * e, look, s, (24, 9, 31), W.BLUE)
                w.plate(c + look * 53 + s * 19 * e, look, s, (13, 8, 18), RUBY if team != RUBY else GOLD)
            if i % 7 == 3:                                      # an old man
                w.part = "hat"
                w.ring(c + UP * 10 + s * 78 - d * 20, UP, 30, 9, 26, 12, JADE if team != JADE else GOLD, fill=0.95)


def moon(w):
    """He only wanted to get past."""
    w.part = "face"
    for e in (-1, 1):                                           # he does not know where to look
        stare(w, Z, UP, 0.32 * e, 0.13, ((20, JADE, 36), (56, W.BLUE, 34), (80, GOLD, 14)))
        arc(w, Z, UP, [(0.14 * e, 0.53), (0.32 * e, 0.48), (0.50 * e, 0.34)], 22, 18, JADE)
        for a in range(-1, 2):                                  # only that he was blushing
            p, d = spot(Z, (0.60 + 0.075 * a) * e, -0.16 - 0.03 * abs(a), 474)
            w.plate(p, d, W.unit(UP + np.cross(UP, d) * 0.5), (18, 15, 62), GOLD)
    arc(w, Z, UP, [(-0.16, -0.31), (-0.05, -0.36), (0.07, -0.33), (0.17, -0.25)], 24, 18, JADE)
    w.part = "hole"
    for x, y, r in ((0.02, 0.86, 44), (-0.86, 0.42, 34), (0.80, -0.66, 40), (-0.52, -0.80, 48), (2.2, 0.3, 60), (3.0, -0.4, 74), (3.8, 0.5, 50), (4.2, -0.3, 40)):
        p, d = spot(Z, x, y, 470)
        w.ring(p, d, r, 17, 17, max(8, int(r / 4.4)), JADE, fill=0.94)


def build(w):
    moon(w)
    crown(w)
    people(w)
    crescents(w)
    wall(w, hole=lambda d: d @ Z > 0.76 or d[1] > -0.30, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "hole", "bead", "flare", "glasses", "person", "hat", "ray", "crescent")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Planets", "cytoplasm": ("Dust", "layers"), "sky": "Aurora"}
FLORA = [
    {"species": "FrostFlower", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Edelweiss", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "BarnOwl", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Firefly", "element": "Space", "count": 4},
    {"species": "Starling", "element": "Mass", "count": 3},
]
HIVES = []
