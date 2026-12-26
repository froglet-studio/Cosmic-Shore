"""The inside of a sofa, underneath the cushions, with a hand coming down between them."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, box, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "downtheback"
SEED = 1097
NAME = "Down the Back"
DESCRIPTION = "The inside of a sofa, under the cushions, where things go. There is a pencil here from before the war and a comb from after it. There is a piece of the sky from a jigsaw of a harbour, and in a cupboard upstairs there is a harbour with a hole in it. The core is a mint. It went down in 1988, in the good suit, and it has picked up a certain amount of fluff. A hand comes down between the cushions, feels about, finds the comb, and says no. Finds the mint. It stops. There is a long pause while somebody at the other end of the arm thinks it over."
ORIGIN = {
    "maker": "horsehair, jute, eighty springs, and gravity",
    "today": "a cell holds what it grows; this one holds what was dropped",
    "needs": "a slot of light the whole length of the roof, and a hand to dodge",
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

SLOT = UP


def springs(w):
    """Eighty, once."""
    w.part = "spring"
    for k in range(13):
        if k == 3:
            continue                                            # that one went in 1974
        lo = math.tau * k / 13 + 0.12
        d = at(-0.86 if k % 2 else -0.62, lo)
        a = d * 1090
        go = W.unit(UP * 0.9 - d * 0.35)
        u, v = W.tangent_pair(go)
        tall, turns = (430, 5.2) if k % 3 else (300, 4.0)
        n = int(turns * 15)
        pts = []
        for j in range(n + 1):
            t = j / n
            r = 78 * (0.82 + 0.36 * abs(2 * t - 1))
            g = math.tau * turns * t
            q = a + go * (30 + tall * t) + (u * math.cos(g) + v * math.sin(g)) * r
            if 470 < np.linalg.norm(q) < 1120:
                pts.append(q)
        w.rod(pts, 17, 17, 36, (GOLD, JADE)[k % 2], normal=lambda q, a=a, go=go: W.unit(q - a - go * float((q - a) @ go)), fill=0.95)


def hand(w):
    """No. No. ...Hm."""
    w.part = "sleeve"
    a, b = UP * 1165 - Z * 90, UP * 900 + Z * 40
    limb(w, [a, b], 128, JADE, 44)
    w.ring(b - UP * 16, W.unit(b - a), 142, 48, 26, 24, GOLD, fill=0.95)
    w.part = "hand"
    c = UP * 800 + Z * 95
    limb(w, [b, c + UP * 40], 66, W.BLUE, 32)
    ball(w, c, 104, W.unit(UP + Z * -0.4), W.BLUE, 38, 18, tall=0.95)
    for k in range(4):
        x = (k - 1.5) * 56
        long = (0.82, 1.0, 1.04, 0.80)[k]
        p0 = c + X * x + Z * 70 - UP * 46
        p1 = p0 + (Z * 96 - UP * 46 + X * x * 0.35) * long
        p2 = p1 + (Z * 26 - UP * 92 + X * x * 0.12) * long
        p3 = p2 + (-Z * 28 - UP * 66) * long
        limb(w, [p0, p1, p2, p3], 25, W.BLUE, 27, lambda t: 1.08 - 0.24 * t)
        w.plate(p3 + Z * 27 + UP * 16, Z, UP, (28, 11, 34), RUBY)
    limb(w, [c + X * 84 - UP * 20, c + X * 150 - UP * 66 + Z * 30, c + X * 108 - UP * 160 + Z * 66], 30, W.BLUE, 28, lambda t: 1.08 - 0.24 * t)
    w.part = "watch"
    w.ring(b - UP * 62 + Z * 12, W.unit(UP - Z * 0.3), 78, 32, 13, 14, RUBY, fill=0.94)


def comb(w):
    c = X * 800 + UP * 130 + Z * 160
    p, f, u, s = loose(c, UP * 0.94 + Z * 0.3, -X * 0.9 + Z * 0.15)
    w.part = "comb"
    w.rod([p(0, 78, -250), p(0, 96, 0), p(0, 78, 250)], 58, 26, 62, RUBY, normal=f, fill=0.96)
    for k in range(17):
        if k in (4, 11, 12):
            continue                                            # well, it is old
        x = -232 + 29 * k
        w.plate(p(0, -8, x), f, u, (15, 20, 118), RUBY)


def pencil(w):
    c = -X * 760 - UP * 80 + Z * 260
    p, f, u, s = loose(c, UP * 0.7 + X * 0.5, Z * 0.8 + UP * 0.45)
    w.part = "pencil"
    limb(w, [p(-270, 0), p(190, 0)], 38, lambda k, n: GOLD if k > 1 else (RUBY if k < 1 else JADE), 45)
    limb(w, [p(192, 0), p(292, 0)], 38, lambda k, n: RUBY if k >= n - 1 else W.BLUE, 25, lambda t: 1.0 - 0.86 * t)
    for k in range(5):                                          # chewed
        w.plate(p(-170 + 26 * k, 47), u, s, (18, 16, 38), JADE)


def piece(w):
    """Sky."""
    c = -X * 470 + UP * 330 - Z * 660
    p, f, u, s = loose(c, UP + X * 0.35, W.unit(-c) + X * 0.2)
    w.part = "piece"
    A = ("....JJ......", "...JJJJ.....", "....JJ......", ".JJJJJJJJJ..", ".JJJJJJJJJ..", ".JJJWWJJJJ..", ".JJWWWWJJJJJ", ".JJJJJJJJJJJ", ".JJJJJJJJJ..", ".JJJ..JJJJ..", ".JJ....JJJ..", ".JJJ..JJJJ..")
    mosaic(w, lambda x, y: (p(0, y, x), f, u), A, 38, {"J": JADE, "W": W.BLUE}, thick=30, fill=0.95)


def coin(w, c, n, r, team):
    n = W.unit(n)
    u, v = W.tangent_pair(n)
    w.part = "coin"
    w.ring(c, n, r, 24, 15, max(9, int(r / 7.5)), team, fill=0.95)
    for j in range(2):
        q = (r - 12) * (j + 0.5) / 2
        many = max(4, int(round(math.tau * q / 44)))
        for k in range(many):
            g = math.tau * k / many
            o = u * math.cos(g) + v * math.sin(g)
            w.plate(c + o * q, n, o, (math.tau * q / many * 0.88, 12, (r - 14) / 2 * 0.93), team)


def things(w):
    """And eleven pence."""
    for k, (la, lo, r, team) in enumerate(((-0.30, 0.55, 84, GOLD), (-0.52, 1.30, 68, JADE), (-0.20, 2.35, 92, GOLD), (0.28, 3.7, 80, GOLD), (-0.35, 4.3, 70, JADE), (0.36, 5.6, 88, GOLD), (-0.1, 5.2, 66, GOLD))):
        d = at(la, lo)
        coin(w, d * 900, W.unit(-d + 0.6 * np.array([math.sin(k * 2.0), math.cos(k), math.sin(k * 1.3)])), r, team)
    c = X * 380 - Z * 740 + UP * 40                             # the remote. It was here the whole time
    p, f, u, s = loose(c, UP * 0.9 + X * 0.4, -W.unit(c))
    w.part = "remote"
    for a in range(-5, 6):
        for b in (-1, 0, 1):
            on = a % 2 == 0 and a < 5
            w.plate(p(0, a * 44, b * 50), f, u, (47, 40, 41), W.BLUE)
            if on:
                w.plate(p(30, a * 44, b * 50), f, u, (28, 16, 24), RUBY if a == 4 and b == 1 else (GOLD if a > 0 else JADE))
    w.part = "popcorn"
    for k, (la, lo) in enumerate(((0.34, 2.95), (-0.28, 2.75), (0.10, 0.25), (-0.30, 0.10), (-0.45, 5.75), (0.12, 4.15), (0.36, 4.7), (-0.42, 3.4))):
        q = at(la, lo) * (820 + 60 * math.sin(k * 2))
        for j, o in enumerate((X, UP, Z, -X - UP, -Z + UP * 0.4)):
            ball(w, q + W.unit(o) * 32, 33, W.unit(o), GOLD if j else RUBY, 22, 10)
    c = Z * 800 - UP * 330 - X * 160                            # a small lead soldier, still on duty
    p, f, u, s = loose(c, UP * 0.92 + X * 0.35, W.unit(Z * 0.2 + X * 0.7))
    b = Big(w, c, 1.8)
    w.part = "toy"
    b.ring(p(0, -84), u, 34, 13, 30, 12, JADE, fill=0.94)
    for e in (-1, 1):
        limb(b, [p(0, -72, e * 11), p(0, -10, e * 12)], 10, W.BLUE, 16)
        limb(b, [p(0, 38, e * 22), p(6, 8, e * 32), p(20, -8 + 40 * (e > 0), e * 28)], 8, RUBY, 14)
    limb(b, [p(0, -8), p(0, 42)], 21, RUBY, 14)
    ball(b, p(0, 64), 15, u, GOLD, 10, 8)
    limb(b, [p(0, 78), p(0, 122)], 18, JADE, 13)
    b.rod([p(26, -20, 30), p(26, 124, 26)], 8, 8, 20, GOLD, normal=f, fill=0.95)


def fluff(w):
    """A certain amount."""
    w.part = "fluff"
    for k, d in enumerate(W.fibonacci(48)):
        if abs(d[2]) > 0.80 or d[1] > 0.72:
            continue
        a, b = W.tangent_pair(d)
        g = k * 2.4
        t = a * math.cos(g) + b * math.sin(g)
        pts = [d * 462, d * 520 + t * 30, d * 548 + t * 84, d * 520 + t * 130 + np.cross(d, t) * 40 * math.sin(k)]
        w.rod(pts, 9, 9, 28, JADE if k % 3 else RUBY, normal=d, fill=0.9)


def sofa(w):
    w.part = "piping"
    for e in (-1, 1):                                           # where the two cushions meet
        limb(w, [W.unit(UP + Z * z + X * e * 0.20) * 1086 for z in np.linspace(-1.5, 1.5, 28)], 34, GOLD, 56)
    w.part = "cushion"
    for e in (-1, 1):
        for a in range(3):
            for k in range(-3, 4):
                d = W.unit(UP + X * e * (0.42 + 0.30 * a) + Z * 0.30 * k * (1 + 0.1 * a))
                if d[1] < 0.55:
                    continue
                ball(w, d * 1070, 40, d, RUBY, 28, 12)
    w.part = "webbing"
    for k in range(-3, 4):
        w.rod([W.unit(-UP + X * 0.27 * k + Z * z) * 1100 for z in np.linspace(-0.9, 0.9, 12)], 92, 14, 150, RUBY, normal=lambda q: W.unit(q), fill=0.93)
        w.rod([W.unit(-UP + Z * 0.27 * k + X * z) * 1076 for z in np.linspace(-0.9, 0.9, 12)], 92, 14, 150, GOLD, normal=lambda q: W.unit(q), fill=0.93)


def mint(d):
    """With a hole. They all said it was the hole that made them."""
    f = abs(float(d[2]))
    if f > 0.86:
        return RUBY
    if f > 0.74:
        return GOLD
    a = math.atan2(d[1], d[0])
    if 0.42 < f < 0.66:
        return JADE if math.sin(9 * a) > 0.1 else None
    return None


def build(w):
    hand(w)
    comb(w)
    pencil(w)
    piece(w)
    things(w)
    fluff(w)
    springs(w)
    sofa(w)
    wall(w, hole=lambda d: d[1] > 0.55 and abs(d[0]) < 0.175)
    w.part = "floor"
    floor(w, Z, FLOOR, mint)
    for n, d in enumerate(W.fibonacci(60)):
        if abs(d[2]) < 0.7 and d[1] < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.52, -0.02)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1105, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hand", "watch", "sleeve", "comb", "pencil", "piece", "remote", "toy", "coin", "popcorn", "fluff", "spring", "piping", "cushion", "webbing")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 900 + X * 120 + UP * 60, UP * 60, UP, 112),
    "hand": eye(Z * 700 + UP * 430 + X * 260, UP * 800 + Z * 60, UP, 96),
    "comb": eye(X * 330 + UP * 330 + Z * 420, X * 820 + UP * 110 + Z * 150, UP, 100),
    "pencil": eye(-X * 330 + Z * 690 + UP * 160, -X * 780 - UP * 90 + Z * 220, UP, 96),
    "piece": eye(-X * 60 + UP * 560 - Z * 330, -X * 480 + UP * 320 - Z * 680, UP, 100),
    "remote": eye(X * 620 - Z * 420 + UP * 220, X * 370 - Z * 760 + UP * 30, UP, 104),
    "springs": eye(-UP * 460 + Z * 420 + X * 60, -UP * 700 - Z * 700, UP, 108),
}
PARTS = {"nucleus": "Meander", "membrane": "Plumage", "cytoplasm": ("Burr", "clumps"), "sky": "Nursery"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "GhostBells", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.2},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Grasshopper", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
    {"species": "Kitten", "element": "Mass", "count": 3},
]
HIVES = []
