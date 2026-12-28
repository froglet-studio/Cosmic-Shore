"""A picture to paint by numbers, on the third wet day of a holiday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, box, eye, floor, limb, loose, picture, stare, turned

KEY = "notenoughofnine"
SEED = 2707
NAME = "There Is Not Enough of Number Nine"
DESCRIPTION = "It is going to be a harbour. It says so on the box. There are eleven small pots, and every bit of the picture has a number in it, and you only have to do as you are told. He has done all of the ones, because the ones were big. He has done most of the threes. He went over the line once and he has made it into a bird. The core is the sun. It is a number nine. It is the most important bit of the whole thing, everybody can see that, and it is right in the middle. He has left it until last. And he has looked in the nine, and there is about as much as you would get on a pea. He used it all on a boat. He is seven. He is looking at the four, which is there, and is nearly full, and he is looking at the box. It does not say that you can. It does not say that you can not. The sun thinks that it would look very well in purple."
ORIGIN = {
    "maker": "a box from the shop by the beach, and rain",
    "today": "somebody has to be the first person to paint the sun the wrong colour",
    "needs": "a harbour picture all in pieces like a broken plate, half of them filled in and half still only lines with a small number, a paintbrush, little pots, and the core for a sun with nothing on it yet",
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

ZOOM = 0.70
PIECES = []
for _k in range(150):
    _r = 0.62 + 2.1 * math.sqrt((_k + 0.5) / 150)
    PIECES.append((_r * math.cos(2.399963 * _k + 0.3) * 1.05, _r * math.sin(2.399963 * _k + 0.3) * 0.85))
PLACE = np.array(PIECES)
DIGIT = {"1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001", "5": "111100111001111", "7": "111001010010010"}


def subject(x, y):
    """It is going to be a harbour. Gives (which thing, its team)."""
    for cx, cy, k, sail in ((-1.05, -0.36, 1.0, RUBY), (1.18, -0.30, 1.15, GOLD), (0.28, -0.98, 1.1, RUBY)):
        a, b = (x - cx) / k, (y - cy) / k
        if -0.20 < b < -0.04 and abs(a) < 0.40 + 0.9 * b + 0.06:
            return "hull%d" % int(cx * 9), GOLD if sail == RUBY else RUBY
        for e, h, wide in ((1, 0.62, 0.36), (-1, 0.48, 0.28)):
            t = b / h
            if 0 <= t < 1 and 0.03 < a * e < wide * (1 - t):
                return "sail%d%d" % (int(cx * 9), e), sail if e > 0 else JADE
    if y > 0.06 and x < -1.18 and math.hypot(x + 1.72, y - 0.0) < 0.72 + 0.03 * math.sin(9 * y):
        return "hill", JADE
    if 0.02 < y < 0.86 - 0.0 and abs(x - 1.66) < 0.11 - 0.03 * y:
        return ("band%d" % int(y / 0.17)), (RUBY, W.BLUE)[int(y / 0.17) % 2]
    if 0.86 <= y < 1.02 and abs(x - 1.66) < 0.12:
        return "light", GOLD
    return ("sea", JADE) if y < 0.02 else ("sky", RUBY)


def paint(x, y):
    """You only have to do as you are told."""
    d = np.hypot(PLACE[:, 0] - x, PLACE[:, 1] - y)
    i = int(np.argmin(d))
    d2 = np.partition(d, 1)[1]
    what, team = subject(x, y)
    same = all(subject(x + a, y + b)[0] == what for a, b in ((0.030, 0), (0, 0.030)))
    if d2 - d[i] < 0.034 and what in ("sea", "sky", "hill") or not same:
        return "line", W.BLUE, 0.0, (0.55, 1.0)
    if what == "sea":
        done, team = (i * 7) % 5 < 2, (JADE, W.BLUE, JADE)[i % 3]
    elif what == "sky":
        done, team = (i * 5) % 7 < 2, (RUBY, W.BLUE, GOLD)[i % 3]
    else:
        done = (len(what) + i * 0 + int(abs(x) * 0)) % 9 != 0 and what != "sail101"
    if done:
        return "paint", team
    if what in ("sea", "sky"):                                  # and the rest still have their number in
        a, b = (x - PLACE[i][0]) / 0.046 + 1.5, 2.5 - (y - PLACE[i][1]) / 0.046
        if 0 <= a < 3 and 0 <= b < 5 and DIGIT["123457"[i % 6]][int(b) * 3 + int(a)] == "1":
            return "number", GOLD if what == "sea" else JADE
    return None


def brush(w):
    """He is looking at the four."""
    p, f, u, s = loose(X * -520 + UP * 390 + Z * 420, W.unit(-X * 0.72 + UP * 0.62 + Z * 0.10), Z)
    w.part = "brush"
    turned(w, p(0, -130), u, [(0, 3), (40, 24), (84, 27)], lambda t, a: RUBY, 22, 18, 9)
    turned(w, p(0, -42), u, [(0, 26), (70, 22)], lambda t, a: JADE, 22, 18, 9)
    limb(w, [p(0, 34), p(0, 180), p(0, 380)], 19, GOLD, 34, lambda t: 1.2 - 0.7 * t)
    w.part = "pot"
    for k in range(7):
        c = np.array([-480 + 160 * k, -640.0 - 26 * abs(k - 3) * 0, 330.0 + 26 * (3 - abs(k - 3))])
        turned(w, c, UP, [(0, 40), (4, 56), (72, 60)], lambda t, a: W.BLUE if t < 0.85 else JADE, 24, 24, 9)
        for i in (-1, 0, 1):
            w.plate(c + UP * (54 if k != 3 else 14) + X * 32 * i, UP, Z, (30, 10, 94 if i == 0 else 66), (JADE, RUBY, JADE, GOLD, RUBY, JADE, GOLD)[k]) if k != 3 or i == 0 else None


def sun(w):
    """It is a number nine."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.34 * e, 0.12, ((20, RUBY, 36), (56, W.BLUE, 32), (80, JADE, 16)))
        arc(w, Z, UP, [(0.15 * e, 0.50), (0.34 * e, 0.49), (0.52 * e, 0.37)], 22, 18, RUBY)
    arc(w, Z, UP, [(-0.16, -0.24), (0.0, -0.21), (0.16, -0.25)], 24, 18, RUBY)
    w.part = "nine"
    for r in range(5):
        for c in range(3):
            if "111101111001111"[r * 3 + c] == "1":
                p, d = spot(Z, (c - 1) * -0.062, -0.34 - 0.062 * r, 480)
                w.plate(p, d, UP, (27, 16, 27), JADE)
    w.part = "beam"
    for k in range(20):
        g = math.tau * (k + 0.5) / 20
        o = X * math.cos(g) + UP * math.sin(g)
        for i in range(3 if k % 2 else 2):
            w.plate(o * (500 + 40 * i) - Z * 40, Z, o, (34 - 9 * i, 14, 37), GOLD if k > 3 else W.BLUE)


def build(w):
    sun(w)
    brush(w)
    picture(w, paint, 0.046, zoom=ZOOM, far=2.0)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > 0.0 else None if d[1] > 0.3 else JADE if d[1] > -0.3 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "nine", "beam", "brush", "pot", "number", "line")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Puzzle", "cytoplasm": ("Gull", "clumps"), "sky": "Verylikeher"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaFan", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Gull", "element": "Mass", "count": 4},
    {"species": "Puffin", "element": "Time", "count": 4},
    {"species": "Chameleon", "element": "Charge", "count": 4},
    {"species": "Seal", "element": "Space", "count": 4},
    {"species": "Crab", "element": "Mass", "count": 3},
]
HIVES = []
