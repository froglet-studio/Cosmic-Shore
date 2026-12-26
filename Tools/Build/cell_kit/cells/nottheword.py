"""A wizard's cellar, about a minute after a wizard said something."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, ball, Big, box, eye, floor, limb, loose, stare, turned

KEY = "nottheword"
SEED = 1289
NAME = "That Was Not the Word"
DESCRIPTION = "A wizard's cellar, about a minute after he said something. It was a very small spell, and it was only to take a little off the length. The core is the wizard. That was not the word. It has been round the room twice and it is still coming. It has picked up a chair, and the kettle, and the cat, who is quite comfortable. There are two apprentices and one pair of scissors. They have found the place in the book, and it says that on no account should anybody say it again to see. He has got his mouth shut and both hands up. He would like it to be known that he did say Tuesday was no good for this sort of thing."
ORIGIN = {
    "maker": "one wrong word",
    "today": "something in a cell is always growing, and there is always something else that is there to stop it",
    "needs": "a rope of beard to follow twice round the wall, with everything that it met on the way",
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


def way(t):
    """Where the beard has got to, t from 0 at the chin to 1."""
    lo = math.pi / 2 - 0.25 - math.tau * 2.15 * t
    la = -0.62 + 1.25 * t
    r = 760 + 90 * min(1, t * 5) + 26 * math.sin(9 * t * math.pi)
    d = at(la + 0.07 * math.sin(13 * t), lo)
    return d * r


def wizard(w):
    """He would like it to be known."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        stare(w, FACE, UP, 0.29 * e, 0.12, [(18, RUBY, 32), (56, W.BLUE, 36), (92, RUBY, 24)])
        arc(w, FACE, UP, [(e * 0.10, 0.46), (e * 0.30, 0.56), (e * 0.56, 0.44)], 48, 34, JADE, lift=504)
    w.part = "nose"
    limb(w, [spot(FACE, 0, 0.10, 470)[0], spot(FACE, 0, -0.06, 560)[0], spot(FACE, 0.0, -0.20, 590)[0]], 42, RUBY, 36, lambda t: 0.8 + 0.4 * t)
    w.part = "beard"
    for a in range(8):
        for k in range(-7, 8):
            if (a < 2 and abs(k) < 3) or abs(k) > 7.5 - 0.55 * a:
                continue
            x = 0.118 * k * (1 - 0.04 * a)
            t = W.unit(FACE + side * x)
            q = t * (500 - 8 * a) + UP * 500 * (-0.24 - 0.115 * a)
            q = q * max(1.0, 488 / np.linalg.norm(q))
            w.plate(q, W.unit(t + UP * 0.12), W.unit(UP), (50, 24 + 9 * ((k + a) % 2), 54), JADE)
    for e in (-1, 1):
        limb(w, [spot(FACE, 0.05 * e, -0.27, 530)[0], spot(FACE, 0.28 * e, -0.31, 540)[0], spot(FACE, 0.56 * e, -0.16, 525)[0]], 32, JADE, 32, lambda t: 1.15 - 0.8 * t)
    w.part = "hat"
    turned(w, UP * 270, UP, [(0, 610), (14, 606), (24, 420), (30, 404), (150, 312), (290, 196), (330, 172)], lambda t, f: RUBY, course=52, pane=60, thick=18)
    c = UP * 590
    pts = [c, c + UP * 90 + X * 30, c + UP * 170 + X * 110, c + UP * 190 + X * 220]      # it has seen better days
    limb(w, pts, 160, lambda k, n: RUBY, 48, lambda t: 1.0 - 0.80 * t)
    for k in range(9):
        g = math.tau * k / 9 + 0.35
        h = 90 + 100 * (k % 2)
        r = 404 - 0.72 * (h - 30) + 22
        o = X * math.cos(g) + Z * math.sin(g)
        m = W.unit(o + UP * 0.6)
        u, v = W.tangent_pair(m)
        q = o * r + UP * (270 + h)
        w.plate(q, m, u, (34, 16, 34), GOLD)
        for j in range(5):
            z = u * math.cos(math.tau * j / 5) + v * math.sin(math.tau * j / 5)
            w.plate(q + z * 32, m, z, (16, 14, 30), GOLD)
    w.part = "arm"
    for e in (-1, 1):
        s = W.unit(X * e * 0.95 - UP * 0.30) * 500
        p1, h = X * e * 690 - UP * 250 + Z * 120, X * e * 650 + UP * 130 + Z * 330
        limb(w, [s, p1, h], 56, RUBY, 42, lambda t: 0.95 + 0.25 * t)
        ball(w, h + W.unit(h - p1) * 40, 48, UP, GOLD, 27, 14)
        for j in range(4):
            v = W.unit(UP + X * (0.34 * (j - 1.5)))
            limb(w, [h + UP * 72 + v * 10, h + UP * 66 + v * 90], 13, GOLD, 26)


def growth(w):
    """And it is still coming."""
    w.part = "growth"
    chin = FACE * 440 - UP * 600
    n = 150
    path = [way(t) for t in np.linspace(0, 1, n)]
    path = [FACE * 430 - UP * 470, chin + FACE * 60 - UP * 40, (chin + path[0]) / 2 + FACE * 90 - UP * 70] + path
    limb(w, path, 66, JADE, 58, lambda t: 1.1 - 0.35 * t)
    a, b = path[-1], path[-4]
    go = W.unit(a - b)
    for j in range(5):                                          # the end of it, for now
        v = W.unit(go + W.tangent_pair(go)[0] * 0.35 * (j - 2))
        limb(w, [a + v * 20, a + v * 130], 17, JADE, 30, lambda t: 1.0 - 0.6 * t)


def cat(w, c, look, size=1.7):
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    w.part = "cat"
    limb(b, [p(-34, 4), p(0, 10), p(34, 6)], 30, GOLD, 15, lambda t: 0.8 + 0.8 * t * (1 - t) * 2)
    ball(b, p(46, 34), 26, u, GOLD, 13, 10)
    for e in (-1, 1):
        b.plate(p(46, 72, 17 * e), f, W.unit(u + s * 0.3 * e), (17, 9, 24), RUBY)
        for j in range(-1, 2):
            b.plate(p(78, 40 - 2 * abs(j), 12 * e + 5.5 * j), f, s, (6, 8, 5), RUBY)
    b.plate(p(80, 28), f, u, (9, 8, 8), RUBY)
    limb(b, [p(-44, 0), p(-60, -26, 14), p(-56, -64, 20), p(-70, -84, 10)], 8, GOLD, 14)


def apprentice(w, c, look, coat, act, size=1.75):
    p, f, u, s = loose(c, UP, look)
    b = Big(w, c, size)
    w.part = "apprentice"
    turned(b, p(0, -84), u, [(0, 40), (50, 34), (100, 28), (128, 24), (138, 12)], lambda t, q: coat, course=18, pane=18, thick=9)
    ball(b, p(4, 78), 23, u, GOLD, 12, 9)
    turned(b, p(2, 90), u, [(0, 38), (3, 36), (6, 25), (40, 12), (62, 4)], lambda t, q: coat, course=11, pane=14, thick=7)
    for e in (-1, 1):
        b.plate(p(28, 82, 9 * e), f, u, (9, 7, 9), RUBY if coat != RUBY else JADE)
        limb(b, [p(2, 40, 24 * e), p(30, 24, 34 * e), p(60, 34, 18 * e)], 10, coat, 14)
    b.plate(p(28, 68), f, s, (6, 6, 12), RUBY)
    if act == "scissors":
        for e in (-1, 1):
            b.ring(p(72, 26 + 22 * e), s, 17, 8, 8, 9, RUBY, fill=0.94)
            b.rod([p(86, 30 + 14 * e), p(190, 30 - 30 * e)], 12, 7, 24, W.BLUE, normal=s, fill=0.95)
    else:                                                       # the place in the book
        for e in (-1, 1):
            m = W.unit(-f * 0.75 + u * 0.6 + s * 0.22 * e)
            b.plate(p(74, 40, 29 * e), m, u, (60, 8, 54), W.BLUE)
            for j in range(4):
                b.plate(p(68, 58 - 11 * j, 29 * e), m, s, (4, 6, 38 - 9 * (j == 3)), RUBY)


def cellar(w):
    w.part = "found"                                            # everything that it met on the way
    k1 = way(0.30)
    o = W.unit(k1)
    p, f, u, s = loose(k1 + UP * 128, UP + o * 0.2, np.cross(UP, o))
    for x in (-1, 1):                                           # a chair
        for z in (-1, 1):
            w.rod([p(54 * x, -60, 54 * z), p(54 * x, 0 if x > 0 else 190, 54 * z)], 18, 18, 44, GOLD, normal=f, fill=0.95)
    for z in range(3):
        w.plate(p(0, 6, 44 * (z - 1)), u, f, (40, 16, 130), GOLD)
    for y in (90, 150):
        w.plate(p(-54, y), f, s, (34, 14, 104), GOLD)
    k2 = way(0.64)
    c = k2 + UP * 84
    turned(w, c, UP, [(0, 20), (6, 74), (60, 82), (110, 58), (124, 24), (140, 16), (146, 6)], lambda t, q: RUBY, course=26, pane=32, thick=13)      # the kettle
    t0 = W.unit(np.cross(UP, W.unit(k2)))
    limb(w, [c + UP * 56 + t0 * 76, c + UP * 70 + t0 * 126, c + UP * 112 + t0 * 146], 15, RUBY, 28)
    w.rod([c + UP * 112 - t0 * 56, c + UP * 180 - t0 * 40, c + UP * 180 + t0 * 40, c + UP * 112 + t0 * 56], 14, 14, 34, GOLD, normal=W.unit(k2), fill=0.95)
    q = way(0.36)
    cat(w, q + UP * 146, Z + X * 0.15, 2.0)
    for lo, coat, act in ((0.72, RUBY, "scissors"), (4.3, JADE, "book")):
        o = at(0, lo)
        c = o * 830 + UP * (210 if act == "scissors" else 430)
        tn = np.cross(UP, o)
        apprentice(w, c, -o + tn * (0.5 if lo < 1 else -0.5) * -1, coat, act)
        w.part = "shelf"
        for i in range(-2, 3):
            for j in range(-1, 3):
                w.plate(o * (840 + 74 * j) + tn * 84 * i + UP * float(c[1] - 164), UP, o, (78, 22, 68), W.BLUE)
    w.part = "bottle"
    for k in range(18):
        lo = -0.5 - 2.3 * (k % 9) / 8
        la = (0.62, -0.68)[k // 9]
        d = at(la, lo)
        o = W.unit(d * np.array([1, 0, 1]))
        h = 90 + 60 * ((k * 0.7549) % 1)
        r = 38 + 16 * ((k * 0.5698) % 1)
        turned(w, d * 1020 - UP * 50, UP, [(0, 10), (4, r), (h * 0.6, r), (h * 0.78, r * 0.4), (h, r * 0.4), (h + 5, 6)], lambda t, q, k=k: (RUBY, GOLD, JADE)[k % 3], course=24, pane=27, thick=11)
        w.plate(d * 1020 - UP * 66, UP, o, (150, 16, 126), W.BLUE)


def build(w):
    wizard(w)
    cellar(w)
    growth(w)
    wall(w, hole=lambda d: d[1] > 0.45 and abs(math.atan2(d[2], d[0]) % (math.tau / 5) - math.pi / 5) < 0.24 and d[1] < 0.85, rows=36, wide=130)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ FACE > 0.1 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.12, -0.24)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1100, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "nose", "arm", "apprentice", "cat", "found", "beard", "hat", "growth", "shelf", "bottle", "wall")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1010 + UP * 120, -UP * 20, UP, 120),
    "wizard": eye(FACE * 970 + UP * 60, UP * 30, UP, 94),
    "scissors": eye(X * 120 + Z * 960 + UP * 330, at(0, 0.72) * 830 + UP * 210, UP, 84),
    "cat": eye(-X * 629 + UP * 72 + Z * 757, way(0.36) + UP * 130, UP, 66),
    "round": eye(X * 560 - Z * 420 + UP * 260, -X * 200 - Z * 900 + UP * 60, UP, 112),
    "back": eye(-Z * 660 - X * 100 + UP * 330, UP * 20, UP, 120),
}
PARTS = {"nucleus": "Cone", "membrane": "Script", "cytoplasm": ("Helix", "streams"), "sky": "Spiral"}
FLORA = [
    {"species": "LanternCap", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
    {"species": "GreatCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "ShelfStair", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "DevilsFingers", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.1},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Hopper", "element": "Time", "count": 4},
    {"species": "Monitor", "element": "Charge", "count": 4},
    {"species": "Salamander", "element": "Space", "count": 4},
    {"species": "Hedgehog", "element": "Mass", "count": 3},
]
HIVES = []
