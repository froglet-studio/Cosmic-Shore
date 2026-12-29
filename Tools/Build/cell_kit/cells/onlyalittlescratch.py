"""A tomato that is not a tomato, in the bottom of a sewing box, with all of the pins in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, box, eye, floor, limb, stare, turned

KEY = "onlyalittlescratch"
SEED = 2671
NAME = "It Does Not Hurt If You Do Not Look"
DESCRIPTION = "She has had it for forty years. It was made to look like a tomato. Nobody knows why, but they all are. The core has sixty-one pins in it, and four needles, and a badge. It has been very brave. It does not hurt if you do not look. The first one was the worst, and then you get so that you know them. The blue one is for hems. That bent one was a zip. There was one that went in for a wedding dress, in the middle of the night, by a girl who was crying, and it held as hard as it could until the morning, and it was all right in the end, there are photographs. Every time that one comes out there is a small moment when it is lighter. And then it goes in again somewhere else. She always says sorry. She does not know that she says it. The pins do not say anything, but they do have very nice heads."
ORIGIN = {
    "maker": "a needle, and a very patient tomato",
    "today": "something has to be soft, or nothing would stay up",
    "needs": "a round red cushion in slices with a leaf on top, stuck all over with pins as long as streets that have bright round heads, between hanging spools of thread",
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


def pins(w):
    """You get so that you know them."""
    taken = []
    ways = []
    for i in range(94):
        y = 1 - 2 * (i + 0.5) / 94
        g = i * 2.399963 + 0.4 * math.sin(i * 1.7)
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        if d @ Z > 0.66 or d[1] > 0.90:
            continue
        ways.append(d)
    for i, d in enumerate(ways):
        a, b = W.tangent_pair(d)
        o = W.unit(d + a * 0.26 * math.sin(i * 2.7) + b * 0.26 * math.cos(i * 1.9))
        long = 210 + 330 * ((i * 7) % 11) / 10
        end = d * 432 + o * long
        if any(np.linalg.norm(end - q) < 92 for q in taken) or np.linalg.norm(end) > 1080:
            long *= 0.72
            end = d * 432 + o * long
        taken.append(end)
        w.part = "pin"
        if i == 23:                                             # that one was a zip
            limb(w, [d * 432, d * 432 + o * long * 0.5, d * 432 + o * long * 0.72 + a * 110], 6, JADE, 38)
            end = d * 432 + o * long * 0.72 + a * 110
        else:
            limb(w, [d * 432, end], 6, W.BLUE, 48)
        w.part = "head"
        ball(w, end, 36 + 10 * (i % 3), o, (RUBY, GOLD, JADE)[i % 3], 24, 10)


def needles(w):
    """And four needles, and a badge."""
    w.part = "needle"
    for d, turn, long in ((W.unit(-X * 0.78 + UP * 0.62 + Z * 0.34), 0.3, 560), (W.unit(X * 0.86 + UP * 0.30 + Z * 0.52), -0.4, 520), (W.unit(X * 0.6 - UP * 0.70 + Z * 0.40), 0.2, 500), (W.unit(-X * 0.80 - UP * 0.42 + Z * 0.46), 0.5, 500)):
        a, b = W.tangent_pair(d)
        o = W.unit(d + a * turn * 0.5)
        limb(w, [d * 432, d * 432 + o * long * 0.72], 10, JADE, 42, lambda t: 0.7 + 0.6 * t)
        s = W.unit(np.cross(o, Z))
        q = d * 432 + o * long
        for e in (-1, 1):                                       # with an eye, and something in it
            limb(w, [q - o * long * 0.27, q - o * 70 + s * 24 * e, q + s * 24 * e, q + o * 40], 8, JADE, 30)
        way = [q + s * -150 - o * 130, q - s * 60 - o * 36, q, q + s * 70 - o * 60 + b * 20, q + s * 150 - o * 170, q + s * 120 - o * 290]
        way = [p if np.linalg.norm(p) < 1120 else p * 1120 / np.linalg.norm(p) for p in way]
        limb(w, way, 7, GOLD, 30)


def threads(w):
    """Between hanging spools."""
    w.part = "spool"
    for k in range(11):
        g = 0.55 + math.tau * k / 11 * 0.93
        la = (0.52, -0.46, 0.05)[k % 3]
        d = at(la, math.pi / 2 + 0.95 + (math.tau - 1.9) * (k + 0.5) / 11)
        c = d * 1010
        ax = W.unit(UP + np.cross(UP, d) * (0.5 if k % 2 else -0.4))
        team = (JADE, RUBY, GOLD)[k % 3]
        turned(w, c - ax * 104, ax, [(0, 44), (2, 82), (24, 78), (30, 58), (178, 58), (184, 78), (206, 82), (208, 44)], lambda t, a: W.BLUE if t < 0.27 or t > 0.73 else team, 19, 32, 11)


def tomato(w):
    """Nobody knows why, but they all are."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.33 * e, 0.10, ((22, JADE, 38), (60, W.BLUE, 34), (84, GOLD, 16)), lid=0.0, colour=RUBY)
        arc(w, Z, UP, [(0.13 * e, 0.36), (0.33 * e, 0.47), (0.53 * e, 0.42)], 24, 18, GOLD)
    arc(w, Z, UP, [(-0.24, -0.33), (-0.12, -0.29), (0.0, -0.33), (0.12, -0.29), (0.24, -0.33)], 24, 18, GOLD)
    w.part = "seam"
    for k in range(8):                                          # it is in eight slices
        g = math.tau * (k + 0.5) / 8 + math.pi / 2
        for i in range(24):
            la = -1.35 + 2.7 * (i + 0.5) / 24
            d = at(la, g)
            if not (d @ Z > 0.72 and abs(d[1]) < 0.62):
                w.plate(d * 470, d, W.unit(UP - d * d[1]), (15, 14, 47), JADE)
    w.part = "leaf"
    for k in range(6):
        g = math.tau * k / 6 + 0.3
        for i in range(5):
            la = 1.36 - 0.13 * i
            d = at(la, g)
            w.plate(d * (484 + 10 * i), W.unit(d + UP * 0.15 * i), W.unit(np.cross(UP, d)), (56, 14, (66, 92, 84, 56, 24)[i]), JADE)
    limb(w, [UP * 470, UP * 540, UP * 590 + X * 36], 22, JADE, 26)
    w.part = "badge"                                            # it came first at something
    p, d = spot(Z, 0.86, -0.36, 486)
    a, b = np.cross(UP, d), W.unit(UP - d * d[1])
    w.ring(p, d, 44, 20, 16, 13, GOLD, fill=0.95)
    for i in (-1, 0, 1):
        w.plate(p + b * 22 * i, d, a, (21, 14, 58 if i == 0 else 42), RUBY)
    for e in (-1, 1):
        w.plate(p - b * 82 + a * 20 * e, d, W.unit(b - a * e * 0.3), (22, 10, 56), RUBY)


def build(w):
    tomato(w)
    needles(w)
    pins(w)
    threads(w)
    wall(w, hole=lambda d: d @ Z > 0.78, rows=30, wide=160, team=lambda d: W.BLUE)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: RUBY if d @ Z > 0.0 else JADE if d[1] > 0 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "badge", "leaf", "seam", "needle", "head", "pin", "spool")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Cone", "membrane": "Fangs", "cytoplasm": ("Burr", "clumps"), "sky": "Hearth"}
FLORA = [
    {"species": "Cholla", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "PricklyPear", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Sundew", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Porcupine", "element": "Mass", "count": 2},
    {"species": "Hedgehog", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Weaver", "element": "Space", "count": 4},
    {"species": "Earwig", "element": "Mass", "count": 3},
]
HIVES = []
