"""The round pond, Sunday, a little after eleven."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "invisibledog"
SEED = 5589
NAME = "He Is Taking It for a Walk Anyway"
DESCRIPTION = "He has got a lead, and it is quite stiff, and there is a collar on the end of it, and there is nothing in the collar. People are very kind. The core is the ball. He threw it a minute ago, and it went up over the pond, and something has caught it, and it is hanging there with a lot of drool on it. All the other dogs can see him. The poodle is being very careful. The one with short legs has rolled over. There are paw prints that come out of the water with nobody in them, and a wet patch where somebody has shaken himself, and it is all over a lady in a good coat. She looked round for whose dog it was, and the man lifted his hat, and she did not know what to say to him. He has got a bag with a biscuit in it. He says that he is a rescue, and very shy, and that they should let him come to them. He is a great deal bigger than people think."
ORIGIN = {
    "maker": "the man with the lead",
    "today": "who has got a biscuit in a bag",
    "needs": "a large ball with a stripe and drops of drool, a man with a hat and a stiff lead, an empty collar with a tag, paw prints that are very large, a poodle, a dog with short legs on its back, a dog that sits and looks up, a lady in a coat with drops all over it, a pond with ducks, a bench, trees, railings and a bin",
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
GROUND = -590.0


def ball_(w):
    ax = W.unit(np.array([0.35, 0.85, 0.25])); a1 = W.unit(np.cross(ax, Z)); a2 = np.cross(ax, a1)
    for m in range(17):
        v = -1.40 + 0.175 * m; R = 486 * math.cos(v); n = max(5, int(2 * math.pi * R / 86)); w.part = "ball"
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = a1 * math.cos(a) * math.cos(v) + a2 * math.sin(a) * math.cos(v) + ax * math.sin(v); st = m in (7, 8, 9); w.plate(d * (484 + (5 if st else 0)), d, a1 * -math.sin(a) + a2 * math.cos(a), (81, 15, 2 * math.pi * R / n - 5), W.BLUE if m == 8 else RUBY if st else GOLD if m > 9 else JADE)
    w.part = "drop of drool"
    for x, z, L in ((-120.0, 330.0, 3), (90.0, 380.0, 4), (240.0, 260.0, 2), (-270.0, 210.0, 3), (-20.0, 420.0, 2)):
        y = -math.sqrt(max(1, 520 ** 2 - x * x - z * z))
        for q in range(L):
            w.rod([np.array([x, y - 16 - 40 * q, z]), np.array([x, y - 46 - 40 * q, z])], 14 + 4 * q * (q == L - 1), 14, 30, W.BLUE, normal=Z)


def leg(w, a, b, r, t):
    w.rod([a, (a + b) / 2, b], r, r, np.linalg.norm(b - a) / 2 + 2, t, normal=Z)


def person(w, h, f, k, coat, skin, n0, name):
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = name
    for e in (-1, 1):
        w.ring(h + (f * 45 + s * 18 * e + u * 8) * k, f, 15 * k, 10, 9 * k, 11, JADE if coat != JADE else RUBY); w.plate(h + (f * 45 + s * 18 * e + u * 8) * k, f, u, (12 * k, 8, 12 * k), W.BLUE)
    w.plate(h + (f * 58 - u * 6) * k, f, u, (18 * k, 14, 14 * k), skin); w.plate(h + (f * 46 - u * 26) * k, f, s, (9, 9, 26 * k), RUBY); orb(w, h, 40 * k, 18, skin, 10)
    for m in range(n0):
        w.ring(h - UP * (62 + 35 * m) * k, UP, (44, 60, 64, 66, 70, 74, 78)[m] * k, 32 * k, 17, 14, W.BLUE if m == 0 else coat)
    return f, s, u


def park(w):
    w.part = "man with a lead"; h = np.array([350.0, -240.0, 610.0]); f, s, u = person(w, h, (-0.45, 0.24, 0.86), 1.1, RUBY, GOLD, 7, "man with a lead"); w.part = "hat of the man"; w.ring(h + u * 40, u, 66, 11, 30, 15, JADE); w.ring(h + u * 66, u, 42, 38, 15, 12, JADE); w.plate(h + u * 88, u, s, (50, 12, 50), JADE); w.part = "man with a lead"; hand = h - UP * 130 - s * 128 + f * 50; w.rod([h - UP * 86 - s * 66, h - UP * 124 - s * 100 + f * 16, hand], 27, 25, 50, RUBY, normal=f); w.rod([h - UP * 86 + s * 66, h - UP * 150 + s * 96, h - UP * 206 + s * 74 + f * 40], 27, 25, 58, RUBY, normal=f); w.part = "bag with a biscuit"; b = h - UP * 250 + s * 76 + f * 50
    for m in range(2):
        w.plate(b + UP * 36 * m, f, s, (34, 24, 48), GOLD)
    w.part = "empty collar"; c = np.array([-110.0, -235.0, 700.0]); ax = W.unit(np.array([-0.45, 0.25, 0.86])); w.ring(c, ax, 80, 26, 17, 18, JADE); w.ring(c + ax * 2, ax, 100, 13, 13, 12, GOLD); t = W.unit(-UP + ax * float(ax @ UP)); w.ring(c + t * 116, Z, 20, 10, 16, 9, GOLD); w.part = "stiff lead"; P = [hand + (c + W.unit(hand - c) * 116 - hand) * v + UP * 26 * math.sin(math.pi * v) for v in np.linspace(0.02, 1, 10)]; w.rod(P, 17, 17, 46, W.BLUE, normal=Z); w.part = "paw print"
    for q, (x, z) in enumerate(((-60.0, 760.0), (-190.0, 800.0), (-330.0, 700.0), (-430.0, 560.0), (-560.0, 500.0), (-600.0, 340.0), (-720.0, 260.0), (-690.0, 90.0))):
        p = np.array([x, GROUND + 26, z]); d = W.unit(np.array([0.75, 0, 0.5])); g = np.cross(UP, d); w.plate(p, UP, d, (56, 12, 48), RUBY)
        for i in range(4):
            v = (i - 1.5) * 0.5; w.plate(p + (d * math.cos(v) + g * math.sin(v)) * 52, UP, d, (18, 12, 26), RUBY)
    w.part = "poodle"; c = np.array([-500.0, -395.0, 500.0]); f = W.unit(np.array([0.86, 0.0, 0.42])); s = W.unit(np.cross(UP, f)); h = c + f * 96 + UP * 150
    for e in (-1, 1):
        w.ring(h + f * 34 + s * 18 * e + UP * 8, W.unit(f + s * 0.6 * e), 11, 10, 9, 8, JADE)
        for m in range(2):
            orb(w, h + s * 48 * e - UP * (4 + 34 * m) - f * 8, 19, 7, GOLD, 8)
    w.rod([h + f * 34 - UP * 10, h + f * 88 - UP * 20], 24, 22, 54, GOLD, normal=UP); w.plate(h + f * 96 - UP * 14, f, UP, (15, 11, 15), RUBY); orb(w, h, 32, 11, GOLD, 9); orb(w, h + UP * 46 - f * 6, 34, 13, GOLD, 9); w.rod([c + f * 74 + UP * 40, c + f * 90 + UP * 106], 30, 28, 64, RUBY, normal=s); orb(w, c + f * 40, 56, 22, GOLD, 11); w.rod([c - f * 10, c - f * 76], 44, 40, 34, RUBY, normal=UP); w.rod([c - f * 84 + UP * 18, c - f * 104 + UP * 84], 12, 12, 62, RUBY, normal=s); orb(w, c - f * 108 + UP * 108, 24, 9, GOLD, 8)
    for i in (-1, 1):
        for e in (-1, 1):
            a = c + f * (44 if i > 0 else -70) + s * 30 * e - UP * 50; w.rod([a, a - UP * 52], 15, 15, 50, RUBY, normal=f); w.ring(a - UP * 80, UP, 19, 26, 11, 9, GOLD); w.plate(a - UP * 106 + f * 8, f, UP, (22, 40, 16), RUBY)
    w.part = "dog on its back"; c = np.array([100.0, -508.0, 745.0]); f = W.unit(np.array([-0.95, 0, 0.3])); s = W.unit(np.cross(UP, f)); h = c + f * 158 + UP * 6
    for m in range(5):
        w.ring(c + f * (72 - 36 * m), f, (46, 50, 50, 50, 44)[m], 33, 13, 12, JADE)
    w.ring(h + f * 34, f, 24, 34, 12, 9, JADE); w.plate(h + f * 60, f, UP, (24, 14, 24), RUBY); orb(w, h - f * 12, 38, 14, JADE, 9)
    for e in (-1, 1):
        w.plate(h + s * 52 * e - UP * 20, UP, s, (36, 11, 60), RUBY); w.ring(h + s * 20 * e + UP * 40, UP, 10, 9, 8, 7, W.BLUE)
        for i in (-1, 1):
            a = c + f * 62 * i + s * 28 * e + UP * 52; w.rod([a, a + UP * 42 + f * 14 * i], 20, 20, 40, JADE, normal=f); w.plate(a + UP * 60 + f * 14 * i, UP, f, (24, 12, 24), RUBY)
    w.part = "dog that looks up"; c = np.array([610.0, -455.0, 380.0]); f = W.unit(np.array([-0.75, 0, 0.66])); s = W.unit(np.cross(UP, f)); g = W.unit(f + UP * 0.45); h = c + f * 20 + UP * 150; v = np.cross(g, s); v = v if v[1] > 0 else -v
    for e in (-1, 1):
        w.ring(h + g * 34 + s * 22 * e + v * 10, W.unit(g + s * 0.4 * e), 12, 10, 9, 9, GOLD); w.plate(h + s * 54 * e - UP * 14, s, UP, (40, 12, 72), JADE)
    for m in range(2):
        w.ring(h + g * (50 + 26 * m) - v * 12, g, 24 - 4 * m, 25, 11, 9, W.BLUE)
    w.plate(h + g * 92 - v * 4, g, v, (22, 14, 20), RUBY); orb(w, h, 44, 16, W.BLUE, 10)
    for m in range(5):
        w.ring(c + UP * (88 - 36 * m) - f * 9 * m, UP, (38, 50, 58, 64, 68)[m], 33, 16, 13, W.BLUE if m != 1 else JADE)
    for e in (-1, 1):
        w.rod([c + f * 58 + s * 26 * e + UP * 20, c + f * 70 + s * 26 * e - UP * 100], 23, 23, 58, W.BLUE, normal=f)
    w.part = "lady in a good coat"; h = np.array([-640.0, -165.0, 300.0]); f, s, u = person(w, h, (0.62, 0.05, 0.78), 1.15, GOLD, W.BLUE, 7, "lady in a good coat"); w.ring(h + u * 34 - f * 10, u, 46, 26, 18, 13, RUBY); w.part = "drop on the coat"; r = np.random.default_rng(3)
    for m in range(1, 7):
        for q in range(4):
            a = r.uniform(-1.1, 1.1); R = (44, 60, 64, 66, 70, 74, 78)[m] * 1.15 + 22; d = f * math.cos(a) + s * math.sin(a); d[1] = 0; d = W.unit(d); w.plate(h - UP * (62 + 35 * m + r.uniform(-9, 9)) * 1.15 + d * R, d, UP, (11, 9, 22), JADE)
    w.part = "bench"; c = np.array([800.0, -470.0, 60.0]); n = W.unit(np.array([-0.93, 0, 0.36])); s = W.unit(np.cross(UP, n))
    for m in range(3):
        for i in (-1, 0, 1):
            w.plate(c + s * 104 * i + n * (34 * m - 34), UP, s, (28, 13, 99), GOLD); w.plate(c + s * 104 * i - n * 60 + UP * (50 + 40 * m), n, s, (31, 13, 99), GOLD)
    for i in (-1, 1):
        w.rod([c + s * 130 * i - UP * 12, np.array([(c + s * 130 * i)[0], GROUND + 22, (c + s * 130 * i)[2]])], 17, 17, 48, JADE, normal=n)
    w.part = "tree"
    for x, z, k in ((-830.0, -200.0, 1.0), (820.0, -330.0, 1.05), (-520.0, -720.0, 1.0), (500.0, -740.0, 1.1)):
        w.rod([np.array([x, y, z]) for y in np.linspace(GROUND + 26, 60, 9)], 46, 42, 76, GOLD, normal=Z)
        for q in range(7):
            a = 0.9 * q; orb(w, np.array([x * 0.96 + 92 * math.cos(a) * (q > 0), 140 + 60 * k * (q % 3), z * 0.96 + 92 * math.sin(a) * (q > 0)]), 70, 20, JADE if q % 3 else RUBY, 12)
    w.part = "railing"
    for q in range(40):
        a = 2 * math.pi * q / 40; p = np.array([975 * math.cos(a), -500.0, 975 * math.sin(a)]) * np.array([0.94, 1, 0.94])
        if p[2] < 420:
            w.rod([p - UP * 70, p + UP * 10, p + UP * 90], 13, 13, 78, W.BLUE, normal=Z)
    w.part = "duck on the pond"
    for x, z, t in ((-160.0, 330.0, GOLD), (170.0, 300.0, W.BLUE), (30.0, 470.0, RUBY)):
        c = np.array([x, GROUND + 48, z]); f = W.unit(np.array([-x * 0.3 - 120, 0, 260.0 - z * 0.2])); orb(w, c + f * 40 + UP * 46, 19, 8, JADE, 8); w.plate(c + f * 66 + UP * 44, UP, f, (17, 11, 26), GOLD)
        for m in range(2):
            for q in range(8):
                a = 2 * math.pi * q / 8; d = f * math.cos(a) * 1.5 + np.cross(UP, f) * math.sin(a); w.plate(c + d * (24 + 14 * m) + UP * (18 - 22 * m), W.unit(d + UP * (0.8 - 0.6 * m)), UP, (22, 10, 26), t)
    w.part = "pond"
    for m in range(5):
        R = 60 + 108.0 * m; n2 = max(6, int(2 * math.pi * R / 112))
        for q in range(n2):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n2; w.plate(np.array([R * math.cos(a), GROUND - 4, R * math.sin(a)]), UP, np.array([-math.sin(a), 0, math.cos(a)]), (70 if m % 2 else 100, 12, 2 * math.pi * R / n2 - 8), JADE)
    w.part = "path round the pond"
    for m in range(4):
        R = 610 + 110.0 * m; n2 = int(2 * math.pi * R / 116)
        for q in range(n2):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n2; p = np.array([R * math.cos(a), GROUND + 8, R * math.sin(a)])
            if np.linalg.norm(p) < 1052 and p[2] < 860:
                w.plate(p, UP, np.array([-math.sin(a), 0, math.cos(a)]), (104, 14, 2 * math.pi * R / n2 - 7), W.BLUE if m < 2 or q % 3 else GOLD)


def build(w):
    ball_(w)
    park(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ball", "drop of drool", "man with a lead", "hat of the man", "bag with a biscuit", "empty collar", "stiff lead", "paw print", "poodle", "dog on its back", "dog that looks up", "lady in a good coat", "drop on the coat", "bench", "tree", "railing", "duck on the pond", "pond", "path round the pond")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Microscope", "membrane": "Riverbank", "cytoplasm": ("Downhillfast", "streams"), "sky": "Croakers"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Goose", "element": "Time", "count": 4},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Dragonfly", "element": "Space", "count": 4},
]
HIVES = []
