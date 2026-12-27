"""The inside of a round cake tin on top of a wardrobe, where it has been for eleven years."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "keepingitforbest"
SEED = 5486
NAME = "They Are Keeping It for Best"
DESCRIPTION = "It is the top layer. They cut the other two at the wedding, and they put this one away for later, and later has not come up. The core is the cake. It has got lattice round the side, and silver balls, and roses, and it is as hard as a bath. The little bride and the little groom are still on the top. They were told to smile and look at the camera. Nobody has said that they can stop. In the third year she said that he had been standing on her dress. In the fifth year he said sorry. A mouse has come in where the lid does not fit. He has tried the cake, and he has bent a tooth, and he has gone on with it out of politeness. There is a card in there with a horseshoe on it. There is a crack of light round the lid. It gets wider about once a year, and somebody says that they really must do something about that, and then it is dark."
ORIGIN = {
    "maker": "the mouse",
    "today": "who has bent a tooth",
    "needs": "a round iced cake with lattice and swags and silver balls and piped roses and a ribbon, a tiny bride and groom on the top who are looking away from each other, a round tin whose wall goes away from you with a pattern of ladies in coaches pressed into it, a lid lifted a crack with light in lines, fingers on the edge of the lid, a mouse with a bent tooth, a bent knife, a card with a horseshoe, a paper doily, confetti, a cork with a wire on, a dried rose, a glove, an eye looking in through the crack, and a silver key",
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


def couple(w):
    w.part = "little bride"; c = np.array([-86.0, 0.0, 0.0])
    for m in range(7):
        w.ring(c + UP * (18 + 25 * m), UP, (92, 82, 70, 56, 40, 28, 34)[m], 23, 13, (17, 16, 14, 12, 9, 7, 8)[m], W.BLUE)
    h = c + UP * 226; w.ring(h + np.array([-14.0, 6, 31]), Z, 5, 7, 8, 6, RUBY); w.ring(h + np.array([-34.0, 6, 12]), W.unit(np.array([-1.0, 0, 0.6])), 5, 7, 8, 6, RUBY); orb(w, h, np.array([33, 36, 32]), 17, GOLD, 10); w.part = "veil"
    for q in range(7):
        a = -0.4 + 0.5 * q; o = np.array([math.cos(a), 0, -abs(math.sin(a)) * 0.6]); w.rod([h + UP * 38 + o * 12, h + o * 52 + UP * 4, h + o * 74 - UP * 110], 26, 7, 38, W.BLUE, normal=o)
    w.part = "bunch of flowers"
    for q in range(7):
        orb(w, c + np.array([-14.0 + 17 * math.cos(q), 134 + 15 * math.sin(q * 1.3), 58 + 4 * (q % 2)]), 12, 6, RUBY if q % 2 else JADE, 8)
    w.part = "little groom"; c = np.array([96.0, 0.0, 0.0])
    for e in (-1, 1):
        w.rod([c + np.array([18.0 * e, 6, 0]), c + np.array([18.0 * e, 96, 0])], 28, 28, 30, JADE, normal=Z)
    for m in range(4):
        w.ring(c + UP * (112 + 25 * m), UP, (34, 36, 38, 34)[m], 23, 15, 9, JADE)
    w.plate(c + np.array([0, 160.0, 46]), Z, UP, (20, 9, 58), W.BLUE); w.plate(c + np.array([0, 182.0, 52]), Z, X, (12, 9, 30), RUBY); h = c + UP * 236; w.ring(h + np.array([34.0, 6, 12]), W.unit(np.array([1.0, 0, 0.6])), 5, 7, 8, 6, RUBY); w.ring(h + np.array([13.0, 6, 31]), Z, 5, 7, 8, 6, RUBY); orb(w, h, np.array([33, 36, 32]), 17, GOLD, 10)
    w.ring(h + UP * 32, UP, 42, 10, 26, 11, JADE); w.ring(h + UP * 60, UP, 27, 46, 11, 8, JADE)


def cake(w):
    couple(Bigger(w, 1.32, np.array([0.0, 556.0, 400.0]))); w.part = "bent knife"; P = [np.array([330.0, 360.0, 560.0]), np.array([400.0, 480.0, 600.0]), np.array([370.0, 600.0, 640.0]), np.array([470.0, 660.0, 660.0])]
    w.rod(P, 62, 12, 48, W.BLUE, normal=Z); w.rod([P[-1], np.array([610.0, 700.0, 660.0])], 48, 34, 44, RUBY, normal=Z)
    R = 490.0; w.part = "piped rose"
    for m, (y, n, R0) in enumerate(((440.0, 14, 420.0), (-440.0, 18, 520.0))):
        for q in range(n):
            a = 2 * math.pi * q / n; o = np.array([math.sin(a), 0, math.cos(a)]); p = o * R0 + UP * (y + 30); d = W.unit(o + UP * (0.8 if m == 0 else 0.3))
            w.ring(p + d * 10, d, 36, 26, 14, 8, RUBY if q % 2 else W.BLUE); w.ring(p + d * 24, d, 15, 22, 13, 6, W.BLUE if q % 2 else RUBY)
    w.part = "swag of icing"
    for q in range(9):
        a0 = 2 * math.pi * q / 9; P = []
        for t in np.linspace(0, 1, 7):
            a = a0 + t * 2 * math.pi / 9; P.append(np.array([math.sin(a), 0, math.cos(a)]) * (R + 44) + UP * (330 - 110 * math.sin(math.pi * t)))
        for k in range(6):
            p = (P[k] + P[k + 1]) / 2; o = W.unit(p * np.array([1, 0, 1])); w.plate(p, o, P[k + 1] - P[k], (34, 26, np.linalg.norm(P[k + 1] - P[k]) - 5), GOLD)
        w.part = "silver ball"; orb(w, P[0] + W.unit(P[0] * np.array([1, 0, 1])) * 22 + UP * 26, 25, 12, W.BLUE, 10); w.part = "swag of icing"
    w.part = "ribbon round the cake"; w.ring(UP * 60.0, UP, R + 32, 78, 18, 34, RUBY); o = np.array([0.0, 60, R + 52])
    for e in (-1, 1):
        for k, (x, y, g) in enumerate(((58.0, 26.0, 0.45), (58.0, -26.0, -0.45), (118.0, 0.0, 1.6))):
            w.plate(o + np.array([x * e, y, 8]), W.unit(Z + X * 0.2 * e), W.unit(np.array([e * math.cos(g), math.sin(g), 0])), (34, 20, 104 if k < 2 else 74), RUBY)
        w.rod([o + np.array([20.0 * e, -30, 4]), o + np.array([64.0 * e, -120, 10]), o + np.array([56.0 * e, -210, 14])], 40, 13, 48, RUBY, normal=Z)
    w.plate(o + Z * 16, Z, UP, (52, 32, 58), GOLD); w.part = "lattice in icing"
    for q in range(30):
        a = 2 * math.pi * q / 30
        for e in (-1, 1):
            P = []
            for t in np.linspace(0, 1, 5):
                b = a + e * t * 0.52; P.append(np.array([math.sin(b), 0, math.cos(b)]) * (R + 16) + UP * (-20 - 330 * t))
            for k in range(4):
                p = (P[k] + P[k + 1]) / 2; w.plate(p + W.unit(p * np.array([1, 0, 1])) * (6 if e > 0 else 0), W.unit(p * np.array([1, 0, 1])), P[k + 1] - P[k], (12, 12, 92), W.BLUE)
    w.part = "icing as hard as a bath"
    for m in range(9):
        w.ring(UP * (-400.0 + 100 * m), UP, R - 8, 95, 16, 30, GOLD if m % 2 else JADE)
    for m in range(4):
        w.ring(UP * 462.0, UP, 420.0 - 100 * m, 12, 95, 24 - 6 * m, JADE if m % 2 else GOLD)


def tin(w):
    r = np.random.default_rng(1911)
    for k in range(8):
        z = 520.0 - 150 * k; R = 960.0 if k > 0 else 940.0
        for q in range(26):
            a = 2 * math.pi * (q + 0.5) / 26
            if 0.36 * math.pi < a < 0.64 * math.pi:
                continue
            o = np.array([math.cos(a), math.sin(a), 0]); p = o * R * (0.9 if abs(z) > 420 else 1.0) + Z * z
            if 640 < np.linalg.norm(p) < 1094:
                w.part = "wall of the tin"; w.plate(p, o, Z, (212, 12, 142), RUBY if (q // 2) % 2 else JADE)
                if (q + k) % 4 == 0:
                    w.part = "wheel of a coach pressed in the tin"; w.ring(p - o * 14, o, 42, 9, 10, 12, GOLD)
                    for m in range(3):
                        b = math.pi * m / 3; t = np.cross(o, Z); w.plate(p - o * 14, o, Z * math.cos(b) + t * math.sin(b), (7, 8, 76), GOLD)
                elif (q + k) % 4 == 2:
                    w.part = "lady pressed in the tin"; t = np.cross(o, Z)
                    for m in range(4):
                        w.plate(p - o * 14 + t * (34 - 22 * m), o, Z, (20, 9, 72 - 17 * m), W.BLUE)
                    w.ring(p - o * 14 - t * 50, o, 8, 9, 15, 8, GOLD)
    w.part = "lid lifted a crack"
    for q in range(9):
        for m in range(4):
            p = np.array([-640.0 + 160 * q, 900.0 + 24 * m - 0.0003 * (-640.0 + 160 * q) ** 2, 420.0 - 190 * m])
            if 640 < np.linalg.norm(p) < 1096 and abs(p[0]) > 250:
                w.plate(p, W.unit(UP + Z * 0.15), Z, (152, 15, 182), JADE if (q + m) % 2 else RUBY)
    w.part = "finger on the lid"
    for q in range(4):
        x = 330.0 + 60 * q; w.rod([np.array([x, 880.0, 560.0]), np.array([x, 800.0, 590.0]), np.array([x, 740.0, 560.0])], 48, 44, 44, GOLD, normal=Z); w.part = "finger nail"; w.plate(np.array([x, 738.0, 588.0]), Z, UP, (28, 8, 34), RUBY); w.part = "finger on the lid"
    w.part = "eye looking in through the crack"; c = np.array([-330.0, 800.0, 560.0]); g = W.unit(np.array([0.25, -0.4, 1.0])); w.ring(c + g * 14, g, 17, 28, 30, 9, RUBY); w.ring(c + g * 6, g, 48, 28, 17, 15, JADE); s = W.unit(np.cross(UP, g)); u = np.cross(g, s)
    for e in (-1, 1):
        for q in range(9):
            t = -1 + 0.25 * q; w.plate(c + s * 108 * t + u * e * 66 * (1 - t * t), g, W.unit(s - u * e * 1.2 * t), (17, 18, 30), GOLD)
    for q in range(8):
        t = -0.84 + 0.24 * q; w.plate(c + s * 116 * t + u * (66 * (1 - t * t) + 34), g, W.unit(u + s * 0.7 * t), (8, 8, 42), RUBY)
    w.part = "crack of light"
    for q in range(26):
        a = r.uniform(0.7, 2.44); o = np.array([math.cos(a), math.sin(a), 0]); w.plate(o * r.uniform(660, 830) + Z * r.uniform(300, 520), Z, o, (5, 5, r.uniform(80, 170)), W.BLUE)


def bits(w):
    r = np.random.default_rng(6); w.part = "mouse with a bent tooth"; c = np.array([-560.0, -470.0, 690.0]); h = c + np.array([84.0, 46, 26]); g = W.unit(np.array([0.7, 0.05, 0.7])); s = W.unit(np.cross(UP, g))
    w.part = "bent tooth"; w.rod([h + g * 58 - UP * 26, h + g * 66 - UP * 50, h + g * 88 - UP * 62], 15, 9, 21, W.BLUE, normal=s); w.part = "mouse with a bent tooth"
    for e in (-1, 1):
        w.ring(h + s * 24 * e + g * 36 + UP * 12, W.unit(g + s * e * 0.7), 7, 9, 12, 8, RUBY); w.ring(h + s * 44 * e + UP * 52 - g * 10, g, 27, 10, 21, 12, RUBY)
        for q in range(3):
            w.plate(h + g * 50 + s * 38 * e - UP * (8 + 6 * q), UP, W.unit(s * e + UP * 0.2 * (1 - q)), (4, 4, 48), W.BLUE)
    w.plate(h + g * 60, g, UP, (17, 15, 17), RUBY); orb(w, h, np.array([46, 42, 46]), 28, GOLD, 12); orb(w, c, np.array([84, 62, 60]), 40, GOLD, 12); w.rod([c + np.array([-80.0, -30, 0]), c + np.array([-150.0, -50, 20]), c + np.array([-200.0, 0, 30]), c + np.array([-180.0, 70, 30])], 13, 13, 30, RUBY, normal=Z)
    w.part = "card with a horseshoe"; c = np.array([600.0, -440.0, 680.0]); g = W.unit(np.array([-0.35, 0.25, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s)
    for q in range(11):
        a = -0.9 + (math.pi + 1.8) * q / 10; w.plate(c + g * 13 + (s * math.cos(a) * 62 + u * math.sin(a) * 74), g, W.unit(-s * math.sin(a) + u * math.cos(a)), (26, 12, 32), RUBY)
    for m in range(3):
        w.plate(c + s * (72 * m - 72), g, u, (69, 9, 270), W.BLUE)
    w.part = "paper doily"; c = np.array([0, -640.0, 380.0])
    for q in range(26):
        a = math.pi * q / 25; o = np.array([math.cos(a), 0, math.sin(a) * 0.72]); p = np.array([0, -600.0, 60.0]) + o * 640
        if 640 < np.linalg.norm(p) < 1080:
            w.ring(p, UP, 32, 10, 13, 10, W.BLUE); w.plate(p - o * 66, UP, np.cross(UP, o), (46, 9, 66), W.BLUE); w.ring(p + o * 62, UP, 16, 9, 10, 8, GOLD)
    w.part = "dried rose"; c = np.array([-690.0, 230.0, 560.0]); w.rod([c + np.array([40.0, -190, 20]), c + np.array([10.0, -90, 6]), c], 12, 12, 40, JADE, normal=Z)
    for m in range(3):
        w.ring(c + UP * (10 + 9 * m), W.unit(UP + X * 0.4), 54 - 17 * m, 46, 9, 9 - 2 * m, RUBY)
    w.plate(c + np.array([44.0, -90, 14]), Z, W.unit(np.array([1.0, 0.6, 0])), (30, 8, 62), JADE); w.part = "glove"; c = np.array([720.0, 160.0, 520.0]); g = W.unit(np.array([-0.5, 0, 1.0])); s = W.unit(np.cross(UP, g)); w.plate(c, g, UP, (92, 26, 98), W.BLUE); w.plate(c - UP * 78, g, s, (40, 28, 104), GOLD)
    for q in range(4):
        w.rod([c + s * (25 * q - 38) + UP * 46, c + s * (30 * q - 45) + UP * (110 + 14 * (q in (1, 2)))], 21, 21, 32, W.BLUE, normal=g)
    w.rod([c + s * 50 - UP * 20, c + s * 88 + UP * 34], 21, 21, 30, W.BLUE, normal=g); w.part = "cork with a wire on"; c = np.array([330.0, -590.0, 740.0]); w.ring(c, W.unit(X + UP * 0.4), 26, 60, 16, 9, GOLD); w.ring(c + W.unit(X + UP * 0.4) * 44, W.unit(X + UP * 0.4), 37, 26, 24, 11, GOLD)
    w.part = "silver key"; c = np.array([-240.0, -600.0, 750.0]); d = W.unit(np.array([1.0, 0.1, -0.2])); w.ring(c, W.unit(UP + Z * 0.6), 28, 11, 11, 10, W.BLUE); w.rod([c + d * 34, c + d * 130], 13, 12, 32, W.BLUE, normal=UP); w.plate(c + d * 116 + Z * 18, UP, Z, (22, 10, 26), W.BLUE); w.part = "confetti"
    for q in range(90):
        a = r.uniform(3.3, 6.1); R = r.uniform(620, 860); p = np.array([math.cos(a) * R, math.sin(a) * R * 0.84, r.uniform(-300, 640)])
        if 660 < np.linalg.norm(p) < 1060:
            w.plate(p, W.unit(r.normal(size=3) + UP), W.unit(r.normal(size=3)), (17, 6, 23), (JADE, RUBY, GOLD, W.BLUE)[q % 4])


def build(w):
    cake(w)
    bits(w)
    tin(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "little bride", "veil", "bunch of flowers", "little groom", "bent knife", "piped rose", "swag of icing", "silver ball", "ribbon round the cake", "lattice in icing", "icing as hard as a bath", "wall of the tin", "wheel of a coach pressed in the tin", "lady pressed in the tin", "lid lifted a crack", "finger on the lid", "finger nail", "eye looking in through the crack", "crack of light", "mouse with a bent tooth", "bent tooth", "card with a horseshoe", "paper doily", "dried rose", "glove", "cork with a wire on", "silver key", "confetti")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Weddingcake", "membrane": "Dresser", "cytoplasm": ("Elevenses", "rings"), "sky": "Candlelight"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Lycosa", "element": "Charge", "count": 3},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
