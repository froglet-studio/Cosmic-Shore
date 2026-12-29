"""A chalk cellar with a quarter of a million bottles in it, all of them upside down."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "quarterturn"
SEED = 3659
NAME = "A Quarter Turn Every Day"
DESCRIPTION = "There is a man who turns them. That is the job. He goes along the rack with both hands, and he gives each one a quarter of a turn and a very small tip, and he does forty thousand before lunch. It has to be the same quarter and the same tip. It is to make the bits slide down into the neck. It takes six weeks. Then somebody takes the top off, and out go the bits, and in goes the cork, and it is somebody's wedding. They do not have a machine. They did have a machine. The core is a cork, with its wire on and its hat on, waiting. It is under a good deal of pressure and it says that it is absolutely fine. Do not shake anything. Do not sing the high part. There was a tenor in here in 1911 and they are still sweeping up."
ORIGIN = {
    "maker": "chalk, patience, and somebody else's wedding",
    "today": "anything will come right if you give it a small push every day",
    "needs": "long racks of bottles hung by their necks down both sides of a white tunnel, row over row over row, a man with his arms out turning two at a time, a few that have gone off, and a big cork with a wire cage and a cap",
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


def bottle(w, c, axis, k, team, foil):
    """It takes six weeks."""
    w.ring(c - axis * 34 * k, axis, 21 * k, 62 * k, 9, 7, team, fill=0.92)
    w.ring(c + axis * 18 * k, axis, 14 * k, 30 * k, 9, 5, team, fill=0.92)
    w.ring(c + axis * 48 * k, axis, 8 * k, 26 * k, 8, 5, foil, fill=0.92)


def racks(w):
    """He does forty thousand before lunch."""
    n = 0
    for e in (-1, 1):
        for row in range(7):
            f = -0.52 + 0.215 * row
            for i in range(17):
                z = -900 + 98.0 * i + 24 * (row % 2)
                o = X * e * math.cos(f) + UP * math.sin(f)
                c = np.array([0, -40.0, z]) + o * 800
                if np.linalg.norm(c) > 1095 or W.unit(c) @ Z > 0.76:
                    continue
                n += 1
                axis = W.unit(o * 0.55 - UP * 0.70 + X * e * 0.2)
                w.part = "bottle"
                bottle(w, c - o * 58, axis, 1.18, (JADE, JADE, RUBY)[(i // 3 + row // 2) % 3], GOLD)
                w.part = "rack"
                w.plate(c + o * 26, W.unit(o - UP * 0.1), Z, (110, 13, 24), W.BLUE)


def cork(w):
    """It says that it is absolutely fine."""
    lean = W.unit(UP + Z * 0.22)
    a, b = W.tangent_pair(lean)
    w.part = "cap"
    for j, (r, h) in enumerate(((52, 610), (112, 607), (172, 600), (232, 588))):
        m = int(math.tau * r / 54)
        for k in range(m):
            f = math.tau * (k + 0.5 * (j % 2)) / m
            o = a * math.cos(f) + b * math.sin(f)
            w.plate(lean * h + o * r, W.unit(lean + o * 0.05 * j), o, (math.tau * r / m * 0.92, 16, 55), RUBY if j != 1 else GOLD)
    w.ring(lean * 562, lean, 272, 44, 16, 32, RUBY)
    w.part = "wire"
    for k in range(4):
        f = math.tau * (k + 0.5) / 4
        o = a * math.cos(f) + b * math.sin(f)
        pts = [lean * 540 + o * 250, lean * 400 + o * 420, lean * 180 + o * 505, lean * -120 + o * 520]
        for e in (-1, 1):
            s = np.cross(lean, o)
            q = [p + s * 13 * e * math.cos(0.9 * i * math.pi) for i, p in enumerate(W.resample(pts, 60))]
            w.rod(q, 13, 13, 42, GOLD, normal=o)
    w.ring(lean * -130, lean, 526, 22, 20, 78, GOLD)
    k0 = W.unit(Z - lean * (Z @ lean))
    c = lean * -130 + k0 * 560
    for j in range(5):                                           # where it is twisted
        w.ring(c + k0 * 16 * j - lean * 8 * j, k0, 17 - 2 * j, 13, 10, 6, GOLD)


def turner(w):
    """There is a man who turns them."""
    w.part = "man"
    for x, z, team, k in ((-350, 640, GOLD, 2.3), (560, -640, RUBY, 2.1)):
        c = np.array([x, -640.0, z], float)
        f = -X if x < 0 else X
        person(w, c, UP, f, team, W.BLUE, k, ((1.1, 1.0), (1.1, 0.3)))
    w.part = "candle"
    for x, z in ((-200, 760), (330, 700)):
        c = np.array([x, -640.0, z], float)
        turned(w, c, UP, [(0, 26), (12, 26)], lambda t, f: GOLD, 14, 24, 8)
        w.ring(c + UP * 48, UP, 11, 70, 9, 5, W.BLUE)
        w.rod([c + UP * 90, c + UP * 134], 21, 10, 24, RUBY, normal=Z, taper=lambda t: 1.1 - 0.8 * t)


def gone_off(w):
    """They are still sweeping up."""
    w.part = "spray"
    r = np.random.default_rng(19)
    for c, go in ((np.array([-560.0, 420, 520]), W.unit(np.array([0.75, 0.5, 0.3]))), (np.array([590.0, 380, 430]), W.unit(np.array([-0.7, 0.62, 0.35])))):
        u, v = W.tangent_pair(go)
        for k in range(20):
            o = u * r.normal(0, 0.30) + v * r.normal(0, 0.30)
            t = W.unit(go + o)
            pts = [c + t * d - UP * 0.0011 * d * d for d in np.linspace(40, r.uniform(240, 470), 7)]
            if min(np.linalg.norm(p) for p in pts) > 480 and max(np.linalg.norm(p) for p in pts) < 1090:
                w.rod(pts, 13, 9, 40, GOLD if k % 3 else W.BLUE, normal=Z, taper=lambda t: 1.1 - 0.6 * t)
        w.part = "burst"
        bottle(w, c - go * 60, go, 1.9, JADE, RUBY)
        w.part = "spray"


def build(w):
    cork(w)
    turner(w)
    gone_off(w)
    racks(w)
    w.part = "chalk"
    for i in range(24):
        z = -1010 + 76.0 * i
        for k in range(34):
            f = -0.66 + (math.pi + 1.32) * (k + 0.5 * (i % 2)) / 34
            R = min(900.0, math.sqrt(max(1.0, 1140.0 ** 2 - z * z)) - 8)
            o = X * math.cos(f) + UP * math.sin(f)
            c = o * R + UP * -30 + Z * z
            if W.unit(c) @ Z < 0.80 and np.linalg.norm(c) < 1150:
                w.plate(c, o, Z, (R * (math.pi + 1.32) / 34 * 0.93, 17, 71), W.BLUE)
    w.part = "ground"
    for ix in range(-8, 9):
        for iz in range(-11, 10):
            c = np.array([ix * 88.0, -650.0, iz * 88.0])
            if 480 < np.linalg.norm(c) < 1120 and W.unit(c) @ Z < 0.84:
                w.plate(c, UP, X, (82, 14, 82), RUBY if abs(ix) == 2 and iz % 2 else W.BLUE)
    w.part = "floor"
    floor(w, W.unit(UP + Z * 0.22), FLOOR, lambda d: GOLD if (int(math.asin(max(-1, min(1, float(d @ W.unit(UP + Z * 0.22))))) * 7) + int(3 * d[0])) % 5 == 0 else None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cap", "wire", "man", "candle", "burst", "spray", "bottle", "rack")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shields", "membrane": "Chairstack", "cytoplasm": ("Horology", "streams"), "sky": "Pantry"}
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
    {"species": "Weaver", "element": "Space", "count": 4},
]
HIVES = []
