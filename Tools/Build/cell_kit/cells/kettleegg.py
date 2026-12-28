"""The inside of a kettle, in a bed sitting room, at twenty five to eight."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "kettleegg"
SEED = 5428
NAME = "You Can Do an Egg in There as Well"
DESCRIPTION = "It saves a pan. He worked it out in his second week. You put your egg in, you put your water in, you press it down, and when it goes off by itself you have got a boiled egg and a cup of tea, and you have only got one thing to wash up, and you do not wash it up. The core is the egg. It has cracked a little. It does that if you are in a hurry, and there is a bit of white coming out, that is going up like a scarf. The bubbles come off the ring at the bottom, small at first, and they join up. All the walls have gone white and rough with the chalk that is in the water. It is like a cave in here. There are people who go on holiday to see that. It is singing. It always sings the same one, but it goes flat in the middle. He has forgotten to put a tea bag in the cup. He has not found that out yet. He is looking for a sock."
ORIGIN = {
    "maker": "him",
    "today": "hopping",
    "needs": "a kettle from inside with rough white chalk all over it, a ring at the bottom that glows and goes round and round, a big egg with a crack and a bit of white coming out of it, bubbles that start small and get big, a spout with a net in it, a lid with drips on it, a window up the side with lines and numbers, steam, a spoon somebody lost, a flake that has come off, a cup upside down on the other side of the spout, a wire, stalks of chalk, and an eye that has come to look",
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
def egg(w):
    A = W.unit(np.array([0.35, 1.0, 0.18])); s = W.unit(np.cross(A, Z)); u = np.cross(s, A); w.part = "crack in the egg"
    f = lambda a, t, R: (A * math.sin(t) * (1.10 if t > 0 else 1.0) + (s * math.cos(a) + u * math.sin(a)) * math.cos(t)) * R
    P = [f(-1.9 + 0.15 * q, 0.30 + 0.12 * (-1) ** q + 0.02 * q, 500.0) for q in range(12)]
    for q in range(11):
        c = (P[q] + P[q + 1]) / 2; w.plate(c * 1.012, W.unit(c), W.unit(P[q + 1] - P[q]), (24, 32, np.linalg.norm(P[q + 1] - P[q])), RUBY)
    w.part = "white that got out"
    for h in range(4):
        a0 = P[3 + 2 * h] * 1.05; w.rod([a0, a0 + np.array([60.0 * (h - 1.5), 60, 50]), a0 + np.array([40.0 * (h - 1.5) + 40, 170, 60]), a0 + np.array([110.0 * (h - 1.5), 270, 30])], 58, 18, 46, W.BLUE, normal=Z, taper=lambda t: 1 - 0.55 * t)
    w.part = "egg"
    for m in range(17):
        t = -math.pi / 2 + math.pi * (m + 0.5) / 17; K = max(5, int(2 * math.pi * 490 * math.cos(t) / 84))
        for q in range(K):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / K; p = f(a, t, 488.0); d = W.unit(A * math.sin(t) + (s * math.cos(a) + u * math.sin(a)) * math.cos(t)); w.plate(p, d, W.unit(np.cross(A, d)), (87, 16, 2 * math.pi * 490 * math.cos(t) / K - 3), GOLD if (q * 7 + m * 5) % 11 else W.BLUE)


def ring_(w):
    """The part that glows: one bar that goes round and round at the bottom."""
    w.part = "ring that glows"; n = 116
    P = []
    for q in range(n + 1):
        t = q / n; a = 2 * math.pi * 3.25 * t + 0.4; R = 250 + 520 * t; P.append(np.array([R * math.cos(a), -690 + 0.10 * abs(R * math.sin(a)) * (-1 if math.sin(a) > 0 else 1.2), 330 + 0.66 * R * math.sin(a)]))
    for i in range(n):
        c = (P[i] + P[i + 1]) / 2; g = P[i + 1] - P[i]
        if np.linalg.norm(c) < 1105:
            w.plate(c, W.unit(UP + Z * 0.25), g, (58, 50, np.linalg.norm(g) - 2), GOLD if (i // 3) % 5 else RUBY)
    w.part = "bubble that starts small"; r = np.random.default_rng(7)
    for q in range(46):
        i = int(r.integers(8, n - 4)); R = r.uniform(9, 17); c = P[i] + UP * r.uniform(46, 110)
        if np.linalg.norm(c) < 1100:
            w.ring(c, W.unit(Z + UP * 0.4), R, 8, 8, 7, W.BLUE)
    w.part = "bubble that got big"
    for q in range(30):
        e = 1 if q % 2 else -1; y = -480 + 1080 * q / 29; R = 20 + 48 * (q / 29) + 8 * math.sin(3 * q); c = np.array([(560 + 110 * math.sin(2.4 * q)) * e, y, 420 + 130 * math.sin(1.7 * q) - 0.0003 * y * y])
        if 560 < np.linalg.norm(c) < 1040:
            w.ring(c, W.unit(Z - X * 0.3 * e), R, 14, 12, max(8, int(R / 4)), W.BLUE); w.plate(c + np.array([-R * 0.35, R * 0.4, 10]), Z, W.unit(X + UP), (R * 0.2, 7, R * 0.45), JADE)


def kettle(w):
    w.part = "chalk on the wall"; r = np.random.default_rng(100)
    for k in range(10):
        z = 640.0 - 118 * k; n = 30
        for q in range(n):
            b = -1.05 + (math.pi + 2.10) * (q + 0.5 * (k % 2)) / n; o = np.array([math.cos(b), math.sin(b), 0]); p = o * (895 - r.uniform(0, 34)) + Z * z
            if np.linalg.norm(p) > 1115 or (b < 0.42 and b > -0.12 and 120 < z < 560) or (abs(b - 2.95) < 0.13 and z > 150):
                continue
            w.plate(p, W.unit(o + 0.16 * r.normal(size=3)), W.unit(Z + 0.25 * r.normal(size=3)), (r.uniform(110, 152), r.uniform(26, 60), 114), JADE if r.random() < 0.52 else W.BLUE if r.random() < 0.7 else RUBY)
    w.part = "stalk of chalk"
    for q in range(26):
        b = 0.35 + 2.45 * r.random(); z = r.uniform(-200, 620); o = np.array([math.cos(b), math.sin(b), 0]); p = o * 840 + Z * z
        if np.linalg.norm(p) < 1060:
            w.rod([p, p - UP * r.uniform(70, 170)], 32, 30, 34, JADE, normal=Z, taper=lambda t: 1 - 0.75 * t)
    w.part = "spout with a net"; g = W.unit(np.array([1.0, 0.18, 0.1]))
    for m in range(4):
        w.ring(np.array([815.0 + 56 * m, 130.0 + 16 * m, 340.0]), g, 190 - 22 * m, 52, 26, 22, GOLD if m % 2 == 0 else RUBY)
    for x in range(-2, 3):
        w.plate(np.array([800.0, 128.0 + 64 * x, 340.0]), g, Z, (9, 9, 330 - 32 * x * x), W.BLUE); w.plate(np.array([788.0, 128.0, 340.0 + 64 * x]), g, UP, (9, 9, 330 - 32 * x * x), W.BLUE)
    w.part = "window with lines"
    for m in range(5):
        w.plate(np.array([-842.0, -190.0 + 122 * m, 420.0]), X, UP, (190, 12, 116), W.BLUE if m > 2 else RUBY); w.plate(np.array([-822.0, -190.0 + 122 * m, 450.0]), X, Z, (11, 9, 96 if m % 2 else 60), GOLD)
    w.part = "drip on the lid"
    for q in range(18):
        w.plate(np.array([-520 + 61.0 * q, 690.0 - 0.0005 * (-520 + 61.0 * q) ** 2, 560.0 + 50 * math.sin(2 * q)]), Z, UP, (20, 20, 46), W.BLUE)
    w.part = "steam"
    for q, x in enumerate((-400.0, -200.0, 210.0, 420.0)):
        w.rod([np.array([x + 40 * math.sin(4.4 * t + q), 560 + 170 * t, 600.0 - 120 * t]) for t in np.linspace(0, 1, 8)], 13, 10, 34, W.BLUE, normal=Z)
    w.part = "spoon that got lost"; a = np.array([-620.0, -500.0, 700.0]); b = np.array([-300.0, -590.0, 830.0]); w.rod([a, b], 26, 13, 60, RUBY, normal=UP); w.ring(a + (a - b) * 0.16, W.unit(UP + Z * 0.7), 52, 13, 34, 13, RUBY); w.ring(a + (a - b) * 0.16, W.unit(UP + Z * 0.7), 20, 11, 30, 8, RUBY); w.part = "flake that has come off"
    for q in range(20):
        w.plate(np.array([r.uniform(-600, 600), r.uniform(-560, 420), r.uniform(560, 760)]), W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (30, 8, 42), JADE)
    w.part = "eye that has come to look"; c = np.array([0, 690.0, 700.0]); c = np.array([330.0, 610.0, 620.0]); f = W.unit(np.array([-0.2, -0.4, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.ring(c, f, 98, 26, 36, 22, GOLD); w.ring(c + f * 6, f, 62, 26, 26, 16, W.BLUE); w.ring(c + f * 10, f, 36, 26, 24, 11, JADE); w.plate(c + f * 12, f, u, (38, 22, 38), RUBY); w.plate(c + f * 26 + s * 14 + u * 14, f, u, (13, 8, 13), W.BLUE)


def build(w):
    egg(w)
    ring_(w)
    kettle(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "crack in the egg", "white that got out", "egg", "ring that glows", "bubble that starts small", "bubble that got big", "chalk on the wall", "stalk of chalk", "spout with a net", "window with lines", "drip on the lid", "steam", "spoon that got lost", "flake that has come off", "eye that has come to look")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Clutch", "membrane": "Twentymattresses", "cytoplasm": ("Brewup", "streams"), "sky": "Notontheboilnow"}
FLORA = [
    {"species": "Coccolith", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.52},
    {"species": "Halimeda", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Radiolarian", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Earwig", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
