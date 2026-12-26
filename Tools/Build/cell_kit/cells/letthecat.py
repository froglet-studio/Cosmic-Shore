"""A round cave with nineteen days of dominoes stood up in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, turned

KEY = "letthecat"
SEED = 1889
NAME = "Nobody Let the Cat In"
DESCRIPTION = "It took nineteen days. They came in here because there is no wind, and no floorboards, and no children. They stood them up one at a time, holding their breath. It starts by the door. It goes all the way round, and then it goes round again, further in, and there is a part with stairs, and at the very end there is a bell. There are a great many people coming to see it on Saturday. There will be a man from a newspaper. Somebody has made a sign that says nobody is to run, or sneeze, or lean. The core is the ball that you roll at the first one. It is sitting very, very still. Nobody has looked behind it. There is a cat in here. It got in on the ninth day, for the warm. It has been extremely good. It has just seen that they wobble."
ORIGIN = {
    "maker": "nineteen days, and holding your breath",
    "today": "each one only has to touch the next, and it goes all the way round",
    "needs": "one long line of standing dominoes, with spots, winding round and round the walls to a bell at the back, and a cat with one paw up",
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


TURNS = 3.1
SPOTS = {1: ((0, 0),), 2: ((-1, -1), (1, 1)), 3: ((-1, -1), (0, 0), (1, 1)), 4: ((-1, -1), (1, 1), (-1, 1), (1, -1)), 5: ((-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)), 6: ((-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1))}


def way(t):
    """It goes all the way round, and then it goes round again."""
    g = -2.0 + math.tau * TURNS * t
    a = 0.86 + 2.02 * t ** 0.92
    return (Z * math.cos(a) + (X * math.cos(g) + UP * math.sin(g)) * math.sin(a)) * 1095


def domino(w, foot, up, go, tall, team, k):
    """Stood up one at a time."""
    up = W.unit(up)
    go = W.unit(go - up * float(go @ up))
    s = np.cross(go, up)
    wide = tall * 0.50
    c = foot + up * tall * 0.5
    spot = GOLD if team != GOLD else JADE
    for e in (-1, 1):
        w.plate(c + up * tall * 0.25 * e, go, up, (wide, 22, tall * 0.485), team)
        if tall < 105:
            continue
        for x, y in SPOTS[1 + int(5.999 * abs(math.sin(k * (3.1 + e))))]:
            for f in (-1, 1):
                w.plate(c + up * (tall * 0.25 * e + y * tall * 0.145) + s * x * wide * 0.27 + go * 15 * f, go * f, up, (tall * 0.095, 7, tall * 0.095), spot if team != W.BLUE else GOLD)


def line(w):
    w.part = "domino"
    P = W.resample([way(t) for t in np.linspace(0, 1, 900)], 92)
    n = len(P) - 1
    w.stood = []
    for i, (a, b) in enumerate(zip(P, P[1:])):
        d = W.unit(a)
        t = i / n
        go = W.unit(b - a)
        lift = 0
        tall = 205 - 80 * t
        k = i % 24
        if 0.18 < t < 0.92 and k > 13:                          # the part with stairs
            h = 5 - abs(k - 18.5)
            lift = 26 * h
            w.part = "step"
            w.plate(d * (1095 - lift * 0.5), go, d, (tall * 0.72, 64, lift + 8), W.BLUE)
            w.part = "domino"
        domino(w, d * (1080 - lift), -d, go, tall, (RUBY, RUBY, JADE, JADE, GOLD, GOLD)[(i // 2) % 6], i)
        w.stood.append((d, go, tall))
    w.part = "mat"                                              # so that they do not slip
    for i, (a, b) in enumerate(zip(P, P[1:])):
        d = W.unit(a + b)
        w.plate(d * 1112, d, W.unit(b - a), (190 - 60 * i / n, 14, 88), W.BLUE)


def bell(w):
    """At the very end."""
    w.part = "bell"
    c = -Z * 1010 + UP * 0
    turned(w, c + Z * 10, Z, [(0, 104), (24, 88), (80, 66), (120, 50), (138, 14)], lambda t, f: GOLD, course=30, pane=36, thick=12)
    ball(w, c - Z * 6, 26, UP, RUBY, 20, 10)


def cat(w):
    """It has just seen that they wobble."""
    w.part = "cat"
    d = at(-0.16, 0.50)
    c = d * 860
    p, f, u, s = loose(c, UP, W.unit(Z * 0.12 - X * 1.0))
    limb(w, [p(-78, -70), p(-60, 0), p(-22, 66), p(4, 104)], 62, JADE, 32, lambda t: 1.12 - 0.42 * t)
    h = p(34, 150)
    ball(w, h, 58, UP, JADE, 25, 11)
    for e in (-1, 1):
        q = h + s * 34 * e + UP * 56
        w.plate(q, W.unit(f + s * 0.3 * e), UP, (40, 14, 34), JADE)
        w.plate(q + UP * 26, W.unit(f + s * 0.3 * e), UP, (18, 13, 24), RUBY)
        m = W.unit(f + s * 0.44 * e + UP * 0.10)
        w.ring(h + m * 60, m, 13, 13, 9, 8, GOLD, fill=0.93)
        w.plate(h + m * 64, m, UP, (8, 8, 20), RUBY)
        for j in (-1, 0, 1):
            w.plate(h + f * 52 + s * 66 * e + UP * (-20 + 13 * j), UP, W.unit(s * e + UP * 0.22 * j), (5, 5, 50), W.BLUE)
        limb(w, [p(-60, -92, 48 * e), p(4, -112, 54 * e)], 24, JADE, 24)
    w.plate(h + f * 62 - UP * 10, f, UP, (16, 12, 12), RUBY)
    limb(w, [p(8, 70, -30), p(26, 0, -34), p(24, -108, -32)], 19, JADE, 26)
    limb(w, [p(10, 72, 30), p(76, 78, 40), p(142, 104, 44)], 19, JADE, 26)                  # one paw up
    ball(w, p(154, 112, 45), 25, UP, JADE, 19, 9)
    limb(w, [p(-96, -96), p(-160, -96, 30), p(-196, -50, 50), p(-190, 10, 40), p(-160, 34, 34)], 15, JADE, 26)
    w.part = "beside"                                           # and there is one just in front of it
    q = p(214, -110, 45)
    domino(w, q, UP + f * 0.16, f, 190, RUBY, 3)
    w.plate(q - UP * 14, UP, f, (150, 16, 130), W.BLUE)
    w.plate(p(-20, -128), UP, f, (170, 18, 230), W.BLUE)


def ball_(w):
    """It is sitting very, very still."""
    w.part = "swirl"
    for j, team in enumerate((JADE, RUBY, JADE)):
        P = []
        for t in np.linspace(0, 1, 60):
            la = 1.32 - 2.64 * t
            P.append(at(la, 2.3 * t * math.pi + math.tau * j / 3) * 474)
        for a, b in zip(P, P[1:]):
            q = (a + b) / 2
            x = 1.0 - 0.55 * abs(q[1]) / 474
            w.plate(q, W.unit(q), W.unit(b - a), (96 * x, 20, float(np.linalg.norm(b - a)) * 0.96), team)


def build(w):
    ball_(w)
    cat(w)
    line(w)
    bell(w)
    rock(w, lambda d: False, rows=26, wide=170)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.66, -0.70)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "swirl", "cat", "beside", "domino", "bell", "step", "mat", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "cat": eye(at(0.02, 1.25) * 940, at(-0.12, 0.62) * 880, UP, 84),
    "back": eye(X * 620 - Z * 160 + UP * 120, -Z * 900 + UP * 40, UP, 112),
    "bell": eye(-Z * 560 + X * 380 + UP * 120, -Z * 1010, UP, 100),
}
PARTS = {"nucleus": "Basalt", "membrane": "Dominoes", "cytoplasm": ("Splinter", "even"), "sky": "Nursery"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "WeaverBird", "element": "Space", "count": 4},
    {"species": "Beetle", "element": "Mass", "count": 3},
]
HIVES = []
