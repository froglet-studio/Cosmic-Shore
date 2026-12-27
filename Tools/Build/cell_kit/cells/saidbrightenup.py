"""The inside of a small tent, on the third day of rain."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "saidbrightenup"
SEED = 5118
NAME = "She Is the Only One Having a Good Holiday"
DESCRIPTION = "It is for four people. There are five of them, because of the dog. Do not touch the sides. If you touch the sides then it comes in. Somebody has touched the sides. There is a torch on a string from the pole, and it goes round, and so do all of the shadows. They have played every game in the tin, and there is a six missing, and everybody knows who had it last. The sausages are cold, and they are from Tuesday. Dad says that people would pay a lot of money for quiet like this. Nobody has said anything back. That is why it is quiet. There is a river now. It comes in by the zip, and it goes out by the other corner, and it has taken a flip-flop, and a book about birds. The core is a cow. It was raining, and she saw a light, and she put her head in at the door. That was an hour ago. She has had the map. She is very warm, and she breathes out like somebody opening an oven, and one by one, without anybody saying so, they have all moved up a bit closer."
ORIGIN = {
    "maker": "four pegs that were meant to be eight",
    "today": "if you are cold then go and sit next to the cow",
    "needs": "a tent from the inside, two great sloping walls of striped cloth meeting along a ridge pole high above, seams and patches, bulges where the rain is sitting, rain falling in lines outside the open flap, a torch hanging and swinging with a cone of light, five sleeping bags in a row like big caterpillars with people sitting up in them with their hair on end, a wet dog, socks on a string, boots with water in them, playing cards, a frying pan with sausages, a little river running through with a flip-flop floating on it, and in the middle a cow's huge kind face with a wet pink nose, ears out sideways, a patch over one eye and half a map in her mouth",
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


def cow(w):
    """She has had the map."""
    w.part = "cow"
    def skin_(x, y, d):
        if d @ FACE > 0:
            if any(math.hypot(x - 0.42 * e, y - 0.20) < 0.14 for e in (-1, 1)):
                return None
            if math.hypot(x - 0.42, (y - 0.24) * 0.9) < 0.34:
                return JADE
        a = math.atan2(d[2], d[0])
        return JADE if math.sin(3 * a + 2 * d[1]) + math.sin(5 * d[1] + a) > 0.95 and d @ FACE < 0.55 else W.BLUE
    coat(w, skin_, 1200, 490)
    w.part = "eye"
    for e in (-1, 1):
        round_eye(w, 0.42 * e, 0.20, [(72, 24, W.BLUE if e > 0 else JADE), (44, 28, JADE if e < 0 else W.BLUE)], 512)
        for j in range(4):
            b, m = spot(FACE, (0.32 + 0.07 * j) * e, 0.37 - 0.02 * abs(j - 1.5), 520); w.rod([b, b + UP * 40 + X * e * (6 + 10 * j)], 12, 10, 40, JADE, normal=FACE)
    w.part = "wet nose"
    for q in range(4):
        c = spot(FACE, 0, -0.28, 480 + 40 * q)[0]; R = 212 - 14 * q - (30 if q == 3 else 0); n = 30
        for k in range(n):
            g = math.tau * k / n; d = X * math.cos(g) + UP * math.sin(g) * 0.68; w.plate(c + d * R, W.unit(d + FACE * (0.3 + 0.2 * q)), FACE, (math.tau * R / n * 0.9, 24, 42), RUBY)
    c = spot(FACE, 0, -0.28, 625)[0]
    for q in range(3):
        R = 42 + 44 * q; w.ring(c, FACE, R, 18, 38, 10 + 8 * q, RUBY)
    for e in (-1, 1):
        p = spot(FACE, 0.19 * e, -0.23, 650)[0]; w.ring(p, FACE, 30, 18, 15, 12, JADE)
    w.part = "half a map"
    for i in range(5):
        p = spot(FACE, 0.0, -0.52, 640)[0] + X * (-130 + 58 * i) - UP * (30 + 14 * (i % 2)); w.plate(p, W.unit(FACE + X * (0.35 if i % 2 else -0.35)), UP, (56, 9, 130), GOLD if i % 2 else W.BLUE)
    w.part = "ear"
    for e in (-1, 1):
        b = W.unit(X * e * 0.9 + UP * 0.40) * 500; w.rod([b, b + X * e * 80 + UP * 10, b + X * e * 170 - UP * 24, b + X * e * 230 - UP * 70], 104, 26, 50, JADE if e > 0 else W.BLUE, normal=FACE, taper=lambda t: 0.7 + 1.0 * t * (1 - t) * 2)
    w.part = "horn"
    for e in (-1, 1):
        b = W.unit(X * e * 0.42 + UP * 0.9) * 505; w.rod([b, b + X * e * 60 + UP * 40, b + X * e * 84 + UP * 100, b + X * e * 60 + UP * 160], 42, 40, 42, GOLD, normal=FACE, taper=lambda t: 1.2 - 0.8 * t)


def tent(w):
    w.part = "tent wall"                                             # do not touch the sides
    for e in (-1, 1):
        for i in range(13):
            t = (i + 0.5) / 13
            for k in range(-8, 9):
                z = 112 * k
                sag = 26 * math.sin(2.1 * k + e) * math.sin(math.pi * t)
                p = np.array([e * (80 + 900 * t - sag), 1060 - 1430 * t - sag, z])
                L = np.linalg.norm(p)
                if L > 1090 or L < 590:
                    continue
                nn = W.unit(np.array([e * 1430.0, 900.0, 0]))
                t_ = GOLD if k % 4 == 0 else (RUBY if k % 4 == 2 else W.BLUE)
                w.plate(p, nn, W.unit(np.array([e * 900.0, -1430.0, 0])), (104, 13, 122), t_)
    w.part = "ridge pole"
    w.rod([np.array([0, 1000.0, z]) for z in np.linspace(-380, 380, 10)], 34, 34, 84, GOLD, normal=UP)
    w.part = "patch"
    for (e, t, z) in ((-1, 0.45, 180.0), (1, 0.6, 260.0), (1, 0.35, -300.0)):
        p = np.array([e * (70 + 890 * t), 1040 - 1430 * t, z]) - np.array([e * 20.0, 14, 0]); nn = W.unit(np.array([e * 1430.0, 900.0, 0]))
        w.plate(p, nn, W.unit(np.array([e * 0.2, 0, 1.0])), (92, 12, 92), JADE)
    w.part = "rain"
    for i in range(110):
        h = math.sin(12.9898 * i) * 43758.5453; h -= math.floor(h); v = math.sin(78.233 * i + 1) * 43758.5453; v -= math.floor(v); u = math.sin(37.719 * i + 2) * 43758.5453; u -= math.floor(u)
        e = 1 if i % 2 else -1
        x = e * (560 + 470 * h); y = 1060 - 1430 * ((abs(x) - 80) / 900) + 130 + 260 * v; z = -700 + 1400 * u
        p = np.array([x, y, z])
        if 620 < np.linalg.norm(p) < 1080:
            w.plate(p, Z, W.unit(UP + X * 0.12), (6, 6, 84), JADE)


def inside(w):
    w.part = "sleeping bag"
    xs = (-560, -350, 350, 560)
    for i, x in enumerate(xs):
        t = (RUBY, JADE, GOLD, RUBY)[i]
        c = np.array([float(x), -700.0 + 50 * (abs(x) > 400), 260.0]); f = Z
        for q in range(8):
            z = 420 - 86 * q
            p = np.array([c[0], c[1] + 10, z])
            for k in range(9):
                g = math.pi * k / 8; d = X * math.cos(g) + UP * math.sin(g)
                pp = p + d * (92 - 3 * q)
                if 580 < np.linalg.norm(pp) < 1080:
                    w.plate(pp, d, Z, (34, 20, 78), t if q % 2 else W.BLUE)
    w.part = "somebody sitting up"
    for i, x in enumerate(xs):
        c = np.array([float(x), -640.0 + 50 * (abs(x) > 400), 500.0]); f = W.unit(np.array([-0.4 * np.sign(x), 0, 1.0]))
        person(w, c, UP, f, (JADE, GOLD, RUBY, JADE)[i], legs=W.BLUE, k=(1.6, 1.15, 1.0, 1.5)[i], arms=((0.5, 0.2), (0.4, 0.3)))
        k = (1.6, 1.15, 1.0, 1.5)[i]
        for j in range(7):
            g = math.pi * (0.1 + 0.8 * j / 6); b = c + UP * 134 * k; d = np.cross(UP, f) * math.cos(g) + UP * math.sin(g); w.rod([b + d * 22 * k, b + d * 46 * k], 9, 8, 26 * k, (GOLD, RUBY, JADE, GOLD)[i], normal=f)
    w.part = "torch"
    b = np.array([60.0, 900.0, 430.0]); t_ = np.array([210.0, 590.0, 500.0])
    w.rod([b, t_], 7, 7, 60, W.BLUE, normal=Z); d = W.unit(t_ - b)
    w.rod([t_, t_ + d * 90], 40, 40, 44, RUBY, normal=Z); w.ring(t_ + d * 104, d, 36, 26, 14, 11, GOLD)
    w.part = "light"
    s = W.unit(np.cross(d, Z)); v = np.cross(d, s)
    for j in range(12):
        g = math.tau * j / 12; q = s * math.cos(g) + v * math.sin(g); P = [t_ + d * r + q * (30 + 0.42 * (r - 110)) for r in (140, 210, 280, 350)]; P = [p for p in P if np.linalg.norm(p) > 570]
        if len(P) > 1:
            w.rod(P, 9, 7, 58, GOLD, normal=q)
    w.part = "socks on a string"
    P = [np.array([-470 + 380 * t, 480 - 60 * math.sin(math.pi * t), 640.0]) for t in np.linspace(0, 1, 9)]; w.rod(P, 7, 7, 50, W.BLUE, normal=Z)
    for j in range(5):
        p = np.array([-440 + 76 * j, 452 - 50 * math.sin(math.pi * (0.08 + 0.2 * j)), 640.0]); t = (RUBY, JADE, GOLD, JADE, RUBY)[j]; w.plate(p - UP * 40, Z, UP, (28, 11, 76), t); w.plate(p - UP * 88 + X * 14, Z, X, (26, 11, 56), t)
    w.part = "little river"                                          # it goes out by the other corner
    for j in range(24):
        t = j / 23
        for q in (-1, 0, 1):
            z = 700 - 1350 * t; x = 120 * math.sin(5 * t) + 56 * q
            y = -math.sqrt(max(0, 900 ** 2 - x * x - z * z)) if abs(z) < 640 else -640.0
            p = np.array([x, max(y, -840), z])
            if 600 < np.linalg.norm(p) < 1060:
                w.plate(p, W.unit(UP + X * 0.12 * math.sin(3 * j + q)), Z, (50, 11, 54), JADE if (j + q) % 3 else W.BLUE)
    w.part = "flip-flop"
    c = np.array([70.0, -800.0, 440.0]); w.plate(c, UP, W.unit(Z + X * 0.4), (56, 17, 124), GOLD); w.rod([c + X * 26 + UP * 12, c + UP * 38 + Z * 20, c - X * 22 + UP * 12], 12, 10, 28, RUBY, normal=Z)
    w.part = "frying pan"
    c = np.array([-140.0, -720.0, 610.0]); w.ring(c, UP, 84, 26, 17, 18, W.BLUE); w.ring(c - UP * 10, UP, 42, 12, 60, 12, W.BLUE); w.rod([c - X * 100, c - X * 220 + UP * 10], 22, 17, 56, W.BLUE, normal=UP)
    for j in range(3):
        w.rod([c + UP * 14 + Z * (-34 + 34 * j) - X * 40, c + UP * 18 + Z * (-34 + 34 * j) + X * 40], 24, 23, 38, RUBY, normal=UP)
    w.part = "boot"
    for i, (x, z) in enumerate(((-330.0, 700.0), (-260.0, 720.0), (330.0, 690.0), (400.0, 670.0))):
        c = np.array([x, -600.0, z]); w.plate(c + Z * 16, UP, Z, (42, 36, 86), (JADE, JADE, RUBY, RUBY)[i])
        for q in range(2):
            w.ring(c + UP * (38 + 36 * q) - Z * 12, UP, 24, 34, 12, 8, (JADE, JADE, RUBY, RUBY)[i])
    w.part = "wet dog"
    c = np.array([190.0, -700.0, 610.0]); f = W.unit(np.array([-0.5, 0, 0.9])); s = np.cross(UP, f)
    w.rod([c - f * 80, c + f * 30], 62, 58, 38, GOLD, normal=UP); ball(w, c + f * 66 + UP * 50, 38, UP, GOLD, 20, 13); w.rod([c + f * 100 + UP * 44, c + f * 134 + UP * 38], 26, 24, 22, GOLD, normal=UP)
    for e in (-1, 1):
        w.rod([c + f * 60 + UP * 70 + s * 34 * e, c + f * 60 + UP * 20 + s * 48 * e], 24, 11, 30, RUBY, normal=s)
    for j in range(10):
        g = math.tau * j / 10; d = s * math.cos(g) + UP * math.sin(g); w.rod([c - f * 20 + d * 60, c - f * 20 + d * 104], 6, 6, 40, W.BLUE, normal=f)


def build(w):
    cow(w)
    inside(w)
    tent(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cow", "eye", "wet nose", "half a map", "ear", "horn", "tent wall", "ridge pole", "patch", "rain", "sleeping bag", "somebody sitting up", "torch", "light", "socks on a string", "little river", "flip-flop", "frying pan", "boot", "wet dog")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bigbrolly", "membrane": "Rainclouds", "cytoplasm": ("Campsite", "streams"), "sky": "Bigtop"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Earwig", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Harvestman", "element": "Space", "count": 4},
]
HIVES = []
