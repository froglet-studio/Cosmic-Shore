"""The square outside Shibuya station in Tokyo, any afternoon between 1925 and 1935."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "sametrainnineyears"
SEED = 5273
NAME = "He Was There to Meet the Three O'Clock"
DESCRIPTION = "There was a professor who went to work on the train, and he had a dog, and every afternoon the dog walked to the station by himself and met him, and they went home together. This went on for a year and a bit. Then one day in May the professor died at work, in the middle of a lesson. The dog went to the station. There were a great many people and he looked at all of them. He went again the next day. He went on the day after that. They found him another home, and he was very polite about it, and at three o'clock he went to the station. The man on the gate did not like it, and then after a few years he did, and he put some water down. The man with the chicken sticks always had one left over. Somebody wrote it in the newspaper, and then everybody knew what he was called, and people brought their children. He went for nine years, nine months and fifteen days. That is about seven thousand trains, there are two in an afternoon. There is a statue of him now, in the same place, and it is where everybody in Tokyo says that they will meet. The core is him. One of his ears went down when he got old. He is not looking at you. He is looking at the door behind you."
ORIGIN = {
    "maker": "a professor who was always on that train",
    "today": "if somebody is waiting for you then go straight home",
    "needs": "a square outside a railway station in the snow, with a big clock that says three, two trains going round on a high line on brick arches, steam, crowds of people with umbrellas and hats and nobody stopping, a gate with a man in a cap, a man selling chicken on sticks at a cart with a paper lamp, a bowl of water, telegraph poles, a cherry tree with nothing on it yet, paw marks in the snow that all go the same way, a tall man in a hat with a bag who is only a pale outline, and in the middle a dog with one ear up and one ear down",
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



FL = -580.0


def dog(w):
    F = lambda x, y, r: W.unit(np.array([x, y, math.sqrt(max(0.02, 1 - x * x - y * y))])) * r; w.part = "dog"
    def skin(x, y, d):
        if d[2] > 0.1 and ((abs(x) - 0.33) / 0.40) ** 2 + ((y + 0.32) / 0.36) ** 2 < 1:
            return W.BLUE
        if d[2] > 0.3 and abs(x) < 0.09 and y > -0.2 and y < 0.62:
            return W.BLUE
        return W.BLUE if y < -0.62 else GOLD
    coat(w, skin, 1150, 490, size=(44, 19, 68), along=lambda d: W.unit(np.array([0.0, -1.0, -0.4]) - d * float(d @ np.array([0.0, -1.0, -0.4])))); w.part = "ear that is up"
    for j in range(7):
        b = 230 * (1 - j / 7.3); c = np.array([-285.0 - 10 * j, 440 + 48 * j, 190.0]); w.plate(c, W.unit(np.array([-0.1, 0.1, 1])), X, (47, 44, b), GOLD); w.plate(c + np.array([0.0, -6, 34]), W.unit(np.array([-0.1, 0.1, 1])), X, (42, 18, b * 0.52), RUBY)
    w.part = "ear that went down"
    for j in range(7):
        b = 230 * (1 - j / 7.6); p = np.array([272.0 + 46 * j - 2.6 * j * j, 448 + 40 * j - 14 * j * j, 215.0 + 26 * j]); w.plate(p, W.unit(np.array([0.10 + 0.05 * j, 0.55, 0.8])), W.unit(np.array([0.80, 0.45 - 0.1 * j, -0.35])), (50, 34, b), GOLD)
    w.part = "muzzle"
    for j in range(5):
        r = 150 - 17 * j; w.ring(np.array([0.0, -128 - 6 * j, 484 + 40 * j]), Z, r, 40, 26, int(r / 9), W.BLUE)
    for d in W.fibonacci(26):
        if d[2] > 0.25:
            w.plate(np.array([0.0, -150, 658]) + d * np.array([76, 66, 18]), d, np.cross(UP, d) + 1e-3 * X, (36, 15, 40), W.BLUE)
    w.part = "nose"
    for i in range(3):
        for j in range(2):
            w.plate(np.array([-42.0 + 42 * i, -84 - 36 * j, 690 - 7 * abs(i - 1)]), W.unit(np.array([0.3 * (i - 1), 0.2 - 0.3 * j, 1])), X, (34, 32, 40 - 5 * j), RUBY)
    w.part = "mouth"
    for e in (-1, 1):
        w.rod([np.array([0.0, -146, 690]), np.array([10.0 * e, -178, 688]), np.array([66.0 * e, -204, 668]), np.array([112.0 * e, -188, 636])], 12, 13, 30, RUBY, normal=Z)
    w.part = "eye that is looking at the door behind you"
    for e in (-1, 1):
        c = W.unit(F(0.37 * e, 0.16, 1.0)); s = W.unit(np.cross(UP, c)); u = np.cross(c, s)
        for q in range(9):
            g = math.tau * q / 9; w.plate(c * 516 + s * math.cos(g) * 58 + u * math.sin(g) * 46, c, W.unit(-s * math.sin(g) * 58 + u * math.cos(g) * 46), (24, 19, 38), RUBY)
        w.plate(c * 520, c, u, (66, 22, 74), JADE); w.plate(c * 535 + u * 18 + s * 11, c, u, (19, 9, 19), W.BLUE); b = W.unit(F(0.33 * e, 0.42, 1.0)); w.plate(b * 520, b, W.unit(s * e + u * 0.25), (26, 22, 74), W.BLUE)


def line(w):
    """the railway: arches all the way round, and two trains on it"""
    n = 26; R = 890; T_ = -60.0; w.part = "brick arch"
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        if math.sin(a) > 0.80:
            continue
        s = on_(a + 1.5708, 0, 1); o = on_(a, 0, 1); L = math.tau * R / n; c = on_(a, 0, R)
        for j in range(4):
            w.plate(c + s * L * 0.5 + UP * (FL + 45 + 88 * j), o, UP, (54, 56, 85), RUBY if (i + j) % 3 == 0 else W.BLUE)
        for q in range(5):
            g = math.pi * (q + 0.5) / 5; w.plate(c + UP * (T_ - 132) + (s * math.cos(g) + UP * math.sin(g)) * 86, s * math.cos(g) + UP * math.sin(g), W.unit(-s * math.sin(g) + UP * math.cos(g)), (54, 20, 52), RUBY if q == 2 else W.BLUE)
        w.plate(c + UP * (T_ - 16), UP, s, (124, 22, L * 0.97), W.BLUE)
        for e in (-1, 1):
            w.plate(c + o * 27 * e + UP * (T_ + 1), UP, s, (10, 11, L * 0.97), JADE)
        if i % 3 == 0:
            w.part = "telegraph pole"; p = c - o * 78 + UP * T_; w.rod([p, p + UP * 200], 11, 11, 50, RUBY, normal=o)
            for q in range(2):
                w.plate(p + UP * (150 + 32 * q), o, s, (9, 9, 74), RUBY)
            w.part = "brick arch"
    for a0, T, U in ((0.66, JADE, GOLD), (-2.35, RUBY, JADE)):
        w.part = "train"; step = 0.128
        for i in range(7):
            a = a0 - step * i
            c = on_(a, T_ + 14, R); s = on_(a + 1.5708, 0, 1); o = on_(a, 0, 1); L = step * R * 0.93
            if i == 0:
                for q in range(5):
                    w.ring(c + s * (-L * 0.40 + 23 * q) + UP * 58, s, 36, 23, 21, 11, T)
                w.ring(c + s * L * 0.46 + UP * 58, s, 22, 13, 16, 9, GOLD); w.ring(c + s * L * 0.30 + UP * 116, UP, 12, 36, 9, 8, GOLD)
                for e in (-1, 1):
                    for q in range(3):
                        w.ring(c + o * 27 * e + s * (-34 + 32 * q) + UP * 16, o, 16, 11, 9, 9, GOLD)
                w.part = "steam"
                for q in range(9):
                    w.plate(c + s * (L * 0.30 - 30 * q) + UP * (152 + 15 * q + 10 * math.sin(q * 2)), on_(q, 0.4, 1), on_(q + 1.5708, 0.3, 1), (26 + 5 * q, 13, 32 + 5 * q), W.BLUE)
                w.part = "train"
            else:
                for e in (-1, 1):
                    w.plate(c + o * 40 * e + UP * 36, o, s, (42, 11, L), T); w.plate(c + o * 40 * e + UP * 90, o, s, (13, 11, L), T)
                    for q in range(4):
                        w.plate(c + o * 40 * e + s * (-39 + 26 * q) + UP * 70, o, UP, (18, 9, 24), U)
                w.plate(c + UP * 104, UP, s, (86, 13, L), W.BLUE)


def square(w):
    r = np.random.default_rng(1925); w.part = "snow in the square"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 101.0 * i, 101.0 * j + 50 * (i % 2)
            if x * x + z * z < 830 ** 2:
                w.plate(np.array([x, FL - 10, z]), W.unit(np.array([r.uniform(-0.04, 0.04), 1, r.uniform(-0.04, 0.04)])), Z, (97, 18, 97), W.BLUE)
    w.part = "paw mark"
    for i in range(17):
        t = i / 16; c = np.array([-420 + 560 * t + 14 * (-1) ** i, FL + 3, 850 - 330 * t + 70 * math.sin(3 * t)]); d = W.unit(np.array([1.0, 0, -0.55])); s = np.cross(UP, d); w.plate(c, UP, d, (15, 7, 17), RUBY)
        for q in (-1, 0, 1):
            w.plate(c + d * (17 - 3 * abs(q)) + s * 9 * q, UP, d, (7, 7, 9), RUBY)
    w.part = "person who is not stopping"
    P = ((-250, 700, 0.4), (-340, 610, 2.8), (120, 720, 0.1), (260, 830, 3.4), (420, 640, 2.4), (-520, 480, 0.8), (560, 430, 3.9), (-640, 250, 1.2), (660, 190, 4.4), (300, 600, 5.4), (-120, 860, 5.8), (-620, -200, 1.9), (600, -260, 5.0))
    for i, (x, z, a) in enumerate(P):
        T = (RUBY, JADE, GOLD, W.BLUE)[i % 4]; p = np.array([float(x), FL + 4, float(z)]); f = on_(a, 0, 1); man(w, p, f, T, 0.56, JADE if T != JADE else RUBY, ((0.4, -0.3), (0.5, 0.7)), RUBY if T != RUBY else W.BLUE); s = np.cross(UP, f)
        if i % 2 == 0:
            w.part = "umbrella"; h = p + UP * 182 + s * 20
            for q in range(8):
                g = q * math.pi / 4; o = on_(g, 0, 1); w.plate(h + o * 52 - UP * 10, W.unit(UP + o * 0.42), o, (34, 9, 46), (GOLD, RUBY, JADE)[(i // 2) % 3] if q % 2 else W.BLUE)
            w.rod([h - UP * 92, h], 7, 7, 40, GOLD, normal=f)
        else:
            w.plate(p + UP * 144, UP, f, (54, 9, 54), T)
        w.part = "person who is not stopping"
    w.part = "somebody who is not on the train"; c = np.array([20.0, FL + 6, 810.0]); f = -Z
    w.ring(c + UP * 190, f, 28, 14, 8, 12, W.BLUE); w.plate(c + UP * 216, UP, X, (30, 8, 92), W.BLUE); w.plate(c + UP * 234, f, X, (30, 8, 54), W.BLUE)
    for e in (-1, 1):
        w.rod([c + UP * 158 + X * 14 * e, c + UP * 146 + X * 44 * e, c + UP * 60 + X * 48 * e, c + UP * 4 + X * 30 * e], 9, 9, 36, W.BLUE, normal=f)
    w.plate(c + UP * 40 + X * 72, f, X, (38, 9, 54), W.BLUE)


def stall(w):
    w.part = "man who sells chicken on sticks"; c = np.array([450.0, FL + 4, 540.0]); f = W.unit(np.array([-0.6, 0, 0.7])); s = np.cross(UP, f)
    for e in (-1, 1):
        for q in (-1, 1):
            w.rod([c + s * 74 * e + f * 34 * q, c + s * 74 * e + f * 34 * q + UP * 190], 11, 11, 46, GOLD, normal=f)
    w.plate(c + UP * 78, UP, s, (80, 14, 162), JADE)
    for q in range(6):
        w.plate(c + UP * 200 + s * (-70 + 28 * q), W.unit(UP + f * 0.3), f, (26, 11, 114), RUBY if q % 2 else W.BLUE); w.plate(c + UP * 92 + s * (-60 + 24 * q) + f * 12, UP, f, (8, 8, 54), JADE); w.plate(c + UP * 98 + s * (-60 + 24 * q) + f * 18, UP, f, (15, 13, 26), RUBY)
    man(w, c - f * 62, f, JADE, 0.66, GOLD, ((0.8, 0.1), (0.8, 0.2)), RUBY); w.part = "paper lamp"
    for q in range(5):
        w.ring(c + s * 96 + f * 40 + UP * (120 + 17 * q), UP, (15, 23, 26, 23, 15)[q], 16, 9, 9, RUBY if q % 2 else GOLD)
    w.part = "bowl of water"; c = np.array([160.0, FL + 10, 640.0]); w.ring(c, UP, 30, 20, 11, 11, GOLD); w.plate(c - UP * 3, UP, X, (36, 8, 36), JADE)
    w.part = "gate with a man in a cap"; c = np.array([-470.0, FL + 4, 560.0]); f = W.unit(np.array([0.6, 0, 0.6])); s = np.cross(UP, f); man(w, c, f, JADE, 0.70, GOLD, ((0.2, 1.0), (0.4, -0.2)), JADE); w.plate(c + UP * 184, UP, f, (46, 17, 46), RUBY)
    for e in (-1, 1):
        for q in range(4):
            w.plate(c + s * e * (62 + 26 * q) + UP * 56, f, UP, (9, 10, 104), RUBY)
        w.plate(c + s * e * 100 + UP * 106, UP, s, (13, 11, 104), JADE)
    w.part = "big clock that says three"; c = np.array([0.0, 470.0, -800.0]); o = Z
    for q in range(12):
        g = math.tau * q / 12; v = X * -math.sin(g) + UP * math.cos(g); w.plate(c + v * 150, o, np.cross(o, v), (24, 22, 76), JADE if q % 2 else RUBY); w.plate(c + v * 116 + o * 8, o, v, (12 if q % 3 else 20, 13, 30), RUBY)
    for d in range(-2, 3):
        for e in range(-2, 3):
            if d * d + e * e < 7:
                w.plate(c + X * 48 * d + UP * 48 * e - o * 12, o, UP, (45, 12, 45), W.BLUE)
    w.plate(c + UP * 46 + o * 16, o, UP, (15, 12, 100), JADE); w.plate(c + X * 36 + o * 16, o, X, (20, 12, 78), JADE)
    w.part = "cherry tree with nothing on it yet"; c = np.array([-600.0, FL + 4, 90.0]); r = np.random.default_rng(3)
    for x, z in ((-560.0, 330.0), (600.0, 40.0)):
        c = np.array([x, FL + 4, z]); w.rod([c, c + UP * 130], 30, 30, 44, RUBY, normal=Z, taper=lambda t: 1.1 - 0.3 * t)
        for q in range(8):
            g = q * 0.785; A = c + UP * (110 + 9 * (q % 3)); v = on_(g, 0.8, 1); w.rod([A, A + v * 70, A + v * 128 + UP * 30], 13, 12, 36, RUBY, normal=np.cross(v, UP), taper=lambda t: 1 - 0.5 * t); w.plate(A + v * 74 + UP * 11, UP, on_(g, 0.8, 1), (17, 8, 90), W.BLUE)


def build(w):
    dog(w)
    stall(w)
    line(w)
    square(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "dog", "ear that is up", "ear that went down", "muzzle", "nose", "mouth", "eye that is looking at the door behind you", "brick arch", "telegraph pole", "train", "steam", "snow in the square", "paw mark", "person who is not stopping", "umbrella", "somebody who is not on the train", "man who sells chicken on sticks", "paper lamp", "bowl of water", "gate with a man in a cap", "big clock that says three", "cherry tree with nothing on it yet")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Trams", "cytoplasm": ("Commuters", "even"), "sky": "Longviaduct"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Starling", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Crane", "element": "Space", "count": 4},
]
HIVES = []
