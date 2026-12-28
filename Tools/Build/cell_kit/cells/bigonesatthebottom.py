"""The inside of a thunder cloud, four miles over Lower Slaughter, on the afternoon of the village fete."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, line, Big

KEY = "bigonesatthebottom"
SEED = 5532
NAME = "The Big Ones Go at the Bottom"
DESCRIPTION = "All of it has to be sorted by hand. The core is the lightning. They keep it in the middle, in a cage, where everybody can see it, and nobody is to feed it. The small rain goes on the top shelf. That is the sort that you cannot see but it gets you wet. Then there is drizzle, and then there is steady, and the big ones go at the bottom, because one of them came down on Mr Pugh. The hail is kept in the drawers. There are nineteen of them on this shift, in hats, and they have been up since four. The order came through this morning on the pink paper, for one village, from two until five. Somebody has written underneath it, wait until they have put the cakes out. They have all got a hand on the lever. Mr Pugh has got the watch. Down there somebody has just looked up and said, I think it is going to hold off. It is the vicar. It is always the vicar. Mr Pugh has said, wait for it."
ORIGIN = {
    "maker": "the swift",
    "today": "who comes through without knocking",
    "needs": "a ball of light in a round cage with a jagged bolt on every side of it, two walls of shelves that run away from you with rain drops in rows, from very small at the top to very big at the bottom, small people in wide hats and long coats who carry a drop and lean on a long lever, a wide funnel in the floor, drops that already hang over the edge, round heaps of cloud above, a big watch, and a drum with two sticks for the thunder",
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
def zig(w, P, wide, n, t):
    """A jagged line, one plate to a piece, that gets thinner."""
    for q in range(len(P) - 1):
        u = P[q + 1] - P[q]; g = n if n is not None else W.unit(P[q] + P[q + 1]); w.plate((P[q] + P[q + 1]) / 2 + g * 19 * (q % 2), g, W.unit(u - g * (u @ g)), (wide * (1.1 - 0.75 * q / len(P)), 13, np.linalg.norm(u) * 1.12), t)


def bolt(w, d, a, r0, r1, k, t):
    """A jagged bolt that goes out along D from R0 to R1."""
    s = W.unit(np.cross(d, a)); n = 5; P = [Z * 230 + d * (r0 + (r1 - r0) * q / n) + s * 46 * k * ((-1) ** q) * (0.35 if q in (0, n) else 1.0) for q in range(n + 1)]; zig(w, P, 40 * k, a, t)


def lightning(w):
    w.part = "jagged bolt"
    for q in range(12):
        a = 2 * math.pi * q / 12 + 0.12; bolt(w, np.array([math.cos(a), math.sin(a), 0.0]), Z, 560, 850 if q % 2 else 740, 1.5 if q % 2 else 1.1, GOLD)
    P = [(-60.0, 190.0), (40.0, 90.0), (-30.0, 20.0), (70.0, -40.0), (-20.0, -130.0), (30.0, -230.0)]
    for x, s in ((-150.0, 0.8), (60.0, 1.15), (240.0, 0.75)):
        Q = [np.array([x + p * s, y * s, 0.0]) for p, y in P]; zig(w, [p + Z * math.sqrt(508.0 ** 2 - p[0] ** 2 - p[1] ** 2) for p in Q], 62 * s, None, W.BLUE)
    w.part = "bar of the cage"
    for q in range(12):
        a = math.pi * (q + 0.5) / 12; d = np.array([math.cos(a), 0, math.sin(a)]); w.rod([(d * math.cos(b) + UP * math.sin(b)) * 566 for b in np.linspace(-1.36, 1.36, 21)], 15, 15, 72, JADE, normal=np.array([-d[2], 0, d[0]])); w.rod([(-d * math.cos(b) + UP * math.sin(b)) * 566 for b in np.linspace(-1.36, 1.36, 21)], 15, 15, 72, JADE, normal=np.array([-d[2], 0, d[0]]))
    for y in (-300.0, 300.0):
        w.ring(UP * y, UP, math.sqrt(588.0 ** 2 - y * y), 20, 14, 44, JADE)
    w.part = "ball of light"
    for m in range(16):
        b = -1.42 + 0.189 * m; R = 490 * math.cos(b); n = max(6, int(2 * math.pi * abs(R) / 92))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 482, d, np.array([-math.sin(a), 0, math.cos(a)]), (88, 10, 2 * math.pi * abs(R) / n - 5), GOLD)


def drop(w, c, k, t):
    """A rain drop K wide at its fattest."""
    for y, r in ((-0.62, 0.62), (-0.16, 0.92), (0.34, 0.74), (0.84, 0.44), (1.28, 0.20)):
        w.ring(c + UP * y * k, UP, r * k, k * 0.44, k * 0.24, max(6, min(13, int(r * k / 5) + 5)), t)


def worker(w, h, f, k, t):
    s = W.unit(np.cross(UP, f)); w.part = "person in a wide hat"; orb(w, h, 25 * k, 12, GOLD, 8); w.ring(h + UP * 20 * k, UP, 32 * k, 9 * k, 34 * k, 12, t); w.ring(h + UP * 34 * k, UP, 17 * k, 21 * k, 16 * k, 9, t)
    for e in (-1, 1):
        w.plate(h + f * 25 * k + s * 9 * e * k, f, UP, (9 * k, 8 * k, 8 * k), RUBY)
    for m in range(4):
        w.ring(h - UP * (38 + 25 * m) * k, UP, (21 + 7 * m) * k, 23 * k, 12 * k, 10, t)
    for e in (-1, 1):
        w.plate(h - UP * 142 * k + s * 14 * e * k + f * 8 * k, UP, f, (22 * k, 14 * k, 40 * k), RUBY if t != RUBY else JADE)


def shift(w):
    w.part = "long lever"; a = np.array([-420.0, -520.0, 690.0]); b = np.array([-300.0, -120.0, 740.0]); w.rod([a, (a + b) / 2, b], 26, 24, 66, RUBY, normal=Z); orb(w, b + W.unit(b - a) * 34, 32, 14, GOLD, 10); w.ring(a, Z, 40, 30, 20, 12, JADE); h = np.array([-440.0, -230.0, 700.0]); worker(w, h, W.unit(np.array([0.5, 0.1, 0.8])), 1.35, JADE); w.rod([h + np.array([30.0, -62, 20]), h + np.array([76.0, -40, 40]), h + np.array([104.0, -10, 44])], 26, 24, 32, JADE, normal=Z); h = np.array([440.0, -230.0, 700.0]); worker(w, h, W.unit(np.array([-0.5, 0.1, 0.8])), 1.35, RUBY); w.part = "drop he carries"; drop(w, h + np.array([-104.0, -70, 40]), 50, W.BLUE); w.part = "person in a wide hat"; w.rod([h + np.array([-26.0, -60, 26]), h + np.array([-58.0, -104, 50])], 24, 22, 32, RUBY, normal=Z)
    w.part = "big watch"; c = np.array([-210.0, -350.0, 780.0]); w.ring(c, Z, 52, 18, 14, 18, GOLD); w.ring(c + UP * 72, Z, 11, 12, 9, 8, GOLD)
    for q in range(12):
        t = math.pi * q / 6; w.plate(c + np.array([math.cos(t), math.sin(t), 0]) * 34, Z, np.array([math.cos(t), math.sin(t), 0]), (6, 9, 11), W.BLUE)
    w.plate(c + np.array([0, 13.0, 0]), Z, UP, (7, 9, 24), RUBY); w.plate(c + np.array([12.0, -3.0, 11]), Z, X, (7, 9, 22), RUBY)
    w.part = "drop over the edge"
    for x, y, z, k in ((0.0, -500.0, 700.0, 52.0), (110.0, -430.0, 740.0, 38.0), (-60.0, -420.0, 760.0, 28.0), (190.0, -530.0, 660.0, 44.0)):
        drop(w, np.array([x, y, z]), k, W.BLUE)
    w.part = "wide funnel"
    for m in range(4):
        w.ring(np.array([60.0, -600.0 - 34 * m, 640.0 - 30 * m]), UP, 290 - 62 * m, 20, 56, 30 - 6 * m, JADE if m % 2 else RUBY)
    w.part = "drum for the thunder"; c = np.array([0, 640.0, 520.0]); g = W.unit(np.array([0, -0.55, 1.0])); w.ring(c, g, 132, 76, 18, 24, RUBY); w.ring(c + g * 46, g, 144, 16, 22, 26, GOLD)
    for m in range(3):
        w.ring(c + g * 42, g, 22 + 40 * m, 10, 36, 8 + 7 * m, W.BLUE)
    w.part = "drum stick"
    for e in (-1, 1):
        a = c + np.array([190.0 * e, 60, 110]); b = c + g * 74 + np.array([50.0 * e, 10, 0]); w.rod([a, (a + b) / 2, b], 14, 14, 52, GOLD, normal=Z); orb(w, b, 22, 10, JADE, 9)


def shelves(w):
    r = np.random.default_rng(6)
    for e in (-1, 1):
        for i in range(5):
            y = 380.0 - 178 * i; k = (15.0, 23.0, 33.0, 45.0, 58.0)[i]; n = (6, 4, 3, 2, 1)[i]
            for j in range(8):
                z = 580.0 - 158 * j; c = np.array([(790.0 + 10 * i) * e, y, z])
                if not 650 < np.linalg.norm(c) < 1010:
                    continue
                w.part = "rain drop"
                for q in range(n):
                    zz = z - 74 + 148 * (q + 0.5) / n; p = np.array([c[0] - 10 * e, y - 62 + k * 0.9, zz])
                    if (i * 7 + j * 3 + q) % 11:
                        drop(w, p, k, (W.BLUE, JADE, W.BLUE, RUBY)[(i + j + q) % 4])
                w.part = "shelf"; w.plate(c - UP * 78, UP, Z, (118, 14, 152), GOLD if i % 2 else RUBY)
    w.part = "heap of cloud"
    for q in range(26):
        a = 0.30 + (math.pi - 0.60) * (q % 9) / 8; z = 260.0 - 330 * (q // 9); R = 850 + 26 * math.sin(q * 2.0); p = np.array([math.cos(a) * R, math.sin(a) * R * 0.94, z]); 
        if np.linalg.norm(p) < 990 and p[1] > 440:
            orb(w, p, 92 + 14 * math.sin(q * 1.3), 40, W.BLUE, 13)


def build(w):
    lightning(w)
    shift(w)
    shelves(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "jagged bolt", "bar of the cage", "ball of light", "person in a wide hat", "long lever", "drop he carries", "big watch", "drop over the edge", "wide funnel", "drum for the thunder", "drum stick", "rain drop", "shelf", "heap of cloud")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Splash", "membrane": "Brollies", "cytoplasm": ("Umbrella", "streams"), "sky": "Itisagoodslide"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Dragonfly", "element": "Mass", "count": 4},
    {"species": "Egret", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
