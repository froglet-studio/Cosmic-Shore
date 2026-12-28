"""Underneath a pillow at half past two in the morning, on a difficult job."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, box, eye, floor, limb, loose, mosaic, on_wall, turned

KEY = "oneatatime"
SEED = 1201
NAME = "Heavier Than It Looks"
DESCRIPTION = "Underneath a pillow, at half past two in the morning. The core is the tooth. It is a front one, and it came out in an apple. There are two of them on it tonight, because of the size of the head. One has the head up on her back, and she has done this before, and she would like him to hurry. He has the coin. He cannot remember whether the coin goes down first or the tooth comes out first, and it matters, and there was a letter with it that he has stopped to read. It asks what they do with them all. It is a fair question. Nobody has ever told him. The head has just said something about a dog."
ORIGIN = {
    "maker": "somebody small, an apple, and a good deal of wobbling",
    "today": "a cell gives up what it has finished with; it does not usually get a pound for it",
    "needs": "soft hills above and below with almost no room between, and a tooth like a lighthouse",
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

FACE = W.unit(Z + UP * 0.04)


def tooth(w):
    """It has been a good one."""
    side = np.cross(UP, FACE)
    w.part = "eye"
    for e in (-1, 1):
        for a in range(2):
            for b in range(3):
                q, m = spot(FACE, e * 0.22 + 0.085 * (a - 0.5), 0.16 + 0.09 * (b - 1), 482)
                w.plate(q, m, UP, (38, 22, 40), RUBY)
        q, m = spot(FACE, e * 0.50, -0.06, 480)
        for a in range(2):
            for b in range(2):
                q, m = spot(FACE, e * 0.48 + 0.075 * (a - 0.5), -0.08 + 0.08 * (b - 0.5), 480)
                w.plate(q, m, UP, (34, 18, 36), GOLD)
    w.part = "mouth"
    for k in range(-3, 4):
        q, m = spot(FACE, 0.055 * k, -0.17 + 0.0095 * k * k, 482)
        w.plate(q, m, W.unit(np.cross(UP, m)), (24, 22, 27), RUBY)
    w.part = "crown"                                            # the biting end. It was a very big apple
    for a in range(3):
        many = (26, 22, 14)[a]
        r = (330, 265, 160)[a]
        for k in range(many):
            g = math.tau * (k + 0.5 * (a % 2)) / many
            o = X * math.cos(g) + Z * math.sin(g)
            bump = 40 * math.cos(2 * g) ** 2
            w.plate(o * r + UP * (405 + 50 * a + bump * (a < 2)), W.unit(o * (1.0 - 0.35 * a) + UP * (0.3 + 0.5 * a)), np.cross(UP, o), (74, 24, math.tau * r / many * 0.94), W.BLUE)
    w.part = "root"
    for e in (-1, 1):
        n = 6
        for j in range(n):
            c = X * e * (215 + 12 * j) - UP * (430 + 48 * j)
            r = 170 - 21 * j
            w.ring(c, W.unit(UP - X * e * 0.25), r, 46, 22, max(8, int(math.tau * r / 62)), W.BLUE if j < 5 else GOLD, fill=0.94)


def fairy(w, c, look, team, trim, size=2.1, tilt=0.0):
    """Nights, mostly."""
    p, f, u, s = loose(c, UP + W.unit(look) * tilt, look)
    b = Big(w, c, size)
    w.part = "fairy"
    limb(b, [p(0, 0), p(4, 34), p(8, 60)], 22, team, 14, lambda t: 1.2 - 0.5 * t)
    for a in range(2):
        for k in range(12):
            g = math.tau * (k + 0.5 * a) / 12
            o = f * math.cos(g) + s * math.sin(g)
            b.plate(p(0, -4 - 17 * a) + o * (28 + 9 * a) * size, W.unit(o + u * 0.6), np.cross(u, o), (17, 7, math.tau * (28 + 9 * a) / 12 * 0.92), trim if a else team)
    ball(b, p(12, 88), 22, u, GOLD, 12, 9)
    for k in range(9):
        g = math.pi * (0.1 + 0.8 * k / 8)
        b.plate(p(6 - 12 * math.sin(g), 96 + 13 * math.sin(g), 24 * math.cos(g)), W.unit(u * math.sin(g) + s * math.cos(g) - f * 0.3), f, (13, 9, 34), trim)
    for e in (-1, 1):
        b.plate(p(33, 90, 9 * e), f, u, (7, 6, 10), W.BLUE)
        limb(b, [p(0, -22, 10 * e), p(8, -52, 12 * e), p(0, -86, 13 * e)], 8, GOLD, 15)
        b.plate(p(8, -92, 13 * e), u, f, (14, 10, 30), trim)
    w.part = "wing"
    for e in (-1, 1):
        for hi in (0, 1):
            o = W.unit(s * e * (1.0 if hi else 0.9) + u * (0.62 if hi else -0.40) - f * 0.30)
            t = W.unit(np.cross(f, o))
            for j in range(5):
                h = (54 if hi else 40) * math.sin(math.pi * (j + 0.7) / 5.6)
                for x in (-1, 1):
                    b.plate(p(-24, 48) + (o * (14 + 19 * j) + t * h * 0.42 * x) * size, W.unit(np.cross(o, t)), o, (h * 0.77, 5, 17.5), JADE if team != JADE else W.BLUE)
    return p, f, u, s


def job(w):
    w.part = "coin"                                             # a pound. It used to be sixpence
    a, fa, ua, sa = fairy(w, X * 520 + Z * 560 - UP * 160, W.unit(-X * 0.75 + Z * 0.62), JADE, RUBY)
    c = a(70, 20, -170)
    w.part = "coin"
    n = W.unit(Z * 0.8 - X * 0.35 + UP * 0.1)
    t = W.unit(np.cross(UP, n))
    v = np.cross(n, t)
    for r in (30, 74, 116):
        many = max(5, int(math.tau * r / 44))
        for k in range(many):
            g = math.tau * k / many
            o = t * math.cos(g) + v * math.sin(g)
            w.plate(c + o * r, n, o, (math.tau * r / many * 0.92, 26, 40), GOLD)
    w.ring(c, n, 150, 40, 24, 24, RUBY, fill=0.94)
    for k in range(3):
        w.plate(c + n * 24 + v * 34 * (k - 1), n, v, (18, 12, 31), RUBY)
    p, f, u, s = fairy(w, -X * 540 + Z * 420 + UP * 120, W.unit(X * 0.5 + Z * 0.8), RUBY, JADE, 2.1, 0.42)
    w.part = "arm"
    for e in (-1, 1):
        limb(w, [p(10, 110, 52 * e), p(0, 200, 90 * e), p(-20, 300, 84 * e)], 18, GOLD, 32)
    w.part = "letter"
    c = -X * 330 + Z * 760 - UP * 420
    n = W.unit(Z * 0.35 + UP * 0.9 + X * 0.1)
    A = ("BBBBBBBBB", "BRRRRBBBB", "BBBBBBBBB", "BRRRRRRRB", "BBBBBBBBB", "BRRRRRBBB", "BBBBBBBBB", "BBBBBGGGB", "BBBBBBBBB")
    t = W.unit(np.cross(n, -Z)) * -1
    if t @ X > 0:
        t = -t
    v = W.unit(np.cross(t, n))
    if v @ Z > 0:
        v = -v
    for y, row in enumerate(A):
        for x, ch in enumerate(row):
            w.plate(c + t * 33 * (x - 4) * 1.0 + v * 33 * (4 - y), n, v, (31, 11, 31), TEAM[ch] if ch != "B" else JADE)


def sack(w):
    """It has been a busy night in this street."""
    w.part = "sack"
    c = X * 330 + Z * 770 - UP * 500
    turned(w, c, UP, [(0, 70), (40, 112), (100, 118), (150, 78), (176, 48), (210, 86)], lambda t, q: RUBY if not 0.66 < t < 0.86 else GOLD, course=36, pane=36, thick=14)
    w.part = "small"
    for k, (x, z, y) in enumerate(((150, 800, -560), (480, 650, -540), (210, 640, -590), (-40, 830, -560))):
        q = X * x + Z * z + UP * y
        ball(w, q, 40, UP, W.BLUE, 22, 14)
        for e in (-1, 1):
            w.rod([q + X * 20 * e - UP * 40, q + X * 27 * e - UP * 84], 19, 19, 40, W.BLUE, normal=Z, fill=0.94)
            w.plate(q + X * 13 * e + Z * 41 + UP * 8, Z, UP, (9, 8, 16), RUBY)
    w.part = "torch"                                            # he was meant to be asleep at nine
    p, f, u, s = loose(-X * 640 - Z * 420 - UP * 440, UP, W.unit(X * 0.75 + Z * 0.15 + UP * 0.35))
    limb(w, [p(-190, 0), p(20, 0)], 42, JADE, 42)
    limb(w, [p(24, 0), p(110, 0)], 62, GOLD, 40, lambda t: 0.75 + 0.45 * t)
    for k in range(9):
        g = math.tau * k / 9
        o = u * math.cos(g) + s * math.sin(g)
        w.rod([p(140 + 70 * j, 0) + o * (60 + 24 * j) for j in range(5)], 12, 9, 62, GOLD, normal=o, fill=0.8)
    w.part = "comic"
    p, f, u, s = loose(X * 560 - Z * 560 - UP * 470, UP, W.unit(-X * 0.4 - Z))
    for e in (-1, 1):
        for i in range(4):
            for j in range(5):
                w.plate(p(0, 34 + 12 * abs(i - 1.5), 0) + s * e * (34 + 58 * i) + f * 60 * (j - 2), W.unit(u + s * e * 0.12 * (1.5 - i)), f, (54, 13, 57), (GOLD, JADE, RUBY)[(i // 2 + j // 2 * 2 + (e > 0)) % 3])
    w.part = "bear"                                             # squashed, and not complaining
    p, f, u, s = loose(-X * 60 - Z * 800 - UP * 330, UP * 0.8 + X * 0.5, -Z)
    ball(w, p(0, 0), 104, u, GOLD, 40, 16)
    ball(w, p(20, 150), 78, u, GOLD, 34, 16)
    ball(w, p(86, 136), 32, f, W.BLUE, 20, 12)
    w.plate(p(121, 146), f, s, (18, 10, 26), RUBY)
    for e in (-1, 1):
        ball(w, p(10, 226, 62 * e), 30, f, RUBY, 20, 12)
        w.plate(p(92, 178, 34 * e), f, u, (18, 14, 20), RUBY)
        limb(w, [p(30, 60, 84 * e), p(80, 40, 170 * e)], 30, GOLD, 30)
        limb(w, [p(40, -70, 60 * e), p(150, -100, 80 * e)], 36, GOLD, 32)


def bed(w):
    """Goose. You can tell."""
    def lay(sign, colour, name):
        w.part = name
        for a in range(17):
            for b in range(19):
                x, z = 118 * (b - 9 + 0.5 * (a % 2)), 122 * (a - 8)
                r = math.hypot(x, z)
                dent = 1 if sign > 0 else 0.6
                y = 700 + 90 * math.sin(x * 0.0052 + 1) * math.cos(z * 0.0060) - 250 * (r / 1000) ** 2 * dent
                q = X * x + Z * z + UP * y * sign
                if r > 1010 or np.linalg.norm(q) > 1120:
                    continue
                gx = 90 * 0.0052 * math.cos(x * 0.0052 + 1) * math.cos(z * 0.0060) - 250 * dent * 2 * x / 1e6
                gz = -90 * 0.0060 * math.sin(x * 0.0052 + 1) * math.sin(z * 0.0060) - 250 * dent * 2 * z / 1e6
                n = W.unit(UP * sign - X * gx - Z * gz)
                stripe = abs((b + (a % 2) * 0.5) % 5 - 2) < 0.6
                w.plate(q, n, X - n * float(X @ n), (114, 24, 110), colour if stripe else W.BLUE)
    lay(1, RUBY, "pillow")
    lay(-1, JADE, "sheet")
    w.part = "frill"
    for k in range(60):
        g = math.tau * k / 60
        o = X * math.cos(g) + Z * math.sin(g)
        w.plate(o * 1010 + UP * (430 + 26 * math.sin(6 * g * 2.5)), W.unit(o + UP * 0.6 * math.sin(k * 1.6)), UP, (96, 16, 100), GOLD if k % 2 else RUBY)


def head(w):
    """Something about a dog."""
    w.part = "hair"
    for k in range(17):
        lo = -math.pi / 2 + 0.135 * (k - 8)
        o = X * math.cos(lo) + Z * math.sin(lo)
        pts = [o * (1050 - 60 * t + 24 * math.sin(5 * t + k)) + UP * (420 - 640 * t) + np.cross(UP, o) * 46 * math.sin(3.2 * t + 0.9 * k) for t in np.linspace(0, 1, 12)]
        w.rod(pts, 46, 26, 62, GOLD if k % 3 else RUBY, normal=o, fill=0.94)
    w.part = "crumb"
    for k in range(26):
        g = math.tau * k * 0.5698
        r = 520 + 400 * ((k * 0.7549) % 1)
        w.plate(X * r * math.cos(g) + Z * r * math.sin(g) - UP * (520 - 90 * ((k * 0.31) % 1)), W.unit(UP + X * math.sin(k)), Z, (28, 22, 25), GOLD)


def build(w):
    tooth(w)
    job(w)
    head(w)
    sack(w)
    bed(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.75:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.16, -0.16)[k % 2], math.pi + 0.3 + (math.pi - 0.6) * (k + 0.25) / 18)
        w.sow(d * 900, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye", "mouth", "coin", "fairy", "arm", "wing", "letter", "crown", "root", "sack", "small", "torch", "comic", "bear", "hair", "crumb", "pillow", "sheet", "frill")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 960 + X * 60 + UP * 60, UP * -10, UP, 112),
    "tooth": eye(FACE * 960 - X * 90, UP * 0, UP, 88),
    "coin": eye(-X * 120 + Z * 900 + UP * 60, X * 520 + Z * 560 - UP * 130, UP, 92),
    "lift": eye(X * 60 + Z * 860 + UP * 60, -X * 590 + Z * 330 + UP * 240, UP, 96),
    "sack": eye(-Z * 0 + X * 60 + Z * 900 - UP * 130, X * 330 + Z * 700 - UP * 460, UP, 100),
    "bear": eye(X * 330 - Z * 900 + UP * 60, -X * 260 - Z * 660 - UP * 340, UP, 104),
    "letter": eye(-X * 170 + Z * 890 - UP * 60, -X * 330 + Z * 700 - UP * 420, UP, 92),
    "back": eye(-Z * 960 + X * 200 + UP * 130, UP * -60, UP, 110),
}
PARTS = {"nucleus": "Signposts", "membrane": "Twentymattresses", "cytoplasm": ("Burr", "even"), "sky": "Bedroom"}
FLORA = [
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Lupin", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Bear", "element": "Mass", "count": 4},
    {"species": "Porcupine", "element": "Time", "count": 2},
    {"species": "Salamander", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
    {"species": "Ladybird", "element": "Mass", "count": 2},
]
HIVES = []
