"""The inside of a matchbox, with a beetle in it, being looked after."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, box, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "notcalledkevin"
SEED = 1151
NAME = "He Might Not Be Called Kevin"
DESCRIPTION = "The inside of a matchbox. The core is a beetle. It has been here since playtime. There is grass, and a different kind of grass, and a bottle top of water, and a piece of ham. There are holes in the lid that were done with a compass. Every few minutes the roof slides open, and an eye as big as the sky looks in and says, hello, Kevin, and slides it shut again very gently. The beetle has no idea what any of this means. It did have somewhere to be. But it has never before been told good night, and the holes in the lid, when it is dark, are quite a lot like stars."
ORIGIN = {
    "maker": "a match factory, and a boy of six",
    "today": "a cell shuts nothing in for long; this one will be let out on Saturday",
    "needs": "a paper room with stars for a ceiling and an enormous eye at one end",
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
OPEN = W.unit(X * 0.55 + UP * 0.72 + Z * 0.42)                   # the end of the box that slides


def beetle(w):
    """It has never been called anything before."""
    side = np.cross(UP, FACE)
    w.part = "head"
    c = FACE * 540 + UP * 20
    ball(w, c, 168, FACE, RUBY, 46, 22, tall=0.86)
    w.part = "eye"
    for e in (-1, 1):
        q = c + side * e * 112 + UP * 84 + FACE * 74
        ball(w, q, 48, UP, W.BLUE, 25, 13)
        w.plate(q + W.unit(FACE + UP * 0.2) * 54, W.unit(FACE + UP * 0.2), UP, (25, 14, 30), RUBY)
    w.part = "jaw"
    for e in (-1, 1):
        limb(w, [c + FACE * 130 + side * e * 72 - UP * 46, c + FACE * 210 + side * e * 84 - UP * 56, c + FACE * 252 + side * e * 26 - UP * 58], 19, GOLD, 25, lambda t: 1.3 - 0.85 * t)
    w.part = "feeler"
    for e in (-1, 1):
        a = c + side * e * 60 + UP * 132 + FACE * 60
        limb(w, [a, a + UP * 150 + side * e * 60 + FACE * 40, a + UP * 250 + side * e * 210 + FACE * 90], 12, GOLD, 30)
        for j in range(3):
            q = a + UP * (262 - 10 * j) + side * e * (218 + 24 * j) + FACE * 92
            w.plate(q, FACE, W.unit(UP + side * e * (0.2 + 0.5 * j)), (17, 14, 56), JADE)
    w.part = "wing"                                             # the case is a good one. It has a line down the back
    for e in (-1, 1):
        for a in range(7):
            la = 1.25 - 0.235 * a
            many = max(2, int(round(math.pi * 490 * math.cos(la) / 76)))
            for k in range(many):
                g = (k + 0.5) / many
                lo = -math.pi / 2 + e * (0.06 + (math.pi - 0.62) * g)
                d = at(la, lo)
                if d @ FACE > 0.60:
                    continue
                w.plate(d * 488, d, UP, (math.pi * 490 * math.cos(la) / many * 0.90, 22, 106), GOLD if (a * 2 + k) % 5 == 0 else JADE)
    w.part = "leg"
    for e in (-1, 1):
        for k in range(3):
            d = W.unit(side * e + FACE * (0.62 - 0.62 * k) - UP * 0.30)
            a = d * 480
            b = d * 640 + UP * 96
            c2 = W.unit(d * np.array([1, 0, 1])) * 780 - UP * 250
            t = W.unit(d * np.array([1, 0, 1])) * 850 - UP * 420 + FACE * 40 * (1 - k)
            limb(w, [a, b, c2, t], 29, RUBY, 38, lambda x: 1.3 - 0.8 * x)
            for z in (-1, 1):
                w.rod([t, t - UP * 24 + side * e * 30 + FACE * 26 * z], 11, 10, 30, GOLD, normal=UP, fill=0.94)


def looker(w):
    """Hello, Kevin."""
    u = W.unit(np.cross(UP, OPEN))
    v = np.cross(OPEN, u)
    v = v if v[1] > 0 else -v
    w.part = "looker"
    c = OPEN * 1100
    for j, (r, team) in enumerate(((22, RUBY), (62, RUBY), (104, JADE), (146, JADE), (190, W.BLUE), (234, W.BLUE))):
        many = max(5, int(round(math.tau * r / 42)))
        for k in range(many):
            g = math.tau * (k + 0.5 * (j % 2)) / many
            o = u * math.cos(g) + v * math.sin(g)
            if abs(float(o @ v)) * r > 150:
                continue
            w.plate(c + o * r - OPEN * 0.0002 * (234 - r) ** 2, OPEN, o, (math.tau * r / many * 0.92, 19, 38), team)
    w.part = "lash"
    for e in (-1, 1):
        for k in range(-4, 5):
            q = c + u * 60 * k + v * e * (196 - 5.5 * k * k) - OPEN * 26
            w.plate(q, OPEN, W.unit(v * e + u * 0.10 * k), (22, 17, 66 if e > 0 else 40), GOLD)
    w.part = "slide"                                            # the edge of the tray, and the edge of the lid
    for e in (-1, 1):
        w.rod([W.unit(OPEN + v * e * 0.34 + u * x) * 1086 for x in np.linspace(-0.62, 0.62, 13)], 46, 36, 84, RUBY, normal=lambda q: W.unit(q), fill=0.95)
        w.rod([W.unit(OPEN + u * e * 0.66 + v * x) * 1086 for x in np.linspace(-0.34, 0.34, 7)], 46, 36, 76, RUBY, normal=lambda q: W.unit(q), fill=0.95)
    w.part = "finger"
    for k in range(3):
        a = W.unit(OPEN + u * (-0.36 + 0.13 * k) - v * 0.36) * 1120
        limb(w, [a, a - OPEN * 60 - v * 20, a - OPEN * 100 - v * 100], 44, GOLD, 32, lambda t: 1.08 - 0.24 * t)


def larder(w):
    """Everything a beetle could want, according to a boy."""
    w.part = "grass"
    for k in range(38):
        lo = math.tau * k / 38 + 0.05 * math.sin(k * 3)
        d = at(-0.86 + 0.12 * math.sin(k * 2.1), lo)
        if d @ Z > 0.52 and k % 2:
            continue
        a = d * 1070
        up = W.unit(UP * 0.95 - d * 0.35)
        bend = W.unit(np.cross(up, d)) * (1 if k % 2 else -1)
        h = 330 + 110 * math.sin(k * 1.3)
        if d @ Z > 0.45:
            h *= 0.55
        pts = [a + up * h * t + bend * 150 * t * t - d * 60 * t * t for t in np.linspace(0, 1, 7)]
        for j, (p0, p1) in enumerate(zip(pts, pts[1:])):
            w.plate((p0 + p1) / 2, W.unit(np.cross(bend, p1 - p0)), p1 - p0, (40 * (1 - j / 7.5), 11, float(np.linalg.norm(p1 - p0)) * 0.92), JADE if k % 4 else GOLD)
    w.part = "water"                                            # in a bottle top
    c = -X * 560 - UP * 640 + Z * 300
    for k in range(28):
        g = math.tau * k / 28
        o = X * math.cos(g) + Z * math.sin(g)
        w.plate(c + o * (150 if k % 2 else 138), W.unit(o + UP * -0.25), UP, (31, 17, 62), RUBY)
    for r, many in ((26, 6), (70, 12), (112, 18)):
        for k in range(many):
            g = math.tau * k / many
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(c + o * r - UP * 4, UP, o, (math.tau * r / many * 0.92, 12, 38), W.BLUE)
    w.part = "ham"
    c = X * 600 - UP * 590 + Z * 260
    p, f, u, s = loose(c, UP * 0.95 + X * -0.3, Z)
    for i in range(-3, 4):
        for j in range(-2, 3):
            if (i / 3.4) ** 2 + (j / 2.4) ** 2 > 1.08:
                continue
            w.plate(p(56 * i, 16 * math.sin(i * 1.1) + 12 * math.sin(j * 1.6), 56 * j), W.unit(u - f * 0.30 * math.cos(i * 1.1) - s * 0.3 * math.cos(j * 1.6)), f, (52, 17, 52), GOLD if (i / 3.4) ** 2 + (j / 2.4) ** 2 > 0.72 else RUBY)
    w.part = "match"                                            # one was left in, in the corner
    a, b = -X * 760 - Z * 420 - UP * 470, -X * 330 - Z * 860 + UP * 190
    w.rod([a, b], 38, 38, 74, GOLD, normal=X, fill=0.95)
    ball(w, b + W.unit(b - a) * 34, 48, W.unit(b - a), RUBY, 27, 14, tall=1.3)
    w.part = "label"                                            # so that everybody knows
    L = {"K": ("X..X", "X.X.", "XX..", "X.X.", "X..X"), "E": ("XXX", "X..", "XX.", "X..", "XXX"), "V": ("X.X", "X.X", "X.X", "X.X", ".X."), "I": ("X",) * 5, "N": ("X..X", "XX.X", "X.XX", "X..X", "X..X")}
    rows = tuple(".".join(L[ch][q] for ch in "KEVIN") for q in range(5))
    mosaic(w, on_wall(at(0.12, -1.0), 1084, W.unit(UP + X * 0.12)), rows, 40, {"X": RUBY}, thick=20, fill=0.95)


STARS = [at(0.52 + 0.17 * (k % 5), 2.40 * k + 0.3) for k in range(17)]


def build(w):
    beetle(w)
    looker(w)
    larder(w)
    stars = [d for d in STARS if d @ OPEN < 0.72]
    w.part = "hole"
    for k, d in enumerate(stars):                               # done with a compass
        w.ring(d * 1106, d, 62, 40, 22, 10, GOLD, fill=0.95)
        for j in range(6):
            a, b = W.tangent_pair(d)
            g = math.tau * j / 6
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(d * 1068 + o * 66, W.unit(o - d * 0.5), W.unit(-d + o * 0.6), (24, 11, 48), GOLD)
    wall(w, hole=lambda d: d @ OPEN > 0.945 or any(float(d @ q) > 0.9984 for q in stars), team=lambda d: RUBY if -0.30 < d[1] < -0.16 else W.BLUE)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d[1] < -0.42 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.5 and d[1] < -0.1:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.30, 0.05)[k % 2], math.tau * (k + 0.25) / 18)
        if d @ OPEN < 0.8:
            w.sow(d * 1105, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "jaw", "head", "feeler", "wing", "leg", "looker", "lash", "finger", "slide", "label", "hole", "water", "ham", "match", "grass")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 940 - X * 330 + UP * 160, UP * 40, UP, 110),
    "kevin": eye(FACE * 1050 + UP * 230, FACE * 200 + UP * 30, UP, 92),
    "looker": eye(-X * 330 + Z * 640 + UP * 230, OPEN * 1060, UP, 104),
    "larder": eye(Z * 820 - UP * 470 - X * 90, X * 580 + Z * 200 - UP * 560, UP, 100),
    "back": eye(-Z * 820 + UP * 520 + X * 160, UP * 20, UP, 100),
    "label": eye(at(0.16, -1.25) * 600, at(0.06, -1.05) * 1084, UP, 108),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Wicker", "cytoplasm": ("Splinter", "clumps"), "sky": "Starfield"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "FrostFlower", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.35},
]
FAUNA = [
    {"species": "Skunk", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
    {"species": "Hornet", "element": "Mass", "count": 3},
]
HIVES = []
