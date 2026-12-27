"""The inside of a lion, at the front, at the Circus Bombardo, on a Tuesday matinee."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "hehadkippers"
SEED = 5464
NAME = "He Had Kippers"
DESCRIPTION = "It is twice a day and it is in his contract. The lion is called Doris. She has got to sit on a tub and open her mouth, and then she has got to count to ten. The core is the Great Bombardo. He has put his head in. He has got his eyes shut, and his parting is very straight, and he has waxed his moustache so that it does not touch the sides. She has been doing this for nine years, and she has never once been tempted. But he had kippers. It is coming up her nose. She has got to six. There is a tickle starting, right at the back, and she can not do anything about it, because of her paws. The band has stopped. The drum is going. She thinks that if she swallows it might go away. She thinks about it again."
ORIGIN = {
    "maker": "Doris",
    "today": "who has got to six",
    "needs": "a man's face with his eyes shut, a moustache waxed out to two points, hair with a parting, a bow tie and a collar with braid on it, two rows of teeth with four long ones, a big tongue with bumps on it that goes away behind him, ridges over the roof of a mouth, whiskers coming in at the sides, a ring of lights a long way off, a whip, a top hat, a tub with stars on it, a kipper, a ringmaster with his hands over his eyes, a drum with two sticks, a paw on each side with the claws in, and a flea who has got a better seat than anybody",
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
def bombardo(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]); w.part = "eye shut"
    for e in (-1, 1):
        for q in range(9):
            t = -1 + 0.25 * q; d = f(e * 0.36 + 0.17 * t, 0.13 - 0.07 * (1 - t * t)); w.plate(d * 522, d, W.unit(np.cross(UP, d) + UP * 0.8 * t * 0.9), (18, 18, 28), RUBY)
            if q % 2 == 0:
                d2 = f(e * 0.36 + 0.20 * t, 0.06 - 0.07 * (1 - t * t)); w.plate(d2 * 526, d2, W.unit(-UP + X * 0.5 * t - d2 * np.dot(-UP + X * 0.5 * t, d2)), (8, 10, 34), RUBY)
        w.part = "eyebrow"
        for q in range(8):
            t = -1 + 2 * q / 7.0; d = f(e * (0.36 + 0.21 * t), 0.36 + 0.07 * (1 - t * t) + 0.03 * t); w.plate(d * 520, d, W.unit(np.cross(UP, d) - UP * 0.3 * t * e), (30, 22, 36), RUBY)
        w.part = "eye shut"
    w.part = "his nose"
    for m in range(6):
        for q in (-1, 1):
            w.plate(f(0, 0.17 - 0.062 * m) * (518 + 9 * m) + X * (16 + 3 * m) * q, W.unit(Z + X * 0.8 * q), UP, (34 + 5 * m, 26, 30), GOLD)
    w.part = "waxed moustache"
    for e in (-1, 1):
        P = W.resample(np.array([[20.0 * e, -118.0, 560.0], [150.0 * e, -150.0, 560.0], [300.0 * e, -130.0, 520.0], [450.0 * e, -40.0, 470.0], [540.0 * e, 90.0, 440.0], [520.0 * e, 190.0, 440.0]]), 33.0); n = len(P)
        for i, p in enumerate(P):
            g = W.unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); R = 46 * (1 - i / n) ** 0.8 + 7; w.ring(p, g, R, 30, 18, 9, RUBY)
    w.part = "his mouth"
    for q in range(7):
        d = f(-0.14 + 0.047 * q, -0.46); w.plate(d * 512, d, W.unit(np.cross(UP, d)), (18, 16, 23), RUBY)
    w.part = "hair with a parting"
    for m in range(9):
        b = 0.60 + 0.108 * m; n = max(6, int(2 * math.pi * 512 * math.cos(b) / 52))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n
            if abs(math.sin(a - 0.0)) * math.cos(b) < 0.035 and math.cos(a) > 0:
                continue
            d = f(a, b); s = 1 if math.sin(a) > 0 else -1; w.plate(d * 512, d, W.unit(np.cross(UP, d) * s * 1.0 - UP * 0.35 + 1e-6 * X), (24, 20, 48), RUBY if q % 5 else W.BLUE)
    w.part = "bow tie"; c = np.array([0, -440.0, 420.0]); w.plate(c + Z * 20, Z, UP, (44, 40, 46), JADE)
    for e in (-1, 1):
        for q in range(4):
            w.plate(c + X * e * (42 + 32 * q), W.unit(Z + X * 0.2 * e), UP, (29, 22, 44 + 26 * q), JADE)
    w.part = "collar with braid"; n = 40
    for m in range(3):
        for q in range(n):
            a = 2 * math.pi * q / n; o = np.array([math.sin(a), 0, math.cos(a)]); R = 400 + 38 * m; w.plate(o * R - UP * (400 + 48 * m), W.unit(o + UP * 0.5), np.array([math.cos(a), 0, -math.sin(a)]), (40, 20, 2 * math.pi * R / n - 6), GOLD if m == 1 else W.BLUE)
    w.part = "his head"
    for i in range(420):
        v = 1 - 2 * (i + 0.5) / 420; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(d * 480, d, W.unit(np.cross(d, UP) + 0.01 * X), (63, 16, 65), GOLD)


def lioness(w):
    """You are on her tongue, looking out: the back of her mouth is behind the head."""
    w.part = "long tooth"
    for e in (-1, 1):
        for v in (-1, 1):
            A = np.array([(520.0 if v > 0 else 470.0) * e, 700.0 * v if v > 0 else -690.0, 560.0]); P = W.resample(np.array([A, A + np.array([-14.0 * e, -120.0 * v, 40]), A + np.array([-50.0 * e, -250.0 * v, 60])]), 30.0)
            for i, p in enumerate(P):
                g = W.unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); w.ring(p, g, 58 * (1 - i / len(P)) ** 0.8 + 6, 28, 22, 12, W.BLUE)
    w.part = "tooth"
    for v in (-1, 1):
        for q in range(6):
            x = -187.5 + 75 * q; y = (735 - 0.0011 * x * x) * v; w.plate(np.array([x, y - 40 * v, 610.0]), W.unit(Z - UP * 0.2 * v), UP, (62, 30, 84), W.BLUE)
        for e in (-1, 1):
            for q in range(5):
                z = 400.0 - 170 * q; x = (690 + 30 * math.sin(q)) * e; w.plate(np.array([x, 460.0 * v, z]), X, UP, (128, 42, 110 - 12 * (q % 2)), W.BLUE); w.plate(np.array([x - 30 * e, (460.0 - 72) * v, z - 34]), X, W.unit(UP + Z * 0.7), (40, 34, 60), W.BLUE); w.plate(np.array([x - 30 * e, (460.0 - 72) * v, z + 34]), X, W.unit(UP - Z * 0.7), (40, 34, 60), W.BLUE)
    w.part = "ridge of the roof"
    for k in range(10):
        z = 480.0 - 118 * k; n = 15
        for q in range(n):
            a = 0.62 + 1.90 * (q + 0.5) / n; o = np.array([math.cos(a), math.sin(a), 0]); p = np.array([math.cos(a) * 830, math.sin(a) * 760, z - 40 * abs(math.cos(a))])
            if 640 < np.linalg.norm(p) < 1090:
                w.plate(p, o, W.unit(np.array([-o[1], o[0], 0]) + Z * 0.35 * (1 if q > n / 2 else -1) * 1.0), (48, 38, 1.90 * 795 / n - 5), RUBY if k % 2 else JADE)
    w.part = "tongue"
    for k in range(11):
        z = 560.0 - 118 * k
        for q in range(9):
            x = -400.0 + 100 * q; y = -640.0 - 0.00045 * x * x * (1 if abs(x) < 200 else 0.9) + (-30 if q == 4 else 0) + 24 * math.sin(k * 0.8); p = np.array([x, y, z])
            if 660 < np.linalg.norm(p) < 1090:
                w.plate(p, W.unit(UP - X * 0.0007 * x), Z, (92, 34, 110), RUBY); w.part = "bump of the tongue"
                if (q + k) % 2:
                    w.plate(p + UP * 28 + X * 16, UP, W.unit(X + Z), (22, 24, 22), GOLD)
                w.part = "tongue"
    w.part = "cheek"
    for e in (-1, 1):
        for k in range(9):
            for q in range(3):
                p = np.array([(835 + 20 * math.sin(k)) * e, -200.0 + 190 * q, 380.0 - 122 * k])
                if 660 < np.linalg.norm(p) < 1085 and (k + q) % 2:
                    w.plate(p, X * e, UP, (106, 18, 170), JADE)
    w.part = "whisker"
    for e in (-1, 1):
        for q in range(5):
            w.rod([np.array([900.0 * e, 330.0 - 60 * q, 500.0]), np.array([800.0 * e, 250.0 - 60 * q, 690.0]), np.array([600.0 * e, 200.0 - 76 * q, 800.0])], 9, 9, 62, W.BLUE, normal=Z)


def ring_(w):
    w.part = "top hat"; c = np.array([-600.0, 60.0, 690.0]); g = W.unit(np.array([0.3, 1.0, 0.2])); w.ring(c - g * 50, g, 86, 10, 40, 18, JADE)
    for m in range(4):
        w.ring(c + g * (-34 + 30 * m), g, 50 + 2 * m, 28, 11, 13, RUBY if m == 0 else JADE)
    w.part = "whip"; P = [np.array([560.0, -330.0, 700.0]), np.array([610.0, -180.0, 720.0]), np.array([700.0, -60.0, 690.0]), np.array([640.0, 60.0, 720.0]), np.array([560.0, 0.0, 760.0]), np.array([600.0, -90.0, 780.0])]; w.rod(P, 17, 17, 36, GOLD, normal=Z, taper=lambda t: 1 - 0.7 * t); w.part = "tub with stars"; c = np.array([-430.0, -500.0, 700.0])
    for m in range(4):
        w.ring(c + UP * (30 * m - 40), UP, 96 - 7 * m, 28, 13, 20, RUBY if m % 3 else GOLD)
    for x in (-50.0, 0.0, 50.0):
        for q in range(5):
            a = math.pi / 2 + 1.2566 * q; o = np.array([math.cos(a), math.sin(a), 0]); w.plate(c + np.array([x, 4.0, 104 - 0.012 * x * x]) + o * 13, Z, o, (9, 9, 19), W.BLUE)
    w.part = "kipper"; c = np.array([330.0, -470.0, 740.0]); g = W.unit(np.array([1.0, 0.3, 0]))
    for m in range(7):
        h = (20, 42, 52, 50, 40, 26, 14)[m]; w.plate(c + g * (28 * m - 90), Z, g, (h * 1.5, 14, 26), GOLD if m % 2 else RUBY)
    for e in (-1, 1):
        w.plate(c + g * 118 + np.cross(Z, g) * 16 * e, Z, W.unit(g + np.cross(Z, g) * 0.8 * e), (14, 9, 46), GOLD)
    w.part = "ringmaster with his hands over his eyes"; c = np.array([640.0, 200.0, 610.0]); folk(w, c - UP * 110, W.unit(np.array([-0.6, 0, 1.0])), RUBY, 1.4, JADE)
    for e in (-1, 1):
        w.rod([c + np.array([44.0 * e, -10, 10]), c + np.array([62.0 * e, 30, 40]), c + np.array([14.0 * e, 52, 46])], 15, 15, 28, GOLD, normal=Z)
    w.part = "drum with two sticks"; c = np.array([110.0, -560.0, 770.0]); g = W.unit(UP + Z * 0.6)
    for m in range(3):
        w.ring(c + g * (28 * m - 28), g, 62, 25, 12, 14, JADE if m == 1 else GOLD)
    w.ring(c + g * 46, g, 30, 9, 56, 10, W.BLUE)
    for e in (-1, 1):
        w.rod([c + g * 60 + X * 14 * e, c + g * 130 + X * 90 * e], 9, 9, 34, GOLD, normal=Z)
    w.part = "paw with the claws in"
    for e in (-1, 1):
        c = np.array([(760.0) * e, -470.0, 560.0])
        for q in range(4):
            orb(w, c + np.array([(-66.0 + 40 * q) * e, 26 + 9 * math.sin(q * 1.05), 40 - 5 * abs(q - 1)]), np.array([25, 34, 32]), 12, GOLD, 12)
        orb(w, c + np.array([0, -10, -20]), np.array([86, 52, 60]), 30, GOLD, 13)
    w.part = "flea with a better seat"; c = np.array([-330.0, 440.0, 720.0]); orb(w, c, np.array([16, 26, 20]), 14, RUBY, 9)
    for e in (-1, 1):
        w.rod([c + np.array([10.0 * e, -14, 0]), c + np.array([40.0 * e, 8, 0]), c + np.array([46.0 * e, -40, 0])], 6, 6, 20, RUBY, normal=Z)
    w.part = "light a long way off"
    for q in range(26):
        a = 2 * math.pi * q / 26; p = np.array([math.cos(a) * 880, math.sin(a) * 800, 660.0 - 0 * q]);
        if np.linalg.norm(p) < 1095:
            w.ring(p, Z, 17, 12, 14, 8, GOLD if q % 2 else W.BLUE)


def build(w):
    bombardo(w)
    ring_(w)
    lioness(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye shut", "eyebrow", "his nose", "waxed moustache", "his mouth", "hair with a parting", "bow tie", "collar with braid", "his head", "long tooth", "tooth", "ridge of the roof", "tongue", "bump of the tongue", "cheek", "whisker", "top hat", "whip", "tub with stars", "kipper", "ringmaster with his hands over his eyes", "drum with two sticks", "paw with the claws in", "flea with a better seat", "light a long way off")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bigparade", "membrane": "Bigtent", "cytoplasm": ("Tooth", "streams"), "sky": "Tuskers"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Marram", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.59},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
