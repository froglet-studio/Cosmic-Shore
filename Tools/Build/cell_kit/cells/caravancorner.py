"""The inside of a caravan, on a bend, on the way to the sea."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "caravancorner"
SEED = 5441
NAME = "Everybody Lean"
DESCRIPTION = "You are not supposed to be in it when it is moving. She said that she would only be a minute, and she had just got the kettle on. The core is Gran. She has got the kettle in one hand and she has got the lid in the other, and she has not spilt a drop. She has gone all the way up on one leg. Everything else has gone to the left. The cups went first, and they went in a line, like ducks. The cupboards have come open, one, two, three, four, and said what is it, what is it. The beans are on the ceiling. The dog has gone by on the rug. He has gone by the other way. There is a goldfish in the sink, and he is the only one who is level. She has shouted. It has not done any good, there is a car, and there is a rope, and they have got the radio on. They are playing her song."
ORIGIN = {
    "maker": "the goldfish",
    "today": "who is the only one level",
    "needs": "a grandmother's round face with glasses gone sideways and curlers, a kettle with steam in one big hand and a lid in the other, a room that has tipped over with a window on each side and one at the end, cupboards with their doors open, cups in a line going through the air, plates, tins, a dog on a rug with his ears out, a lamp that hangs straight down, curtains that all point one way, a fish in a bowl with the water flat, playing cards, and a cake with a cherry",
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
TIP = 0.34
L = np.array([math.cos(TIP), math.sin(TIP), 0.0])
V = np.array([-math.sin(TIP), math.cos(TIP), 0.0])


def gran(w):
    f = lambda a, b: V * math.sin(b) + (L * math.sin(a) + Z * math.cos(a)) * math.cos(b)
    for e in (-1, 1):
        w.part = "glasses gone sideways"; d = f(0.36 * e, 0.18 + 0.12 * e); w.ring(d * 522, d, 118, 22, 20, 28, RUBY); w.part = "her eye"; w.ring(d * 514, d, 76, 24, 32, 20, W.BLUE); w.ring(d * 518, d, 42, 24, 26, 13, JADE); w.plate(d * 522, d, UP, (42, 22, 42), RUBY); w.part = "her brow"
        for q in range(6):
            t = (q - 2.5) / 2.5; g = f(0.36 * e + 0.2 * t, 0.56 + 0.12 * e - 0.05 * t * t); w.plate(g * 508, g, W.unit(np.cross(V, g)), (22, 22, 40), W.BLUE)
        w.part = "cheek"; d = f(0.62 * e, -0.22); s = W.unit(np.cross(V, d)); u = np.cross(d, s)
        for i in range(14):
            r = 15 * math.sqrt(i + 0.5); a = 2.399963 * i; w.plate(d * 502 + (s * math.cos(a) + u * math.sin(a)) * r * 1.4, d, u, (27, 14, 27), RUBY)
    w.part = "bridge of the glasses"; d = f(0, 0.19); w.plate(d * 526, d, W.unit(L + V * 0.3), (18, 20, 100), RUBY); w.part = "her nose"; orb(w, f(0, -0.02) * 520, np.array([42, 42, 40]), 24, GOLD, 13); w.part = "her mouth"
    for q in range(16):
        t = 2 * math.pi * q / 16; g = f(0.15 * math.cos(t), -0.40 + 0.12 * math.sin(t)); w.plate(g * 508, g, W.unit(-L * math.sin(t) * 0.15 + V * 0.12 * math.cos(t)), (20, 26, 30), RUBY)
    w.part = "tooth"; d = f(0.03, -0.32); w.plate(d * 504, d, V, (30, 16, 34), W.BLUE); w.part = "curler"
    for m in range(3):
        for q in range(7 - m):
            a = (q - (6 - m) / 2) * 0.36; d = f(a, 0.76 + 0.24 * m)
            if d @ V < 0.98:
                s = W.unit(np.cross(V, d))
                for k in (-1, 0, 1):
                    w.ring(d * 536 + s * 34 * k, s, 36, 31, 13, 9, JADE if k else GOLD)
    w.part = "her face"; N = 520
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = L * q * math.cos(a) + V * v + Z * q * math.sin(a); hair = v > 0.64 or d[2] < 0.05; w.plate(d * (494 if hair else 484), d, W.unit(np.cross(d, V) + 0.01 * Z), (54, 18 if hair else 15, 58), W.BLUE if hair else GOLD)


def kettle(w):
    c = np.array([-660.0, 150.0, 540.0]); w.part = "kettle"
    for m in range(6):
        w.ring(c + UP * (30 * m - 75), UP, (78, 92, 96, 88, 70, 44)[m], 29, 18, 18, JADE)
    w.rod([c + np.array([-84.0, -10, 0]), c + np.array([-150.0, 40, 10]), c + np.array([-176.0, 92, 16])], 32, 32, 36, JADE, normal=Z, taper=lambda t: 1 - 0.4 * t); w.rod([c + np.array([-74.0, 84, 0]), c + np.array([-46.0, 160, 0]), c + np.array([46.0, 160, 0]), c + np.array([74.0, 84, 0])], 20, 24, 44, RUBY, normal=Z); w.part = "her hand"; h = c + UP * 172
    for q in range(4):
        w.plate(h + X * (27 * q - 40), W.unit(UP + Z * 0.8), W.unit(Z - UP * 0.5), (24, 30, 74), GOLD)
    w.rod([h + UP * 24 - Z * 20, h + np.array([110.0, 70, -120]), h + np.array([190.0, 40, -260])], 72, 64, 48, RUBY, normal=UP); w.part = "steam"
    for q in range(3):
        w.rod([c + np.array([-180.0 - 14 * q + 26 * math.sin(3.6 * t + 2 * q), 120 + 230 * t, 20.0 + 26 * q]) for t in np.linspace(0, 1, 7)], 11, 11, 34, W.BLUE, normal=Z)
    w.part = "lid"; c = np.array([660.0, 420.0, 520.0]); w.ring(c, W.unit(UP + X * 0.3), 60, 12, 44, 14, JADE); orb(w, c + UP * 26, 17, 9, GOLD, 8); w.part = "her hand"; h = c + np.array([-20.0, 58, 10])
    for q in range(4):
        w.plate(h + X * (24 * q - 36), W.unit(UP * 0.8 + Z), W.unit(-UP + Z * 0.3), (22, 24, 62), GOLD)
    w.rod([h + UP * 30, h + np.array([-90.0, 60, -130]), h + np.array([-170.0, 10, -250])], 70, 62, 48, RUBY, normal=UP)


def van(w):
    A = lambda l, v, z: L * l + V * v + Z * z
    ok = lambda p: 520 < np.linalg.norm(p) < 1108
    w.part = "floor of the caravan"
    for x in range(-6, 7):
        for k in range(10):
            p = A(118.0 * x, -640.0, 680.0 - 118 * k)
            if ok(p):
                w.plate(p, V, Z, (115, 24, 115), RUBY if (x + k) % 2 else W.BLUE)
    w.part = "roof of the caravan"
    for x in range(-6, 7):
        for k in range(9):
            p = A(118.0 * x, 700.0 - 0.00022 * (118.0 * x) ** 2, 620.0 - 118 * k)
            if ok(p):
                w.plate(p, W.unit(V + L * 0.00044 * 118 * x), Z, (115, 24, 115), W.BLUE if x % 3 else JADE)
    w.part = "wall of the caravan"
    for e in (-1, 1):
        for y in range(10):
            for k in range(10):
                z = 680.0 - 118 * k; v = -570.0 + 118 * y; p = A(800.0 * e, v, z)
                if ok(p) and not (1 < k < 6 and 4 <= y <= 7):
                    w.plate(p, L * e, Z, (115, 24, 115), GOLD if y < 4 else JADE if (y + k) % 4 == 0 else W.BLUE)
        w.part = "frame of the window"
        for q in range(4):
            for y in (4.45, 7.55) if False else (-105.0, 380.0):
                p = A(764.0 * e, y + (22 if y < 0 else -22), 440.0 - 118 * q); w.plate(p, L * e, Z, (26, 30, 116), RUBY)
        w.part = "curtain that points one way"
        for q in range(5):
            p = A(752.0 * e, 340.0, 460.0 - 26 * q); g = W.unit(-V * 0.6 + np.array([0.75, -0.5, 0])); g = W.unit(np.array([0.62 if e < 0 else 0.10, -1.0, 0.35])); w.plate(p + g * 105, W.unit(np.cross(g, Z)), g, (24, 12, 200), GOLD if q % 2 else RUBY)
        w.part = "wall of the caravan"
    w.part = "cupboard with its door open"
    for q in range(4):
        e = 1 if q % 2 else -1; z = 330.0 - 0 * q if q < 2 else 60.0; p = A(650.0 * e, 560.0, z + 60)
        if ok(p):
            w.plate(p + L * 70 * e, L * e, Z, (150, 30, 170), RUBY); w.plate(p - L * 40 * e + Z * 92, W.unit(Z + L * 0.3 * e), L, (150, 16, 150), GOLD)


def flying(w):
    w.part = "cup in a line"; P = [np.array([-420.0 + 128 * q, -420.0 + 66 * math.sin(0.9 * q) - 12 * q, 690.0 + 20 * (q % 2)]) for q in range(8)]
    for q, c in enumerate(P):
        if np.linalg.norm(c) > 1070:
            continue
        g = W.unit(np.array([math.sin(0.8 * q) * 0.6, 1.0, 0.25])); T = (JADE, GOLD, RUBY)[q % 3]
        for m in range(3):
            w.ring(c + g * 22 * m, g, 27 + 5 * m, 20, 10, 10, T)
        w.ring(c + g * 22 + W.unit(np.cross(g, Z)) * 48, Z, 15, 10, 9, 8, T)
        for m in range(2):
            w.plate(c + g * (84 + 20 * m) - X * (22 + 14 * m), Z, W.unit(X + g), (10, 10, 24), W.BLUE)
    w.part = "plate going by"
    for q, c in enumerate(([-300.0, 560.0, 620.0], [110.0, 640.0, 560.0], [430.0, 580.0, 600.0])):
        g = W.unit(np.array([0.5 - 0.5 * q, 0.6, 1.0])); w.ring(np.array(c), g, 66, 10, 22, 16, W.BLUE); w.ring(np.array(c), g, 32, 8, 40, 10, JADE if q % 2 else GOLD)
    w.part = "tin"
    for q, c in enumerate(([600.0, -330.0, 640.0], [690.0, -190.0, 560.0], [500.0, -500.0, 700.0])):
        g = W.unit(np.array([1.0, 0.4 * (q - 1), 0.5])); c = np.array(c)
        for m in range(3):
            w.ring(c + g * 30 * m, g, 36, 28, 14, 11, RUBY if m == 1 else GOLD)
    w.part = "dog on a rug"; c = np.array([-560.0, -430.0, 650.0]); g = L; w.plate(c - V * 74, V, g, (130, 12, 270), JADE)
    for q in range(8):
        w.plate(c - V * 74 + g * (148 if q % 2 else -148) + Z * (18 * q - 63), V, g, (8, 9, 28), GOLD)
    orb(w, c, np.array([78, 50, 48]), 38, GOLD, 14); h = c + g * 96 + V * 56; orb(w, h, 46, 28, GOLD, 13); w.plate(h + g * 40 - V * 10 + Z * 20, Z, g, (28, 26, 40), W.BLUE); w.plate(h + g * 64 - V * 4 + Z * 24, Z, g, (15, 14, 15), RUBY)
    for e in (-1, 1):
        w.plate(h - g * 50 + V * (22 + 14 * e) + Z * 12 * e, W.unit(V + Z * 0.4), W.unit(-g + V * 0.25 * e), (26, 10, 78), RUBY); w.ring(h + g * 12 + Z * 46 + V * (10 + 0 * e) + g * 17 * e, Z, 13, 10, 11, 8, W.BLUE)
    w.part = "fish who is level"; c = np.array([420.0, -330.0, 760.0])
    for m in range(6):
        t = -1.15 + 0.42 * m; w.ring(c + UP * 74 * math.sin(t), UP, 76 * math.cos(t), 27, 7, 16, W.BLUE)
    w.plate(c + UP * 34, UP, X, (110, 6, 110), JADE); orb(w, c - UP * 14, np.array([32, 20, 14]), 14, GOLD, 9)
    for e in (-1, 1):
        w.plate(c - UP * 14 + X * 42 + UP * 10 * e, Z, W.unit(X + UP * 0.6 * e), (13, 6, 26), RUBY)
    w.part = "lamp that hangs straight down"; c = np.array([-190.0, 650.0, 420.0]); w.rod([c + UP * 60, c], 8, 8, 34, W.BLUE, normal=Z)
    for m in range(4):
        w.ring(c - UP * 26 * m, UP, 24 + 17 * m, 24, 10, 10 + m, RUBY if m % 2 else GOLD)
    w.part = "cake"; c = np.array([170.0, -590.0, 780.0]); g = W.unit(np.array([0.4, 1.0, 0.3]))
    for m in range(3):
        w.ring(c + g * 26 * m, g, 60, 24, 34, 14, W.BLUE if m == 1 else GOLD)
    orb(w, c + g * 84, 16, 9, RUBY, 8); w.part = "playing card"; r = np.random.default_rng(52)
    for q in range(12):
        p = np.array([r.uniform(-560, 640), r.uniform(-120, 480), r.uniform(600, 740)])
        if math.hypot(p[0], p[1]) > 330 and np.linalg.norm(p) < 1060:
            f = W.unit(np.array([r.normal() * 0.5, r.normal() * 0.5, 1.0])); s = W.unit(np.cross(f, r.normal(size=3))); w.plate(p, f, s, (38, 6, 54), W.BLUE); w.plate(p + f * 7, f, W.unit(s + np.cross(f, s)), (15, 6, 15), RUBY if q % 2 else JADE)


def build(w):
    gran(w)
    kettle(w)
    flying(w)
    van(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "glasses gone sideways", "her eye", "her brow", "cheek", "bridge of the glasses", "her nose", "her mouth", "tooth", "curler", "her face", "kettle", "her hand", "steam", "lid", "floor of the caravan", "roof of the caravan", "wall of the caravan", "frame of the window", "curtain that points one way", "cupboard with its door open", "cup in a line", "plate going by", "tin", "dog on a rug", "fish who is level", "lamp that hangs straight down", "cake", "playing card")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Crockery", "membrane": "Caravanserai", "cytoplasm": ("Teacup", "streams"), "sky": "Hehasntgotalicence"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.0},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Dachshund", "element": "Mass", "count": 2},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
