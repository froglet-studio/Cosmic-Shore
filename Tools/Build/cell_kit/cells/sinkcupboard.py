"""The cupboard under a kitchen sink, from the very back, on a Sunday, with a man in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "sinkcupboard"
SEED = 5434
NAME = "He Has Told Her Not to Turn It On"
DESCRIPTION = "You live here. You are behind the bleach. The doors have come open, and all the light has come in, and with it a man on his back. The core is his face. It is the other way up. He has got a torch in his mouth, so nothing that he says is any use to anybody. He said that he did not need to pay someone. He has watched a man do it on a film, and the man on the film did it in four minutes, and he had both his doors on the same side. He has undone the big nut. He has undone the other one, that did not need undoing. He has got a bucket, and it is the one with the hole in it. He has told her not to turn it on, very clearly, round the torch. You can see her slippers from here. You can hear her say, what, love. You have started to move your things up to the top shelf."
ORIGIN = {
    "maker": "the thing at the back",
    "today": "moving its things",
    "needs": "a man's face upside down with a torch in his mouth, a big bent pipe with nuts on it, two thin pipes with taps, the bottom of the sink with the plug hole in it, a spanner in a hand, a bucket with a hole in it, bottles with triggers, two doors with bin bags hanging on one, rubber gloves, two slippers on tiles, a potato that has grown, a mouse with a suitcase, a sponge, a box of tablets, a drip that has got as far as his eye, a big spider plant pot, and a scrubbing brush",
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
def face_(w):
    """His face, the other way up: chin at the top, hair at the bottom."""
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)])
    for e in (-1, 1):
        w.part = "his eye"; d = f(0.36 * e, -0.20); w.ring(d * 512, d, 90, 26, 34, 22, W.BLUE); w.ring(d * 516, d, 54, 26, 28, 15, JADE); w.plate(d * 518, d, UP, (56, 24, 56), RUBY); w.plate(d * 534 + np.array([14.0, 14, 0]), d, UP, (20, 9, 20), W.BLUE); w.part = "his brow"
        for q in range(6):
            g = f((0.17 + 0.085 * q) * e, -0.47 + 0.02 * (q - 2) ** 2 * (0.7 if e > 0 else -0.2)); w.plate(g * 514, g, W.unit(np.cross(UP, g)), (34, 24, 42), RUBY)
    w.part = "his nose"; d = f(0, 0.06); w.rod([f(0, -0.16) * 505, f(0, 0.0) * 528, f(0, 0.13) * 540], 74, 62, 46, GOLD, normal=Z, taper=lambda t: 0.6 + 0.5 * t)
    for e in (-1, 1):
        w.plate(f(0.04 * e, 0.20) * 548, W.unit(f(0.04 * e, 0.20) + UP * 0.5), X, (26, 14, 24), RUBY)
    w.part = "torch in his mouth"; c = f(0, 0.46) * 505; g = W.unit(np.array([0.30, 0.18, 1.0]))
    for m in range(5):
        w.ring(c + g * (30 + 42 * m), g, 46 if m < 4 else 74, 40, 20, 14, JADE if m % 2 else RUBY)
    w.ring(c + g * 236, g, 52, 12, 46, 14, W.BLUE); w.part = "his moustache"
    for q in range(11):
        a = -0.30 + 0.06 * q
        if abs(a) > 0.02:
            g = f(a, 0.32 - 0.22 * abs(a)); w.plate(g * 514, g, W.unit(UP + np.cross(UP, g) * 0.5 * np.sign(a)), (28, 26, 58), RUBY)
    w.part = "his mouth"
    for q in range(12):
        t = 2 * math.pi * q / 12; g = f(0.17 * math.cos(t), 0.46 + 0.13 * math.sin(t)); w.plate(g * 506, g, W.unit(np.array([-math.sin(t), math.cos(t), 0])), (24, 26, 40), RUBY)
    w.part = "his face"; N = 520
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); hair = d[1] < -0.60 - 0.10 * math.sin(5 * a) or (d[2] < 0.1 and d[1] < 0.3); w.plate(d * (496 if hair else 484), d, W.unit(np.cross(d, UP) + 0.01 * X) if not hair else W.unit(d * d[1] - UP + 0.01 * Z), (54, 18 if hair else 15, 58), RUBY if hair else GOLD)
    w.part = "his ear"
    for e in (-1, 1):
        w.ring(np.array([528.0 * e, -30.0, 60.0]), W.unit(X * e + Z * 0.7), 72, 28, 26, 14, GOLD)


def pipes(w):
    w.part = "big bent pipe"; P = W.resample(np.array([[560.0, 760, 300], [570.0, 420, 360], [585.0, 180, 400], [560.0, 30, 430], [650.0, -110, 420], [770.0, -20, 390], [790.0, 160, 340], [830.0, 210, 200], [850.0, 220, 40]]), 46.0)
    for i in range(len(P)):
        g = W.unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); nut = i in (5, 6, 14, 15); w.part = "big nut" if nut else "big bent pipe"; w.ring(P[i], g, 88 if nut else 64, 44, 24, 8 if nut else 14, GOLD if nut else W.BLUE)
    for x, T, z in ((-590.0, RUBY, 380.0), (-720.0, JADE, 330.0)):
        w.part = "thin pipe"; w.rod([np.array([x, 770.0, z - 100]), np.array([x, 300.0, z]), np.array([x - 20, -260.0, z + 30]), np.array([x - 90, -480.0, z])], 34, 34, 52, T, normal=Z); w.part = "tap on a thin pipe"; c = np.array([x, 110.0, z + 44]); w.ring(c, Z, 58, 24, 18, 8, GOLD); w.plate(c, Z, X, (20, 22, 92), T)
    w.part = "drip"
    for q in range(7):
        w.plate(np.array([560.0 - 62 * q, -60.0 - 0.0 * q - 20 * q * (q - 6) * -0.4, 470.0 + 14 * q]), Z, W.unit(UP - X * 0.4), (20, 18, 32), JADE)
    w.part = "bottom of the sink"
    for x in range(-7, 8):
        for z in range(6):
            p = np.array([88.0 * x, 700.0 + 0.00055 * (88.0 * x) ** 2 * 0.5 , 520.0 - 88 * z])
            if math.hypot(p[0], p[2] - 340) > 128 and np.linalg.norm(p) < 1090:
                w.plate(p, W.unit(UP - X * 0.0005 * p[0]), X, (85, 26, 85), W.BLUE if (x + z) % 5 else JADE)
    w.part = "plug hole"
    for m in range(3):
        w.ring(np.array([0, 690.0, 340.0]), UP, 112 - 36 * m, 22, 14, 18 - 4 * m, GOLD if m % 2 else RUBY)


def cupboard(w):
    w.part = "door of the cupboard"
    for e in (-1, 1):
        for y in range(8):
            for q in range(3):
                p = np.array([(800.0 + 66 * q) * e, -540.0 + 146 * y, 40.0 - 142 * q])
                if np.linalg.norm(p) < 1105:
                    w.plate(p, W.unit(X * e * 0.9 + Z * 0.42), UP, (138, 24, 142), JADE if (y + q) % 5 else GOLD)
    w.part = "side of the cupboard"
    for e in (-1, 1):
        for y in range(8):
            for q in range(4):
                p = np.array([900.0 * e, -540.0 + 146 * y, 600.0 - 122 * q])
                if np.linalg.norm(p) < 1105:
                    w.plate(p, X * e, UP, (118, 24, 142), GOLD if (y + q) % 4 else RUBY)
    w.part = "floor of the cupboard"
    for x in range(-7, 8):
        for z in range(5):
            p = np.array([112.0 * x, -640.0, 640.0 - 100 * z])
            if np.linalg.norm(p) < 1105:
                w.plate(p, UP, X, (97, 22, 109), W.BLUE if (x + z) % 4 else RUBY)
    w.part = "kitchen floor"
    for x in range(-6, 7):
        for z in range(5):
            p = np.array([140.0 * x, -640.0 + 26 * z, 110.0 - 140 * z])
            if 520 < np.linalg.norm(p) < 1105:
                w.plate(p, UP, X, (136, 18, 136), JADE if (x + z) % 2 else W.BLUE)
    w.part = "slipper"
    for e in (0, 1):
        c = np.array([-650.0 - 120 * e, -470.0, -330.0 + 40 * e]); w.rod([c - Z * 110, c, c + Z * 120], 96, 50, 42, RUBY, normal=UP, taper=lambda t: 0.85 + 0.2 * t); orb(w, c + np.array([0, 40, 96.0]), 34, 18, GOLD, 12); w.part = "her leg"; w.rod([c + UP * 40 - Z * 60, c + UP * 330 - Z * 60, c + UP * 640 - Z * 60], 66, 60, 62, W.BLUE, normal=Z); w.part = "slipper"


def things(w):
    w.part = "bottle with a trigger"
    for q, (x, z, T, T2) in enumerate(((-430.0, 560.0, JADE, RUBY), (-300.0, 650.0, GOLD, JADE), (350.0, 600.0, RUBY, GOLD))):
        c = np.array([x, -600.0, z])
        for m in range(5):
            w.ring(c + UP * (20 + 33 * m), UP, (56, 58, 57, 46, 26)[m], 31, 16, 13, W.BLUE if m == 2 else T)
        w.plate(c + UP * 206 + X * 18, Z, X, (34, 32, 92), T2); w.plate(c + UP * 178 + X * 42, Z, W.unit(UP - X * 0.4), (12, 16, 44), T2)
    w.part = "bucket with a hole in it"; c = np.array([90.0, -600.0, 600.0])
    for m in range(5):
        w.ring(c + UP * (16 + 30 * m), UP, 82 + 7 * m, 28, 12, 20, JADE if m != 2 else RUBY)
    w.rod([c + np.array([-112.0, 150, 0]), c + np.array([-80.0, 216, 40]), c + np.array([0, 236.0, 50]), c + np.array([80.0, 216, 40]), c + np.array([112.0, 150, 0])], 11, 11, 44, GOLD, normal=Z); w.part = "water that has got out"
    for q in range(12):
        a = 2.4 * q; R = 26 * math.sqrt(q); w.plate(c + np.array([-20 + R * 1.5 * math.cos(a), -6, 130 + R * math.sin(a)]), UP, X, (30, 9, 38), JADE)
    w.part = "spanner in a hand"; a = np.array([600.0, -330.0, 600.0]); b = np.array([590.0, -90.0, 560.0]); w.rod([a, b], 34, 24, 60, W.BLUE, normal=Z)
    for q in range(7):
        t = -0.6 + math.pi * 1.4 * q / 6 + 1.0; w.plate(b + UP * 52 + np.array([math.cos(t - 0.8), math.sin(t - 0.8), 0]) * -54, Z, np.array([-math.sin(t - 0.8), math.cos(t - 0.8), 0]), (28, 26, 42), W.BLUE)
    orb(w, a + UP * 30, 62, 26, GOLD, 16)
    for q in range(4):
        w.plate(a + np.array([-10.0, 78.0 - 32 * q, 62.0]), Z, X, (28, 26, 96), GOLD)
    w.rod([a - UP * 50, a + np.array([90.0, -170, 40])], 74, 60, 48, RUBY, normal=Z); w.part = "rubber glove"; c = np.array([-800.0, 330.0, 430.0]); f = W.unit(np.array([0.7, 0, 0.8])); s = W.unit(np.cross(UP, f)); w.plate(c + UP * 80, f, UP, (108, 18, 96), RUBY); w.plate(c, f, UP, (100, 20, 62), GOLD)
    for q in range(4):
        w.plate(c - UP * (84 - 6 * abs(q - 1.5)) + s * (-38 + 25 * q), f, UP, (22, 18, 98), GOLD)
    w.plate(c + s * 74 - UP * 8, f, W.unit(-UP + s), (22, 18, 70), GOLD); w.part = "potato that has grown"; c = np.array([540.0, -560.0, 680.0]); orb(w, c, np.array([74, 50, 56]), 46, GOLD, 14); r = np.random.default_rng(21)
    for q in range(6):
        g = W.unit(np.array([math.cos(q * 1.1), 1.0 + 0.4 * r.random(), 0.4 * math.sin(q)])); w.rod([c + g * 56, c + g * 110 + X * 14, c + g * 160 - X * 10 * (-1) ** q], 12, 12, 34, JADE, normal=Z)
    w.part = "mouse with a suitcase"; c = np.array([-600.0, -570.0, 520.0]); orb(w, c, np.array([34, 44, 34]), 24, W.BLUE, 11); orb(w, c + UP * 62 + X * 8, 28, 16, W.BLUE, 10)
    for e in (-1, 1):
        w.ring(c + np.array([8 + 26.0 * e, 94, 0]), Z, 17, 10, 11, 8, GOLD); w.plate(c + np.array([12.0 * e + 12, 68, 30]), Z, UP, (9, 8, 9), RUBY)
    w.plate(c + np.array([62.0, -14, 20]), Z, X, (46, 24, 62), RUBY); w.plate(c + np.array([62.0, 16, 20]), Z, X, (9, 9, 26), GOLD); w.part = "sponge"; w.plate(np.array([-130.0, -590.0, 850.0]), W.unit(UP + Z * 0.5), X, (74, 44, 116), GOLD); w.plate(np.array([-130.0, -560.0, 868.0]), W.unit(UP + Z * 0.5), X, (74, 14, 116), JADE)


def build(w):
    face_(w)
    pipes(w)
    things(w)
    cupboard(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "his eye", "his brow", "his nose", "torch in his mouth", "his moustache", "his mouth", "his face", "his ear", "big bent pipe", "big nut", "thin pipe", "tap on a thin pipe", "drip", "bottom of the sink", "plug hole", "door of the cupboard", "side of the cupboard", "floor of the cupboard", "kitchen floor", "slipper", "her leg", "bottle with a trigger", "bucket with a hole in it", "water that has got out", "spanner in a hand", "rubber glove", "potato that has grown", "mouse with a suitcase", "sponge")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Sushibelt", "membrane": "Chaseindoors", "cytoplasm": ("Bubbles", "layers"), "sky": "Window"}
FLORA = [
    {"species": "Coccolith", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.52},
    {"species": "Halimeda", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
