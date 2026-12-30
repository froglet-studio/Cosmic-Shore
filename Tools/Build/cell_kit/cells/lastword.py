"""A cave with an echo in it, who has been wanting to say something first."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, box, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "lastword"
SEED = 1187
NAME = "The Last Word"
DESCRIPTION = "A cave in the side of a hill, with an echo in it. The core is the echo. It is always the same. Somebody stops at the door and shouts hello, and it says hello, hello, hello, and they laugh and go away and have their sandwiches somewhere else. It has been doing this for nine thousand years. It has some very good things of its own that it would like to say. It has been putting them in order. There is a small girl in the door this afternoon, and she has not shouted anything. She has sat down. She has said, quite quietly, that she will wait, and that it can go first."
ORIGIN = {
    "maker": "a stream that left, and took nine thousand years about it",
    "today": "a cell answers what touches it; this one has never once been asked",
    "needs": "a cave to go through, with one word going round it, smaller every time",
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

FACE = W.unit(Z + UP * 0.10)
DOOR = W.unit(Z * 0.80 + X * 0.58 - UP * 0.14)
LETTER = {
    "H": ("X..X", "X..X", "XXXX", "X..X", "X..X"),
    "E": ("XXXX", "X...", "XXX.", "X...", "XXXX"),
    "L": ("X...", "X...", "X...", "X...", "XXXX"),
    "O": (".XX.", "X..X", "X..X", "X..X", ".XX."),
}


def echo(w):
    """It has been putting them in order."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        n = W.unit(FACE + side * e * 0.34 + UP * 0.22)
        c = n * 484
        for j, (r, team) in enumerate(((22, W.BLUE), (56, RUBY), (88, GOLD))):
            many = (5, 12, 17)[j]
            for k in range(many):
                g = math.tau * (k + 0.5 * (j % 2)) / many
                o = np.cross(UP, n) * math.cos(g) + UP * math.sin(g)
                w.plate(c + n * (18 - 6 * j) + o * r + UP * 0, n, o, (math.tau * r / many * 0.9, 20, 29), team)
        w.rod([spot(FACE, e * x, y, 510)[0] for x, y in ((0.10, 0.62), (0.26, 0.64), (0.44, 0.54), (0.58, 0.40))], 28, 24, 42, GOLD, normal=lambda q: W.unit(q), fill=0.95)
    w.part = "mouth"                                            # it has just opened it
    m = W.unit(FACE - UP * 0.36)
    a, b = W.tangent_pair(m)
    for ring in range(3):
        many = (9, 17, 26)[ring]
        r = (34, 78, 124)[ring]
        for k in range(many):
            g = math.tau * k / many
            o = a * math.cos(g) + b * math.sin(g)
            w.plate(m * (478 + 12 * ring) + o * r, m, o, (math.tau * r / many * 0.9, 20 + 8 * ring, 38), GOLD if ring == 2 else RUBY)
    w.part = "arm"                                              # both hands up, to be heard
    for e in (-1, 1):
        s = W.unit(side * e * 0.95 - UP * 0.30 + FACE * 0.10) * 500
        q = side * e * 680 - UP * 300 + FACE * 250
        h = side * e * 330 - UP * 190 + FACE * 640
        limb(w, [s, q, h], 40, JADE, 40, lambda t: 1.1 - 0.3 * t)
        up = W.unit(UP * 0.8 + FACE * 0.5 - side * e * 0.1)
        for k in range(4):
            v = W.unit(up + side * e * (0.30 - 0.14 * k))
            limb(w, [h + FACE * 24 * (k - 1.5), h + FACE * 26 * (k - 1.5) + v * 118], 13, JADE, 27)
    w.part = "curl"                                             # hair, or it may be mist
    for k in range(9):
        lo = math.tau * (k + 0.5) / 9
        pts = [at(0.80 + 0.55 * t, lo + 1.5 * t * t) * (500 + 210 * t ** 1.6) for t in np.linspace(0, 1, 11)]
        w.rod(pts, 40, 20, 52, JADE if k % 2 else W.BLUE, normal=lambda q: W.unit(q), fill=0.94)


def hello(w):
    """hello, hello, hello"""
    ax = W.unit(UP + X * 0.22)
    u, v = W.tangent_pair(ax)
    g = math.atan2(float(DOOR @ v), float(DOOR @ u)) + 0.42       # beginning at the door, where it began
    size = 37.0
    w.part = "hello"
    for n in range(6):
        team = (GOLD, RUBY, JADE)[n % 3]
        for ch in "HELLO":
            rows = LETTER[ch]
            wide = 5 * size / 960
            for y, row in enumerate(rows):
                for x, c in enumerate(row):
                    if c != "X":
                        continue
                    a = g + x * size / 960
                    d = u * math.cos(a) + v * math.sin(a)
                    h = 330 - 82 * n * 1.0 + (2 - y) * size
                    q = d * 960 + ax * h
                    if np.linalg.norm(q) > 1130:
                        q = W.unit(q) * 1130
                    w.plate(q, -W.unit(d), ax, (size * 0.93, 22, size * 0.93), team)
            g += wide
        g += 0.20
        size *= 0.87


def girl(w):
    """After you."""
    c = DOOR * 960 - UP * 40
    p, f, u, s = loose(c, UP, -DOOR * np.array([1, 0, 1]) - X * 0.02)
    b = Big(w, c, 1.9)
    w.part = "girl"
    limb(b, [p(0, 0), p(0, 34), p(2, 58)], 27, RUBY, 15, lambda t: 1.15 - 0.45 * t)
    ball(b, p(6, 88), 24, u, GOLD, 13, 10)
    for k in range(10):
        a = -0.4 + math.pi * 1.3 * k / 9 + 1.0
        b.plate(p(6 + 26 * math.sin(a) * -0.6 - 6, 92 + 8, 26 * math.cos(a)), W.unit(-f * 0.6 + s * math.cos(a) + u * 0.4), u, (17, 8, 30), JADE)
    for e in (-1, 1):
        limb(b, [p(8, -6, 14 * e), p(54, 14, 20 * e), p(58, -34, 20 * e)], 11, JADE, 16)
        b.plate(p(68, -40, 20 * e), u, f, (18, 13, 34), RUBY)
        limb(b, [p(4, 48, 24 * e), p(28, 24, 34 * e), p(52, 26, 14 * e)], 8, GOLD, 15)
        b.plate(p(29, 92, 10 * e), f, u, (8, 6, 10), W.BLUE)
    b.plate(p(30, 78), f, s, (6, 6, 16), RUBY)
    w.part = "bag"                                              # sandwiches, for two
    q = p(-10, -40, 190)
    box(w, q, f, u, s, (96, 100, 84), JADE)
    w.rod([q + u * 60 - s * 30, q + u * 92, q + u * 60 + s * 30], 14, 12, 30, GOLD, normal=f, fill=0.94)
    w.part = "step"
    for i in range(-4, 5):
        for j in range(-2, 3):
            w.plate(c - UP * 92 + s * 96 * i * 0.9 + f * 88 * j, UP, f, (82, 34, 83), RUBY if (i + j) % 5 == 0 else W.BLUE)


def cave(w):
    """The shape that the water left."""
    def shape(d):
        return 1086 - 74 * max(0, math.sin(4 * d[1] + 1.3 * math.sin(3 * math.atan2(d[2], d[0])))) ** 2 - 34 * math.sin(5 * d[0] + 3 * d[2])
    w.part = "bed"
    for a in range(30):
        la = -1.42 + 2.84 * (a + 0.5) / 30
        many = max(5, int(round(math.tau * 1080 * math.cos(la) / 124)))
        for k in range(many):
            lo = math.tau * (k + 0.5 * (a % 2)) / many
            d = at(la, lo)
            if d @ DOOR > 0.945 - 0.02 * math.sin(7 * lo):
                continue
            r = shape(d)
            t = W.unit(np.cross(UP, d))
            v = np.cross(d, t)
            n = W.unit(np.cross(W.unit(d + v * 0.03) * shape(W.unit(d + v * 0.03)) - d * r, W.unit(d + t * 0.03) * shape(W.unit(d + t * 0.03)) - d * r))
            w.plate(d * r, n, t, (100, 20, math.tau * r * math.cos(la) / many * 0.95), GOLD if a == 20 else JADE if a == 9 else (RUBY if a in (14, 25) else W.BLUE))
    w.part = "mouth of it"
    a, b = W.tangent_pair(DOOR)
    for k in range(26):
        g = math.tau * k / 26
        th = 0.345 + 0.03 * math.sin(3 * g)
        d = W.unit(DOOR * math.cos(th) + (a * math.cos(g) + b * math.sin(g)) * math.sin(th))
        w.plate(d * 1090, W.unit(d - DOOR * 0.5), W.unit(np.cross(DOOR, d)), (70, 62, 80), GOLD)


def pale(d):
    return JADE if d[1] > 0.66 else None


def build(w):
    echo(w)
    girl(w)
    hello(w)
    cave(w)
    w.part = "floor"
    floor(w, UP, FLOOR, pale)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.80, -0.75)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 930, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "arm", "curl", "girl", "bag", "step", "hello", "mouth of it", "bed")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 930 - X * 260 + UP * 150, UP * 10, UP, 112),
    "echo": eye(FACE * 890 - X * 40, UP * 0, UP, 100),
    "girl": eye(-X * 40 + Z * 780 + UP * 30, DOOR * 960, UP, 96),
    "word": eye(-X * 330 - Z * 520 + UP * 330, -X * 900 + Z * 260 + UP * 150, UP, 108),
    "round": eye(X * 560 - Z * 560 - UP * 60, X * 200 - Z * 1000 + UP * 0, UP, 108),
    "back": eye(-Z * 830 - X * 200 + UP * 60, UP * 20, UP, 108),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Script", "cytoplasm": ("Repeatafterme", "streams"), "sky": "Sundown"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Space"), ("Firefly", "Time"), ("Olm", "Charge"), ("Isopod", "Mass"))]
HIVES = []
