"""Under the pavement in San Francisco, with 1850 at the bottom and this morning at the top."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, hull, line

KEY = "shipunderthebank"
SEED = 5258
NAME = "There Is a Ship under the Bank"
DESCRIPTION = "Everybody had heard about the gold. They came in ships, eight hundred ships in about a year, and each one tied up, and then the passengers ran off to the hills, and then the sailors ran off after them, and then the captain thought about it for a bit and went as well. So there was a harbour full of ships with nobody on them. You could have walked across. There was no wood to build a town with, but there were eight hundred ships. So somebody cut a door in the side of one, and it was a shop. One was a hotel, with a roof on it. One was a prison, and they pulled one up on the mud and it was a church. The town kept coming further out, and they tipped sand in between the ships to stand it on, and more sand, and then it was a street, and there were still people living in them. There are about forty down there now. When they dig a hole for a new office they find a bow, and some bottles, and once it was a lot of champagne. The train goes right through the middle of one of them. The core is a piece of gold. It is by far the biggest there has ever been. It was under the harbour. They all ran straight past it."
ORIGIN = {
    "maker": "eight hundred captains in a hurry",
    "today": "if everybody is running then look at what they are running past",
    "needs": "a hole that goes down through a street, with a pavement right round the top and a bank with pillars on it, and a tram and people looking over the edge, and under that a lot of brown sand in stripes with the ends of old ships sticking out of it, one that is a hotel with a sign and curtains, one that is a shop with a door cut in the side, one with bars on the windows and somebody holding on to them, one with a bell on top, broken masts, a train coming out of the side of one ship and going into the next, a man at the bottom with a brush who is being careful, a pile of bottles, and anchors, and in the middle a lump of gold as big as a house",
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
GLYPH = {"A": "01110100011000111111100011000110001", "B": "11110100011000111110100011000111110", "C": "01110100011000010000100001000101110", "D": "11110100011000110001100011000111110", "F": "11111100001000011110100001000010000", "G": "01110100011000010111100011000101110", "H": "10001100011000111111100011000110001", "I": "01110001000010000100001000010001110", "K": "10001100101010011000101001001010001", "L": "10000100001000010000100001000011111", "M": "10001110111010110101100011000110001", "N": "10001110011010110011100011000110001", "P": "11110100011000111110100001000010000", "R": "11110100011000111110101001001010001", "S": "01111100001000001110000010000111110", "T": "11111001000010000100001000010000100", "V": "10001100011000110001100010101000100", "X": "10001100010101000100010101000110001", "Y": "10001100010101000100001000010000100", "Z": "11111000010001000100010001000011111", "0": "01110100011000110001100011000101110", "1": "00100011000010000100001000010001110", "2": "01110100010000100110010001000011111", "3": "11110000010000101110000010000111110", "4": "00010001100101010010111110001000010", "5": "11111100001111000001000011000101110", "6": "01110100001000011110100011000101110", "7": "11111000010001000100010000100001000", "8": "01110100011000101110100011000101110", "9": "01110100011000101111000010000101110", "E": "11111100001000011110100001000011111", "Q": "01110100011000110001101011001001101", "U": "10001100011000110001100011000101110", "J": "00111000100001000010000101001001100", "W": "10001100011000110101101011010101010", "O": "01110100011000110001100011000101110", "!": "00100001000010000100001000000000100"}


def write_(w, text, c, n, up, size, thick, t):
    """a line of letters made of upright and level strokes; c is its middle, size is one dot"""
    n = W.unit(n); s = W.unit(np.cross(n, up)); up = np.cross(s, n); wide = 6 * len(text) - 1
    for q, ch in enumerate(text):
        g = GLYPH[ch]
        for row in range(7):
            col = 0
            while col < 5:
                if g[row * 5 + col] == "0":
                    col += 1; continue
                e = col
                while e < 5 and g[row * 5 + e] == "1":
                    e += 1
                w.plate(c + s * size * (q * 6 + (col + e - 1) / 2 - (wide - 1) / 2) + up * size * (3 - row), n, s, (size * 0.86, thick, size * (e - col) * 0.95), t); col = e

FL = -690.0


def lump(w):
    w.part = "lump of gold"; r = np.random.default_rng(1849); K = [W.unit(r.normal(size=3)) for _ in range(34)]
    for d in W.fibonacci(640):
        m = int(np.argmax([float(k @ d) for k in K])); k = K[m]; R = min(610, 505 / max(0.5, float(k @ d))); t = W.unit(np.cross(k, W.unit(UP + 0.31 * X)))
        w.plate(d * R, W.unit(k * 0.9 + d * 0.1), t, (84, 26, 98), GOLD if m % 7 else W.BLUE)
    w.part = "glint"
    for d in ((-0.42, 0.40, 0.82), (0.55, 0.05, 0.83), (0.10, -0.50, 0.86), (0.20, 0.72, 0.66)):
        d = W.unit(np.array(d)); u = W.unit(UP - d * d[1]); s = np.cross(u, d)
        for q in range(4):
            g = math.pi * q / 4; o = s * math.cos(g) + u * math.sin(g); L = 150 if q % 2 == 0 else 74
            for e in (-1, 1):
                w.plate(d * 590 + o * L * 0.32 * e, d, o, (12, 10, L * 0.55), W.BLUE)


def hull(w, a, y, k, team, kind, lean=0.0):
    """the front end of a ship coming out of the wall"""
    o = -on_(a, 0, 1); s = on_(a + 1.5708, 0, 1); u = W.unit(UP + s * lean); s = np.cross(u, o); c = on_(a, y, 990); k = k * 1.36
    p = lambda x, h, z: c + (o * x + u * h + s * z) * k
    w.part = "old ship"; n = 7; B = lambda x, h: 118 * (1 - max(0, x / 300) ** 1.8) * (0.55 + 0.45 * h / 200)
    for i in range(n):
        x = 20 + 42 * i
        for j in range(5):
            h = 20 + 42 * j; xx = x + 0.13 * h * (i / 6)
            wd = B(x, h)
            if wd < 5:
                continue
            for e in (-1, 1):
                if kind == "shop" and e > 0 and i in (3, 4) and j in (1, 2, 3):
                    continue
                w.plate(p(xx, h, wd * e), W.unit(s * e + o * 0.55 * (x / 300) ** 1.2 - u * 0.25), W.unit(o - s * e * 0.62 * (x / 300)), (40 * k, 13 * k + 4, 41 * k), team if j != 3 else GOLD if team != GOLD else RUBY)
        w.plate(p(x, 206, 0), u, o, (2 * B(x, 200) * 0.94 * k, 12, 40 * k), W.BLUE)
    w.rod([p(296, 0, 0), p(322, 110, 0), p(340, 226, 0)], 24 * k, 26 * k, 40 * k, RUBY if team != RUBY else GOLD, normal=s); w.part = "broken mast"
    w.rod([p(330, 214, 0), p(440, 262, 0)], 17 * k, 17 * k, 44 * k, GOLD, normal=u); w.rod([p(120, 214, 0), p(126, 396, 0)], 22 * k, 22 * k, 52 * k, GOLD, normal=o); w.plate(p(124, 340, 0), o, s, (13 * k, 13 * k, 210 * k), GOLD)
    w.part = "window in the ship"
    for i in (1, 3, 5):
        for e in (-1, 1):
            w.plate(p(20 + 42 * i, 128, B(20 + 42 * i, 128) * e + 17 * e), W.unit(s * e + o * 0.4), u, (24 * k, 8, 26 * k), JADE if team != JADE else GOLD)
    return p, o, u, s


def ships(w):
    p, o, u, s = hull(w, 0.40, -330.0, 1.0, RUBY, "hotel", 0.05); w.part = "hotel on a ship"
    for j in range(2):
        for i in range(3):
            for e in (-1, 1):
                w.plate(p(40 + 72 * i, 236 + 62 * j, 84 * e), s, u, (96, 14, 80), GOLD); w.plate(p(40 + 72 * i, 236 + 62 * j, 98 * e), s, u, (40, 8, 46), JADE)
    for e in (-1, 1):
        w.plate(p(112, 356, 48 * e), W.unit(u + s * 0.6 * e), o, (152, 14, 316), RUBY)
    w.part = "sign"; n = s if s[2] > 0 else -s; c = p(118, 408, 0) + n * 70; write_(w, "HOTEL", c + u * 40, n, u, 13.5, 14, JADE)
    p, o, u, s = hull(w, math.pi - 0.42, -300.0, 0.98, JADE, "prison", -0.06); w.part = "bars"
    for i in range(6):
        w.plate(p(120 + 17 * i, 128, -118 + 8 * i), s, u, (9, 10, 100), RUBY)
    w.part = "somebody holding on to the bars"; ball(w, p(300, 262, 0), 30, u, GOLD, 18, 9); w.plate(p(300, 214, 0), o, u, (56, 40, 50), RUBY)
    for e in (-1, 1):
        w.rod([p(306, 232, 28 * e), p(338, 254, 24 * e)], 12, 12, 30, RUBY, normal=u)
    for i in range(-2, 3):
        w.plate(p(346, 262, 17 * i), o, u, (6, 7, 84), W.BLUE)
    p, o, u, s = hull(w, 0.02, -640.0, 0.92, GOLD, "shop", -0.10); w.part = "shopkeeper"; man(w, p(170, 60, 128), s, JADE, 0.42, GOLD, ((0.3, 0.9), (0.5, 0.0)), RUBY)
    p, o, u, s = hull(w, math.pi + 0.02, -650.0, 0.92, RUBY, "plain", 0.12)
    p, o, u, s = hull(w, -0.62, -230.0, 0.95, GOLD, "church", 0.0); w.part = "bell on top"
    for e in (-1, 1):
        w.plate(p(60, 268, 38 * e), s, u, (22, 14, 112), JADE); w.plate(p(60, 344, 22 * e), W.unit(u + s * e), o, (62, 12, 74), RUBY)
    for q in range(3):
        w.ring(p(60, 304 - 24 * q, 0), u, 13 + 7 * q, 22, 9, 8, GOLD)
    hull(w, -1.25, -560.0, 1.0, JADE, "plain", 0.08); hull(w, -1.9, -210.0, 1.0, RUBY, "plain", -0.05); hull(w, -2.45, -590.0, 0.95, GOLD, "plain", 0.1); hull(w, math.pi + 0.60, -180.0, 0.9, JADE, "plain", 0.05)


def train(w):
    w.part = "train that goes through a ship"
    for i in range(24):
        a = -0.35 - 2.45 * i / 23; y = -20 + 10 * math.sin(3 * a); c = on_(a, y, 852); o = on_(a, 0, 1); s = on_(a + 1.5708, 0, 1); L = 2.45 * 852 / 23 * 0.94
        if i % 6 != 5:
            w.plate(c + UP * 44, UP, s, (96, 14, L), RUBY)
            for e in (-1, 1):
                w.plate(c + o * 48 * e - UP * 16, o, s, (54, 11, L), GOLD if i % 2 else W.BLUE); w.plate(c + o * 50 * e + UP * 26, o, s, (30, 8, L * 0.76), JADE)
        w.plate(c - UP * 62, UP, s, (24, 14, L), W.BLUE)


def sand(w):
    r = np.random.default_rng(1850); w.part = "sand in stripes"; n = 34
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.80:
            continue
        for j in range(11):
            y = -655 + 104 * j + 14 * math.sin(3 * a + j); R = min(1000, math.sqrt(1145 ** 2 - (abs(y) + 54) ** 2)); w.plate(on_(a, y, R - 14 * (j % 2)), on_(a, r.uniform(-0.1, 0.1), 1), UP, (math.tau * R / n * 0.95, 16, 99), (W.BLUE, RUBY, W.BLUE, W.BLUE, JADE)[j % 5] if j < 9 else W.BLUE)
    w.part = "mud"
    for i in range(-7, 8):
        for j in range(-7, 8):
            x, z = 108.0 * i, 108.0 * j
            if x * x + z * z < 800 ** 2:
                w.plate(np.array([x, FL - 6 + 9 * math.sin(1.3 * i + 0.9 * j), z]), W.unit(np.array([0.1 * math.cos(1.3 * i + 0.9 * j), 1, 0.08])), Z, (104, 16, 104), W.BLUE)


def bottom(w):
    w.part = "man who is being careful with a brush"
    c = np.array([-190.0, FL + 6, 600.0]); f = W.unit(np.array([0.9, 0, -0.2])); s = np.cross(UP, f)
    for i in range(3):
        w.plate(c + f * (-40 + 30 * i) + UP * (72 + 22 * i), W.unit(UP - f * 0.7), s, (34, 44, 70), JADE)
    for e in (-1, 1):
        w.rod([c - f * 46 + s * 22 * e + UP * 60, c + f * 6 + s * 26 * e + UP * 44, c - f * 6 + s * 26 * e + UP * 6], 22, 22, 36, W.BLUE, normal=s); w.rod([c + f * 24 + s * 38 * e + UP * 118, c + f * 80 + s * 26 * e + UP * 50], 17, 17, 36, JADE, normal=s)
    ball(w, c + f * 54 + UP * 156, 32, UP, GOLD, 20, 10); w.ring(c + f * 52 + UP * 176, UP, 36, 24, 12, 11, RUBY); w.plate(c + f * 106 + UP * 34, W.unit(f - UP * 0.5), s, (12, 26, 40), RUBY)
    w.part = "pile of bottles"
    for i in range(15):
        g = 2.39996 * i; q = np.array([190.0, FL + 16, 620.0]) + on_(g, 15 * (i % 3 == 0), 24 * math.sqrt(i)); d = W.unit(on_(g + 1.0, 0.12, 1)); w.ring(q, d, 13, 44, 7, 7, JADE); w.ring(q + d * 34, d, 6, 22, 5, 5, JADE); w.plate(q + d * 48, d, UP, (9, 8, 9), GOLD)
    w.part = "anchor"
    for x, z, a in ((-430.0, 520.0, 0.5), (420.0, 500.0, 2.4)):
        c = np.array([x, FL + 130, z]); s = on_(a, 0, 1); n = np.cross(UP, s); w.rod([c - UP * 110, c + UP * 100], 18, 18, 60, W.BLUE, normal=n); w.ring(c + UP * 126, n, 24, 10, 10, 9, GOLD); w.plate(c + UP * 74, n, s, (16, 16, 130), RUBY)
        for i in range(9):
            g = math.pi * (1.08 + 0.84 * i / 8); w.plate(c + (s * math.cos(g) + UP * (math.sin(g) + 0.15)) * 98, n, W.unit(-s * math.sin(g) + UP * math.cos(g)), (18, 18, 33), W.BLUE)


def street(w):
    w.part = "pavement"; n = 32
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        for q in range(2):
            R = 760 + 74 * q
            if R * R + 590 ** 2 < 1150 ** 2 and math.sin(a) < 0.86:
                w.plate(on_(a, 540, R), UP, on_(a + 1.57, 0, 1), (70, 22, math.tau * R / n * 0.95), GOLD if q == 0 and k % 2 else W.BLUE)
    w.part = "somebody looking over the edge"
    for i in range(13):
        a = 0.72 - 4.55 * i / 12; man(w, on_(a, 552, 770), -on_(a, 0, 1), (JADE, RUBY, GOLD)[i % 3], 0.52, GOLD if i % 3 != 2 else JADE, ((0.5, -0.4), (0.5, -0.4)), (RUBY, JADE, W.BLUE)[i % 3])
    w.part = "bank"; a = -1.5708; c = on_(a, 552, 800)
    for i in range(-3, 4):
        w.ring(c + X * 74 * i + UP * 34 + Z * 40, UP, 15, 62, 9, 8, GOLD); w.ring(c + X * 74 * i + UP * 100 + Z * 40, UP, 14, 62, 9, 8, GOLD)
    for j in range(2):
        for i in range(8):
            w.plate(c + X * (-252 + 72 * i) + UP * (34 + 66 * j) - Z * 14, Z, X, (62, 14, 68), W.BLUE)
    for i in range(8):
        w.plate(c + X * (-252 + 72 * i) + UP * 146 + Z * 20, UP, X, (92, 24, 69), GOLD)
    for i in range(5):
        for j in range(3 - abs(i - 2)):
            w.plate(c + X * (-124 + 62 * i) + UP * (174 + 30 * j) + Z * 20, Z, X, (28, 20, 58), JADE)
    write_(w, "BANK", c + UP * 146 + Z * 76, Z, UP, 4.6, 8, RUBY)
    w.part = "tram"; a = -0.45; c = on_(a, 566, 800); o = -on_(a, 0, 1); s = np.cross(UP, o)
    for i in range(4):
        for e in (-1, 1):
            w.plate(c + s * (-78 + 52 * i) + o * 36 * e + UP * 26, o, s, (44, 10, 50), RUBY); w.plate(c + s * (-78 + 52 * i) + o * 36 * e + UP * 72, o, s, (36, 8, 36), JADE)
        w.plate(c + s * (-78 + 52 * i) + UP * 102, UP, s, (88, 12, 50), GOLD); w.plate(c + s * (-78 + 52 * i), UP, s, (76, 12, 50), GOLD)


def build(w):
    lump(w)
    ships(w)
    train(w)
    bottom(w)
    street(w)
    sand(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "lump of gold", "glint", "old ship", "broken mast", "window in the ship", "hotel on a ship", "sign", "bars", "somebody holding on to the bars", "shopkeeper", "bell on top", "train that goes through a ship", "sand in stripes", "mud", "man who is being careful with a brush", "pile of bottles", "anchor", "pavement", "somebody looking over the edge", "bank", "tram")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Knot", "membrane": "Strata", "cytoplasm": ("Moorings", "layers"), "sky": "Lanterns"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "StarMole", "element": "Mass", "count": 3},
    {"species": "Rootvole", "element": "Time", "count": 4},
    {"species": "Isopod", "element": "Charge", "count": 2},
    {"species": "Eel", "element": "Space", "count": 3},
]
HIVES = []
