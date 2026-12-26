"""Three houses against the wall of a cave, and somebody outside who has to have a sit down."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, stare, turned

KEY = "doctorsnote"
SEED = 2029
NAME = "He Has a Note from His Doctor"
DESCRIPTION = "The core is the wolf. He has done the straw one. That was a good clean huff, and it went everywhere, and he felt it a bit in the side. He did the sticks. It took him two goes, and there were spots in front of his eyes, and one of the pigs asked if he was all right. Now there is the brick one. He has had a good look at it. He has put his ear on it. They have come to the window, all three of them, with a glass of water and a chair, because they were getting worried. He has given them the note. It says no huffing. It says that he may puff, if it is a warm day, and not uphill. They have read it, and they have passed it round. It has gone rather quiet. The littlest pig has said that there is soup. There was always soup. He only had to knock."
ORIGIN = {
    "maker": "a wolf, three houses, and a bad chest",
    "today": "some people have never thought of knocking",
    "needs": "a very tired wolf with his tongue out, a straw house still going round in the air, a heap of sticks, and three pigs at the window of a brick one",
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


def wolf(w):
    """There were spots in front of his eyes."""
    f, s = FACE, np.cross(UP, FACE)
    w.part = "face"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.33 * e, 0.22, ((22, RUBY, 40), (58, W.BLUE, 32), (82, GOLD, 18)), lid=0.3, colour=JADE)
        limb(w, [dirn(0.16 * e, 0.60) * 490, dirn(0.34 * e, 0.54) * 496, dirn(0.54 * e, 0.36) * 488], 16, RUBY, 38)
        for i in range(5):                                      # ears, not very high up today
            for j in range(-2, 3):
                if abs(j) > 2.6 - 0.55 * i:
                    continue
                c = UP * (420 + 54 * i) + s * e * (250 + 30 * i + 0) + s * 44 * j - f * (20 - 6 * i)
                w.plate(c, W.unit(f + s * 0.25 * e), UP, (42, 20, 52), GOLD if abs(j) < 1.4 - 0.4 * i else JADE)
        for i in range(4):
            limb(w, [dirn(0.70 * e, -0.05 - 0.20 * i) * 480, dirn(0.86 * e, -0.16 - 0.20 * i) * 560, dirn(0.98 * e, -0.30 - 0.20 * i) * 600], 24, JADE, 34, lambda t: 1.2 - 0.9 * t)
    w.part = "snout"
    a, b = dirn(0, -0.10) * 440, dirn(0, -0.16) * 690
    limb(w, [a, (a + b) / 2 + UP * 6, b], 98, JADE, 46, lambda t: 1.15 - 0.45 * t)
    ball(w, b + f * 34 + UP * 34, 40, UP, RUBY, 24, 9)
    limb(w, [dirn(0, -0.40) * 450, dirn(0, -0.44) * 560, dirn(0, -0.44) * 650], 62, JADE, 40, lambda t: 1.1 - 0.3 * t)
    w.part = "tongue"
    P = W.resample([dirn(0.05, -0.33) * 560, dirn(0.07, -0.36) * 680, f * 640 - UP * 340 + s * 70, f * 620 - UP * 450 + s * 74], 38)
    for p0, p1 in zip(P, P[1:]):
        g = W.unit(p1 - p0)
        n = W.unit(np.cross(s, g))
        for j in (-1, 0, 1):
            w.plate((p0 + p1) / 2 + s * 34 * j, n, g, (32, 14, 37), RUBY)
    w.part = "spots"
    for i in range(8):
        g = math.tau * i / 8
        c = UP * (560 + 24 * math.sin(3 * g)) + (X * math.cos(g) + Z * math.sin(g)) * 330 + UP * 60
        for k in range(4):
            o = UP * math.cos(math.pi * k / 4) + W.unit(np.cross(UP, c)) * math.sin(math.pi * k / 4)
            w.plate(c + W.unit(c * np.array([1, 0, 1])) * 4 * k, W.unit(c * np.array([1, 0, 1])), o, (9, 7, 58), GOLD)


def straw(w):
    """It went everywhere."""
    w.part = "straw"
    c0 = np.array([610.0, 330.0, 420.0])
    for i in range(210):
        t = i / 210
        g = i * 2.39996
        r = 60 + 230 * math.sqrt(t)
        c = c0 + X * r * math.cos(g) + UP * (r * 0.8 * math.sin(g)) + Z * 190 * math.sin(i * 1.7) * t
        if not 540 < np.linalg.norm(c) < 1090:
            continue
        o = W.unit(-X * math.sin(g) + UP * math.cos(g) + 0.5 * np.array([math.sin(i), math.cos(i * 1.3), math.sin(i * 2.1)]))
        w.plate(c, W.tangent_pair(o)[0], o, (8, 8, 58 + 20 * math.sin(i * 0.7)), GOLD)
    p, f, u, s = loose(c0 + UP * 20, W.unit(UP + X * 0.5), Z)      # the door has nearly had enough
    for i in (-1, 0, 1):
        for j in range(-2, 3):
            w.plate(p(0, 34 * j, 34 * i), f, u, (32, 13, 32), RUBY)
    ball(w, p(16, 0, 36), 8, UP, JADE, 9, 6)


def sticks(w):
    """It took him two goes."""
    w.part = "sticks"
    c0 = at(-0.42, 0.62) * 850
    for i in range(46):
        g = i * 2.39996
        r = 150 * math.sqrt((i % 23) / 23)
        c = c0 + X * r * math.cos(g) + Z * r * math.sin(g) + UP * (14 * (i // 5) - 60 - 0.25 * r)
        o = W.unit(np.array([math.cos(i * 1.9), 0.55 * math.sin(i * 2.7), math.sin(i * 1.9)]))
        limb(w, [c - o * 96, c, c + o * 96], 9, RUBY if i % 4 else JADE, 40)
    for e in (-1, 1):                                           # that bit is still up
        limb(w, [c0 + X * 130 * e - UP * 80, c0 + X * 128 * e + UP * 120], 12, RUBY, 40)
    for e in (-1, 1):
        limb(w, [c0 + X * 160 * e + UP * 110, c0 + UP * 236], 12, RUBY, 40)


def bricks(w):
    """They were getting worried."""
    w.part = "bricks"
    c = at(-0.06, 2.52) * 850
    n = W.unit(-c * np.array([1, 0, 1]) + Z * 560)
    s = np.cross(UP, n)
    q = lambda x, y, z=0.0: c + s * x + UP * y + n * z          # noqa: E731
    for j in range(9):
        for i in range(-4, 5):
            x = 44 * i + (22 if j % 2 else 0)
            y = 40 * j - 180
            if -82 < x < 122 and 0 <= y < 130 or -160 < x < -100 and y < -30:
                continue
            w.plate(q(x, y), n, s, (37, 40, 41), RUBY if (i + 2 * j) % 5 else W.BLUE)
    for e in (-1, 1):
        for j in range(5):
            for z in range(3):
                w.plate(q(e * (222 - 48 * j), 192 + 34 * j, 26 - 52 * z), W.unit(UP + s * 0.75 * e), n, (56, 16, 49), JADE)
    for j in range(4):
        w.ring(q(128, 330 + 34 * j, -30), UP, 32, 22, 30, 7, RUBY, fill=0.93)
    for i in range(7):                                          # soup
        ball(w, q(128 + 24 * math.sin(i * 1.1), 480 + 36 * i, -30), 12 + 3.4 * i, UP, W.BLUE, 15, 7)
    for e in (-1, 1):
        w.plate(q(20 + 108 * e, 64, 26), n, UP, (12, 12, 140), GOLD)
        w.plate(q(20, 64 + 70 * e, 26), n, s, (12, 12, 216), GOLD)
    for i in range(3):
        for j in range(4):
            w.plate(q(-148 + 26 * i, -176 + 36 * j, 8), n, UP, (24, 14, 34), GOLD)
    w.part = "pig"
    for i, (x, y, k) in enumerate(((-42, 40, 1.0), (30, 52, 1.12), (92, 26, 0.78))):
        h = q(x, y, 54)
        ball(w, h, 40 * k, UP, GOLD, 24, 10)
        w.ring(h + n * 44 * k, n, 13 * k, 16, 20, 8, JADE, fill=0.94)
        for e in (-1, 1):
            w.plate(h + n * 38 * k + s * 17 * k * e + UP * 16 * k, n, UP, (10, 9, 13), RUBY)
            w.plate(h + s * 24 * k * e + UP * 42 * k + n * 10, W.unit(n + s * 0.3 * e), W.unit(UP + s * 0.5 * e), (22 * k, 9, 28 * k), JADE)
    w.part = "kind"                                             # a glass of water, and a chair
    limb(w, [q(-66, 12, 70), q(-84, 6, 120), q(-96, 24, 160)], 11, GOLD, 24)
    turned(w, q(-100, 18, 176), UP, [(0, 19), (54, 27)], lambda t, a: JADE, course=24, pane=22, thick=7)
    a = q(-60, -150, 190)
    box(w, a, s, UP, n, (92, 15, 88), GOLD)
    for e in (-1, 1):
        for z in (-36, 36):
            limb(w, [a + s * 38 * e + n * z - UP * 10, a + s * 40 * e + n * z - UP * 84], 8, GOLD, 32)
        limb(w, [a + s * 38 * e - n * 36, a + s * 38 * e - n * 42 + UP * 110], 8, GOLD, 32)
    for j in range(3):
        w.plate(a - n * 40 + UP * (44 + 28 * j), n, s, (18, 9, 78), GOLD)
    w.part = "note"                                             # it says no huffing
    a = np.array([-150.0, -590.0, 640.0])
    m = W.unit(Z + UP * 0.35)
    v = np.cross(m, X)
    for i in range(3):
        for j in range(4):
            w.plate(a + X * 46 * (i - 1) + v * 44 * (j - 1.5), m, v, (44, 9, 42), W.BLUE)
    for j in range(5):
        w.plate(a + X * (8 * (j % 2)) + v * (70 - 32 * j) + m * 12, m, X, (9, 7, 112 - 18 * (j % 3)), RUBY)


def build(w):
    wolf(w)
    straw(w)
    sticks(w)
    bricks(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z < -0.15 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.90, -1.02)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "snout", "tongue", "spots", "pig", "kind", "bricks", "note", "sticks", "straw", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 40, UP * 40, UP, 118),
    "bricks": eye(Z * 960 - X * 160, at(-0.02, 2.50) * 850, UP, 86),
    "straw": eye(Z * 980 + X * 160 + UP * 60, np.array([600.0, 300.0, 420.0]), UP, 88),
    "back": eye(X * 640 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
}
PARTS = {"nucleus": "Shattered", "membrane": "Clockwork", "cytoplasm": ("Leaf", "streams"), "sky": "Smoke"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Warthog", "element": "Mass", "count": 4},
    {"species": "Wolf", "element": "Time", "count": 4},
    {"species": "Leopard", "element": "Charge", "count": 4},
    {"species": "Siskin", "element": "Space", "count": 4},
    {"species": "Beetle", "element": "Mass", "count": 3},
]
HIVES = []
