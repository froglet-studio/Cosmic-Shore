"""The inside of a parachute, at four thousand feet, over Lincolnshire."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "gooseinthelines"
SEED = 5453
NAME = "She Was There First"
DESCRIPTION = "He jumped at half past ten. It opened. He looked up, to see that it had opened, the way that they tell you to, and there was a goose in it. The core is the goose. She had been going to Norfolk, in a V, at the back, minding her own business, and then there was a parachute all round her. She has got a line under each wing. She is looking down the lines to see who is on the other end. It is Kenneth. He has said good morning. She has hissed at him. The others have gone round once to have a look, and they have gone on, and one of them was laughing. It turns out that she can steer it. He has pulled the left one, and she has pulled the right one, and they are going to Norfolk."
ORIGIN = {
    "maker": "Kenneth",
    "today": "who has said good morning",
    "needs": "a goose's face looking down at you with a wide beak and two round eyes, a long pair of wings held out with every feather, a parachute from underneath with panels in turn that close to a hole at the top, a seam between every two, a hem, lines coming down from the hem all round and gathering, two handles, a pair of boots with your own knees, a strap and a buckle, a ripcord with a ring, the others going by in a V, an aeroplane with a door open, two clouds, a small round field with a cross on it, a hat, and a sandwich",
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
def goose(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)])
    w.part = "eye of the goose"
    for e in (-1, 1):
        d = f(0.56 * e, 0.30); w.ring(d * 545, d, 24, 14, 46, 10, W.BLUE); w.ring(d * 535, d, 62, 26, 32, 20, RUBY); w.ring(d * 524, d, 96, 20, 22, 26, GOLD)
    w.part = "beak"; g = W.unit(np.array([0, -0.24, 1.0])); u = np.cross(g, X); u = u if u[1] > 0 else -u
    for e, h in ((1, 1.0), (-1, 0.8)):
        for m in range(7):
            W0 = (188, 178, 160, 142, 128, 112, 74)[m] * (1 if e > 0 else 0.86); c = g * (470 + 40 * m) + u * (-10 + e * (34 + (0 if e > 0 else 26)) * (1 - 0.05 * m))
            for q in (-1, 0, 1):
                w.plate(c + X * q * W0 * 0.62 - u * e * abs(q) * 16, W.unit(u * e + X * 0.45 * q + g * 0.12), g, (W0 * 0.60, 26, 36), GOLD)
    w.part = "nostril"
    for e in (-1, 1):
        w.plate(g * 610 + X * 46 * e + u * 62, u, g, (13, 12, 46), RUBY)
    w.part = "cheek feather"
    for e in (-1, 1):
        for m in range(5):
            for q in range(5):
                d = f(e * (0.86 + 0.14 * q), 0.10 - 0.15 * m); w.plate(d * 512, W.unit(d + UP * 0.2), W.unit(-UP - Z * 0.5 - d * np.dot(-UP - Z * 0.5, d)), (54, 14, 74), W.BLUE)
    w.part = "head of the goose"
    for i in range(480):
        v = 1 - 2 * (i + 0.5) / 480; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(d * 484, d, W.unit(np.cross(d, X) + 0.01 * UP), (52, 16, 66), JADE)


def wings(w):
    for e in (-1, 1):
        A = [np.array([430.0 * e, 60.0, -120.0]), np.array([640.0 * e, 250.0, 10.0]), np.array([850.0 * e, 200.0, 130.0]), np.array([1010.0 * e, 60.0, 200.0])]; w.part = "arm of the wing"; w.rod(A, 62, 40, 46, W.BLUE, normal=Z, taper=lambda t: 1 - 0.5 * t); P = W.resample(np.array(A), 47.0); n = len(P); w.part = "flight feather"
        for i, p in enumerate(P):
            t = i / (n - 1.0); g = W.unit(np.array([e * (0.05 + 0.95 * t ** 1.6), -1.0 + 0.55 * t, 0.10])); L = 230 + 60 * t
            for m in range(3):
                c = p + g * (56 + L * (m + 0.5) / 3) - Z * 10 * (i % 2)
                if np.linalg.norm(c) < 1090:
                    w.plate(c, W.unit(Z + X * 0.2 * e), g, (42 - 7 * (m == 2), 11, L / 3 - 4), W.BLUE if m else JADE)
            w.part = "short feather"; c = p + g * 40 + Z * 26; w.plate(c, W.unit(Z + UP * 0.2), g, (40, 10, 70), GOLD if i % 2 else JADE); w.part = "flight feather"


def silk(w):
    """Sixteen gores, seen from inside: a dome with its hole a long way up behind her."""
    n = 16; K = 9
    def P(k, a):
        t = k / K; b = 0.18 + 1.30 * t; R = 890 * math.sin(b) ** 0.9; z = 170.0 - 1020 * math.cos(b) ** 1.1; return np.array([math.cos(a) * R, math.sin(a) * R, z])
    for k in range(1, K + 1):
        for q in range(n):
            a0 = 2 * math.pi * q / n; T = (RUBY, W.BLUE, GOLD, W.BLUE)[q % 4]; p = P(k - 0.5, a0 + math.pi / n); L = np.linalg.norm(P(k, a0) - P(k - 1, a0)); W0 = 2 * math.pi * math.hypot(p[0], p[1]) / n; g = W.unit(P(k, a0 + math.pi / n) - P(k - 1, a0 + math.pi / n)); t = np.array([-math.sin(a0 + math.pi / n), math.cos(a0 + math.pi / n), 0]); N = np.cross(g, t); p = p + N * (18 if np.dot(N, p) > 0 else -18)
            if np.linalg.norm(p) < 1085:
                w.part = "panel of the parachute"; w.plate(p, N, g, (W0 - 34, 12, L - 8), T)
            s = P(k - 0.5, a0); g = W.unit(P(k, a0) - P(k - 1, a0)); w.part = "seam"
            if np.linalg.norm(s) < 1095:
                w.plate(s, W.unit(s), g, (18, 18, L - 6), JADE)
    w.part = "hem"; m = 48
    for q in range(m):
        a = 2 * math.pi * (q + 0.5) / m; o = np.array([math.cos(a), math.sin(a), 0]); w.plate(o * 905 + Z * 150, o, np.array([-o[1], o[0], 0]), (44, 22, 2 * math.pi * 905 / m - 6), JADE)
    w.part = "line"
    for q in range(n):
        a = 2 * math.pi * q / n; o = np.array([math.cos(a), math.sin(a), 0]); A = o * 895 + Z * 190; B = o * 640 + Z * 800 - UP * 60; w.rod([A, B], 11, 11, 88, W.BLUE if q % 2 else JADE, normal=UP)


def kenneth(w):
    w.part = "handle"
    for e in (-1, 1):
        c = np.array([560.0 * e, 60.0, 780.0]); w.ring(c, Z, 44, 18, 14, 14, RUBY); w.part = "glove"
        for q in range(4):
            w.plate(c + np.array([-30.0 + 20 * q, -44, 26]), Z, UP, (18, 22, 52), GOLD)
        w.rod([c - UP * 74, c - UP * 200 + X * 60 * e], 64, 56, 44, RUBY, normal=Z); w.part = "handle"
    w.part = "boot"
    for e in (-1, 1):
        c = np.array([150.0 * e, -500.0, 720.0]); w.rod([c - UP * 70 + Z * 30, c + UP * 20, c + UP * 100 - Z * 60], 88, 66, 38, GOLD, normal=Z); w.plate(c + UP * 20 + Z * 42, Z, UP, (74, 12, 180), RUBY)
        for m in range(4):
            w.plate(c + UP * (-50 + 46 * m) + Z * 52, Z, X, (12, 10, 80), W.BLUE)
    w.part = "strap and buckle"
    for e in (-1, 1):
        w.rod([np.array([420.0 * e, -640.0, 620.0]), np.array([330.0 * e, -520.0, 760.0])], 40, 14, 44, JADE, normal=Z)
    w.part = "ring of the ripcord"; c = np.array([-420.0, -300.0, 800.0]); w.ring(c, W.unit(Z + X * 0.4), 40, 13, 13, 14, W.BLUE); w.rod([c - UP * 44, c - UP * 130 + X * 40, c - UP * 190 - X * 10], 9, 9, 30, RUBY, normal=Z)


def sky(w):
    w.part = "the others in a V"
    for q in range(-3, 4):
        c = np.array([-560.0 + 74 * q, 700.0 - 52 * abs(q), 330.0 + 20 * abs(q)]); w.rod([c + UP * 26, c - UP * 34], 17, 15, 22, JADE, normal=Z)
        for e in (-1, 1):
            w.plate(c + np.array([26.0 * e, 2 + 6 * (q % 2), 0]), Z, W.unit(X * e - UP * 0.35), (20, 8, 44), W.BLUE)
    w.part = "aeroplane"; c = np.array([520.0, 720.0, 330.0]); g = W.unit(np.array([1.0, 0.18, 0.1])); s = W.unit(np.cross(g, Z))
    for m in range(6):
        w.ring(c + g * (40 * m - 100), g, (14, 24, 32, 34, 32, 22)[m], 38, 11, 10, RUBY if m != 3 else W.BLUE)
    for e in (-1, 1):
        w.plate(c + g * 20 + W.unit(Z * e + UP * 0.2) * 100, UP, W.unit(Z * e + UP * 0.2), (54, 11, 130), GOLD); w.plate(c - g * 112 + Z * 40 * e, UP, Z, (28, 9, 54), GOLD)
    w.plate(c - g * 112 + UP * 40, Z, W.unit(UP - g * 0.4), (32, 9, 58), GOLD); w.part = "propeller"
    for q in range(3):
        a = 0.4 + 2 * math.pi * q / 3; w.plate(c + g * 134 + (UP * math.cos(a) + Z * math.sin(a)) * 34, g, UP * math.cos(a) + Z * math.sin(a), (13, 8, 56), JADE)
    w.part = "cloud"
    for c in ([-800.0, 330.0, 460.0], [810.0, 430.0, 420.0]):
        c = np.array(c)
        for q, (x, y, R) in enumerate(((-66, -6, 34), (-20, 16, 46), (36, 8, 40), (80, -10, 26))):
            orb(w, c + np.array([x, y, 0]), R, 18, W.BLUE, 11)
    w.part = "field with a cross on it"; c = np.array([0.0, -690.0, 640.0]); g = W.unit(UP + Z * 0.7); w.ring(c, g, 120, 12, 24, 26, JADE)
    for q in (-1, 1):
        w.plate(c + g * 8, g, W.unit(X + np.cross(g, X) * q), (24, 9, 150), W.BLUE)
    w.part = "hat"; c = np.array([330.0, -230.0, 800.0]); g = W.unit(np.array([0.4, 1.0, 0.3])); w.ring(c, g, 58, 9, 30, 15, GOLD); w.ring(c + g * 20, g, 28, 34, 11, 10, GOLD); w.part = "sandwich"; c = np.array([-300.0, 470.0, 760.0]); g = W.unit(np.array([0.3, 1.0, 0.5]))
    for m in range(4):
        w.plate(c + g * (13 * m - 20), g, W.unit(np.cross(g, Z)), (74 - 6 * (m % 3 == 0), 11, 74), (W.BLUE, JADE, RUBY, W.BLUE)[m])


def build(w):
    goose(w)
    wings(w)
    kenneth(w)
    sky(w)
    silk(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the goose", "beak", "nostril", "cheek feather", "head of the goose", "arm of the wing", "flight feather", "short feather", "panel of the parachute", "seam", "hem", "line", "handle", "glove", "boot", "strap and buckle", "ring of the ripcord", "the others in a V", "aeroplane", "propeller", "cloud", "field with a cross on it", "hat", "sandwich")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Balloons", "membrane": "Allthewayup", "cytoplasm": ("Feather", "streams"), "sky": "Noneofyourbusiness"}
FLORA = [
    {"species": "Pollen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Thistledown", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Colinus", "element": "Space", "count": 2},
]
HIVES = []
