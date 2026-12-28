"""Platform one at Great Snoring, at half past two on the day of the visit."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "wrongtrain"
SEED = 5572
NAME = "They Are Not the Queen"
DESCRIPTION = "The band has been practising since March. There is a red carpet, which is the curtain from the village hall. The mayor has got his chain on and a speech that is nine pages long. The core is the front of the engine. It came in at half past two exactly, and it stopped with the second carriage just at the end of the carpet, which took the driver a good deal of care. The doors opened. The band began. Then the first of them came down the step, and looked to the left, and looked to the right, and said baa. There are four hundred of them. The other train has gone to the market at Swaffham, and they are having some trouble there about who is to go in the pen. The mayor has thought it over. He is on page two, and it is going well. They are a very good audience. One of them has started on the carpet."
ORIGIN = {
    "maker": "the ones in the second carriage",
    "today": "who are not the queen",
    "needs": "the front of a steam engine with a round door, a lamp, buffers, a chimney and a number, carriages with doors and windows, sheep in the windows, sheep on a carpet, a mayor with a hat, a chain and a long speech, a brass band with a tuba, trumpets, a drum and hats with feathers, a roof on posts, flags, a clock, rails and a platform",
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
GROUND = -560.0


def engine(w):
    F = lambda x, y, z: np.array([float(x), float(y), float(z)]); w.part = "door of the engine"
    for m, (R, n, t) in enumerate(((60, 10, GOLD), (118, 16, JADE), (176, 22, JADE), (234, 28, JADE), (290, 34, GOLD))):
        z = math.sqrt(496 ** 2 - R ** 2) + 4
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; d = np.array([math.cos(a) * R, math.sin(a) * R, z]); u = d / np.linalg.norm(d); w.plate(d, u, np.array([-math.sin(a), math.cos(a), 0]), (52, 15, 2 * math.pi * R / n - 5), t)
    w.part = "handle of the door"
    for a in (0.6, 2.2):
        d = np.array([math.cos(a), math.sin(a), 0]); w.rod([F(0, 0, 530) + d * v for v in (-10, 60, 128)], 18, 14, 62, W.BLUE, normal=Z)
    w.ring(F(0, 0, 526), Z, 24, 24, 18, 10, RUBY); w.part = "boiler of the engine"
    for m in range(12):
        th = 0.72 + 0.196 * m; R = 484 * math.sin(th); n = 24
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; d = np.array([math.cos(a) * math.sin(th), math.sin(a) * math.sin(th), math.cos(th)]); w.plate(d * 482, d, np.array([-math.sin(a), math.cos(a), 0]), (88, 15, 2 * math.pi * R / n - 7), RUBY if m in (0, 1, 5, 9) else W.BLUE if m in (6, 10) else W.BLUE if m % 2 == 0 else JADE)
    w.part = "chimney"
    for m in range(5):
        w.ring(F(0, 520 + 48 * m, 130), UP, (96, 80, 76, 80, 106)[m], 44, 22, 17, GOLD if m in (0, 4) else JADE)
    w.part = "steam"
    for q, (x, y, z, r) in enumerate(((60, 800, 90, 60), (190, 850, 20, 78), (360, 840, -80, 92), (560, 780, -190, 100))):
        orb(w, F(x, y, z), r, 18, W.BLUE, 11)
    w.part = "buffer"
    for e in (-1, 1):
        for m in range(3):
            w.ring(F(330 * e, -400, 480 + 44 * m), Z, 34, 40, 14, 10, RUBY if m % 2 else W.BLUE)
        w.ring(F(330 * e, -400, 606), Z, 58, 18, 36, 14, GOLD); w.plate(F(330 * e, -400, 608), Z, UP, (54, 16, 54), W.BLUE)
    for q in range(9):
        w.plate(F(-300 + 75 * q, -470, 520), Z, X, (74, 18, 70), RUBY)
    w.part = "number of the engine"; write_(w, "1926", F(0, -470, 548), Z, UP, 9, 14, W.BLUE); w.part = "lamp of the engine"; w.ring(F(0, 392, 372), Z, 46, 44, 16, 13, GOLD); w.plate(F(0, 392, 388), Z, UP, (56, 14, 56), W.BLUE)


def sheep(w, c, f, k, body=True):
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); h = c + (UP * 212 + f * 78) * k if body else c; u = np.cross(f, s); u = u if u[1] > 0 else -u; w.part = "face of a sheep"
    for e in (-1, 1):
        w.ring(h + (f * 40 + s * 21 * e + u * 14) * k, W.unit(f + s * 0.4 * e), 12 * k, 11, 10, 8, W.BLUE); w.plate(h + (s * 68 * e + u * 14) * k, W.unit(f + UP * 0.2), W.unit(s * e - UP * 0.35), (24 * k, 12, 54 * k), JADE)
    for m, (y, a) in enumerate(((16, 62), (-14, 54), (-42, 40))):
        w.plate(h + (f * (24 + 5 * m) + u * y) * k, W.unit(f - UP * 0.12), u, (a * k, 18, 27 * k), JADE)
    w.plate(h + (f * 46 - u * 42) * k, f, s, (9 * k, 10, 26 * k), GOLD); w.part = "wool"
    for q in range(3):
        a = 0.62 * (q - 1); w.plate(h + (s * 58 * math.sin(a) + u * (12 + 44 * math.cos(a)) + f * 10) * k, f, s * math.cos(a) - u * math.sin(a), (30 * k, 34 * k, 34 * k), W.BLUE)
    if not body:
        w.ring(h - (UP * 74 + f * 10) * k, UP, 44 * k, 30 * k, 24, 10, W.BLUE); return
    b = c + UP * 108 * k; w.part = "leg of a sheep"
    for e in (-1, 1):
        for g in (-1, 1):
            w.rod([b + (s * 40 * e + f * 46 * g - UP * 66) * k, b + (s * 40 * e + f * 46 * g - UP * 104) * k], 22 * k, 22 * k, 36 * k, JADE, normal=f)
    w.part = "wool"
    for m in range(4):
        w.ring(b + f * (30 - 34 * m) * k, f, (50, 72, 72, 48)[m] * k, 31 * k, 20, 7, W.BLUE)
    w.plate(b - f * 92 * k, f, UP, (60 * k, 14, 60 * k), W.BLUE)


def man_(w, h, f, coat, name, long=7):
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); w.part = name
    for e in (-1, 1):
        w.plate(h + f * 50 + s * 18 * e + UP * 8, f, UP, (12, 10, 14), RUBY)
    orb(w, h, 46, 18, GOLD, 10)
    for m in range(long):
        w.ring(h - UP * (68 + 40 * m), UP, (46, 58, 60, 58, 60, 58, 56, 54)[m], 37, 16, 13, coat)
        if m < 5:
            w.plate(h - UP * (68 + 40 * m) + f * ((46, 58, 60, 58, 60)[m] + 9), f, UP, (12, 9, 12), GOLD)
    return f, s


def platform(w):
    h = np.array([-300.0, -190.0, 640.0]); f, s = man_(w, h, (0.3, 0.12, 0.9), JADE, "mayor"); w.rod([h + f * 58 - UP * 14 + s * v for v in (-40, 0, 40)], 14, 14, 36, W.BLUE, normal=f); w.part = "hat of the mayor"; w.ring(h + UP * 44, UP, 78, 10, 34, 16, RUBY); w.ring(h + UP * 70, UP, 46, 42, 16, 12, RUBY); w.plate(h + UP * 96, UP, X, (50, 11, 50), RUBY); w.part = "chain of the mayor"
    for q in range(9):
        a = math.pi * (q + 0.5) / 9; w.ring(h - UP * (78 + 74 * math.sin(a)) + s * 56 * math.cos(a) + f * 80, f, 10, 9, 8, 7, GOLD)
    w.part = "speech"; g = h - UP * 80 + f * 84 + s * 112
    for m in range(5):
        w.plate(g - UP * 62 * m + f * 15 * math.sin(m * 1.4), W.unit(f + UP * 0.35 * math.cos(m * 1.4)), UP, (92, 8, 58), W.BLUE)
        for v in (-14, 6):
            w.plate(g - UP * (62 * m + v) + f * (15 * math.sin(m * 1.4) + 14), W.unit(f + UP * 0.35 * math.cos(m * 1.4)), s, (6, 7, 64), RUBY)
    w.part = "tuba"; c = np.array([-640.0, -190.0, 300.0]); f, s = man_(w, c + UP * 10, (0.5, 0.05, 0.86), RUBY, "bandsman", 8); T = c + s * 70 + f * 60; w.part = "tuba"
    for m in range(5):
        w.ring(T + UP * (60 + 40 * m), UP, (24, 30, 44, 66, 98)[m], 36, 13, 9 + 2 * m, GOLD)
    w.rod([T + UP * 40, T - UP * 40, T - UP * 130, T - UP * 160 - s * 60, T - UP * 110 - s * 112, T - UP * 40 - s * 96 + f * 20], 36, 34, 64, GOLD, normal=f)
    for q, (x, z) in enumerate(((-800.0, 60.0), (-560.0, 470.0), (-700.0, -160.0))):
        c = np.array([x, -170.0, z]); f, s = man_(w, c, (-x * 0.0012 * 0.6, 0.05, 0.86), RUBY, "bandsman", 8); w.part = "trumpet"; a = c + f * 62 - UP * 20
        for m in range(5):
            w.ring(a + (f * 0.95 + UP * 0.2) * (26 + 27 * m), W.unit(f + UP * 0.2), (10, 11, 14, 24, 42)[m], 25, 9, 7 + 2 * (m > 2), GOLD)
    w.part = "hat with a feather"
    for x, y, z in ((-640.0, -180.0, 300.0), (-800.0, -170.0, 60.0), (-560.0, -170.0, 470.0), (-700.0, -170.0, -160.0)):
        c = np.array([x, y, z]); w.ring(c + UP * 52, UP, 56, 40, 14, 13, JADE); w.plate(c + UP * 74, UP, X, (56, 12, 56), JADE); w.rod([c + UP * 84, c + UP * 124 + X * 6, c + UP * 160 + X * 24], 20, 14, 38, W.BLUE, normal=Z)
    w.part = "drum"; c = np.array([-430.0, -440.0, 520.0]); d = W.unit(np.array([0.6, 0, 0.8]))
    for m in range(3):
        w.ring(c + d * (30 * m - 30), d, 76, 29, 14, 18, GOLD if m != 1 else W.BLUE)
    w.plate(c + d * 48, d, UP, (100, 9, 100), W.BLUE)
    sheep(w, np.array([40.0, GROUND + 20, 640.0]), (-0.05, 0.3, 1), 1.0); sheep(w, np.array([440.0, GROUND + 20, 620.0]), (-0.6, 0.3, 0.9), 1.15); sheep(w, np.array([620.0, GROUND + 20, 330.0]), (-0.6, 0.15, 0.8), 1.3)
    w.part = "carriage"
    for j in range(8):
        z = 520.0 - 150 * j; door = j % 3 == 1
        for y, hh, t in ((-440.0, 116, RUBY), (-318.0, 116, RUBY), (-10.0, 66, GOLD), (64.0, 72, W.BLUE)):
            p = np.array([770.0, y, z])
            if np.linalg.norm(p) < 1050 and not (door and y < -100):
                w.part = "carriage"; w.plate(p, X, UP, (142, 16, hh), t)
        if np.linalg.norm([760, -150, z]) < 1040:
            w.part = "frame of a window"
            for e in (-1, 1):
                w.rod([np.array([766.0, y, z + 64.0 * e]) for y in ((-480, -370, -260, -150, -50) if door else (-250, -150, -50))], 16, 16, 98, GOLD if door else W.BLUE, normal=X)
            sheep(w, np.array([742.0, -160.0 if not door else -190.0, z]), (-1, 0, 0.55), 1.0, body=False)
    w.part = "roof of the platform"
    for e in (-1, 1):
        for j in range(8):
            for i in range(3):
                p = np.array([(520.0 + 118 * i) * e, 560.0 - 52 * i, 560.0 - 128 * j])
                if 560 < np.linalg.norm(p) < 1050:
                    w.plate(p, W.unit(np.array([0.42 * e, 0.9, 0])), Z, (118, 13, 121), (JADE if j % 2 else W.BLUE))
            p = np.array([445.0 * e, 548.0, 560.0 - 128 * j])
            if 560 < np.linalg.norm(p) < 1050:
                w.plate(p, X, UP, (100, 12, 66), GOLD if j % 2 else RUBY)
    w.part = "post of the platform"
    for z in (380.0, 60.0, -260.0):
        w.rod([np.array([-880.0, y, z]) for y in np.linspace(GROUND + 20, 420, 11)], 28, 28, 92, JADE, normal=Z)
    w.part = "clock of the station"; c = np.array([-560.0, 300.0, 430.0]); n = W.unit(np.array([0.5, -0.2, 0.85])); w.ring(c, n, 92, 34, 18, 20, GOLD); w.plate(c, n, UP, (124, 14, 124), W.BLUE); s = W.unit(np.cross(UP, n)); u = np.cross(n, s); w.plate(c + n * 16 - u * 34, n, u, (12, 10, 66), RUBY); w.plate(c + n * 27 - u * 12 - s * 14, n, W.unit(-u * 0.6 - s), (14, 9, 40), RUBY); w.rod([c + UP * 112, c + UP * 170, c + UP * 220], 14, 14, 54, JADE, normal=Z)
    w.part = "flag"
    for q in range(11):
        p = np.array([-500.0 + 100 * q, 470.0 - 60 * math.sin(math.pi * q / 10), 640.0]); w.plate(p, Z, UP, (62, 9, 60), (GOLD, RUBY, JADE)[q % 3]); w.plate(p + UP * 38, UP, X, (8, 8, 96), W.BLUE)
    w.part = "carpet"
    for i in range(9):
        for j in range(2):
            p = np.array([700.0 - 118 * i, GROUND + 14, 700.0 - 108 * j - 20 * (i > 4)])
            if 560 < np.linalg.norm(p) < 1050 and i != 7:
                w.plate(p, UP, X, (102, 12, 113), RUBY)
    w.part = "stone of the platform"
    for i in range(-8, 9):
        for j in range(13):
            p = np.array([i * 118.0, GROUND - 10, 800.0 - 128 * j])
            if np.linalg.norm(p) < 1052:
                w.plate(p, UP, X, (122, 14, 113), W.BLUE if (i + j) % 2 else GOLD if i in (-3, 3) else JADE)


def build(w):
    engine(w)
    platform(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "door of the engine", "handle of the door", "boiler of the engine", "chimney", "steam", "buffer", "number of the engine", "lamp of the engine", "face of a sheep", "wool", "leg of a sheep", "mayor", "hat of the mayor", "chain of the mayor", "speech", "bandsman", "tuba", "trumpet", "hat with a feather", "drum", "carriage", "frame of a window", "roof of the platform", "post of the platform", "clock of the station", "flag", "carpet", "stone of the platform")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Reels", "membrane": "Terminus", "cytoplasm": ("Shaving", "streams"), "sky": "Nighttrain"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Goose", "element": "Time", "count": 4},
    {"species": "Gallus", "element": "Charge", "count": 3},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
