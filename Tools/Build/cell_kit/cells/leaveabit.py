"""A tin mine that goes out under the sea, at dinner time."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "leaveabit"
SEED = 3779
NAME = "Leave a Bit for Them"
DESCRIPTION = "You never eat the last bit. Ask anybody down here. You eat your dinner, and you hold it by the crust, and when you get to the crust you put it on that ledge there, and you do not look back. It is for them. They are about so high. They were here before the mine. They have got a small hammer each and they are always at it, tap, tap, tap, behind the rock, and mostly it does not mean anything, they are only working. But if it gets quick then you put down your shovel and you walk out. You do not run. You go and stand in the daylight and count each other. The core is the good lump of tin. They have shown him where it is, by knocking on it. It was a very nice crust, that one, with a bit of jam at the end."
ORIGIN = {
    "maker": "a long dark hole and a lot of noises",
    "today": "if you share your dinner with a noise then the noise will look after you",
    "needs": "galleries cut in the rock one over another with timber props and ladders, candles stuck on hats, men sitting in a row with their dinners, and behind every wall a crowd of very small people in pointed hats with hammers, and ledges with crusts on",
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


def small(w, c, up, fwd, k, coat, hat, up_arm):
    """They are about so high."""
    p0, f, u, s = loose(c, up, fwd)
    p = lambda x, y, z=0.0: p0(x * k, y * k, z * k)
    for e in (-1, 1):
        w.plate(p(6, 5, 11 * e), u, f, (15 * k, 10 * k, 30 * k), hat)
    w.ring(p(0, 22), u, 17 * k, 24 * k, 11, 7, coat)
    w.ring(p(0, 44), u, 13 * k, 19 * k, 10, 6, coat)
    ball(w, p(3, 66), 15 * k, u, W.BLUE if coat != W.BLUE else GOLD, 13 * k, 8)
    for h, r in ((82, 17), (98, 11), (114, 5)):
        w.ring(p(-2, h), u, r * k, 15 * k, 9, 6, hat)
    w.plate(p(19, 56), W.unit(f + u * 0.2), u, (17 * k, 7, 23 * k), hat)      # a beard
    a = p(44, 74) if up_arm else p(46, 34)
    w.rod([p(4, 48, 16), a], 8 * k, 8, 24 * k, coat, normal=u)
    g = W.unit(f * 0.5 + u * (0.9 if up_arm else -0.4))
    w.rod([a, a + g * 34 * k], 6 * k, 6, 17 * k, W.BLUE, normal=s)
    w.plate(a + g * 38 * k, g, W.unit(np.cross(s, g)), (13 * k, 13 * k, 34 * k), GOLD if hat != GOLD else JADE)


ROWS = (-0.50, -0.02, 0.46)


def galleries(w):
    """Behind the rock."""
    n = 0
    for j, la in enumerate(ROWS):
        m = (15, 17, 14)[j]
        for k in range(m):
            lo = math.tau * (k + 0.5 * (j % 2)) / m
            d = at(la, lo)
            if d @ Z > 0.74:
                continue
            s = np.cross(UP, d)
            v = W.unit(UP - d * d[1])
            R = 1060.0
            w.part = "prop"
            wide = 112
            for e in (-1, 1):
                a = d * R + s * wide * e - v * 140
                w.rod([a, a + v * 250], 27, 25, 62, GOLD, normal=-d)
            w.rod([d * R + v * 124 - s * (wide + 34), d * R + v * 124 + s * (wide + 34)], 32, 28, 74, GOLD, normal=-d)
            w.part = "ledge"
            for q in range(-1, 2):
                w.plate(d * (R - 6) - v * 146 + s * 80 * q, v, s, (76, 17, 92), RUBY if q else W.BLUE)
            if (k + j) % 4 == 2:                                 # a crust, and nobody looking
                w.part = "crust"
                c = d * (R - 14) - v * 122
                for q in range(7):
                    g = math.pi * q / 6
                    w.plate(c + s * 52 * math.cos(g) + v * 34 * math.sin(g), -d, W.unit(s * math.cos(g) + v * math.sin(g)), (24, 26, 21), JADE)
                w.rod([c - s * 46, c + s * 46], 21, 24, 31, RUBY, normal=-d)
            else:
                w.part = "knocker"
                for e in (-1, 1):
                    coat, hat = ((JADE, RUBY), (RUBY, JADE), (JADE, GOLD))[n % 3]
                    small(w, d * (R - 4) - v * 134 + s * 50 * e, v, W.unit(-d * 0.45 - s * e * 0.8), 1.25, coat, hat, (n + (e > 0)) % 2)
                    n += 1


def ladders(w):
    w.part = "ladder"
    for lo, la0, la1 in ((-0.9, -0.62, 0.02), (-2.3, -0.10, 0.52), (3.05, -0.62, 0.02), (0.12, -0.10, 0.52)):
        a, b = at(la0, lo) * 960, at(la1, lo + 0.05) * 985
        o = W.unit(a + b)
        s = W.unit(np.cross(b - a, o))
        for e in (-1, 1):
            w.rod([a + s * 36 * e, b + s * 36 * e], 15, 14, 66, W.BLUE, normal=-o)
        for t in np.linspace(0.05, 0.95, 13):
            w.rod([a + (b - a) * t - s * 30, a + (b - a) * t + s * 30], 12, 11, 58, JADE, normal=-o)


def dinner(w):
    """You hold it by the crust."""
    y = -640.0
    w.part = "bench"
    for e in (-1, 1):
        w.rod([np.array([e * 330.0, y + 62, 640.0]), np.array([e * 760.0, y + 62, 340.0])], 74, 22, 88, GOLD, normal=UP)
        for t in (0.1, 0.5, 0.9):
            c = np.array([e * (330.0 + 430 * t), y, 640.0 - 300 * t])
            w.rod([c, c + UP * 50], 40, 30, 50, GOLD, normal=Z)
    for e in (-1, 1):
        for i, t in enumerate((0.16, 0.50, 0.84)):
            c = np.array([e * (330.0 + 430 * t), y + 74, 640.0 - 300 * t])
            look = W.unit(np.array([-e * 0.45, 0, 0.85]))
            p, f, u, s = loose(c, UP, look)
            coat = (RUBY, JADE, RUBY)[i]
            w.part = "man"
            limb(w, [p(0, 4), p(4, 92)], 31, coat, 32, lambda q: 1.1 - 0.2 * q)
            for g in (-1, 1):
                limb(w, [p(10, 8, 20 * g), p(72, 6, 24 * g), p(78, -66, 24 * g)], 15, W.BLUE, 32)
                limb(w, [p(4, 82, 34 * g), p(44, 58, 34 * g), p(58, 84, 12 * g)], 11, coat, 28)
            ball(w, p(6, 124), 27, u, GOLD, 20, 10)
            w.ring(p(4, 148), u, 33, 13, 17, 10, JADE if coat != JADE else RUBY)
            w.ring(p(4, 162), u, 22, 17, 12, 8, JADE if coat != JADE else RUBY)
            w.part = "candle"
            w.rod([p(32, 154), p(32, 186)], 10, 10, 16, W.BLUE, normal=f)
            w.plate(p(32, 202), f, u, (12, 9, 25), GOLD)
            w.part = "crust"
            for q in range(5):
                g = math.pi * q / 4
                w.plate(p(72, 84 + 19 * math.sin(g), 30 * math.cos(g)), f, W.unit(s * math.cos(g) + u * math.sin(g)), (17, 22, 14), GOLD)


def tin(w):
    """They have shown him where it is, by knocking on it."""
    w.part = "tin"
    r = np.random.default_rng(12)
    for k, d in enumerate(W.fibonacci(96)):
        if abs(math.sin(2.2 * d[1] + 1.9 * math.atan2(d[2], d[0]))) > 0.46 or d @ FACE > 0.93:
            continue
        m = W.unit(d + r.normal(0, 0.25, 3))
        a, b = W.tangent_pair(m)
        s = r.uniform(44, 62)
        for g in range(4):
            v = a * math.cos(math.pi / 2 * g) + b * math.sin(math.pi / 2 * g)
            w.plate(d * 486 + v * s * 0.46, W.unit(m * 0.62 + v), W.unit(m - v * 0.62), (s * 0.62, 12, s * 0.90), (JADE, JADE, GOLD)[k % 3])
    w.part = "knocker"
    for x, y, e in ((0.42, 0.62, -1), (-0.42, 0.62, 1), (0.98, 0.34, -1), (-0.98, 0.34, 1)):
        c, o = spot(FACE, x, y, 470)
        up = W.unit(o + UP * 0.5)
        s = W.unit(np.cross(UP, FACE))
        small(w, c, up, W.unit(s * e + FACE * 0.7), 1.9, JADE if e < 0 else RUBY, RUBY if e < 0 else JADE, e < 0)


def build(w):
    tin(w)
    dinner(w)
    galleries(w)
    ladders(w)
    w.part = "ground"
    for ix in range(-11, 12):
        for iz in range(-11, 12):
            c = np.array([ix * 88.0, -660.0 - 10 * abs(math.sin(ix + 2.0 * iz)), iz * 88.0])
            if 520 < np.linalg.norm(c) < 1112:
                w.plate(c, UP, X, (83, 15, 83), W.BLUE)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, lo=-0.72, base=1140, tall=92, wide=104)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: JADE if abs(math.sin(2.2 * d[1] + 1.9 * math.atan2(d[2], d[0]))) < 0.30 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "candle", "crust", "man", "knocker", "tin", "bench", "ladder", "prop", "ledge")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Basalt", "membrane": "Minecarts", "cytoplasm": ("Dig", "streams"), "sky": "Lookout"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Rootvole", "element": "Space", "count": 4},
]
HIVES = []
