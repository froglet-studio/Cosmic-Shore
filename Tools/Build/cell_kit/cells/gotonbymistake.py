"""The hold of a banana boat, nine days out, and somebody in the third row."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "gotonbymistake"
SEED = 5044
NAME = "She Only Got On to Have a Look"
DESCRIPTION = "There are sixty thousand of them. They were cut green, and they are hung up in the dark, and they are kept cold so that they do not think about anything until Tuesday. She was asleep in the third row. She is about as big as a dinner plate and she is extremely shy. She came down in the morning to see where the noise was from, and the noise was the sea. She has not said anything to anybody. She has been very careful. She only walks about at night, and she puts each foot down one at a time, and there are eight of them, so it takes a bit. Then the third engineer came in for a banana. They both screamed. He is on a chair. He has been on the chair since ten to four, and the captain is on the ladder, and the cook has brought a saucepan, but he has brought it from quite a long way back. The core is the spider. She would like to say sorry about the noise. She thinks that he may be frightened of something, and she is keeping a look out for it."
ORIGIN = {
    "maker": "one shy lady, and sixty thousand bananas",
    "today": "if somebody screams then scream back, it is only polite",
    "needs": "the inside of a ship with iron ribs up both sides and a deck over it, long rails with great heavy stems of green bananas hanging from them in rows and rows, every stem a spiral of hands and every hand a fan, a few gone yellow, pipes with frost on, a hatch with the moon in it, a man up on a chair with his hands in the air, a captain on a ladder, a cook a long way back with a saucepan, and in the middle a very big hairy spider with eight round worried eyes and all her feet together",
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


def lady(w):
    """She is keeping a look out for it."""
    w.part = "fur"
    E = [(0.20, 0.10, 78), (-0.20, 0.10, 78), (0.55, 0.20, 52), (-0.55, 0.20, 52), (0.17, 0.46, 38), (-0.17, 0.46, 38), (0.44, 0.52, 32), (-0.44, 0.52, 32)]
    i = 0
    for d in W.fibonacci(1150):
        d = np.array(d)
        i += 1
        x, y = math.asin(max(-1, min(1, d @ X))), math.asin(max(-1, min(1, d[1])))
        if d @ FACE > 0 and any(math.hypot(x - a, y - b) < R / 480 for a, b, R in E):
            continue
        f = W.unit(UP * -0.7 - Z * 0.6 + X * 0.4 * d[0])
        f = W.unit(f - d * (f @ d) + d * 0.42)                       # it stands up a bit
        band = abs(d[2] + 0.30) < 0.10
        w.plate(d * (500 + 14 * (i % 3)), W.unit(d - f * (d @ f)), f, (31, 15, 70), GOLD if band else RUBY)
    w.part = "eye"
    for j, (a, b, R) in enumerate(E):
        ring = [(R, 18, W.BLUE), (R - 24, 18, JADE if j < 4 else W.BLUE)] if R > 45 else [(R, 18, W.BLUE)]
        round_eye(w, a, b, ring, 520)
        p, n = spot(FACE, a, b, 520)
        w.plate(p, n, UP, (22, 18, 22), GOLD)
    w.part = "brow"
    for e in (-1, 1):
        A = [spot(FACE, (0.06 + 0.32 * t) * e, 0.34 - 0.07 * t, 532)[0] for t in np.linspace(0, 1, 5)]
        w.rod(A, 26, 24, 36, GOLD, normal=FACE)
    w.part = "fang"
    for e in (-1, 1):
        A = [spot(FACE, 0.17 * e, -0.26, 520)[0], spot(FACE, 0.20 * e, -0.44, 566)[0], spot(FACE, 0.14 * e, -0.62, 560)[0]]
        w.rod(A, 74, 58, 44, GOLD, normal=FACE, taper=lambda t: 1.2 - 0.7 * t)
        A = [spot(FACE, 0.38 * e, -0.36, 520)[0], spot(FACE, 0.46 * e, -0.50, 620)[0], spot(FACE, 0.36 * e, -0.72, 660)[0]]
        w.rod(A, 40, 36, 44, RUBY, normal=FACE)
    w.part = "leg"
    for e in (-1, 1):
        for q in range(4):
            g = 0.95 - 0.62 * q
            o = W.unit(X * e + Z * math.tan(g) * 0.62)
            P = [o * 520 - UP * 60, o * 690 + UP * (170 - 20 * q), o * 800 + UP * 60, o * 790 - UP * 240, o * 730 - UP * 520 + Z * 30]
            P = [np.array(p) for p in P]
            w.rod(P, 58, 52, 46, RUBY, normal=np.cross(o, UP), taper=lambda t: 1.2 - 0.65 * t)
            for t in (1, 2, 3):
                w.ring(P[t], W.unit(P[t + 1] - P[t - 1]), 45, 27, 20, 10, GOLD)


def stem(w, c, i, L=440):
    """Every hand is a fan, and they go round."""
    ripe = i % 6 == 4
    w.rod([c + UP * 60, c - UP * L], 20, 20, 60, W.BLUE, normal=X)
    H = 5
    for h in range(H):
        y = -26 - (L - 40) * h / (H - 1)
        R = 1.0 - 0.09 * h
        for q in range(7):
            a = 1.25 * h + (q - 3) * 0.44
            o = on_(a, 0, 1)
            p = c + UP * y
            for (r, z, tilt, len_) in ((54, -10, -0.35, 62), (104, 34, 1.2, 68)):
                f = W.unit(o + UP * tilt)
                w.plate(p + o * r * R + UP * z * R, W.unit(np.cross(f, np.cross(o, UP))), f, (36 * R, 32 * R, len_ * R), GOLD if ripe or h == 2 and q == 3 else JADE)


def hold(w):
    w.part = "banana"
    i = 0
    for r, y, n, j in ((800, 380, 12, 0), (830, -150, 11, 1)):
        for k in range(n):
            a = math.pi / 2 + 0.80 + (math.tau - 1.60) * (k + 0.0) / (n - 1)
            stem(w, on_(a, y + 24 * math.sin(3 * k), r + (50 if k % 2 else -40)), i)
            i += 1
    w.part = "rail"
    for r, y in ((800, 460), (830, -70)):
        A = [on_(a, y, r) for a in np.linspace(math.pi / 2 + 0.70, math.pi / 2 + math.tau - 0.70, 60)]
        w.rod(A, 26, 26, 76, GOLD, normal=UP)
    w.part = "rib"
    for k in range(-5, 6):
        z = 180 * k - 60
        R = math.sqrt(max(1, 1090 ** 2 - z * z))
        A = [np.array([R * math.cos(g), R * math.sin(g), z]) for g in np.linspace(math.pi * 0.86, math.pi * 2.14, 40)]
        w.rod(A, 46, 34, 84, RUBY if k % 2 else W.BLUE, normal=lambda v: -W.unit(v))
    w.part = "plank"
    for q in range(15):
        g = math.pi * (1.04 + 0.92 * q / 14)
        for k in range(12):
            z = -960 + 160 * k
            if abs(z) > 940:
                continue
            R = math.sqrt(max(1, 1134 ** 2 - z * z))
            d = np.array([math.cos(g), math.sin(g), 0])
            w.plate(d * R + Z * z, W.unit(d * R + Z * z), Z, (R * math.pi * 0.92 / 14 * 0.80, 14, 104), W.BLUE)
    w.part = "hatch"
    c = UP * 900 - Z * 260
    for q in range(4):
        o = on_(math.pi / 2 * q, 0, 1)
        for e in (-1, 0, 1):
            w.plate(c + o * 210 + on_(math.pi / 2 * q + math.pi / 2, 0, 1) * 136 * e, o, UP, (128, 30, 90), GOLD)
    for R in (90, 58, 26):
        w.ring(c + UP * 120, UP, R, 40, 16, max(5, int(math.tau * R / 44)), W.BLUE)


def crew(w):
    w.part = "chair"
    c = np.array([-470.0, -700.0, 540.0])
    w.plate(c + UP * 110, UP, X, (110, 18, 110), GOLD)
    for e in (-1, 1):
        for f in (-1, 1):
            w.rod([c + UP * 98 + X * 44 * e + Z * 44 * f, c - UP * 30 + X * 50 * e + Z * 50 * f], 15, 15, 42, GOLD, normal=X)
    w.part = "engineer"
    person(w, c + UP * 122, UP, W.unit(np.array([0.6, 0.3, -0.5])), JADE, legs=RUBY, k=2.1, arms=((0.2, 1.3), (0.2, 1.3)))
    w.part = "captain"
    c = np.array([600.0, -330.0, 500.0])
    g = W.unit(np.array([0.7, 0, 0.35])); s = np.cross(UP, g)
    for e in (-1, 1):
        w.rod([c + s * 36 * e + g * 44 - UP * 330, c + s * 36 * e + g * 44 + UP * 420], 16, 16, 60, W.BLUE, normal=g)
    for q in range(15):
        w.plate(c + g * 44 + UP * (-310 + 50 * q), g, s, (13, 13, 66), W.BLUE)
    person(w, c, UP, -g, RUBY, legs=JADE, k=2.0, arms=((1.2, 0.4), (-0.6, 0.6)))
    w.ring(c + UP * 190, UP, 32, 34, 15, 9, GOLD)
    w.part = "cook"                                                  # from quite a long way back
    c = np.array([240.0, -690.0, 760.0])
    person(w, c, UP, -Z, W.BLUE, legs=RUBY, k=1.9, arms=((1.4, 0.4), (1.4, 0.4)))
    for q, R in enumerate((28, 38, 34)):
        w.ring(c + UP * (176 + 21 * q), UP, R, 19, 13, 10, W.BLUE)
    b = c + UP * 126 - Z * 118
    for q in range(2):
        w.ring(b + UP * 24 * q, UP, 42, 22, 11, 12, GOLD)
    w.rod([b + X * 46, b + X * 130], 14, 14, 40, RUBY, normal=UP)


def build(w):
    lady(w)
    crew(w)
    hold(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "fur", "eye", "brow", "fang", "leg", "banana", "rail", "rib", "plank", "hatch", "chair", "engineer", "captain", "cook")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gears", "membrane": "Prisonbreak", "cytoplasm": ("Tropics", "streams"), "sky": "Gondolas"}
FLORA = [
    {"species": "Heliconia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "BirdOfParadise", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "TravellersPalm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Longhorn", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
