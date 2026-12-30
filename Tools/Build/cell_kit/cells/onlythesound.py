"""A bedroom at twenty to four in the morning, drawn by ear."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, loose, stare, turned

KEY = "onlythesound"
SEED = 2741
NAME = "It Has Gone Quiet, Which Is Worse"
DESCRIPTION = "There it goes. It is by the window. The core is somebody who has to be up at six. The light is off, and the light has been on, and off again. When the light is on there is nothing there. It is over the wardrobe. It is going down behind the bed, it is coming up, it is at the left ear, it is IN the left ear. No. It has gone past. You could draw it. It is one long line, and it goes all the way round the room and never touches a thing, and it has got a sort of a whine to it, going up when it is coming and going down when it is going. A slipper has been thrown. That was the lamp. There is a mark on the ceiling from last year, and they were both rather proud of that. And now it has stopped. Nobody is breathing. That is far worse. It has landed. It is on somebody. It is only a question of who."
ORIGIN = {
    "maker": "one very small person with a very small trumpet",
    "today": "you never know what a noise was keeping away until it stops",
    "needs": "a dark room with one long dotted line looping all round it, through the air and past both ears, tight little coils where it turned, and at the end of it one mosquito, on the core",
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


def flight(t):
    """It is one long line, and it never touches a thing."""
    g = 0.9 + 6.2 * math.pi * t + 0.55 * math.sin(11 * t)
    la = 0.72 * math.sin(7.3 * t * math.pi + 0.6) * (1 - 0.30 * t)
    r = 860 + 150 * math.sin(17 * t + 1) - 200 * max(0, t - 0.86) / 0.14
    c = at(la, g) * r
    a, b = W.tangent_pair(W.unit(c))
    coil = 74 * (0.4 + 0.6 * math.sin(23 * t) ** 2)
    return c + a * coil * math.cos(210 * t) + b * coil * math.sin(210 * t)


def line(w):
    n = 2600
    ts = np.linspace(0, 1, n)
    pts = np.array([flight(t) for t in ts])
    end = W.unit(Z * 0.90 + UP * 0.42 + X * 0.05) * 560
    for i in range(n):                                          # and now it has landed
        k = max(0.0, (ts[i] - 0.93) / 0.07) ** 2
        pts[i] = pts[i] * (1 - k) + end * k
    walk = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    m = int(walk[-1] / 27)
    marks = np.linspace(0, walk[-1], m)
    q = np.array([np.interp(marks, walk, pts[:, k]) for k in range(3)]).T
    w.part = "whine"
    for i in range(m - 1):
        if i % 2:
            continue
        a, b = q[i], q[i + 1]
        r = np.linalg.norm(a)
        if r < 505 or r > 1125 or a[2] > 700 and math.hypot(a[0], a[1]) < 330:
            continue
        near = 1 - min(1, (r - 500) / 600)                      # louder when it is coming
        d = W.unit(b - a)
        w.plate((a + b) / 2, W.unit(np.cross(d, a)), d, (9 + 15 * near, 9 + 9 * near, 24), GOLD if near > 0.62 else JADE if near > 0.30 else RUBY)


def mosquito(w):
    """One very small person with a very small trumpet."""
    p, f, u, s = loose(W.unit(Z * 0.80 + UP * 0.60 + X * 0.0) * 556, W.unit(Z * 0.80 + UP * 0.60), W.unit(-UP * 0.8 + Z * 0.4 - X * 0.5))
    w.part = "mosquito"
    limb(w, [p(-20, 6), p(-70, 10), p(-126, -6)], 19, lambda k, n: RUBY if k % 2 else W.BLUE, 17, lambda t: 1.0 - 0.45 * t)
    ball(w, p(0, 14), 29, u, RUBY, 17, 9)
    ball(w, p(38, 4), 19, u, JADE, 13, 8)
    limb(w, [p(52, 0), p(86, -26), p(104, -52)], 5, GOLD, 15)
    for e in (-1, 1):
        w.plate(p(46, 14, 13 * e), W.unit(f + s * e), u, (13, 8, 14), GOLD)
        for k, x in enumerate((-20, 2, 22)):
            limb(w, [p(x, 4, 18 * e), p(x + 10 * (k - 1), 46, 62 * e), p(x + 26 * (k - 1), -46, 96 * e)], 4.5, JADE, 22)
        for i in range(4):
            w.plate(p(-26 - 24 * i, 44 + 5 * i, (22 + 11 * i) * e), W.unit(u + s * e * 0.2), W.unit(-f + s * e * 0.45), (24, 6, 25), W.BLUE)


def bedroom(w):
    """A slipper has been thrown."""
    w.part = "window"
    d = at(0.20, -math.pi / 2 - 0.95)
    s = np.cross(UP, d)
    s = W.unit(s)
    v = np.cross(d, s)
    for i in range(-3, 4):
        for j in range(-4, 5):
            bar = abs(i) == 3 or abs(j) == 4 or i == 0 or j == 0
            star = (i, j) in ((1, 2), (-2, 1), (2, -2), (-1, -3))
            if bar or star:
                w.plate(d * 1076 + s * 50 * i + v * 50 * j, d, v, (47 if bar else 20, 18, 47 if bar else 20), JADE if bar else GOLD)
    w.part = "moon"
    ball(w, d * 1040 + s * 76 + v * 96, 34, UP, GOLD, 19, 8)
    w.part = "slipper"
    p, f, u, s = loose(np.array([590.0, 250.0, 250.0]), W.unit(np.array([0.5, 0.8, 0.3])), W.unit(np.array([0.7, -0.4, 0.2])))
    for i in range(-3, 4):
        for j in range(-1, 2):
            w.plate(p(32 * i, 0, 33 * j), u, f, (31, 14, 30), RUBY if abs(i) < 3 or j == 0 else JADE)
    for i in range(5):
        g = math.pi * (i + 0.5) / 5
        for k in range(3):
            w.plate(p(28 + 27 * k, 48 * math.sin(g) * (1 - 0.18 * k), 50 * math.cos(g)), W.unit(u * math.sin(g) + s * math.cos(g)), f, (30, 11, 25), JADE if k == 0 else RUBY)
    w.part = "lamp"                                             # that was the lamp
    c = np.array([-600.0, -390.0, 250.0])
    d = W.unit(np.array([-0.75, 0.55, 0.1]))
    turned(w, c, d, [(-120, 52), (-110, 20), (-30, 26), (0, 14), (30, 14)], lambda t, a: JADE, 26, 24, 9)
    turned(w, c, d, [(24, 104), (120, 62)], lambda t, a: GOLD if int(a / math.tau * 12) % 2 else RUBY, 32, 34, 9)
    w.part = "bed"
    for i in range(-9, 10):                                     # the blanket, pulled right up
        for j in range(5):
            g = i * 0.155
            y = -470 - 58 * j
            r = 520 + 48 * j + 10 * math.sin(i * 1.9 + j)
            q = np.array([r * math.sin(g), y, r * math.cos(g)])
            if q[2] > 60:
                w.plate(q, W.unit(np.array([math.sin(g), 0.55, math.cos(g)])), np.cross(UP, W.unit(np.array([math.sin(g), 0, math.cos(g)]))), (66, 14, 0.155 * r * 0.94), (RUBY, W.BLUE)[(i + j) % 2])


def awake(w):
    """Somebody who has to be up at six."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.34 * e, 0.08, ((17, RUBY, 30), (52, W.BLUE, 36), (78, JADE, 14)), lid=0.0 if e > 0 else 0.0, colour=GOLD)
        for k in range(2):                                      # it has been a long night
            arc(w, Z, UP, [(0.18 * e, -0.17 - 0.07 * k), (0.34 * e, -0.21 - 0.07 * k), (0.50 * e, -0.15 - 0.07 * k)], 13, 16, RUBY)
        ear = W.unit(-X * e * 0.98 + UP * 0.05)
        w.ring(ear * 474, W.unit(-X * e * 0.6 + Z * 0.8), 56, 26, 22, 15, GOLD, fill=0.95)
        arc(w, Z, UP, [(0.14 * e, 0.36), (0.32 * e, 0.42), (0.52 * e, 0.34)], 24, 18, RUBY)
    arc(w, Z, UP, [(-0.20, -0.46), (0.0, -0.45), (0.20, -0.46)], 22, 18, RUBY)
    w.part = "hair"
    for k in range(15):
        g = (k - 7) * 0.17
        d = W.unit(UP * math.cos(g) - X * math.sin(g) + Z * 0.10 * math.sin(k * 4))
        limb(w, [d * 440, d * 500 + X * 26 * math.sin(k * 2.1), d * 560 + X * 54 * math.sin(k * 2.1 + 0.5)], 17, RUBY, 28, lambda t: 1.2 - 0.85 * t)


def build(w):
    mosquito(w)
    awake(w)
    bedroom(w)
    line(w)
    wall(w, hole=lambda d: d @ Z > 0.76, rows=28, wide=180)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.2 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "hair", "mosquito", "slipper", "lamp", "bed", "moon", "window", "whine")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Knitting", "cytoplasm": ("Crackofdawn", "even"), "sky": "Bedroom"}
FLORA = [
    {"species": "StarMoss", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Frogspawn", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Midge", "element": "Mass", "count": 2},
    {"species": "Mayfly", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Gecko", "element": "Space", "count": 4},
    {"species": "Weaver", "element": "Mass", "count": 3},
]
HIVES = []
