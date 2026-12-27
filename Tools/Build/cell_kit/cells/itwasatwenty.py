"""The inside of the till at Pargeter's Ironmongery, with the drawer shut."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "itwasatwenty"
SEED = 5471
NAME = "It Was a Twenty"
DESCRIPTION = "She gave him a twenty. She knows that she did, because it was the only one that she had, and it had a corner off. He says that it was a ten. They have both been very polite about it so far. The core is the bell. It goes when the drawer opens, and it has gone nine thousand times this year, and every time it thinks that it might be for something nice. The twenty is in here. It is in with the tens. It is on its own side with its corner off, and it can hear every word. There is a button in with the pennies. There is a foreign one in with the fives, which he gives to people that he does not like. He has put his finger on the key. The queue goes out of the door. Somebody has only come in for one hook."
ORIGIN = {
    "maker": "the twenty",
    "today": "who can hear every word",
    "needs": "a round brass bell with a hammer beside it, a drawer that goes away from you with walls between the boxes, heaps of coins in cups, notes lying in slots with a spring clip on each, one note in the wrong slot with its corner off, long key levers in a fan that come down through the top, cogs in a row, a paper roll with sums on it, a finger on a key, a button and a foreign coin with a hole in it, a big spring, a lady with a hat and a handbag, a man in an apron with his arms folded, a queue, a row of hooks, a mousetrap, a ball of string, and a cat asleep on the receipts",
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
def bell(w):
    w.part = "button of the bell"; F = W.unit(np.array([0.05, 0.22, 1.0])); S = W.unit(np.cross(UP, F)); V = np.cross(F, S)
    for m in range(3):
        w.ring(F * (612 - 22 * m), F, 22 + 16 * m, 24, 20, 9 + 3 * m, RUBY)
    w.part = "bell"
    for k in range(9):
        b = 0.16 + 0.165 * k; R = 508 * math.sin(b); n = max(9, int(2 * math.pi * R / 66)); T = W.BLUE if k in (3, 7) else GOLD
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (k % 2)) / n; d = F * math.cos(b) + (S * math.cos(a) + V * math.sin(a)) * math.sin(b); w.plate(d * 508, d, -S * math.sin(a) + V * math.cos(a), (78, 24, 2 * math.pi * R / n - 4), T)
    w.part = "lip of the bell"; n = 46
    for m in range(3):
        w.ring(F * (-10 - 26 * m), F, 536 + 26 * m, 28, 32, n, RUBY if m == 1 else GOLD)
    w.part = "back of the bell"
    for i in range(300):
        v = 1 - 2 * (i + 0.5) / 300; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if np.dot(d, F) < 0.08:
            w.plate(d * 476, d, W.unit(np.cross(d, UP) + 0.01 * X), (72, 16, 72), JADE)
    w.part = "hammer of the bell"; c = np.array([-560.0, 330.0, 420.0]); orb(w, c, 48, 26, RUBY, 14); w.rod([c - X * 40, c + np.array([-130.0, 30, -60]), c + np.array([-230.0, 10, -190])], 21, 21, 44, W.BLUE, normal=Z)
    for q in range(3):
        w.plate(c + np.array([-14.0 + 46 * q, 88 + 6 * q, 20]), Z, W.unit(UP + X * (0.2 + 0.4 * q)), (9, 9, 50), W.BLUE)


def drawer(w):
    """Boxes with walls between them; the floor and the walls go away to the back."""
    r = np.random.default_rng(31); XS = (-900.0, -540.0, -180.0, 180.0, 540.0, 900.0); w.part = "wall between the boxes"
    for x in XS:
        for k in range(8):
            z = 620.0 - 134 * k; p = np.array([x, -620.0, z])
            if 640 < np.linalg.norm(p) < 1090:
                w.plate(p, X, Z, (150, 20, 124), GOLD)
    for z in (120.0, -420.0):
        for q in range(10):
            p = np.array([-810.0 + 180 * q, -630.0, z])
            if 640 < np.linalg.norm(p) < 1090:
                w.plate(p, Z, X, (120, 18, 150), GOLD)
    w.part = "floor of the drawer"
    for i in range(5):
        for k in range(7):
            p = np.array([-720.0 + 360 * i, -722.0, 520.0 - 152 * k])
            if np.linalg.norm(p) < 1085:
                w.plate(p, UP, Z, (322, 11, 138), JADE)
    w.part = "note in its slot"
    for i in range(4):
        c = np.array([-720.0 + 360 * i, -640.0, 380.0])
        if i == 1:
            continue
        for m in range(4):
            w.plate(c + UP * (18 * m - 30) + X * r.uniform(-8, 8), W.unit(UP + X * r.uniform(-0.06, 0.06)), Z, (190, 8, 330), (RUBY, W.BLUE)[m % 2])
        w.part = "spring clip"; w.rod([c + np.array([0, 44.0, -190]), c + np.array([0, 90.0, -80]), c + np.array([0, 40.0, 60])], 40, 13, 46, W.BLUE, normal=UP); w.part = "note in its slot"
    w.part = "the twenty"; c = np.array([-360.0, -600.0, 420.0]); f = W.unit(np.array([0.0, 0.75, 1.0])); s = X; u = np.cross(f, s)
    for i in range(6):
        for j in range(3):
            if (i, j) != (5, 2):
                w.plate(c + s * (44 * i - 110) + u * (42 * j - 42) + f * 7 * math.sin(i), f, s, (39, 9, 41), W.BLUE if j == 1 and 0 < i < 5 else RUBY)
    w.part = "number on the twenty"; write_(w, "20", c + f * 22, f, u, 9.0, 8, GOLD); w.part = "coin in a cup"
    for i in range(5):
        for q in range(15):
            p = np.array([-720.0 + 360 * i + r.uniform(-120, 120), -640.0 + 20 * (q % 4), -110.0 + r.uniform(-190, 170)])
            if 640 < np.linalg.norm(p) < 1080:
                w.ring(p, W.unit(UP + r.uniform(-0.5, 0.5, 3)), 32, 11, 26, 11, (GOLD, W.BLUE, RUBY)[i % 3])
    w.part = "foreign coin with a hole in it"; w.ring(np.array([330.0, -560.0, 700.0]), W.unit(UP + Z), 44, 11, 22, 14, JADE); w.part = "button in with the pennies"; c = np.array([210.0, -590.0, 710.0]); g = W.unit(UP + Z); w.ring(c, g, 30, 12, 13, 12, RUBY)
    for q in range(4):
        a = math.pi / 4 + math.pi / 2 * q; w.plate(c + X * 11 * math.cos(a) + np.cross(g, X) * 11 * math.sin(a), g, X, (6, 8, 6), W.BLUE)


def works(w):
    w.part = "key lever"
    for j in range(11):
        x = -750.0 + 150 * j; P = [np.array([x * 0.72, 560.0, -560.0]), np.array([x * 0.90, 640.0 + 24 * (j % 2), 0.0]), np.array([x, 640.0 - 0.00022 * x * x, 520.0])]; P = [p for p in W.resample(np.array(P), 92.0) if 640 < np.linalg.norm(p) < 1080]
        for i in range(len(P) - 1):
            w.plate((P[i] + P[i + 1]) / 2, X, W.unit(P[i + 1] - P[i]), (44, 17, 86), RUBY if j % 2 else W.BLUE)
    w.part = "key top"
    for j in range(9):
        x = -600.0 + 150 * j; c = np.array([x, 590.0 - 0.0003 * x * x, 620.0]); w.ring(c, Z, 44, 18, 13, 15, GOLD); write_(w, "123456789"[8 - j], c + Z * 10, Z, UP, 6.0, 7, W.BLUE); w.part = "key top"
    w.part = "cog"
    for e in (-1, 1):
        for k in range(4):
            c = np.array([880.0 * e, 130.0 - 60 * (k % 2), 380.0 - 210 * k]); R = 92; w.ring(c, X, R, 26, 24, 18, GOLD if k % 2 else JADE); w.ring(c, X, 26, 32, 26, 8, RUBY)
            for q in range(14):
                a = 2 * math.pi * q / 14; o = np.array([0, math.cos(a), math.sin(a)]); w.plate(c + o * (R + 24), X, o, (20, 24, 26), GOLD if k % 2 else JADE)
            for q in range(5):
                a = 2 * math.pi * q / 5; o = np.array([0, math.cos(a), math.sin(a)]); w.plate(c + o * 58, X, o, (13, 14, 44), W.BLUE)
    w.part = "big spring"
    for e in (-1, 1):
        for q in range(12):
            c = np.array([850.0 * e, -300.0, 430.0 - 70 * q])
            if np.linalg.norm(c) < 1060:
                w.ring(c, W.unit(Z + UP * 0.3), 50, 13, 13, 12, W.BLUE)
    w.part = "paper roll with sums on it"; c = np.array([660.0, 380.0, 640.0]); w.ring(c, X, 52, 60, 22, 14, W.BLUE); w.rod([c + np.array([0, 40.0, 40]), c + np.array([-20.0, -60, 72]), c + np.array([-50.0, -190, 80]), c + np.array([-60.0, -250, 110])], 76, 8, 40, W.BLUE, normal=Z)
    for q in range(6):
        w.plate(c + np.array([-20.0 - 6 * q, -50 - 27 * q, 86]), Z, X, (6, 6, 50 - 12 * (q % 3)), RUBY)


def shop(w):
    w.part = "finger on the key"; c = np.array([170.0, 560.0, 700.0]); w.rod([c + np.array([150.0, 150, 30]), c + np.array([70.0, 90, 40]), c + np.array([0, 20.0, 0])], 48, 44, 40, GOLD, normal=Z); w.plate(c + np.array([12.0, 34, 32]), Z, W.unit(-X - UP), (27, 9, 34), W.BLUE); w.part = "lady who is still polite"; c = np.array([-690.0, 260.0, 650.0]); folk(w, c - UP * 100, W.unit(np.array([0.5, 0, 1.0])), RUBY, 1.5, JADE); w.plate(c + np.array([64.0, -44, 26]), Z, X, (40, 20, 50), GOLD); w.ring(c + np.array([64.0, -14, 26]), Z, 17, 6, 6, 9, GOLD); w.part = "man with his arms folded"; c = np.array([700.0, 80.0, 660.0]); folk(w, c - UP * 100, W.unit(np.array([-0.5, 0, 1.0])), JADE, 1.5, GOLD); w.plate(c + np.array([-6.0, -30, 34]), Z, UP, (44, 8, 84), W.BLUE); w.plate(c + np.array([-6.0, 22, 44]), Z, X, (15, 18, 70), GOLD); w.part = "queue"
    for q in range(5):
        folk(w, np.array([-830.0 - 6 * q, -120.0 + 6 * q, 560.0 - 96 * q]), X, (GOLD, RUBY, JADE, W.BLUE, GOLD)[q], 0.9, (JADE, W.BLUE, RUBY, GOLD, RUBY)[q])
    w.part = "mousetrap"; c = np.array([540.0, -480.0, 700.0]); g = W.unit(UP + Z * 0.8); w.plate(c, g, X, (76, 13, 130), GOLD)
    for q in range(4):
        w.ring(c + g * 16 + X * (13 * q - 20), X, 11, 7, 7, 8, W.BLUE)
    w.plate(c + g * 17 + X * 46, g, X, (22, 14, 22), JADE); w.rod([c + g * 16 + np.cross(g, X) * 26 - X * 10, c + g * 16 + np.cross(g, X) * 26 - X * 56, c + g * 16 - np.cross(g, X) * 26 - X * 56, c + g * 16 - np.cross(g, X) * 26 - X * 10], 7, 7, 26, W.BLUE, normal=g); w.part = "ball of string"; c = np.array([-600.0, -430.0, 680.0])
    for q in range(6):
        w.ring(c, W.unit(np.array([math.cos(q * 0.9), math.sin(q * 0.9), 0.5 * math.cos(q * 2)])), 50, 13, 10, 16, RUBY if q % 2 else W.BLUE)
    w.part = "cat asleep on the receipts"; c = np.array([20.0, -590.0, 760.0])
    for m in range(9):
        a = 0.5 + 0.60 * m; w.ring(c + np.array([math.cos(a) * 62, 8, math.sin(a) * 34]), np.array([-math.sin(a), 0, math.cos(a) * 0.55]) / np.linalg.norm([-math.sin(a), 0, math.cos(a) * 0.55]), 30 - 15 * (m > 6), 32, 13, 11, RUBY if m % 3 else GOLD)
    orb(w, c + np.array([-20.0, 34, 40]), np.array([30, 25, 26]), 14, GOLD, 11)
    for e in (-1, 1):
        w.plate(c + np.array([-20.0 + 18 * e, 62, 40]), Z, W.unit(UP + X * 0.3 * e), (17, 8, 24), RUBY); w.plate(c + np.array([-20.0 + 12 * e, 36, 68]), Z, W.unit(X + UP * 0.3 * e), (5, 5, 13), JADE)
    w.part = "hook in a row"
    for q in range(5):
        c = np.array([330.0 + 62 * q, 470.0, 730.0 - 14 * q]); w.rod([c + UP * 40, c, c + np.array([16.0, -22, 0]), c + np.array([32.0, -6, 0]), c + np.array([32.0, 12, 0])], 8, 8, 18, W.BLUE, normal=Z)


def build(w):
    bell(w)
    shop(w)
    drawer(w)
    works(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "button of the bell", "bell", "lip of the bell", "back of the bell", "hammer of the bell", "wall between the boxes", "floor of the drawer", "note in its slot", "spring clip", "the twenty", "number on the twenty", "coin in a cup", "foreign coin with a hole in it", "button in with the pennies", "key lever", "key top", "cog", "big spring", "paper roll with sums on it", "finger on the key", "lady who is still polite", "man with his arms folded", "queue", "mousetrap", "ball of string", "cat asleep on the receipts", "hook in a row")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Keys", "cytoplasm": ("Coin", "streams"), "sky": "Coal"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
