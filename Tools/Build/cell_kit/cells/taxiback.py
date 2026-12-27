"""The back of a taxi, in the rain, going the long way round."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "taxiback"
SEED = 5440
NAME = "You Will Never Guess Who He Had in the Back"
DESCRIPTION = "The core is the back of his head. It is all that you ever get, that and the eyes in the mirror. He has not stopped since the station. He has had a prime minister in the back, and a lady who went into labour, and a man with a penguin. He has done his knee. He could have been a dancer. Every now and then the eyes come up into the mirror to see if you are enjoying it. It is no good looking out of the window, he waits. There is a meter, and it goes up by one every time he says do you know what I mean. The dog on the shelf has been nodding since nineteen eighty six, and that is how he thinks everybody agrees with him. They have gone over the same bridge twice. The penguin sat where you are sitting. There is a feather. He was, it turns out, a very good listener."
ORIGIN = {
    "maker": "the dog on the shelf",
    "today": "who has been nodding since nineteen eighty six",
    "needs": "the back of a big head in a flat cap with an ear on each side and a roll of neck, a long mirror over it with two eyes in it, a windscreen with two wipers and drops, a street of lit windows that runs away in front, a glass panel with a small hatch, a wheel with two hands on it, a meter with a number, a dog with a nodding head, a pine tree on a string, a badge with a number, two folding seats, a penguin with a hat on in the corner, an umbrella, a map, traffic lights, and a bridge that comes by again",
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
def head(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]); w.part = "flat cap"
    for m in range(8):
        b = 0.42 + 0.145 * m; R = 536 - 1.5 * m; n = max(5, int(2 * math.pi * R * math.cos(b) / 78))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = f(a, b); w.plate(d * R, d, W.unit(np.cross(UP, d) + 1e-6 * X), (76, 20, 2 * math.pi * R * math.cos(b) / n - 4), RUBY if (q + m) % 2 else JADE)
    for q in range(40):
        a = 2 * math.pi * q / 40; d = f(a, 0.345); w.plate(d * 540, d, np.cross(UP, d), (28, 30, 82), W.BLUE)
    w.part = "button on the cap"; w.plate(UP * 556, UP, X, (46, 26, 46), GOLD); w.part = "roll of his neck"
    for m in range(3):
        for q in range(17):
            a = -0.80 + 0.10 * q; b = -0.52 - 0.17 * m - 0.10 * math.cos(1.5 * a); d = f(a, b); w.plate(d * (506 + 10 * (m == 1)), d, W.unit(np.cross(UP, d)), (58, 36, 46), GOLD)
        w.part = "crease in his neck"
        for q in range(13):
            a = -0.62 + 0.103 * q; b = -0.605 - 0.17 * m - 0.10 * math.cos(1.5 * a); d = f(a, b)
            if m < 2:
                w.plate(d * 520, d, W.unit(np.cross(UP, d)), (12, 14, 46), RUBY)
        w.part = "roll of his neck"
    w.part = "hair at the back"; r = np.random.default_rng(86)
    for m in range(9):
        b = 0.28 - 0.083 * m
        for q in range(27):
            a = -1.15 + 0.0885 * q + 0.03 * (m % 2); d = f(a, b)
            if b > -0.36 - 0.05 * math.cos(3 * a):
                w.plate(d * 504, W.unit(d + UP * 0.12), W.unit(-UP + d * d[1] + np.cross(UP, d) * 0.16 * r.normal()), (36, 16, 50), W.BLUE if q % 5 else JADE)
    for e in (-1, 1):
        w.part = "ear"; c = np.array([536.0 * e, 0.0, 40.0]); g = W.unit(np.array([0.55 * e, 0, 1.0])); s = W.unit(np.cross(UP, g)); s = s * (1 if s[0] * e > 0 else -1)
        for q in range(15):
            t = -1.5 + 3.4 * q / 14; w.plate(c + s * (22 + 62 * math.cos(t)) + UP * 104 * math.sin(t), g, W.unit(-s * 62 * math.sin(t) + UP * 104 * math.cos(t)), (34, 36, 30), GOLD)
        for q in range(8):
            t = -1.2 + 2.5 * q / 7; w.plate(c + s * (20 + 26 * math.cos(t)) + UP * 58 * math.sin(t), g, W.unit(-s * 26 * math.sin(t) + UP * 58 * math.cos(t)), (18, 24, 24), RUBY)
        w.part = "arm of his glasses"; d = f(1.28 * e, 0.10); w.plate(d * 522, d, W.unit(np.cross(UP, d)), (16, 14, 130), RUBY)
    w.part = "rest of his head"
    for i in range(300):
        v = 1 - 2 * (i + 0.5) / 300; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if v < 0.32 and d[2] < 0.42:
            w.plate(d * 486, d, W.unit(np.cross(d, UP) + 0.01 * X), (74, 15, 76), GOLD)


def mirror(w):
    c = np.array([0, 670.0, 420.0]); f = W.unit(np.array([0, -0.30, 1.0])); u = W.unit(UP - f * f[1]); w.part = "eye in the mirror"
    for e in (-1, 1):
        p = c + X * 124 * e + f * 14; w.ring(p, f, 58, 20, 24, 17, W.BLUE); w.ring(p + f * 4, f, 33, 20, 22, 11, JADE); w.plate(p + f * 6, f, u, (32, 18, 32), RUBY); w.plate(p + f * 10 + u * 74, f, W.unit(X - u * 0.18 * e), (24, 16, 130), RUBY)
    w.part = "mirror"
    for e in (-1, 1):
        for q in range(5):
            w.plate(c + X * (-208 + 104 * q) + u * 112 * e, f, X, (22, 30, 101), GOLD)
        w.plate(c + X * 268 * e, f, u, (22, 30, 236), GOLD)
    w.rod([c + u * 124, c + u * 230 - f * 40], 26, 26, 50, W.BLUE, normal=X); w.part = "pine tree on a string"; p = c - u * 124 + X * 180 + f * 30; w.rod([p, p - UP * 60], 5, 5, 30, W.BLUE, normal=Z)
    for m in range(4):
        w.plate(p - UP * (84 + 27 * m), Z, X, (25, 9, 34 + 26 * m), JADE)
    w.plate(p - UP * 186, Z, UP, (16, 9, 26), RUBY)


def cab(w):
    w.part = "pillar of the cab"
    for e in (-1, 1):
        w.rod([np.array([800.0 * e, -480.0, 430.0]), np.array([840.0 * e, 60.0, 440.0]), np.array([730.0 * e, 560.0, 400.0]), np.array([460.0 * e, 790.0, 360.0])], 70, 54, 96, RUBY, normal=Z); w.part = "roof of the cab"
        for q in range(4):
            for k in range(5):
                a = 0.12 + 0.20 * q; o = np.array([math.sin(a) * e, math.cos(a), 0]); p = o * 880 + Z * (620.0 - 110 * k)
                if np.linalg.norm(p) < 1105:
                    w.plate(p, o, Z, (172, 24, 106), W.BLUE if (q + k) % 4 else JADE)
        w.part = "door of the cab"
        for y in range(3):
            for k in range(4):
                p = np.array([(880.0 - 12 * y) * e, -560.0 + 130 * y, 610.0 - 120 * k])
                if np.linalg.norm(p) < 1108:
                    w.plate(p, X * e, Z, (126, 24, 116), JADE if (y + k) % 3 else W.BLUE)
        w.part = "handle of the door"; w.rod([np.array([838.0 * e, -240.0, 580.0]), np.array([800.0 * e, -240.0, 540.0]), np.array([800.0 * e, -240.0, 420.0]), np.array([838.0 * e, -240.0, 380.0])], 20, 20, 44, GOLD, normal=UP); w.part = "pillar of the cab"
    w.part = "wiper"
    for e in (-1, 1):
        a = np.array([-300.0 * e + 330, 470.0, -390.0]); a = np.array([640.0 * e, -120.0, -250.0]); g = W.unit(np.array([-0.18, 1.0, 0])); w.rod([a, a + g * 620], 18, 18, 62, RUBY, normal=Z)
    w.part = "drop on the glass"; r = np.random.default_rng(4)
    for q in range(60):
        e = 1 if q % 2 else -1; p = np.array([r.uniform(560, 900) * e, r.uniform(-300, 560), r.uniform(-240, -120)])
        if np.linalg.norm(p) < 1080:
            w.plate(p, Z, UP, (13, 12, r.uniform(18, 40)), JADE)
    w.part = "wheel"; c = np.array([0, -560.0, -330.0]); f = W.unit(np.array([0, 0.5, 1.0])); w.ring(c, f, 380, 40, 36, 36, W.BLUE); w.part = "his hand on the wheel"
    for e in (-1, 1):
        a = np.array([350.0 * e, -470.0, -300.0]); a = np.array([640.0 * e, -380.0, -60.0]); w.rod([np.array([560.0 * e, -560.0, 230.0]), a], 96, 80, 50, RUBY, normal=UP); orb(w, a + np.array([-10.0 * e, 40, -60]), 56, 26, GOLD, 16)


def street(w):
    w.part = "house with a light on"; r = np.random.default_rng(24)
    for e in (-1, 1):
        for k in range(5):
            x = (980.0 - 40 * k) * e; z = 130.0 - 175 * k; h = 3 + (k * 7 + (e > 0)) % 3
            for y in range(h):
                for q in range(2):
                    p = np.array([x, -330.0 + 128 * y, z + 80 * (q - 0.5)])
                    if np.linalg.norm(p) < 1100:
                        w.plate(p, W.unit(X * e - Z * 0.5), UP, (76, 26, 122), RUBY if (k + e) % 2 else W.BLUE); w.plate(p - X * e * 19 + Z * 9, W.unit(X * e - Z * 0.5), UP, (30, 12, 52), GOLD if r.random() < 0.7 else JADE)
    w.part = "traffic light"; c = np.array([-700.0, 430.0, -420.0]); w.rod([c - UP * 380, c - UP * 90], 18, 18, 70, W.BLUE, normal=Z)
    for m, T in enumerate((JADE, GOLD, RUBY)):
        w.ring(c + UP * (62 * m - 50), Z, 28, 24, 22, 11, T)
    w.part = "bridge that comes by again"; P = [np.array([-640.0 + 128 * q, 640 + 200 * math.sin(math.pi * q / 10), -480.0]) for q in range(11)]; w.rod(P, 34, 30, 70, JADE, normal=Z)
    for p in P[1:-1]:
        w.plate(np.array([p[0], (p[1] + 640) / 2 - 10, -480.0]), Z, UP, (13, 13, max(20, p[1] - 680)), GOLD)
    w.rod([np.array([-640.0, 625.0, -480.0]), np.array([640.0, 625.0, -480.0])], 24, 40, 90, W.BLUE, normal=Z)


def back(w):
    w.part = "meter"; c = np.array([-620.0, -260.0, 610.0]); f = W.unit(np.array([0.4, 0.2, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.plate(c - f * 20, f, s, (150, 36, 230), W.BLUE); write_(w, "86.40", c + f * 9, f, u, 7.2, 8, RUBY); w.plate(c + u * 96, f, s, (34, 30, 130), GOLD); w.part = "dog on the shelf"; c = np.array([170.0, -440.0, 730.0]); orb(w, c, np.array([72, 50, 46]), 34, GOLD, 14)
    for x in (-46, -16, 22, 50):
        w.plate(c + np.array([x, -56.0, 20.0 * (-1) ** (x // 7)]), Z, UP, (20, 20, 40), GOLD)
    h = c + np.array([-84.0, 66, 30]); w.ring(c + np.array([-60.0, 36, 16]), W.unit(X - UP), 22, 18, 12, 10, W.BLUE); orb(w, h, np.array([42, 36, 38]), 24, GOLD, 12); w.plate(h + np.array([-24.0, -10, 42]), W.unit(Z - X * 0.5), X, (26, 26, 36), W.BLUE); w.plate(h + np.array([-34.0, -2, 60]), Z, X, (14, 12, 18), RUBY)
    for e in (-1, 1):
        w.plate(h + np.array([6.0 + 32 * e, -4, 22 - 12 * e]), W.unit(X * e + Z * 0.5), UP, (24, 9, 60), RUBY); w.plate(h + np.array([-8.0 + 16 * e, 12, 38]), Z, UP, (10, 9, 12), RUBY)
    w.part = "nod"
    for e in (-1, 1):
        for q in range(4):
            t = 0.5 - 0.28 * q; w.plate(h + np.array([-(78.0 + 12 * (e > 0)) * math.cos(t), 78 * math.sin(t) + 16, 30.0]), Z, np.array([math.sin(t), math.cos(t), 0]), (6, 6, 17), JADE)
    w.part = "penguin who was a good listener"; c = np.array([-300.0, -390.0, 690.0]); f = W.unit(np.array([0.2, 0.1, 1.0])); s = W.unit(np.cross(UP, f)); orb(w, c, np.array([62, 92, 56]), 44, RUBY, 15); orb(w, c + UP * 116, 44, 26, RUBY, 12)
    for y in range(4):
        w.plate(c + f * 62 + UP * (54 - 36 * y), f, s, (34, 9, (46, 62, 66, 54)[y]), W.BLUE)
    w.plate(c + UP * 108 + f * 62, f, f, (16, 15, 40), GOLD)
    for e in (-1, 1):
        w.plate(c + UP * 128 + f * 44 + s * 17 * e, f, UP, (13, 9, 13), W.BLUE); w.plate(c + s * 70 * e - UP * 4, W.unit(s * e + f * 0.3), W.unit(-UP + s * 0.3 * e), (40, 12, 110), RUBY); w.plate(c + s * 28 * e - UP * 98 + f * 28, UP, f, (36, 12, 50), GOLD)
    w.ring(c + UP * 158, UP, 52, 9, 24, 14, JADE)
    for m in range(2):
        w.ring(c + UP * (174 + 26 * m), UP, 30, 25, 12, 10, JADE)
    w.part = "umbrella that is still wet"; a = np.array([560.0, -590.0, 610.0]); b = np.array([660.0, -150.0, 560.0]); w.rod([a, b], 44, 44, 50, lambda k, n: RUBY if k % 2 else GOLD, normal=Z, taper=lambda t: 0.4 + 0.7 * t); w.rod([b, b + UP * 50, b + UP * 74 + X * 26, b + UP * 50 + X * 50], 14, 14, 26, W.BLUE, normal=Z)
    w.part = "folding seat"
    for e in (-1, 1):
        c = np.array([470.0 * e, -430.0, 420.0]); w.plate(c, W.unit(UP + Z * 0.2), X, (130, 34, 190), JADE if e > 0 else GOLD); w.plate(c + np.array([0, 100.0, -70]), Z, X, (140, 30, 190), JADE if e > 0 else GOLD)
    w.part = "badge with a number"; c = np.array([440.0, 440.0, 600.0]); f = W.unit(np.array([-0.3, -0.2, 1.0])); w.ring(c, f, 74, 16, 22, 18, GOLD); w.plate(c - f * 8, f, UP, (96, 9, 96), RUBY); write_(w, "1986", c + f * 9, f, UP, 4.6, 7, W.BLUE)


def build(w):
    head(w)
    mirror(w)
    back(w)
    cab(w)
    street(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "flat cap", "button on the cap", "roll of his neck", "crease in his neck", "hair at the back", "ear", "arm of his glasses", "rest of his head", "eye in the mirror", "mirror", "pine tree on a string", "pillar of the cab", "roof of the cab", "door of the cab", "handle of the door", "wiper", "drop on the glass", "wheel", "his hand on the wheel", "house with a light on", "traffic light", "bridge that comes by again", "meter", "dog on the shelf", "nod", "penguin who was a good listener", "umbrella that is still wet", "folding seat", "badge with a number")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Traffic", "membrane": "CityLights", "cytoplasm": ("Rain", "streams"), "sky": "Stormfront"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
