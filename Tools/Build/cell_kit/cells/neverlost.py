"""The margin of a very holy book, a long way down the page."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, eye, floor, limb, picture, seen, turned

KEY = "neverlost"
SEED = 2837
NAME = "The Snail Has Never Lost"
DESCRIPTION = "The middle of the page is for the holy part. It is in black, and it is very serious, and nobody is allowed to make a mistake in it. But there is a good inch all the way round, and it was a long winter. So there is a rabbit with a trumpet. There is a fish in a bishop's hat. And there is a knight, in full armour, on his knees, with his sword on the ground in front of him, and he is begging for his life, and what he is begging it from is a snail. It is in this book. It is in the next book. It is in hundreds of them, from all over, for sixty years, a knight and a snail, and the snail has never lost. Nobody knows why. Nobody wrote it down. The core is the letter O, and the holy part begins with it. It has a front seat. It has seen all of them. It could tell you exactly what the joke was. It starts to, every time, and then it remembers whose book this is, and it only sings."
ORIGIN = {
    "maker": "a long winter, and a good inch of clean margin",
    "today": "what was drawn for a joke may be the only part that anybody goes back to look at",
    "needs": "a page edge full of curling vines with leaves and berries, a gold letter O round a singing face, a huge calm snail on one side and a knight on his knees on the other",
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


def vines(w):
    """There is a good inch all the way round."""
    curls = [(-1.40, 0.72, 0.30, 1), (-0.78, 0.92, 0.22, -1), (0.78, 0.92, 0.22, 1), (1.40, 0.72, 0.30, -1), (-1.42, -0.86, 0.26, -1), (1.42, -0.86, 0.26, 1), (-0.72, -0.96, 0.20, 1), (0.72, -0.96, 0.20, -1), (0.0, 1.06, 0.18, 1),
             (-1.98, 0.30, 0.26, -1), (1.98, 0.30, 0.26, 1), (-1.98, -0.50, 0.24, 1), (1.98, -0.50, 0.24, -1)]
    for q, (cx, cy, r, turn) in enumerate(curls):
        pts = []
        start = math.atan2(-cy, -cx)
        for k in range(34):
            t = k / 33
            g = start + turn * 4.3 * math.pi * t * 0.92
            rr = r * (1.0 - 0.80 * t)
            pts.append((cx + rr * math.cos(g), cy + rr * math.sin(g)))
        w.part = "vine"
        line(w, pts, 0.036, JADE, ZOOM, step=0.052)
        for k in range(1, 24, 3):                               # with a leaf at every turn
            x, y = pts[k]
            g = math.atan2(y - cy, x - cx)
            m = seen(x + 0.075 * math.cos(g), y + 0.075 * math.sin(g), 1025, zoom=ZOOM)
            if math.hypot(x, y) * ZOOM < 0.54 or m[0][2] > 820:
                continue
            w.part = "leaf"
            o = m[2] * math.cos(g) + m[3] * math.sin(g)
            for s in (-1, 0, 1):
                v = m[2] * math.cos(g + 0.75 * s) + m[3] * math.sin(g + 0.75 * s)
                w.plate(m[0] + v * 0.030 * m[1], m[4], W.unit(v), (0.030 * m[1], 12, 0.075 * m[1]), (RUBY, JADE)[(k // 3 + q) % 2])
        w.part = "flower"
        c, one, right, up, look = seen(cx, cy, 1010, zoom=ZOOM)
        if c[2] < 820:
            for i in range(6):
                g = math.tau * i / 6
                o = right * math.cos(g) + up * math.sin(g)
                w.plate(c + o * 0.050 * one, look, W.unit(o), (0.042 * one, 14, 0.062 * one), (RUBY, GOLD)[q % 2])
            w.plate(c + look * 10, look, up, (0.036 * one, 16, 0.036 * one), (GOLD, RUBY)[q % 2])


def snail(w):
    """And the snail has never lost."""
    c, one, right, up, look = seen(1.56, 0.02, 900, zoom=ZOOM)
    a, b = -W.unit(right), W.unit(up)                           # a looks in, to the knight
    b = W.unit(b - a * (a @ b))
    put = lambda x, y, z=0.0: c + a * x + b * y + look * z
    w.part = "shell"
    for k in range(66):
        t = k / 65
        g = 5.4 * math.pi * t
        r = 172 * (1 - t) ** 0.85 + 12
        ball(w, put(-40 + r * math.cos(g), 60 + r * math.sin(g), 34 * t), 47 * (1 - t) ** 0.8 + 12, look, (RUBY, GOLD)[(k // 3) % 2], 32, 11, tall=0.8, skip=lambda o: o @ look < 0.15)
    w.part = "snail"
    limb(w, [put(-300, -170), put(-150, -168), put(40, -160), put(170, -120), put(226, -20), put(238, 70)], 48, JADE, 34, lambda t: 0.45 + 0.75 * min(1, 2.2 * t))
    ball(w, put(244, 92), 58, UP, JADE, 27, 10)
    for e in (-1, 1):
        limb(w, [put(256, 130, 24 * e), put(286, 196, 40 * e), put(300, 238, 46 * e)], 9, JADE, 24)
        ball(w, put(304, 254, 46 * e), 21, UP, GOLD, 14, 8)
    for i in range(4):
        w.plate(put(262 + 13 * i, 74 + 3 * i, 56 - 9 * i), W.unit(look + a), a, (9, 9, 14), RUBY)


def knight(w):
    """He is begging for his life."""
    c, one, right, up, look = seen(-1.26, -0.10, 860, zoom=ZOOM)
    a, b = W.unit(right), W.unit(up)                            # a looks in, to the snail
    b = W.unit(b - a * (a @ b))
    put = lambda x, y, z=0.0: c + a * x + b * y + look * z
    w.part = "knight"
    turned(w, put(0, 0), b, [(-110, 74), (-40, 80), (60, 88), (96, 44)], lambda h, g: W.BLUE if int(h * 5) % 2 else JADE, 30, 30, 11)
    limb(w, [put(-10, -110, 30), put(110, -120, 40), put(100, -210, 36)], 36, W.BLUE, 30)
    limb(w, [put(-20, -120, -30), put(30, -216, -20), put(-110, -232, -30)], 36, W.BLUE, 30)
    h = put(20, 156)
    ball(w, h, 66, b, W.BLUE, 28, 11, tall=1.12)
    for i in range(3):
        w.plate(h + a * 52 + look * 36 + b * (24 - 19 * i), W.unit(a + look * 0.7), W.unit(look - a * 0.7), (8, 13, 78), RUBY)
    limb(w, [h + b * 70, h + b * 128 - a * 20, h + b * 150 - a * 90, h + b * 104 - a * 140], 20, RUBY, 24, lambda t: 1.3 - 0.8 * t)
    for e in (-1, 1):
        limb(w, [put(30, 62, 46 * e), put(110, 20, 50 * e), put(176, 78, 14 * e)], 21, JADE, 28)
    ball(w, put(188, 100), 30, b, GOLD, 18, 9)
    w.part = "sword"
    for i in range(7):
        w.plate(put(120 + 34 * i, -262, 60), look, a, (22 - 2 * max(0, i - 4) * 3, 12, 32), JADE)
    w.plate(put(92, -262, 60), look, b, (15, 16, 92), GOLD)
    limb(w, [put(84, -262, 60), put(40, -262, 60)], 11, RUBY, 22)


def rabbit(w):
    """So there is a rabbit with a trumpet."""
    c = seen(0.62, -0.88, 850, zoom=ZOOM)[0]
    w.part = "rabbit"
    ball(w, c, 62, UP, GOLD, 28, 10, tall=1.2)
    h = c + UP * 104
    ball(w, h, 42, UP, GOLD, 21, 9)
    for e in (-1, 1):
        limb(w, [h + UP * 34 + X * 15 * e, h + UP * 116 + X * 30 * e], 13, GOLD, 24)
        w.plate(h + Z * 40 + X * 16 * e + UP * 8, Z, UP, (10, 9, 14), RUBY)
    limb(w, [h + Z * 42 - UP * 12, h + Z * 80 + X * 90 + UP * 24, h + Z * 90 + X * 170 + UP * 58], 9, JADE, 24)
    turned(w, h + Z * 92 + X * 190 + UP * 66, W.unit(X + UP * 0.4), [(-20, 10), (10, 22), (34, 48)], lambda t, a: JADE, 17, 19, 8)


def letter(w):
    """The holy part begins with it."""
    w.part = "letter"
    for r, team, wide in ((492, RUBY, 20), (542, GOLD, 70), (592, RUBY, 20)):
        n = 58
        for i in range(n):
            g = math.tau * i / n
            o = X * math.cos(g) + UP * math.sin(g)
            w.plate(Z * 60 + o * r, Z, np.cross(Z, o), (wide, 26, math.tau * r / n * 0.95), team)
    for i in range(16):
        g = math.tau * i / 16
        o = X * math.cos(g) + UP * math.sin(g)
        ball(w, Z * 80 + o * 542, 19, Z, JADE if i % 2 else RUBY, 15, 8)
    w.part = "face"
    for e in (-1, 1):
        arc(w, Z, UP, [(0.15 * e, 0.12), (0.25 * e, 0.20), (0.34 * e, 0.22), (0.43 * e, 0.20), (0.53 * e, 0.12)], 26, 20, RUBY)
        arc(w, Z, UP, [(0.16 * e, 0.42), (0.34 * e, 0.50), (0.52 * e, 0.44)], 20, 18, RUBY)
        p, d = spot(Z, 0.54 * e, -0.14, 474)
        w.plate(p, d, UP, (62, 14, 42), GOLD)
    p, d = spot(Z, 0, -0.28, 486)
    w.ring(p, d, 50, 26, 18, 14, RUBY, fill=0.95)


def build(w):
    letter(w)
    snail(w)
    knight(w)
    rabbit(w)
    vines(w)
    wall(w, hole=lambda d: d @ Z > 0.76, rows=22, wide=205)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: JADE if d @ Z > -0.2 else RUBY if d[1] > 0 else GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "letter", "shell", "snail", "knight", "sword", "rabbit", "flower", "leaf", "vine")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Typewriter", "membrane": "Puzzle", "cytoplasm": ("Scriptorium", "streams"), "sky": "Library"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Snowdrop", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Hare", "element": "Mass", "count": 4},
    {"species": "Fox", "element": "Time", "count": 4},
    {"species": "Swan", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
    {"species": "Bee", "element": "Mass", "count": 3},
]
HIVES = []
