"""The inside of a crate of bananas, behind a shop in Leeds, on a wet Monday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "bananacrate"
SEED = 5425
NAME = "He Only Got In for a Nap"
DESCRIPTION = "It was a nice cool leaf, and there was nobody about. He shut his eyes in Costa Rica. The core is him. He has got enormous red ones, and he has opened them now, and they have gone as wide as they go. It is not the right rain. It is not the right anything. There was a ship, and he was asleep for that, and there was a lorry, and a man who whistled. There are two hundred bananas in here and he does not even like them. Now somebody has got an iron bar in at the corner and the lid is going up, and there is a face there with a pencil behind its ear. That is Mr Ackroyd. He has been opening crates for thirty eight years. He has had a spider once and he has had a sandal. He is going to take his cap off, and go in very quietly and ring up the zoo, and then he is going to put the kettle on and stand it near to the crate. He thinks that he might like the steam."
ORIGIN = {
    "maker": "Mr Ackroyd",
    "today": "with a pencil behind his ear",
    "needs": "a wooden crate from inside with light between its boards, nails and corners, hands of bananas hanging and lying, a tree frog with enormous red eyes and orange feet that are all round at the ends, stripes on his side, a great leaf rolled at the edge, an iron bar in at the corner, a lid going up, a face in a cap, torn paper, writing on the wood that is back to front, a blue sticker, straw, a sandal, a snail who is new to this too, a small spider, and rain",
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
def frog(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)])
    w.part = "red eye of the frog"
    for e in (-1, 1):
        c = np.array([265.0 * e, 340.0, 400.0]); n = W.unit(np.array([0.30 * e, 0.12, 1.0])); s = W.unit(np.cross(UP, n)); u = np.cross(n, s); w.ring(c + n * 70, n, 146, 46, 40, 30, JADE); w.ring(c + n * 96, n, 100, 38, 44, 22, RUBY); w.ring(c + n * 106, n, 58, 36, 34, 15, RUBY)
        for y in range(-2, 3):
            w.plate(c + n * 118 + u * 30 * y, n, u, (40 - 6 * abs(y), 34, 28), W.BLUE)
        w.plate(c + n * 146 + s * 44 + u * 52, n, u, (24, 10, 24), W.BLUE)
    w.part = "mouth of the frog"
    for q in range(17):
        a = -1.0 + 0.125 * q; d = f(a, -0.20 - 0.10 * math.cos(1.5 * a)); d2 = f(a + 0.02, -0.20 - 0.10 * math.cos(1.5 * (a + 0.02))); w.plate(d * 512, d, W.unit(d2 - d), (22, 30, 58), RUBY)
    w.part = "nose of the frog"
    for e in (-1, 1):
        d = f(0.10 * e, 0.05); w.plate(d * 512, d, W.unit(UP + X * 0.4 * e), (20, 22, 32), RUBY)
    w.part = "tree frog"; N = 600
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); side = abs(d[0]) > 0.66 and -0.45 < d[1] < 0.25; T = W.BLUE if d[1] < -0.32 else (GOLD if math.sin(16 * d[2] + 3 * d[1]) > 0 else W.BLUE) if side else JADE
        w.plate(d * 490, d, W.unit(np.cross(d, UP) + 0.01 * X), (56, 17, 56), T)
    w.part = "foot of the frog"
    for e in (-1, 1):
        a = np.array([300.0 * e, -300.0, 440.0]); b = np.array([400.0 * e, -480.0, 560.0]); w.rod([a, np.array([440.0 * e, -300.0, 560.0]), b], 58, 52, 48, JADE, normal=Z)
        for q in range(4):
            t = -0.75 + 0.5 * q; g = W.unit(np.array([math.sin(t) + 0.12 * e, -0.55, 0.75 * math.cos(t)])); p = b + g * 130; w.rod([b, p], 25, 23, 40, GOLD, normal=UP); w.ring(p + g * 30, W.unit(UP + Z * 0.8), 22, 22, 26, 10, GOLD); w.plate(p + g * 30, W.unit(UP + Z * 0.8), g, (24, 20, 24), GOLD)


def banana(w, c, g, bend, L=300.0, k=1.0):
    """One banana: five square lengths that bend, with a dark end and a stalk."""
    g = W.unit(g); bend = W.unit(bend - g * (bend @ g)); s = np.cross(g, bend); P = [c + g * L * t + bend * (-150 * k * (t - 0.5) ** 2 * 4 * 0.45) for t in np.linspace(0, 1, 7)]
    for i in range(6):
        h = P[i + 1] - P[i]; R = (26, 40, 46, 46, 40, 25)[i] * k; w.plate((P[i] + P[i + 1]) / 2, W.unit(np.cross(s, h)), W.unit(h), (R * 1.5, R * 1.5, np.linalg.norm(h) - 1), GOLD if i else RUBY)
    w.plate(P[-1] + W.unit(P[-1] - P[-2]) * 20 * k, s, W.unit(P[-1] - P[-2]), (15 * k, 15 * k, 40 * k), JADE)


def bananas(w):
    w.part = "banana"
    for (x, y, z, up, n) in ((-650.0, 260.0, 470.0, 1, 5), (680.0, 210.0, 430.0, 1, 5), (-720.0, 160.0, 60.0, 1, 5), (740.0, 170.0, 20.0, 1, 5), (-600.0, -590.0, 610.0, 0, 5), (610.0, -590.0, 560.0, 0, 5), (0.0, -600.0, 760.0, 0, 6), (-300.0, 640.0, 130.0, 1, 4), (300.0, 640.0, 130.0, 1, 4)):
        for q in range(n):
            t = (q - (n - 1) / 2)
            if up:
                g = W.unit(np.array([0.24 * t, -1.0, 0.06 * abs(t)])); c = np.array([x + 62 * t, y + 40, z]) - g * 0; banana(w, c + g * (300 if abs(x) > 400 else 200), -g, Z, 300 if abs(x) > 400 else 200, 0.95 if abs(x) > 400 else 0.75)
            else:
                g = W.unit(np.array([0.12 * t, 0.12, -1.0])); banana(w, np.array([x + 66 * t, y, z + 40]), g, UP, 260, 0.95)


def crate(w):
    w.part = "board of the crate"
    for e in (-1, 1):
        for y in range(-4, 5):
            for z in range(4):
                p = np.array([905.0 * e, 150.0 * y, 560.0 - 270 * z])
                if np.linalg.norm(p) < 1115:
                    w.plate(p, X * e, Z, (118, 28, 264), RUBY if y % 2 else W.BLUE)
    for x in range(-5, 6):
        for z in range(4):
            p = np.array([150.0 * x, -745.0, 640.0 - 270 * z])
            if np.linalg.norm(p) < 1115:
                w.plate(p, UP, Z, (118, 28, 264), RUBY if x % 2 else W.BLUE)
    for y in range(-4, 5):
        for x in range(-2, 3):
            p = np.array([340.0 * x, 150.0 * y, -640.0])
            if np.linalg.norm(p) < 1115:
                w.plate(p, Z, X, (118, 28, 332), W.BLUE if y % 2 else RUBY)
    w.part = "lid going up"
    for x in range(-5, 6):
        for z in range(4):
            t = 0.16; p = np.array([150.0 * x, 770.0 + 0.0 * z, 480.0 - 250 * z]) + UP * (x + 5) * 11
            if np.linalg.norm(p) < 1130:
                w.plate(p, W.unit(UP - X * 0.07), Z, (118, 26, 244), RUBY if x % 2 else W.BLUE)
    w.part = "corner of the crate"
    for e in (-1, 1):
        for z in (520.0, -430.0):
            for y in range(-3, 4):
                p = np.array([850.0 * e, 172.0 * y, z])
                if np.linalg.norm(p) < 1120:
                    w.plate(p, X * e, UP, (110, 74, 166), JADE)
    w.part = "nail"
    for e in (-1, 1):
        for y in range(-3, 4):
            for z in (520.0,):
                w.plate(np.array([800.0 * e, 150.0 * y, z]), X, W.unit(UP + Z), (22, 18, 22), GOLD)
    w.part = "writing on the wood"; write_(w, "LEEDS", np.array([0, 420.0, -590.0]), -Z, UP, 34, 14, GOLD)


def shop(w):
    w.part = "iron bar in at the corner"; w.rod([np.array([770.0, 770.0, 330.0]), np.array([600.0, 610.0, 480.0]), np.array([440.0, 520.0, 600.0]), np.array([390.0, 440.0, 640.0])], 46, 40, 62, JADE, normal=Z); w.part = "face in a cap"; k = np.array([-430.0, 620.0, 540.0]); f = W.unit(np.array([0.30, -0.35, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.ring(k + s * 46 * e + u * 14 + f * 116, f, 30, 18, 19, 13, W.BLUE); w.plate(k + s * 46 * e + u * 14 + f * 122, f, u, (25, 17, 25), JADE); w.plate(k + s * 47 * e + u * 66 + f * 112, f, W.unit(s - u * 0.3 * e), (18, 17, 56), RUBY)
    w.plate(k - u * 20 + f * 126, f, u, (26, 30, 36), GOLD); w.plate(k - u * 62 + f * 110, f, s, (24, 22, 92), RUBY); orb(w, k, np.array([112, 124, 108]), 76, GOLD, 13); w.part = "cap and a pencil"
    for m in range(3):
        w.ring(k + u * (84 + 22 * m), u, 122 - 22 * m, 24, 30, 17, JADE)
    w.plate(k + u * 78 + f * 136, W.unit(u + f * 0.3), s, (56, 12, 150), JADE); w.rod([k + s * 118 - f * 40 + u * 20, k + s * 124 + f * 110 + u * 44], 13, 13, 50, RUBY, normal=u); w.part = "leaf rolled at the edge"
    for m in range(8):
        for x in range(-2, 3):
            ww = 62 * math.sin(math.pi * (m + 0.8) / 8.8); p = np.array([-250.0 + 84 * m, -520.0 - 16 * abs(x) + 14 * math.sin(m), 640.0 + 1.1 * ww * x - 9 * m]) + np.array([0, -60.0, 90])
            if np.linalg.norm(p) < 1080:
                w.plate(p, W.unit(UP + Z * (0.35 - 0.22 * x)), W.unit(X + Z * 0.02), (max(16, ww * 1.05), 10, 80), JADE)
    r = np.random.default_rng(38); w.part = "torn paper"
    for q in range(34):
        e = 1 if q % 2 else -1; p = np.array([r.uniform(330, 820) * e, -690 + r.uniform(0, 60), r.uniform(200, 760)])
        if np.linalg.norm(p) < 1100:
            w.plate(p, W.unit(r.normal(size=3) + UP), W.unit(r.normal(size=3)), (24, 7, 100), W.BLUE)
    w.part = "blue sticker"; c = np.array([-655.0, 60.0, 540.0]); f = W.unit(Z + X * 0.1); w.ring(c, f, 34, 10, 16, 14, W.BLUE); w.plate(c + f * 2, f, X, (40, 10, 40), RUBY); w.part = "sandal"; c = np.array([330.0, -560.0, 780.0]); w.plate(c, W.unit(UP + Z * 0.3), X, (84, 18, 190), RUBY)
    for x in (-1, 0, 1):
        w.rod([c + np.array([46.0 * x, 6, 44]), c + np.array([46.0 * x, 54, 6]), c + np.array([46.0 * x, 16, -40])], 22, 10, 34, W.BLUE, normal=X)
    w.part = "small spider"; c = np.array([170.0, 610.0, 660.0]); w.rod([c, c + UP * 130], 5, 5, 40, W.BLUE, normal=Z); orb(w, c, 24, 14, RUBY, 9)
    for e in (-1, 1):
        for m in range(4):
            w.rod([c, c + np.array([40.0 * e, 26 - 18 * m, 6]), c + np.array([62.0 * e, -10 - 22 * m, 8])], 6, 6, 26, RUBY, normal=Z)
    w.part = "rain"
    for q in range(40):
        p = np.array([r.uniform(-700, 700), r.uniform(800, 960), r.uniform(-300, 420)])
        if np.linalg.norm(p) < 1110:
            w.plate(p, Z, W.unit(UP + X * 0.1), (6, 6, 56), W.BLUE)


def build(w):
    frog(w)
    shop(w)
    bananas(w)
    crate(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "red eye of the frog", "mouth of the frog", "nose of the frog", "tree frog", "foot of the frog", "banana", "board of the crate", "lid going up", "corner of the crate", "nail", "writing on the wood", "iron bar in at the corner", "face in a cap", "cap and a pencil", "leaf rolled at the edge", "torn paper", "blue sticker", "sandal", "small spider", "rain")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Bamboo", "cytoplasm": ("Knuckles", "streams"), "sky": "Nextcounty"}
FLORA = [
    {"species": "Banana", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Pineapple", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "TreeFrog", "element": "Mass", "count": 4},
    {"species": "Scarab", "element": "Time", "count": 2},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
