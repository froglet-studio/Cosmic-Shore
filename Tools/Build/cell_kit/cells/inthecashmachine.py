"""The inside of the hole in the wall outside the bank, on a Friday, at five."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "inthecashmachine"
SEED = 5495
NAME = "There Is Somebody in the Cash Machine"
DESCRIPTION = "Of course there is. How did you think it worked. His name is Mr Pim, and he sits on a stool, and he counts it out by hand, and he licks his thumb. The core is the safe. It has got a round door, and a wheel, and he is the only one who knows the number, and it is his cat's birthday. There is a queue. He can see one eye at a time. He says ONE MOMENT PLEASE, on a card, and he turns the handle that makes the noise. The noise is only for them. He irons all the notes on a Sunday. When it is somebody's last ten pounds he always puts in a nice new one. Once a man asked for a thousand, and Mr Pim looked at his shoes, and gave him a hundred and a mint. The cat is asleep on the twenties. She says that they are softer. The spider on the ceiling has got four pounds of her own in there, and she does not want it touched."
ORIGIN = {
    "maker": "the spider",
    "today": "who has got four pounds of her own in there",
    "needs": "a very big safe with a round door and bolts and a wheel with spokes and a dial with marks, walls of money in bundles with bands round them that go away from you on both sides, a slot at the top with light coming in, an eye looking in, a hand with a card, a small man in a green visor on a stool with a note in each hand and his thumb out, a handle to make the noise, a cat asleep on a pile of notes, an iron, bags of coins, piles of coins, notes in the air, a card that says ONE MOMENT PLEASE, and a spider",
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
def safe(w):
    at_ = lambda a, r, z: np.array([math.cos(a) * r, math.sin(a) * r, z]); w.part = "wheel of the safe"
    for q in range(5):
        a = 2 * math.pi * q / 5 + 0.3; o = at_(a, 1.0, 0.0); w.rod([o * 40 + Z * 604, o * 236 + Z * 604], 32, 30, 62, GOLD, normal=Z); orb(w, o * 266 + Z * 604, 38, 16, RUBY, 11)
    w.ring(Z * 606, Z, 34, 56, 44, 11, GOLD); w.ring(Z * 604, Z, 168, 26, 26, 24, GOLD); w.part = "dial with marks"
    for q in range(40):
        a = 2 * math.pi * q / 40; w.plate(at_(a, 326, 540), Z, at_(a, 1.0, 0.0), (10 if q % 5 else 19, 12, 24 if q % 5 else 44), RUBY if q % 5 else JADE)
    w.part = "bolt of the door"
    for q in range(12):
        a = 2 * math.pi * (q + 0.5) / 12; c = at_(a, 418, 520); w.ring(c, Z, 27, 54, 19, 9, W.BLUE); w.ring(at_(a, 560, 380), at_(a, 1.0, 0.0), 23, 82, 20, 8, W.BLUE)
    w.part = "round door of the safe"
    for m in range(5):
        w.ring(Z * (506 - 5 * m), Z, 70.0 + 92 * m, 22, 88, 9 + 7 * m, JADE if m % 2 else GOLD)
    w.ring(Z * 420, Z, 494, 92, 34, 40, RUBY); w.part = "iron of the safe"
    for m in range(7):
        b = -1.15 + 0.30 * m; w.ring(Z * (math.sin(b) * 486), Z, math.cos(b) * 490, 138, 20, max(8, int(32 * math.cos(b))), JADE if m % 2 else W.BLUE)


def money(w):
    r = np.random.default_rng(1000)
    for k in range(8):
        for e in (-1, 1):
            for q in range(9):
                p = np.array([(860.0 - 16 * (q % 2)) * e, -640.0 + 118 * q + (0 if q < 9 else 0), 540.0 - 150 * k + 16 * (q % 2)])
                if 660 < np.linalg.norm(p) < 1084 and r.uniform() > 0.05:
                    T = (JADE, RUBY, GOLD)[(q + 2 * (k // 2)) % 3]; w.part = "bundle of money"
                    for m in range(3):
                        w.plate(p + UP * (32 * m - 32), UP, Z, (150, 27, 134), T)
                    w.part = "band round a bundle"; w.plate(p - X * 80 * e, X, Z, (92, 8, 36), W.BLUE)
        for q in range(5):
            p = np.array([-560.0 + 280 * q, -800.0, 520.0 - 150 * k])
            if 650 < np.linalg.norm(p) < 1090:
                w.part = "floor of the machine"; w.plate(p, UP, X, (142, 13, 270), JADE if (q + k) % 2 else W.BLUE)


def slot(w):
    w.part = "eye looking in"; c = np.array([-150.0, 690.0, 560.0]); g = W.unit(np.array([0.1, -0.55, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.ring(c + g * 13, g, 17, 28, 30, 9, RUBY); w.ring(c + g * 5, g, 48, 28, 16, 15, JADE)
    for e in (-1, 1):
        for q in range(9):
            t = -1 + 0.25 * q; w.plate(c + s * 104 * t + u * e * 62 * (1 - t * t), g, W.unit(s - u * e * 1.2 * t), (17, 18, 29), GOLD)
    for q in range(7):
        t = -0.8 + 0.267 * q; w.plate(c + s * 112 * t + u * (62 * (1 - t * t) + 32), g, W.unit(u + s * 0.7 * t), (8, 8, 38), RUBY)
    w.part = "edge of the slot"
    for y, z in ((560.0, 640.0), (870.0, 500.0)):
        for q in range(8):
            p = np.array([-440.0 + 126 * q, y, z])
            if np.linalg.norm(p) < 1092:
                w.plate(p, g, X, (30, 34, 120), W.BLUE)
    w.part = "light through the slot"; r = np.random.default_rng(5)
    for q in range(24):
        x = r.uniform(-420, 440); p = np.array([x, r.uniform(590, 800), r.uniform(300, 470)]); w.plate(p, Z, W.unit(np.array([x * 0.0006, 1.0, 0.3])), (5, 5, r.uniform(80, 150)), W.BLUE)
    w.part = "hand with a card"; h = np.array([330.0, 680.0, 580.0]); d = W.unit(np.array([-0.35, -1.0, 0.1])); s = W.unit(np.cross(d, Z)); w.plate(h, Z, d, (88, 38, 78), GOLD)
    for q in range(4):
        w.rod([h + d * 34 + s * (22 * q - 33), h + d * (92 + 8 * (q in (1, 2))) + s * (20 * q - 30)], 19, 20, 32, GOLD, normal=Z)
    w.plate(h + d * 124 + Z * 22, Z, s, (74, 9, 118), RUBY); w.plate(h + d * 108 + Z * 31, Z, s, (15, 7, 112), JADE)


def pim(w):
    c = np.array([-480.0, -110.0, 690.0]); f = W.unit(np.array([0.25, 0.05, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); R = 92.0; w.part = "eye of Mr Pim"
    for e in (-1, 1):
        p = c + (s * 0.38 * e + u * 0.08 + f) * R; w.ring(p + f * 9, f, 8, 11, 15, 8, JADE); w.ring(p, f, 25, 11, 14, 11, W.BLUE)
    w.part = "nose of Mr Pim"; orb(w, c + (f * 1.10 - u * 0.14) * R, 21, 9, RUBY, 10); w.part = "tongue for licking a thumb"; w.plate(c + (f * 1.02 - u * 0.56) * R, f, s, (22, 20, 34), RUBY); w.part = "head of Mr Pim"; orb(w, c, np.array([88, 98, 84]), 48, GOLD, 13); w.part = "green visor"
    w.ring(c + u * 52, u, 90, 26, 15, 17, JADE)
    for q in range(7):
        a = -0.75 + 0.25 * q; o = f * math.cos(a) + s * math.sin(a); w.plate(c + u * 48 + o * 128, W.unit(u + o * 0.3), np.cross(u, o), (62, 10, 33), JADE)
    w.part = "waistcoat"
    for m in range(4):
        w.ring(c - u * (122 + 36 * m), u, (58, 66, 72, 72)[m], 33, 16, 14, RUBY)
    w.part = "sleeve"
    for e in (-1, 1):
        w.rod([c - u * 130 + s * 70 * e, c - u * 210 + s * 130 * e + f * 30, c - u * 150 + s * 170 * e + f * 80], 34, 32, 42, W.BLUE, normal=f); h = c - u * 128 + s * 180 * e + f * 88; w.plate(h, f, u, (44, 22, 44), GOLD); w.part = "note in his hand"
        w.plate(h + u * 74 + f * 4, W.unit(f + s * 0.2 * e), u, (62, 7, 112), JADE); w.ring(h + u * 74 + f * 14, f, 13, 7, 9, 8, W.BLUE); w.part = "sleeve"
    w.part = "stool"; b = c - u * 282; w.ring(b, u, 60, 18, 40, 13, GOLD)
    for q in range(3):
        a = 0.5 + 2.1 * q; w.rod([b + np.array([math.cos(a) * 40, -14, math.sin(a) * 40]), b + np.array([math.cos(a) * 70, -150, math.sin(a) * 70])], 15, 15, 48, GOLD, normal=Z)


def desk(w):
    w.part = "cat asleep on the twenties"; c = np.array([480.0, -330.0, 710.0]); orb(w, c, np.array([96, 50, 54]), 36, W.BLUE, 12); h = c + np.array([-88.0, 6, 28]); orb(w, h, np.array([42, 37, 37]), 22, W.BLUE, 11)
    for e in (-1, 1):
        w.plate(h + np.array([22.0 * e, 42, 4]), Z, UP, (23, 13, 30), RUBY); w.plate(h + np.array([15.0 * e, 0, 40]), Z, X, (6, 7, 19), JADE)
    w.rod([c + np.array([92.0, -10, 10]), c + np.array([66.0, -44, 60]), c + np.array([-20.0, -48, 72])], 22, 22, 30, W.BLUE, normal=Z); w.part = "pile of notes"
    for m in range(5):
        w.plate(c + np.array([7.0 * (-1) ** m, -76 - 25 * m, 0]), UP, W.unit(X + Z * 0.06 * (m % 3)), (120, 21, 220), JADE if m % 2 else RUBY)
    w.part = "card for the queue"; c = np.array([650.0, 330.0, 620.0]); g = W.unit(np.array([-0.4, -0.05, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s)
    for q, T_ in enumerate(("ONE", "MOMENT", "PLEASE")):
        write_(w, T_, c + g * 13 + u * (92 - 62 * q), g, u, 6.6, 12, GOLD)
    for m in range(4):
        w.plate(c + u * (52 * m - 78), g, s, (49, 9, 262), W.BLUE)
    w.part = "handle to make the noise"; c = np.array([-740.0, 330.0, 560.0]); g = W.unit(np.array([0.5, 0, 1.0])); w.ring(c, g, 62, 24, 20, 14, GOLD); w.rod([c, c + np.array([50.0, 96, 20])], 21, 20, 44, W.BLUE, normal=g); w.rod([c + np.array([50.0, 96, 20]), c + np.array([50.0, 96, 20]) + g * 70], 30, 30, 32, RUBY, normal=UP); w.part = "bag of coins"
    for x, y, z, T in ((-180.0, -560.0, 730.0, GOLD), (-60.0, -580.0, 760.0, RUBY)):
        c = np.array([x, y, z]); orb(w, c, np.array([56, 52, 46]), 28, T, 11); w.ring(c + UP * 60, UP, 18, 20, 11, 8, W.BLUE); w.ring(c + UP * 80, W.unit(UP), 28, 17, 11, 9, T)
    w.part = "pile of coins"
    for q in range(5):
        c = np.array([80.0 + 74 * q, -600.0, 730.0 - 12 * q])
        for m in range((5, 3, 6, 2, 4)[q]):
            w.ring(c + np.array([3.0 * (-1) ** m, 17 * m, 0]), UP, 17, 13, 26, 8, GOLD if m % 2 else W.BLUE)
    w.part = "iron for the notes"; c = np.array([-690.0, -480.0, 580.0]); w.plate(c, UP, W.unit(np.array([1.0, 0, 0.4])), (92, 24, 130), W.BLUE); w.plate(c + UP * 26, UP, W.unit(np.array([1.0, 0, 0.4])), (70, 24, 104), RUBY); w.rod([c + np.array([-44.0, 40, -16]), c + np.array([-44.0, 84, -16]), c + np.array([44.0, 84, 18]), c + np.array([44.0, 40, 18])], 19, 19, 32, GOLD, normal=Z); w.part = "note in the air"; r = np.random.default_rng(12)
    for q in range(16):
        a = r.uniform(0.2, 2.9); p = np.array([math.cos(a) * r.uniform(560, 760), math.sin(a) * r.uniform(380, 620), r.uniform(440, 660)])
        if 690 < np.linalg.norm(p) < 1000:
            n = W.unit(np.array([r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), 1.0])); t = W.unit(np.cross(n, r.normal(size=3))); w.plate(p, n, t, (48, 7, 88), (JADE, RUBY, GOLD)[q % 3]); w.ring(p + n * 9, n, 10, 7, 8, 7, W.BLUE)
    w.part = "spider with four pounds"; c = np.array([560.0, 620.0, 560.0]); orb(w, c, np.array([44, 40, 34]), 20, RUBY, 11); w.ring(c + np.array([-12.0, -6, 36]), Z, 7, 8, 9, 7, W.BLUE); w.ring(c + np.array([14.0, -6, 36]), Z, 7, 8, 9, 7, W.BLUE)
    for e in (-1, 1):
        for q in range(4):
            w.rod([c + np.array([28.0 * e, 14 - 12 * q, 0]), c + np.array([(80.0 + 5 * q) * e, 46 - 26 * q, 8]), c + np.array([(112.0 - 4 * q) * e, 0 - 40 * q, 0])], 8, 8, 30, RUBY, normal=Z)


def build(w):
    safe(w)
    pim(w)
    slot(w)
    desk(w)
    money(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "wheel of the safe", "dial with marks", "bolt of the door", "round door of the safe", "iron of the safe", "bundle of money", "band round a bundle", "floor of the machine", "eye looking in", "edge of the slot", "light through the slot", "hand with a card", "eye of Mr Pim", "nose of Mr Pim", "tongue for licking a thumb", "head of Mr Pim", "green visor", "waistcoat", "sleeve", "note in his hand", "stool", "cat asleep on the twenties", "pile of notes", "card for the queue", "handle to make the noise", "bag of coins", "pile of coins", "iron for the notes", "note in the air", "spider with four pounds")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Keys", "cytoplasm": ("Coin", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Lycosa", "element": "Mass", "count": 3},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
