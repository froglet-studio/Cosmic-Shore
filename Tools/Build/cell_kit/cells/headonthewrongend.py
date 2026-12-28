"""A desert in the west of America, in 1877, with two camps in it that are not speaking."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "headonthewrongend"
SEED = 5265
NAME = "They Put the Head on the Wrong End"
DESCRIPTION = "There were two professors and they had been friends. Then one of them put together a sea monster, all in one go, thirty-five bones of neck, and showed it to everybody, and the other one walked round it and said, that is the tail. You have put its head on its tail. So they asked a third man, and he did not say anything, he just picked up the head and walked down to the other end with it. That was it. They did not speak for thirty years. They went out west and dug as fast as they could. They stole each other's diggers. They stole a whole train of bones. If one of them had to leave a hole then he blew it up, so that the other one could not have it. They named the same animal twenty-two times. When they had finished there had been nine dinosaurs, and now there were a hundred and forty-two, and neither of them had any money. One of them left his own head to science so that they could measure it and see who was cleverer. The other one would not do it. The core is the hill it came out of. The monster goes most of the way round. Have a look at which end the head is on."
ORIGIN = {
    "maker": "two professors and one mistake",
    "today": "if somebody has to tell you that it is the wrong way round then say thank you",
    "needs": "a round hill of rock in stripes with the bones of a sea monster going round it, a long long neck and four paddles and a short tail, and the head is on the tail, a man in a tall hat pointing at one end, a man in a round hat pointing at the other end, another man walking off with a skull under his arm, two camps of tents that face away from each other with a flag each, holes with bones in, a big leg bone with somebody standing next to it to show how big, crates, a railway wagon loaded with bones, dynamite with the string lit, a spy behind a rock, and cliffs in stripes all the way round",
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



FL = -570.0


def hill(w):
    w.part = "hill in stripes"
    coat(w, lambda x, y, d: RUBY if math.sin(y * 21 + 1.2 * math.sin(3 * x)) > 0.80 else W.BLUE, 1000, 482, size=(46, 18, 72), along=lambda d: np.cross(UP, d) + 1e-3 * X)


def path(t):
    """where the backbone runs, t from the end of the neck (0) to the end of the tail (1): three quarters of the way round the hill, with the ribs on the side that you see first"""
    a = -2.62 + 4.7 * t; y = 360 - 440 * t + 40 * math.sin(9 * t); r = 566
    h = math.sqrt(max(1, r * r - y * y)); return on_(a, y, h)


def monster(w):
    n = 84; w.part = "backbone"
    for i in range(n):
        t = i / (n - 1); p = path(t); d = W.unit(path(min(1, t + 0.004)) - path(max(0, t - 0.004))); o = W.unit(p); body = math.exp(-((t - 0.74) / 0.11) ** 2); k = 0.72 + 0.95 * body
        w.plate(p, o, d, (32 * k, 30 * k, 33), GOLD); w.plate(p + o * 28 * k, d, o, (12, 14, 34 * k), GOLD)
        s = np.cross(d, o)
        for e in (-1, 1):
            w.plate(p + s * 26 * k * e, o, W.unit(s * e - d * 0.4), (11, 12, 30 * k), GOLD)
        if body > 0.30 and i % 2 == 0:
            w.part = "rib"
            for e in (-1, 1):
                L = 215 * body; Q = [p + s * 20 * e]
                for q in range(1, 5):
                    x = W.unit(p + s * e * L * q / 4 * 1.05); Q.append(x * (570 + 44 * math.sin(math.pi * q / 4.4)))
                w.rod(Q, 16, 15, 36, GOLD, normal=o, taper=lambda u: 1.1 - 0.5 * u)
            w.part = "backbone"
    w.part = "paddle"
    for t in (0.65, 0.84):
        p = path(t); d = W.unit(path(t + 0.004) - path(t - 0.004)); o = W.unit(p); s = np.cross(d, o)
        for e in (-1, 1):
            for q in range(4):
                for j in range(6):
                    x = W.unit(p + s * e * (205 + 36 * j) + d * ((q - 1.5) * (17 + 3 * j) + 9 * j)); w.plate(x * 580, x, W.unit(s * e + d * (0.3 + 0.12 * (q - 1.5))), (20, 15, 33 - 2 * j), GOLD)
    w.part = "head on the wrong end"
    p = path(1.0); d = W.unit(path(1.0) - path(0.985)); o = W.unit(p); s = np.cross(d, o); skull(w, p + d * 74 + o * 20, d, o, s, 1.45, JADE)


def skull(w, c, d, o, s, k, team):
    for e in (-1, 1):
        w.rod([c - d * 56 * k + s * 40 * e * k + o * 12 * k, c + s * 46 * e * k + o * 12 * k, c + d * 66 * k + s * 26 * e * k + o * 6 * k, c + d * 128 * k + s * 6 * e * k], 24 * k, 20 * k, 34, team, normal=o); w.rod([c - d * 50 * k + s * 40 * e * k - o * 26 * k, c + d * 56 * k + s * 26 * e * k - o * 34 * k, c + d * 114 * k + s * 7 * e * k - o * 26 * k], 15 * k, 17 * k, 34, team, normal=o); w.ring(c - d * 4 * k + s * 24 * e * k + o * 34 * k, W.unit(o + s * 0.5 * e), 19 * k, 13 * k, 10 * k, 9, RUBY)
        for q in range(6):
            x = c + d * (14 + 17 * q) * k + s * (45 - 6.5 * q) * e * k; w.plate(x - o * 9 * k, d, W.unit(o - s * e * 0.3), (8 * k, 9 * k, 25 * k), W.BLUE)
    for q in range(4):
        w.plate(c + d * (-40 + 32 * q) * k + o * 30 * k, o, d, ((38 - 7 * q) * k, 14 * k, 30 * k), team)


def professors(w):
    w.part = "professor in a tall hat"; c = np.array([330.0, FL + 6, 700.0]); f = W.unit(np.array([-0.5, 0, 0.6])); man(w, c, f, RUBY, 1.0, GOLD, ((0.1, 1.1), (0.4, -0.5)), W.BLUE); w.ring(c + UP * 246, UP, 29, 74, 12, 10, RUBY); w.plate(c + UP * 212, UP, f, (86, 11, 86), RUBY); w.plate(c + UP * 284, UP, f, (50, 10, 50), RUBY)
    w.part = "professor in a round hat"; c = np.array([-350.0, FL + 6, 690.0]); f = W.unit(np.array([0.5, 0, 0.6])); man(w, c, f, JADE, 1.0, GOLD, ((0.4, -0.5), (0.1, 1.1)), W.BLUE); w.plate(c + UP * 212, UP, f, (92, 11, 92), JADE); w.ring(c + UP * 230, UP, 33, 28, 12, 10, JADE); w.plate(c + UP * 246, UP, f, (54, 11, 54), JADE)
    w.part = "man who is walking off with the skull"; c = np.array([20.0, FL + 6, 800.0]); f = W.unit(np.array([1.0, 0, 0.3])); s = np.cross(UP, f); man(w, c, f, GOLD, 0.72, JADE, ((0.7, -0.2), (0.4, -0.4)), RUBY); skull(w, c + f * 30 + UP * 92 - s * 44, f, UP, s, 0.52, W.BLUE)


def camps(w):
    r = np.random.default_rng(1877)
    for e, T in ((1, RUBY), (-1, JADE)):
        for i, (x, z) in enumerate(((610, 520), (740, 300), (800, 40), (770, -230))):
            w.part = "tent"; c = np.array([float(x) * e, FL + 4, float(z)]); f = W.unit(np.array([float(e), 0.0, 0.35])); s = np.cross(UP, f)
            for q in (-1, 1):
                for j in range(2):
                    for k in range(3):
                        w.plate(c + s * q * (66 - 44 * j) + UP * (34 + 58 * j) + f * (-58 + 58 * k), W.unit(s * q * 0.85 + UP * 0.62), f, (72, 11, 56), T if k % 2 == 0 else W.BLUE)
            if i == 0:
                w.part = "flag"; w.rod([c + UP * 124, c + UP * 300], 11, 11, 50, GOLD, normal=f)
                for q in range(4):
                    w.plate(c + UP * (270 + 6 * math.sin(q * 1.7)) + s * e * (22 + 30 * q), f, s, (54, 8, 29), T)
        w.part = "crate of bones"
        for i in range(5):
            c = np.array([(470.0 + 66 * (i % 3)) * e, FL + 32 + 60 * (i // 3), 330.0]); w.plate(c, UP, X, (56, 56, 56), GOLD if i % 2 else W.BLUE)
            for q in range(2):
                w.plate(c + UP * 38 + X * (-12 + 24 * q), W.unit(UP + X * 0.4), W.unit(Z + X * 0.5 * (-1) ** q), (11, 11, 72), W.BLUE if i % 2 else GOLD)
    w.part = "leg bone, and somebody to show how big"; c = np.array([-150.0, FL + 4, 620.0]); w.rod([c, c + UP * 215], 42, 38, 44, GOLD, normal=Z, taper=lambda t: 1.35 - 1.3 * t * (1 - t) * 2.0)
    for e in (-1, 1):
        ball(w, c + X * 25 * e + UP * 234, 30, UP, GOLD, 16, 13); ball(w, c + X * 23 * e + UP * 12, 25, UP, GOLD, 14, 12)
    man(w, c + X * 96, Z, JADE, 0.62, GOLD, ((0.1, -0.9), (0.1, 1.0)), RUBY)
    w.part = "dynamite with the string lit"; c = np.array([190.0, FL + 6, 640.0])
    for q in range(7):
        o = on_(q * 1.0472, 0, 19) if q < 6 else UP * 0; w.ring(c + o + UP * 42, UP, 8, 74, 7, 6, RUBY)
    w.ring(c + UP * 42, UP, 33, 13, 8, 10, GOLD); P = [c + UP * 82, c + UP * 118 + X * 26, c + UP * 92 + X * 72, c + UP * 34 + X * 96, c + UP * 8 + X * 150 + Z * 40]; w.rod(P, 8, 8, 24, W.BLUE, normal=Z)
    for q in range(8):
        g = q * math.pi / 4; w.plate(P[-1] + (X * math.cos(g) + UP * math.sin(g)) * 21 + UP * 14, Z, X * math.cos(g) + UP * math.sin(g), (8, 8, 28), GOLD)
    w.part = "railway wagon of bones"; c = np.array([0.0, FL + 6, -720.0])
    for i in range(-6, 7):
        for z in (-26, 26):
            w.plate(c + X * 92 * i + Z * z, UP, X, (10, 12, 88), W.BLUE)
        w.plate(c + X * 92 * i - UP * 9, UP, Z, (22, 9, 92), GOLD)
    for i in range(4):
        b = c + X * (-330 + 220 * i) + UP * 62
        for e in (-1, 1):
            w.plate(b + Z * 40 * e, Z, X, (54, 11, 184), JADE)
            for q in (-1, 1):
                w.ring(b + X * 58 * q + Z * 34 * e - UP * 42, Z, 18, 12, 9, 9, W.BLUE)
        for q in range(8):
            w.plate(b + X * (-70 + 20 * q) + UP * (40 + 12 * (q % 3)), W.unit(r.normal(size=3)), W.unit(X * r.normal() + UP * 0.6 + Z * r.normal()), (16, 16, 84), GOLD)
    w.part = "spy behind a rock"; c = np.array([500.0, FL + 6, 720.0])
    for q in range(7):
        d = W.unit(np.array([math.cos(q * 0.9), 0.7, math.sin(q * 0.9)])); w.plate(c + d * np.array([58, 52, 58]) + UP * 6, d, np.cross(d, UP), (66, 24, 62), W.BLUE)
    man(w, c + np.array([26.0, 10, -52.0]), W.unit(np.array([-0.6, 0, 0.6])), JADE, 0.62, GOLD, ((0.5, 0.3), (0.5, 0.3)), W.BLUE)


def desert(w):
    r = np.random.default_rng(142); w.part = "sand"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 106.0 * i + 53 * (j % 2), 106.0 * j
            if x * x + z * z < 900 ** 2:
                w.plate(np.array([x, FL - 10 + 8 * math.sin(i * 1.1 + j * 0.7), z]), W.unit(np.array([0.08 * math.cos(i * 1.1), 1, 0.08 * math.sin(j)])), Z, (101, 18, 101), W.BLUE)
    w.part = "cliff"; n = 30
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        if math.sin(a) > 0.74:
            continue
        H = 4 + int(3 * abs(math.sin(i * 0.9)) + 2 * abs(math.sin(i * 2.3)))
        for j in range(H):
            y = FL + 50 + 92 * j; R = min(1000 - 9 * (j % 2) + 5 * j, math.sqrt(1140 ** 2 - (abs(y) + 48) ** 2)); w.plate(on_(a, y, R), on_(a + 0.10 * math.sin(i * 1.7 + j), 0.08, 1), on_(a + 1.5708, 0, 1), (88, 30, math.tau * R / n * 0.97), (JADE if i % 3 == 0 else RUBY) if j % 4 == 2 else W.BLUE)


def build(w):
    monster(w)
    hill(w)
    professors(w)
    camps(w)
    desert(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hill in stripes", "backbone", "rib", "paddle", "head on the wrong end", "professor in a tall hat", "professor in a round hat", "man who is walking off with the skull", "tent", "flag", "crate of bones", "leg bone, and somebody to show how big", "dynamite with the string lit", "railway wagon of bones", "spy behind a rock", "sand", "cliff")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Campfires", "membrane": "Wagontrain", "cytoplasm": ("Mirage", "streams"), "sky": "Horizon"}
FLORA = [
    {"species": "Cycad", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Cooksonia", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.48},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Archimedes", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.45},
]
FAUNA = [
    {"species": "Plesiosaur", "element": "Mass", "count": 2},
    {"species": "Ichthyosaur", "element": "Time", "count": 4},
    {"species": "Ammon", "element": "Charge", "count": 4},
    {"species": "Trilobite", "element": "Space", "count": 2},
]
HIVES = []
