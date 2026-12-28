"""The inside of a salt cellar, table nine, at a cafe on the front, in a wet August."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "theonewiththeholes"
SEED = 5469
NAME = "It Is the One With the Holes"
DESCRIPTION = "It has gone to one lump. It does that when it is damp, and it has been damp since the week before Easter. The core is the lump. It is all corners. It sits in the middle and it does not care. Every so often the whole place turns over, and there is a bang, and it falls against the holes, and then it falls back. Nothing comes out. Somebody says a word. They have put rice in, because of what somebody's mother said, and the rice has been no help at all, and has made friends with it. There is a thumb on the glass as big as a door. There are five holes. The pepper has got one hole, and it stands there, and it says nothing. It has never had this trouble. The chips are getting cold."
ORIGIN = {
    "maker": "the pepper",
    "today": "that has never had this trouble",
    "needs": "a great lump of salt that is all cubes and corners, a glass with flat sides that go away from you, a steel top a long way off with holes in it and light in the holes, threads that the top screws on to, grains of rice that stick to the lump and lie about, loose salt in small cubes, fingers and a thumb round the outside of the glass, a pepper pot with one hole beside it, a plate of chips and a fish, a bottle of vinegar, a tomato that squirts, a fork with a chip on it, a gull at the window, and a wasp who would like the jam",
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
def lump(w):
    r = np.random.default_rng(5); w.part = "grain of rice on the lump"
    for i in range(46):
        d = W.unit(r.normal(size=3)); d = d if d[2] > -0.5 else -d; t = W.unit(np.cross(d, r.normal(size=3))); c = d * 600; g = W.unit(t + d * 0.7)
        w.plate(c, W.unit(np.cross(g, UP) + 0.01 * X), g, (22, 22, 52), GOLD); w.plate(c + g * 34, W.unit(np.cross(g, UP) + 0.01 * X), g, (13, 13, 16), GOLD); w.plate(c - g * 34, W.unit(np.cross(g, UP) + 0.01 * X), g, (13, 13, 16), GOLD)
    w.part = "corner of the lump"
    for i in range(34):
        v = 1 - 2 * (i + 0.5) / 34; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); u = W.unit(r.normal(size=3)); s = W.unit(np.cross(u, r.normal(size=3))); n = np.cross(u, s); S = r.uniform(112, 172); c = d * (500 + 0.05 * S)
        for m, k in ((n, u), (u, s), (s, n)):
            for e in (-1, 1):
                p = c + m * e * S / 2
                if np.linalg.norm(p) > 500:
                    w.plate(p, m, k, (S - 12, 11, S - 12), (W.BLUE, W.BLUE, RUBY)[i % 3])
    w.part = "salt between the corners"
    for i in range(420):
        v = 1 - 2 * (i + 0.5) / 420; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(d * 478, d, W.unit(np.cross(d, UP) + 0.01 * X), (62, 17, 62), W.BLUE)


def cellar(w):
    """You are at the bottom end, looking up at the holes."""
    K = 7; N8 = 10
    for k in range(K):
        z = 610.0 - 128 * k; R = 850 - 9 * k
        for j in range(N8):
            a = 2 * math.pi * (j + 0.5) / N8; o = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-o[1], o[0], 0]); L = 2 * R * math.tan(math.pi / N8); p = o * R + Z * z
            if 640 < np.linalg.norm(p) < 1090 and (k + j) % 2:
                w.part = "flat side of the glass"
                for q in (-1, 1):
                    w.plate(p + t * q * L * 0.225, o, Z, (L * 0.40, 9, 112), JADE)
            b = 2 * math.pi * j / N8; e = np.array([math.cos(b), math.sin(b), 0]); p = e * (R / math.cos(math.pi / N8)) + Z * z
            if np.linalg.norm(p) < 1095:
                w.part = "edge of the glass"; w.plate(p, e, Z, (28, 26, 120), JADE)
    w.part = "thread for the top"
    for m in range(3):
        w.ring(np.array([0, 0, -196.0 - 34 * m]), Z, 846 - 4 * m, 24, 34, 48, GOLD if m % 2 else RUBY)
    w.part = "hole with light in it"; H = [2 * math.pi * (j + 0.25) / 5 for j in range(5)]
    for a in H:
        o = np.array([math.cos(a), math.sin(a), 0]); c = o * 742 - Z * 318; w.ring(c, Z, 78, 26, 26, 17, W.BLUE); w.part = "light that comes in"
        for q in range(8):
            b = 2 * math.pi * q / 8
            for m in range(4):
                p = c + (o * math.cos(b) + np.cross(Z, o) * math.sin(b)) * (52 + 9 * m) + Z * (50 + 96 * m); w.plate(p, o, Z, (7, 7, 80), GOLD)
        w.part = "hole with light in it"
    w.part = "steel top"
    for m in range(3):
        R = 836 - 92 * m; n = int(2 * math.pi * R / 100)
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; o = np.array([math.cos(a), math.sin(a), 0]); p = o * R - Z * (318 + 14 * m)
            if min(np.linalg.norm(p[:2] - 742 * np.array([math.cos(h), math.sin(h)])) for h in H) > 118:
                w.plate(p, W.unit(Z - o * 0.3), np.cross(Z, o), (84, 16, 92), RUBY)


def loose(w):
    r = np.random.default_rng(6); w.part = "loose salt"
    for i in range(150):
        a = r.uniform(0, 6.28); R = r.uniform(620, 800); p = np.array([math.cos(a) * R, math.sin(a) * R * 0.95, r.uniform(-420, 560)])
        if 670 < np.linalg.norm(p) < 1000:
            w.plate(p, W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (17, 17, 17), W.BLUE)
    w.part = "rice that lies about"
    for i in range(34):
        a = r.uniform(3.5, 5.9); R = r.uniform(700, 800); p = np.array([math.cos(a) * R, math.sin(a) * R, r.uniform(-330, 560)]); g = W.unit(np.array([r.uniform(-1, 1), r.uniform(-0.3, 0.3), r.uniform(-1, 1)]))
        if 670 < np.linalg.norm(p) < 1000:
            w.plate(p, W.unit(np.cross(g, UP)), g, (22, 22, 50), GOLD)
            for e in (-1, 1):
                w.plate(p + g * 34 * e, W.unit(np.cross(g, UP)), g, (13, 13, 16), GOLD)


def outside(w):
    w.part = "finger round the glass"
    for q in range(4):
        z = 430.0 - 180 * q; P = [np.array([math.cos(a) * 905, math.sin(a) * 905, z]) for a in np.linspace(0.62, -0.42, 9)]; P = [p for p in P if np.linalg.norm(p) < 1020]; w.rod(P, 104, 74, 74, GOLD, normal=lambda p: W.unit(np.array([p[0], p[1], 0]))) if False else None
        for i, p in enumerate(P):
            o = W.unit(np.array([p[0], p[1], 0])); w.plate(p + o * 14, o, np.cross(Z, o), (142, 60, 104), GOLD)
        if P:
            o = W.unit(np.array([P[-1][0], P[-1][1], 0])); w.part = "nail"; w.plate(P[-1] - o * 24 + UP * 6, o, UP, (84, 10, 66), W.BLUE); w.part = "finger round the glass"
    w.part = "thumb round the glass"; P = [np.array([math.cos(a) * 905, math.sin(a) * 905, 350.0 - 60 * abs(i - 3)]) for i, a in enumerate(np.linspace(2.5, 3.35, 8))]
    for p in P:
        o = W.unit(np.array([p[0], p[1], 0])); w.plate(p + o * 14, o, np.cross(Z, o), (184, 64, 104), GOLD)


def table(w):
    w.part = "pepper pot"; c = np.array([-560.0, 480.0, 660.0]); g = W.unit(np.array([-0.2, 1.0, 0.1]))
    for m in range(5):
        w.ring(c + g * (36 * m - 90), g, 62 - 4 * m, 33, 13, 16, JADE)
    for m in range(3):
        w.ring(c + g * (92 + 16 * m), g, 46 - 17 * m, 18, 20, 13 - 3 * m, RUBY)
    w.part = "one hole"; w.ring(c + g * 142, g, 9, 9, 9, 7, W.BLUE); w.part = "letter on the pepper"; write_(w, "P", c + np.array([2.0, -20, 72]), Z, UP, 9.0, 8, W.BLUE); w.part = "plate of chips"; c = np.array([-90.0, -640.0, 720.0]); g = W.unit(UP + Z * 0.8); s = X; u = np.cross(g, s)
    for m in range(2):
        w.ring(c, g, 172 - 34 * m, 30, 10, 28, W.BLUE if m else JADE)
    w.part = "chip"; r = np.random.default_rng(8)
    for q in range(20):
        p = c + s * r.uniform(20, 120) + u * r.uniform(-60, 60) + g * (20 + 17 * (q % 3)); w.plate(p, g, W.unit(s * r.uniform(-1, 1) + u * r.uniform(-1, 1)), (15, 14, 70), GOLD)
    w.part = "fish in batter"
    for q in range(7):
        h = (30, 54, 66, 62, 46, 26, 60)[q]; w.plate(c - s * (6 + 23 * q) + g * 24, g, u, (22, 24, h), GOLD if q % 2 else RUBY)
    w.part = "tomato that squirts"; c = np.array([500.0, -480.0, 710.0]); orb(w, c, np.array([68, 60, 64]), 38, RUBY, 14)
    for q in range(5):
        a = 2 * math.pi * q / 5; w.plate(c + np.array([math.cos(a) * 26, 64, math.sin(a) * 26]), UP, W.unit(np.array([math.cos(a), -0.2, math.sin(a)])), (13, 7, 42), JADE)
    w.rod([c + UP * 66, c + UP * 106], 15, 15, 20, JADE, normal=Z); w.part = "vinegar"; c = np.array([600.0, 400.0, 640.0])
    for m in range(4):
        w.ring(c + UP * (38 * m - 90), UP, 48, 35, 11, 14, W.BLUE if m % 3 else RUBY)
    w.rod([c + UP * 52, c + UP * 130], 28, 28, 30, W.BLUE, normal=Z); w.ring(c + UP * 142, UP, 13, 20, 14, 7, RUBY); w.part = "fork with a chip on it"; c = np.array([-560.0, -330.0, 700.0]); g = W.unit(np.array([-0.5, 1.0, 0])); s = np.cross(Z, g); w.rod([c - g * 150, c], 19, 11, 42, W.BLUE, normal=Z); w.plate(c + g * 14, Z, s, (24, 11, 66), W.BLUE)
    for q in range(4):
        w.plate(c + g * 58 + s * (19 * q - 28.5), Z, g, (8, 9, 66), W.BLUE)
    w.plate(c + g * 78 + Z * 4, Z, W.unit(s + g * 0.3), (25, 24, 116), GOLD); w.part = "wasp"; c = np.array([250.0, 600.0, 730.0])
    for q in range(6):
        w.ring(c + X * (17 * q - 40), X, (8, 14, 17, 16, 12, 6)[q], 15, 9, 9, GOLD if q % 2 else RUBY)
    for e in (-1, 1):
        w.plate(c + np.array([-6.0, 30, 22 * e]), W.unit(UP + Z * 0.6 * e), W.unit(X + UP * 0.8), (20, 5, 60), W.BLUE)
    w.part = "gull at the window"; c = np.array([-150.0, 650.0, 690.0]); orb(w, c, np.array([40, 27, 28]), 16, W.BLUE, 11); orb(w, c + np.array([48.0, 30, 0]), 21, 9, W.BLUE, 10); w.plate(c + np.array([80.0, 26, 0]), Z, X, (11, 11, 34), GOLD); w.plate(c + np.array([-54.0, 6, 0]), Z, X, (17, 9, 40), JADE)
    for e in (-1, 1):
        w.plate(c + np.array([-6.0 + 14 * e, -44, 0]), Z, UP, (6, 6, 32), GOLD)


def build(w):
    lump(w)
    table(w)
    outside(w)
    loose(w)
    cellar(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "grain of rice on the lump", "corner of the lump", "salt between the corners", "flat side of the glass", "edge of the glass", "thread for the top", "steel top", "hole with light in it", "light that comes in", "loose salt", "rice that lies about", "finger round the glass", "nail", "thumb round the glass", "pepper pot", "one hole", "letter on the pepper", "plate of chips", "chip", "fish in batter", "tomato that squirts", "vinegar", "fork with a chip on it", "wasp", "gull at the window")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Crockery", "membrane": "Cutlery", "cytoplasm": ("Dryingday", "streams"), "sky": "Beingreasonable"}
FLORA = [
    {"species": "SeaHolly", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.49},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Marram", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.59},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Pagurus", "element": "Space", "count": 4},
]
HIVES = []
