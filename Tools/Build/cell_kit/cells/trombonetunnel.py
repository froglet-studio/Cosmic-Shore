"""A railway tunnel, two miles in, with a man in it who has been asked not to do it at home."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "trombonetunnel"
SEED = 5439
NAME = "The Next Train Is Not until Ten Past"
DESCRIPTION = "His wife said not in the house. The neighbours said not in the street. The farmer said not near the cows. So he comes down here on Tuesdays, between the six fifteen and the ten past seven. The core is his face, with his cheeks blown out. He is very happy. It is only the one tune, and he does not know the end of it, so he goes round again. In a tunnel it comes back to you, and there are two of you, and then there are four. The bats have got cotton wool in. They hang here all in a row, with their eyes shut, saying nothing, and the small ones are being told that it will not last for ever. There is an old bat at the end who has taken hers out. She thinks that he is getting better. She has started to move one foot."
ORIGIN = {
    "maker": "an old bat",
    "today": "moving one foot",
    "needs": "a face with two huge round cheeks and shut eyes behind a gold bell, a slide that comes right out towards you with a hand on it, a brick tunnel in rings with rails and sleepers that run away, notes that go round the walls and come back, bats in a row upside down with white tufts in their ears, one of them with its eyes open and a foot in the air, a lamp on a hook, a music stand with one sheet, a flask, a bicycle against the wall, a cat with its paws over its ears, a signal, a round light a long way behind, drips, and a sign with a number",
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
def horn(w):
    """The bell stands at his lips and leans down to one side, the slide comes out at you."""
    a = np.array([0, -190.0, 520.0]); w.part = "slide of the trombone"; g = W.unit(np.array([0.30, -0.30, 1.0])); s = W.unit(np.cross(UP, g))
    for e in (-1, 1):
        w.rod([a + s * 34 * e + g * 30, a + s * 34 * e + g * 520], 20, 20, 62, GOLD, normal=UP)
    for q in range(7):
        t = math.pi * q / 6; w.plate(a + g * (524 + 34 * math.sin(t)) + s * 34 * math.cos(t), UP, W.unit(-s * math.sin(t) + g * math.cos(t)), (20, 22, 20), GOLD)
    for m in (60, 330):
        w.plate(a + g * m, UP, s, (18, 18, 60), RUBY)
    w.part = "mouthpiece"; w.ring(a + g * 4, g, 32, 30, 20, 10, W.BLUE); w.part = "hand on the slide"; c = a + g * 330 + X * 10
    for q in range(4):
        w.plate(c - UP * 30 + g * (26 * q - 40), W.unit(UP), s, (23, 26, 116), GOLD if q % 2 else W.BLUE)
    w.rod([c - UP * 46, c + np.array([150.0, -120, -60])], 86, 62, 44, RUBY, normal=UP); w.part = "bell of the trombone"; c = np.array([-420.0, -150.0, 560.0]); g = W.unit(np.array([-0.18, 0.05, 1.0]))
    for m in range(8):
        R = 26 + 5 * m + 0.0 + 2.0 * max(0, m - 3) ** 2.55; w.ring(c + g * (34 * m - 60), g, R, 34, 16, 12 + 2 * m, GOLD if m < 7 else RUBY)
    w.part = "tube of the trombone"; w.rod([c - g * 70, c - g * 110 + X * 90 - UP * 40, a + np.array([-120.0, -60, 30]), a + np.array([-40.0, -20, 24])], 26, 26, 44, GOLD, normal=UP)


def face_(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)])
    for e in (-1, 1):
        w.part = "cheek blown out"; d = f(0.62 * e, -0.26); s = W.unit(np.cross(UP, d)); u = np.cross(d, s)
        for i in range(70):
            r = math.sqrt((i + 0.5) / 70) * 1.35; a = 2.399963 * i; n = W.unit(d * math.cos(r) + (s * math.cos(a) + u * math.sin(a)) * math.sin(r)); w.plate(d * 440 + n * 172, n, W.unit(np.cross(n, u)), (42, 16, 42), RUBY if r < 0.75 else GOLD)
        w.part = "eye shut for joy"
        for q in range(9):
            t = (q - 4) / 4; g = f(0.34 * e + 0.19 * t, 0.26 - 0.10 * t * t); w.plate(g * 512, g, W.unit(np.cross(UP, g) - UP * 0.9 * t), (24, 24, 32), RUBY)
        w.part = "his brow"
        for q in range(6):
            t = (q - 2.5) / 2.5; g = f(0.34 * e + 0.24 * t, 0.56 - 0.07 * t * t); w.plate(g * 514, g, W.unit(np.cross(UP, g) - UP * 0.4 * t), (34, 26, 46), W.BLUE)
    w.part = "his nose"; w.rod([f(0, 0.24) * 505, f(0, 0.10) * 524, f(0, -0.04) * 538], 66, 60, 44, GOLD, normal=Z, taper=lambda t: 0.6 + 0.5 * t); w.part = "his lips"
    for q in range(10):
        t = 2 * math.pi * q / 10; g = f(0.09 * math.cos(t), -0.36 + 0.08 * math.sin(t)); w.plate(g * 506, g, W.unit(np.array([-math.sin(t), math.cos(t), 0])), (18, 24, 26), RUBY)
    w.part = "his face"; N = 520
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); hair = (d[2] < 0.12 and d[1] > -0.6) and d[1] < 0.75; w.plate(d * (496 if hair else 484), d, W.unit(np.cross(d, UP) + 0.01 * X), (54, 20 if hair else 15, 58), W.BLUE if hair else GOLD)
    w.part = "his bow tie"
    for e in (-1, 1):
        for m in range(4):
            w.plate(np.array([(34.0 + 34 * m) * e, -520.0 - 0 * m, 250.0]), W.unit(Z - UP * 0.4), UP, (32, 22, 50 + 24 * m), RUBY if m % 2 else W.BLUE)


def tunnel(w):
    w.part = "brick of the tunnel"
    for k in range(15):
        z = 700.0 - 82 * k; n = 34
        for q in range(n):
            b = -0.62 + (math.pi + 1.24) * (q + 0.5 * (k % 2)) / n; o = np.array([math.cos(b), math.sin(b), 0]); p = o * 860 + Z * z
            if np.linalg.norm(p) < 1108:
                w.plate(p, o, np.array([-o[1], o[0], 0]), (78, 30, 860 * (math.pi + 1.24) / n - 5), RUBY if k % 5 == 0 else JADE if (3 * q + 5 * k) % 7 < 2 else W.BLUE)
    w.part = "sleeper"
    for k in range(13):
        z = 760.0 - 104 * k; p = np.array([0, -640.0, z])
        for x in range(-2, 3):
            q = p + X * 172 * x
            if np.linalg.norm(q) < 1090:
                w.plate(q, UP, X, (60, 30, 169), GOLD if k % 2 else JADE)
    w.part = "rail"
    for e in (-1, 1):
        w.rod([np.array([270.0 * e, -600.0, 800.0]), np.array([270.0 * e, -600.0, -780.0])], 34, 44, 100, W.BLUE, normal=UP)
    w.part = "round light a long way behind"; w.ring(np.array([0, 640.0, -640.0]), Z, 120, 26, 30, 22, JADE); w.ring(np.array([0, 640.0, -640.0]), Z, 60, 26, 60, 12, W.BLUE)


def notes(w):
    w.part = "note that comes back"
    for q in range(18):
        a = 0.15 + 2.85 * q / 17; z = 480.0 - 260 * math.sin(3.0 * a); o = np.array([math.cos(a), math.sin(a), 0]); c = o * (690 + 40 * math.sin(5 * a)) + Z * z; T = (RUBY, GOLD, JADE)[q % 3]
        w.ring(c, W.unit(Z + X * 0.2), 24, 20, 20, 9, T); w.plate(c + np.array([28.0, 58, 0]), Z, UP, (9, 9, 104), T)
        if q % 2:
            w.plate(c + np.array([46.0, 98, 0]), Z, W.unit(X - UP * 0.6), (18, 9, 42), T)
        else:
            w.plate(c + np.array([84.0, 104, 0]), Z, X, (18, 9, 100), T); w.plate(c + np.array([132.0, 58, 0]), Z, UP, (9, 9, 84), T); w.ring(c + np.array([106.0, 2, 0]), Z, 22, 20, 18, 9, T)


def bats(w):
    w.part = "bar that the bats hang on"; w.rod([np.array([-640.0, 650.0, 560.0]), np.array([640.0, 650.0, 560.0])], 18, 18, 80, GOLD, normal=Z)
    for q in range(7):
        c = np.array([-540.0 + 180.0 * q, 545.0, 570.0]); old = q == 0; k = 0.72 if q in (2, 4) else 1.0; w.part = "bat with cotton wool in"; orb(w, c, np.array([40, 56, 36]) * k, 28, RUBY, 13); h = c - UP * 78 * k + Z * 8; orb(w, h, 34 * k, 20, RUBY, 12)
        for e in (-1, 1):
            w.plate(c + np.array([48.0 * e * k, -4, 8]), W.unit(X * e + Z * 0.8), W.unit(UP + X * 0.15 * e), (46 * k, 9, 128 * k), JADE if q % 2 else GOLD); w.part = "foot of a bat"; w.plate(c + np.array([16.0 * e, 78 * k, 0]) + (np.array([40.0, 0, 40]) if old and e > 0 else 0), Z, W.unit(UP + (X * 1.2 if old and e > 0 else 0)), (8, 8, 40), W.BLUE); w.part = "cotton wool"
            if not old:
                orb(w, h + np.array([26.0 * e, -26 * k, 0]), 13, 8, W.BLUE, 7)
            w.part = "ear of a bat"; w.plate(h + np.array([16.0 * e, -62 * k, 0]), Z, W.unit(-UP + X * 0.3 * e), (18, 9, 40 * k), GOLD); w.part = "eye of a bat"
            if old:
                w.ring(h + np.array([15.0 * e, 0, 46]), Z, 11, 9, 9, 8, W.BLUE)
            else:
                w.plate(h + np.array([13.0 * e, 2, 46 * k]), Z, X, (6, 8, 17), W.BLUE)
            w.part = "bat with cotton wool in"


def other(w):
    w.part = "music stand with one sheet"; c = np.array([560.0, -330.0, 620.0]); f = W.unit(np.array([0.35, 0.3, -1.0])); f = -f; s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.plate(c, f, s, (150, 9, 210), W.BLUE); w.rod([c - f * 14, c - UP * 250 - f * 20], 13, 13, 50, GOLD, normal=Z)
    for e in (-1, 1):
        w.rod([c - UP * 240 - f * 20, c + np.array([70.0 * e, -300, 10])], 11, 11, 40, GOLD, normal=Z)
    for m in range(5):
        w.plate(c + f * 9 + u * (26 * m - 52), f, s, (5, 6, 180), JADE)
    for m in range(5):
        w.plate(c + f * 17 + s * (36 * m - 72) + u * (-20 + 13 * (m * 2 % 5)), f, s, (16, 7, 18), RUBY)
    w.part = "flask"; c = np.array([330.0, -560.0, 790.0])
    for m in range(5):
        w.ring(c + UP * 28 * m, UP, 34 if m < 4 else 24, 26, 14, 10, RUBY if m % 2 else JADE)
    w.part = "bicycle against the wall"; c = np.array([-690.0, -390.0, 420.0]); f = W.unit(np.array([0.75, 0, 0.66])); s = W.unit(np.cross(UP, f)); W1, W2 = c - s * 150, c + s * 150
    for h in (W1, W2):
        w.ring(h, f, 104, 12, 16, 26, RUBY)
        for q in range(8):
            a = 2 * math.pi * q / 8; g = s * math.cos(a) + UP * math.sin(a); w.plate(h + g * 52, f, g, (4, 5, 84), W.BLUE)
    A, B, C = c + UP * 0 - s * 10, c - s * 60 + UP * 130, c + s * 100 + UP * 130
    for a, b in ((W1, A), (A, B), (B, C), (C, A), (W1, B), (C, W2), (C, C + UP * 40)):
        w.plate((a + b) / 2, f, b - a, (13, 13, max(20, np.linalg.norm(b - a) - 16)), GOLD)
    w.plate(B + UP * 24, UP, s, (24, 14, 62), RUBY); w.plate(C + UP * 62, UP, s, (14, 12, 70), RUBY); w.part = "cat with its paws over its ears"; c = np.array([-250.0, -590.0, 760.0]); orb(w, c, np.array([62, 58, 50]), 36, JADE, 14); h = c + UP * 88 + Z * 16; orb(w, h, 46, 28, JADE, 12)
    for e in (-1, 1):
        w.plate(h + np.array([28.0 * e, 50, 0]), Z, W.unit(UP + X * 0.3 * e), (24, 14, 34), RUBY); w.rod([c + np.array([44.0 * e, 26, 30]), c + np.array([82.0 * e, 80, 30]), h + np.array([42.0 * e, 30, 26])], 24, 22, 32, GOLD, normal=Z); w.plate(h + np.array([17.0 * e, 4, 46]), Z, W.unit(X + UP * 0.5 * e), (7, 8, 22), RUBY)
    w.part = "lamp on a hook"; c = np.array([700.0, 180.0, 560.0])
    for m in range(4):
        w.ring(c + UP * 30 * m, UP, (34, 40, 40, 30)[m], 27, 11, 10, GOLD if m in (0, 3) else W.BLUE)
    w.rod([c + UP * 108, c + UP * 170 + X * 40], 8, 8, 40, RUBY, normal=Z); w.part = "signal"; c = np.array([-760.0, 60.0, 480.0]); f = W.unit(np.array([0.5, 0, 1.0])); w.plate(c, f, UP, (90, 34, 210), JADE)
    for m, T in ((60, RUBY), (-10, GOLD), (-76, W.BLUE)):
        w.ring(c + UP * m + f * 24, f, 28, 16, 24, 10, T)
    w.part = "drip"
    for q in range(12):
        w.plate(np.array([-560.0 + 100 * q, 420.0 - 63 * (q * 5 % 7), 640.0]), Z, UP, (10, 10, 34), JADE)


def build(w):
    horn(w)
    face_(w)
    bats(w)
    other(w)
    notes(w)
    tunnel(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "slide of the trombone", "mouthpiece", "hand on the slide", "bell of the trombone", "tube of the trombone", "cheek blown out", "eye shut for joy", "his brow", "his nose", "his lips", "his face", "his bow tie", "bar that the bats hang on", "bat with cotton wool in", "foot of a bat", "cotton wool", "ear of a bat", "eye of a bat", "music stand with one sheet", "flask", "bicycle against the wall", "cat with its paws over its ears", "lamp on a hook", "signal", "drip", "note that comes back", "brick of the tunnel", "sleeper", "rail", "round light a long way behind")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Rails", "cytoplasm": ("Nightshift", "rings"), "sky": "Nighttrain"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.0},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Marram", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Badger", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
