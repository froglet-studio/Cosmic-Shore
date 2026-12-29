"""A library in a cave, with somebody at the desk who is bringing one back."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, box, eye, floor, limb, loose, stare, turned

KEY = "overdue"
SEED = 1613
NAME = "Nine Hundred Years Overdue"
DESCRIPTION = "A library in a cave. It is the oldest one there is, and it is open until five. The core is the librarian. She has known every book in here since it was wet. There was one gap on one shelf, on the left, low down, and she has looked at it every day for nine hundred years. A man has just come in. He has a beard, and a helmet, and a boat outside. He has got a book under his arm. He says that he is sorry. He says that it was very good. He took it to read on the way, and then there was a good deal of weather, and one thing led to another. She has worked out what he owes. It is on that bit of paper. It has gone all the way round the room, and it is still coming out."
ORIGIN = {
    "maker": "paper, dust, and a very long memory",
    "today": "a cell keeps a careful copy of everything, and knows at once when one page is not in its place",
    "needs": "a round room of bookshelves with a strip of paper going right round it, and a man in a helmet at the desk",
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


def librarian(w):
    """She has worked out what he owes."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.31 * e, 0.10, [(22, RUBY, 36), (56, W.BLUE, 32), (84, W.BLUE, 28)], lid=0.45, colour=GOLD)
        for k in range(20):                                     # over the top of her spectacles
            g = math.tau * k / 20
            q, m = spot(FACE, 0.31 * e + 0.235 * math.cos(g), 0.02 + 0.20 * math.sin(g), 522)
            o = W.unit(side * math.cos(g) * 0.20 + UP * math.sin(g) * 0.235)
            w.plate(q, m, o, (38, 20, 20), JADE)
        arc(w, FACE, UP, [(e * 0.14, 0.40), (e * 0.32, 0.50), (e * 0.50, 0.42)], 22, 32, RUBY, lift=506)
        a = side * e * 330 + FACE * 380 - UP * 10
        limb(w, [W.unit(a) * 520, W.unit(side * e * 0.95 + FACE * 0.2 - UP * 0.35) * 530, W.unit(side * e * 0.7 + FACE * 0.45 - UP * 0.75) * 540], 8, GOLD, 26)
    arc(w, FACE, UP, [(-0.08, 0.06), (0, 0.10), (0.08, 0.06)], 18, 24, JADE, lift=524)
    w.part = "mouth"
    arc(w, FACE, UP, [(-0.13, -0.36), (0, -0.34), (0.13, -0.36)], 26, 32, RUBY, lift=506)
    w.part = "bun"
    ball(w, UP * 560 - FACE * 60, 140, UP, RUBY, 44, 22)
    for e in (-1, 1):                                           # with two pencils in it
        a = UP * 590 - FACE * 40
        limb(w, [a - side * 250 * e - UP * 60, a - side * 150 * e - UP * 10], 15, GOLD, 30)
        limb(w, [a + side * 150 * e + UP * 70, a + side * 230 * e + UP * 120, a + side * 270 * e + UP * 146], 15, GOLD, 30, lambda t: 1.0 if t < 0.7 else 0.4)
    w.part = "fringe"
    for k in range(-6, 7):
        x = 0.115 * k
        for j in range(2):
            q, m = spot(FACE, x, 0.80 - 0.11 * j - 0.55 * x * x, 500)
            w.plate(q, m, W.unit(UP + side * 0.5 * x), (54, 30, 54), RUBY)
    w.part = "arm"
    s = W.unit(-side * 0.80 - UP * 0.55 + FACE * 0.1) * 488
    hand = -side * 130 - UP * 420 + FACE * 560
    limb(w, [s, -side * 640 - UP * 500 + FACE * 220, hand], 50, JADE, 40, lambda t: 1.1 - 0.3 * t)
    ball(w, hand, 44, UP, GOLD, 24, 12)


def bill(w):
    """It is still coming out."""
    w.part = "bill"
    pts = [-np.cross(UP, FACE) * 60 - UP * 440 + FACE * 600, FACE * 640 - UP * 600 + np.cross(UP, FACE) * 240, at(-0.55, 0.92) * 900, at(-0.20, 0.30) * 930, at(0.02, -0.40) * 930, at(-0.12, -1.10) * 930, at(0.04, -1.80) * 930, at(-0.10, -2.50) * 930, at(0.04, -3.10) * 930, at(-0.14, -3.55) * 920]
    path = []
    for i in range(len(pts) - 1):
        a, b, c, d = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for j in range(26):
            t = j / 26
            path.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    last, side, n = path[0], UP, 0
    for q in path[1:]:
        if np.linalg.norm(q - last) < 44:
            continue
        t = W.unit(q - last)
        o = W.unit(q)
        m = W.unit(o - t * (o @ t))
        v = np.cross(m, t)
        if v @ side < 0:
            v = -v
        side = v
        for i in range(-2, 3):
            p = (q + last) / 2 + v * 36 * i
            if 520 < np.linalg.norm(p) < 1080:
                w.plate(p, m, t, (34.5, 13, 42), GOLD if abs(i) == 2 else RUBY if n % 2 and i in ((-1, 0), (0, 1), (-1, 1), (0,))[(n // 2) % 4] else W.BLUE)
        last = q
        n += 1


def borrower(w):
    """One thing led to another."""
    d = at(0, 2.30)
    c = d * 825 - UP * 70
    look = W.unit(-d + Z * 0.85)
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, 2.2)
    w.part = "borrower"
    limb(b, [p(0, -44), p(2, -6), p(2, 34)], 36, RUBY, 15, lambda t: 1.05 - 0.15 * t)
    ball(b, p(4, 66), 28, u, GOLD, 13, 10)
    for e in (-1, 1):
        b.plate(p(35, 72, 11 * e), f, u, (6, 7, 9), RUBY)
        limb(b, [p(2, 98, 24 * e), p(2, 110, 44 * e), p(4, 132, 50 * e)], 9, GOLD, 13, lambda t: 1.2 - 0.8 * t)
        limb(b, [p(0, -54, 17 * e), p(4, -94, 18 * e)], 12, JADE, 14)
    turned(b, p(2, 78), u, [(0, 33), (10, 33), (24, 24), (32, 6)], lambda t, q: JADE, course=11, pane=14, thick=8)
    for i in range(-2, 3):                                      # a beard, in plaits
        limb(b, [p(28, 54 - 2 * abs(i), 9 * i), p(42, 34, 10 * i), p(44, 10 + 6 * abs(i), 10 * i)], 7, W.BLUE, 12, lambda t: 1.1 - 0.5 * t)
    limb(b, [p(2, 26, 36), p(20, -4, 52), p(44, -6, 40)], 11, RUBY, 13)
    limb(b, [p(2, 26, -36), p(30, 6, -50), p(62, 14, -34)], 11, RUBY, 13)
    w.part = "book"
    q = c + (p(66, 16, 4) - c) * 2.2
    n = W.unit(f + u * 0.2)
    box(w, q, n, UP, np.cross(UP, n), (60, 170, 130), JADE)
    for i in (-1, 0, 1):
        w.plate(q + n * 42 + UP * 34 * i, n, np.cross(UP, n), (24 if i else 40, 12, 90 if i else 50), GOLD)
    ledge(w, c, d, 238, None, 2, (-1, 2))


def shelves(w):
    """She has known every one of them since it was wet."""
    for row in range(5):
        la = (-0.44, -0.20, 0.06, 0.32, 0.58)[row]
        r = 1050 * math.cos(la)
        y = 1050 * math.sin(la)
        n = int(math.tau * r / 60)
        w.part = "shelf"
        for k in range(n):
            g = math.tau * k / n
            o = X * math.cos(g) + Z * math.sin(g)
            w.plate(o * (r - 10) + UP * y, UP, o, (math.tau * r / n * 0.95, 18, 90), W.BLUE)
        w.part = "books"
        g, k = 0.0, 0
        while g < math.tau - 0.05:
            wide = 26 + 26 * ((k * 0.618 + row * 0.27) % 1)
            h = 120 + 60 * ((k * 0.754 + row * 0.41) % 1)
            o = X * math.cos(g) + Z * math.sin(g)
            if (k * 7 + row * 3) % 11 < 8:                      # and one gap
                team = (RUBY, JADE, GOLD)[(k // 4 + row) % 3] if (k // 4 + 2 * row) % 3 == 0 else W.BLUE
                w.plate(o * r + UP * (y + 14 + h / 2), W.unit(-o), UP, (wide * 0.9, 44, h), team)
            g += wide / r
            k += 1


def build(w):
    librarian(w)
    bill(w)
    borrower(w)
    shelves(w)
    wall(w, hole=lambda d: d[1] > 0.955, rows=36, wide=136)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > 0.1 else RUBY if d[1] > -0.1 else JADE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.98, -0.80)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "bun", "fringe", "arm", "borrower", "book", "bill", "shelf", "books", "ledge", "wall")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1000 + UP * 60, UP * 10, UP, 122),
    "librarian": eye(FACE * 990 + UP * 30, UP * 30, UP, 104),
    "borrower": eye(X * 180 + Z * 940 + UP * 40, at(-0.04, 2.30) * 830, UP, 92),
    "bill": eye(-X * 180 + Z * 940 + UP * 40, at(-0.20, 0.55) * 920, UP, 96),
    "shelves": eye(X * 640 + Z * 40 + UP * 60, X * 260 - Z * 900 + UP * 60, UP, 112),
    "back": eye(-X * 560 - Z * 420 + UP * 60, X * 500 - Z * 860, UP, 112),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Compasses", "cytoplasm": ("Button", "layers"), "sky": "Library"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.05},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Panda", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
    {"species": "Earwig", "element": "Mass", "count": 3},
]
HIVES = []
