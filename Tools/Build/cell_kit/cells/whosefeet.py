"""A station a long way under a city, in the middle of the night, with nobody waiting for a train."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, line

KEY = "whosefeet"
SEED = 3583
NAME = "Mind Whose Feet Those Are"
DESCRIPTION = "It is noisy upstairs. So everybody has come down here, and they have brought the baby, and a blanket, and the bird. They lie all along the platform with their heads to the wall, and when that was full they lay down on the stairs, and when that was full somebody hung up a hammock between the rails. Somebody has got an accordion and has been asked to stop. There is a lady going round with a very big teapot. You get to know people. The man at number forty talks about ferrets. The core is Mrs Pike. She said that she would not sleep a wink. She said so to everybody, and she had them all move up, and she put her net on, and that was a quarter to nine. They can hear her at the next station. They think that it is a train."
ORIGIN = {
    "maker": "a bad night, and a deep hole",
    "today": "it is a good deal easier to be frightened in a row",
    "needs": "a round tunnel with ribs going away and away, people asleep in rows down both sides under blankets of every colour, hammocks across the middle, a lady with a teapot, and a big round sleeping face in a hair net",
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


TUBE = 860.0


def tube(w):
    """A long way under a city."""
    for i in range(22):
        z = -1000 + 78.0 * i
        R = min(TUBE, math.sqrt(max(1.0, 1135.0 ** 2 - z * z)) - 6)
        n = int(math.tau * R / 96)
        rib = i % 3 == 0
        w.part = "rib" if rib else "tile"
        for k in range(n):
            f = math.tau * (k + 0.5 * (i % 2)) / n
            o = X * math.cos(f) + UP * math.sin(f)
            if math.sin(f) < -0.62:
                continue
            r = R - (26 if rib else 0)
            w.plate(o * r + Z * z, o, Z, (math.tau * r / n * 0.92, 14 if rib else 18, 52 if rib else 71), (RUBY if rib else JADE if i % 3 == 1 and k % 2 and abs(math.sin(f)) < 0.5 else W.BLUE))


def sleeper(w, c, head, coat, k, r):
    """With their heads to the wall."""
    up = UP
    s = np.cross(up, head)
    w.part = "head"
    ball(w, c + head * 92 * k + up * 20 * k, 19 * k, up, (GOLD if coat != GOLD else RUBY), 17 * k, 8 * k)
    w.plate(c + head * 98 * k - up * 4 * k, up, head, (62 * k, 9 * k, 46 * k), W.BLUE)
    w.part = "blanket"
    for j in range(5):
        t = -88 + 33.0 * j
        high = (26 + 14 * math.sin(math.pi * (j + 0.6) / 5.2)) * k
        wide = (34 + 8 * math.sin(math.pi * (j + 0.8) / 5.5)) * k
        for a in (-0.98, -0.33, 0.33, 0.98):
            o = up * math.cos(a) + s * math.sin(a)
            w.plate(c + head * t * k + up * high * math.cos(a) + s * wide * math.sin(a), W.unit(up * math.cos(a) * wide + s * math.sin(a) * high), head, (23 * k, 8 * k, 29 * k), coat if j % 2 or r > 0.5 else W.BLUE)
    w.part = "feet"
    for e in (-1, 1):
        w.plate(c - head * 116 * k + up * 20 * k + s * 13 * k * e, -head, up, (15 * k, 11 * k, 32 * k), RUBY if coat != RUBY else GOLD)


def platforms(w):
    """All along the platform."""
    r = np.random.default_rng(6)
    n = 0
    for e in (-1, 1):
        for level, (x, y) in enumerate(((600, -430), (690, -190), (700, 40))):
            for i in range(12):
                z = -800 + 104.0 * i
                R = min(TUBE, math.sqrt(max(1.0, 1135.0 ** 2 - z * z)) - 6)
                if math.hypot(x + 104, y) > R - 12 or np.linalg.norm((x - 125, y, z)) < 490 or W.unit(np.array([x, y, z])) @ Z > 0.74:
                    continue
                n += 1
                sleeper(w, np.array([e * x, float(y), z]), X * e, (RUBY, JADE, GOLD, JADE, RUBY)[(n * 3 + level) % 5], 1.0 + 0.12 * (n % 3 == 0), r.random())
                w.part = "bunk"
                w.plate(np.array([e * (x + 5), y - 17.0, z]), UP, X, (96, 13, 236), W.BLUE)


def hammocks(w):
    """Somebody hung up a hammock between the rails."""
    for z, y, team in ((-640, 560, GOLD), (-300, 610, RUBY), (60, 640, JADE), (330, 610, GOLD)):
        w.part = "hammock"
        half = 330
        for j in range(-7, 8):
            x = half * j / 7.0
            sag = -110 * (1 - (j / 7.0) ** 2)
            t = W.unit(np.array([1.0, 220 * j / 7.0 / half, 0]))
            n = np.cross(t, Z)
            for m in (-1, 0, 1):
                if abs(j) < 7 or m == 0:
                    w.plate(np.array([x, y + sag + 22 * abs(m), z + 40 * m]), W.unit(n - Z * 0.5 * m * np.sign(n[1])), t, (38, 9, 42), team)
        for e in (-1, 1):
            w.rod([np.array([e * (half + 16), y + 12, z]), np.array([e * (half + 150), y + 90, z])], 10, 10, 46, W.BLUE, normal=Z)
        w.part = "head"
        ball(w, np.array([-215.0, y - 34, z]), 24, UP, RUBY if team != RUBY else GOLD, 20, 9)
        w.part = "feet"
        for m in (-1, 1):
            w.plate(np.array([232.0, y - 14, z + 14 * m]), X, UP, (18, 11, 42), JADE if team != JADE else RUBY)


def teapot(w):
    """A lady going round with a very big teapot."""
    c = np.array([-330.0, -640, 610])
    w.part = "lady"
    person(w, c, UP, W.unit(X + Z * 0.5), JADE, RUBY, 2.0, ((0.9, -0.2), (0.9, 0.0)))
    w.part = "teapot"
    p = c + X * 118 + Z * 60 + UP * 122
    ball(w, p, 54, UP, GOLD, 28, 11)
    w.rod([p + X * 58 - UP * 10, p + X * 90 + UP * 18, p + X * 108 + UP * 46], 19, 17, 24, GOLD, normal=Z)
    w.ring(p - X * 76 + UP * 4, Z, 26, 15, 12, 9, GOLD, fill=0.86)
    w.ring(p + UP * 62, UP, 12, 13, 16, 6, RUBY, fill=0.86)


def pike(w):
    """She said that she would not sleep a wink."""
    w.part = "face"
    for e in (-1, 1):
        arc(w, FACE, UP, [((0.20 + 0.20 * math.cos(g)) * e + 0.04 * e, 0.12 - 0.09 * math.sin(g)) for g in np.linspace(0, math.pi, 7)], 24, 20, RUBY)
    arc(w, FACE, UP, [(0.13 * math.cos(g), -0.33 + 0.12 * math.sin(g)) for g in np.linspace(0, math.tau, 13)], 24, 20, RUBY)
    p, o = spot(FACE, 0.0, -0.06, 492)
    ball(w, p, 42, UP, GOLD, 24, 12)
    w.part = "net"                                              # and she put her net on
    crown = W.unit(UP - FACE * 0.18)
    a, b = W.tangent_pair(crown)
    for h in range(1, 5):
        g = 0.24 * h
        m = int(math.tau * math.sin(g) * 474 / 58)
        for k in range(m):
            q = lambda i, g_: crown * math.cos(g_) + (a * math.cos(math.tau * i / m) + b * math.sin(math.tau * i / m)) * math.sin(g_)
            w.rod([q(k, g) * 474, q(k + 0.5, g + 0.20) * 474], 15, 13, 60, JADE, normal=W.unit(q(k, g)), fill=0.80)
    w.ring(crown * 474 * math.cos(1.22), crown, 474 * math.sin(1.22), 30, 20, 46, JADE)


def build(w):
    pike(w)
    teapot(w)
    hammocks(w)
    platforms(w)
    tube(w)
    w.part = "track"
    for i in range(-9, 7):
        z = i * 88.0
        c = np.array([0.0, -700, z])
        if np.linalg.norm(c) < 1060:
            w.plate(c, UP, X, (30, 22, 430), W.BLUE)
            for e in (-1, 1):
                w.plate(c + X * 150 * e + UP * 24, UP, Z, (22, 20, 84), GOLD)
    w.part = "ground"
    for ix in range(-9, 10):
        for iz in range(-11, 8):
            c = np.array([ix * 88.0, -740.0 + (80 if abs(ix) > 3 else 0), iz * 88.0])
            if np.linalg.norm(c) < 1110 and W.unit(c) @ Z < 0.78:
                w.plate(c, UP, X, (82, 14, 82), W.BLUE)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "net", "lady", "teapot", "hammock", "head", "feet", "blanket", "rib")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Boots", "membrane": "Nightmail", "cytoplasm": ("Paw", "layers"), "sky": "Undercroft"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
