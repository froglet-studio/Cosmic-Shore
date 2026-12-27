"""A brand new airfield in a desert in New Mexico, that nobody has moved into yet, in May 1943."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "fastasleepbats"
SEED = 5214
NAME = "The General Had Left His Car There"
DESCRIPTION = "A dentist was driving home from his holiday. He had been to see some caves with a great many bats in them, and on the car radio he heard that there was a war, and by the time he got home he had had an idea. He wrote it down and he sent it to the President. The President wrote on it, this man is not a nut. So they did it. You get a thousand bats, and you put them in the fridge until they go to sleep, and you give each of them a very small fire to carry, about as heavy as an egg, on a string. Then you let them go over a town made out of wood, and in the morning they all go to bed in the roofs. They did it for two years. It cost two million dollars. They made trays for them, like egg boxes. Then they took six of them outside for a photograph, and it was a warm day. They woke up. There was a new airfield, with a new control tower, and new huts, and nobody in it yet, and it was made out of wood. The bats thought that it was very nice. Nobody was hurt, and the bats had let go of the strings, but there was no airfield after that. There had been a car under one of the huts. The core is still asleep. Everybody would like you to keep it that way."
ORIGIN = {
    "maker": "a dentist, and a warm day",
    "today": "if it has only shut its eyes then walk on the sides of your feet",
    "needs": "a great new wooden hut with a round roof, planks and beams with the bark still on, bats hanging along every beam in rows like washing, each one with a parcel the size of an egg on a string, trays like egg boxes stacked up with a bat in each hole, a fridge with its door open, a general's car with a flag on it and a very small flame just beginning on one wheel, a dentist in a bow tie with one finger up to his lips, a general who has not looked round yet, and in the middle, upside down, wrapped up to the chin in its own wings, the biggest bat of them all, smiling a little, with a parcel",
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



FL = -690.0


def sleeper(w):
    """upside down: the feet are at the top and the ears are at the bottom"""
    def skin_(x, y, d):
        if y < -0.30 and abs(x) < 1.25:
            if abs(x) < 0.13 and -0.92 < y < -0.66:
                return W.BLUE
            return GOLD
        if y < -0.62:
            return GOLD
        k = (abs(x) * 2.1 + 0.25 * y) % 0.62
        return JADE if k < 0.10 else RUBY
    w.part = "wings done up to the chin"
    coat(w, skin_, 2450, 490)
    w.part = "edge of a wing"
    for e in (-1, 1):
        for i in range(24):
            y = 1.10 - i * 0.062; x = e * (0.05 + 0.30 * math.sin(i * 0.13)); p, n = spot(FACE, x, y, 524); q, _ = spot(FACE, e * (0.05 + 0.30 * math.sin((i + 1) * 0.13)), y - 0.062, 524); w.plate(p, n, W.unit(q - p), (46, 26, 34), JADE)
    w.part = "eye that is shut"
    for e in (-1, 1):
        for i in range(9):
            a = math.pi * i / 8; p, n = spot(FACE, e * 0.36 + 0.13 * math.cos(a), -0.60 + 0.075 * math.sin(a), 526); q, _ = spot(FACE, e * 0.36 + 0.13 * math.cos(a + 0.1), -0.60 + 0.075 * math.sin(a + 0.1), 526); w.plate(p, n, W.unit(q - p), (22, 24, 25), RUBY)
    w.part = "small smile"
    for i in range(11):
        t = (i - 5) / 5; p, n = spot(FACE, 0.30 * t, -0.955 - 0.06 * t * t + 0.05, 528); w.plate(p, n, W.unit(np.cross(n, UP)), (20, 22, 28), RUBY)
    w.part = "nose"
    p, n = spot(FACE, 0.0, -0.78, 530); w.plate(p, n, X, (54, 34, 74), JADE)
    w.part = "ear"
    for e in (-1, 1):
        b = np.array([250.0 * e, -455.0, 120.0]); d = W.unit(np.array([0.42 * e, -1.0, 0.10])); s = W.unit(np.cross(d, Z))
        for i in range(7):
            ww = 118 * math.sin(math.pi * (0.30 + 0.66 * i / 6)); c = b + d * (20 + 34 * i)
            for j in (-1, 0, 1):
                w.plate(c + s * j * ww * 0.68 + Z * (0 if j else -16), W.unit(Z + s * j * 0.4), d, (ww * 0.62, 18, 32), GOLD if j else RUBY)
    w.part = "foot holding on"
    for e in (-1, 1):
        for j in range(3):
            w.rod([np.array([120.0 * e + 30 * (j - 1), 505.0, 20.0]), np.array([120.0 * e + 34 * (j - 1), 640.0, 40.0]), np.array([120.0 * e + 34 * (j - 1), 690.0, 0.0])], 22, 22, 44, GOLD, normal=Z)
    w.part = "parcel on a string"
    c = np.array([-60.0, -20.0, 580.0]); w.plate(c, Z, UP, (118, 44, 84), W.BLUE); w.plate(c + Z * 27, Z, UP, (22, 9, 88), RUBY); w.plate(c + Z * 27, Z, X, (12, 10, 120), GOLD)


def small_bat(w, c, f, k, awake, t):
    s = W.unit(np.cross(UP, f)); w.part = "bat with an egg"
    w.plate(c - UP * 26 * k, f, UP, (30 * k, 26 * k, 48 * k), GOLD); w.plate(c - UP * 62 * k, f, UP, (24 * k, 24 * k, 22 * k), GOLD)
    for e in (-1, 1):
        w.plate(c - UP * 80 * k + s * 9 * e * k, f, W.unit(-UP + s * e * 0.4), (9 * k, 7 * k, 20 * k), RUBY)
        if awake:
            for j in range(3):
                w.plate(c - UP * (24 - 12 * j) * k + s * e * (34 + 34 * j) * k, W.unit(f + UP * 0.3), W.unit(s * e + UP * 0.35), (44 * k - 9 * j * k, 7 * k, 33 * k), t)
        else:
            w.plate(c - UP * 28 * k + s * e * 21 * k + f * 6 * k, W.unit(f + s * e), UP, (22 * k, 8 * k, 56 * k), t)
    w.plate(c - UP * 40 * k + f * 27 * k, f, UP, (16 * k, 14 * k, 19 * k), W.BLUE)


def hangar(w):
    w.part = "new planks"
    n = 54
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.76:
            continue
        for j in range(12):
            th = -0.64 + 0.136 * j; o = on_(a, 0, 1); R = 1085 * math.cos(th)
            w.plate(on_(a, 1085 * math.sin(th), R), W.unit(o * math.cos(th) + UP * math.sin(th)), W.unit(UP * math.cos(th) - o * math.sin(th)), (math.tau * R / n * (0.93 if k % 2 else 0.84), 14 + 6 * (k % 2), 139), W.BLUE)
    w.part = "beam"
    for q, (R, y) in enumerate(((905, 480), (770, 690), (560, 850))):
        m = int(math.tau * R / 86)
        for k in range(m):
            a = math.tau * k / m
            if math.sin(a) > 0.86 - 0.05 * q:
                continue
            w.plate(on_(a, y, R), UP, on_(a + math.pi / 2, 0, 1), (34, 34, 81), JADE)
            if (k * 7 + q) % 9 and k % 2 == 0 or q == 1:
                small_bat(w, on_(a, y - 20, R), -on_(a, 0, 1), 1.0 + 0.12 * (k % 3), False, RUBY if (k + q) % 3 else JADE)
    w.part = "beam that it hangs from"
    for i in range(-6, 7):
        w.plate(np.array([88.0 * i, 690.0, -24.0]), UP, X, (44, 48, 84), JADE)
    w.part = "concrete floor"
    for R in range(60, 860, 90):
        m = max(5, int(math.tau * R / 104))
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 90) % 2)) / m; w.plate(on_(a, FL - 14, R), UP, on_(a, 0, 1), (math.tau * R / m * 0.94, 20, 84), W.BLUE)
    for q, (x, y, z) in enumerate(((640, 150, 330), (-600, 60, 420), (-720, 260, 120), (700, -60, 60), (420, 420, 540), (-330, 520, 480))):
        c = np.array([x, y, z], float); small_bat(w, c, W.unit(Z * 1.2 - c * 0.0006 + X * 0.3 * (-1) ** q), 1.5, True, RUBY if q % 2 else JADE)


def things_(w):
    w.part = "general's car"
    c = np.array([-560.0, FL, 470.0]); f = W.unit(np.array([0.95, 0, 0.32])); s = np.cross(UP, f)
    for i in range(-3, 4):
        for e in (-1, 1):
            w.plate(c + f * 46 * i + UP * 66 + s * 62 * e, s, f, (62, 14, 43), GOLD)
        w.plate(c + f * 46 * i + UP * 98, UP, f, (120, 14, 43), GOLD)
        if -2 <= i <= 1:
            w.plate(c + f * 46 * i + UP * 178, UP, f, (112, 14, 43), RUBY)
            for e in (-1, 1):
                w.plate(c + f * 46 * i + UP * 138 + s * 54 * e, s, f, (60, 10, 14 if i % 2 else 34), JADE if i % 2 == 0 else RUBY)
    for i in (-1, 1):
        for e in (-1, 1):
            q = c + f * 104 * i + UP * 38 + s * 78 * e; w.ring(q, s, 28, 24, 14, 9, RUBY); w.plate(q, s, f, (20, 16, 20), W.BLUE)
    w.rod([c + f * 150 + UP * 100, c + f * 150 + UP * 190], 8, 8, 45, JADE, normal=s); w.plate(c + f * 128 + UP * 176, s, f, (28, 6, 40), RUBY)
    w.part = "very small flame"
    q = c - f * 104 + s * 104 + UP * 40
    for i in range(5):
        g = math.tau * i / 5; w.plate(q + UP * (22 + 9 * (i % 2)) + on_(g, 0, 13), on_(g, 0, 1), W.unit(UP - on_(g, 0, 0.3)), (15, 9, 52), GOLD)
    w.part = "dentist in a bow tie"
    p, f, u, s = man(w, np.array([540.0, FL, 560.0]), W.unit(np.array([-0.5, 0, 0.9])), W.BLUE, 0.88, GOLD, ((0.42, 0.72), (0.9, 1.4)), JADE)
    for e in (-1, 1):
        w.plate(p(46, 224, 17 * e), f, s, (24, 10, 26), RUBY)
    w.part = "general who has not looked round"
    p, f, u, s = man(w, np.array([-300.0, FL, 660.0]), W.unit(np.array([0.9, 0, 0.5])), RUBY, 0.86, GOLD, ((0.7, -0.6), (0.5, -0.9)), RUBY); w.ring(p(0, 296, 0), u, 42, 14, 16, 10, JADE); w.plate(p(0, 312, 0), u, f, (74, 16, 74), JADE)
    for j in range(3):
        w.plate(p(48, 190, 20 + 14 * j), f, u, (11, 8, 22), GOLD)
    w.part = "tray like an egg box"
    for q, (x, z, h) in enumerate(((730, 130, 4), (760, -110, 3), (-790, -40, 4))):
        for j in range(h):
            b = np.array([float(x), FL + 14 + 74 * j, float(z)]); w.plate(b, UP, X, (150, 9, 150), JADE)
            for ix in (-1, 0, 1):
                for iz in (-1, 0, 1):
                    w.plate(b + np.array([48.0 * ix, 24, 48.0 * iz]), UP, X, (26, 30, 26), GOLD if (ix + iz + j) % 2 else RUBY)
            for e in (-1, 1):
                w.plate(b + np.array([75.0 * e, 34, 0]), X, UP, (150, 6, 60), JADE); w.plate(b + np.array([0, 34, 75.0 * e]), Z, UP, (142, 6, 60), JADE)
    w.part = "fridge with its door open"
    b = np.array([330.0, FL, -640.0]); f = W.unit(-b * np.array([1, 0, 1])); s = np.cross(UP, f)
    for j in range(5):
        for e in (-1, 1):
            w.plate(b + UP * (34 + 66 * j) + s * 84 * e, s, UP, (130, 12, 62), JADE)
        w.plate(b + UP * (34 + 66 * j) - f * 62, f, UP, (156, 12, 62), JADE); w.plate(b + UP * (34 + 66 * j) + f * 118 + s * 130, W.unit(s - f * 0.6), UP, (140, 14, 62), JADE)
        if j:
            w.plate(b + UP * 66 * j, UP, f, (150, 7, 110), GOLD)


def build(w):
    sleeper(w)
    hangar(w)
    things_(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "wings done up to the chin", "edge of a wing", "eye that is shut", "small smile", "nose", "ear", "foot holding on", "parcel on a string", "bat with an egg", "new planks", "beam", "beam that it hangs from", "concrete floor", "general\'s car", "very small flame", "dentist in a bow tie", "general who has not looked round", "tray like an egg box", "fridge with its door open")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Cactusrow", "cytoplasm": ("Bat", "streams"), "sky": "Lanterns"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Duskbat", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
