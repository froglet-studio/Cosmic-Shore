"""A tunnel in a salt mine, where the walls look like the inside of a jar of paint that somebody stirred."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, turned, angle, line

KEY = "straightthrough"
SEED = 3251
NAME = "He Drove Straight Through It"
DESCRIPTION = "There is a machine with teeth on the front. It is as big as a bus, and it goes through the salt in the dark, and he sits on it and eats a sandwich. He is after the red. It is good for turnips. He was looking out for the red, and he had gone about half a mile, and he stopped to change a tooth. He got down, and he turned round, and he put his lamp up. It was all over the walls. It had gone round, and round again, and folded up on itself and come out of its own middle, orange and white and purple, for the whole of the way that he had come. It was a sea once. It had lain flat, one summer on top of another. Then something had leaned on it, ever so slowly, for longer than there have been fish. He did not say much when he got home. He said that they had got the wallpaper in."
ORIGIN = {
    "maker": "a sea that dried up, a very slow push, and a man with a lamp",
    "today": "you can go right through the middle of a thing and only see it when you stop",
    "needs": "broad bands of colour that curl up into great whorls all over the walls and fold back on themselves, grooves from the teeth of a digging machine across them, and the machine with its round head at the end",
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

SPIN = [(W.unit(np.array(p, float)), k, r) for p, k, r in (((0.86, 0.34, 0.20), 7.5, 0.52), ((-0.80, 0.10, 0.36), -8.0, 0.56), ((-0.42, 0.74, -0.42), 7.0, 0.50), ((0.48, -0.62, 0.30), -7.0, 0.50), ((0.30, 0.42, -0.85), -7.5, 0.48),
                                                            ((-0.52, -0.50, -0.66), 8.0, 0.52), ((0.86, -0.26, -0.48), 7.0, 0.45), ((-0.42, -0.86, 0.30), 7.0, 0.42), ((0.18, 0.92, 0.36), -7.0, 0.42))]


def stir(d):
    """Something had leaned on it, ever so slowly."""
    for m, k, r in SPIN:
        a = angle(d, m)
        if a < r:
            f = k * (1 - a / r) ** 2
            c, s = math.cos(f), math.sin(f)
            d = d * c + np.cross(m, d) * s + m * (m @ d) * (1 - c)
    return d


def layer(d):
    q = stir(d)
    return 9.5 * q[1] + 0.9 * math.sin(3 * q[0]) + 0.5 * math.sin(5 * q[2])


BANDS = (W.BLUE, W.BLUE, GOLD, W.BLUE, RUBY, RUBY, W.BLUE, JADE)


def walls(w):
    w.part = "salt"
    for d in W.fibonacci(6200):
        if d @ Z > 0.80 or d @ -Z > 0.955:
            continue
        v = layer(d)
        a, b = W.tangent_pair(d)
        g = a * (layer(W.unit(d + a * 0.012)) - v) + b * (layer(W.unit(d + b * 0.012)) - v)
        go = np.cross(d, W.unit(g)) if np.linalg.norm(g) > 1e-6 else a
        team = BANDS[int(math.floor(v * 1.35)) % 8]
        w.plate(d * (1118 - (22 if team != W.BLUE else 0)), d, go, (40, 18, 58), team)


def machine(w):
    """He is after the red. It is good for turnips."""
    w.part = "machine"
    c = np.array([-470.0, -470.0, 560.0])
    go = W.unit(np.array([-0.72, -0.10, -0.40]))
    p, f, u, s = loose(c, UP, go)
    for j, (r, n, team) in enumerate(((26, 6, GOLD), (62, 12, W.BLUE), (100, 18, RUBY), (138, 24, GOLD))):
        for k in range(n):
            t = math.tau * k / n
            o = u * math.cos(t) + s * math.sin(t)
            w.plate(p(150 - 14 * j, 60, 0) + o * r, W.unit(f + o * 0.18 * j), np.cross(f, o), (33, 16, math.tau * r / n * 0.88), team)
            if j and k % 3 == 0:
                w.plate(p(178 - 14 * j, 60, 0) + o * r, o, f, (13, 11, 32), JADE)
    box(w, p(20, 60, 0), f, s, u, (200, 170, 120), GOLD)
    box(w, p(-40, 150, 0), f, s, u, (90, 100, 66), W.BLUE)
    for e in (-1, 1):
        for k in range(16):
            t = math.tau * k / 16
            w.plate(p(20 + 104 * math.cos(t), -26 + 36 * math.sin(t), 112 * e), W.unit(f * math.cos(t) * 0.5 + u * math.sin(t)), W.unit(-f * math.sin(t) + u * 0.35 * math.cos(t)), (44, 12, 30), RUBY if k % 2 else W.BLUE)
    w.part = "man"
    person(w, p(-200, -40, 20), UP, W.unit(Z * 0.7 - X * 0.5), JADE, k=1.5, arms=((1.0, 1.7), (0.4, -0.6)))
    w.part = "lamp"
    ball(w, p(-200, 130, 20) + W.unit(Z * 0.7 - X * 0.5) * 50, 18, UP, GOLD, 15, 7)


def build(w):
    machine(w)
    walls(w)
    w.part = "groove"                                           # from the teeth
    for i in range(-5, 6):
        z = 170 * i - 60
        for k in range(40):
            f = math.tau * k / 40
            o = X * math.cos(f) + UP * math.sin(f)
            r = math.sqrt(max(0, 1062 ** 2 - z * z))
            p = o * r + Z * z
            if r > 480 and p[2] < 700 and k % 4 != i % 4:
                w.plate(p, o, np.cross(Z, o), (15, 10, 100), W.BLUE)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: (None, GOLD, None, RUBY, None, JADE)[int(math.floor(1.0 * layer(W.unit(d + UP * 0.3)))) % 6])
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.45, 0.35)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 1040, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "lamp", "man", "machine")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Terminus", "cytoplasm": ("Salt", "streams"), "sky": "Cavemouth"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Flittermouse", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Olm", "element": "Space", "count": 3},
    {"species": "Weaver", "element": "Mass", "count": 3},
]
HIVES = []
