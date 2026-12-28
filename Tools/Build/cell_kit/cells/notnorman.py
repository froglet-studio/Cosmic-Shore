"""The front room of number sixty, with the light off, at ten minutes to eight."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "notnorman"
SEED = 5576
NAME = "That Is Not Norman"
DESCRIPTION = "There are twenty-three of them, and they have been in here since half past six. Some are behind the sofa. There are four in the curtains. Auntie Joan is under the table with the trifle, and she has not been much trouble. The core is the balloon that would not fit behind anything. At ten to eight somebody came up the path, very softly, and did something to the lock that took a bit longer than a key does. The door opened. They let him get right into the middle of the room. Then they all jumped up and shouted it, with the hooters, and the light went on. He has got a mask, and a striped jersey, and a sack. He has been in a great many front rooms, and this has never happened. Somebody has put a hat on him. He is having to sit down in a minute. It really is his birthday."
ORIGIN = {
    "maker": "twenty-three friends of Norman",
    "today": "who have been in here since half past six",
    "needs": "a balloon as big as the room with a knot and a string, a burglar seen from behind with a striped jersey, a cap and a sack, friends in paper hats who stand up behind a sofa with arms in the air, faces in the curtains, a table with a cake and candles, paper chains, presents with bows, letters on a banner, wall paper and a carpet",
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


def balloon(w):
    w.part = "knot of the balloon"; w.ring(-UP * 512, UP, 46, 34, 26, 11, GOLD); w.ring(-UP * 546, UP, 70, 26, 20, 13, RUBY); w.part = "shine of the balloon"
    for q in range(6):
        a, v = 2.02 - 0.03 * q, 0.86 - 0.11 * q; d = np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)]); w.plate(d * 497, d, W.unit(np.cross(X, d)), (54 - 5 * abs(q - 2), 12, 52), W.BLUE)
    w.part = "balloon"
    for m in range(12):
        v = -1.3 + 0.236 * m; R = 478 * math.cos(v); n = 20 if abs(v) < 0.85 else 10
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; d = np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)]); w.plate(d * 476, d, np.array([-math.sin(a), 0, math.cos(a)]), (107, 15, 2 * math.pi * R / n - 6), RUBY if m not in (4, 7) else GOLD)


def burglar(w):
    h = np.array([95.0, -300.0, 690.0]); b = -Z; w.part = "burglar"; orb(w, h, 46, 18, GOLD, 10); w.part = "mask of the burglar"
    for q in range(10):
        a = math.pi * 2 * q / 10; d = np.array([math.cos(a), 0.08, math.sin(a)]); w.plate(h + d * 58, d, UP, (36, 9, 22), JADE)
    for e in (-1, 1):
        w.rod([h + Z * 66, h + Z * 78 + X * 26 * e - UP * 26, h + Z * 74 + X * 34 * e - UP * 58], 15, 9, 30, JADE, normal=Z)
    w.part = "paper hat"
    for q in range(8):
        a = math.pi * 2 * q / 8; d = np.array([math.cos(a), 0, math.sin(a)]); w.plate(h + d * 48 + UP * 66, W.unit(d + UP * 0.15), UP, (36, 10, 40), GOLD if q % 2 else RUBY); w.plate(h + d * 52 + UP * 98, W.unit(d + UP * 0.1), UP, (17, 10, 22), GOLD if q % 2 else RUBY)
    w.part = "striped jersey"
    for m in range(6):
        w.ring(h - UP * (66 + 32 * m), UP, (46, 62, 66, 66, 64, 62)[m], 29, 17, 14, JADE if m % 2 else W.BLUE)
    for e in (-1, 1):
        P = [h - UP * 84 + X * 62 * e, h - UP * 120 + X * 108 * e, h - UP * (94 if e > 0 else 130) + X * 150 * e] if e > 0 else [h - UP * 84 - X * 62, h - UP * 60 - X * 104 + Z * 10, h - UP * 14 - X * 112 + Z * 26]
        for q in range(4):
            v = (q + 0.5) / 4 * 2; i = min(1, int(v)); p = P[i] + (P[i + 1] - P[i]) * (v - i); w.plate(p, Z, W.unit(P[i + 1] - P[i]), (30, 30, 27), JADE if q % 2 else W.BLUE)
    w.part = "sack of the burglar"; c = h + np.array([196.0, -148.0, -10.0])
    for m in range(5):
        w.ring(c + UP * (76 - 38 * m), UP, (26, 48, 66, 72, 58)[m], 37, 17, (9, 11, 13, 13, 12)[m], W.BLUE)
    w.ring(c + UP * 102, UP, 17, 13, 12, 8, GOLD); w.rod([c + UP * 112 - X * 12, c + UP * 158 - X * 6, c + UP * 196 + X * 4], 14, 14, 42, GOLD, normal=Z)
    for e in (-1, 1):
        w.rod([c + UP * 150 + X * 4, c + UP * 160 + X * 32 * e, c + UP * 192 + X * 34 * e], 11, 11, 32, GOLD, normal=Z)


def friend(w, h, k, coat, hat, up):
    """Somebody who has jumped up; h is the middle of the head."""
    f = W.unit(np.array([95.0 - h[0], -20 - 0.2 * h[1], 900 - h[2]])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "friend of Norman"
    for e in (-1, 1):
        w.ring(h + (f * 47 + s * 19 * e + u * 11) * k, f, 15 * k, 11, 10, 9, W.BLUE); w.plate(h + (f * 51 + s * 19 * e + u * 11) * k, f, u, (9 * k, 8, 10 * k), JADE)
    w.ring(h + (f * 47 - u * 22) * k, f, 14 * k, 11, 11, 9, RUBY); orb(w, h, 45 * k, 18, GOLD, 10)
    for m in range(3):
        w.ring(h - UP * (66 + 38 * m) * k, UP, (44, 58, 60)[m] * k, 35 * k, 16, 13, coat)
    if up:
        for e in (-1, 1):
            w.rod([h + (s * 56 * e - UP * 78) * k, h + (s * 104 * e - UP * 40) * k, h + (s * 116 * e + UP * 40) * k], 25 * k, 23, 50 * k, coat, normal=f); w.plate(h + (s * 118 * e + UP * 84) * k, f, UP, (32 * k, 14, 36 * k), GOLD)
    w.part = "paper hat"
    for q in range(8):
        a = math.pi * 2 * q / 8; d = np.array([math.cos(a), 0, math.sin(a)]); w.plate(h + (d * 47 + UP * 62) * k, W.unit(d + UP * 0.15), UP, (34 * k, 10, 36 * k), hat if q % 2 else W.BLUE); w.plate(h + (d * 50 + UP * 92) * k, W.unit(d + UP * 0.1), UP, (16 * k, 10, 20 * k), hat if q % 2 else W.BLUE)


def front_room(w):
    burglar(w); w.part = "sofa"
    for e in (-1, 1):
        for i in range(4):
            x = (470.0 + 112 * i) * e; z = 420.0 - 40 * i; t = JADE if e > 0 else RUBY; w.plate(np.array([x, -330.0, z]), Z, UP, (106, 34, 180), t); w.plate(np.array([x, -450.0, z + 66]), UP, X, (116, 44, 106), t); w.plate(np.array([x, -530.0, z + 118]), Z, UP, (106, 16, 84), W.BLUE); w.ring(np.array([x, -330.0, z + 22]), Z, 11, 9, 9, 7, GOLD)
    for x, y, z, k, c, a in ((470.0, -110.0, 330.0, 1.0, RUBY, 1), (640.0, -80.0, 280.0, 1.05, W.BLUE, 1), (810.0, -110.0, 230.0, 1.05, JADE, 1), (-470.0, -90.0, 330.0, 1.0, JADE, 1), (-640.0, -120.0, 280.0, 1.05, RUBY, 1), (-810.0, -80.0, 230.0, 1.05, W.BLUE, 1), (560.0, 90.0, 40.0, 1.05, JADE, 1), (740.0, 110.0, 0.0, 1.05, RUBY, 1), (-560.0, 100.0, 40.0, 1.05, W.BLUE, 1), (-740.0, 90.0, 0.0, 1.05, JADE, 1)):
        friend(w, np.array([x, y, z]), k, c, (RUBY, JADE, GOLD)[int(abs(x) / 10 + (x > 0)) % 3], a)
    for e in (-1, 1):
        for y in (190.0, 380.0):
            friend(w, np.array([(850.0 - 30 * (y > 200)) * e, y, 330.0]), 0.95, W.BLUE, GOLD if y < 200 else RUBY, 0)
    w.part = "curtain"
    for e in (-1, 1):
        for i in range(5):
            x = (760.0 + 46 * i) * e
            for m in range(8):
                p = np.array([x, 580.0 - 112 * m, 300.0 - 26 * (i % 2)])
                if np.linalg.norm(p) < 1048:
                    w.plate(p, W.unit(Z + X * (0.5 if i % 2 else -0.5)), UP, (44, 12, 108), RUBY if e > 0 else JADE)
        w.rod([np.array([v * e, 652.0, 300.0]) for v in (690, 760, 830)], 20, 20, 68, GOLD, normal=Z)
    w.part = "table"; c = np.array([-330.0, -430.0, 640.0]); w.ring(c, UP, 62, 14, 62, 12, W.BLUE); w.ring(c, UP, 118, 14, 50, 18, W.BLUE); w.rod([c - UP * y for y in (26, 80, 134)], 28, 28, 54, GOLD, normal=Z); w.part = "cake"
    for m in range(3):
        w.ring(c + UP * (26 + 26 * m), UP, 62, 25, 24, 16, (GOLD, RUBY, W.BLUE)[m])
    for q in range(6):
        a = 1.047 * q; p = c + np.array([math.cos(a) * 40, 112, math.sin(a) * 40]); w.plate(p, Z, UP, (10, 10, 40), JADE); w.plate(p + UP * 34, Z, UP, (13, 11, 20), GOLD)
    w.part = "present with a bow"
    for x, z, a, t, o in ((400.0, 640.0, 92, RUBY, GOLD), (300.0, 730.0, 66, JADE, W.BLUE), (500.0, 580.0, 104, GOLD, RUBY)):
        c = np.array([x, GROUND + 18 + a / 2, z])
        for d in (X, -X, Z, -Z):
            w.plate(c + d * a / 2, d, UP, (a - 16, 13, a - 4), t); w.plate(c + d * (a / 2 + 14), d, UP, (15, 8, a), o)
        w.plate(c + UP * a / 2, UP, X, (a, 14, a), t)
        for e in (-1, 1):
            w.ring(c + UP * (a / 2 + 32) + X * 22 * e, Z, 18, 14, 9, 9, o)
    w.part = "banner"; n = W.unit(np.array([0, -0.25, 1.0])); write_(w, "SURPRISE", np.array([0, 560.0, 480.0]) + n * 18, n, UP, 13, 13, GOLD)
    for i in range(8):
        w.plate(np.array([-308.0 + 88 * i, 560.0, 480.0]), n, UP, (84, 11, 136), JADE if i % 2 else W.BLUE)
    w.part = "paper chain"
    for e in (-1, 1):
        for q in range(9):
            v = (q + 0.5) / 9; p = np.array([(370.0 + 480 * v) * e, 610.0 - 150 * math.sin(math.pi * v) + 20 * v, 470.0 - 130 * v]); w.ring(p, X if q % 2 else Z, 26, 13, 9, 11, (RUBY, GOLD, JADE)[q % 3])
    w.part = "wall paper"
    for e in (-1, 1):
        for j in range(7):
            for m in range(8):
                p = np.array([905.0 * e, -510 + 132.0 * m, 180.0 - 130 * j])
                if np.linalg.norm(p) < 1055:
                    w.plate(p, X, UP, (124, 13, 126), W.BLUE if j % 2 else (GOLD if m % 2 else JADE))
    w.part = "carpet"
    for i in range(-8, 9):
        for j in range(13):
            p = np.array([i * 118.0, GROUND, 800.0 - 122 * j]); q = max(abs(i), abs(j - 5))
            if np.linalg.norm(p) < 1052:
                w.plate(p, UP, X, (116, 14, 112), (GOLD, W.BLUE, JADE, W.BLUE, RUBY)[q % 5])


def build(w):
    balloon(w)
    front_room(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "knot of the balloon", "shine of the balloon", "balloon", "burglar", "mask of the burglar", "paper hat", "striped jersey", "sack of the burglar", "sofa", "friend of Norman", "curtain", "table", "cake", "present with a bow", "banner", "paper chain", "wall paper", "carpet")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Balloons", "membrane": "PaperChains", "cytoplasm": ("Shaving", "clumps"), "sky": "Nothingelseon"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Cicada", "element": "Space", "count": 4},
]
HIVES = []
