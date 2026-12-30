"""The bottom of the Baltic Sea, in the dark, between Sweden and Finland, in July 2010."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "tastedofcheese"
SEED = 5230
NAME = "It Tasted of Cheese and Then It Was Lovely"
DESCRIPTION = "They were looking for something else. There was a ship lying there that was not on anybody's list, a small one, with her two masts gone, fifty metres down, and it is very cold there and there is hardly any salt, so nothing had eaten her. She was carrying cloth and spices and some plates. One of the divers brought up a bottle, because you have to bring up something, to find out how old it is. It was round and fat and it had been made by hand. He had it on the deck, and the cork popped out by itself. So they poured it into a tooth mug, and they looked at each other, and then somebody drank it. That was a hundred and seventy years old. It still had bubbles in it. They rang up a person who knows about it, in the middle of the night. There were a hundred and sixty-eight of them down there, in the straw. It was champagne, and it was going to Russia, where they liked it with a great deal of sugar in. The experts swirled it round and they said that at first it was like wet hair, and cheese, and then after a while in the glass it was flowers. Now some of the people who make it put a few cases down in the sea on purpose. The core is the one that he left. It has been in the fridge since 1840."
ORIGIN = {
    "maker": "a storm, and a very cold sea",
    "today": "if you have left it in the fridge for long enough then ring somebody up",
    "needs": "the deep sea, green and dark, a wooden ship lying on her side with her ribs showing and her planks open, a mast broken off, an anchor, a fat round bottle in the middle as big as a house, sitting in straw, with a cork tied down with string and wax on it, and bubbles going up inside, bottles lying about all over in rows and heaps, a crate that has split, blue and white plates, a ship's bell, two divers with lamps, one holding a bottle up to the light, fish who have been using it as a house, a crab with a cork, and a string of bubbles going up and up to the bottom of a very small boat",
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


def bottle_(w):
    prof = [(-500, 330), (-440, 470), (-300, 545), (-60, 552), (130, 545), (280, 500), (400, 400), (480, 285), (560, 190), (660, 140), (770, 122), (850, 120)]
    ys, rs = zip(*prof); R = lambda y: float(np.interp(y, ys, rs)); w.part = "fat round bottle"
    ylist = np.arange(-478, 850, 47.0)
    for j, y in enumerate(ylist):
        r = R(y); sl = (R(y + 8) - R(y - 8)) / 16; m = max(10, int(math.tau * r / 66)); label = -170 < y < 130
        for k in range(m):
            a = math.tau * (k + 0.5 * (j % 2)) / m; o = on_(a, 0, 1); front = abs(math.atan2(math.sin(a - math.pi / 2), math.cos(a - math.pi / 2)))
            c = on_(a, y, r)
            if float(np.linalg.norm(c)) < 505:
                c = c * (508 / float(np.linalg.norm(c)))
            if label and front < 0.80:
                t = W.BLUE if front < 0.74 and -140 < y < 100 else GOLD
            else:
                t = GOLD if y > 640 else JADE
                if t == JADE and (k * 7 + j * 3) % 11 == 0:
                    continue
            w.plate(c, W.unit(o - UP * sl), W.unit(UP + o * sl), (math.tau * r / m * 0.95, 15, 44), t)
    w.part = "name that has washed off"
    for i in range(9):
        a = math.pi / 2 + 0.115 * (i - 4)
        if i % 4 != 3:
            w.plate(on_(a, 10 + 26 * math.sin(2.2 * i), 580), on_(a, 0, 1), W.unit(UP + on_(a + 1.57, 0, 0.7 * (-1) ** i)), (15, 12, 74), RUBY); w.plate(on_(a, -84, 580), on_(a, 0, 1), on_(a + 1.57, 0, 1), (12, 10, 50), RUBY)
    w.part = "cork tied down with string"
    for i in range(3):
        w.ring(UP * (884 + 38 * i), UP, 92 + 18 * (i == 2), 36, 40, 11, RUBY)
    w.ring(UP * 800, UP, 144, 36, 26, 17, RUBY)
    for k in range(4):
        a = math.tau * k / 4 + 0.4; w.rod([on_(a, 816, 156), on_(a, 990, 138)], 11, 11, 56, GOLD, normal=on_(a, 0, 1))


def wreck(w):
    w.part = "rib of the ship"; r = np.random.default_rng(9)
    for q in range(13):
        z = -840 + 118.0 * q
        for e in (-1, 1):
            n = 15 if (q * 3 + (e > 0)) % 5 else 9
            for i in range(n):
                g = 0.12 + 0.115 * i; Rr = math.sqrt(max(0, 1085 ** 2 - z * z)) * 0.985
                c = np.array([e * Rr * math.sin(g) * 1.0, -Rr * math.cos(g), z])
                if c[1] < FL - 40 or (z > 300 and abs(c[0]) < 500):
                    continue
                d = np.array([e * math.cos(g), math.sin(g), 0]); w.plate(c, W.unit(-c * np.array([1, 1, 0])), d, (44, 40, 0.115 * Rr * 0.95), RUBY)
    w.part = "plank"
    for e in (-1, 1):
        for i in range(2, 15):
            g = 0.12 + 0.115 * i + 0.02
            for q in range(12):
                z = -780 + 118.0 * q; Rr = math.sqrt(max(0, 1085 ** 2 - z * z)) * 0.985 + 34
                if r.random() < 0.26 or -Rr * math.cos(g) < FL - 20 or (z > 420 and i < 6):
                    continue
                c = np.array([e * Rr * math.sin(g), -Rr * math.cos(g), z]); w.plate(c, W.unit(c * np.array([1, 1, 0]) + r.normal(size=3) * 26), Z, (0.115 * Rr * 0.88, 14, 113), W.BLUE)
    w.part = "mast that broke off"
    w.rod([np.array([-700.0, -560.0, 420.0]), np.array([-640.0, 60.0, -420.0]), np.array([-600.0, 300.0, -740.0])], 62, 62, 88, GOLD, normal=X)


def one(w, c, d, k, t):
    """a bottle lying down"""
    for i, (r, h) in enumerate(((30, 40), (34, 40), (26, 30), (13, 34))):
        z = (-60, -20, 16, 50)[i] * k; w.ring(c + d * z, d, r * k, h * 0.92 * k, 9, 8 if i < 3 else 6, t)
    w.plate(c + d * 76 * k, np.cross(d, UP + X * 0.1), d, (17 * k, 17 * k, 18 * k), RUBY)


def seabed(w):
    r = np.random.default_rng(3); w.part = "mud"
    for R in range(60, 860, 82):
        m = max(6, int(math.tau * R / 98))
        for k in range(m):
            a = math.tau * (k + 0.5 * ((R // 82) % 2)) / m; w.plate(on_(a, FL - 24 + 14 * r.random(), R), W.unit(UP + r.normal(size=3) * 0.07), on_(a, 0, 1), (math.tau * R / m * 0.95, 16, 77), W.BLUE)
    w.part = "straw"
    for q in range(150):
        g = 2.39996 * q; R = 330 + 150 * ((q * 0.618) % 1); w.plate(on_(g, -590 + 60 * r.random(), R), W.unit(UP + r.normal(size=3) * 0.6), W.unit(on_(g + 1.57, 0, 1) + r.normal(size=3) * 0.5), (9, 7, 84), GOLD)
    w.part = "bottle that is still full"
    for q in range(17):
        g = -0.45 + 0.245 * q; R = 650 + 70 * (q % 3)
        if math.sin(g) > 0.93:
            continue
        one(w, on_(g, FL + 34, R), W.unit(on_(g + 0.9 + r.uniform(-0.5, 0.5), 0.05, 1)), 1.0, JADE)
    for j, (x, y) in enumerate(((560, 34), (632, 34), (704, 34), (596, 96), (668, 96), (632, 158))):
        one(w, np.array([float(x), FL + y, 420.0]), W.unit(np.array([-0.25, 0.0, 1.0])), 1.0, JADE)
    w.part = "crate that has split"
    c = np.array([-560.0, FL, 560.0])
    for j in range(3):
        for e in (-1, 1):
            w.plate(c + np.array([0, 28 + 50.0 * j, 82.0 * e]), W.unit(Z + UP * 0.14 * j * e), X, (44, 12, 190), GOLD)
        w.plate(c + np.array([-96.0, 28 + 50.0 * j, 0]), X, Z, (44, 12, 150), GOLD)
    for x in (-52, 8, 64):
        one(w, c + np.array([float(x), 70.0, 0]), W.unit(Z + UP * 0.35), 0.85, JADE)
    w.part = "blue and white plate"
    for q, (x, z) in enumerate(((330.0, 700.0), (410.0, 660.0), (250.0, 760.0), (-330.0, 740.0))):
        n = W.unit(UP + X * 0.4 * (-1) ** q + Z * 0.5); c = np.array([x, FL + 26, z]); w.ring(c, n, 36, 9, 14, 11, W.BLUE); w.ring(c - n * 5, n, 18, 8, 13, 7, JADE)
    w.part = "ship's bell"
    c = np.array([640.0, FL + 60, 150.0]); a = W.unit(np.array([-0.6, 0.5, 0.6]))
    for i, R in enumerate((30, 44, 52, 58, 76)):
        w.ring(c - a * (26 * i - 60), a, R, 25, 13, max(8, int(R / 5)), GOLD)
    w.part = "anchor"
    c = np.array([-720.0, FL + 190, 40.0]); a = W.unit(np.array([0.25, 1.0, 0.1])); s = Z; n = np.cross(a, s); w.rod([c - a * 170, c + a * 150], 32, 28, 64, RUBY, normal=n); w.ring(c + a * 184, n, 32, 14, 13, 9, RUBY); w.plate(c + a * 112, n, s, (28, 26, 210), RUBY)
    for e in (-1, 1):
        for i in range(5):
            g = 0.16 + 0.26 * i; w.plate(c - a * (170 * math.cos(g) - 0) + s * e * 170 * math.sin(g), n, W.unit(s * e * math.cos(g) + a * math.sin(g)), (30, 26, 42), RUBY)


def alive(w):
    w.part = "diver with a lamp"
    for q, (x, y, z, f) in enumerate(((-600.0, 330.0, 210.0, (0.8, -0.35, 0.35)), (640.0, 420.0, 140.0, (-0.7, -0.45, 0.35)))):
        c = np.array([x, y, z]); f = W.unit(np.array(f)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); t = (RUBY, JADE)[q]
        for i in range(3):
            w.plate(c - f * 42 * i, u, f, (78 - 6 * i, 52 - 4 * i, 40), t)
        for e in (-1, 1):
            w.ring(c - f * 40 + u * 48 + s * 20 * e, f, 17, 110, 8, 7, GOLD); w.rod([c - f * 112 + s * 20 * e, c - f * 196 + s * 34 * e + u * 16 * e, c - f * 270 + s * 40 * e], 26, 26, 42, t, normal=u); w.plate(c - f * 320 + s * 44 * e, W.unit(u + f * 0.3 * e), f, (46, 9, 84), GOLD)
            w.rod([c + f * 10 + s * 44 * e, c + f * 60 + s * 64 * e - u * 20, c + f * 120 + s * 40 * e - u * 6], 20, 20, 34, t, normal=u)
        ball(w, c + f * 64 + u * 10, 34, u, GOLD, 19, 11); w.plate(c + f * 100 + u * 12, f, s, (22, 9, 48), JADE if t == RUBY else RUBY); p = c + f * 136 + s * 40 - u * 4; w.plate(p, u, f, (20, 20, 40), W.BLUE)
        for i in range(8):
            g = math.tau * i / 8; o = s * math.cos(g) + u * math.sin(g); w.plate(p + f * 74 + o * 26, W.unit(o - f * 0.2), W.unit(f + o * 0.22), (7, 6, 92), GOLD)
        if q == 0:
            one(w, c + f * 150 - s * 40 + u * 40, u, 0.8, JADE)
    w.part = "bubble going up"
    for q in range(26):
        t = q / 25; x = -430 + 330 * t + 30 * math.sin(2.1 * q); y = 330 + 570 * t; z = 560 - 330 * t; w.ring(np.array([x, y, z]), W.unit(np.array([0.2, 0.3, 1.0])), 8 + 11 * t + 4 * (q % 3), 9, 5, 7, W.BLUE)
    w.part = "bottom of a very small boat"
    for i in range(-3, 4):
        h = 60 * math.sqrt(1 - (i / 3.7) ** 2); c = np.array([-60.0 + 48 * i, 960.0, 180.0]); w.plate(c - UP * h * 0.4, UP, X, (h, 12, 45), GOLD)
        for e in (-1, 1):
            w.plate(c + Z * e * h * 0.92 + UP * 8, W.unit(Z * e - UP * 0.6), X, (h, 12, 45), RUBY)
    w.part = "fish who lives here"
    for q in range(15):
        g = 2.39996 * q; c = on_(g, -260 + 640 * ((q * 0.618) % 1), 760 + 60 * (q % 3))
        if math.sin(g) > 0.80 and c[1] < 500:
            continue
        d = on_(g + 1.57, 0.1 * math.sin(q), 1); n = on_(g, 0, 1); t = GOLD if q % 3 else RUBY; w.plate(c, n, d, (36, 18, 60), t); w.plate(c + d * 40, n, d, (22, 14, 18), t); w.plate(c - d * 46, n, W.unit(d + UP * 0.8), (11, 7, 34), t); w.plate(c - d * 46, n, W.unit(d - UP * 0.8), (11, 7, 34), t)
    w.part = "crab with a cork"
    c = np.array([70.0, FL + 20, 790.0]); w.plate(c, UP, X, (44, 24, 62), RUBY)
    for e in (-1, 1):
        for i in range(3):
            w.plate(c + np.array([52.0 * e, -4, -22.0 + 20 * i]), UP, W.unit(X * e + Z * 0.3 * (i - 1)), (8, 8, 42), RUBY)
        w.plate(c + np.array([34.0 * e, 26, 34.0]), Z, W.unit(UP + X * e * -0.2), (18, 14, 40), RUBY)
    w.plate(c + np.array([0, 58, 36.0]), Z, X, (22, 22, 40), GOLD)


def build(w):
    bottle_(w)
    wreck(w)
    seabed(w)
    alive(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "fat round bottle", "name that has washed off", "cork tied down with string", "rib of the ship", "plank", "mast that broke off", "mud", "straw", "bottle that is still full", "crate that has split", "blue and white plate", "ship\'s bell", "anchor", "diver with a lamp", "bubble going up", "bottom of a very small boat", "fish who lives here", "crab with a cork")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Divingboat", "cytoplasm": ("Moorings", "streams"), "sky": "Murk"}
FLORA = [
    {"species": "SeaFan", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaPen", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Shark", "element": "Mass", "count": 4},
    {"species": "Isopod", "element": "Time", "count": 2},
    {"species": "Nemichthys", "element": "Charge", "count": 2},
    {"species": "Ammon", "element": "Space", "count": 4},
]
HIVES = []
