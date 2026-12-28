"""Outside the gate of Castle Dunwoddie, on the ninth day of the siege, at five past one."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "backattwo"
SEED = 5514
NAME = "He Pulls It Up at Lunch"
DESCRIPTION = "It is the biggest army that anybody ever put together. It has got ladders, and it has got a tower on wheels, and it has come eight hundred miles. The core is the elephant. He was brought to knock on the door. They had just got into their lines when a man called Wat put his head over the wall and said that he was sorry, but he always pulls it up at lunch. He said that he would be back at two. He hung out the card. Nobody knew what to say. The general looked at his book, and it is not in there. So they have all sat down. They have got sandwiches. Somebody has lent the elephant a napkin, and he has tucked it in. He is hoping that there will be some left over. There was a hole in the wall round the back the whole time, but it said Tradesmen, and nobody liked to. On the first day they were very angry about it. Now they all look forward to it. Wat has started to bring down a cake."
ORIGIN = {
    "maker": "the elephant",
    "today": "who has tucked in his napkin",
    "needs": "a very big elephant's head with wide ears, small kind eyes, two tusks, a trunk that curls up with a sandwich in it and a napkin, rows of soldiers with round shields and pointed helmets on both sides who sit and go away from you, long ladders, a tower on wheels, tents, two round castle towers near you with notched tops, chains for a drawbridge, a card that says BACK AT 2, a moat with a duck and a lily, a keeper with a pie, and a cake with a cherry",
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
def elephant(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); w.part = "sandwich in the trunk"; c = np.array([190.0, -150.0, 800.0])
    for m, T in enumerate((GOLD, RUBY, W.BLUE, GOLD)):
        for q in range(3):
            w.plate(c + UP * (15 * m - 22) + Z * (24 * q - 24), UP, X, (22, 13, 108 - 30 * q), T)
    w.part = "trunk of the elephant"; P = W.resample(np.array([f(0, 20.0, 520), f(0, -90.0, 580), np.array([-6.0, -220.0, 610.0]), np.array([-10.0, -360.0, 640.0]), np.array([30.0, -470.0, 690.0]), np.array([110.0, -480.0, 740.0]), np.array([180.0, -400.0, 775.0]), np.array([196.0, -290.0, 795.0]), np.array([190.0, -210.0, 800.0])]), 42.0)
    for i in range(len(P) - 1):
        t = i / (len(P) - 1); w.ring((P[i] + P[i + 1]) / 2, W.unit(P[i + 1] - P[i]), 104 * (1 - 0.62 * t), 37, 26, 16, RUBY if i % 3 == 2 and i > 5 else JADE)
    w.part = "tusk"
    for e in (-1, 1):
        w.rod([f(e * 170, -210.0, 520), np.array([e * 214.0, -330.0, 560.0]), np.array([e * 250.0, -390.0, 650.0]), np.array([e * 250.0, -350.0, 740.0])], 58, 54, 52, W.BLUE, normal=X, taper=lambda t: 1 - 0.7 * t)
    w.part = "kind eye"
    for e in (-1, 1):
        p = f(e * 172, 96.0, 520); g = W.unit(p + Z * 200); w.ring(p + g * 16, g, 13, 18, 24, 9, RUBY); w.ring(p + g * 4, g, 46, 18, 28, 14, W.BLUE); w.rod([p + g * 12 + X * 66 * k + UP * (62 - 24 * k * k + 8 * k * -e) for k in (-1.0, -0.35, 0.35, 1.0)], 24, 24, 42, GOLD, normal=g)
        for k in (-1, 0, 1):
            w.plate(p + g * 14 + np.array([e * (66 + 6 * k), 8.0 + 24 * k, 0]), g, W.unit(X * e + UP * 0.4 * k), (9, 10, 38), RUBY)
    w.part = "crease on the forehead"
    for m in range(4):
        y = 210.0 + 48 * m; w.rod([f(x, y + 0.0009 * x * x, 520) for x in np.linspace(-150 + 14 * m, 150 - 14 * m, 7)], 11, 17, 46, RUBY, normal=Z)
    w.part = "napkin"
    for e in (-1, 1):
        w.plate(f(e * 96, -300.0, 545) + Z * 0, W.unit(Z + X * 0.25 * e), W.unit(UP + X * 0.45 * e), (118, 13, 150), W.BLUE)
    w.part = "side of the head"
    for m in range(17):
        b = -1.34 + 0.166 * m; R = 484 * math.cos(b); n = max(6, int(2 * math.pi * R / 88))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 486, d, np.array([-math.sin(a), 0, math.cos(a)]), (76, 18, 2 * math.pi * R / n - 5), JADE)
    w.part = "ear of the elephant"
    for e in (-1, 1):
        for m in range(6):
            for q in range(5):
                u, v = (q + 0.5) / 5, 1 - (m + 0.5) / 3; wd = 430 * math.sqrt(max(0.05, 1 - (v * 0.95) ** 2)) * (1.0 if v > -0.2 else 0.86); p = np.array([e * (500 + wd * u), 60 + 300 * v, 60 + 90 * u - 60 * u * u]); w.plate(p, W.unit(Z - X * 0.24 * e), X, (94, 16, wd / 5 - 6), GOLD if q == 4 or m in (0, 5) else RUBY)


def soldier(w, c, e, k):
    f = W.unit(np.array([-0.55 * e, 0.05, 0.85])); s = W.unit(np.cross(UP, f)); h = c + UP * 66; T = (RUBY, GOLD, W.BLUE)[k % 3]; w.part = "eye of a soldier"
    for g in (-1, 1):
        w.plate(h + s * 12 * g + f * 32 + UP * 3, f, UP, (9, 9, 12), JADE)
    w.part = "round shield"; p = c + s * 48 * (1 if k % 2 else -1) + f * 26 - UP * 8; w.ring(p + f * 10, f, 9, 12, 16, 7, GOLD if T != GOLD else RUBY); w.ring(p, f, 29, 11, 18, 11, T); w.part = "sandwich"; w.plate(c + f * 46 + UP * 22, UP, s, (24, 13, 42), W.BLUE if T != W.BLUE else GOLD); w.part = "soldier who sits"; orb(w, h, 30, 13, GOLD if T != GOLD else W.BLUE, 9)
    for m in range(3):
        w.ring(h + UP * (22 + 17 * m), UP, 31 - 10 * m, 16, 12, 9 - m, T)
    for m in range(2):
        w.ring(c + UP * (22 - 27 * m), UP, 26 + 5 * m, 26, 14, 9, T)
    for g in (-1, 1):
        w.rod([c + s * 17 * g - UP * 32 + f * 16, c + s * 22 * g - UP * 24 + f * 60, c + s * 22 * g - UP * 48 + f * 78], 16, 16, 30, JADE, normal=UP)


def army(w):
    k = 0
    for e in (-1, 1):
        for q in range(6):
            for x in (640.0, 790.0):
                c = np.array([x * e, -420.0 + 0.09 * (x - 640), 440.0 - 170 * q - 60 * (x > 700)]); k += 1
                if 640 < np.linalg.norm(c) < 1040:
                    soldier(w, c, e, k + q)
        for q in range(4):
            a = np.array([930.0 * e, -480.0, 250.0 - 190 * q]); b = np.array([800.0 * e, 330.0 + 30 * q, 210.0 - 190 * q]); b = b * min(1.0, 1060 / np.linalg.norm(b)); a = a * min(1.0, 1090 / np.linalg.norm(a)); w.part = "rung of a ladder"; L = np.linalg.norm(b - a); d = W.unit(b - a)
            for m in range(11):
                p = a + d * L * (m + 0.7) / 11.4; w.plate(p, X, Z, (13, 13, 66), GOLD)
            w.part = "long ladder"
            for z in (-1, 1):
                w.rod([a + Z * 42 * z, b + Z * 42 * z], 17, 17, 90, RUBY if q % 2 else JADE, normal=X)
        for q in range(3):
            c = np.array([(480.0 + 40 * q) * e, -330.0, -640.0 - 60 * q]) if q else np.array([700.0 * e, 500.0, -330.0]); w.part = "tent"
            if q:
                for m in range(4):
                    w.ring(c + UP * (44 * m), UP, 122 - 30 * m, 42, 16, 12, W.BLUE if m % 2 else RUBY)
    w.part = "ground"
    for i in range(-6, 7):
        for j in range(-8, 4):
            p = np.array([140.0 * i + 60 * (j % 2), -590.0, 124.0 * j]); q = np.linalg.norm(p)
            if 600 < q < 1080:
                w.plate(p, UP, X, (108, 14, 126), GOLD if (i * 2 + j) % 4 else JADE)


def castle(w):
    for e in (-1, 1):
        c = np.array([600.0 * e, 0.0, 690.0]); w.part = "notched top"
        for q in range(9):
            a = 2 * math.pi * q / 9; o = np.array([math.cos(a), 0, math.sin(a)]); w.plate(c + o * 98 + UP * 330, o, UP, (42, 26, 62), W.BLUE)
        w.part = "arrow slit"; w.plate(c + np.array([-10.0 * e, 180, 94]), Z, UP, (13, 13, 84), RUBY); w.plate(c + np.array([-10.0 * e, 190, 94]), Z, X, (13, 13, 44), RUBY); w.part = "castle tower"
        for m in range(9):
            y = 270.0 - 62 * m; R = 92.0 if m else 104.0; n = 11
            for q in range(n):
                a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; o = np.array([math.cos(a), 0, math.sin(a)]); p = c + o * R + UP * y
                if np.linalg.norm(p) < 1080:
                    w.plate(p, o, np.array([-math.sin(a), 0, math.cos(a)]), (56, 20, 2 * math.pi * R / n - 5), W.BLUE if m % 3 else RUBY)
        w.part = "chain of the bridge"
        for i, p in enumerate(W.resample(np.array([np.array([480.0 * e, 250.0, 720.0]), np.array([380.0 * e, 120.0, 800.0]), np.array([330.0 * e, -80.0, 860.0])]), 30.0)):
            w.ring(p, X if i % 2 else Z, 14, 9, 8, 8, GOLD)


def lunch(w):
    w.part = "letters on the card"; c = np.array([0, 500.0, 690.0]); g = W.unit(Z - UP * 0.3); s = X; u = np.cross(g, s); write_(w, "BACK", c + g * 15 + u * 42, g, u, 8.5, 11, GOLD); write_(w, "AT 2", c + g * 15 - u * 48, g, u, 8.5, 11, GOLD); w.part = "card"
    for m in (-1, 1):
        w.plate(c + u * 47 * m, g, s, (90, 10, 270), RUBY)
    for e in (-1, 1):
        w.rod([c + s * 110 * e + u * 96, c + s * 40 * e + u * 170], 9, 9, 30, W.BLUE, normal=g)
    w.part = "eye of the keeper"; h = np.array([-360.0, 420.0, 720.0]); f = W.unit(np.array([0.3, -0.15, 1.0])); s = W.unit(np.cross(UP, f))
    for e in (-1, 1):
        w.rod([h + (s * (0.38 * e + 0.17 * t) + UP * (0.16 + 0.10 * (1 - t * t)) + f * 1.02) * 52 for t in (-1.0, 0.0, 1.0)], 9, 10, 14, RUBY, normal=f); w.part = "full cheek"; w.ring(h + (s * 0.56 * e - UP * 0.28 + f * 0.86) * 54, f, 9, 13, 16, 9, RUBY); w.part = "eye of the keeper"
    w.part = "keeper at lunch"; orb(w, h, np.array([56, 50, 50]), 28, GOLD, 11); w.ring(h + UP * 34, UP, 56, 14, 20, 14, JADE); w.ring(h + UP * 56, UP, 34, 28, 20, 11, JADE); w.ring(h - UP * 66, UP, 46, 42, 17, 12, JADE); w.part = "pie"; c = h + np.array([104.0, -56, 40]); w.ring(c, UP, 44, 30, 14, 12, GOLD); w.ring(c + UP * 22, UP, 28, 11, 40, 11, GOLD); w.ring(c + UP * 34, UP, 6, 12, 10, 7, RUBY); w.part = "cake with a cherry"; c = np.array([370.0, 420.0, 730.0])
    for m, T in enumerate((RUBY, W.BLUE, RUBY)):
        w.ring(c + UP * (29 * m - 30), UP, 62 - 7 * m, 26, 30, 13, T)
    orb(w, c + UP * 58, 14, 7, GOLD, 9); w.ring(c - UP * 52, UP, 66, 10, 36, 15, W.BLUE); w.part = "water of the moat"
    for m in range(4):
        for q in range(9):
            x = 128.0 * q - 512 + 40 * (m % 2); p = np.array([x, -560.0 + 10 * math.sin(q + m), 560.0 + 88 * m])
            if np.linalg.norm(p) < 1080:
                w.plate(p, W.unit(UP + Z * 0.2 * (-1) ** (q + m)), X, (76, 11, 118), W.BLUE if (q + 2 * m) % 3 else JADE)
    w.part = "duck in the moat"; c = np.array([-280.0, -470.0, 740.0]); h = c + np.array([50.0, 60, 10])
    for e in (-1, 1):
        w.plate(h + np.array([11.0 * e + 8, 6, 27]), Z, UP, (9, 9, 12), JADE)
    w.plate(h + np.array([34.0, -5, 10]), Z, X, (10, 20, 28), RUBY); orb(w, h, 27, 12, GOLD, 9); orb(w, c, np.array([64, 34, 38]), 22, GOLD, 10); w.part = "lily in the moat"; c = np.array([330.0, -500.0, 760.0]); w.ring(c, UP, 34, 9, 62, 11, JADE)
    for q in range(7):
        a = 2 * math.pi * q / 7; o = np.array([math.cos(a), 0, math.sin(a)]); w.plate(c + UP * 28 + o * 24, W.unit(o - UP * 0.4), W.unit(UP + o * 0.7), (20, 8, 46), RUBY)
    w.part = "tower on wheels"; c = np.array([-560.0, 40.0, -600.0])
    for m in range(6):
        for q in range(4):
            a = math.pi / 2 * q + 0.78; o = np.array([math.cos(a), 0, math.sin(a)]); w.plate(c + UP * (84 * m - 230) + o * (92 - 5 * m), o, W.unit(np.cross(UP, o)), (78, 16, 150 - 9 * m), (GOLD, RUBY)[m % 2])
    for e in (-1, 1):
        w.ring(c + np.array([84.0 * e, -300, 60]), X, 46, 24, 22, 12, JADE)


def build(w):
    elephant(w)
    lunch(w)
    castle(w)
    army(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "sandwich in the trunk", "trunk of the elephant", "tusk", "kind eye", "crease on the forehead", "napkin", "side of the head", "ear of the elephant", "eye of a soldier", "round shield", "sandwich", "soldier who sits", "rung of a ladder", "long ladder", "tent", "ground", "notched top", "arrow slit", "castle tower", "chain of the bridge", "letters on the card", "card", "eye of the keeper", "full cheek", "keeper at lunch", "pie", "cake with a cherry", "water of the moat", "duck in the moat", "lily in the moat", "tower on wheels")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Castle", "membrane": "Shutthedoorplease", "cytoplasm": ("Teacup", "layers"), "sky": "Madamorderedthefish"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
