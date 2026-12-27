"""A village on a very wide river in South America, in the summer of 1800."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "onlytheparrot"
SEED = 5262
NAME = "The Last Person Who Could Speak It Was a Parrot"
DESCRIPTION = "A man was going up the river writing down everything. He wrote down the plants, and the height of things, and an eel, and how much the eel hurt. And he came to a village where there was a very old parrot, and he asked what it was saying. They said that nobody knew. They said that it belonged to the people over by the waterfall, and they had all gone, every one of them, and it was speaking what they spoke. So he sat down in front of it. He was there for some time. He wrote down forty words the way that they sounded. Nobody can tell you what one of them means. It might be a story. It might be the name of somebody who used to come in at that time of day. It might just be get down from there. The core is the parrot. It says it all in the evening, in order, with the voices, and then it stops, and puts its head on one side, and waits. It leaves the right amount of time for somebody to say something back."
ORIGIN = {
    "maker": "a village that nobody else ever wrote down",
    "today": "if it stops talking then it is your turn",
    "needs": "a parrot with a red head and a gold face and a big hooked beak, its words coming out of the beak in a long spiral that goes right round everything, and every word is made of shapes that you cannot read, round huts with pointed roofs and nobody in them, hammocks with nobody in them, a fire that is out, a canoe on the bank, people sitting in a ring who are only pale outlines, one man in a hat and a long coat who is really there and is writing it all down in a book, a waterfall behind, and tall trees with roots like walls",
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


def skin(w, team, bump=lambda d: 0.0, count=2600, size=(76, 15, 84), hole=lambda d: d @ Z > 0.80, rough=0.10, seed=1, base=1140):
    """The rock itself, in rough plates."""
    r = np.random.default_rng(seed)
    for d in W.fibonacci(count):
        if not hole(d):
            n = W.unit(d + r.normal(0, rough, 3))
            w.plate(d * (base - bump(d)), n, line(n, 5 * d[0] + 3 * d[1]), size, team(d))


def person(w, foot, up, fwd, coat, legs=W.BLUE, k=1.0, arms=((0.7, -0.5), (0.7, -0.5))):
    """Somebody about ninety tall. arms = (forward, up) of each hand from the shoulder."""
    p, f, u, s = loose(foot, up, fwd)
    for e in (-1, 1):
        limb(w, [p(0, 0, 9 * e * k), p(2 * k, 34 * k, 8 * e * k)], 7 * k, legs, 18 * k)
    limb(w, [p(0, 34 * k, 0), p(0, 68 * k, 0)], 14 * k, coat, 18 * k, lambda t: 1.1 - 0.2 * t)
    ball(w, p(2 * k, 84 * k, 0), 11 * k, up, GOLD if coat != GOLD else RUBY, 13 * k, 6 * k)
    for e, (a, b) in zip((-1, 1), arms):
        limb(w, [p(0, 62 * k, 14 * e * k), p(16 * a * k, (62 + 16 * b) * k, 18 * e * k), p(36 * a * k, (62 + 34 * b) * k, 13 * e * k)], 5 * k, coat, 15 * k)

def courses(w, team, lo=-math.pi / 2, hi=math.pi / 2, base=1126, tall=82, wide=86, thick=16, hole=lambda d: False, bump=lambda d: 0.0):
    """Rock in level courses."""
    rows = max(2, int((hi - lo) * base / tall))
    for i in range(rows):
        la = lo + (hi - lo) * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * base / wide))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z < 0.80 and not hole(d):
                w.plate(d * (base - bump(d)), d, np.cross(UP, d), (tall * 0.93, thick, wide * 0.93), team(d, i, k))


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def round_eye(w, x, y, rings, lift=505):
    """Rings laid on the core's face, from the outside in: (radius, width, team)."""
    p, n = spot(FACE, x, y, lift)
    for R, b, t in rings:
        w.ring(p, n, R, 24, b, max(6, int(math.tau * R / 30)), t)


def coat(w, colour, count=1150, r=496, size=(37, 14, 50), along=lambda d: np.cross(UP, d) + 1e-3 * X):
    """The core's own skin: colour(x, y, d) gives a team or None, x and y in radians on its face."""
    side = np.cross(UP, FACE)
    for d in W.fibonacci(count):
        y = math.asin(max(-1.0, min(1.0, d @ UP)))
        x = math.atan2(d @ side, d @ FACE)
        t = colour(x, y, d)
        if t is not None:
            g = along(d)
            w.plate(d * r, d, W.unit(g - d * (g @ d)), size, t)

def man(w, c, fwd, coat_, k=1.0, face=W.BLUE, hands=((0.9, 0.2), (0.9, 0.2)), legs=W.BLUE, bare=False):
    """Three hundred tall, and stout."""
    p, f, u, s = loose(c, UP, fwd)
    for e in (-1, 1):
        w.rod([p(0, 6 * k, 30 * e * k), p(0, 116 * k, 26 * e * k)], 48 * k, 48 * k, 40 * k, legs, normal=f); w.plate(p(18 * k, 9 * k, 32 * e * k), u, f, (44 * k, 18 * k, 78 * k), RUBY if not bare else legs)
    for j in range(4):
        for e in (-1, 1):
            w.plate(p(24 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_); w.plate(p(-22 * k, (138 + 32 * j) * k, 27 * e * k), f, u, (50 * k, 40 * k, 29 * k), coat_)
    ball(w, p(4 * k, 296 * k), 42 * k, u, face, 22 * k, 12 * k)
    for e in (-1, 1):
        w.plate(p(46 * k, 304 * k, 15 * e * k), f, u, (11 * k, 9 * k, 14 * k), GOLD if face == RUBY else RUBY)
    w.plate(p(50 * k, 290 * k), f, u, (13 * k, 14 * k, 14 * k), coat_)
    for e, (a, b) in zip((-1, 1), hands):
        w.rod([p(0, 240 * k, 66 * e * k), p(52 * a * k, (240 + 52 * b) * k, 74 * e * k), p(120 * a * k, (240 + 120 * b) * k, 46 * e * k)], 30 * k, 30 * k, 34 * k, coat_, normal=u + 0.3 * f)
    return p, f, u, s



def pan(w, c, n, a, la, lb, team, s=74, thick=16):
    """A flat side of something, in panels: la along a, lb across."""
    n = W.unit(n); a = W.unit(a); b = np.cross(n, a); i = max(1, round(la / s)); j = max(1, round(lb / s))
    for x in range(i):
        for y in range(j):
            w.plate(np.asarray(c, float) + a * la * ((x + 0.5) / i - 0.5) + b * lb * ((y + 0.5) / j - 0.5), n, a, (lb / j * 0.93, thick, la / i * 0.93), team(x, y) if callable(team) else team)



FL = -560.0


def parrot(w):
    w.part = "parrot"
    def skin(x, y, d):
        f = d[2]
        if f > 0.15 and y < 0.46 and abs(x) > 0.12 and abs(x) < 0.80 and y > -0.55:
            return GOLD
        if y < -0.60:
            return JADE
        return RUBY
    coat(w, skin, 1150, 492, size=(50, 17, 66), along=lambda d: W.unit(np.array([0.0, -1.0, -0.6]) - d * float(d @ np.array([0.0, -1.0, -0.6]))))
    w.part = "beak"
    for k in range(13):
        t = k / 12; c = np.array([0.0, 150 - 40 * t - 330 * t ** 2.1, 470 + 205 * math.sin(t * 2.0) ]); r = 94 * (1 - t) ** 0.6 + 12; d = W.unit(np.array([0.0, -(40 + 690 * t ** 1.1) - 1, 410 * math.cos(t * 2.0)])); o = W.unit(np.cross(X, d)); m = max(5, int(r / 9))
        o = o if o[2] > -0.2 else -o
        for q in range(m):
            g = -1.75 + 3.5 * (q + 0.5) / m; n = o * math.cos(g) + X * math.sin(g); w.plate(c + n * r, n, d, (3.5 * r / m * 0.96, 18, 40 + 14 * t), W.BLUE if k < 10 else JADE)
    for k in range(6):
        t = k / 5; c = np.array([0.0, -190 - 46 * t, 470 + 90 * math.sin(t * 2.2)]); r = 78 - 30 * t
        for q in range(7):
            g = -1.5 + 3.0 * q / 6; n = W.unit(X * math.sin(g) + Z * math.cos(g) - UP * 0.4); w.plate(c + n * r, n, UP, (r * 0.45, 15, 42), JADE)
    for e in (-1, 1):
        w.plate(np.array([46.0 * e, 178, 566]), W.unit(np.array([0.3 * e, 0.5, 1])), X, (15, 13, 27), JADE)
    w.part = "eye that is waiting"
    for e in (-1, 1):
        d = W.unit(np.array([0.47 * e, 0.36, 0.80])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s)
        for r, T, n in ((92, W.BLUE, 17), (66, JADE, 13), (42, W.BLUE, 9)):
            w.ring(d * (516 + (92 - r) * 0.16), d, r, 24, 23, n, T)
        w.plate(d * 530, d, u, (44, 22, 44), RUBY); w.plate(d * 545 + u * 12 + s * 9, d, u, (13, 9, 13), W.BLUE)
        for q in range(4):
            p = W.unit(d - u * (0.24 + 0.075 * q) + s * 0.0); w.plate(p * 514, p, s, (13, 15, 150 - 12 * q), RUBY)


def words(w):
    """a spiral of made up letters that starts at the beak"""
    r = np.random.default_rng(1800); n = 118; T = (GOLD, JADE, GOLD, W.BLUE)
    w.part = "words that nobody can read"
    for i in range(n):
        t = i / (n - 1); a = 1.25 - 11.4 * t ** 0.80; R = 680 + 330 * t; y = -40 + 90 * math.sin(6 * t) + 600 * t
        if i % 7 == 6 or R * R + y * y > 1110 ** 2:
            continue
        c = on_(a, y, R); o = on_(a, 0, 1); s = on_(a + 1.5708, 0, 1); h = 34 + 26 * t; te = T[(i // 7) % 4]; k = int(r.integers(6))
        P = lambda p, q: c + s * p * h + UP * q * h
        B = lambda p, q, x, y2, L, wd=0.30: w.plate(P(p, q), o, W.unit(s * x + UP * y2), (h * wd, 12, h * L), te)
        if k == 0:
            B(0, 0, 0, 1, 1.9); B(0.42, 0.7, 1, 0.3, 0.7); B(0.42, -0.2, 1, 0.3, 0.7)
        elif k == 1:
            w.ring(c + UP * h * 0.2, o, h * 0.52, h * 0.28, 12, 9, te); B(0, -0.85, 1, 0, 1.2)
        elif k == 2:
            B(-0.35, 0, 0.4, 1, 1.8); B(0.35, 0, -0.4, 1, 1.8); w.plate(P(0, -0.8), o, UP, (h * 0.3, 12, h * 0.3), te)
        elif k == 3:
            B(-0.45, 0, 0, 1, 1.7); B(0.45, 0, 0, 1, 1.7); B(0, 0.95, 1, 0, 1.2)
        elif k == 4:
            for q in range(3):
                B(0, 0.75 - 0.75 * q, 1, 0.35 * (-1) ** q, 1.1)
        else:
            B(0, 0.7, 1, 0, 1.2); B(0, -0.15, 0, 1, 1.3); w.plate(P(0.5, -0.5), o, W.unit(UP + s), (h * 0.34, 12, h * 0.34), te)


def hut(w, a, R, k, team):
    c = on_(a, FL, R); w.part = "hut with nobody in it"
    for q in range(12):
        g = math.tau * q / 12; o = on_(g, 0, 1)
        if float(o @ -on_(a, 0, 1)) > 0.88:
            continue
        w.plate(c + o * 92 * k + UP * 44 * k, o, UP, (45 * k, 12, 88 * k), W.BLUE if q % 2 else GOLD)
    for j in range(5):
        r = (122 - 25 * j) * k; m = max(5, 13 - 2 * j)
        for q in range(m):
            g = math.tau * (q + 0.5 * (j % 2)) / m; o = on_(g, 0, 1); w.plate(c + o * r + UP * (104 + 42 * j) * k, W.unit(o + UP * 0.62), W.unit(UP - o * 0.62), (math.tau * r / m * 0.96, 13, 52 * k), team)


def village(w):
    for i, (a, k) in enumerate(((0.42, 1.2), (0.02, 1.05), (-0.5, 1.1), (math.pi - 0.42, 1.2), (math.pi - 0.02, 1.05), (math.pi + 0.5, 1.1), (-1.25, 1.0), (-1.9, 1.0))):
        hut(w, a, 780, k, (JADE, RUBY, GOLD)[i % 3])
    w.part = "hammock with nobody in it"
    for e in (-1, 1):
        A = np.array([420.0 * e, FL, 700.0]); B = np.array([640.0 * e, FL, 500.0])
        if e > 0:
            A, B = np.array([500.0, FL, 640.0]), np.array([330.0, FL, 800.0])
        for p in (A, B):
            w.rod([p, p + UP * 172], 18, 18, 50, W.BLUE, normal=Z)
        v = W.unit(B - A); L = float(np.linalg.norm(B - A)); m = 9
        for q in range(m):
            f = (q + 0.5) / m; sag = 92 * 4 * f * (1 - f); c = A + v * L * f + UP * (152 - sag); b = 14 + 60 * math.sin(math.pi * f); w.plate(c, W.unit(UP + v * 1.6 * (2 * f - 1) * -1 * 0.5), v, (b, 11, L / m * 1.05), RUBY if q % 2 else GOLD)
    w.part = "people who are not there"
    for i in range(9):
        a = 1.5708 + (i - 4) * 0.33
        if abs(i - 4) < 1:
            continue
        c = on_(a, FL + 6, 0) + on_(a, 0, 640) * np.array([1.0, 1.0, 1.0]); f = -on_(a, 0, 1); s = np.cross(UP, f)
        w.ring(c + UP * 114, f, 25, 13, 8, 11, W.BLUE)
        for e in (-1, 1):
            w.rod([c + UP * 88 + s * 15 * e, c + UP * 78 + s * 37 * e, c + UP * 12 + s * 40 * e], 8, 8, 30, W.BLUE, normal=f); w.rod([c + UP * 12 + s * 40 * e, c + UP * 14 + f * 44 - s * 10 * e], 8, 8, 30, W.BLUE, normal=UP)
    w.part = "fire that is out"; c = np.array([0.0, FL + 4, 700.0])
    for q in range(6):
        g = q * 1.0472; w.rod([c + on_(g, 4, 56), c + on_(g, 26, 8)], 13, 13, 30, RUBY if q % 2 else W.BLUE, normal=UP)
    for q in range(9):
        w.plate(c + on_(q * 0.698, 6, 76), UP, on_(q * 0.698, 0, 1), (30, 18, 26), W.BLUE)


def riverbank(w):
    w.part = "man who is writing it down"; c = np.array([-150.0, FL + 6, 800.0]); f = W.unit(-c * np.array([1.0, 0, 1.0])); s = np.cross(UP, f)
    man(w, c, f, JADE, 0.92, GOLD, ((0.7, 0.05), (0.7, 0.05)), RUBY); w.plate(c + UP * 196, UP, s, (104, 11, 104), RUBY); w.ring(c + UP * 214, UP, 30, 26, 11, 9, RUBY); w.part = "book"
    for e in (-1, 1):
        w.plate(c + f * 78 + UP * 112 + s * 24 * e, W.unit(UP - f * 0.5 + s * 0.2 * e), s, (62, 10, 44), W.BLUE)
    w.part = "canoe"; c = np.array([170.0, FL + 22, 850.0]); f = W.unit(np.array([0.9, 0.0, -0.35])); s = np.cross(UP, f)
    for k in range(-4, 5):
        b = 40 * math.sqrt(max(0.04, 1 - (k / 4.6) ** 2)); u = 2.2 * k * k; w.plate(c + f * 36 * k + UP * u, UP, f, (2 * b, 11, 34), RUBY)
        for e in (-1, 1):
            w.plate(c + f * 36 * k + s * (b + 4) * e + UP * (u + 21), W.unit(s * e - UP * 0.25), f, (40, 10, 35), GOLD if k % 2 else RUBY)
    w.part = "ground"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 104.0 * i + 52 * (j % 2), 104.0 * j
            if x * x + z * z < 900 ** 2:
                w.plate(np.array([x, FL - 10 + 7 * math.sin(i + 1.7 * j), z]), W.unit(np.array([0.06 * math.cos(i), 1, 0.06 * math.sin(j)])), Z, (98, 18, 98), W.BLUE)
    w.part = "tree with roots like walls"
    for i, a in enumerate((0.72, 0.22, -0.24, -0.80, math.pi - 0.72, math.pi - 0.22, math.pi + 0.24, math.pi + 0.80)):
        c = on_(a, FL, 945)
        for j in range(9):
            y = 45 + 92 * j
            if 945 ** 2 + (FL + y + 46) ** 2 < 1130 ** 2:
                w.ring(c + UP * y, UP, 40 - 1.4 * j, 90, 14, 8, W.BLUE if j % 3 else JADE)
        for q in range(5):
            g = a + math.pi + (q - 2) * 0.62; o = on_(g, 0, 1); w.plate(c + o * 76 + UP * 62, np.cross(o, UP), W.unit(UP - o * 0.55), (52, 12, 136), JADE)
    w.part = "waterfall"
    for i in range(13):
        x = -330 + 55 * i; z = -900.0
        for j in range(12):
            y = 440 - 82 * j + 9 * math.sin(i * 2.1)
            if x * x + z * z + y * y < 1120 ** 2:
                w.plate(np.array([x, y, z + 14 * math.sin(i * 1.3)]), W.unit(Z + X * 0.25 * math.sin(i * 1.3)), UP, (50, 14, 78), JADE if (i * 7 + j * 3) % 5 == 0 else W.BLUE)


def build(w):
    parrot(w)
    words(w)
    riverbank(w)
    village(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "parrot", "beak", "eye that is waiting", "words that nobody can read", "hut with nobody in it", "hammock with nobody in it", "people who are not there", "fire that is out", "man who is writing it down", "book", "canoe", "ground", "tree with roots like walls", "waterfall")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Paddlesteamer", "membrane": "Birdcages", "cytoplasm": ("Tropics", "streams"), "sky": "Steeples"}
FLORA = [
    {"species": "Cocoa", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "JadeVine", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.51},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "StiltPalm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.43},
]
FAUNA = [
    {"species": "Macaw", "element": "Mass", "count": 4},
    {"species": "Toucan", "element": "Time", "count": 4},
    {"species": "Hummingbird", "element": "Charge", "count": 4},
    {"species": "Monitor", "element": "Space", "count": 4},
]
HIVES = []
