"""The mud floor of a cave, ten thousand years ago, on a wet afternoon."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "bestpuddle"
SEED = 5032
NAME = "It Was the Best Puddle"
DESCRIPTION = "A giant sloth went through here. It was as big as a bus and it was in no hurry. It left forty holes in the mud, and each of them was as long as a bath, and then it rained. Well. There were five children. You can see what happened, because the mud went hard and it is all still here. They came in at a walk. Here is where the first one saw it. Here is where they all began to run. After that you can not really tell whose feet are whose. There is one place where somebody very small has jumped in the same puddle eleven times. There are some big footprints, too, a mother's, and they come as far as the edge, and they stop, and they turn round, and then they come back, and then she has jumped in as well. People came with brushes and little flags, ten thousand years after. They were very quiet about it. One of them had to go outside for a minute. The core is the smallest one. She had the best puddle. She would like to go again."
ORIGIN = {
    "maker": "one giant sloth, in no hurry",
    "today": "if there is a puddle then you know what to do",
    "needs": "a wide floor of mud with a line of huge deep footprints going all across it, every one full of water with rings on it, hundreds of little footprints with toes running to them from every side and going round and round, crowns of splashes standing up, four children in the air with their knees up, a mother on the edge, a giant sloth going off at the back, a rock roof with drips, and in the middle the smallest child with two bunches and a tooth out and mud up to the eyes",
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


def smallest(w):
    """She would like to go again."""
    w.part = "face"
    def skin_(x, y, d):
        if d @ FACE > 0:
            for e in (-1, 1):
                if math.hypot(x - 0.36 * e, y - 0.14) < 0.17:
                    return None
            if abs(x) < 0.50 and -0.50 < y + 0.0 and y < -0.20 - 0.0 + 0.35 * x * x and y > -0.52 + 0.9 * x * x:
                return None
        hair = 0.50 + 0.10 * math.cos(9 * math.atan2(d @ X, d[2]))
        if d[1] > hair or d[2] < 0.05 and d[1] > -0.35:
            return RUBY
        if math.sin(7 * d[0] + 1) * math.sin(6 * d[1] + 4 * d[2] + 2) > 0.50 and d[1] < 0.1:
            return GOLD                                              # mud
        return W.BLUE
    coat(w, skin_, 1300, 490)
    w.part = "bunches"
    for e in (-1, 1):
        b = X * 420 * e + UP * 330
        w.ring(b, W.unit(X * e + UP * 0.6), 44, 26, 26, 11, JADE)
        for g in range(7):
            z = 1.5 * math.sin(2.1 * g)
            f = W.unit(X * e * (0.5 + 0.12 * g) + UP * (1.0 - 0.27 * g) + Z * 0.35 * z)
            w.rod([b + f * 26, b + f * 120 + UP * 24, b + f * 210 - UP * 20], 38, 24, 48, RUBY, normal=Z, taper=lambda t: 1.3 - 0.8 * t)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.36 * e, 0.14, [(80, 18, GOLD), (55, 20, W.BLUE), (30, 20, JADE)], 508)
        P = [spot(FACE, (0.20 + 0.34 * t) * e, 0.38 + 0.08 * math.sin(math.pi * t), 516)[0] for t in np.linspace(0, 1, 6)]
        w.rod(P, 24, 22, 34, RUBY, normal=FACE)
    w.part = "nose"
    p, n = spot(FACE, 0, 0.0, 520)
    ball(w, p, 40, UP, GOLD, 22, 12)
    w.part = "mouth"
    lip = [spot(FACE, x, -0.20 + 0.35 * x * x, 508)[0] for x in np.linspace(-0.52, 0.52, 14)]
    low = [spot(FACE, x, -0.52 + 0.9 * x * x, 508)[0] for x in np.linspace(-0.52, 0.52, 14)]
    w.rod(lip, 24, 26, 40, RUBY, normal=FACE)
    w.rod(low, 24, 26, 40, RUBY, normal=FACE)
    for q in range(7):
        if q == 4:
            continue                                                 # one is out
        x = -0.33 + 0.11 * q
        p, n = spot(FACE, x, -0.268 + 0.35 * x * x, 498)
        w.plate(p, n, UP, (43, 16, 46), W.BLUE)
    for q in range(5):
        p, n = spot(FACE, -0.20 + 0.10 * q, -0.42 + 0.5 * (0.1 * q - 0.2) ** 2, 484)
        w.plate(p, n, UP, (46, 15, 36), JADE)


def ground(x, z):
    return -500 + 26 * math.sin(0.006 * x + 1) * math.sin(0.005 * z)


TRACK = [(-0.95 + 0.27 * i) for i in range(8)]


def holes():
    """Where the sloth put its feet: across the front, round one side and off at the back."""
    out = []
    for i in range(9):
        t = i / 8
        a = math.pi / 2 + 1.15 - 5.0 * t
        r = 745 + (115 if i % 2 else -75)
        out.append((r * math.cos(a), r * math.sin(a), a - math.pi / 2, i))
    return out


def prints(w):
    H = holes()
    def wet(x, z, g=0):
        for hx, hz, f, i in H:
            d = np.array([x - hx, z - hz])
            u = np.array([math.cos(f), math.sin(f)])
            l, s = d @ u, d @ np.array([-u[1], u[0]])
            if (l / (172 + g)) ** 2 + (s / (104 + g)) ** 2 < 1:
                return True
        return False
    w.part = "mud"
    s = 74
    for i in range(-15, 16):
        for j in range(-15, 16):
            x, z = (i + 0.5 * (j % 2)) * s, j * s * 0.9
            y = ground(x, z)
            R = math.sqrt(x * x + z * z + y * y)
            if R > 1106 or math.hypot(x, z) < 60 or wet(x, z, 14):
                continue
            w.plate(np.array([x, y - 14, z]), UP + 0.06 * X * math.sin(i * 3 + j), X + 0.05 * Z * math.sin(5 * i), (s * 0.84, 18, s * 0.92), GOLD if (i * 7 + j * 5) % 9 == 0 else W.BLUE)
    w.part = "sloth print"
    for hx, hz, f, i in H:
        u, v = np.array([math.cos(f), 0, math.sin(f)]), np.array([-math.sin(f), 0, math.cos(f)])
        c = np.array([hx, ground(hx, hz), hz])
        for q in range(26):
            g = math.tau * q / 26
            d = u * 172 * math.cos(g) + v * 104 * math.sin(g) * (1 + 0.16 * math.cos(g))
            w.plate(c + d + UP * 12, W.unit(d), UP, (36, 20, 52), RUBY)
        for e in range(3):                                           # claws
            b = c + u * 180 + v * 56 * (e - 1)
            w.rod([b + UP * 6, b + u * 56 + UP * 12, b + u * 104 + UP * 2], 28, 20, 36, RUBY, normal=UP, taper=lambda t: 1.2 - 0.8 * t)
        for R in (0.22, 0.50, 0.78):                                 # and then it rained
            m = int(3 + 26 * R)
            for q in range(m):
                g = math.tau * q / m
                d = u * 150 * R * math.cos(g) + v * 88 * R * math.sin(g)
                w.plate(c + d - UP * 14, UP, W.unit(np.cross(UP, d)), (30 if R < 0.7 else 36, 12, math.tau * 120 * R / m * 0.9), JADE)
    w.part = "small print"
    def foot(x, z, f, k, e, t):
        if wet(x, z, 4) or math.hypot(x, z) > 1000 or math.hypot(x, z) < 90:
            return
        u, v = np.array([math.cos(f), 0, math.sin(f)]), np.array([-math.sin(f), 0, math.cos(f)])
        c = np.array([x, ground(x, z) + 7, z])
        w.plate(c - u * 14 * k, UP, u, (21 * k, 13, 24 * k), t)
        w.plate(c + u * 12 * k + v * 2 * e * k, UP, u, (29 * k, 13, 24 * k), t)
        for q in range(3):
            w.plate(c + u * (32 - 4 * q) * k + v * (9 * (1 - q)) * e * k, UP, u, (8 * k, 13, 10 * k), t)
    for hx, hz, f, i in H:
        c = np.array([hx, hz])
        for j in range(3):                                           # here they all began to run
            g = 2.1 * j + i
            for q in range(5):
                r = 190 + 62 * q
                h = g + 0.13 * q
                x, z = c + r * np.array([math.cos(h), math.sin(h)])
                e = 1 if q % 2 else -1
                foot(x - 18 * e * math.sin(h), z + 18 * e * math.cos(h), h + math.pi, 1.45, e, (GOLD, JADE, RUBY)[(i + j) % 3])
        for q in range(9):                                           # and round, and round
            h = math.tau * q / 9
            x, z = c + np.array([math.cos(h) * 196, math.sin(h) * 176])
            foot(x, z, h + math.pi / 2, 1.3, 1 if q % 2 else -1, GOLD)


def splash(w, c, k, i):
    n = 11
    for q in range(n):
        a = math.tau * q / n
        o = on_(a, 0, 1)
        h = (120 + 50 * math.sin(2.3 * q + i)) * k
        w.rod([c + o * 52 * k, c + o * 66 * k + UP * h * 0.5, c + o * 96 * k + UP * h], 30 * k, 12, 38, JADE, normal=o, taper=lambda t: 1.2 - 0.8 * t)
        w.plate(c + o * 116 * k + UP * (h + 26), o, UP, (17, 13, 22), JADE if q % 2 else W.BLUE)


def rock(w):
    """The roof, in long level shelves, and none of them quite level."""
    w.part = "rock"
    rows = 17
    for q in range(rows):
        la = -0.30 + 1.62 * (q + 0.5) / rows
        n = max(8, int(math.tau * math.cos(la) * 1120 / 118))
        for k in range(n):
            a = math.tau * (k + 0.5 * (q % 2)) / n
            if math.sin(a) > 0.80 and la < 0.62:
                continue
            u = la + 0.035 * math.sin(3 * a + 0.7 * q)
            d = at(u, a)
            R = 1074 + 34 * math.sin(2.1 * k + 3.3 * q)
            v = W.unit(np.cross(UP, d) + 1e-3 * X)
            w.plate(d * R, W.unit(d + 0.22 * math.sin(1.7 * k) * v), v, (74, 34, 108), RUBY if q % 5 == 2 and k % 2 else JADE if (k * 5 + q) % 13 == 0 else W.BLUE)


def children(w):
    H = holes()
    w.part = "splash"
    for i in (0, 1, 3, 5, 6, 7):
        hx, hz, f, _ = H[i]
        splash(w, np.array([hx, ground(hx, hz) - 4, hz]), 1.0, i)
    w.part = "child"
    for i, t, l, up in ((0, RUBY, GOLD, 150), (1, GOLD, RUBY, 210), (3, RUBY, JADE, 170), (6, GOLD, JADE, 220), (7, RUBY, GOLD, 140)):
        hx, hz, f, _ = H[i]
        c = np.array([hx, ground(hx, hz) + up, hz])
        person(w, c, UP + 0.15 * X * math.sin(i), W.unit(np.array([-hx, 0, 700 - hz])), t, legs=l, k=2.1, arms=((0.3, 1.1), (0.2, 1.2)))
    w.part = "mother"
    c = np.array([-640.0, -490.0, -600.0])
    person(w, c, UP, W.unit(np.array([0.3, 0, 1])), JADE, legs=RUBY, k=3.0, arms=((0.5, 0.7), (0.5, 0.7)))
    w.part = "sloth"                                                 # in no hurry
    c = np.array([690.0, -250.0, -640.0])
    ball(w, c, 190, UP, RUBY, 44, 10, tall=1.15)
    ball(w, c + np.array([-120.0, 250.0, 60.0]), 84, UP, RUBY, 34, 17)
    for e in (-1, 1):
        w.rod([c + X * 130 * e + UP * 90, c + X * 210 * e - UP * 10 + Z * 70, c + X * 180 * e - UP * 130 + Z * 90], 62, 48, 52, RUBY, normal=Z)
        w.plate(c + X * 100 * e - UP * 214 + Z * 30, UP, Z, (100, 40, 150), GOLD)
    w.part = "drip"
    for i in range(34):
        a = 2.399 * i
        r = 330 + 600 * math.sqrt((i + 0.5) / 34)
        y = math.sqrt(max(1, 1020 ** 2 - r * r))
        L = 90 + 120 * abs(math.sin(1.9 * i))
        w.rod([on_(a, y, r), on_(a, y - L * 0.6, r), on_(a, y - L, r)], 62, 58, 52, W.BLUE if i % 3 else RUBY, normal=on_(a, 0, 1), taper=lambda t: 1.3 - 1.0 * t)
        for q in range(2):
            w.plate(on_(a, y - L - 60 - 90 * q, r), on_(a, 0, 1), UP, (15, 13, 27), JADE)


def build(w):
    smallest(w)
    prints(w)
    rock(w)
    children(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face", "bunches", "eye", "nose", "mouth", "mud", "sloth print", "small print", "splash", "child", "mother", "sloth", "drip", "rock")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Hippopool", "membrane": "Welldeep", "cytoplasm": ("Splashing", "rings"), "sky": "Croakers"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Hedgehog", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Lacewing", "element": "Charge", "count": 4},
    {"species": "Swallow", "element": "Space", "count": 4},
]
HIVES = []
