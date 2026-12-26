"""A very small hole in a hill, with a very big cave behind it, that breathes."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, turned, angle, line

KEY = "hadmyhat"
SEED = 3671
NAME = "It Breathed In and Had My Hat"
DESCRIPTION = "Two brothers were out after a deer, and they heard a whistling noise, and it was coming out of the grass. There was a hole there about as big as a bucket. One of them bent down to look, and it blew his hat off. That was a very good trick. So the next day they came back with all of their friends, and he said, watch this, and he bent down, and it breathed in. It has got the hat now. It is because of the weather. When the sky is heavy then the cave breathes in, and when the sky is light then it breathes out, and there is a hundred and fifty miles of it in there and only the one nose. The core is the breath. It has been collecting. It has got a bishop's and a cook's and nine off a wedding, and it is about to let go of the lot."
ORIGIN = {
    "maker": "a big cave, a small door, and the weather",
    "today": "never do it twice for your friends",
    "needs": "long blue ribbons of wind pouring in at a small opening and winding round and round the cave, hats of every kind riding on them, a round face with its cheeks blown out, and two men holding on to a post",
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


def way(k, t, out=0.0):
    """There is a hundred and fifty miles of it in there."""
    g = 0.6 + math.tau * k / 9 + 5.4 * t
    r = 560 + 440 * t ** 0.8 + out
    la = 0.62 * math.sin(2.0 * t * math.pi + k * 1.3) * (0.4 + 0.8 * t)
    axis = W.unit(Z + UP * 0.12)
    a, b = np.cross(UP, axis), W.unit(UP - axis * (UP @ axis))
    return ((a * math.cos(g) + b * math.sin(g)) * math.cos(la) - axis * math.sin(la)) * r


def wind(w):
    """It breathed in."""
    w.part = "wind"
    for k in range(9):
        for lane, team in ((-1, W.BLUE), (0, JADE), (1, W.BLUE)):
            pts = [way(k, t, 30 * lane) + UP * 12 * lane for t in np.linspace(0, 1, 70)]
            p = W.resample(pts, 62)
            for i in range(1, len(p) - 1):
                t = W.unit(p[i + 1] - p[i - 1])
                n = W.unit(p[i]) if lane == 0 else W.unit(W.unit(p[i]) + UP * 0.3 * lane)
                if np.linalg.norm(p[i]) < 1090 and W.unit(p[i]) @ Z < 0.90 and (lane == 0 or (i + k) % 4):
                    w.plate(p[i], n, t, (17 if lane else 26, 9, 56), team)


def hat(w, c, up, kind, k, team, band):
    """It has got the hat now."""
    q = lambda h: c + up * h * k
    if kind == "bowler":
        turned(w, q(0), up, [(0, 46 * k), (30 * k, 45 * k), (54 * k, 26 * k), (60 * k, 4 * k)], lambda t, f: band if t < 0.25 else team, 24 * k, 26 * k, 8)
        w.ring(q(-3), up, 60 * k, 26 * k, 9, 18, team, face="axis")
    elif kind == "top":
        turned(w, q(0), up, [(0, 40 * k), (100 * k, 46 * k), (101 * k, 6 * k)], lambda t, f: band if t < 0.22 else team, 28 * k, 28 * k, 8)
        w.ring(q(-3), up, 58 * k, 30 * k, 9, 17, team, face="axis")
    elif kind == "cook":
        turned(w, q(0), up, [(0, 38 * k), (44 * k, 38 * k), (70 * k, 66 * k), (100 * k, 58 * k), (118 * k, 10 * k)], lambda t, f: band if t < 0.14 else team, 26 * k, 28 * k, 8)
    elif kind == "witch":
        turned(w, q(0), up, [(0, 44 * k), (60 * k, 24 * k), (132 * k, 5 * k)], lambda t, f: band if t < 0.18 else team, 26 * k, 26 * k, 8)
        w.ring(q(-3), up, 66 * k, 38 * k, 9, 18, team, face="axis")
    elif kind == "straw":
        turned(w, q(0), up, [(0, 42 * k), (34 * k, 42 * k), (35 * k, 6 * k)], lambda t, f: band if t < 0.45 else team, 18 * k, 26 * k, 8)
        for r in (62, 88):
            w.ring(q(-3), up, r * k, 23 * k, 9, int(r / 3.4), team, face="axis")
    else:                                                        # a crown, off somebody who should have known better
        for j in range(10):
            g = math.tau * j / 10
            a, b = W.tangent_pair(up)
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(q(16) + o * 44 * k, o, up, (25 * k, 10, 34 * k), team)
            if j % 2 == 0:
                w.plate(q(46) + o * 46 * k, o, up, (13 * k, 10, 26 * k), band)


def hats(w):
    kinds = ("bowler", "straw", "cook", "top", "witch", "crown", "straw", "bowler", "top", "cook", "straw", "witch")
    w.part = "hat"
    n = 0
    for k in range(9):
        for t in (0.20, 0.47, 0.70, 0.93):
            c = way(k, t, -30 if t > 0.5 else 60)
            if W.unit(c) @ Z > 0.80 or np.linalg.norm(c) < 600 or np.linalg.norm(c) > 1010:
                continue
            up = W.unit(-W.unit(c) + UP * 0.7 * math.sin(3 * n) + X * 0.5 * math.cos(2 * n) + Z * 0.6)
            team, band = ((RUBY, GOLD), (GOLD, RUBY), (GOLD, JADE), (RUBY, JADE))[n % 4]
            hat(w, c + up * 24, up, kinds[n % 12], 1.25, team, band)
            n += 1


def face(w):
    """The core is the breath."""
    w.part = "face"
    s = np.cross(UP, FACE)
    for e in (-1, 1):
        p, o = spot(FACE, 0.52 * e, -0.20, 402)
        ball(w, p, 148, o, RUBY, 44, 14, skip=lambda q, o=o: q @ o < 0.30)
        stare(w, FACE, UP, 0.30 * e, 0.32, ((17, W.BLUE, 24), (50, JADE, 26)))
        arc(w, FACE, UP, [(0.14 * e, 0.60), (0.32 * e, 0.66), (0.50 * e, 0.58)], 30, 22, GOLD)
    for r, team in ((34, GOLD), (66, GOLD)):
        p, o = spot(FACE, 0, -0.30, 500)
        w.ring(p + o * (18 if r < 50 else 0), o, r, 28, 18, int(r / 5), team, face="axis")


def brothers(w):
    """Holding on to a post."""
    w.part = "post"
    c = np.array([-420.0, -640, 560])
    w.rod([c, c + UP * 330], 30, 30, 50, GOLD, normal=Z)
    w.part = "brother"
    for h, coat, k in ((150, JADE, 1.9), (268, RUBY, 1.7)):
        p, f, u, s = loose(c + UP * h - X * 26 * 0, W.unit(-X * 0.95 + UP * 0.25 + Z * 0.35) * -1, UP)
        # blown out flat: the hands are on the post and the feet are in the air
        away = W.unit(X * 0.9 + UP * 0.22 + Z * 0.30)
        side = W.unit(np.cross(away, UP))
        for e in (-1, 1):
            w.rod([c + UP * h + side * 12 * e + away * 24, c + UP * h + away * 62 * k * 0.6 + side * 15 * e], 12, 12, 26, coat, normal=UP)
        limb(w, [c + UP * h + away * 44 * k, c + UP * h + away * 88 * k], 15 * k, coat, 22 * k)
        ball(w, c + UP * (h + 24 * k) + away * 40 * k, 13 * k, UP, GOLD, 13 * k, 7)
        for e in (-1, 1):
            limb(w, [c + UP * h + away * 92 * k + side * 9 * k * e, c + UP * (h + 5 * e) + away * 146 * k + side * 14 * k * e], 7 * k, W.BLUE, 22 * k)


def build(w):
    face(w)
    brothers(w)
    hats(w)
    wind(w)
    w.part = "rock"
    courses(w, lambda d, i, k: W.BLUE, base=1134, tall=90, wide=100, hole=lambda d: angle(d, W.unit(np.array([0.55, 0.45, 0.25]))) < 0.17, bump=lambda d: 20 * (math.sin(7 * d[0]) * math.sin(6 * d[1] + 1) > 0.25))
    w.part = "hole"
    m = W.unit(np.array([0.55, 0.45, 0.25]))
    w.ring(m * 1118, m, 176, 44, 24, 24, GOLD, face="axis")
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "post", "brother", "hat", "hole", "wind")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windings", "membrane": "Ripples", "cytoplasm": ("Leaf", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "WeaverBird", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Dragonfly", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
