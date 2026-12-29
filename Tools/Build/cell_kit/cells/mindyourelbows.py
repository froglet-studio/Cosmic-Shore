"""The inside of a very tall chimney at bedtime, and everybody coming in at once."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "mindyourelbows"
SEED = 4523
NAME = "Eleven Thousand and One, Mind Your Elbows"
DESCRIPTION = "Nobody has made any smoke here for thirty years. The swifts have got it. They do not really have feet, not to stand on. They have got hooks, and they hang, and what they want is a nice rough wall going straight up and a lot of other people. So they go round and round the top in the evening, saying who they are. Then one of them goes in backwards. Then it is like water going down a sink, only it is birds. It takes eleven minutes. They hang up like coats, one over the edge of the next one, all the way down, and it is warm, and there is a good deal of shuffling. There is always one who comes in late. The core is the top of the old furnace, with the door shut and a face on it that somebody drew in chalk. It used to do all this by itself. It says that the company is better now, but that it does miss the toast."
ORIGIN = {
    "maker": "red bricks, soot and eleven thousand swifts",
    "today": "if there is no room then hold on to somebody",
    "needs": "a tall round brick chimney going up with rings of bricks in two colours, birds hanging on the walls in rows one over the next like tiles, a great funnel of birds coming down through the round hole at the top and winding round the core, iron rungs all the way up, a round hole of evening with a star, a furnace top in the middle with a riveted door and a chalk face, a heap of soot with a brush in it, and one bird who is late",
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


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def round_eye(w, x, y, rings, lift=505):
    """Rings laid on the core's face, from the outside in: (radius, width, team)."""
    p, n = spot(FACE, x, y, lift)
    for R, b, t in rings:
        w.ring(p, n, R, 24, b, max(6, int(math.tau * R / 30)), t)


def furnace(w):
    """It does miss the toast."""
    w.part = "iron"
    rows = 25
    for i in range(rows):
        la = -math.pi / 2 + math.pi * (i + 0.5) / rows
        m = max(6, int(math.tau * math.cos(la) * 496 / 76))
        for k in range(m):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / m)
            if d @ FACE > 0.78:
                continue
            w.plate(d * 496, d, np.cross(UP, d) + 1e-3 * X, (56, 15, 69), RUBY if i % 5 else GOLD)
    s = np.cross(UP, FACE)
    w.part = "door"
    for x in range(-6, 7):
        for y in range(-6, 7):
            r_ = math.hypot(x, y) * 48
            if r_ > 292:
                continue
            p = FACE * math.sqrt(max(1, 512 ** 2 - r_ * r_ * 0.8)) + s * 48 * x + UP * 48 * y
            w.plate(p, W.unit(FACE + (s * x + UP * y) * 0.06), s, (44, 15, 44), W.BLUE)
    w.ring(FACE * 418, FACE, 322, 46, 34, 34, GOLD)
    for k in range(20):
        g = math.tau * k / 20
        w.plate(FACE * 448 + (s * math.cos(g) + UP * math.sin(g)) * 322, FACE, UP, (19, 20, 19), RUBY)
    w.part = "chalk"
    for e in (-1, 1):
        w.ring(FACE * 533 + s * 106 * e + UP * 86, FACE, 44, 18, 17, 11, JADE)
        w.plate(FACE * 536 + s * 112 * e + UP * 78, FACE, UP, (25, 16, 25), JADE)
    m = [FACE * 532 + s * x - UP * (62 + 74 * math.cos(x / 150 * 1.35)) for x in np.linspace(-150, 150, 9)]
    w.rod(m, 21, 14, 36, JADE, normal=FACE)
    w.rod([FACE * 536 + UP * 50, FACE * 542 - UP * 14 + s * 26, FACE * 540 - UP * 20 - s * 8], 15, 14, 32, JADE, normal=FACE)
    w.part = "latch"
    w.rod([FACE * 470 + s * 390 - UP * 40, FACE * 500 + s * 270, FACE * 536 + s * 200 + UP * 20], 32, 24, 50, GOLD, normal=FACE)


def swift(w, c, up, n, t, k=1.0, spread=0.0):
    """Hung up like a coat, with its back to you."""
    s = np.cross(up, n)
    w.plate(c, n, up, (27 * k, 18 * k, 60 * k), t)
    w.plate(c + up * 42 * k, n, up, (22 * k, 19 * k, 22 * k), t if t != RUBY else GOLD)
    for e in (-1, 1):
        if spread:
            w.plate(c + s * 50 * e * k + up * 12 * k, n, W.unit(s * e - up * 0.35), (20 * k, 8, 74 * k), t)
            w.plate(c + s * 108 * e * k - up * 18 * k, n, W.unit(s * e - up * 0.95), (13 * k, 8, 64 * k), t)
        else:
            w.plate(c + s * 21 * e * k - up * 24 * k + n * 5, W.unit(n + s * e * 0.4), W.unit(up + s * e * 0.12), (13 * k, 10, 92 * k), t)
    if spread:
        for e in (-1, 1):
            w.plate(c - up * 48 * k + s * 8 * e * k, n, W.unit(-up + s * e * 0.4), (9 * k, 8, 40 * k), t)


def chimney(w):
    w.part = "roost"
    for j in range(12):
        y = -690 + 100 * j
        R = math.sqrt(1075 ** 2 - y * y)
        n = int(math.tau * R / 96)
        for k in range(n):
            a = math.tau * (k + 0.5 * (j % 2)) / n
            if math.sin(a) > 0.84 or math.sin(3 * a + 0.35 * j) + 0.6 * math.sin(5 * a - 0.5 * j) < -0.15:
                continue
            o = on_(a, 0, 1)
            d = W.unit(on_(a, y, R))
            up = W.unit(UP - d * (UP @ d))
            swift(w, d * 1070, up, -d, (JADE, JADE, GOLD, RUBY)[(k + 2 * j) % 4], 1.18)
    w.part = "rung"
    for i in range(30):
        la = -0.80 + 1.95 * i / 29
        d = at(la, 2.42)
        s = np.cross(UP, W.unit(d * np.array([1, 0, 1])))
        for e in (-1, 1):
            w.plate(d * 1050 + s * 46 * e, s, d, (13, 13, 60), GOLD)
        w.plate(d * 1018, d, s, (14, 14, 104), GOLD)


def funnel(w):
    """Like water going down a sink, only it is birds."""
    w.part = "swift"
    for e in range(3):
        for i in range(48):
            t = i / 47
            a = math.tau * e / 3 + 2.1 * math.tau * t
            y = 900 - 1130 * t
            R = 170 + 560 * min(1, (t * 1.7)) ** 0.8 + 26 * math.sin(3 * i)
            c = on_(a, y, R)
            if np.linalg.norm(c) < 610 or np.linalg.norm(c) > 1010 or (c[2] > 560 and abs(c[1]) < 260 and abs(c[0]) < 420):
                continue
            a2, t2 = a + 0.05, t + 0.05 / (2.1 * math.tau)
            f = W.unit(on_(a2, 900 - 1130 * t2, R) - c)
            n = W.unit(UP * 0.8 + on_(a, 0, 1) * 0.6)
            n = W.unit(n - f * (n @ f))
            swift(w, c, f, n, (JADE, GOLD, RUBY)[e], 0.82, 1.0)
    c = np.array([-330.0, 250.0, 760.0])                             # one bird who is late
    swift(w, c, W.unit(np.array([0.5, -0.55, -0.6])), W.unit(np.array([0.1, 0.8, 0.6])), GOLD, 1.7, 1.0)
    w.part = "rim"
    for j, R in enumerate((330, 392, 454)):
        n = int(math.tau * R / 62)
        for k in range(n):
            a = math.tau * (k + 0.5 * (j % 2)) / n
            y = math.sqrt(1085 ** 2 - R * R)
            w.plate(on_(a, y, R), W.unit(on_(a, y, R)), np.cross(UP, on_(a, 0, 1)), (54, 34, math.tau * R / n * 0.9), (RUBY, GOLD, RUBY)[j])
    w.part = "star"
    p = np.array([120.0, 1060.0, 60.0])
    for k in range(5):
        o = on_(math.tau * k / 5, 0, 1)
        w.rod([p + o * 12, p + o * 72], 20, 12, 34, JADE, normal=UP, taper=lambda t: 1.3 - 1.1 * t)


def soot(w):
    r = np.random.default_rng(6)
    c = np.array([-330.0, -760.0, 480.0])
    w.part = "soot"
    for i in range(150):
        d = W.unit(r.normal(0, 1, 3) * np.array([1, 0.5, 1]) + UP * 0.35)
        w.plate(c + d * np.array([240, 120, 200]) * r.uniform(0.8, 1), W.unit(d + r.normal(0, 0.2, 3)), W.tangent_pair(d)[0], (40, 14, 46), W.BLUE if i % 5 else RUBY)
    w.part = "brush"
    b = c + UP * 270 + X * 60
    w.rod([c + UP * 90, b], 14, 14, 52, GOLD, normal=X)
    for j in range(2):
        for k in range(18):
            o = on_(math.tau * (k + 0.5 * j) / 18, 0, 1)
            w.plate(b + UP * 16 * j + o * 58, W.unit(UP + np.cross(UP, o) * 0.3), W.unit(o - UP * 0.2), (10, 10, 84), JADE)


def build(w):
    furnace(w)
    funnel(w)
    chimney(w)
    soot(w)
    w.part = "brick"
    courses(w, lambda d, i, k: RUBY if i % 4 == 1 and k % 3 == 0 else W.BLUE, base=1156, tall=66, wide=128, hi=1.12)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "iron", "door", "chalk", "latch", "roost", "rung", "swift", "rim", "star", "soot", "brush")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flock", "membrane": "Masonry", "cytoplasm": ("Bedtime", "whorl"), "sky": "Rooftops"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Swift", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Harvestman", "element": "Charge", "count": 4},
    {"species": "Lacewing", "element": "Space", "count": 4},
]
HIVES = []
