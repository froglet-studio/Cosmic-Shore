"""The bottom of Tardebigge Top Lock, with the water let out, at a quarter past eight in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "mindthecill"
SEED = 5544
NAME = "Mind the Cill"
DESCRIPTION = "You go in at the bottom and you come out at the top. That is all that there is to it. The core is the front end of the Marigold. She is sixty feet long and she is seven feet wide, and so is the lock. She has got roses on her, and she has got a castle on her that nobody has ever been to. The walls are green, and they go up a long way, and there is a very small piece of sky. Mrs Tapp is on the lock gate with her back against the beam, and she has shouted that she is letting it in. The gates have always leaked. There is a fern in them. On the roof there are seven pots, and a watering can, and Nelson. He is a small brown dog and he is in charge. He is barking at the water, and it is coming up. He has done this at four thousand locks, and it has worked on every one of them."
ORIGIN = {
    "maker": "Nelson",
    "today": "who makes the water come up",
    "needs": "the bow of a narrow boat with painted roses, a gold rope and a name board that says MARIGOLD, a long roof with flower pots, a watering can and a small dog who barks, a chimney with smoke, two very high wet walls of stone with moss, ferns, a chain and a ladder, two great wooden gates with bars and long balance beams, water that comes through the gates in fans, water with rings on it, and people who look down over the edge",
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



FL = -590.0


def folk(w, c, fwd, coat_, k=1.0, *a, **b):
    """Somebody of ordinary height, a hundred and thirty tall, beside the things of these scenes."""
    return man(w, c, fwd, coat_, 0.44 * k, *a, **b)

def leafy(w, c, r, n, T, k=1.0, every=0, U=GOLD):
    """A round bush of leaves: n leaves, each tipped its own way, and one in every so many in another team."""
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([m * math.cos(t), y, m * math.sin(t)]); w.plate(c + d * r, W.unit(d + 0.25 * np.array([math.sin(3 * i), math.cos(5 * i), math.sin(7 * i)])), W.unit(np.cross(d, UP) + 0.01 * X), (24 * k, 8 * k, 34 * k), U if every and i % every == every - 1 else T)
def orb(w, c, R, n, T, thick=12, k=1.0):
    for i in range(n):
        v = 1 - 2 * (i + 0.5) / n; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)]); size = np.asarray(R, float).max() * 3.1 / math.sqrt(n) * k; w.plate(c + d * R, d, W.unit(np.cross(d, UP) + 0.01 * X), (size, thick, size), T)



FL = -690.0
GLYPH = {"A": "01110100011000111111100011000110001", "B": "11110100011000111110100011000111110", "C": "01110100011000010000100001000101110", "D": "11110100011000110001100011000111110", "F": "11111100001000011110100001000010000", "G": "01110100011000010111100011000101110", "H": "10001100011000111111100011000110001", "I": "01110001000010000100001000010001110", "K": "10001100101010011000101001001010001", "L": "10000100001000010000100001000011111", "M": "10001110111010110101100011000110001", "N": "10001110011010110011100011000110001", "P": "11110100011000111110100001000010000", "R": "11110100011000111110101001001010001", "S": "01111100001000001110000010000111110", "T": "11111001000010000100001000010000100", "V": "10001100011000110001100010101000100", "X": "10001100010101000100010101000110001", "Y": "10001100010101000100001000010000100", "Z": "11111000010001000100010001000011111", "0": "01110100011000110001100011000101110", "1": "00100011000010000100001000010001110", "2": "01110100010000100110010001000011111", "3": "11110000010000101110000010000111110", "4": "00010001100101010010111110001000010", "5": "11111100001111000001000011000101110", "6": "01110100001000011110100011000101110", "7": "11111000010001000100010000100001000", "8": "01110100011000101110100011000101110", "9": "01110100011000101111000010000101110", "E": "11111100001000011110100001000011111", "Q": "01110100011000110001101011001001101", "U": "10001100011000110001100011000101110", "J": "00111000100001000010000101001001100", "W": "10001100011000110101101011010101010", "O": "01110100011000110001100011000101110", "!": "00100001000010000100001000000000100"}


def write_(w, text, c, n, up, size, thick, t):
    """a line of letters made of upright and level strokes; c is its middle, size is one dot"""
    n = W.unit(n); s = W.unit(np.cross(n, up)); up = np.cross(s, n); wide = 6 * len(text) - 1
    for q, ch in enumerate(text):
        g = GLYPH.get(ch, "0" * 35)
        for row in range(7):
            col = 0
            while col < 5:
                if g[row * 5 + col] == "0":
                    col += 1; continue
                e = col
                while e < 5 and g[row * 5 + e] == "1":
                    e += 1
                w.plate(c + s * size * (q * 6 + (col + e - 1) / 2 - (wide - 1) / 2) + up * size * (3 - row), n, s, (size * 0.86, thick, size * (e - col) * 0.95), t); col = e
def bow(w):
    f = lambda x, y, r=500: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); w.part = "letter"; write_(w, "MARIGOLD", np.array([0, 168.0, 540.0]), Z, UP, 10.4, 13, GOLD); w.part = "name board"
    for i in range(9):
        w.plate(np.array([-248.0 + 62 * i, 168.0, 520.0]), Z, UP, (58, 15, 100), W.BLUE)
    w.part = "painted rose"
    for x, y, k in ((-210.0, -40.0, 1.0), (210.0, -40.0, 1.0), (-130.0, -210.0, 0.85), (130.0, -210.0, 0.85), (-320.0, 60.0, 0.7), (320.0, 60.0, 0.7)):
        c = f(x, y, 512); n = W.unit(c); w.ring(c + n * 10, n, 16 * k, 20 * k, 26, 6, GOLD); w.ring(c + n * 4, n, 44 * k, 32 * k, 20, 8, W.BLUE); w.ring(c, n, 82 * k, 34 * k, 16, 10, RUBY); s = W.unit(np.cross(UP, n)); u = np.cross(n, s)
        for q in range(4):
            a = 0.8 + 1.57 * q; o = s * math.cos(a) + u * math.sin(a); w.plate(c + o * 122 * k, n, o, (32 * k, 13, 54 * k), GOLD)
    w.part = "gold rope"; w.rod([f(0, y, 530) for y in (120.0, 40.0, -60.0, -160.0, -260.0, -350.0)], 42, 44, 40, GOLD, normal=Z)
    for q in range(3):
        w.ring(f(0, 40.0 - 130 * q, 560), UP, 34, 26, 22, 9, W.BLUE)
    w.part = "edge of the boat"
    for y, r, t in ((258.0, 520, GOLD), (300.0, 508, RUBY)):
        w.ring(np.array([0, y, 0]), UP, math.sqrt(r * r - y * y), 38, 40, 34, t)
    w.part = "bow of the boat"
    for m in range(13):
        b = -1.30 + 0.19 * m; R = 486 * math.cos(b); n = max(6, int(2 * math.pi * R / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 480, d, np.array([-math.sin(a), 0, math.cos(a)]), (84, 11, 2 * math.pi * R / n - 6), JADE if m > 2 else RUBY)


class Bigger:
    """Draws the same things K times as large, standing at OFF."""

    def __init__(self, w, k, off):
        self.__dict__.update(w=w, k=k, off=off)

    def __setattr__(self, name, value):
        setattr(self.w, name, value)

    def plate(self, c, n, a, size, t):
        self.w.plate(c * self.k + self.off, n, a, tuple(q * self.k for q in size), t)

    def ring(self, c, n, r, a, b, count, t):
        self.w.ring(c * self.k + self.off, n, r * self.k, a * self.k, b * self.k, count, t)

    def rod(self, p, a, b, step, t, **kw):
        self.w.rod([q * self.k + self.off for q in p], a * self.k, b * self.k, step * self.k, t, **kw)


def roof(w0):
    d = np.array([-30.0, 420.0, 250.0]); w = Bigger(w0, 1.6, d * (1 - 1.6)); w.part = "Nelson"; b = d + UP * 62; w.rod([b + np.array([-64.0, 0, 0]), b + np.array([44.0, 12, 10])], 58, 48, 42, GOLD, normal=Z); h = b + np.array([84.0, 66, 20])
    for e in (-1, 1):
        w.ring(h + np.array([19.0 * e, 12, 43]), Z, 10, 9, 10, 8, W.BLUE)
        w.rod([h + np.array([38.0 * e, 28, 0]), h + np.array([62.0 * e, 50, 0]), h + np.array([72.0 * e, 14, 6])], 25, 13, 32, RUBY, normal=Z)
        for x in (-56.0, 40.0):
            w.rod([b + np.array([x, -28, 15.0 * e]), b + np.array([x, -66, 15.0 * e])], 17, 17, 28, GOLD, normal=Z)
    w.ring(h + np.array([0, -4.0, 52]), Z, 11, 10, 14, 7, RUBY); w.ring(h + np.array([0, -28.0, 42]), Z, 15, 9, 12, 8, RUBY); orb(w, h, 45, 20, GOLD, 10); w.rod([b + np.array([-84.0, 16, 0]), b + np.array([-122.0, 62, 0]), b + np.array([-110.0, 110, 0])], 17, 15, 34, GOLD, normal=Z); w = w0; w.part = "flower pot"
    for q, x in enumerate((-360.0, -280.0, 200.0, 270.0, 340.0)):
        c = np.array([x, 420.0 - 0.0004 * x * x, 230.0]); t = (RUBY, W.BLUE)[q % 2]
        for m in range(2):
            w.ring(c + UP * 34 * m, UP, 24 + 7 * m, 32, 12, 9, t)
        for j in range(7):
            a = 2.4 * j; o = c + np.array([math.cos(a) * 26, 78 + 16 * (j % 3), math.sin(a) * 26]); w.ring(o, W.unit(o - c - UP * 30), 11, 12, 11, 7, (GOLD, RUBY, W.BLUE)[(q + j) % 3])
    w.part = "watering can"; c = np.array([420.0, 380.0, 190.0]); w.ring(c, UP, 38, 62, 14, 11, W.BLUE); w.rod([c + np.array([36.0, -14, 0]), c + np.array([78.0, 20, 0]), c + np.array([104.0, 56, 0])], 14, 14, 30, W.BLUE, normal=Z); w.ring(c + np.array([112.0, 66, 0]), W.unit(np.array([1.0, 1, 0])), 18, 10, 13, 8, GOLD); w.part = "chimney of the boat"; c = np.array([-430.0, 400.0, 130.0])
    for m in range(4):
        w.ring(c + UP * 42 * m, UP, 32 if m < 3 else 42, 38, 15, 10, RUBY if m % 2 == 0 else GOLD)
    w.part = "smoke"
    for m in range(6):
        w.ring(c + np.array([-14.0 * m, 190 + 64 * m, -10 * m]), UP, 26 + 8 * m, 24, 13, 9 + m, W.BLUE)



def lock(w):

    for x, y0, z, t in ((330.0, 800.0, 200.0, RUBY), (-300.0, 800.0, 220.0, JADE), (-470.0, 760.0, 330.0, GOLD), (540.0, 740.0, 330.0, W.BLUE)):
        h = np.array([x, y0, z]); g = W.unit(np.array([-x * 0.4, -500.0, 900.0 - z])); s = W.unit(np.cross(UP, g)); w.part = "eye of somebody who looks down"
        for e in (-1, 1):
            w.ring(h + g * 45 + s * 17 * e + np.cross(g, s) * 8, g, 10, 9, 10, 8, RUBY if t != RUBY else JADE)
        w.part = "somebody who looks down"; w.ring(h + g * 45 - np.cross(g, s) * 18, g, 11, 8, 9, 7, RUBY if t != RUBY else JADE); orb(w, h, 44, 19, GOLD if t != GOLD else W.BLUE, 10); w.ring(h + UP * 32, UP, 44, 26, 18, 11, t)
        for e in (-1, 1):
            w.rod([h + s * 74 * e - UP * 34 - g * 10, h + s * 62 * e - UP * 60 + g * 36], 26, 24, 40, t, normal=g)
        w.ring(h - UP * 52 - g * 34, UP, 50, 38, 18, 11, t)
    w.part = "rung of the ladder"
    for q in range(17):
        p = np.array([668.0, -560.0 + 74 * q, 380.0])
        if np.linalg.norm(p) < 1050:
            w.plate(p, X, Z, (15, 15, 112), GOLD)
    w.part = "side of the ladder"
    for s in (-1, 1):
        w.rod([np.array([674.0, y, 380.0 + 66 * s]) for y in (-580.0, -260.0, 60.0, 380.0, 640.0)], 18, 18, 86, GOLD, normal=X)
    w.part = "chain"
    for q in range(19):
        p = np.array([-672.0, 640.0 - 62 * q, 400.0 + 24 * math.sin(q * 0.25)]); w.ring(p, X if q % 2 else Z, 17, 25, 11, 7, RUBY)
    w.part = "fern"; r = np.random.default_rng(5)
    for q in range(22):
        e = 1 if q % 2 else -1; c = np.array([690.0 * e, -300.0 + 62 * ((q * 7) % 15), 560.0 - 88 * ((q * 5) % 9)])
        if np.linalg.norm(c) > 1000 or (abs(c[2] - 390) < 100):
            continue
        for j in range(5):
            a = -0.9 + 0.45 * j; o = np.array([-0.75 * e, 0.45 - 0.2 * abs(j - 2), math.sin(a)]); w.rod([c, c + W.unit(o) * 48, c + W.unit(o) * 88 - UP * 26], 15, 8, 34, JADE, normal=UP, taper=lambda t: 1.1 - 0.6 * t)
    w.part = "moss on the wall"
    for q in range(90):
        e = 1 if q % 2 else -1; p = np.array([706.0 * e, r.uniform(-520, 420), r.uniform(-480, 600)])
        if np.linalg.norm(p) < 1040:
            w.plate(p, X, W.unit(np.array([0, r.uniform(-1, 1), r.uniform(-1, 1)])), (r.uniform(26, 56), 20, r.uniform(30, 80)), JADE)
    w.part = "stone of the lock"
    for e in (-1, 1):
        for j in range(14):
            y = -600.0 + 98 * j
            for i in range(12):
                p = np.array([(742.0 + 10 * (j % 2)) * e, y, 660.0 - 132 * i + 66 * (j % 2)])
                if np.linalg.norm(p) < 1075:
                    w.plate(p, X, Z, (90, 32, 124), W.BLUE if y > 350 else (RUBY if (i * 5 + j * 3) % 4 else GOLD))
    w.part = "leak in the gates"
    for x, y, g in ((-330.0, 120.0, -1), (330.0, 60.0, 1), (420.0, -160.0, 1), (-430.0, -120.0, -1), (-40.0, 590.0, 0)):
        c = np.array([x * 1.35, y, -500.0])
        for q in range(6):
            o = W.unit(np.array([(q - 2.5) * 0.24 + 0.1 * g, 0.25, 1.0])); w.rod([c, c + o * 90 - UP * 20, c + o * 175 - UP * 100, c + o * 230 - UP * 230], 13, 11, 60, W.BLUE, normal=X)
    w.part = "gate"
    for i in range(12):
        x = -632.0 + 115 * i
        for j in range(11):
            p = np.array([x, -540.0 + 118 * j, -560.0 - 0.16 * (640 - abs(x))])
            if np.linalg.norm(p) < 1070:
                w.plate(p, Z, UP, (106, 30, 112), GOLD if j % 4 == 1 else RUBY if i % 2 else JADE)
    w.part = "balance beam"
    for e in (-1, 1):
        w.rod([np.array([60.0 * e, 800.0, -440.0]), np.array([320.0 * e, 815.0, -400.0]), np.array([600.0 * e, 800.0, -330.0])], 74, 70, 88, W.BLUE, normal=UP)
    w.part = "ring on the water"
    for q, (x, z) in enumerate(((-420.0, 500.0), (380.0, 540.0), (560.0, 200.0), (-560.0, 160.0), (0, 690.0))):
        for m in range(2):
            c = np.array([x, -560.0, z])
            if np.linalg.norm(c) + 60 + 44 * m < 1080:
                w.ring(c, UP, 52 + 50 * m, 14, 18, 13 + 6 * m, W.BLUE)
    w.part = "water in the lock"
    for i in range(-7, 8):
        for j in range(16):
            p = np.array([i * 98.0, -590.0 + 8 * math.sin(i + j), 760.0 - 92 * j])
            if np.linalg.norm(p) < 1070 and np.linalg.norm(p) > 560 and (i + j) % 2 == 0:
                w.plate(p, UP, X, (86, 12, 130), JADE)


def build(w):
    bow(w)
    roof(w)
    lock(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "letter", "name board", "painted rose", "gold rope", "edge of the boat", "bow of the boat", "Nelson", "flower pot", "watering can", "chimney of the boat", "smoke", "eye of somebody who looks down", "somebody who looks down", "rung of the ladder", "side of the ladder", "chain", "fern", "moss on the wall", "stone of the lock", "leak in the gates", "gate", "balance beam", "ring on the water", "water in the lock")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Splash", "membrane": "Brollies", "cytoplasm": ("Lockandkey", "streams"), "sky": "Culvert"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Otter", "element": "Mass", "count": 3},
    {"species": "Dragonfly", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Pike", "element": "Space", "count": 4},
]
HIVES = []
