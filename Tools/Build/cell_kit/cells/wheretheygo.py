"""The other end of what happens when an ostrich puts its head in the sand."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, eye, floor, limb, loose, stare, turned

KEY = "wheretheygo"
SEED = 1453
NAME = "So This Is Where They Go"
DESCRIPTION = "When there is trouble about, the ostrich puts its head in the sand. Everybody knows that, and everybody says how silly it is. This is the other end of it. There is a room down here. There is a bit of music, and a string of flags, and a worm in a bow tie who does the drinks. The core is one who has only just come down. She heard a lion. Which lion, they say. The one with the ear. Oh, him, they say, and somebody finds her a hat. There are nine of them in tonight, all by the neck. It is very pleasant, and nobody has ever told, and nobody ever will. Up on top there are nine large behinds in a row, and a lion with one good ear, who has lost his appetite."
ORIGIN = {
    "maker": "sand, a lion, and good company",
    "today": "what looks like a cell shutting itself off is quite often a cell with somewhere better to be",
    "needs": "a round sandy room with long necks coming down through the roof, and paper hats",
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


def ledge(w, c, o, down, team=None, wide=2, deep=(-1, 2)):
    """Somewhere to stand, `down` below c."""
    t = np.cross(UP, o)
    w.part = "ledge"
    for i in range(-wide, wide + 1):
        for j in range(deep[0], deep[1] + 1):
            w.plate(c - UP * down + t * 88 * i + o * 76 * j, UP, o, (82, 28, 70), team if team and (i + j) % 3 == 0 else W.BLUE)


def face(w, c, look, r, skin, ring, shut=False, open_=0):
    """A face on a ball: `open_` is how wide the mouth is."""
    p, f, u, s = loose(c, UP, look)
    ball(w, c, r, UP, skin, max(18, r * 0.36), 14)
    for e in (-1, 1):
        m = W.unit(f + s * 0.40 * e + u * 0.24)
        x = W.unit(np.cross(u, m))
        y = np.cross(m, x)
        q = c + m * (r + 9)
        if shut:
            for j in (-2, -1, 0, 1, 2):
                w.plate(q + x * r * 0.085 * j - y * r * 0.02 * j * j, m, x, (r * 0.07, 10, r * 0.085), ring)
            continue
        for a, team in ((0.06, ring), (0.17, W.BLUE), (0.27, ring)):
            many = max(5, int(round(math.tau * a * r / max(13, r * 0.10))))
            for k in range(many):
                g = math.tau * k / many
                o = x * math.cos(g) + y * math.sin(g)
                w.plate(q + o * a * r, m, o, (math.tau * a * r / many * 0.9, 11, r * 0.095), team)
    m = W.unit(f - u * 0.34)
    q = c + m * (r + 9)
    y = np.cross(m, s)
    if open_:
        many = max(6, int(math.tau * open_ / 18))
        for k in range(many):
            g = math.tau * k / many
            o = s * math.cos(g) + y * math.sin(g)
            w.plate(q + o * open_, m, o, (math.tau * open_ / many * 0.9, 16, r * 0.12), ring)
    else:
        for j in (-2, -1, 0, 1, 2):
            w.plate(q + s * r * 0.12 * j - y * r * -0.02 * j * j, m, s, (r * 0.09, 11, r * 0.115), ring)


def newcomer(w):
    """Which lion?"""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.40 * e, 0.20, [(28, RUBY, 40), (74, W.BLUE, 36), (112, GOLD, 30)])
        for k in range(5):                                      # such lashes
            g = math.pi * (0.20 + 0.15 * k)
            a, m = spot(FACE, 0.40 * e + 0.27 * math.cos(g), 0.20 + 0.27 * math.sin(g), 496)
            q, _ = spot(FACE, 0.40 * e, 0.20, 496)
            w.plate(a + W.unit(a - q) * 14 + m * 12, m, W.unit(a - q), (17, 20, 58), RUBY)
    w.part = "beak"
    for i in range(-3, 4):
        for j in range(6):
            wide = 44 * (1 - 0.02 * j * j)
            q = FACE * (470 + 44 * j) + side * wide * i - UP * (84 + 3 * j * j + 5 * i * i)
            if abs(i) == 3 and j > 4:
                continue
            w.plate(q, W.unit(UP + side * 0.22 * i + FACE * 0.13 * j), FACE, (wide * 0.95, 26, 42), GOLD)
            w.plate(q - UP * (74 - 5 * j), W.unit(-UP + side * 0.22 * i), FACE, (wide * 0.95, 22, 42), GOLD)
    w.part = "neck"
    limb(w, [UP * 1110 - Z * 250 + X * 60, UP * 780 - Z * 610 + X * 60, UP * 260 - Z * 760, -UP * 300 - Z * 720, -UP * 610 - Z * 400, -UP * 520 - Z * 60, -UP * 440], 92, JADE, 46)
    w.part = "tuft"
    for k in range(9):
        x = 0.20 * (k - 4)
        a = W.unit(UP * math.cos(x) + side * math.sin(x)) * 474
        limb(w, [a, a * 1.13 + X * 16 * (-1) ** k, a * 1.25], 15, JADE, 32, lambda t: 1.2 - 0.6 * t)
    w.part = "hat"                                              # somebody finds her a hat
    turned(w, UP * 500 + side * 40, W.unit(UP + side * 0.16), [(0, 176), (70, 134), (150, 86), (230, 40), (262, 8)], lambda t, q: RUBY if int(t * 6) % 2 else W.BLUE, course=44, pane=48, thick=16)
    ball(w, UP * 776 + side * 86, 38, UP, GOLD, 22, 12)


def guest(w, k, lo, la, r=860):
    """All by the neck."""
    o = at(0, lo)
    c = at(la, lo) * r
    t = np.cross(UP, o)
    look = W.unit(-o + t * 0.55 * (-1) ** k + Z * 0.25)
    w.part = "guest"
    face(w, c, look, 74, JADE, RUBY, shut=k % 4 == 2)
    p, f, u, s = loose(c, UP, look)
    for j in range(3):
        for i in (-1, 0, 1):
            w.plate(p(78 + 22 * j, -18 - 2 * j, i * 24), UP, f, (22, 26, 21), GOLD)
    back = W.unit(-look + o * 0.6)
    limb(w, [c + UP * 330 + back * 210, c + UP * 90 + back * 230, c - UP * 130 + back * 180, c - UP * 200 + back * 50, c - UP * 84], 31, JADE, 34)
    top = c + UP * 330 + back * 210
    limb(w, [top, top + UP * max(20.0, math.sqrt(max(0.0, 1130 ** 2 - top[0] ** 2 - top[2] ** 2)) - top[1])], 31, JADE, 34)
    if k % 3 != 1:
        w.part = "hat"
        turned(w, c + UP * 72, W.unit(UP + t * 0.2 * (-1) ** k), [(0, 48), (46, 28), (92, 5)], lambda a, q: (RUBY, GOLD)[k % 2], course=24, pane=28, thick=11)


def room_(w):
    for k, (lo, la) in enumerate(((0.62, 0.02), (0.06, -0.10), (-0.55, 0.04), (-1.10, -0.10), (3.95, 0.05), (3.42, -0.10), (2.85, 0.03), (2.38, -0.08))):
        guest(w, k, lo, la)
    w.part = "flag"                                             # a string of flags
    n = 44
    for k in range(n):
        g = math.tau * k / n
        o = X * math.cos(g) + Z * math.sin(g)
        dip = 60 * abs(math.sin(5.5 * g))
        a = o * 930 + UP * (470 - dip)
        for j in range(3):
            w.plate(a - UP * (18 + 27 * j), o, np.cross(UP, o), (25, 9, 84 - 28 * j), (RUBY, GOLD, JADE)[k % 3])
    w.part = "bar"                                              # and a worm in a bow tie
    d = at(0, 2.05)
    t = np.cross(UP, d)
    c = d * 830 - UP * 400
    for i in range(-3, 4):
        w.plate(c + t * 66 * i + UP * 70, UP, t, (150, 24, 63), GOLD)
        for j in range(3):
            w.plate(c + t * 66 * i - d * 62 - UP * (0 + 52 * j - 20), d, UP, (63, 20, 49), RUBY if (i + j) % 2 else GOLD)
    for i in (-2, 0, 1):
        q = c + t * 70 * i + UP * 84 - d * 20
        turned(w, q, UP, [(0, 22), (5, 22), (8, 5), (40, 5), (46, 24), (84, 30)], lambda a, g: JADE, course=18, pane=20, thick=8)
    w.part = "worm"
    a = c + d * 90
    limb(w, [a - UP * 60, a + UP * 90, a + UP * 200 + t * 30, a + UP * 280 - d * 10], 38, lambda j, n: W.BLUE if j % 3 == 2 else RUBY, 30)
    face(w, a + UP * 300 - d * 24, -d, 52, RUBY, JADE)
    for e in (-1, 1):
        for j in range(2):
            w.plate(a + UP * 208 - d * 46 + t * e * (18 + 20 * j), -d, UP, (18, 12, 26 + 16 * j), GOLD)
    ledge(w, c, W.unit(d), 150, None, 3, (-1, 2))
    w.part = "ball"                                             # a bit of music
    ball(w, UP * 830 + Z * 420, 92, UP, W.BLUE, 30, 16)
    limb(w, [UP * 922 + Z * 420, UP * 1060 + Z * 420], 8, GOLD, 34)


def build(w):
    newcomer(w)
    room_(w)
    wall(w, rows=44, wide=112)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ FACE > 0.0 else RUBY if d[1] > -0.2 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.80, -0.66)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "beak", "hat", "tuft", "guest", "neck", "worm", "bar", "ball", "flag", "ledge", "wall")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1040 - X * 40 + UP * 60, UP * 10, UP, 122),
    "newcomer": eye(FACE * 1020 + UP * 40, UP * 60, UP, 96),
    "bar": eye(X * 160 + Z * 980 + UP * 40, at(-0.22, 2.05) * 830, UP, 88),
    "guests": eye(X * 520 + Z * 420 - UP * 120, X * 500 - Z * 900 + UP * 120, UP, 112),
    "round": eye(-X * 560 - Z * 300 + UP * 40, X * 200 - Z * 960 + UP * 40, UP, 112),
    "back": eye(-Z * 860 + X * 360 + UP * 60, UP * 60, UP, 118),
}
PARTS = {"nucleus": "Waterhole", "membrane": "Baobab", "cytoplasm": ("Saltroad", "streams"), "sky": "Upwelling"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Ostrich", "element": "Mass", "count": 4},
    {"species": "Jerboa", "element": "Time", "count": 4},
    {"species": "Moloch", "element": "Charge", "count": 2},
    {"species": "Fennec", "element": "Space", "count": 2},
    {"species": "DesertLocust", "element": "Mass", "count": 3},
]
HIVES = []
