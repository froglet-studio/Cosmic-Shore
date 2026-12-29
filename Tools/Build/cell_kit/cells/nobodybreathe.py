"""A very still pool, with some stone floating on it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, line

KEY = "nobodybreathe"
SEED = 4091
NAME = "Everybody Hold Your Breath"
DESCRIPTION = "Stone does not float. Everybody knows that, and nobody has told the stone. It comes out of the water as a skin, a bit at a time, as thin as a fingernail, and it joins up and it lies there on the top like ice. It has taken ninety years to get as big as a tablecloth. It is holding on by being flat, and by not thinking about it. Nobody walks here. Nobody shuts a door. When one of them gets wet on the top it goes, without a sound, and it lands on the one that went before, and they have made hills down there, sharp as party hats. The core is a drip. It has been hanging off the roof since Friday, getting fatter, and it can see exactly what is underneath. It is holding on as well. It has got an itch."
ORIGIN = {
    "maker": "hard water, no wind and nobody about",
    "today": "if you lie perfectly flat then you can do anything",
    "needs": "a cave with a dead still pool across the middle, thin rafts of stone floating on it like broken ice with bright rims, one tipping up and going under, tall pointed cones below the water made of all the rafts that have sunk, straws and curtains of stone hanging above with a drop on the end of every one, rings spreading where one has already landed, a newt who is not moving either, and a very worried drip",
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


def skin(w, team, bump=lambda d: 0.0, count=2600, size=(76, 15, 84), hole=lambda d: d @ Z > 0.80, rough=0.10, seed=1, base=1140):
    """The rock itself, in rough plates."""
    r = np.random.default_rng(seed)
    for d in W.fibonacci(count):
        if not hole(d):
            n = W.unit(d + r.normal(0, rough, 3))
            w.plate(d * (base - bump(d)), n, line(n, 5 * d[0] + 3 * d[1]), size, team(d))


def person(w, foot, up, fwd, coat, legs=W.BLUE, k=1.0, arms=((0.7, -0.5), (0.7, -0.5))):
    """Somebody about ninety tall. arms = (forward, up) of each hand from the shoulder."""
    p, f, u, s = loose(foot, up, fwd)
    for e in (-1, 1):
        limb(w, [p(0, 0, 9 * e * k), p(2 * k, 34 * k, 8 * e * k)], 7 * k, legs, 18 * k)
    limb(w, [p(0, 34 * k, 0), p(0, 68 * k, 0)], 14 * k, coat, 18 * k, lambda t: 1.1 - 0.2 * t)
    ball(w, p(2 * k, 84 * k, 0), 11 * k, up, GOLD if coat != GOLD else RUBY, 13 * k, 6 * k)
    for e, (a, b) in zip((-1, 1), arms):
        limb(w, [p(0, 62 * k, 14 * e * k), p(16 * a * k, (62 + 16 * b) * k, 18 * e * k), p(36 * a * k, (62 + 34 * b) * k, 13 * e * k)], 5 * k, coat, 15 * k)

def courses(w, team, lo=-math.pi / 2, hi=math.pi / 2, base=1126, tall=82, wide=86, thick=16, hole=lambda d: False, bump=lambda d: 0.0):
    """Rock in level courses."""
    rows = max(2, int((hi - lo) * base / tall))
    for i in range(rows):
        la = lo + (hi - lo) * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * base / wide))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z < 0.80 and not hole(d):
                w.plate(d * (base - bump(d)), d, np.cross(UP, d), (tall * 0.93, thick, wide * 0.93), team(d, i, k))


POOL = -150.0


def drip(w):
    """It has been hanging off the roof since Friday."""
    s = np.cross(UP, FACE)
    w.part = "neck"
    for q in range(8):
        y = 486 + 72 * q
        r = 150 * math.exp(-0.42 * q) + 36
        w.ring(UP * y, UP, r, 66, 20, max(8, int(math.tau * r / 62)), JADE if q % 2 else W.BLUE)
    for e in (-1, 1):
        stare(w, FACE, UP, 0.26 * e, 0.10, [(14, RUBY, 28), (43, W.BLUE, 27), (74, GOLD, 25)])
        w.part = "brow"
        arc(w, FACE, UP, [(0.11 * e, 0.42), (0.25 * e, 0.38), (0.40 * e, 0.27)], 27, 21, GOLD, lift=492)
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.24, -0.27), (-0.16, -0.21), (-0.08, -0.27), (0.0, -0.21), (0.08, -0.27), (0.16, -0.21), (0.24, -0.27)], 26, 20, RUBY, lift=490)
    w.part = "hand"                                                  # it is holding on as well
    for e in (-1, 1):
        limb(w, [W.unit(s * e + UP * 0.35) * 505, s * 400 * e + UP * 470, s * 190 * e + UP * 640, s * 74 * e + UP * 700], 22, GOLD, 32)


def rafts(w):
    """As thin as a fingernail."""
    r = np.random.default_rng(21)
    seeds = []
    for i in range(400):
        a, m = r.uniform(0, math.tau), math.sqrt(r.uniform(0.30, 1.0)) * 1080
        q = np.array([m * math.cos(a), m * math.sin(a)])
        if m > 560 and all(np.linalg.norm(q - p) > 178 for p in seeds):
            seeds.append(q)
    for i, p in enumerate(seeds):
        n = 5 + i % 3
        c = np.array([p[0], POOL, p[1]])
        tip = i % 11 == 4
        up = W.unit(UP + (X * math.cos(i) + Z * math.sin(i)) * (0.85 if tip else 0.0))
        u = W.unit(np.cross(up, X * math.cos(2 * i) + Z * math.sin(2 * i)))
        v = np.cross(up, u)
        big = r.uniform(62, 84)
        if tip:
            c = c - UP * 34
        w.part = "raft"
        for q in (-1, 0, 1):
            w.plate(c + u * q * big * 0.52 - up * 6, up, v, (big * 0.49, 8, big * (1.38 if q == 0 else 0.86)), W.BLUE)
        w.part = "edge"
        t = GOLD if i % 4 else RUBY
        for k in range(n):
            g, h = math.tau * k / n, math.tau * (k + 1) / n
            a = (u * math.cos(g) + v * math.sin(g)) * big
            b = (u * math.cos(h) + v * math.sin(h)) * big
            w.plate(c + (a + b) / 2 + up * 5, up, b - a, (13, 17, np.linalg.norm(b - a) * 0.90), t)
    w.part = "ripple"
    for (x, z) in ((-560.0, 470.0), (600.0, -420.0), (520.0, 560.0)):
        for j in range(4):
            R = 36 + 40 * j
            for k in range(int(math.tau * R / 40)):
                g = math.tau * k / int(math.tau * R / 40)
                q = np.array([x + R * math.cos(g), POOL + 14, z + R * math.sin(g)])
                if 560 < np.linalg.norm(q) < 1110:
                    w.plate(q, UP, X * -math.sin(g) + Z * math.cos(g), (10, 9, 35), JADE)


def cones(w):
    """They have made hills down there, sharp as party hats."""
    r = np.random.default_rng(5)
    for i in range(23):
        a = 2.4 * i
        m = 330 + 560 * math.sqrt(i / 23)
        foot = -math.sqrt(1105 ** 2 - m * m)
        top = min(POOL - 90, foot + r.uniform(300, 560))
        o = np.array([m * math.cos(a), 0, m * math.sin(a)])
        if m < 480:
            top = min(top, -math.sqrt(max(0, 570 ** 2 - m * m)) - 20)
        rows = int((top - foot) / 44)
        w.part = "cone"
        for j in range(rows):
            t = (j + 0.5) / rows
            R = 104 * (1 - t) ** 0.85 + 9
            k_ = max(4, int(math.tau * R / 56))
            for k in range(k_):
                g = math.tau * (k + 0.5 * (j % 2)) / k_
                d = X * math.cos(g) + Z * math.sin(g)
                c = o + d * R + UP * (foot + 44 * j + 22)
                if np.linalg.norm(c) < 1125:
                    w.plate(c, W.unit(UP + d * 0.55), np.cross(UP, d), (46, 9, min(58, math.tau * R / k_)), (JADE, JADE, GOLD, W.BLUE)[(i + j // 2) % 4])


def roof(w):
    r = np.random.default_rng(9)
    for i in range(96):
        a = 2.4 * i
        m = 1020 * math.sqrt((i + 6) / 102)
        o = np.array([m * math.cos(a), 0, m * math.sin(a)])
        top = math.sqrt(1125 ** 2 - m * m)
        L = r.uniform(90, 330) * (0.6 + 0.4 * math.cos(2.0 * a) ** 2)
        low = max(top - L, POOL + 130, math.sqrt(max(0, 575 ** 2 - m * m)))
        if m < 170 or W.unit(o + UP * low) @ Z > 0.74 or top - low < 40:
            continue
        w.part = "straw"
        w.rod([o + UP * top, o + UP * low], 23, 23, 52, W.BLUE if i % 3 else RUBY, normal=W.unit(o), taper=lambda t: 1.2 - 0.5 * t)
        w.part = "bead"
        ball(w, o + UP * (low - 19), 12, UP, JADE, 15, 6, tall=1.3)
    w.part = "curtain"
    for k in range(5):
        a0 = 2.2 + 1.02 * k
        for q in range(18):
            a = a0 + 0.045 * q
            la = 0.60 + 0.05 * math.sin(0.9 * q)
            d = at(la, a)
            if d @ Z > 0.72:
                continue
            for j in range(4 - abs(q - 9) // 4):
                w.plate(d * (1085 - 16 * math.sin(0.9 * q)) - UP * 62 * j, W.unit(d * np.array([1, 0, 1]) + np.cross(UP, d) * 0.55 * math.cos(0.9 * q)), UP, (45, 12, 57), (GOLD, RUBY, W.BLUE, GOLD)[j])


def newt(w):
    """Who is not moving either."""
    c = np.array([-430.0, POOL + 26, 700.0])
    f = W.unit(np.array([0.8, 0, -0.35]))
    s = np.cross(UP, f)
    w.part = "newt"
    pts = [c - f * 170 - s * 66, c - f * 116 - s * 34, c - f * 60, c, c + f * 56 + UP * 8]
    w.rod(pts, 44, 32, 34, RUBY, normal=UP, taper=lambda t: 0.35 + 0.95 * math.sin(0.5 * math.pi * min(1, 1.3 * t)))
    ball(w, c + f * 94 + UP * 14, 30, UP, RUBY, 19, 9, tall=0.7)
    for e in (-1, 1):
        w.plate(c + f * 100 + s * 22 * e + UP * 40, UP, f, (17, 15, 17), GOLD)
        for x in (-46, 40):
            w.rod([c + f * x + s * 20 * e, c + f * (x + 16) + s * 62 * e, c + f * (x + 40) + s * 74 * e - UP * 8], 14, 11, 32, RUBY, normal=UP)


def build(w):
    drip(w)
    newt(w)
    rafts(w)
    cones(w)
    roof(w)
    w.part = "stone"
    courses(w, lambda d, i, k: W.BLUE, base=1148, tall=88, wide=122)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "brow", "mouth", "hand", "neck", "newt", "edge", "raft", "ripple", "cone", "bead", "straw", "curtain")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Druse", "membrane": "Welldeep", "cytoplasm": ("Drop", "even"), "sky": "Nursery"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Axolotl", "element": "Mass", "count": 4},
    {"species": "Backswimmer", "element": "Time", "count": 4},
    {"species": "Salamander", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
