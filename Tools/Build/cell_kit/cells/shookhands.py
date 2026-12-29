"""The place where two tunnels met in the middle of a mountain, nearly."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "shookhands"
SEED = 3449
NAME = "They Were Only Out by That Much"
DESCRIPTION = "They had started on the other side on the same day. There was a photograph. They had a string, and a star, and a man with a very hard pencil. After that it was seven years, and you could not hear anything but your own side. You had to think, they are over there. They are having their sandwiches. Then one Tuesday there was a knock. Everybody put down what they had. They knocked back, and there was a wait, and it was the right number of knocks. A stone came out, and there was a lamp in the hole, and a hand came through it, and it was just like one of ours. The core is the last lump. It had been holding both of them up. They got out a ruler, after they had all stopped crying. They were out by that much. It is in the wall still, the step, if you look. They have never had it smoothed off."
ORIGIN = {
    "maker": "a mountain in the way, two teams, and a man with a hard pencil",
    "today": "you can be going toward each other for years and not be able to tell",
    "needs": "rings and rings of a round tunnel in two colours that meet a little out of line, two great wheels with teeth, a hole broken through between them, and a hand coming through the hole to shake another one",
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

OUT = np.array([0.0, 0.0, 0.0]) + X * 58 + UP * 46


def bore(w):
    """The step, if you look."""
    for j, z in enumerate(range(-900, 800, 84)):
        ours = z > -60
        c = Z * z + (UP * 0 if ours else OUT)
        R = 760
        if math.hypot(R + 40, z) > 1150:
            R = math.sqrt(1130 ** 2 - z ** 2) - 60
        if R < 470:
            continue
        w.part = "ours" if ours else "theirs"
        n = max(8, int(math.tau * R / 118))
        for k in range(n):
            f = math.tau * (k + 0.5 * (j % 2)) / n
            o = X * math.cos(f) + UP * math.sin(f)
            p = c + o * R
            if W.unit(p) @ Z > 0.80:
                continue
            bolt = (k + j) % 6 == 0
            w.plate(p, o, Z, (math.tau * R / n * 0.93, 22, 77), (JADE if ours else RUBY) if j % (3 if ours else 5) == 0 else W.BLUE)
            if bolt:
                w.part = "bolt"
                w.plate(p - o * 24, o, Z, (26, 16, 26), GOLD)
                w.part = "ours" if ours else "theirs"


def wheel(w, z, c, face, team, seed):
    """You could not hear anything but your own side."""
    r = np.random.default_rng(seed)
    w.part = "spoke"
    for k in range(8):
        f = math.tau * k / 8 + 0.2
        o = X * math.cos(f) + UP * math.sin(f)
        s = np.cross(Z, o)
        broken = k in (0, 1) if face > 0 else k in (1,)
        for a in range(3):
            rad = 516 + 78 * a
            if broken and a == 0:
                continue
            w.plate(c + Z * z + o * rad, Z * face, o, (74, 30, 72), team)
            w.part = "tooth"
            for e in (-1, 1):
                w.plate(c + Z * (z + 30 * face) + o * rad + s * 26 * e, W.unit(Z * face + s * e * 0.8), o, (20, 24, 40), GOLD)
            w.part = "spoke"
    w.part = "wheel"
    for rad in (700,):
        n = 36
        for k in range(n):
            f = math.tau * (k + 0.5) / n
            o = X * math.cos(f) + UP * math.sin(f)
            w.plate(c + Z * z + o * rad, Z * face, np.cross(Z, o), (40, 40, math.tau * rad / n * 0.92), W.BLUE)


def hand(w, wrist, go, up, coat, skin_, k):
    """It was just like one of ours."""
    p, f, u, s = loose(wrist, up, go)
    w.part = "arm"
    limb(w, [p(-210 * k, -30 * k), p(-90 * k, -8 * k), p(-14 * k, 0)], 42 * k, coat, 34 * k, lambda t: 1.25 - 0.3 * t)
    w.part = "hand"
    for a in range(3):
        for b in range(-1, 2):
            for e in (-1, 1):
                w.plate(p((14 + 27 * a) * k, 27 * b * k, 15 * e * k), s * e, f, (25 * k, 10, 25 * k), skin_)
    for b in range(4):
        y = (-36 + 24 * b) * k
        limb(w, [p(90 * k, y, 0), p(128 * k, y - 3 * k, -6 * k), p(150 * k, y - 6 * k, -28 * k), p(136 * k, y - 8 * k, -50 * k)], 11 * k, skin_, 20 * k)
    limb(w, [p(30 * k, 44 * k, 0), p(66 * k, 74 * k, -8 * k), p(104 * k, 76 * k, -20 * k)], 13 * k, skin_, 21 * k)


def crowd(w):
    """They had all stopped crying."""
    for x, z, k, coat, arms in ((-330, 470, 1.9, JADE, ((0.4, 1.9), (0.4, 1.9))), (-210, 560, 1.7, JADE, ((0.4, 1.8), (0.4, -0.6))), (330, 520, 1.9, GOLD, ((0.5, 1.9), (0.5, 1.9)))):
        w.part = "person"
        foot = np.array([x, -560.0, z])
        person(w, foot, UP, W.unit(np.array([-x * 0.3, 0, -300.0])), coat, W.BLUE, k, arms=arms)
        ball(w, foot + UP * 96 * k, 14 * k, UP, GOLD if coat != GOLD else JADE, 18, 7, skip=lambda o: o[1] < 0, tall=0.8)
    for x, z, k, coat in ((-300, -470, 1.8, RUBY), (-420, -400, 1.6, RUBY), (380, -430, 1.8, RUBY)):
        w.part = "person"
        foot = np.array([x, -500.0, z])
        person(w, foot, UP, W.unit(np.array([-x * 0.3, 0, 300.0])), coat, W.BLUE, k, arms=((0.4, 1.9), (0.4, 1.9)))
        ball(w, foot + UP * 96 * k, 14 * k, UP, JADE, 18, 7, skip=lambda o: o[1] < 0, tall=0.8)
    w.part = "track"
    for z in range(-620, 760, 76):
        p = np.array([0, -640.0, z])
        if W.unit(p) @ Z < 0.80:
            w.plate(p + (OUT if z < -60 else 0), UP, X, (34, 20, 260), W.BLUE)
            for e in (-1, 1):
                w.plate(p + UP * 24 + X * 78 * e + (OUT if z < -60 else 0), UP, Z, (16, 18, 71), GOLD)


def mountain(w):
    w.part = "mountain"
    for d in W.fibonacci(1500):
        if d @ Z < 0.74 and math.hypot(d[0], d[1]) > 0.70:
            w.plate(d * 1140, d, line(d, 0.15), (86, 16, 92), W.BLUE)


def build(w):
    hand(w, np.array([800.0, 60, 330]), W.unit(-X * 0.35 - Z), UP, JADE, GOLD, 1.25)
    hand(w, np.array([740.0, 74, -30]), W.unit(X * 0.35 + Z), UP, RUBY, W.BLUE, 1.25)
    crowd(w)
    wheel(w, -96, OUT, 1, RUBY, 1)
    bore(w)
    mountain(w)
    w.part = "floor"
    floor(w, Z, FLOOR, lambda d: (JADE if d[2] > 0.06 and math.sin(9 * d[2] * 3.2) > 0.72 else RUBY if d[2] < -0.06 and math.sin(-9 * d[2] * 3.2) > 0.72 else GOLD if abs(d[2]) < 0.06 else None))
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hand", "arm", "person", "tooth", "spoke", "wheel", "ours", "theirs")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Basalt", "membrane": "Terminus", "cytoplasm": ("Digdeep", "layers"), "sky": "Tube"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Flittermouse", "element": "Charge", "count": 4},
    {"species": "Swift", "element": "Space", "count": 4},
    {"species": "Moth", "element": "Mass", "count": 3},
]
HIVES = []
