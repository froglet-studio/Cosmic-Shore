"""A very deep place where something nasty has been put, and a lot of thought about how to tell people."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, turned, angle, line

KEY = "nothingnice"
SEED = 3547
NAME = "There Is Nothing Nice in Here"
DESCRIPTION = "It has to stay shut for a hundred thousand years. That was the easy part. The hard part was the sign. Nobody is going to be able to read by then, or not in anything that we would know. So they had a meeting. One of them said, big spikes, hundreds of them, so that it looks as if the ground does not like you. One of them said, faces, being sick. One of them said that what you want is a cat. You make a cat that goes a different colour if it is near the stuff, and then you make up a song about it, and people will always keep a cat, and they will always remember a song. They wrote it all down. The core is the lid. It would like everybody to go home. The trouble is that it does look very interesting."
ORIGIN = {
    "maker": "a great deal of electricity, and what was left in the bottom",
    "today": "the surest way to get somebody to open a thing is to write on it that they must not",
    "needs": "huge spikes leaning in off every wall, two faces with their hands on their cheeks, a ring of fat cans put away in holes, stripes on the core that mean stop, and cats that have gone different colours",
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


FACES = ((-0.80, 0.34), (0.82, 0.30))


def spikes(w):
    """It looks as if the ground does not like you."""
    w.part = "spike"
    r = np.random.default_rng(12)
    for k, d in enumerate(W.fibonacci(62)):
        if d @ Z > 0.66 or min(angle(d, W.unit(seen(x, y)[0])) for x, y in FACES) < 0.30:
            continue
        up = W.unit(-d + W.unit(r.normal(0, 1, 3)) * 0.55)
        long = r.uniform(300, 440)
        turned(w, d * 1108, up, [(0, 82), (long, 9)], lambda t, f: RUBY if t > 0.36 else W.BLUE, 48, 56, 11)


def sick(w):
    """One of them said, faces."""
    w.part = "face"
    for k, (x, y) in enumerate(FACES):
        c = np.array(seen(x, y)[0], float)
        c = W.unit(c) * 940
        n = W.unit(Z * 1060 - c)
        u = W.unit(UP - n * (n @ UP))
        s = np.cross(u, n)
        q = lambda a, b, h=0.0: c + s * a * 1.45 + u * b * 1.45 + n * h
        team = GOLD
        oval = [q(104 * math.cos(t) * (1 - 0.22 * (math.sin(t) < 0) * abs(math.sin(t))), 146 * math.sin(t)) for t in np.linspace(0, math.tau, 40)]
        w.rod(oval, 40, 24, 50, team, normal=n, closed=False)
        for e in (-1, 1):
            w.rod([q(44 * e + 20 * math.cos(t), 48 + 30 * math.sin(t), 12) for t in np.linspace(0, math.tau, 9)], 24, 18, 30, RUBY, normal=n)
            for j in range(4):                                  # and their hands on their cheeks
                w.rod([q((132 + 6 * j) * e, -150 + 14 * j, 26), q((112 - 14 * j) * e, -60 + 30 * j, 34)], 21, 15, 50, JADE, normal=n)
        w.rod([q(26 * math.cos(t), -62 + 46 * math.sin(t), 12) for t in np.linspace(0, math.tau, 13)], 28, 20, 36, RUBY, normal=n)


def cans(w):
    """Something nasty has been put."""
    w.part = "can"
    axis = W.unit(UP + Z * 0.34 + X * 0.10)
    a, b = W.tangent_pair(axis)
    for k in range(22):
        o = a * math.cos(math.tau * k / 22) + b * math.sin(math.tau * k / 22)
        c = o * 690
        turned(w, c - axis * 72, axis, [(0, 46), (18, 58), (126, 58), (144, 46)], lambda t, f: GOLD if 0.42 < t < 0.60 else JADE, 34, 44, 12)
    w.part = "shelf"
    w.ring(axis * -92, axis, 690, 150, 16, 62, W.BLUE, face="axis")


def cat(w, foot, fwd, team, k=1.0):
    """You make a cat that goes a different colour."""
    p, f, u, s = loose(foot, UP, fwd)
    q = lambda x, y, z=0.0: p(x * k, y * k, z * k)
    ball(w, q(0, 44), 38 * k, UP, team, 24 * k, 10, tall=1.3)
    ball(w, q(18, 112), 31 * k, UP, team, 22 * k, 10)
    for e in (-1, 1):
        w.plate(q(18, 150, 20 * e), W.unit(f + s * 0.2 * e), u, (17 * k, 8 * k, 34 * k), team)
        w.plate(q(52, 118, 13 * e), W.unit(f + s * 0.3 * e), u, (13 * k, 6 * k, 15 * k), GOLD if team != GOLD else JADE)
        w.rod([q(44, 8, 15 * e), q(52, 48, 14 * e)], 15 * k, 13 * k, 22 * k, team, normal=f)
    w.rod([q(-40, 14), q(-84, 26, 20), q(-104, 74, 34), q(-86, 124, 30)], 16 * k, 14 * k, 26 * k, team, normal=s)


def build(w):
    w.part = "cat"
    cat(w, UP * 468 + Z * 40, W.unit(Z + X * 0.2), GOLD, 1.35)
    axis = W.unit(UP + Z * 0.34 + X * 0.10)
    for g, team in ((1.35, RUBY), (2.0, JADE), (1.0, W.BLUE)):
        d = W.unit(X * math.cos(g) + Z * math.sin(g))
        d = W.unit(d - axis * (d @ axis))
        cat(w, d * 690 + axis * 84, W.unit(Z * 0.8 + d * 0.5), team, 1.05)
    sick(w)
    cans(w)
    spikes(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1140, tall=112, wide=118)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: GOLD if (math.atan2(d @ np.cross(UP, FACE), d @ UP) * 9 / math.pi + 5.0 * (d @ FACE)) % 2 < 0.62 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cat", "face", "can", "spike")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Scales", "cytoplasm": ("Burr", "even"), "sky": "Murk"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Centipede", "element": "Space", "count": 2},
]
HIVES = []
