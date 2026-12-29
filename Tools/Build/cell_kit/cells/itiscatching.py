"""A warm cave where everybody has just yawned, except for one."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "itiscatching"
SEED = 1583
NAME = "It Is Catching"
DESCRIPTION = "A warm cave, on a wet afternoon, with nine people in it who were only getting out of the rain. The core is a hippopotamus. He started it. He was not even tired. He opened his mouth to say something, and it turned into one of those, and it went on for a while, and you could see all the way in. Then the owl went. Then the bear, who had been doing so well. It has gone all the way round the wall now, one after the other, and it has nearly got back to where it began. The cat is the last one left. She has both her paws over her mouth. Her eyes are watering. She is not going to do it. You have got one coming as well, now. It is no good trying to think about something else."
ORIGIN = {
    "maker": "warm air, wet fur, and a long afternoon",
    "today": "one cell sends out a signal, and the next one passes it on, until it has gone all the way round",
    "needs": "a warm round cave with a ring of wide open mouths, and a cat with its paws over its own",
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


def hippo(w):
    """You could see all the way in."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):                                           # tight shut
        arc(w, FACE, UP, [(e * 0.22, 0.60), (e * 0.36, 0.66), (e * 0.50, 0.58)], 32, 34, RUBY, lift=506)
        ball(w, W.unit(UP * 0.86 + side * 0.44 * e + FACE * 0.12) * 500, 58, UP, JADE, 28, 16)
    w.part = "jaw"
    for r, lift, team in ((0.62, 512, JADE),):
        n = int(math.tau * r * 500 / 60)
        for k in range(n):
            g = math.tau * k / n
            q, m = spot(FACE, r * 1.05 * math.cos(g), -0.12 + r * 0.86 * math.sin(g), lift)
            o = W.unit(side * math.cos(g) + UP * math.sin(g))
            w.plate(q, W.unit(m + o * 0.3), o, (56, 46, 62), team)
    w.part = "tooth"
    for e in (-1, 1):
        for h, y in ((1, 0.27), (-1, -0.50)):
            q, m = spot(FACE, 0.27 * e, y, 520)
            limb(w, [q, q - UP * 84 * h + FACE * 18], 27, W.BLUE, 28, lambda t: 1.15 - 0.4 * t)
    w.part = "tongue"
    for i in range(-3, 4):
        for j in range(5):
            x, y = 0.105 * i, -0.46 + 0.085 * j
            if (x / 0.36) ** 2 + ((y + 0.34) / 0.24) ** 2 < 1:
                q, m = spot(FACE, x, y, 494 + 10 * math.cos(i * 0.6))
                w.plate(q, m, UP, (50, 26, 40), GOLD)
    w.part = "nostril"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.13 * e, 0.62, [(24, RUBY, 24)], lift=508)
    w.part = "ear"
    for e in (-1, 1):
        a = W.unit(UP * 0.66 + side * 0.75 * e - FACE * 0.1) * 482
        limb(w, [a, a * 1.12, a * 1.24 + side * 12 * e], 44, JADE, 32, lambda t: 0.7 + 0.5 * math.sin(math.pi * t))


def yawner(w, c, look, r, coat, kind, shut=False):
    """Head and shoulders. `kind` is what it has on top."""
    p, f, u, s = loose(c, UP, look)
    trim = RUBY if coat != RUBY else GOLD
    w.part = "yawner"
    ball(w, c, r, UP, coat, max(18, r * 0.30), 14)
    limb(w, [c - UP * r * 0.95, c - UP * r * 1.75], r * 0.86, coat, max(26, r * 0.36), lambda t: 0.85 + 0.35 * t)
    if not shut:
        for rr, team in ((0.50, trim),):
            n = int(math.tau * rr * r / max(16, r * 0.19))
            for k in range(n):
                g = math.tau * k / n
                m = W.unit(f + s * rr * 0.86 * math.cos(g) + u * (-0.26 + rr * math.sin(g)))
                o = W.unit(s * math.cos(g) + u * math.sin(g))
                w.plate(c + m * (r + 20), m, o, (math.tau * rr * r / n * 0.88, 20, r * 0.19), team)
        for i in (-1, 0, 1):
            for j in (0, 1):
                m = W.unit(f + s * 0.17 * i + u * (-0.44 + 0.16 * j))
                w.plate(c + m * (r + 16), m, u, (r * 0.15, 12, r * 0.14), W.BLUE)
    for e in (-1, 1):
        for i in (-1, 0, 1):
            if shut:
                break
            m = W.unit(f + s * (0.44 * e + 0.13 * i) + u * (0.54 - 0.05 * abs(i)))
            w.plate(c + m * (r + 18), m, s, (r * 0.10, 14, r * 0.13), trim)
        if kind == "owl":
            limb(w, [p(0, r * 0.88, r * 0.5 * e), p(0, r * 1.42, r * 0.78 * e)], r * 0.20, coat, 24, lambda t: 1.2 - 0.9 * t)
        elif kind == "bear":
            ball(w, p(0, r * 0.94, r * 0.66 * e), r * 0.32, UP, coat, 18, 11)
        elif kind == "rabbit":
            limb(w, [p(0, r * 0.95, r * 0.32 * e), p(-10, r * 1.6, r * 0.44 * e), p(-26, r * 2.2, r * 0.62 * e)], r * 0.21, coat, 28, lambda t: 0.8 + 0.4 * math.sin(math.pi * t))
        elif kind == "cat":
            limb(w, [p(0, r * 0.80, r * 0.56 * e), p(4, r * 1.38, r * 0.68 * e)], r * 0.34, coat, 24, lambda t: 1.1 - 0.95 * t)
        elif kind == "goat":
            limb(w, [p(0, r * 0.95, r * 0.30 * e), p(-20, r * 1.4, r * 0.46 * e), p(-70, r * 1.6, r * 0.6 * e)], r * 0.14, trim, 26, lambda t: 1.2 - 0.6 * t)
    return p, f, u, s


def ring(w):
    kinds = ("owl", "bear", "rabbit", "goat", "bear", "owl", "goat", "rabbit")
    for k in range(8):                                          # one after the other
        lo = 0.70 - 0.56 * k
        d = at(0, lo)
        r = (112, 118, 92, 98, 116, 100, 96, 88)[k]
        c = d * (870 if k else 840) - UP * (50 + 24 * math.sin(k * 2.0))
        yawner(w, c, W.unit(-d + Z * (1.0 if k < 2 else 0.35) + UP * 0.12), r, (GOLD, RUBY, JADE)[k % 3], kinds[k])
        ledge(w, c, d, r * 1.75 + 24, None, 1, (-1, 1))
    d = at(0, 2.34)                                             # she is not going to do it
    c = d * 830 - UP * 60
    look = W.unit(-d + Z * 0.95)
    r = 128
    p, f, u, s = yawner(w, c, look, r, GOLD, "cat", True)
    w.part = "cat"
    for e in (-1, 1):
        m0 = W.unit(f + s * 0.42 * e + u * 0.26)
        x = W.unit(np.cross(u, m0))
        y = np.cross(m0, x)
        for a, n, team in ((0, 1, RUBY), (24, 7, W.BLUE), (44, 12, RUBY)):
            for k in range(n):
                g = math.tau * k / n
                o = x * math.cos(g) + y * math.sin(g)
                w.plate(c + m0 * (r + 14) + o * a, m0, o, (19, 16, 18), team)
        limb(w, [p(20, -r * 1.35, r * 1.0 * e), p(r * 0.9, -r * 1.0, r * 0.86 * e), p(r * 1.22, -r * 0.42, r * 0.26 * e)], 27, GOLD, 32)
        ball(w, p(r * 1.26, -r * 0.34, r * 0.24 * e), 36, UP, GOLD, 22, 13)
        for j in range(3):
            limb(w, [p(r * 0.9, -r * (0.06 + 0.12 * j), r * 0.62 * e), p(r * 0.8, -r * (0.02 + 0.2 * j), r * 1.35 * e)], 4, JADE, 26)
        for j in range(3):                                      # her eyes are watering
            w.plate(p(r * 1.02, r * 0.0 - 24 * j - 4, r * 0.74 * e), f, u, (13, 12, 20), JADE)
    ledge(w, c, d, r * 1.75 + 24, None, 2, (-1, 2))
    w.part = "drip"                                             # it is still raining
    for k in range(60):
        g, r = k * 2.39996, 26 * math.sqrt(k)
        q = at(0.62, -1.9) * 960 + X * r * math.cos(g) + Z * r * math.sin(g) - UP * (40 * ((k * 0.618) % 1) * 9 - 60)
        if 520 < np.linalg.norm(q) < 1080:
            w.plate(q, X, UP, (9, 9, 44), W.BLUE)


def build(w):
    hippo(w)
    ring(w)
    rock(w, lambda d: d @ at(0.70, -1.9) > math.cos(0.30), rows=30, wide=150)
    side = np.cross(UP, FACE)

    def skin(d):
        if d @ FACE > 0.5 and (d @ side / 0.52) ** 2 + ((d @ np.cross(FACE, side) + 0.11) / 0.44) ** 2 < 1:
            return RUBY                                         # all the way in
        return JADE if d @ FACE > -0.5 or d[1] > 0.2 else GOLD

    w.part = "floor"
    floor(w, UP, FLOOR, skin)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.80, -0.78)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "tooth", "tongue", "jaw", "nostril", "ear", "cat", "yawner", "drip", "ledge", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 + UP * 60, UP * 10, UP, 122),
    "hippo": eye(FACE * 1020 + UP * 40, UP * 10, UP, 100),
    "cat": eye(X * 180 + Z * 970 + UP * 40, at(-0.08, 2.32) * 830, UP, 90),
    "owl": eye(-X * 180 + Z * 970 + UP * 40, at(-0.06, 0.62) * 850, UP, 92),
    "ring": eye(X * 640 + Z * 40 + UP * 120, X * 260 - Z * 900, UP, 112),
    "back": eye(-X * 560 - Z * 420 + UP * 60, X * 500 - Z * 860, UP, 112),
}
PARTS = {"nucleus": "Masks", "membrane": "Bats", "cytoplasm": ("Feather", "layers"), "sky": "Wishingwells"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Hippo", "element": "Time", "count": 4},
    {"species": "Lion", "element": "Charge", "count": 3},
    {"species": "Sloth", "element": "Space", "count": 4},
    {"species": "Lemur", "element": "Mass", "count": 3},
]
HIVES = []
