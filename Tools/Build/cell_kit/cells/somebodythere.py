"""A drowned cave where it has never been light, and a very old olm who has just heard a noise."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, turned

KEY = "somebodythere"
SEED = 1451
NAME = "Is Somebody There"
DESCRIPTION = "A cave with a river in it, a mile down, where it has never once been light. Nobody who lives here has any eyes, and nobody has ever mentioned it. The core is an olm. He is a hundred and four. He last had something to eat in the spring of the year before last, and he did not care for it. He goes nearly twice round the room, and he is not sure what the other end is doing. There is somebody in the hole in the wall. It is a man in a helmet, and he is stuck at the waist. He has a lamp on his head, and it is the first light that there has ever been in here, and he can see everything, all of it, going back and back, and he is crying. Is somebody there, says the olm. You sound cold."
ORIGIN = {
    "maker": "limestone, water, and ten thousand years of dark",
    "today": "most cells never see a light, and get on perfectly well by listening",
    "needs": "a cave of hanging stone with one long pale body round it, and a single lamp in a hole",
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

HOLE = at(0.10, 2.48)


def olm(w):
    """He is a hundred and four."""
    side = np.cross(UP, FACE)
    w.part = "mouth"
    arc(w, FACE, UP, [(x, -0.30 + 0.45 * x * x) for x in np.linspace(-0.66, 0.66, 14)], 30, 32, RUBY, lift=498)
    for e in (-1, 1):
        q, m = spot(FACE, 0.11 * e, 0.02, 494)
        w.plate(q, m, UP, (24, 18, 32), RUBY)
        arc(w, FACE, UP, [(e * 0.30, 0.44), (e * 0.44, 0.50), (e * 0.58, 0.44)], 18, 26, RUBY, lift=500)
    w.part = "gill"                                             # he hears with these, more or less
    for e in (-1, 1):
        for k in range(3):
            g = 0.62 - 0.50 * k
            a = W.unit(side * e * math.cos(g) + UP * math.sin(g) - FACE * 0.10) * 476
            o = W.unit(a)
            go = [a, a + o * 110 + UP * 26, a + o * 200 + UP * 80, a + o * 270 + UP * 160]
            limb(w, go, 26, RUBY, 36, lambda t: 1.15 - 0.6 * t)
            for j in range(5):
                q = a + o * (70 + 42 * j) + UP * (14 + 5.6 * j * j)
                for h in (-1, 1):
                    v = W.unit(np.cross(FACE, o) * h + o * 0.35 + FACE * 0.15)
                    limb(w, [q + v * 24, q + v * (104 - 9 * j)], 11, RUBY if j % 2 else GOLD, 26, lambda t: 1.15 - 0.7 * t)
    w.part = "body"                                             # nearly twice round the room
    pts = [-Z * 440 - UP * 60, -Z * 600 - UP * 130 - X * 50]
    for t in np.linspace(0, 1, 60):
        g = -math.pi / 2 - 0.35 - (math.tau * 1.62) * t
        r = 700 + 170 * min(1.0, t * 5)
        pts.append((X * math.cos(g) + Z * math.sin(g)) * r + UP * (-190 - 330 * t + 38 * math.sin(9 * g / 2)))
    limb(w, pts, 74, lambda k, n: GOLD, 50, lambda t: 1.1 - 0.15 * t if t < 0.75 else 0.98 - 3.0 * (t - 0.75))
    for i in (10, 11, 36, 37):                                  # and feet, for what they are worth
        q = pts[i]
        o = W.unit(q * np.array([1, 0, 1]))
        limb(w, [q - o * 60, q - o * 130 - UP * 30, q - o * 150 - UP * 96], 18, GOLD, 30)
        for j in (-1, 0, 1):
            v = W.unit(-o + np.cross(UP, o) * 0.8 * j)
            limb(w, [q - o * 150 - UP * 100, q - o * 150 - UP * 112 + v * 52], 9, RUBY, 24)


def caver(w):
    """He can see everything."""
    n = -HOLE
    c = HOLE * 950
    w.part = "caver"
    p, f, u, s = loose(c, UP, n)
    b = Big(w, c, 2.1)
    limb(b, [p(-76, -14), p(-34, -10), p(0, 0)], 32, JADE, 16)
    ball(b, p(22, 26), 28, u, W.BLUE, 14, 10)
    turned(b, p(16, 34), W.unit(u - f * 0.25), [(0, 33), (12, 33), (30, 24), (38, 6)], lambda t, q: JADE, course=11, pane=14, thick=8)
    for e in (-1, 1):
        limb(b, [p(-4, 0, 30 * e), p(28, -26, 56 * e), p(60, -14, 60 * e)], 11, JADE, 14)
        b.plate(p(50, 28, 10 * e), f, u, (6, 7, 8), RUBY)
        ball(b, p(52, 12 - 14 * (e > 0), 13 * e), 5, u, JADE, 6, 5)
    b.plate(p(51, 12), f, s, (6, 7, 9), RUBY)
    w.part = "lamp"
    q = p(48, 54)
    ball(w, c + (q - c) * 2.1, 34, UP, GOLD, 22, 13)
    a = c + (q - c) * 2.1
    for ring in range(6):                                       # the first light there has ever been
        r = 60 + 52 * ring
        go = W.unit(n + Z * 0.62 - UP * 0.05)
        z = a + go * (90 + 105 * ring)
        h = np.cross(UP, go)
        v = np.cross(go, h)
        many = 7 + 3 * ring
        for k in range(many):
            g = math.tau * (k + 0.5 * (ring % 2)) / many
            o = h * math.cos(g) + v * math.sin(g)
            w.plate(z + o * r, W.unit(o - go * 0.45), W.unit(go + o * 0.5), (12, 10, 74), GOLD)
    w.part = "hole"
    h = np.cross(UP, HOLE)
    v = np.cross(HOLE, h)
    for a in range(2):
        for k in range(16):
            g = math.tau * (k + 0.5 * a) / 16
            o = h * math.cos(g) + v * math.sin(g)
            w.plate(HOLE * (1010 + 62 * a) + o * (120 + 16 * a), o, HOLE, (50, 30, 58), W.BLUE if (k + a) % 3 else JADE)


def cavern(w):
    w.part = "stone"
    for k in range(30):
        d = at(1.28 - 0.62 * ((k * 0.7549) % 1), math.tau * k * 0.5698)
        a = d * 1130
        long = 150 + 300 * ((k * 0.377) % 1)
        limb(w, [a, a - UP * long], 60, JADE if k % 3 == 0 else W.BLUE, 42, lambda t: 1.0 - 0.88 * t)
    for k in range(3):                                          # and three that met
        lo = (3.45, 4.35, 5.55)[k]
        o = at(0, lo)
        r = 1000
        limb(w, [o * r + UP * 520, o * r + UP * 60, o * r - UP * 100], 88, lambda j, n: JADE if j % 3 == 0 else W.BLUE, 46, lambda t: 1.1 - 0.75 * math.sin(math.pi * min(1, t * 0.62)))
    w.part = "fish"                                             # they find the walls by bumping into them
    for k in range(16):
        g = 0.35 + 0.42 * (k % 8) + (0.2 if k > 7 else 0)
        o = at(0.12 + 0.18 * (k > 7), -g) * (720 + 60 * (k % 3))
        go = W.unit(np.cross(UP, o) * (1 if k % 5 else -1) + UP * 0.2 * math.sin(k))
        limb(w, [o - go * 34, o, o + go * 36], 21, W.BLUE if k % 5 else RUBY, 18, lambda t: 0.45 + 0.75 * math.sin(math.pi * (0.1 + 0.8 * t)))
        for e in (-1, 1):
            w.plate(o - go * 58 + UP * 15 * e, np.cross(go, UP), W.unit(-go + UP * 0.8 * e), (15, 7, 34), W.BLUE if k % 5 else RUBY)


def build(w):
    olm(w)
    caver(w)
    cavern(w)
    rock(w, lambda d: d @ HOLE > math.cos(0.13))
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > -0.05 else RUBY if d[1] > -0.2 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.52, -0.80)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "mouth", "caver", "gill", "lamp", "body", "hole", "fish", "stone", "rock")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 - X * 30 + UP * 110, -UP * 10, UP, 120),
    "olm": eye(FACE * 1010 + UP * 60, UP * 10, UP, 94),
    "caver": eye(X * 160 + Z * 960 + UP * 60, HOLE * 940, UP, 84),
    "body": eye(X * 560 + Z * 160 + UP * 330, -X * 60 - Z * 860 - UP * 330, UP, 112),
    "fish": eye(-X * 100 - Z * 700 - UP * 60, X * 900 + Z * 60 + UP * 120, UP, 108),
    "back": eye(-Z * 860 + X * 160 + UP * 260, -UP * 60, UP, 118),
}
PARTS = {"nucleus": "Lamp", "membrane": "Bats", "cytoplasm": ("Haunting", "clumps"), "sky": "Cavemouth"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Olm", "Space"), ("Firefly", "Charge"), ("Harvestman", "Time"), ("Isopod", "Mass"))]
HIVES = []
