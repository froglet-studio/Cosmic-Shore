"""The garden of a very small man in the south of Florida, by lantern light, in about 1930."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "onlyatnight"
SEED = 5224
NAME = "He Would Only Do It When You Had Gone"
DESCRIPTION = "She was sixteen, and the day before the wedding she said that she would rather not. So he went a long way away. He was five feet tall and he weighed about as much as a big dog, and he began to cut up the ground. It is all old coral there. He cut a block as heavy as a lorry and stood it on its end. Then he did another one. He did that for twenty-eight years, and he did it all on his own, with a lantern, and if anybody came to watch he stopped and sat down and waited for them to go home. There is a gate that weighs nine tons, and you can push it open with one finger. There is a table in the shape of a heart. There is a bed, and a bath, and a small chair for a child, and a telescope made out of stone, and the Moon, and Saturn. When he did not like his neighbours he put the whole thing on a truck and moved it ten miles. Some boys once hid and watched, and they said that the stones went up like balloons. People asked him how he did it. He said that it was not difficult if you knew how. He had it all ready, every day, in case she came. Somebody did ask her, in the end, and she said that she was not interested. The core is the last one. He is just putting it up."
ORIGIN = {
    "maker": "somebody who had been told no",
    "today": "if you want to know how it is done then he will wait until you have gone",
    "needs": "a garden at night with a high wall round it made of enormous stones, each one standing on its end, a ball of old coral as big as a house hanging from a chain, under three long poles tied together at the top, a very small man in a jacket holding the other end of the chain with one hand, a lantern, a table in the shape of a heart with a flower growing out of the middle, two rocking chairs made of stone, one much smaller, a bath, a crescent moon and a stone planet with a ring round it standing up on the wall, a gate as thick as a car that has swung half open, and three boys' heads looking over the top, with their mouths open",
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


def coral(w):
    r = np.random.default_rng(9); holes = [W.unit(r.normal(size=3)) for _ in range(46)]
    def skin_(x, y, d):
        m = max(float(d @ h) for h in holes)
        if m > 0.9955:
            return RUBY
        if m > 0.985:
            return JADE
        return GOLD
    w.part = "old coral"
    coat(w, skin_, 2450, 490)
    w.part = "shell that got stuck in it"
    for q, h in enumerate(holes[:30]):
        e1 = W.unit(np.cross(h, UP + X * 0.1)); e2 = np.cross(h, e1)
        if q % 2:
            for i in range(9):
                g = math.tau * i / 9; o = e1 * math.cos(g) + e2 * math.sin(g); w.plate(h * 520 + o * 44, W.unit(h + o * 0.5), o, (24, 20, 40), W.BLUE)
        else:
            for i in range(11):
                g = 0.7 * i; R = 10 + 4.4 * i; o = e1 * math.cos(g) + e2 * math.sin(g); w.plate(h * (532 - i) + o * R, h, np.cross(h, o), (17, 26, 0.7 * R * 0.9 + 8), W.BLUE)
    w.part = "chain round it"
    for k in range(40):
        g = math.tau * k / 40
        for e in (-1, 1):
            o = W.unit(UP * math.cos(g) + W.unit(X + Z * 0.55 * e) * math.sin(g)); t = W.unit(np.cross(W.unit(np.cross(UP, X + Z * 0.55 * e)), o)); w.plate(o * 524, o if k % 2 else W.unit(np.cross(o, t)), t, (40 if k % 2 else 22, 22, 74), RUBY)


def poles(w):
    w.part = "pole"
    T = np.array([0.0, 960.0, 40.0]); feet = [np.array([-690.0, FL, 330.0]), np.array([690.0, FL, 330.0]), np.array([0.0, FL, -790.0])]
    for f in feet:
        w.rod([f, T + W.unit((f - T) * np.array([1, 0, 1])) * 40], 52, 52, 92, JADE, normal=W.unit(np.cross(UP, f - T)))
    w.part = "rope round the top"
    for j in range(4):
        w.ring(T - UP * (20 + 24 * j), UP, 74 + 7 * j, 21, 20, 15, GOLD)
    w.part = "chain going up"
    for i in range(8):
        w.plate(np.array([0.0, 548 + 42.0 * i, 20.0]), X if i % 2 else Z, UP, (34, 14, 50), RUBY)
    w.part = "end of the chain"
    a, b = np.array([60.0, 860.0, 60.0]), np.array([-372.0, -470.0, 672.0])
    for i in range(27):
        t = i / 26; c = a + (b - a) * t + W.unit(np.array([-0.5, 0, 0.8])) * 190 * math.sin(math.pi * t)
        if float(np.linalg.norm(c)) > 545:
            w.plate(c, X if i % 2 else Z, W.unit(b - a), (26, 11, 46), GOLD)


def wall_(w):
    r = np.random.default_rng(4); n = 25; w.part = "stone standing on its end"
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.74:
            continue
        if k == 15:
            continue
        o = on_(a, 0, 1); s = np.cross(UP, o); h = 560 + 70 * ((k * 5) % 4); W2 = math.tau * 820 / n * 0.94
        for j in range(int(h / 84)):
            for i in (-1, 0, 1):
                w.plate(on_(a, FL + 42 + 84 * j, 830 + 10 * r.random()) + s * i * W2 / 3, W.unit(o + r.normal(size=3) * 0.06), UP, (W2 / 3 * 0.96, 58, 80), W.BLUE if r.random() < 0.88 else JADE)
        if k in (8, 11, 20, 22):
            w.part = "boy looking over"
            c = on_(a, FL + h + 44, 800); ball(w, c, 44, UP, GOLD, 22, 13)
            for e in (-1, 1):
                w.plate(c - o * 48 + s * 15 * e + UP * 8, o, UP, (12, 10, 16), RUBY); w.plate(c - o * 34 + s * 66 * e - UP * 34, UP, o, (32, 18, 50), GOLD)
            w.plate(c - o * 50 - UP * 16, o, UP, (18, 12, 24), RUBY); w.plate(c + UP * 42, UP, o, (70, 20, 76), JADE); w.part = "stone standing on its end"
    w.part = "gate that opens with one finger"
    a = math.tau * 15.5 / n; o = on_(a, 0, 1); s = np.cross(UP, o); v = W.unit(s + o * 1.2); c = on_(a, 0, 800)
    for j in range(6):
        for i in (-1, 0, 1):
            w.plate(np.array([c[0], FL + 44 + 84 * j, c[2]]) + v * 72 * i, W.unit(np.cross(UP, v)), UP, (68, 74, 80), GOLD)
    w.part = "Moon made of stone"
    c = np.array([-560.0, 300.0, -560.0]); n_ = W.unit(-c * np.array([1, 0.3, 1])); s = W.unit(np.cross(UP, n_)); u = np.cross(n_, s)
    for i in range(22):
        g = 0.75 + (math.tau - 1.5) * i / 21; wd = 92 * math.sin(math.pi * (i + 0.6) / 22.2); v = s * math.cos(g) + u * math.sin(g); w.plate(c + v * (156 - wd / 2 + 30), n_, np.cross(n_, v), (max(16, wd), 46, 40), GOLD)
    w.part = "Saturn made of stone"
    c = np.array([600.0, 330.0, -500.0]); ball(w, c, 104, UP, GOLD, 38, 24); w.ring(c, W.unit(UP + X * 0.35), 176, 22, 58, 26, JADE)
    w.part = "stone that it stands on"
    for x, z, y in ((-560.0, -560.0, 118.0), (600.0, -500.0, 190.0)):
        for j in range(3):
            w.plate(np.array([x, y - 78 * j, z]), W.unit(np.array([x, 0, z])), UP, (110, 90, 74), W.BLUE)


def garden(w):
    r = np.random.default_rng(6); w.part = "grass"
    for R in range(60, 790, 76):
        m = max(6, int(math.tau * R / 90))
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 76) % 2)) / m; w.plate(on_(a, FL - 14 + 8 * r.random(), R), W.unit(UP + r.normal(size=3) * 0.05), on_(a, 0, 1), (math.tau * R / m * 0.94, 18, 70), W.BLUE)
    w.part = "table like a heart"
    c = np.array([360.0, FL + 118, 640.0]); ins = lambda u, v: (u * u + v * v - 1) ** 3 - u * u * v ** 3 < 0
    for i in range(-6, 7):
        for j in range(-6, 7):
            if ins(i / 5.0, j / 5.0 + 0.1):
                w.plate(c + np.array([27.0 * i, 0, -27.0 * j]), UP, X, (26, 34, 26), RUBY)
    for j in range(2):
        w.plate(c - UP * (46 + 52 * j), X, UP, (74, 74, 50), W.BLUE)
    for i in range(4):
        w.plate(c + UP * (34 + 30 * i), X, UP, (10, 10, 29), JADE)
    for i in range(7):
        g = math.tau * i / 7; w.plate(c + UP * 158 + on_(g, 8, 26), W.unit(UP + on_(g, 0, -0.5)), on_(g, 0, 1), (20, 9, 36), GOLD)
    w.part = "rocking chair made of stone"
    for x, z, k, g in ((640.0, 420.0, 1.0, 2.6), (560.0, 640.0, 0.58, 2.4)):
        c = np.array([x, FL, z]); f = on_(g, 0, 1); s = np.cross(UP, f)
        for i in (-1, 0, 1):
            w.plate(c + UP * 74 * k + s * 40 * i * k, UP, f, (38 * k, 30 * k, 118 * k), W.BLUE)
            for j in range(3):
                w.plate(c + UP * (112 + 52 * j) * k - f * (66 + 12 * j) * k + s * 40 * i * k, W.unit(f + UP * 0.22), UP, (38 * k, 26 * k, 49 * k), W.BLUE)
        for e in (-1, 1):
            for i in range(-3, 4):
                w.plate(c + s * 54 * e * k + f * 34 * i * k + UP * (18 + 3.4 * i * i) * k, W.unit(UP - f * 0.2 * i), f, (24 * k, 22 * k, 33 * k), JADE)
    w.part = "bath made of stone"
    c = np.array([-640.0, FL, 360.0]); w.ring(c + UP * 46, UP, 98, 84, 30, 18, W.BLUE)
    for i in range(7):
        g = math.tau * i / 7; w.plate(c + UP * 62 + on_(g, 0, 46), UP, on_(g, 0, 1), (36, 8, 52), JADE)
    w.part = "very small man"
    p, f, u, s = man(w, np.array([-330.0, FL, 700.0]), W.unit(np.array([0.5, 0, -0.7])), RUBY, 0.70, GOLD, ((0.35, 0.55), (0.3, -1.1)), JADE); w.plate(p(0, 338, 0), u, f, (58, 12, 72), JADE)
    w.part = "lantern"
    c = np.array([-120.0, FL + 40, 760.0])
    for i in range(6):
        g = math.tau * i / 6; w.plate(c + on_(g, 0, 26), on_(g, 0, 1), UP, (26, 8, 56), GOLD)
    w.plate(c + UP * 36, UP, X, (58, 12, 58), RUBY); w.plate(c - UP * 34, UP, X, (58, 10, 58), RUBY); w.ring(c + UP * 62, Z, 20, 8, 7, 8, JADE)


def build(w):
    coral(w)
    poles(w)
    wall_(w)
    garden(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "old coral", "shell that got stuck in it", "chain round it", "pole", "rope round the top", "chain going up", "end of the chain", "stone standing on its end", "boy looking over", "gate that opens with one finger", "Moon made of stone", "Saturn made of stone", "stone that it stands on", "grass", "table like a heart", "rocking chair made of stone", "bath made of stone", "very small man", "lantern")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rootball", "membrane": "Paperdragon", "cytoplasm": ("Procession", "layers"), "sky": "Candlelight"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Firefly", "element": "Mass", "count": 4},
    {"species": "Theraphosa", "element": "Time", "count": 3},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Nightjar", "element": "Space", "count": 4},
]
HIVES = []
