"""A round gallery up inside a dome, where a very small voice can go all the way round."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, angle, line

KEY = "sayittothewall"
SEED = 3319
NAME = "Say It to the Wall"
DESCRIPTION = "You sit on this side, on the stone bench. Your sister goes round and sits on that side, and she is so far off that you cannot see if she is cross. Then you put your cheek against the wall and you say it, not to her, you say it to the wall. You say it ever so quietly. It does not go across. It would get lost. It goes along. It runs round the wall with its hand on it, like somebody going down stairs in the dark, all the way, and it gets to her ear, and she jumps. She said something back. It was quite rude. A lady in a hat was in the middle of the way, and she had put her head against the wall because she was tired. They have been told a great many things, those stones. People have asked people to marry them. One man asked, and there was a long wait, and then somebody that he had never met said yes."
ORIGIN = {
    "maker": "a round wall, very smooth, and two people with something to say",
    "today": "a small voice goes a long way if there is something for it to hold on to",
    "needs": "rings and rings of ripples going round the wall of a dome and meeting on the far side, a railed gallery with benches, tall windows above it, somebody with a cheek against the wall on one side and somebody jumping on the other",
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

MOUTH, EAR = W.unit(np.array([-0.90, 0.02, 0.26])), W.unit(np.array([0.90, 0.02, 0.26]))
RAIL = -150.0


def voice(d):
    """It runs round the wall with its hand on it."""
    a, b = angle(d, MOUTH), angle(d, EAR)
    return a, b


def walls(w):
    """Say it to the wall."""
    rows = 30
    for i in range(rows):
        la = -0.42 + 1.98 * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * 1110 / 64))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z > 0.80:
                continue
            a, b = voice(d)
            east = np.cross(UP, d) if abs(d[1]) < 0.99 else X
            hush = math.cos(26 * a)
            back = math.cos(26 * b)
            near = a < b
            lift = 0
            team = W.BLUE
            if near and hush > 0.62 and a < 1.75:
                team, lift = (JADE if a < 1.2 else W.BLUE), 34
            elif not near and back > 0.62 and b < 1.75:
                team, lift = (GOLD if b < 0.95 else W.BLUE), 34
            w.part = "whisper" if team != W.BLUE else "wall"
            m = MOUTH if near else EAR
            go = np.cross(d, W.unit(np.cross(m, d))) if min(a, b) > 0.02 else east
            w.plate(d * (1112 - lift), d, np.cross(d, W.unit(go)), (66, 15, 60), team)
    w.part = "eye"                                              # the little window right at the top
    for r, team in ((90, GOLD), (125, RUBY)):
        w.ring(UP * 1060, UP, r, 28, 14, int(r / 5), team, face="axis", fill=0.92)


def gallery(w):
    w.part = "gallery"
    for r, y, team in ((1010, 0, W.BLUE), (950, 0, W.BLUE), (890, 0, RUBY)):
        n = int(math.tau * r / 84)
        for k in range(n):
            f = math.tau * (k + 0.5) / n
            o = X * math.cos(f) + Z * math.sin(f)
            if o @ Z < 0.80:
                w.plate(o * r + UP * (RAIL + y), UP, np.cross(UP, o), (56, 15, 80), team)
    w.part = "rail"
    n = 96
    for k in range(n):
        f = math.tau * (k + 0.5) / n
        o = X * math.cos(f) + Z * math.sin(f)
        if o @ Z > 0.80:
            continue
        w.plate(o * 866 + UP * (RAIL + 44), o, UP, (10, 10, 66), GOLD if k % 6 == 0 else W.BLUE)
        w.plate(o * 866 + UP * (RAIL + 84), UP, np.cross(UP, o), (16, 11, 55), GOLD)
    w.part = "bracket"
    for k in range(32):
        f = math.tau * (k + 0.5) / 32
        o = X * math.cos(f) + Z * math.sin(f)
        if o @ Z < 0.80:
            limb(w, [o * 900 + UP * (RAIL - 26), o * 970 + UP * (RAIL - 70), o * 1020 + UP * (RAIL - 160)], 17, RUBY if k % 2 else GOLD, 34)
    w.part = "below"
    for i in range(9):
        la = -0.52 - 0.105 * i
        n = max(4, int(math.tau * math.cos(la) * 1120 / 90))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z < 0.80:
                w.plate(d * 1130, d, np.cross(UP, d), (110, 14, 84), RUBY if i % 4 == 1 and k % 2 else W.BLUE)


def two(w):
    """She jumps."""
    for m, coat, arms, k, up in ((MOUTH, RUBY, ((0.3, 0.6), (0.9, 0.5)), 2.5, 0), (EAR, JADE, ((0.9, 1.8), (0.9, 1.6)), 2.5, 46)):
        o = W.unit(np.array([m[0], 0, m[2]]))
        side = np.cross(UP, o)
        w.part = "person"
        person(w, o * 960 + UP * (RAIL + 12 + up), UP, W.unit(o * (1.0 if up == 0 else -1.0) + Z * 0.5), coat, W.BLUE, k, arms=arms)
        w.part = "bench"
        for j in range(-2, 3):
            w.plate(o * 990 + side * 62 * j + UP * (RAIL + 32), UP, side, (52, 22, 58), GOLD)
    a = 2.2
    o = -Z
    w.part = "lady"                                             # she had put her head against the wall
    person(w, o * 965 + X * 330 + UP * (RAIL + 12), UP, W.unit(-Z * 0.4 - X), GOLD, RUBY, 2.0)


def build(w):
    two(w)
    gallery(w)
    walls(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: (JADE if math.cos(18 * angle(d, W.unit(MOUTH + Z * 0.6))) > 0.45 else None) if d @ X < 0 else (GOLD if math.cos(18 * angle(d, W.unit(EAR + Z * 0.6))) > 0.45 else None))
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        f = math.tau * (k + 0.5) / 28
        o = X * math.cos(f) + Z * math.sin(f)
        if o @ Z < 0.75:
            w.sow(o * 940 + UP * (RAIL + 10) if k % 2 else o * 800 - UP * 700, UP, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "person", "lady", "bench", "whisper", "rail")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Script", "cytoplasm": ("Ring", "streams"), "sky": "Notfinished"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Swift", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Cicada", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
    {"species": "BarnOwl", "element": "Mass", "count": 3},
]
HIVES = []
