"""The inside of a coat sleeve, in a very small cloakroom, at the end of a party."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "somebodyelsesarm"
SEED = 5455
NAME = "That Is Not My Arm"
DESCRIPTION = "There was one light, and it has gone. There are forty coats in here and they are all black. She has put her arm in at the shoulder, the way you do. He has put his in at the cuff, because he was in a hurry, and he had had some punch. The core is where they have met. They have shaken hands. Neither of them has said anything. It is a good firm handshake, and it has been going on for some time now, and it would be hard to know how to stop. There was a mitten in there, on a string, and it is as surprised as they are. He thinks that it is his other hand. She thinks that it is Gerald. Gerald is outside, in the snow, with the car running, and he has got her coat on."
ORIGIN = {
    "maker": "the mitten",
    "today": "who is as surprised as they are",
    "needs": "two hands shaking, with four fingers of one laid across the back of the other and a thumb over the top, knuckles and nails, a ring, a wrist watch, two shirt cuffs with links, two arms that go off up the sleeve and down it, a sleeve lined in stripes that bends and runs away with a seam down it and rows of small stitches, a hole in the lining, a mitten on a string with a face knitted on it, a scarf that has gone down there, a raffle ticket, a peppermint, three buttons at the cuff, a coat hanger, moths, and light coming in at the far end",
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
def hands(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)])
    def digit(P, k, T, up):
        """Along the ball, joint by joint: nail first, so that nothing eats it."""
        n = len(P); a = P[-1]; d = W.unit(a); g = W.unit(P[-1] - P[-2]); w.part = "nail"; w.plate(a + d * (up + 31) - g * 34, d, g, (k * 0.66, 16, 62), W.BLUE); w.part = "hand"
        for i in range(n - 1):
            a, b = P[i], P[i + 1]; m = (a + b) / 2; d = W.unit(m); g = W.unit(b - a); s = np.cross(d, g); L = np.linalg.norm(b - a); kk = k * (1 - 0.05 * i)
            for q in (-1, 0, 1):
                w.plate(m + d * (up - 17 * abs(q)) + s * q * kk * 0.35, W.unit(d + s * 0.7 * q), g, (kk * 0.36, 40, L - 5), T)
            if i:
                w.part = "knuckle"; w.plate(a + d * (up + 26), W.unit(a), s, (13, 13, kk * 0.8), T); w.part = "hand"
    b4 = (0.30, 0.00, -0.30, -0.58)
    for q in range(4):
        e1 = (0.42, 0.56, 0.48, 0.24)[q]; digit([f(-1.42 + (e1 + 1.42) * i / 5.0, b4[q] + 0.05 * math.sin(i * 0.6)) * 500 for i in range(6)], (128, 132, 124, 106)[q], RUBY, 50)
    digit([f(1.15 - 0.33 * i, 0.60 + 0.07 * i - 0.02 * i * i) * 500 for i in range(5)], 138, GOLD, 62); w.part = "ring"; d = f(-0.93, 0.04); w.plate(d * 588, d, UP, (28, 16, 118), W.BLUE); orb(w, d * 614, 20, 12, JADE, 9); w.part = "palm"
    for i in range(420):
        v = 1 - 2 * (i + 0.5) / 420; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(d * 474, d, W.unit(np.cross(d, UP) + 0.01 * X), (62, 16, 64), GOLD if d[0] > -0.30 and d[2] > -0.6 else RUBY)


def arms(w):
    for e, T, P, S in ((1, GOLD, [[470.0, -170.0, 140.0], [610.0, -330.0, 330.0], [720.0, -480.0, 560.0]], W.BLUE), (-1, RUBY, [[-470.0, 180.0, -60.0], [-560.0, 330.0, -330.0], [-540.0, 430.0, -700.0]], W.BLUE)):
        P = W.resample(np.array(P), 56.0); n = len(P)
        for i, p in enumerate(P):
            g = W.unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)])
            if i < 2:
                w.part = "wrist"; w.ring(p, g, 96, 50, 30, 15, T)
            elif i < 4:
                w.part = "shirt cuff"; w.ring(p, g, 134, 50, 22, 18, W.BLUE)
            else:
                w.part = "arm in a sleeve"; w.ring(p, g, 126 + 5 * (i % 2), 50, 24, 17, JADE)
        i = 1; g = W.unit(P[2] - P[0])
        if e > 0:
            w.part = "wrist watch"; o = W.unit(Z - g * np.dot(Z, g)); c = P[2] + o * 160; w.ring(c, o, 46, 20, 16, 14, GOLD); w.plate(c + o * 10, o, UP, (8, 8, 34), RUBY); w.plate(c + o * 10 + X * 10, o, X, (8, 8, 24), RUBY)
        w.part = "cuff link"; o = W.unit(Z + UP * 0.4 - g * np.dot(Z + UP * 0.4, g)); w.ring(P[3] + o * 156, o, 15, 15, 14, 8, RUBY if e > 0 else GOLD)


def sleeve(w):
    """It bends as it goes; striped lining, a seam, and small stitches."""
    C = lambda t: np.array([-300.0 * t * t, 250.0 * t * t, 640.0 - 1200.0 * t]); K = 12; n = 28
    for k in range(K):
        a, b = C(k / (K - 1.0) - 0.0), C((k + 1) / (K - 1.0)); g = W.unit(b - a); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); R = 860 - 13 * k; m = (a + b) / 2
        for q in range(n):
            t = 2 * math.pi * (q + 0.5) / n; o = s * math.cos(t) + u * math.sin(t); p = m + o * (R + 14 * math.sin(3 * t + k * 1.1)); L = np.linalg.norm(b - a)
            if not 620 < np.linalg.norm(p) < 1090:
                continue
            if q == 9 and 2 <= k <= 3:
                continue
            w.part = "striped lining"; T = (JADE, W.BLUE, JADE, RUBY)[q % 4]; w.plate(p, o, g, ((120, 34, 120, 34)[q % 4], 13, L - 10), T)
        for q in range(n // 2):
            t = 2 * math.pi * (2 * q + 0.5) / n + 2 * math.pi / n * 0.5; o = s * math.cos(t) + u * math.sin(t); p = a + o * (R - 6); w.part = "small stitch"
            if 620 < np.linalg.norm(p) < 1080:
                w.plate(p, o, W.unit(-s * math.sin(t) + u * math.cos(t)), (10, 13, 54), GOLD)
    w.part = "seam of the sleeve"
    for k in range(20):
        t = k / 20.0; p = C(t) + np.array([0, -1, 0]) * 836
        if np.linalg.norm(p) < 1090:
            w.plate(p, UP, W.unit(Z + X * 0.8 * (-1) ** k), (13, 16, 62), GOLD)
    w.part = "button at the cuff"
    for q in range(3):
        a = 0.50 + 0.17 * q; o = np.array([math.cos(a), math.sin(a), 0]); w.ring(o * 800 + Z * 690, W.unit(Z - o * 0.5), 44, 18, 18, 14, GOLD)


def lost(w):
    w.part = "mitten"; c = np.array([-440.0, -430.0, 640.0]); f = W.unit(np.array([0.4, 0.3, 1.0])); s = W.unit(np.cross(UP, f)); u = W.unit(np.cross(f, s) + s * 0.25); s = W.unit(np.cross(u, f)); w.part = "face on the mitten"
    for e in (-1, 1):
        w.ring(c + f * 40 + s * 28 * e + u * 26, f, 13, 10, 9, 8, RUBY)
    w.ring(c + f * 40 - u * 16, f, 17, 9, 9, 9, RUBY); w.part = "mitten"
    for m in range(8):
        h = (56, 60, 74, 84, 88, 84, 70, 40)[m]; w.plate(c + u * (-120 + 34 * m), f, s, (31, 56 if m > 1 else 66, 2 * h), W.BLUE if m < 2 else (GOLD if m % 2 else JADE))
    w.rod([c - s * 80 - u * 30, c - s * 126 + u * 6, c - s * 132 + u * 60], 46, 44, 32, GOLD, normal=f); w.part = "string of the mitten"; w.rod([c - u * 150, c - u * 230 + s * 60, c - u * 210 + s * 200], 11, 11, 34, RUBY, normal=f)
    w.part = "scarf"; P = W.resample(np.array([[-640.0, 420.0, 560.0], [-520.0, 560.0, 610.0], [-330.0, 610.0, 640.0], [-160.0, 690.0, 610.0], [20.0, 660.0, 640.0]]), 34.0)
    for i, p in enumerate(P):
        g = W.unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); w.plate(p, W.unit(Z - g * g[2]), g, (100, 15, 29), (RUBY, W.BLUE, GOLD)[i // 2 % 3])
    for q in range(6):
        w.plate(P[-1] + np.array([44.0, 6 - 0.0, 0]) + UP * (17 * q - 43), Z, X, (8, 9, 46), RUBY)
    w.part = "raffle ticket"; c = np.array([330.0, 560.0, 640.0]); f = W.unit(np.array([-0.2, -0.4, 1.0])); w.plate(c, f, W.unit(X + UP * 0.2), (74, 9, 140), W.BLUE); write_(w, "17", c + f * 8, f, W.unit(UP - X * 0.2), 7.0, 7, RUBY); w.part = "peppermint"; c = np.array([170.0, -620.0, 700.0]); g = W.unit(np.array([0.1, 0.5, 1.0]))
    for q in range(10):
        a = 2 * math.pi * q / 10; s = W.unit(np.cross(UP, g)); u = np.cross(g, s); o = s * math.cos(a) + u * math.sin(a); w.plate(c + o * 34, g, W.unit(o + 0.6 * np.cross(g, o)), (17, 22, 44), RUBY if q % 2 else W.BLUE)
    w.part = "coat hanger"; c = np.array([520.0, 330.0, 620.0]); w.rod([c + np.array([-120.0, -46, 0]), c + np.array([0, 20.0, 0]), c + np.array([120.0, -46, 0])], 20, 20, 40, GOLD, normal=Z); w.rod([c + np.array([0, 34.0, 0]), c + np.array([0, 74.0, 0]), c + np.array([30.0, 102.0, 0]), c + np.array([56.0, 74.0, 0])], 11, 11, 26, W.BLUE, normal=Z); w.part = "moth"
    for c in ([60.0, 540.0, 700.0], [-690.0, -40.0, 620.0], [420.0, -30.0, 760.0]):
        c = np.array(c); w.rod([c - UP * 26, c + UP * 26], 11, 11, 24, GOLD, normal=Z)
        for e in (-1, 1):
            w.plate(c + np.array([32.0 * e, 12, 0]), W.unit(Z + X * 0.4 * e), W.unit(X * e + UP * 0.5), (40, 7, 54), W.BLUE); w.plate(c + np.array([26.0 * e, -22, 0]), W.unit(Z + X * 0.4 * e), W.unit(X * e - UP * 0.7), (28, 7, 38), JADE)


def build(w):
    hands(w)
    arms(w)
    lost(w)
    sleeve(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hand", "nail", "knuckle", "ring", "palm", "wrist", "shirt cuff", "arm in a sleeve", "wrist watch", "cuff link", "striped lining", "small stitch", "seam of the sleeve", "button at the cuff", "face on the mitten", "mitten", "string of the mitten", "scarf", "raffle ticket", "peppermint", "coat hanger", "moth")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Comesundone", "cytoplasm": ("Mitten", "streams"), "sky": "Skyrockets"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Cotton", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Holly", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
