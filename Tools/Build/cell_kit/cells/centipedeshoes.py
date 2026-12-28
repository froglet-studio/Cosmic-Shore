"""Trott and Daughter, High Street, ladies', gentlemen's and others, on the first day of the sale."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "centipedeshoes"
SEED = 5553
NAME = "He Takes a Fifty of Each"
DESCRIPTION = "The core is a ball of laces. It is all one lace, and it has not been cut yet. The gentleman came in at nine and sat down on every chair in the shop. Miss Trott asked what size, and then Miss Trott asked how many, and then Miss Trott sent the boy out for sandwiches. They are on number thirty one. They have all been a good fit so far. The first one was a brown brogue, and the gentleman stood up in it and walked to the mirror and back, and said that it was very comfortable, and could they try the next one. He is going to walk to the mirror and back for each of them. The blue ones pinch. The boxes that are empty go on the right, the ones that are full go on the left, and the ladder has worn a groove in the floor. It has just come to Miss Trott that nobody has said yet whether they are going to buy anything. He only wants to be out of here by winter. His sister is getting married to a millipede."
ORIGIN = {
    "maker": "the gentleman",
    "today": "who would like to walk to the mirror and back in each of them",
    "needs": "a long centipede who goes right round the shop, with a round face, two feelers and a bow tie, and a shoe on each foot at the front and no shoe on the feet at the back, a ball wound from one long shoe lace, two walls of shoe boxes with labels up to the ceiling, a ladder on wheels, Miss Trott on a stool with a shoe in one hand, a mirror for feet, open boxes with lids and a striped carpet",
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
GROUND = -600.0


def laces(w):
    w.part = "end of the lace"
    for e in (-1, 1):
        P = [np.array([70.0 * e, -330.0, 366.0]) * 1.03, np.array([120.0 * e, -400.0, 400.0]), np.array([150.0 * e, -500.0, 420.0]), np.array([210.0 * e, GROUND + 26, 440.0])]; w.rod(P, 26, 14, 50, RUBY, normal=Z); w.plate(P[-1] + X * 50 * e, UP, X, (14, 14, 56), GOLD)
    w.part = "ball of laces"
    for k, (ax, t) in enumerate(((np.array([0.25, 1, 0.1]), RUBY), (np.array([1, 0.35, 0.3]), W.BLUE), (np.array([-0.7, 0.5, 0.55]), GOLD), (np.array([0.35, -0.35, 1]), W.BLUE), (np.array([-0.9, -0.5, 0.2]), RUBY), (np.array([0.1, 0.8, -0.6]), W.BLUE))):
        ax = W.unit(ax.astype(float))
        for m in range(-1, 2) if k < 5 else range(-8, 9):
            o = m * 54.0; R = math.sqrt(max(1, (488.0 + 2 * k) ** 2 - o * o)); w.ring(ax * o, ax, R, 44, 13, int(2 * math.pi * R / 78), t)


WAY = [np.array(p, float) for p in ((-250, -290, 770), (-270, -400, 740), (-370, -470, 650), (-530, -505, 480), (-600, -510, 230), (-590, -510, -40), (-480, -510, -330), (-220, -510, -560), (120, -510, -600), (420, -510, -400), (580, -510, -120), (610, -510, 170), (570, -510, 400), (500, -505, 560))]


def gentleman(w):
    P = W.resample(np.array(WAY), 96.0); n = len(P); h = P[0] + UP * 78; f = W.unit(np.array([0.0, 160.0, 1120.0]) - h); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of the gentleman"
    for e in (-1, 1):
        w.plate(h + f * 82 + s * 30 * e + u * 16, f, u, (17, 11, 17), RUBY); w.ring(h + f * 70 + s * 30 * e + u * 16, f, 24, 18, 12, 10, W.BLUE)
    w.part = "smile"; w.rod([h + f * 78 + s * k - u * (34 - 0.010 * k * k) for k in (-34.0, -12.0, 12.0, 34.0)], 13, 11, 22, RUBY, normal=f); w.part = "feeler"
    for e in (-1, 1):
        w.rod([h + u * 60 + s * 24 * e, h + u * 120 + s * 50 * e + f * 10, h + u * 170 + s * 100 * e + f * 20], 13, 13, 44, RUBY, normal=f); orb(w, h + u * 180 + s * 110 * e + f * 20, 15, 8, RUBY, 9)
    w.part = "face of the gentleman"; orb(w, h, 70, 28, GOLD, 12); w.part = "bow tie"; b = P[0] - UP * 12 + f * 64
    for e in (-1, 1):
        w.plate(b + s * 34 * e, f, s, (44, 14, 50), RUBY)
    w.plate(b + f * 6, f, UP, (22, 16, 22), W.BLUE)
    for i in range(1, n):
        d = W.unit(P[min(n - 1, i + 1)] - P[i - 1]); c = P[i]; w.part = "body of the gentleman"; w.ring(c, d, 54 - (10 if i > n - 3 else 0), 70, 20, 13, GOLD if i % 2 else JADE); s = W.unit(np.cross(UP, d)) if abs(d[1]) < 0.95 else X
        if c[1] > -440:
            for e in (-1, 1):
                w.part = "small hand"; w.rod([c + s * 60 * e, c + s * 96 * e + f * 20, c + s * 84 * e + f * 60], 16, 16, 36, GOLD, normal=UP)
            continue
        for e in (-1, 1):
            q = c + s * 112 * e; q = np.array([q[0], GROUND, q[2]]); w.part = "leg"; w.rod([c + s * 56 * e, c + s * 104 * e + UP * 10, q + UP * 74], 16, 16, 36, GOLD, normal=d); out = s * e
            if i < n * 0.62:
                w.part = "shoe on a foot"; t = (RUBY, W.BLUE, JADE, RUBY)[(i + (e > 0)) % 4]; w.plate(q + UP * 26 + out * 22, UP, out, (46, 28, 96), t); w.plate(q + UP * 48 + out * 2, UP, out, (40, 18, 40), t if t != W.BLUE else RUBY)
            else:
                w.part = "bare foot"; w.plate(q + UP * 22 + out * 16, UP, out, (36, 18, 72), W.BLUE)


def shop(w):
    T = (JADE, RUBY, W.BLUE, JADE, GOLD, RUBY); r = np.random.default_rng(8)
    for e in (-1, 1):
        n = np.array([-1.0 * e, 0, 0])
        for q in range(12):
            for m in range(17):
                z = 600.0 - 110 * q; y = GROUND + 44 + 74 * m; x = 800.0 - 26 * r.random() * (1 if (q * m) % 5 == 0 else 0); p = np.array([x * e, y, z])
                if np.linalg.norm(p) > 1040 or r.random() < 0.05:
                    continue
                t = T[(q * 2 + m * 5 + (q * m) % 3) % 6]; w.part = "label of a box"; w.plate(p + n * 58, n, Z, (30, 10, 44), GOLD if t != GOLD else W.BLUE); w.part = "shoe box"; w.plate(p - UP * 9, n, Z, (46, 92, 102), t); w.plate(p + UP * 24, n, Z, (16, 100, 106), W.BLUE if t != W.BLUE else JADE)
        w.part = "shelf post"
        for q in range(5):
            z = 545.0 - 275 * q; L = math.sqrt(max(1, 1040 ** 2 - 740 ** 2 - z * z)); w.rod([np.array([704.0 * e, y, z]) for y in np.linspace(GROUND + 20, min(640, L), 12)], 20, 18, 92, GOLD, normal=X)
    w.part = "ladder"; a = np.array([600.0, GROUND + 30, 470.0]); b = np.array([720.0, 420.0, 470.0])
    for j in (-1, 1):
        w.rod([a + (b - a) * t + Z * 44 * j for t in np.linspace(0, 1, 12)], 18, 18, 88, GOLD, normal=X)
    for q in range(1, 13):
        w.plate(a + (b - a) * q / 13, X, Z, (15, 15, 74), GOLD)
    w.part = "Miss Trott"; h = np.array([235.0, -310.0, 770.0]); f = W.unit(np.array([0.5, -0.1, 0.8])); s = W.unit(np.cross(UP, f))
    for j in (-1, 1):
        w.ring(h + f * 42 + s * 17 * j + UP * 2, f, 11, 9, 8, 8, RUBY)
    w.plate(h + f * 46 - UP * 22, f, s, (10, 8, 24), RUBY); orb(w, h, 41, 17, GOLD, 10); w.ring(h + UP * 40 - f * 8, UP, 30, 26, 18, 10, RUBY); orb(w, h + UP * 74 - f * 12, 22, 10, RUBY, 10)
    for m in range(4):
        w.ring(h - UP * (58 + 34 * m), UP, (34, 44, 54, 62)[m], 31, 14, 12, W.BLUE if m < 2 else RUBY)
    k = h - UP * 86 + s * 100 + f * 40; w.rod([h - UP * 60 + s * 48, h - UP * 96 + s * 78 + f * 14, k], 20, 18, 36, W.BLUE, normal=f); w.part = "number thirty one"; w.plate(k + UP * 24, UP, s, (36, 26, 92), RUBY); w.plate(k + UP * 50 - s * 26, UP, s, (36, 24, 38), RUBY); w.plate(k + UP * 14 - s * 30, UP, s, (30, 18, 24), GOLD); w.part = "stool"; w.ring(h - UP * 200, UP, 40, 18, 30, 10, GOLD); w.part = "open box"
    for q, (x, z, t) in enumerate(((-60.0, 760.0, JADE), (-500.0, 720.0, RUBY), (420.0, 780.0, W.BLUE), (-90.0, 610.0, RUBY))):
        c = np.array([x, GROUND + 26, z])
        if np.linalg.norm(c) > 1040:
            continue
        for v, l in ((X, 130), (Z, 78)):
            for j in (-1, 1):
                o = Z if v is X else X; w.plate(c + o * j * (39 if v is X else 65), o, v, (46, 10, l), t)
        w.plate(c + UP * 2, UP, X, (60, 12, 110), W.BLUE if t != W.BLUE else GOLD); w.plate(c + np.array([90, -4, 40]), W.unit(UP + X * 0.7), Z, (90, 10, 130), t)
    w.part = "carpet"
    for i in range(-5, 6):
        for j in range(13):
            p = np.array([i * 112.0, GROUND - 14, 760.0 - 122 * j])
            if np.linalg.norm(p) < 1060:
                w.plate(p, UP, Z, (106, 14, 116), RUBY if i % 2 else JADE)


def build(w):
    laces(w)
    gentleman(w)
    shop(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "end of the lace", "ball of laces", "eye of the gentleman", "smile", "feeler", "face of the gentleman", "bow tie", "body of the gentleman", "small hand", "leg", "shoe on a foot", "bare foot", "label of a box", "shoe box", "shelf post", "ladder", "Miss Trott", "number thirty one", "stool", "open box", "carpet")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Departmentstore", "cytoplasm": ("Sock", "braid"), "sky": "Hehastakenhisshoesoff"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Cicada", "element": "Space", "count": 4},
]
HIVES = []
