"""The cloak room of Mill Lane Infants, down by the boiler, during the last lesson of the winter term."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "wrongcoat"
SEED = 5550
NAME = "Somebody Has Got the Wrong Coat"
DESCRIPTION = "There are thirty pegs, and each one has got a picture over it, so that nobody has to be able to read. The core is the football. It is hanging in its net until somebody says sorry. The coats are all in their places. The boots are under them, and some of them are in pairs. The caretaker comes by here at two o'clock to do the boiler, and today he has counted thirty one. The second one on the right is very big. It is brown. It has got a nice thick collar, and it is warm, and when he hung a scarf on it, it said thank you. It came in out of the snow just after dinner, and it found a gap between Peter and Jean, and it shut its eyes. It is only going to stay till March. The bell is going to go in four minutes, and thirty children are going to run in here and put on the first thing they get hold of."
ORIGIN = {
    "maker": "the big one",
    "today": "who is only going to stay till March",
    "needs": "a football with pale and violet patches that hangs in a gold net, two long rows of pegs that run away from you, each with a picture card, a coat with sleeves and buttons, benches with boots under them, a shelf with bags, one coat that is a bear with round ears, shut eyes and claws, a caretaker with a broom, a puddle and a floor in squares",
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


def football(w):
    g = (1 + math.sqrt(5)) / 2; V = [W.unit(np.array(v, float)) for v in ((0, 1, g), (0, 1, -g), (0, -1, g), (0, -1, -g), (1, g, 0), (1, -g, 0), (-1, g, 0), (-1, -g, 0), (g, 0, 1), (g, 0, -1), (-g, 0, 1), (-g, 0, -1))]; c, s = math.cos(0.2), math.sin(0.2); V = [np.array([v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c]) for v in V]; w.part = "violet patch"
    for v in V:
        a = W.unit(np.cross(v, np.array([0.31, 0.9, 0.2]))); b = np.cross(v, a); w.plate(v * 497, v, a, (150, 16, 150), RUBY); w.plate(v * 495, v, a + b, (150, 12, 150), RUBY)
    w.part = "seam"
    for i in range(12):
        for j in range(i):
            if V[i] @ V[j] > 0.4:
                m = [W.unit(V[i] * (1 - t) + V[j] * t) for t in (0.33, 0.44, 0.56, 0.67)]
                for p, q in zip(m, m[1:]):
                    k = W.unit(p + q); w.plate(k * 497, k, q - p, (16, 14, np.linalg.norm(q - p) * 490), GOLD)
    w.part = "football"
    for m in range(13):
        b = -1.35 + 0.225 * m; R = 482 * math.cos(b); n = max(6, int(2 * math.pi * R / 112))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 474, d, np.array([-math.sin(a), 0, math.cos(a)]), (98, 10, 2 * math.pi * R / n - 6), W.BLUE)
    w.part = "net"
    for q in range(8):
        a = 2 * math.pi * q / 8; w.rod([np.array([math.cos(a) * 300, 440.0, math.sin(a) * 300]), np.array([math.cos(a) * 170, 540.0, math.sin(a) * 170]), np.array([math.cos(a) * 30, 640.0, math.sin(a) * 30])], 13, 13, 60, GOLD, normal=np.array([math.cos(a), 0, math.sin(a)]))
    w.rod([UP * 660, UP * 760, UP * 860, UP * 960], 22, 22, 90, GOLD, normal=Z)


def coat(w, x, z, e, t, q):
    n = np.array([-1.0 * e, 0, 0]); c = np.array([x, 0, z]); w.part = "button"
    for m in range(3):
        w.plate(c + n * 40 + UP * (20 - 84 * m), n, UP, (15, 9, 15), GOLD if t != GOLD else RUBY)
    w.part = "coat"
    for m in range(6):
        W2 = 74 + 13 * m
        for j in (-1, 1):
            w.plate(c + n * (24 + 3 * (m % 2)) + UP * (74 - 60 * m) + Z * W2 * 0.25 * j * 1.02, n, UP, (W2 * 0.5 - 3, 20, 57), t)
    w.part = "sleeve"
    for j in (-1, 1):
        w.rod([c + n * 20 + UP * 84 + Z * 50 * j, c + n * 22 - UP * 20 + Z * 68 * j, c + n * 24 - UP * 130 + Z * 74 * j], 25, 22, 50, t, normal=n); w.plate(c + n * 24 - UP * 164 + Z * 75 * j, n, UP, (28, 24, 22), W.BLUE if t != W.BLUE else RUBY)
    w.part = "collar"; w.plate(c + n * 24 + UP * 122, n, Z, (30, 26, 66), W.BLUE if t != W.BLUE else RUBY)


def rows(w):
    zs = [590.0 - 172 * q for q in range(8)]; T = (RUBY, JADE, GOLD, JADE, W.BLUE, RUBY, JADE)
    for e in (-1, 1):
        for q, z in enumerate(zs):
            x = 700.0 * e; n = np.array([-1.0 * e, 0, 0])
            if np.hypot(x, z) > 990:
                continue
            if e < 0 and q == 1:
                w.part = "shut eye"; h = np.array([x + 96.0, 90.0, z + 10]); f = W.unit(np.array([0.72, 0, 0.7])); s = W.unit(np.cross(UP, f))
                for j in (-1, 1):
                    w.rod([h + f * 74 + s * (30 * j + k) + UP * (18 - 0.028 * k * k) for k in (-17.0, 0.0, 17.0)], 13, 13, 20, RUBY, normal=f)
                w.part = "nose of the bear"; orb(w, h + f * 98 - UP * 16, 20, 9, RUBY, 9); w.part = "muzzle of the bear"; orb(w, h + f * 68 - UP * 28, 38, 14, W.BLUE, 10); w.part = "ear of the bear"
                for j in (-1, 1):
                    w.ring(h + s * 60 * j + UP * 62, f, 24, 26, 18, 9, GOLD)
                w.part = "scarf"; w.ring(h - UP * 78 - f * 6, UP, 74, 30, 22, 15, JADE); w.rod([h - UP * 96 + f * 80, h - UP * 170 + f * 96, h - UP * 240 + f * 92], 34, 12, 48, JADE, normal=f); w.part = "bear"; orb(w, h, 78, 32, GOLD, 13)
                for m in range(8):
                    w.ring(h - UP * (112 + 46 * m) - f * 20, UP, (74, 88, 98, 104, 104, 98, 88, 76)[m], 43, 17, 15, GOLD)
                w.part = "arm of the bear"
                for j in (-1, 1):
                    P = h - UP * 130 + s * 92 * j; w.rod([P, P - UP * 90 + s * 24 * j + f * 24, P - UP * 180 + f * 40], 44, 42, 48, GOLD, normal=f)
                    for k in (-1, 0, 1):
                        w.plate(P - UP * 226 + f * 46 + s * 13 * k, f, UP, (8, 10, 30), W.BLUE)
                continue
            t = T[(q + 3 * (e > 0)) % 7]; w.part = "peg"; w.rod([np.array([x, 156.0, z]), np.array([x, 156.0, z]) + n * 60], 16, 16, 28, GOLD, normal=UP); coat(w, x, z, e, t, q); w.part = "picture card"; o = np.array([x + 6 * n[0], 236.0, z]); w.plate(o, n, UP, (70, 11, 70), W.BLUE); k = q % 4
            if k == 0:
                w.ring(o + n * 13, n, 15, 14, 9, 8, RUBY)
            elif k == 1:
                w.plate(o + n * 13, n, UP + Z, (30, 9, 30), JADE)
            elif k == 2:
                w.plate(o + n * 13, n, UP, (14, 9, 44), GOLD); w.plate(o + n * 13, n, Z, (14, 9, 44), GOLD)
            else:
                w.plate(o + n * 13 - UP * 8, n, Z, (18, 9, 40), RUBY); w.plate(o + n * 13 + UP * 12, n, UP, (14, 9, 18), RUBY)
            if q % 3 != 1:
                w.part = "boot"
                for j in (-1, 1):
                    b = np.array([x + 110 * n[0], GROUND + 24, z + 30 * j]); w.plate(b + n * 22, UP, X, (36, 24, 84), t if t != W.BLUE else GOLD); w.plate(b + UP * 50 - n * 6, n, UP, (38, 36, 66), t if t != W.BLUE else GOLD)
            w.part = "bag on the shelf"
            if q % 2 == e % 2 or q % 3 == 0:
                w.plate(np.array([x + 24 * n[0], 372.0, z]), n, Z, (76, 56, 104), T[(q + 4) % 7]); w.plate(np.array([x + 58 * n[0], 366.0, z]), n, Z, (15, 10, 60), W.BLUE if T[(q + 4) % 7] != W.BLUE else RUBY)
        w.part = "shelf"
        for q in range(9):
            p = np.array([708.0 * e, 318.0, 620.0 - 122 * q])
            if np.linalg.norm(p) < 1040:
                w.plate(p, UP, Z, (120, 20, 116), W.BLUE)
        w.part = "bench"
        for q in range(9):
            p = np.array([690.0 * e, GROUND + 160, 560.0 - 122 * q])
            if np.linalg.norm(p) < 1040:
                w.plate(p, UP, Z, (130, 22, 116), GOLD if q % 2 else RUBY)
        w.part = "tile of the wall"
        for q in range(9):
            for m in range(9):
                p = np.array([772.0 * e, GROUND + 60 + 118 * m, 560.0 - 122 * q])
                if np.linalg.norm(p) < 1070:
                    w.plate(p, X, UP, (112, 18, 108), JADE if m < 3 else W.BLUE if m % 2 else JADE)
    w.part = "caretaker"; h = np.array([250.0, -330.0, 710.0]); f = W.unit(np.array([-0.55, 0.12, 0.8])); s = W.unit(np.cross(UP, f))
    for j in (-1, 1):
        w.ring(h + f * 46 + s * 18 * j + UP * 6, f, 11, 10, 10, 8, W.BLUE); w.plate(h + f * 53 + s * 18 * j + UP * 6, f, UP, (10, 8, 10), RUBY)
    w.rod([h + f * 50 + s * x0 - UP * 16 for x0 in (-26.0, 0.0, 26.0)], 15, 14, 25, W.BLUE, normal=f); orb(w, h, 46, 21, GOLD, 10); w.ring(h + UP * 34, UP, 46, 25, 16, 12, RUBY); w.plate(h + UP * 28 + f * 60, UP, s, (34, 9, 60), RUBY)
    for m in range(3):
        w.ring(h - UP * (64 + 36 * m), UP, 44 + 6 * m, 33, 15, 12, RUBY)
    w.part = "broom"; b = h + s * 88 + f * 30; w.rod([b + UP * 90, b, b - UP * 100, b - UP * 180], 14, 14, 84, GOLD, normal=Z)
    for q in range(5):
        w.plate(b + np.array([(q - 2) * 22.0, -212, 0]), Z, UP, (18, 24, 52), GOLD if q % 2 else RUBY)
    w.part = "puddle"; w.ring(np.array([-250.0, GROUND + 16, 640.0]), UP, 70, 12, 60, 13, W.BLUE); w.part = "square of the floor"
    for i in range(-5, 6):
        for j in range(15):
            p = np.array([i * 112.0, GROUND, 800.0 - 112 * j])
            if 570 < np.linalg.norm(p) < 1070:
                w.plate(p, UP, X, (106, 14, 106), RUBY if (i + j) % 2 else GOLD)


def build(w):
    football(w)
    rows(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "violet patch", "seam", "football", "net", "button", "coat", "sleeve", "collar", "shut eye", "nose of the bear", "muzzle of the bear", "ear of the bear", "scarf", "bear", "arm of the bear", "peg", "picture card", "boot", "bag on the shelf", "shelf", "bench", "tile of the wall", "caretaker", "broom", "puddle", "square of the floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Icefishing", "cytoplasm": ("Sock", "layers"), "sky": "Backwards"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
