"""A cave with no way in, that somebody has just got into."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, stare, line

KEY = "whatisthatlight"
SEED = 4093
NAME = "What Is That and Can You Turn It Off"
DESCRIPTION = "They shut the door five and a half million years ago, and it was not even a door, it was some mud. There were spiders in here at the time, and a leech, and some woodlice, and nobody made a fuss. The air is bad. It smells of eggs. There is a scum on the water, and the scum lives on the smell, and the snails live on the scum, and everybody else lives on the snails, and it has gone very well. They gave up eyes. They gave up brown. They have had no weather and no visitors and no news. Then on a Monday there was a noise, and a drill came through the ceiling, and it had a light on it. The core is the oldest spider. It has not got any eyes, so it has grown some, just now, for the purpose. It does not think much of what it has seen."
ORIGIN = {
    "maker": "some mud across a doorway, and five million years",
    "today": "if there is no light then you can live on the smell",
    "needs": "a low flooded cave that has been shut for ever, pale blind creatures all over the walls with very long feelers, a leech, woodlice, a centipede, water scorpions, a crust of living scum floating like quilts on the water with snails on it, bubbles, a great drill coming through the roof with a cone of light and a small man on a rope, and one enormous old spider with its legs going out to every side",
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


WATER = -400.0


def spider(w):
    """It has not got any eyes, so it has grown some."""
    s = np.cross(UP, FACE)
    for x, y, k in ((-0.30, 0.14, 1.0), (0.30, 0.14, 1.0), (-0.11, 0.33, 0.62), (0.11, 0.33, 0.62), (-0.52, 0.36, 0.55), (0.52, 0.36, 0.55)):
        stare(w, FACE, UP, x, y, [(14 * k, RUBY, 28 * k), (43 * k, W.BLUE, 26 * k), (73 * k, GOLD, 24 * k)])
    w.part = "fang"
    for e in (-1, 1):
        p, n = spot(FACE, 0.10 * e, -0.20, 490)
        w.rod([p, p + n * 46 - UP * 70, p + n * 40 - UP * 160 - s * 14 * e], 56, 34, 50, RUBY, normal=n, taper=lambda t: 1.15 - 0.7 * t)
        q, m = spot(FACE, 0.32 * e, -0.24, 490)
        limb(w, [q, q + m * 90 - UP * 40, q + m * 130 - UP * 150 + s * 20 * e], 20, GOLD, 34)
    w.part = "leg"
    for e in (-1, 1):
        for q in range(4):
            g = 0.62 - 0.52 * q
            d = W.unit(s * e * math.cos(0.4 * (q - 1.5)) - FACE * 0.55 * (q - 1.3) + UP * 0.06)
            knee = W.unit(d + UP * 0.62) * 850
            foot = W.unit(d - UP * 0.34 + FACE * -0.08 * q) * 1075
            pts = [d * 490, W.unit(d + UP * 0.34) * 700, knee, W.unit(d + UP * 0.20) * 965, foot]
            run = [p for p in pts]
            w.rod(run, 44, 40, 62, JADE, normal=lambda q: W.unit(q), taper=lambda t: 1.2 - 0.75 * t)
            for t in (1, 2, 3):
                w.part = "joint"
                w.ring(pts[t], W.unit(pts[t + 1] - pts[t - 1]), 37 - 5 * t, 26, 18, 9, GOLD)
                w.part = "leg"


def bug(w, d, turn, tm, kind, k=1.0):
    """They gave up eyes. They gave up brown."""
    if d @ Z > 0.74:
        return
    p, n = d * 1086, -d
    s = W.unit(np.cross(UP, d))
    v = np.cross(d, s)
    f = s * math.cos(turn) + v * math.sin(turn)
    r = np.cross(n, f)
    legs, segs, wide = {"louse": (5, 7, 74), "centipede": (13, 15, 34), "scorpion": (3, 5, 62), "spider": (4, 3, 46)}[kind]
    step = 25 * k
    w.part = kind
    for q in range(segs):
        t = (q + 0.5) / segs
        b = wide * k * (0.55 + 0.6 * math.sin(math.pi * min(1, 0.12 + 0.86 * t)))
        c = p + f * (q - segs / 2) * step + r * (18 * math.sin(0.6 * q) if kind == "centipede" else 0) + n * 16
        w.plate(c, n, f, (b, 20 * k, step * 0.88), tm)
    w.part = "leg of a small one"
    for q in range(legs):
        t = (q + 0.5) / legs
        c = p + f * (t - 0.5) * segs * step * 0.9 + n * 8
        for e in (-1, 1):
            reach = (44 if kind != "spider" else 108) * k + wide * 0.4 * k
            w.rod([c + r * wide * 0.42 * k * e, c + r * reach * e + n * 20 * k, c + r * (reach + 34 * k) * e + f * 18 * (t - 0.5) * k], 9 * k, 9 * k, 40 * k, tm, normal=n)
    w.part = "feeler"
    h = p + f * segs / 2 * step + n * 16
    for e in (-1, 1):
        pts = [h + f * 46 * q * k + r * e * (10 + 15 * q + 5 * math.sin(q)) * k + n * 3 * q for q in range(6)]
        w.rod(pts, 9 * k, 9 * k, 44 * k, GOLD if tm != GOLD else RUBY, normal=n, taper=lambda t: 1.2 - 0.6 * t)


def crowd(w):
    kinds = ("louse", "centipede", "scorpion", "spider", "louse", "spider")
    i = 0
    for la, m in ((-0.10, 11), (0.26, 10), (0.60, 7), (0.90, 4)):
        for q in range(m):
            a = math.tau * (q + 0.5 * (i % 2)) / m + 0.21
            bug(w, at(la + 0.05 * math.sin(3 * q), a), 1.9 * q + i, (JADE, GOLD, RUBY)[(q + i) % 3], kinds[(2 * q + i) % 6], 1.05 + 0.25 * (q % 2))
        i += 1


def scum(w):
    """The scum lives on the smell."""
    r = np.random.default_rng(13)
    w.part = "water"
    for ix in range(-12, 13):
        for iz in range(-12, 13):
            q = np.array([ix * 88.0 + (iz % 2) * 44, WATER - 34, iz * 88.0])
            if math.hypot(q[0], q[2]) < 1050 and np.linalg.norm(q) > 480:
                w.plate(q, UP, X, (82, 12, 82), W.BLUE)
    for i in range(17):
        a, m = 2.4 * i, 420 + 520 * math.sqrt(i / 17)
        c = np.array([m * math.cos(a), WATER, m * math.sin(a)])
        big = r.uniform(74, 128)
        t = (JADE, GOLD, JADE, RUBY)[i % 4]
        w.part = "scum"
        for j in range(3):                                           # like quilts
            R = big * (0.25 + 0.33 * j)
            n = max(5, int(math.tau * R / 44))
            for k in range(n):
                g = math.tau * (k + 0.5 * (j % 2)) / n
                d = X * math.cos(g) + Z * math.sin(g)
                q = c + d * R * (1 + 0.14 * math.sin(3 * g + i)) + UP * (20 - 8 * j)
                if np.linalg.norm(q) < 1110:
                    w.plate(q, W.unit(UP + d * 0.30 * (j - 0.3)), np.cross(UP, d), (big * 0.30, 19, 39), t if j != 1 else W.BLUE)
        if i % 2 == 0:
            w.part = "snail"
            for q in range(9):
                g, R = 0.9 * q, 31 - 3 * q
                w.plate(c + UP * (60 + R * math.sin(g)) + X * R * math.cos(g), Z, X * -math.sin(g) + UP * math.cos(g), (17, 24, 26), RUBY if t != RUBY else GOLD)
            w.rod([c + UP * 32 - X * 44, c + UP * 32 + X * 30, c + UP * 46 + X * 58], 23, 15, 34, W.BLUE, normal=UP)
    w.part = "bubble"
    for i in range(20):
        a, m = 2.4 * i + 1, 520 + 24 * i
        c = np.array([m * math.cos(a), WATER + 60 + 34 * (i % 5), m * math.sin(a)])
        if W.unit(c) @ Z < 0.76:
            w.ring(c, W.unit(c), 13 + 3 * (i % 4), 17, 8, 8, JADE)


def drill(w):
    """There was a noise, and a drill came through the ceiling."""
    c = np.array([-430.0, 0.0, 180.0])
    w.part = "drill"
    for q in range(26):
        g = 0.95 * q
        y = 985 - 15 * q
        for e in (0, math.pi):
            d = X * math.cos(g + e) + Z * math.sin(g + e)
            R = 60 if q < 20 else 60 - 9 * (q - 19)
            w.plate(c + d * R + UP * y, W.unit(UP + np.cross(UP, d) * 0.5), d, (50, 17, 54), GOLD)
    w.part = "light"
    for j in range(10):
        y = 560 - 88 * j
        R = 44 + 21 * j
        n = max(8, int(math.tau * R / 110))
        for k in range(n):
            g = math.tau * (k + 0.5 * (j % 2)) / n
            d = X * math.cos(g) + Z * math.sin(g)
            q = c + d * R + UP * y
            if y > WATER + 20 and np.linalg.norm(q) > 560:
                w.plate(q, d, UP, (9, 9, 60), JADE)
    w.part = "rope"
    w.rod([c + UP * 590, c + UP * 330], 8, 8, 52, W.BLUE, normal=Z)
    person(w, c + UP * 190, UP, W.unit(FACE), RUBY, k=1.9, arms=((0.8, 1.2), (0.9, 0.2)))


def build(w):
    spider(w)
    drill(w)
    scum(w)
    crowd(w)
    w.part = "stone"
    courses(w, lambda d, i, k: W.BLUE, base=1146, tall=86, wide=122, bump=lambda d: 18 * math.sin(5 * d[0] + 3 * d[1]) * math.cos(4 * d[2]))
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "fang", "leg", "joint", "louse", "centipede", "scorpion", "spider", "leg of a small one", "feeler", "snail", "scum", "bubble", "drill", "light", "rope")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Hands", "cytoplasm": ("Barb", "clumps"), "sky": "Abyss"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Harvestman", "element": "Mass", "count": 4},
    {"species": "Isopod", "element": "Time", "count": 2},
    {"species": "Centipede", "element": "Charge", "count": 2},
    {"species": "CaveFish", "element": "Space", "count": 4},
]
HIVES = []
