"""The bottom of a very still pool in a wood, with somebody kneeling at the edge of it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned

KEY = "asksaboutme"
SEED = 2099
NAME = "He Never Asks About Me"
DESCRIPTION = "He came for a drink. It was a warm day, and he bent down, and then he saw somebody. The core is the reflection. That was before lunch. He says how fine its eyes are, and it has to say so back. He sighs, and it sighs. He turns to show the side that he likes, and it turns, and it gets water up its nose. It has not got anything against him. He is very nice looking. But it has seen that face every time that it has ever had any work, and it would have liked, only once, to be asked how it was. There was a heron this morning. That was a good job. That was all standing about. There is a girl in the trees who says the ends of his sentences, and nobody has ever looked at her either. The reflection has seen her. It has been trying for an hour to point."
ORIGIN = {
    "maker": "a pool, a warm day, and a good-looking boy",
    "today": "it is hard to get a word in when someone is looking at himself",
    "needs": "the under side of a pool with rings going out on it, a boy's face leaning in from above, flowers growing all round the edge, and a face below that has had enough",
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


def dirn(x, y):
    """A place on the core's face: x to the side and y up, in radians from the front."""
    s = np.cross(UP, FACE)
    return W.unit((FACE * math.cos(y) + UP * math.sin(y)) * math.cos(x) + s * math.sin(x))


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


def person(w, c, look, team, other, k):
    """Somebody with a face. Returns a way to place things on them, and the head."""
    p, f, u, s = loose(c, UP, look)
    q = lambda x, y, z=0.0: p(x * k, y * k, z * k)              # noqa: E731
    turned(w, q(0, -96), UP, [(0, 46 * k), (60 * k, 36 * k), (100 * k, 34 * k), (122 * k, 14 * k)], lambda t, a: team, course=32, pane=34, thick=10)
    h = q(4, 58)
    ball(w, h, 32 * k, UP, other, 22, 10)
    for e in (-1, 1):
        w.plate(h + f * 32 * k + s * 12 * k * e + u * 5 * k, f, UP, (12 * k, 9, 15 * k), RUBY if other != RUBY else JADE)
    w.plate(h + f * 32 * k - u * 13 * k, f, s, (7 * k, 9, 20 * k), RUBY if other != RUBY else JADE)
    return q, f, u, s, h


def countenance(w, c, r, look, up, skin, hair, fond):
    """The one face, twice."""
    f = W.unit(look)
    u = W.unit(up - f * float(up @ f))
    s = np.cross(u, f)
    k = r / 440.0
    def on(x, y, h=1.0):
        return c + W.unit((f * math.cos(y) + u * math.sin(y)) * math.cos(x) + s * math.sin(x)) * r * h
    for e in (-1, 1):
        m = W.unit(on(0.30 * e, 0.10) - c)
        a = W.unit(np.cross(u, m))
        b = np.cross(m, a)
        for q, team, wide in ((20, RUBY, 40), (56, W.BLUE, 32), (82, JADE if skin != JADE else GOLD, 18)):
            many = max(5, int(math.tau * q * k / max(17, 34 * k)))
            for i in range(many):
                g = math.tau * i / many
                o = a * math.cos(g) + b * math.sin(g)
                shift = u * (24 * k if q == 20 and not fond else 0)      # it has rolled them
                w.plate(c + m * r * (1.075 if q == 20 else 1.06) + o * q * k + shift, m, o, (math.tau * q * k / many * 0.92, 14 * max(k, 0.6), wide * k), team)
        lift = 0.10 if fond else -0.02
        limb(w, [on(0.12 * e, 0.36 + (0.08 if fond else 0.02), 1.10), on(0.30 * e, 0.42 + lift, 1.12), on(0.50 * e, 0.34 + (0 if fond else 0.08), 1.10)], 15 * k, hair, max(18, 38 * k))
    limb(w, [on(0, 0.12, 1.04), on(0, -0.02, 1.13), on(0, -0.12, 1.16)], 26 * k, skin, max(18, 34 * k), lambda t: 0.8 + 0.5 * t)
    line = [(-0.20, -0.27), (0, -0.36), (0.20, -0.27)] if fond else [(-0.22, -0.36), (0, -0.31), (0.22, -0.34)]
    limb(w, [on(x, y, 1.08) for x, y in line], 15 * k, RUBY if hair != RUBY else JADE, max(18, 34 * k))
    for row in range(3):                                        # very good hair
        n = 15 - 2 * row
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.19
            y = 0.66 + 0.26 * row - 0.16 * x * x
            q = on(x, y, 1.07)
            o = W.unit(q - c)
            w.ring(q + o * 10 * k, W.unit(np.cross(o, u) + o * 0.2), 34 * k, 30 * k, 22 * k, 7, hair, fill=0.94)


def two_of_them(w):
    """He sighs, and it sighs."""
    w.part = "face"
    countenance(w, np.zeros(3), 440, FACE, UP, GOLD, RUBY, False)
    w.part = "boy"
    c = at(0.52, 0.52) * 820
    look = W.unit(-c * 0.55 + Z * 620 - UP * 60)
    ball(w, c, 168, UP, GOLD, 40, 15)
    countenance(w, c, 168, look, W.unit(UP + X * 0.25), GOLD, RUBY, True)
    a = c - UP * 60 + X * 190                                   # leaning on his elbow
    limb(w, [a + UP * 90, a, a - UP * 60 - X * 50], 58, JADE, 44)


def water(w):
    """And rings going out on it."""
    w.part = "surface"
    for k, (cx, cz) in enumerate(((330.0, 330.0), (-420.0, 120.0), (60.0, -480.0))):
        for j in range(5):
            r = 90 + 88 * j
            n = int(math.tau * r / 64)
            for i in range(n):
                g = math.tau * (i + 0.5 * (j % 2)) / n
                q = np.array([cx + r * math.cos(g), 560.0 + 16 * (j % 2), cz + r * math.sin(g)])
                if np.linalg.norm(q) > 1080 or any(math.hypot(q[0] - ox, q[2] - oz) < 90 + 88 * 4 for m, (ox, oz) in enumerate(((330.0, 330.0), (-420.0, 120.0), (60.0, -480.0))) if m < k):
                    continue
                w.plate(q, W.unit(UP + 0.35 * (X * math.cos(g) + Z * math.sin(g)) * (-1) ** j), X * -math.sin(g) + Z * math.cos(g), (40, 11, math.tau * r / n * 0.94), JADE if j % 2 == 0 else W.BLUE)


def flowers(w):
    """They will be named after him, which is typical."""
    w.part = "flower"
    for i in range(15):
        g = math.tau * i / 15 + 0.2
        la = (-0.05, -0.34, -0.60)[i % 3]
        c = at(la, g) * (880 + 30 * (i % 2))
        if c[2] > 640 or (c @ at(0.52, 0.52)) > 640:
            continue
        n = W.unit(-c * np.array([1, 0.2, 1]) + Z * 330)
        s = W.unit(np.cross(UP, n))
        u = np.cross(n, s)
        team = (W.BLUE, JADE, GOLD)[i % 3]
        for m in range(6):
            a = math.tau * m / 6
            o = s * math.cos(a) + u * math.sin(a)
            for j in range(3):
                w.plate(c + o * (44 + 34 * j) + n * 8 * j, W.unit(n - o * 0.25), o, ((44, 52, 26)[j], 11, 33), JADE if team == W.BLUE else team)
        turned(w, c, n, [(0, 18), (34, 28), (66, 40)], lambda t, q: RUBY if t > 0.7 or team == GOLD else GOLD, course=22, pane=22, thick=8)
        limb(w, [c - n * 10, c - n * 60 - UP * 40, c * 1.10 - UP * 110, c * 1.06 - UP * 210], 9, JADE, 40)


def girl(w):
    """Nobody has ever looked at her either."""
    w.part = "girl"
    c = at(0.26, 2.56) * 880
    q, f, u, s, h = person(w, c, W.unit(-c * np.array([1, 0, 1]) + Z * 520), W.BLUE, JADE, 1.2)
    for i in range(9):
        a = math.pi * (i / 8) 
        o = s * math.cos(a) + u * math.sin(a) * 0.9
        limb(w, [h + o * 34, h + o * 46 - u * 40, h + o * 44 - u * 96], 10, RUBY, 26)
    limb(w, [q(4, 14, 30), q(34, 20, 40), q(52, 52, 14)], 11, JADE, 24)
    limb(w, [q(4, 14, -30), q(24, -20, -36), q(40, -30, -10)], 11, JADE, 24)
    w.part = "point"                                            # it has been trying for an hour
    ps = np.cross(UP, FACE)
    limb(w, [-ps * -1 * 0 + FACE * 360 + ps * -330 - UP * 200, FACE * 420 + ps * -500 - UP * 160, FACE * 330 + ps * -640 - UP * 20], 30, GOLD, 38)
    limb(w, [FACE * 330 + ps * -648 - UP * 10, FACE * 310 + ps * -690 + UP * 66], 12, GOLD, 30)


def build(w):
    two_of_them(w)
    girl(w)
    flowers(w)
    water(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.1 else RUBY if d[1] > 0 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.10, -1.02)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "boy", "point", "girl", "flower", "surface", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "boy": eye(Z * 940 - X * 100, at(0.52, 0.52) * 860, UP, 88),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
    "girl": eye(Z * 860 - X * 200, at(0.24, 2.56) * 880, UP, 84),
}
PARTS = {"nucleus": "Masks", "membrane": "Ripples", "cytoplasm": ("Lilypond", "layers"), "sky": "River"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Dragonfly", "element": "Mass", "count": 4},
    {"species": "WaterStrider", "element": "Time", "count": 4},
    {"species": "Backswimmer", "element": "Charge", "count": 4},
    {"species": "Butterfly", "element": "Space", "count": 4},
    {"species": "TreeFrog", "element": "Mass", "count": 3},
]
HIVES = []
