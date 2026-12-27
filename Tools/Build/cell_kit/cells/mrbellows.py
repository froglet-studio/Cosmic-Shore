"""The Great North Road at Gallows Dip, from the window of the night mail coach, at midnight."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "mrbellows"
SEED = 5518
NAME = "Everybody Can See That It Is Mr Bellows"
DESCRIPTION = "Stand and deliver, he said, and it was very good. It was the right voice and everything. The core is the highwayman. He has got the hat, and the cloak, and the two pistols, and he has waited behind that tree since a quarter past nine. He has not got the mask. It is on the hook by his back door, where he hung it up so that he would not forget it. Everybody on the coach can see that it is Mr Bellows from the bank. Nobody knows what to do. The vicar has said good evening, Mr Bellows. Mr Bellows has said that he is not Mr Bellows, he is the Shadow of the Dip. There was a bit of a silence. Then Miss Tranter leaned out of the window and asked him, since he was there, about her savings, and he has told her that she would do better to put them in the four per cents. She said thank you. He has let them all go. He has to be up for work."
ORIGIN = {
    "maker": "the owl",
    "today": "who saw him practising",
    "needs": "a big round face with a curled moustache, two round spectacles, eyebrows that have gone up, a mouth that has just remembered, a hat with three corners and a feather, a high collar and a cravat, two long pistols that point at the ceiling, two sides of a coach window with curtains and tassels, two coach lamps, a lady in a bonnet and a vicar in a flat hat who look out from below, bare trees on both sides that go away with branches over the road, a road with ruts and puddles, a horse that looks round, a sign post that says DIP, a mask on a hook a long way behind, a moon and three bats",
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
def bellows(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); w.part = "spectacles"
    for e in (-1, 1):
        p = f(150.0 * e, 60.0, 540); g = W.unit(p + Z * 300); w.plate(p + g * 14 + UP * 4 - X * 10 * e, g, UP, (34, 20, 40), RUBY); w.ring(p + g * 6, g, 56, 22, 40, 14, W.BLUE); w.ring(p + g * 26, g, 100, 18, 18, 22, JADE)
    w.rod([f(-46.0, 76.0, 575), f(0.0, 90.0, 580), f(46.0, 76.0, 575)], 18, 18, 32, JADE, normal=Z); w.part = "eyebrow gone up"
    for e in (-1, 1):
        w.rod([f((70.0 + 40 * q) * e, 196.0 + 26 * math.sin(math.pi * q / 4), 545) for q in range(5)], 32, 26, 44, RUBY, normal=Z)
    w.part = "nose"
    for q in range(4):
        w.plate(f(0, 34.0 - 30 * q, 545 + 10 * q), Z, X, (28, 26, 36 + 13 * q), GOLD)
    w.part = "curled moustache"
    for e in (-1, 1):
        w.rod([f(x * e, y, 565) for x, y in ((20.0, -94.0), (90.0, -122.0), (170.0, -124.0), (232.0, -88.0), (244.0, -40.0), (214.0, -22.0), (196.0, -46.0))], 46, 24, 34, RUBY, normal=Z, taper=lambda t: 1.15 - 0.7 * t)
    w.part = "mouth that has remembered"; p = f(0, -186.0, 535); w.ring(p, W.unit(p), 44, 34, 22, 14, RUBY); w.part = "red cheek"
    for e in (-1, 1):
        p = f(286.0 * e, -100.0, 520)
        for q in range(7):
            a = math.pi * q / 3; o = np.array([math.cos(a), math.sin(a), 0]) * (0 if q == 6 else 30); w.plate(p + o, W.unit(p), UP, (24, 11, 24), RUBY)


def hat(w):
    w.part = "hat with three corners"; C = [np.array([0, 318.0, 520.0]), np.array([-560.0, 420.0, 40.0]), np.array([560.0, 420.0, 40.0])]
    P = []
    for e in (-1, 1):
        for t in np.linspace(0, 1, 9)[(0 if e < 0 else 1):]:
            p = np.array([560.0 * t * e, 316.0 + 30 * t + 300 * t * t, 520.0 - 330 * t * t]); P.append((t, e, p))
    for t, e, p in P:
        s = W.unit(np.array([560.0 * e, 30 + 600 * t, -660 * t])) if t else X; n = W.unit(np.cross(s, UP)); n = n if n[2] > 0 else -n; u = W.unit(np.cross(n, s)); u = u if u[1] > 0 else -u
        for m in range(3):
            w.plate(p + u * (54 * m) + n * 10 * m, n, s, (50, 22, 74 + 26 * t), GOLD if m == 2 else RUBY)
    w.part = "crown of the hat"
    for m in range(4):
        b = 0.95 + 0.17 * m; R = 520 * math.cos(b); n = max(6, int(2 * math.pi * R / 84))
        for q in range(n):
            a = 2 * math.pi * q / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 530, d, np.array([-math.sin(a), 0, math.cos(a)]), (76, 24, 2 * math.pi * R / n - 5), RUBY)
    w.part = "feather"; F = [np.array([330.0, 520.0, 380.0]), np.array([400.0, 640.0, 370.0]), np.array([390.0, 760.0, 340.0]), np.array([300.0, 830.0, 320.0])]; F = W.resample(np.array(F), 30.0) if False else [F[0] + (F[1] - F[0]) * t for t in (0, 0.33, 0.66)] + [F[1] + (F[2] - F[1]) * t for t in (0, 0.33, 0.66)] + [F[2] + (F[3] - F[2]) * t for t in (0, 0.33, 0.66)]
    for q, p in enumerate(F):
        s = W.unit((F[min(q + 1, 8)] - F[max(q - 1, 0)])); o = W.unit(np.cross(s, Z))
        for e in (-1, 1):
            w.plate(p + o * 36 * e + s * 14, Z, W.unit(o * e + s * 0.7), (26, 10, 78 - 5 * abs(q - 4)), W.BLUE)
    w.part = "collar and cravat"
    for e in (-1, 1):
        for q in range(4):
            w.plate(np.array([(120.0 + 92 * q) * e, -470.0 + 62 * q, 330.0 - 40 * q]), W.unit(np.array([0.5 * e, -0.2, 0.9])), W.unit(np.array([0.55 * e, 0.9, 0])), (92, 24, 190), RUBY)
    for m in range(4):
        w.plate(np.array([0, -400.0 - 42 * m, 470.0 - 6 * m]), W.unit(Z - UP * 0.3), X, (37, 20, 120 + 34 * (m % 2) + 14 * m), W.BLUE)
    w.part = "long pistol"
    for e in (-1, 1):
        h = np.array([440.0 * e, -210.0, 560.0]); w.rod([h + UP * 40, h + np.array([26.0 * e, 150, 0]), h + np.array([50.0 * e, 300, -6])], 42, 42, 58, W.BLUE, normal=Z); w.ring(h + np.array([52.0 * e, 318, -6]), W.unit(np.array([0.16 * e, 1, 0])), 27, 24, 20, 12, GOLD); w.plate(h + np.array([-34.0 * e, 58, 0]), Z, W.unit(np.array([-0.7 * e, 1, 0])), (22, 22, 54), GOLD); w.ring(h + np.array([-36.0 * e, 2, 0]), Z, 22, 14, 11, 10, GOLD); w.part = "glove"
        for q in range(4):
            w.plate(h + np.array([2.0 * e, 12 - 31 * q, 34.0]), Z, X, (28, 34, 82), JADE)
        w.rod([h + np.array([10.0 * e, -120, 0]), h + np.array([30.0 * e, -210, -60]), h + np.array([-30.0 * e, -300, -160])], 104, 74, 60, RUBY, normal=Z); w.part = "long pistol"


def coach(w):
    w.part = "side of the coach window"
    for e in (-1, 1):
        for m in range(8):
            p = np.array([650.0 * e, 420.0 - 122 * m, 680.0]); w.plate(p, Z, UP, (54, 44, 116), GOLD if m % 2 else JADE)
        w.part = "curtain with tassels"
        for q in range(4):
            for m in range(4):
                y = 400.0 - 96 * m; x = 600.0 - 40 * q * (1 - 0.23 * m); w.plate(np.array([x * e, y, 700.0 + 14 * (q % 2)]), Z, UP, (36, 12, 92), RUBY if q % 2 else GOLD)
        c = np.array([560.0 * e, 40.0, 716.0]); w.ring(c, UP, 34, 28, 14, 12, W.BLUE)
        for q in range(5):
            w.plate(c + np.array([(-26.0 + 13 * q), -58, 6]), Z, UP, (10, 10, 74), W.BLUE)
        w.part = "coach lamp"; c = np.array([800.0 * e, 160.0, 560.0]); orb(w, c, 24, 9, GOLD, 10)
        for q in range(4):
            a = math.pi / 4 + math.pi * q / 2; w.plate(c + np.array([math.cos(a) * 50, 0, math.sin(a) * 50]), W.unit(np.array([math.cos(a), 0, math.sin(a)])), UP, (13, 13, 116), JADE)
        w.ring(c + UP * 70, UP, 34, 24, 44, 10, JADE); w.ring(c + UP * 96, UP, 16, 22, 26, 8, JADE); w.ring(c - UP * 68, UP, 32, 20, 42, 10, JADE); w.part = "side of the coach window"
    for k, (x, y, z) in enumerate(((240.0, -400.0, 720.0), (-240.0, -400.0, 720.0))):
        h = np.array([x, y, z]); o = W.unit(np.array([-x * 0.4, 330.0, -330.0])); w.part = "lady in a bonnet" if k == 0 else "vicar in a flat hat"; orb(w, h, 46, 24, GOLD, 11)
        if k == 0:
            g = W.unit(np.array([-0.35, 0.35, -0.6])); w.ring(h + g * 18, g, 66, 44, 13, 16, RUBY); w.ring(h - g * 26, g, 44, 40, 13, 13, W.BLUE); w.rod([h + np.array([50.0, 60, 0]), h + np.array([72.0, 110, 0]), h + np.array([60.0, 150, 0])], 13, 13, 30, JADE, normal=Z); orb(w, h + np.array([60.0, 164, 0]), 20, 9, W.BLUE, 9)
        else:
            w.ring(h + UP * 34, UP, 66, 13, 52, 16, JADE); w.ring(h + UP * 62, UP, 34, 40, 14, 12, JADE); w.ring(h - UP * 54, UP, 36, 24, 12, 12, W.BLUE)
        for m in range(2):
            w.ring(h - UP * (62 if k == 0 else 86) - UP * 34 * m, UP, 52 + 18 * m, 32, 16, 13, RUBY if k == 0 else JADE)


def dip(w):
    r = np.random.default_rng(11); w.part = "bare tree"
    for e in (-1, 1):
        for q in range(5):
            z = 330.0 - 235 * q; x = (640.0 + 30 * (q % 2) - (60 if abs(z) > 500 else 0)) * e; b = np.array([x, -560.0, z]); P = [b, b + np.array([24.0 * e, 270, 10]), b + np.array([-14.0 * e, 560, 0]), b + np.array([-90.0 * e, 800, -10])]
            if max(np.linalg.norm(p) for p in P[:3]) > 1080:
                continue
            w.rod(P, 74, 74, 70, JADE if q % 2 else W.BLUE, normal=Z, taper=lambda t: 1 - 0.6 * t)
            for k, (h, l) in enumerate(((0.45, 230.0), (0.62, 260.0), (0.8, 200.0))):
                i = min(2, int(h * 3)); p = P[i] + (P[i + 1] - P[i]) * (h * 3 - i); s = -e if k != 1 else e; w.rod([p + X * 40 * s, p + np.array([l * 0.55 * s, 60, 24]), p + np.array([l * s, 46 - 40 * (k % 2), 40])], 28, 24, 42, JADE if q % 2 else W.BLUE, normal=Z, taper=lambda t: 1 - 0.65 * t)
    w.part = "rut of the road"
    for e in (-1, 1):
        for q in range(19):
            z = 680.0 - 78 * q; x = (170.0 + 20 * math.sin(q * 0.7)) * e; p = np.array([x, -590.0, z])
            if np.linalg.norm(p) < 1060:
                w.plate(p, UP, Z, (60, 16, 68), GOLD)
    w.part = "puddle"
    for q in range(12):
        z = 600.0 - 105 * q; p = np.array([r.uniform(-90, 90), -590.0, z])
        if np.linalg.norm(p) < 1060:
            w.ring(p, UP, 26, 9, 50, 9, W.BLUE)
    w.part = "horse that looks round"; c = np.array([-520.0, -330.0, 420.0]); w.rod([c + np.array([-190.0, 0, -110]), c + np.array([-80.0, 10, -60]), c + np.array([10.0, 0, 0])], 128, 120, 60, JADE, normal=Z)
    for x, z in ((-170.0, -100.0), (-140.0, -60.0), (-10.0, -20.0), (20.0, 20.0)):
        w.rod([c + np.array([x, -64, z]), c + np.array([x, -210, z])], 28, 28, 48, JADE, normal=Z)
    w.rod([c + np.array([26.0, 40, 10]), c + np.array([70.0, 130, 30]), c + np.array([66.0, 190, 50])], 72, 60, 44, JADE, normal=Z); w.rod([c + np.array([50.0, 200, 60]), c + np.array([30.0, 164, 120])], 54, 52, 34, W.BLUE, normal=UP)
    for e in (-1, 1):
        w.plate(c + np.array([60.0 + 20 * e, 250, 52]), Z, UP, (15, 12, 44), JADE)
    w.part = "sign post"; c = np.array([480.0, -20.0, -620.0]); w.rod([c - UP * 420, c + UP * 120], 30, 30, 76, W.BLUE, normal=Z); w.part = "letters of the sign"; write_(w, "DIP", c + np.array([0, 40.0, 36.0]), Z, UP, 11, 12, GOLD); w.part = "sign post"; w.plate(c + np.array([0, 40.0, 10.0]) , Z, X, (120, 14, 260), RUBY); w.part = "mask on a hook"; c = np.array([-330.0, 260.0, -700.0])
    for e in (-1, 1):
        w.ring(c + X * 44 * e, Z, 32, 30, 22, 12, GOLD)
    w.plate(c, Z, X, (34, 20, 26), GOLD); w.part = "moon"; orb(w, np.array([-330.0, 780.0, 60.0]), 74, 34, W.BLUE, 14); w.part = "bat"
    for x, y, z in ((120.0, 720.0, 420.0), (-110.0, 800.0, 200.0), (40.0, 880.0, 60.0)):
        c = np.array([x, y, z]); orb(w, c, 13, 7, JADE, 9)
        for e in (-1, 1):
            w.rod([c + X * 16 * e, c + np.array([48.0 * e, 26, 0]), c + np.array([84.0 * e, 0, 0])], 30, 9, 26, JADE, normal=Z, taper=lambda t: 1 - 0.5 * t)


def build(w):
    bellows(w)
    hat(w)
    coach(w)
    dip(w)
    w.part = "face"
    for m in range(14):
        b = -1.35 + 0.18 * m; R = 490 * math.cos(b); n = max(6, int(2 * math.pi * R / 120))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 490, d, np.array([-math.sin(a), 0, math.cos(a)]), (82, 11, 2 * math.pi * R / n - 6), GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "spectacles", "eyebrow gone up", "nose", "curled moustache", "mouth that has remembered", "red cheek", "hat with three corners", "crown of the hat", "feather", "collar and cravat", "long pistol", "glove", "side of the coach window", "curtain with tassels", "coach lamp", "lady in a bonnet", "vicar in a flat hat", "bare tree", "rut of the road", "puddle", "horse that looks round", "sign post", "letters of the sign", "mask on a hook", "moon", "bat", "face")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Pines", "cytoplasm": ("Nightwatch", "streams"), "sky": "Spooks"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
