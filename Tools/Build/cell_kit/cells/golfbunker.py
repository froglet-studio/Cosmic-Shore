"""The bottom of a very deep bunker, at the seventeenth hole, with the light going."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "golfbunker"
SEED = 5431
NAME = "He Is on His Ninth Go"
DESCRIPTION = "You are down here with it. It was a lovely shot, and everybody said so, up to the last bit. The core is the ball. It has got a smile cut in it, from the third go. It has sunk in a little. The sand goes up on every side in steps where the rake has been, and at the top there is some grass, and four faces. One of them is the vicar. He has taken off his hat. They have all stopped saying bad luck. They stopped after the sixth. He is a doctor, and he is not allowed to say the thing he wants to say in front of the vicar, so he is only breathing. There are eight holes in the sand and they are all very good ones. The mole has moved into the fourth. The ants have got his tee, and they are using it for the roof. He has just asked if anybody minds if he has a go with the rake."
ORIGIN = {
    "maker": "the doctor",
    "today": "breathing",
    "needs": "a huge white ball with dimples and a cut in it like a smile, sitting in a deep pit of sand with lines from a rake going round it, a man with a club over his shoulder and sand on his head, eight holes with the sand thrown up round them, a mole in one, four people looking over the edge, one with a hat in his hand and one asleep, a rake with a long handle, ants with a tee on their backs, a flag a long way off, grass with roots that hang over the edge, a bag of clubs, a bucket and spade that somebody left, and a gull",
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
def ball_(w):
    w.part = "cut like a smile"
    for q in range(13):
        a = -0.62 + 0.103 * q; d = W.unit(np.array([math.sin(a), -0.30 + 0.42 * a * a, math.cos(a)])); w.plate(d * 512, d, W.unit(np.array([math.cos(a), 0.84 * a, -math.sin(a)])), (34 - 40 * a * a, 22, 50), RUBY)
    w.part = "dimple"; N = 190
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.ring(d * 500, d, 41, 20, 17, 9, W.BLUE); w.plate(d * 482, d, W.unit(np.cross(d, UP + 0.1 * X)), (44, 10, 44), GOLD)


class Tipped:
    """Lays everything as usual, then tips the whole pit up towards you."""

    def __init__(self, w, a):
        self.w, self.c, self.s = w, math.cos(a), math.sin(a)

    def t(self, p):
        return np.array([p[0], p[1] * self.c - p[2] * self.s, p[1] * self.s + p[2] * self.c])

    def __setattr__(self, k, v):
        setattr(self.w, k, v) if k == "part" else object.__setattr__(self, k, v)

    def plate(self, c, n, g, size, team):
        self.w.plate(self.t(c), self.t(n), self.t(g), size, team)

    def ring(self, c, n, *a):
        self.w.ring(self.t(c), self.t(n), *a)

    def rod(self, P, *a, normal=UP, **k):
        self.w.rod([self.t(np.asarray(q)) for q in P], *a, normal=self.t(normal), **k)


SANDY = lambda r: -470.0 + 760.0 * max(0.0, (r - 480.0) / 420.0) ** 1.5


def pit(w):
    w = Tipped(w, 0.68)
    H = [(math.sin(a) * 690.0, math.cos(a) * 690.0) for a in (0.35, -0.35, 0.95, -0.95, 1.55, -1.55, 2.2, -2.2)]; w.part = "hole in the sand"
    for x, z in H:
        r = math.hypot(x, z); c = np.array([x, SANDY(r) + 26, z]); n = W.unit(np.array([-x / r * 0.9, 1.0, -z / r * 0.9])); w.ring(c, n, 74, 34, 34, 15, GOLD); w.ring(c - n * 14, n, 40, 20, 30, 10, RUBY)
    w.part = "sand thrown up"; q9 = np.random.default_rng(17)
    for x, z in H:
        for q in range(9):
            r = math.hypot(x, z); c = np.array([x, SANDY(r) + 70, z]) + np.array([q9.uniform(-90, 90), q9.uniform(0, 110), q9.uniform(-60, 60)]); w.plate(c, W.unit(q9.normal(size=3)), W.unit(q9.normal(size=3)), (15, 10, 18), W.BLUE)
    w.part = "sand with the marks of the rake"
    for k in range(11):
        r = 340.0 + 56 * k; n = max(16, int(2 * math.pi * r / 92)); y = SANDY(r); s = (SANDY(r + 5) - SANDY(r - 5)) / 10
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (k % 2)) / n; o = np.array([math.cos(a), 0, math.sin(a)]); p = o * r + UP * (y + 7 * math.sin(4 * a + k))
            if np.linalg.norm(p) > 1100 or (o[2] > 0.5 and r > 700) or np.linalg.norm(p) < 505:
                continue
            if min(math.hypot(p[0] - x, p[2] - z) for x, z in H) < 88:
                continue
            w.plate(p, W.unit(UP - o * s), np.array([-o[2], 0, o[0]]), (50 * math.sqrt(1 + s * s), 24, 2 * math.pi * r / n - 4), (RUBY if k % 4 == 1 else GOLD) if k % 2 else W.BLUE if q % 6 else GOLD)
    w.part = "grass at the edge"; r9 = np.random.default_rng(18)
    for q in range(84):
        a = 2 * math.pi * q / 84; o = np.array([math.cos(a), 0, math.sin(a)]); p = o * 950 + UP * (392 + 12 * math.sin(5 * a))
        if o[2] > 0.45:
            continue
        w.plate(p, W.unit(-o + UP * 0.3), W.unit(UP + 0.13 * r9.normal(size=3)), (44, 20, r9.uniform(80, 130)), JADE)
        if q % 3 == 0:
            w.plate(p - UP * 104 - o * 50, -o, W.unit(UP + 0.3 * r9.normal(size=3)), (12, 9, r9.uniform(50, 100)), RUBY)
    w.part = "turf"
    for q in range(52):
        a = 2 * math.pi * q / 52; o = np.array([math.cos(a), 0, math.sin(a)])
        if o[2] < 0.45:
            w.plate(o * 960 + UP * 296, o, np.array([-o[2], 0, o[0]]), (62, 70, 112), JADE)


def people(w):
    w.part = "doctor"; c = np.array([-400.0, -470.0, 700.0]); folk(w, c, W.unit(np.array([0.5, 0, 0.8])), RUBY, 1.8, GOLD); w.part = "club"; w.rod([c + np.array([70.0, 150.0, 50.0]), c + np.array([-130.0, 330.0, -20.0])], 13, 13, 60, W.BLUE, normal=Z); w.plate(c + np.array([-146.0, 322.0, -20.0]), Z, W.unit(-X - UP * 0.7), (40, 24, 74), JADE)
    w.part = "sand on his head"
    for q in range(8):
        w.plate(c + np.array([20 * math.cos(q * 2.4), 258 + 8 * q, 20 * math.sin(q * 2.4)]), UP, X, (15, 9, 18), W.BLUE)
    w.part = "rake"; a = np.array([700.0, 20.0, 460.0]); b = np.array([400.0, -330.0, 720.0]); w.rod([a, b], 18, 18, 66, JADE, normal=Z); s = W.unit(np.cross(b - a, UP)); w.plate(b, UP, s, (22, 22, 190), JADE)
    for q in range(7):
        w.plate(b + s * (-84 + 28.0 * q) - UP * 28, Z, UP, (11, 11, 40), W.BLUE)
    w.part = "ants with a tee"; c = np.array([150.0, -400.0, 760.0]); w.rod([c + np.array([-120.0, 50, 0]), c + np.array([86.0, 50, 0])], 22, 22, 42, RUBY, normal=UP); w.ring(c + np.array([104.0, 50, 0]), X, 30, 22, 16, 11, RUBY)
    for q in range(5):
        p = c + np.array([-104.0 + 50 * q, 14, 0])
        for m in range(3):
            w.plate(p + X * (13.0 * (m - 1)), Z, X, (13, 13, 11), JADE)
        for m in range(3):
            for e in (-1, 1):
                w.plate(p + np.array([12.0 * (m - 1), -14, 13 * e]), Z, W.unit(UP + X * 0.4 * (m - 1)), (4, 4, 22), JADE)
    w.part = "bucket and spade"; c = np.array([-150.0, -410.0, 770.0])
    for m in range(4):
        w.ring(c + UP * 24 * m, UP, 36 + 5 * m, 21, 10, 13, JADE if m % 2 else RUBY)
    w.rod([c + np.array([-96.0, -30, 10]), c + np.array([-112.0, 84, 0])], 12, 12, 38, GOLD, normal=Z); w.plate(c + np.array([-114.0, 96, 0]), Z, X, (14, 14, 50), GOLD); w.plate(c + np.array([-90.0, -52, 10]), Z, UP, (44, 11, 54), GOLD)
    w.part = "gull"; c = np.array([330.0, 760.0, 250.0])
    for e in (-1, 1):
        w.rod([c, c + np.array([84.0 * e, 56, 0]), c + np.array([190.0 * e, 20, -20])], 40, 10, 36, W.BLUE, normal=W.unit(UP + Z * 0.8), taper=lambda t: 1 - 0.7 * t)
    orb(w, c - UP * 6, np.array([30, 24, 54]), 20, W.BLUE, 11); w.plate(c + np.array([0, -4, 66.0]), UP, Z, (10, 10, 28), GOLD)


def edge(w):
    w = Tipped(w, 0.68)
    w.part = "face over the edge"
    for q, (a, T, h) in enumerate(((0.70, RUBY, GOLD), (1.12, JADE, W.BLUE), (-0.70, GOLD, RUBY), (-1.12, RUBY, W.BLUE))):
        o = np.array([math.sin(a), 0, -math.cos(a)]); folk(w, np.array([math.sin(a) * 930, 338.0, -math.cos(a) * 930]), -o, T, 1.7, h)
    w.part = "hat of the vicar"; c = np.array([440.0, 470.0, -650.0]); w.ring(c, W.unit(UP * 0.4 + Z), 46, 12, 20, 14, RUBY); w.ring(c + Z * 18, W.unit(UP * 0.4 + Z), 26, 34, 14, 10, RUBY)
    w.part = "flag a long way off"; c = np.array([60.0, 430.0, -820.0]); w.rod([c, c + UP * 280], 13, 13, 70, W.BLUE, normal=Z)
    for q in range(5):
        w.plate(c + np.array([22 + 34.0 * q, 236.0 + 7 * math.sin(1.4 * q), 0]), Z, UP, (31, 12, 88 - 15 * q), RUBY)
    w.part = "mole in the fourth"; x, z = math.sin(-0.95) * 690.0, math.cos(-0.95) * 690.0; c = np.array([x, SANDY(690) + 74, z]); f = W.unit(np.array([0.3, 0.2, 1.0])); w.plate(c + f * 56, f, UP, (20, 26, 18), GOLD)
    for e in (-1, 1):
        w.ring(c + f * 40 + np.array([20.0 * e, 18, 0]), f, 11, 9, 9, 7, W.BLUE); w.plate(c + np.array([58.0 * e, -24, 34]), f, W.unit(X * e - UP * 0.4), (36, 12, 34), GOLD)
    orb(w, c, 52, 36, RUBY, 14)
    w.part = "bag of clubs"; c = np.array([-930.0, 340.0, -60.0])
    for m in range(5):
        w.ring(c + UP * 42 * m, UP, 48, 38, 14, 13, JADE if m % 2 else GOLD)
    for q in range(5):
        a = 2 * math.pi * q / 5; p = c + np.array([26 * math.cos(a), 190, 26 * math.sin(a)]); w.rod([p, p + UP * (86 + 14 * q)], 8, 8, 45, W.BLUE, normal=Z); w.plate(p + UP * (96 + 14 * q) + X * 14, Z, X, (22, 15, 44), RUBY)


def build(w):
    ball_(w)
    people(w)
    edge(w)
    pit(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cut like a smile", "dimple", "hole in the sand", "sand thrown up", "sand with the marks of the rake", "grass at the edge", "turf", "doctor", "club", "sand on his head", "face over the edge", "hat of the vicar", "flag a long way off", "rake", "mole in the fourth", "ants with a tee", "bucket and spade", "bag of clubs", "gull")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Golfgreen", "membrane": "Contours", "cytoplasm": ("Tumbleweed", "streams"), "sky": "Notafool"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Thistledown", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Scarab", "element": "Mass", "count": 2},
    {"species": "Hedgehog", "element": "Time", "count": 4},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Ladybird", "element": "Space", "count": 2},
]
HIVES = []
