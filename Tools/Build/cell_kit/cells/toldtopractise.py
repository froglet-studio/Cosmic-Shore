"""The inside of a piano stool, with the lid shut and somebody sitting on it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, turned, line

KEY = "toldtopractise"
SEED = 5474
NAME = "She Has Been Told to Practise"
DESCRIPTION = "He was on top of the piano. He looks at people. He looked at her all the way through the scale of G, and when she got to the F he looked at her even more. So he is in here now. The core is his head. It is only plaster. It has got a chip out of the nose from when he went in. She is sitting on the lid, and she has told them that she can not find him anywhere, and that she can not very well play without him. Her legs are swinging. She has been told to practise until half past. It is twenty five past. In here there are forty years of tunes, and all of them have got a hard bit, and somebody has written LOOK UP on every one. There is a mouse who has made a bed out of the slow movement. She thinks that it is much the best use of it."
ORIGIN = {
    "maker": "the mouse",
    "today": "who has made a bed out of the slow movement",
    "needs": "a cross plaster face with wild hair and a chip out of its nose and a big tied scarf, a box with lined sides that goes away from you, sheets of music in heaps with lines and notes on them, a lid with a hinge and a girl's two legs in long socks hanging down in front, a metronome with its arm over to one side, a mouse in a nest of torn paper, a tuning fork, a pencil with a chewed end, a medal for trying, a lost piano key, a conductor's stick, a toy trumpet, four fat screws that the seat goes up on, and notes that have come off the page",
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
def bust(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]); w.part = "eye that looks at people"
    for e in (-1, 1):
        d = f(e * 0.33, 0.12); w.ring(d * 540, d, 16, 16, 22, 9, RUBY); w.ring(d * 522, d, 52, 26, 32, 14, GOLD); w.part = "brow of a cross man"
        for q in range(8):
            t = q / 7.0; d = f(e * (0.10 + 0.50 * t), 0.24 + 0.20 * t - 0.10 * t * t); w.plate(d * 536, d, W.unit(np.cross(UP, d) * e + UP * 0.45 * (1 - t)), (46 - 12 * t, 46, 44), RUBY)
        w.part = "eye that looks at people"
    w.part = "frown"
    for e in (-1, 1):
        w.plate(f(e * 0.045, 0.34) * 530, f(e * 0.045, 0.34), W.unit(UP + X * 0.15 * e), (13, 24, 70), RUBY)
    w.part = "nose with a chip out of it"
    for m in range(5):
        for q in (-1, 1):
            if (m, q) != (4, 1):
                w.plate(f(0, 0.15 - 0.075 * m) * (526 + 13 * m) + X * (15 + 5 * m) * q, W.unit(Z + X * 0.8 * q), UP, (34 + 10 * m, 30, 36), JADE)
    w.part = "mouth turned down"
    for q in range(11):
        t = -1 + q / 5.0; d = f(0.27 * t, -0.42 - 0.10 * t * t); w.plate(d * 524, d, W.unit(np.cross(UP, d) - UP * 0.55 * t), (17, 24, 32), RUBY)
    w.part = "chin"
    for q in range(5):
        d = f(-0.16 + 0.08 * q, -0.68); w.plate(d * 516, d, W.unit(np.cross(UP, d)), (62, 34, 40), W.BLUE)
    w.part = "wild hair"; r = np.random.default_rng(1827)
    for i in range(150):
        a = r.uniform(-3.14, 3.14); b = r.uniform(-0.35, 1.45); d = f(a, b)
        if d[2] > 0.25 and d[1] < 0.56 - 0.25 * abs(d[0]) and abs(d[0]) < 0.80:
            continue
        g = W.unit(np.cross(d, W.unit(r.normal(size=3))) * 0.8 + d * 0.5 + UP * 0.35 + X * 0.5 * np.sign(d[0])); g2 = W.unit(g - UP * 0.5 + np.cross(d, g) * 0.5); L = r.uniform(70, 120); w.rod([d * 500, d * 500 + g * L, d * 500 + g * L + g2 * L * 0.8], 34, 24, 44, GOLD if i % 3 else W.BLUE, normal=d, taper=lambda t: 1 - 0.55 * t)
    w.part = "tied scarf"
    for m in range(3):
        n = 30
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); R = 400 + 34 * m; w.plate(o * R - UP * (420 + 54 * m), W.unit(o + UP * 0.4), np.array([math.cos(a), 0, -math.sin(a)]), (60, 20, 2 * math.pi * R / n - 6), RUBY)
    for e in (-1, 1):
        for q in range(4):
            w.plate(np.array([(34.0 + 34 * q) * e, -500.0 - 14 * q, 500.0]), W.unit(Z + X * 0.2 * e), W.unit(UP + X * 0.25 * e), (30, 20, 40 + 28 * q), RUBY)
    w.part = "plaster"
    for i in range(430):
        v = 1 - 2 * (i + 0.5) / 430; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(d * 478, d, W.unit(np.cross(d, UP) + 0.01 * X), (62, 16, 64), W.BLUE)


def stool(w):
    for k in range(9):
        z = 560.0 - 126 * k
        for e in (-1, 1):
            for q in range(5):
                p = np.array([900.0 * e, -560.0 + 250 * q, z])
                if 640 < np.linalg.norm(p) < 1092:
                    w.part = "lined side"; w.plate(p, X, UP, (112, 12, 232), JADE)
                    w.part = "stripe of the lining"; w.plate(p - X * 13 * e, X, UP, (13, 10, 232), GOLD)
        for q in range(6):
            p = np.array([-700.0 + 280 * q, 742.0, z - 40])
            if 640 < np.linalg.norm(p) < 1090 and (z < 330):
                w.part = "lid she is sitting on"; w.plate(p, UP, X, (104, 22, 262), RUBY if k % 2 else GOLD)
        for q in range(6):
            p = np.array([-700.0 + 280 * q, -748.0, z - 40])
            if 640 < np.linalg.norm(p) < 1090:
                w.part = "floor of the stool"; w.plate(p, UP, X, (104, 14, 262), JADE)
    w.part = "fat screw"
    for e in (-1, 1):
        for z in (330.0, -330.0):
            for m in range(15):
                p = np.array([840.0 * e, -490.0 + 70 * m, z])
                if 640 < np.linalg.norm(p) < 1060:
                    w.ring(p, W.unit(UP + X * 0.25), 36, 24, 24, 10, W.BLUE if m % 2 else RUBY)


def sheet(w, c, f, u, k, T, seed):
    """One page: five lines, and notes on them, twice."""
    r = np.random.default_rng(seed); s = np.cross(u, f); w.part = "line of music"
    for h in (62.0, -58.0):
        for m in range(5):
            w.plate(c + f * 10 + (u * (h + 15 * m - 30)) * k, f, s, (4, 5, 210 * k), JADE)
        w.part = "note on the page"
        for q in range(7):
            p = c + f * 17 + (s * (-84 + 28 * q) + u * (h - 26 + 15 * r.integers(0, 4))) * k; w.plate(p, f, W.unit(s + u * 0.3), (12 * k, 7, 16 * k), RUBY); w.plate(p + (s * 7 + u * 21) * k, f, u, (4, 6, 38 * k), RUBY)
        w.part = "line of music"
    w.part = "sheet of music"
    for m in (-1, 0, 1):
        w.plate(c + s * 78 * k * m, f, u, (75 * k, 8, 250 * k), T)


def tunes(w):
    r = np.random.default_rng(40); sheet(w, np.array([-600.0, -260.0, 640.0]), W.unit(np.array([0.5, 0.25, 1.0])), W.unit(np.array([0.15, 1.0, -0.33])), 1.1, W.BLUE, 1); sheet(w, np.array([600.0, -270.0, 640.0]), W.unit(np.array([-0.5, 0.25, 1.0])), W.unit(np.array([-0.2, 1.0, -0.35])), 1.1, W.BLUE, 2); w.part = "heap of tunes"
    for x in (-430.0, 0.0, 430.0):
        for z in (330.0, -30.0, -400.0):
            for m in range(4):
                p = np.array([x + r.uniform(-30, 30), -712.0 + 21 * m, z + r.uniform(-20, 20)])
                if 640 < np.linalg.norm(p) < 1080:
                    a = r.uniform(-0.3, 0.3); w.plate(p, UP, np.array([math.sin(a), 0, math.cos(a)]), (240, 13, 310), (W.BLUE, GOLD, W.BLUE, RUBY)[m])
    w.part = "note that has come off the page"
    for q in range(26):
        a = r.uniform(0.3, 2.84) if q % 3 else r.uniform(3.4, 6.0); p = np.array([math.cos(a) * r.uniform(640, 800), math.sin(a) * r.uniform(560, 660), r.uniform(120, 620)])
        if not 690 < np.linalg.norm(p) < 1000:
            continue
        T = (RUBY, JADE, GOLD)[q % 3]; g = W.unit(np.array([r.uniform(-0.3, 0.3), 1.0, 0])); s = np.cross(g, Z); orb(w, p, np.array([17, 13, 13]), 9, T, 9); w.plate(p + s * 14 + g * 36, Z, g, (7, 7, 72), T); w.plate(p + s * 26 + g * 60, Z, W.unit(s - g * 0.7), (13, 7, 32), T)
    w.part = "metronome"; c = np.array([-690.0, 260.0, 600.0])
    for m in range(6):
        h = 100 - 13 * m; y = -110 + 40 * m
        for e in (-1, 1):
            w.plate(c + np.array([h * 0.5 * e, y, 0]), W.unit(X * e + UP * 0.2), UP, (h * 0.9, 13, 38), GOLD); w.plate(c + np.array([0, y, h * 0.45 * e]), Z, X, (38, 10, h * 0.7), GOLD if e < 0 else RUBY)
    g = W.unit(np.array([0.5, 1.0, 0])); w.rod([c + np.array([0, -90.0, 62]), c + np.array([0, -90.0, 62]) + g * 240], 11, 9, 40, W.BLUE, normal=Z); w.plate(c + np.array([0, -90.0, 66]) + g * 150, Z, g, (38, 16, 32), RUBY)


def treasures(w):
    w.part = "mouse in a bed of paper"; c = np.array([330.0, -600.0, 720.0]); r = np.random.default_rng(8); orb(w, c + UP * 24, np.array([52, 36, 38]), 20, RUBY, 12); orb(w, c + np.array([-50.0, 40, 24]), np.array([30, 26, 28]), 14, RUBY, 11)
    for e in (-1, 1):
        w.ring(c + np.array([-50.0 + 24 * e, 72, 16]), Z, 15, 9, 13, 10, GOLD); w.plate(c + np.array([-50.0 + 11 * e, 46, 52]), Z, W.unit(X + UP * 0.3 * e), (5, 6, 14), W.BLUE)
    for q in range(56):
        a = r.uniform(0, 6.28); o = np.array([math.cos(a), 0, math.sin(a) * 0.7]); w.plate(c + o * r.uniform(70, 104) + UP * r.uniform(-18, 26), W.unit(o + UP * r.uniform(0, 1)), W.unit(np.array([-math.sin(a), r.uniform(-0.5, 0.5), math.cos(a)])), (13, 5, r.uniform(34, 60)), W.BLUE if q % 3 else JADE)
    w.part = "leg that swings"
    for e in (-1, 1):
        x = 128.0 * e; k = np.array([x, 700.0, 640.0]); a = np.array([x + 6 * e, 520.0, 742.0 - 50 * e]); w.rod([np.array([x, 730.0, 520.0]), k], 74, 66, 44, GOLD, normal=UP); w.rod([k, a], 66, 60, 38, lambda q, n: W.BLUE if q % 2 else JADE, normal=Z); w.part = "shoe with a strap"; w.plate(a + np.array([0, -36.0, 30]), UP, Z, (56, 40, 116), RUBY); w.plate(a + np.array([0, -8.0, 34]), W.unit(UP + Z * 0.4), X, (15, 9, 66), GOLD); w.part = "leg that swings"
    w.part = "tuning fork"; c = np.array([640.0, 190.0, 640.0]); g = W.unit(np.array([0.3, 1.0, 0])); s = np.cross(Z, g); w.rod([c - g * 130, c - g * 20], 15, 15, 36, W.BLUE, normal=Z); w.plate(c - g * 12, Z, s, (17, 15, 66), W.BLUE); w.rod([c + s * 26 - g * 6, c + s * 26 + g * 150], 15, 15, 38, W.BLUE, normal=Z); w.rod([c - s * 26 - g * 6, c - s * 26 + g * 150], 15, 15, 38, W.BLUE, normal=Z); w.part = "pencil with a chewed end"; c = np.array([-330.0, -580.0, 730.0]); g = W.unit(np.array([1.0, 0.3, 0.1])); w.rod([c - g * 110, c + g * 70], 24, 24, 40, GOLD, normal=Z); w.rod([c + g * 72, c + g * 116], 24, 24, 22, W.BLUE, normal=Z, taper=lambda t: 1 - 0.8 * t); w.ring(c - g * 122, g, 11, 22, 14, 7, RUBY); w.part = "medal for trying"; c = np.array([470.0, 480.0, 640.0]); w.ring(c, Z, 42, 14, 14, 15, GOLD); w.ring(c, Z, 18, 11, 24, 9, GOLD)
    for e in (-1, 1):
        w.plate(c + np.array([26.0 * e, 76, 0]), Z, W.unit(UP + X * 0.35 * e), (28, 8, 88), RUBY if e > 0 else JADE)
    w.part = "lost piano key"; c = np.array([560.0, 20.0, 700.0]); g = W.unit(np.array([0.9, 0.4, 0])); w.plate(c, Z, g, (44, 26, 170), W.BLUE); w.plate(c - g * 92, Z, g, (24, 22, 22), W.BLUE); w.part = "conductor's stick"; c = np.array([-440.0, 520.0, 660.0]); g = W.unit(np.array([1.0, 0.35, 0.0])); w.rod([c - g * 120, c + g * 120], 9, 9, 48, W.BLUE, normal=Z); orb(w, c - g * 136, np.array([24, 17, 17]), 10, RUBY, 9); w.part = "toy trumpet"; c = np.array([-690.0, -10.0, 640.0]); g = W.unit(np.array([1.0, 0.1, 0.35])); w.rod([c - g * 110, c + g * 50], 19, 19, 36, GOLD, normal=Z)
    for m in range(3):
        w.ring(c + g * (62 + 18 * m), g, 18 + 13 * m, 19, 9, 9 + 2 * m, GOLD)
    for q in range(3):
        w.plate(c + g * (-34 + 26 * q) + UP * 27, Z, UP, (12, 12, 32), RUBY)


def build(w):
    bust(w)
    treasures(w)
    tunes(w)
    stool(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye that looks at people", "brow of a cross man", "frown", "nose with a chip out of it", "mouth turned down", "chin", "wild hair", "tied scarf", "plaster", "lined side", "stripe of the lining", "lid she is sitting on", "floor of the stool", "fat screw", "line of music", "note on the page", "sheet of music", "heap of tunes", "note that has come off the page", "metronome", "mouse in a bed of paper", "leg that swings", "shoe with a strap", "tuning fork", "pencil with a chewed end", "medal for trying", "lost piano key", "conductor's stick", "toy trumpet")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Pianos", "membrane": "School", "cytoplasm": ("Sonata", "streams"), "sky": "Nave"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
