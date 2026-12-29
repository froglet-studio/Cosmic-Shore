"""Two pages of a passport, at the window, with somebody looking from one to the other."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, eye, floor, limb, picture, seen, stare

KEY = "notlikeher"
SEED = 2879
NAME = "It Does Not Look a Bit Like Her"
DESCRIPTION = "He looks at the picture. He looks at her. He looks at the picture. It was a very hot booth, and she had been told not to smile, and the seat went down. The core is the photograph. It has done its best. It has kept perfectly still for nine years. It has been to Peru. It has been to places that she could not pronounce, and it has been stamped in all of them, bang, right up against its ear, and every time there was a man, and every time he looked at it like that. It has been sat on. It went through the wash, in Lisbon. There is a round stamp, and a square one, and one with a little aeroplane. There is one that is only a triangle, and nobody could tell her what it was for. She has got older, and she has got brown, and she has cut it short. It has not. He looks at her. And then she laughs, because it has been a long flight, and it is so awful, and he looks at the picture, and it is laughing as well. He goes, bang."
ORIGIN = {
    "maker": "a booth in a railway station, and nine good summers",
    "today": "the worst picture of you has been everywhere that you have",
    "needs": "two wide pages covered in rubber stamps, round, square and three-cornered, on top of one another and never straight, with a line of code along the bottom, and the core for the photograph",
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

FONT = {"K": ("1001", "1010", "1100", "1010", "1001"), "E": ("111", "100", "110", "100", "111"), "V": ("10001", "10001", "01010", "01010", "00100"), "I": ("1", "1", "1", "1", "1"),
        "N": ("1001", "1101", "1011", "1001", "1001"), "C": ("0111", "1000", "1000", "1000", "0111"), "O": ("0110", "1001", "1001", "1001", "0110"), "L": ("100", "100", "100", "100", "111"),
        "D": ("1110", "1001", "1001", "1001", "1110"), "A": ("0110", "1001", "1111", "1001", "1001"), "T": ("111", "010", "010", "010", "010"), "M": ("10001", "11011", "10101", "10001", "10001"),
        "B": ("1110", "1001", "1110", "1001", "1110"), "R": ("1110", "1001", "1110", "1010", "1001"), "S": ("0111", "1000", "0110", "0001", "1110"), "<": ("001", "010", "100", "010", "001"),
        "P": ("1110", "1001", "1110", "1000", "1000"), "G": ("0111", "1000", "1011", "1001", "0111"), "H": ("1001", "1001", "1111", "1001", "1001"), "Y": ("101", "101", "010", "010", "010")}


def word(w, text, x, y, size, team, lean=0.0, radius=1010.0, zoom=0.72):
    """Written on the wall, a small plate for every spot of ink."""
    rows = ["0".join(FONT[c][r] for c in text) for r in range(5)]
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c == "0":
                continue
            a, b = (i - (len(row) - 1) / 2) * size, (2 - j) * size
            u, v = x + a * math.cos(lean) - b * math.sin(lean), y + a * math.sin(lean) + b * math.cos(lean)
            p, one, right, up, look = seen(u, v, radius, zoom=zoom)
            if p[2] < 0.80 * radius and math.hypot(u, v) * zoom > 0.53:
                w.plate(p, look, W.unit(up * math.cos(lean) - right * math.sin(lean)), (size * 0.93 * one * np.linalg.norm(right), 13, size * 0.93 * one * np.linalg.norm(up)), team)


def line(w, pts, wide, team, zoom=0.72, radius=1040.0, step=0.055, gap=0.9, thick=16):
    """A bent line in the picture round the way in: one long plate after another, each lying the way the line goes."""
    pts = [np.array([x, y, 0.0]) for x, y in pts]
    pts = W.resample(pts, step)
    for a, b in zip(pts, pts[1:]):
        m, d = (a + b) / 2, b - a
        if math.hypot(m[0], m[1]) * zoom < 0.52:
            continue
        p, one, right, up, look = seen(m[0], m[1], radius, zoom=zoom)
        if p[2] > 0.80 * radius:
            continue
        o = right * d[0] + up * d[1]
        w.plate(p, look, W.unit(o), (wide * one, thick, np.linalg.norm(o) * one * gap), team)

ZOOM = 0.72


def ringed(w, x, y, r, team, n=22, wide=0.030, radius=1040):
    line(w, [(x + r * math.cos(math.tau * i / n), y + r * math.sin(math.tau * i / n)) for i in range(n + 1)], wide, team, ZOOM, radius, step=0.07)


def shape(w, x, y, pts, team, lean, wide=0.030, radius=1040):
    c, s = math.cos(lean), math.sin(lean)
    line(w, [(x + a * c - b * s, y + a * s + b * c) for a, b in [*pts, pts[0]]], wide, team, ZOOM, radius, step=0.09)


def stamps(w):
    """It has been stamped in all of them."""
    w.part = "stamp"
    for x, y, r, team, rad in ((-1.35, 0.55, 0.30, RUBY, 1050), (1.42, 0.50, 0.33, JADE, 1035), (-1.70, -0.38, 0.27, JADE, 1035), (1.72, -0.42, 0.26, RUBY, 1050), (-0.62, -0.96, 0.22, RUBY, 1035), (2.15, 0.12, 0.24, GOLD, 1035), (-2.15, 0.30, 0.26, GOLD, 1050)):
        ringed(w, x, y, r, team, radius=rad)
        ringed(w, x, y, r * 0.68, team, 16, 0.020, radius=rad)
        for i in range(14):                                     # letters round the edge, too small to read
            g = math.tau * i / 14
            if i % 5:
                line(w, [(x + r * 0.78 * math.cos(g), y + r * 0.78 * math.sin(g)), (x + r * 0.91 * math.cos(g), y + r * 0.91 * math.sin(g))], 0.026, team, ZOOM, rad, step=0.2)
    box_ = lambda a, b: [(-a, -b), (a, -b), (a, b), (-a, b)]
    for x, y, a, b, lean, team, rad in ((-0.86, 0.86, 0.34, 0.17, 0.16, JADE, 1025), (0.82, 0.90, 0.33, 0.16, -0.20, RUBY, 1025), (1.24, -0.62, 0.30, 0.19, 0.22, JADE, 1022), (-1.18, -0.66, 0.33, 0.17, -0.18, GOLD, 1022), (-2.05, 0.92, 0.30, 0.17, 0.1, RUBY, 1025), (2.0, 0.92, 0.30, 0.17, 0.12, JADE, 1025)):
        shape(w, x, y, box_(a, b), team, lean, 0.032, rad)
        for k in (-1, 0, 1):
            c, s = math.cos(lean), math.sin(lean)
            m = a * (0.72 if k else 0.5)
            line(w, [(x - m * c - 0.085 * k * -s * -1, y - m * s + 0.085 * k * c), (x + m * c - 0.085 * k * s, y + m * s + 0.085 * k * c)], 0.036, team, ZOOM, rad, step=0.075, gap=0.72)
    for x, y, r, lean, team in ((1.05, 0.10, 0.22, 0.3, GOLD), (-1.06, 0.02, 0.21, -0.25, GOLD), (0.55, -0.98, 0.20, 0.1, JADE)):
        shape(w, x, y, [(r * math.cos(g), r * math.sin(g)) for g in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)], team, lean, 0.034, 1012)
        ringed(w, x, y, r * 0.26, team, 9, 0.026, 1012)
    w.part = "plane"                                            # one with a little aeroplane
    for x, y, k, team, lean in ((1.42, 0.50, 0.20, JADE, 0.5), (-1.35, 0.55, 0.18, RUBY, 0.35)):
        c, s = math.cos(lean), math.sin(lean)
        for pts, wide in ((((-0.9, 0), (0.9, 0)), 0.045), (((0.2, 0), (-0.25, 0.75)), 0.045), (((0.2, 0), (-0.25, -0.75)), 0.045), (((-0.75, 0), (-0.95, 0.32)), 0.03), (((-0.75, 0), (-0.95, -0.32)), 0.03)):
            line(w, [(x + k * (a * c - b * s), y + k * (a * s + b * c)) for a, b in pts], wide, team, ZOOM, 1008, step=0.06)


def pages(w):
    """It went through the wash, in Lisbon."""
    w.part = "page"
    for i in range(-15, 16):
        for j in range(-8, 9):
            x, y = 0.158 * i, 0.158 * j
            if math.hypot(x, y) * ZOOM < 0.50:
                continue
            p, one, right, up, look = seen(x, y, 1090 + 9 * math.sin(3 * x) * math.cos(4 * y), zoom=ZOOM)
            if p[2] < 850:
                w.plate(p, look, W.unit(up), (0.150 * one * np.linalg.norm(right), 13, 0.150 * one * np.linalg.norm(up)), W.BLUE)
    w.part = "code"
    word(w, "P<HER<<ANNA", 0.0, -1.24, 0.044, RUBY, 0.0, 1030, ZOOM)


def photograph(w):
    """She had been told not to smile, and the seat went down."""
    w.part = "face"
    for e in (-1, 1):
        stare(w, Z, UP, 0.31 * e, 0.02 + 0.05 * e, ((17, RUBY, 32), (50, W.BLUE, 32), (70, RUBY, 14)), lid=0.0)
        arc(w, Z, UP, [(0.14 * e, 0.29 + 0.04 * e), (0.31 * e, 0.36 + 0.05 * e), (0.48 * e, 0.29 + 0.04 * e)], 22, 18, RUBY)
        p, d = spot(Z, 0.08 * e, -0.17, 478)
        w.plate(p, d, UP, (14, 14, 18), RUBY)
    arc(w, Z, UP, [(-0.22, -0.36), (0.0, -0.36), (0.22, -0.33)], 24, 18, RUBY)
    w.part = "hair"
    for e in (-1, 1):
        for k in range(7):
            a = 0.10 + 0.17 * k
            pts = [W.unit(UP * math.cos(q) - X * e * math.sin(q) * (0.86 + 0.02 * k) + Z * (0.42 - 0.13 * k)) * (482 + 16 * math.sin(7 * q + k * 2)) for q in np.linspace(0.06 + 0.1 * a, 2.2 + 0.12 * math.sin(k * 3), 12)]
            limb(w, pts, 26, RUBY, 40)
        limb(w, [spot(Z, 0.05 * e, 0.98, 480)[0], spot(Z, 0.20 * e, 0.72, 498)[0], spot(Z, 0.42 * e, 0.62, 498)[0]], 25, RUBY, 32)
    w.part = "corner"                                           # held in at the corners
    for ex in (-1, 1):
        for ey in (-1, 1):
            for k in range(5):
                w.plate(Z * 150 + X * (505 - 32 * k) * ex + UP * 505 * ey, Z, X, (26, 16, 31), JADE)
                if k:
                    w.plate(Z * 150 + X * 505 * ex + UP * (505 - 32 * k) * ey, Z, X, (31, 16, 26), JADE)


def build(w):
    photograph(w)
    stamps(w)
    pages(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > -0.3 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "hair", "corner", "plane", "stamp", "code", "page")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Chromatin", "membrane": "Paperdolls", "cytoplasm": ("Samara", "layers"), "sky": "Nothingbutagull"}
FLORA = [
    {"species": "Palm", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Protea", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Edelweiss", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Saguaro", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Flyingfish", "element": "Time", "count": 4},
    {"species": "Camel", "element": "Charge", "count": 4},
    {"species": "Penguin", "element": "Space", "count": 3},
    {"species": "Crane", "element": "Mass", "count": 3},
]
HIVES = []
