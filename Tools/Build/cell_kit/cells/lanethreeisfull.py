"""The public swimming baths at Cleethorpes, on a Tuesday, at the ladies' hour."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "lanethreeisfull"
SEED = 5512
NAME = "There Is No Rule About It"
DESCRIPTION = "There is no running. There is no diving, no pushing, no petting, no eating, and no bombs. It is up on the wall. The attendant has read it twice from the top to the bottom, and there is nothing on it about a whale. The core is the whale. He came in through the big window with the tide. He has put both of his flippers by his sides to take up less room. He paid. He has got a rubber band round his flipper with a number on it, and he has got a bathing cap, because he was told that you had to. There are twelve ladies in flowered caps going round the outside of him with their chins up. They are being very nice about it. One of them has asked him if he comes here often. He has not dared to breathe out. He has been holding it for forty minutes. The ceiling has just been painted. He is a whale, and he can do an hour and a half, but he has got a bit of a tickle."
ORIGIN = {
    "maker": "the starfish",
    "today": "who came in with him",
    "needs": "a very big whale's head with small eyes, a long mouth with lines under it and a bathing cap with flowers on, two flippers and a band on one of them, a pool of water in waves with lane ropes and floats, ladies in flowered caps who swim in a row, tiles in rows on the walls that go away from you, doors of changing cubicles with feet under them, a sign that says NO and a list, an attendant on a high chair with a whistle, a diving board, a clock, a rubber ring, a rubber duck, and a starfish",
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
def daisy(w, p, g, R, T):
    g = W.unit(g); s = W.unit(np.cross(g, UP if abs(g[1]) < 0.9 else X)); u = np.cross(g, s); w.part = "flower on a cap"; w.ring(p + g * 7, g, R * 0.2, R * 0.4, R * 0.36, 7, GOLD if T != GOLD else RUBY)
    for q in range(6):
        o = s * math.cos(math.pi * q / 3) + u * math.sin(math.pi * q / 3); w.plate(p + o * R * 0.74, W.unit(g + o * 0.2), o, (R * 0.5, 8, R * 0.62), T)


def whale(w):
    S = np.array([1.12, 0.94, 1.06]); f = lambda d, r: W.unit(d) * S * r; mouth = lambda a: -0.36 + 0.30 * (abs(a) / 1.6) ** 2.2; w.part = "eye of the whale"
    for e in (-1, 1):
        p = f(np.array([0.29 * e, 0.14, 0.93]), 514); g = W.unit(p + Z * 260); w.ring(p + g * 24 - UP * 8 - X * 12 * e, g, 20, 18, 34, 9, RUBY); w.ring(p + g * 4, g, 76, 24, 52, 18, W.BLUE); w.rod([p + g * 26 + X * 92 * k + UP * (66 + 26 * k * -e) for k in (-1.0, -0.4, 0.4, 1.0)], 34, 26, 58, GOLD, normal=g); w.part = "pink cheek"; q = f(np.array([0.52 * e, -0.05, 0.84]), 512); w.ring(q, W.unit(q), 34, 13, 58, 10, GOLD); w.part = "eye of the whale"
    w.part = "mouth of the whale"; L = [np.array([math.sin(a) * math.cos(mouth(a)), math.sin(mouth(a)), math.cos(a) * math.cos(mouth(a))]) for a in np.linspace(-1.75, 1.75, 23)]; w.rod([f(d, 512) for d in L], 32, 32, 76, RUBY, normal=Z)
    w.part = "line under the chin"
    for k in range(-8, 9):
        a = 0.135 * k; P = [f(np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)]), 503) for b in np.linspace(mouth(a) - 0.12, -1.16, 6)]; w.rod(P, 13, 17, 78, RUBY, normal=W.unit(P[2]))
    for q, (x, y, z) in enumerate(((0.0, 0.70, 0.72), (0.46, 0.72, 0.52), (-0.46, 0.72, 0.52), (0.24, 0.90, 0.34), (-0.24, 0.90, 0.34), (0.75, 0.62, 0.12), (-0.75, 0.62, 0.12), (0.0, 0.8, -0.6))):
        p = f(np.array([x, y, z]), 524); daisy(w, p, p, 66, W.BLUE if q % 2 else GOLD)
    w.part = "edge of the bathing cap"
    for q in range(34):
        a = 2 * math.pi * q / 34; p = f(np.array([math.cos(a) * math.cos(0.44), math.sin(0.44), math.sin(a) * math.cos(0.44)]), 508); w.plate(p, W.unit(p), np.array([-math.sin(a), 0, math.cos(a)]), (30, 32, 88), W.BLUE)
    for m in range(17):
        b = -1.36 + 0.165 * m; R = 484 * math.cos(b); n = max(6, int(2 * math.pi * R / 86))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.part = "bathing cap" if b > 0.46 else "side of the whale"; w.plate(d * S * 484, W.unit(d / S), np.array([-math.sin(a), 0, math.cos(a)]), (75, 17, 2.1 * math.pi * R / n - 5), RUBY if b > 0.46 else W.BLUE if b < mouth(math.atan2(d[0], d[2])) else JADE)
    w.part = "flipper of the whale"
    for e in (-1, 1):
        P = [np.array([560.0 * e, -150.0, 90.0]), np.array([640.0 * e, -230.0, 210.0]), np.array([630.0 * e, -300.0, 340.0]), np.array([560.0 * e, -350.0, 450.0])]; w.rod(P, 150, 30, 62, JADE, normal=W.unit(X * e + UP * 0.9), taper=lambda t: 0.85 + 0.4 * math.sin(math.pi * t) - 0.35 * t)
    w.part = "band with a number"; c = np.array([-668.0, -268.0, 300.0]); w.ring(c, W.unit(X * -1 + UP * 0.6), 34, 13, 15, 12, GOLD)


def lady(w, c, k, e):
    h = c + UP * 50; f = W.unit(np.array([-0.35 * e, 0.12, 1.0])); s = W.unit(np.cross(UP, f)); w.part = "eye of a lady"
    for g in (-1, 1):
        w.plate(h + s * 15 * g + f * 41 + UP * 4, f, s, (8, 9, 20), RUBY)
    w.plate(h + f * 42 - UP * 16, f, s, (8, 9, 22), RUBY); daisy(w, h + UP * 40 + f * 26, UP * 0.7 + f, 25, W.BLUE); w.part = "lady who swims"; orb(w, h, 38, 18, GOLD, 10); w.ring(h + UP * 20, UP, 41, 13, 13, 13, (RUBY, JADE)[k % 2])
    for m in range(2):
        w.ring(h + UP * (32 + 13 * m), UP, 32 - 14 * m, 13, 17, 11 - 3 * m, (RUBY, JADE)[k % 2])
    for g in (-1, 1):
        w.rod([c + s * 40 * g, c + s * 80 * g + f * 30 + UP * 6, c + s * 62 * g + f * 74 + UP * 4], 17, 15, 28, GOLD, normal=UP)


def pool(w):
    k = 0
    for e in (-1, 1):
        for q in range(6):
            z = 610.0 - 210 * q; x = 480.0 + 90 * min(q, 2) + 40 * (q % 2); c = np.array([x * e, -430.0 + 10 * (q % 2), z])
            if 640 < np.linalg.norm(c) < 1020:
                lady(w, c, k, e)
            k += 1
        w.part = "float of the lane"
        for q in range(26):
            p = np.array([330.0 * e * (1.35 if abs(q - 14) < 6 else 1.0), -520.0 + 10 * math.sin(q), 800.0 - 62 * q])
            if 600 < np.linalg.norm(p) < 1080:
                w.ring(p, Z, 11, 40, 14, 8, RUBY if q % 2 else W.BLUE)
    w.part = "wave of the pool"
    for m in range(-9, 9):
        for q in range(12):
            x = 148.0 * q - 814 + 40 * (m % 2); z = 100.0 * m + 20; y = -575 + 24 * math.sin(0.8 * m + 1.1 * q); p = np.array([x, y, z])
            if 590 < np.linalg.norm(p) < 1110:
                w.plate(p, W.unit(UP + 0.24 * Z * math.cos(0.8 * m + 1.1 * q)), X, (82, 11, 138), JADE if (m * 2 + q) % 5 == 0 else W.BLUE)


def baths(w):
    for e in (-1, 1):
        f = X * -e
        for q in range(6):
            z = 480.0 - 190 * q; x = 905.0 if abs(z) < 420 else 830.0; T = (RUBY, GOLD, W.BLUE)[(q + (e > 0)) % 3]; p = np.array([x * e, -130.0, z])
            if np.linalg.norm(p) < 1050:
                w.part = "foot under the door"
                for d in (-20.0, 20.0):
                    w.plate(p + np.array([-6.0 * e, -156, d]), UP, X, (24, 18, 56), GOLD if T != GOLD else RUBY)
                w.part = "door of a cubicle"
                for m in range(5):
                    w.plate(p + UP * (44 * m - 88), W.unit(f + UP * 0.25), Z, (38, 10, 140), T)
                for d in (-1, 1):
                    w.plate(p + Z * 82 * d, f, UP, (13, 24, 330), RUBY)
            for r in range(4):
                for d in (-45.0, 45.0):
                    p = np.array([(x + 14) * e, 100.0 + 92 * r, z + d])
                    if np.linalg.norm(p) < 1095:
                        w.part = "tile"; w.plate(p, f, Z, (84, 11, 84), W.BLUE if (2 * r + 2 * q + (d > 0)) % 3 else JADE)
    w.part = "word on the sign"; c = np.array([620.0, 420.0, 580.0]); g = W.unit(np.array([-0.45, -0.2, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); write_(w, "NO", c + g * 16 + u * 76, g, u, 11, 11, GOLD); w.part = "list of rules"
    for m in range(5):
        w.plate(c + g * 14 - u * (6 + 28 * m) + s * 14, g, s, (9, 8, 124 - 22 * (m % 2)), JADE); w.plate(c + g * 14 - u * (6 + 28 * m) - s * 78 * np.sign(s[0]), g, s, (13, 8, 13), RUBY)
    w.part = "sign"; w.plate(c, g, u, (232, 10, 290), W.BLUE); w.part = "eye of the attendant"; h = np.array([-560.0, 470.0, 600.0]); f = W.unit(np.array([0.4, -0.15, 1.0])); s = W.unit(np.cross(UP, f))
    for e in (-1, 1):
        w.ring(h + s * 17 * e + f * 43 + UP * 6, f, 12, 9, 10, 9, W.BLUE); w.ring(h + s * 17 * e + f * 49 + UP * 6, f, 4, 9, 8, 6, RUBY)
    w.part = "whistle"; w.ring(h + f * 58 - UP * 18, s, 12, 17, 13, 8, RUBY); w.part = "attendant on a high chair"; orb(w, h, 40, 20, GOLD, 10); w.ring(h + UP * 28, UP, 47, 10, 18, 13, JADE)
    for m in range(3):
        w.ring(h - UP * (56 + 32 * m), UP, 34 + 3 * m, 30, 15, 11, W.BLUE)
    for e in (-1, 1):
        w.rod([h + s * 20 * e - UP * 140 + f * 20, h + s * 24 * e - UP * 150 + f * 74, h + s * 24 * e - UP * 216 + f * 78], 19, 19, 30, GOLD, normal=X); w.part = "high chair"; w.rod([h + s * 50 * e - UP * 160, h + s * 86 * e - UP * 430], 18, 18, 56, RUBY, normal=f); w.part = "attendant on a high chair"
    w.part = "high chair"; w.plate(h - UP * 166 - f * 10, UP, s, (90, 15, 120), RUBY)
    for m in range(3):
        w.plate(h - UP * (230 + 64 * m) + f * 4, f, s, (14, 14, 116 + 18 * m), RUBY)


def things(w):
    w.part = "rubber duck"; c = np.array([-150.0, -440.0, 740.0]); h = c + np.array([42.0, 62, 12]); w.ring(h + np.array([12.0, 8, 31]), Z, 6, 10, 10, 7, RUBY); w.plate(h + np.array([42.0, -4, 6]), Z, X, (14, 26, 34), RUBY); orb(w, h, 33, 14, GOLD, 9); orb(w, c, np.array([72, 42, 48]), 26, GOLD, 10); w.part = "rubber ring"; c = np.array([170.0, -450.0, 720.0]); g = W.unit(UP + Z * 0.7); s = W.unit(np.cross(g, X)); v = np.cross(g, s)
    for q in range(12):
        o = s * math.cos(2 * math.pi * q / 12) + v * math.sin(2 * math.pi * q / 12); w.ring(c + o * 76, W.unit(np.cross(g, o)), 27, 38, 13, 9, W.BLUE if q % 2 else RUBY)
    w.part = "clock"; c = np.array([0, 720.0, 470.0]); g = W.unit(Z - UP * 0.5); s = X; u = np.cross(g, s); w.ring(c, g, 92, 19, 18, 22, GOLD); w.plate(c + g * 12 + u * 30, g, u, (10, 8, 62), RUBY); w.plate(c + g * 12 - s * 24, g, s, (13, 8, 46), RUBY); w.ring(c, g, 40, 9, 78, 15, W.BLUE); w.part = "diving board"; w.plate(np.array([330.0, 610.0, 470.0]), UP, Z, (96, 15, 330), JADE); w.ring(np.array([330.0, 580.0, 380.0]), X, 26, 96, 13, 10, RUBY); w.part = "starfish"; c = np.array([-330.0, 160.0, 740.0]); g = W.unit(np.array([0.2, 0, 1.0]))
    w.ring(c + g * 6, g, 10, 14, 20, 8, GOLD)
    for q in range(5):
        a = 2 * math.pi * q / 5 + 0.3; o = np.array([math.cos(a), math.sin(a), 0]); w.rod([c + o * 18, c + o * 50, c + o * 86], 36, 14, 24, RUBY, normal=g, taper=lambda t: 1 - 0.7 * t)


def build(w):
    whale(w)
    things(w)
    pool(w)
    baths(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the whale", "pink cheek", "mouth of the whale", "line under the chin", "flower on a cap", "edge of the bathing cap", "bathing cap", "side of the whale", "flipper of the whale", "band with a number", "eye of a lady", "lady who swims", "float of the lane", "wave of the pool", "foot under the door", "door of a cubicle", "tile", "word on the sign", "list of rules", "sign", "eye of the attendant", "whistle", "attendant on a high chair", "high chair", "rubber duck", "rubber ring", "clock", "diving board", "starfish")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Splash", "membrane": "Submarinecut", "cytoplasm": ("Backflip", "streams"), "sky": "Aquarium"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Penguin", "element": "Mass", "count": 3},
    {"species": "Otter", "element": "Time", "count": 3},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Goose", "element": "Space", "count": 4},
]
HIVES = []
