"""The inside of an old mattress, in a back bedroom, with the relations coming on Saturday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "mattressinside"
SEED = 5424
NAME = "He Never Did Trust the Bank"
DESCRIPTION = "He told everybody. He said it every Christmas. He said, I would no more put it in a bank than I would put it in the sea, and they all said yes, uncle. The core is what he has got. It is eleven thousand and forty pounds, and some of it is so old that you would have to ask a museum. It has rolled down to the dip in the middle where he sleeps, and it has gone round, with the string on. It is like sleeping on a turnip. He would not have it any other way. There are rows and rows of springs, and one of them has gone, and that one says a note at ten past two when he turns over. A mouse lives between C and D. She has gone in to a fifty for the winter, and she has papered the hall in tens. He has had a feel through the slit this evening, up to the elbow, to see was it still there. It is. He has told the bank manager that he sleeps very well."
ORIGIN = {
    "maker": "uncle",
    "today": "up to the elbow",
    "needs": "rows of tall springs going away in the dark, one that has come undone and one that is bent, striped cloth above with a dip in it and buttons, striped cloth below, a great round bundle of bank notes with string and a knot, notes on the floor, a mouse in a nest of notes, a hand coming in at a slit with the stitches undone, gold coins in a sock, a tin box, a key on a ribbon, a photograph of a lady, horse hair, a feather, a lost marble, a spider, a pencil list, and dust",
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
def note(w, c, n, a, T, k=1.0, U=RUBY):
    """One bank note: the paper, a line round it, a head and a number."""
    n = W.unit(n); a = W.unit(a - n * (a @ n)); b = np.cross(n, a); w.plate(c, n, a, (92 * k, 8, 176 * k), T); w.ring(c + n * 9 + a * 48 * k, n, 23 * k, 7, 12 * k, 9, U)
    for e in (-1, 1):
        w.plate(c + n * 9 - a * 26 * k + b * 18 * e * k, n, a, (9 * k, 6, 70 * k), U)


def bundle(w):
    w.part = "string round the money"
    for ax in (W.unit(np.array([1.0, 0.25, 0.10])), W.unit(np.array([-0.25, 1.0, 0.12]))):
        w.ring(np.zeros(3), ax, 528, 34, 26, 56, RUBY)
    k = np.array([0, 0, 545.0]); w.part = "knot"; orb(w, k, 50, 22, RUBY, 14)
    for e in (-1, 1):
        w.rod([k, k + np.array([100.0 * e, 70, 30]), k + np.array([190.0 * e, 40, 20]), k + np.array([110.0 * e, -20, 20]), k], 24, 18, 44, RUBY, normal=Z); w.rod([k, k + np.array([60.0 * e, -90, 20]), k + np.array([110.0 * e, -190, -30])], 22, 16, 44, RUBY, normal=Z)
    w.part = "bundle of money"; r = np.random.default_rng(1104); N = 330
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); g = np.cross(d, UP + 0.6 * X * math.sin(2 * i)); g = W.unit(g + 0.4 * np.cross(d, r.normal(size=3))); T = JADE if r.random() < 0.62 else GOLD if r.random() < 0.6 else W.BLUE; b = np.cross(d, g); p = d * (488 + 12 * r.random())
        w.plate(p, W.unit(d + 0.16 * r.normal(size=3)), g, (50, 12, 108), T); w.plate(p + d * 12 + g * 26, d, g, (20, 9, 20), W.BLUE if T != W.BLUE else JADE)


def spring(w, x, z, lean=0.0, y0=-560.0, y1=560.0, turns=8, T=W.BLUE, open_=0.0):
    P = []
    for t in np.linspace(0, 1, turns * 11 + 1):
        a = 2 * math.pi * turns * t; R = 92 - 34 * math.sin(math.pi * t) + open_ * t * 60; P.append(np.array([x + R * math.cos(a) + lean * math.sin(math.pi * t), y0 + (y1 - y0) * t, z + R * math.sin(a)]))
    for i in range(len(P) - 1):
        p = (P[i] + P[i + 1]) / 2
        if 560 < np.linalg.norm(p) < 1105:
            g = P[i + 1] - P[i]; w.plate(p, UP, g, (17, 19, np.linalg.norm(g) - 2), T)


def cloth(w):
    w.part = "spring"
    for e in (-1, 1):
        for k in range(6):
            spring(w, 640.0 * e, 560.0 - 205 * k, T=W.BLUE)
        for k in range(4):
            spring(w, 875.0 * e, 360.0 - 205 * k, T=JADE)
    for x in (-330.0, 0.0, 330.0):
        spring(w, x, -600.0)
    w.part = "spring that has gone"; spring(w, -390.0, 760.0, lean=60.0, y1=60.0, turns=4, T=GOLD, open_=1.0); w.part = "striped cloth above"
    for x in range(-9, 10):
        for k in range(10):
            z = 720.0 - 108 * k; q = 98.0 * x; dip = 150 * math.exp(-(q / 300) ** 2 - ((z - 100) / 420) ** 2); p = np.array([q, 700 - 0.00012 * q * q - dip, z])
            if 560 < np.linalg.norm(p) < 1118:
                s = 2 * dip * q / 300 ** 2; w.plate(p, W.unit(np.array([-s, 1.0, 2 * dip * (z - 100) / 420 ** 2 * -1])), Z, (93, 18, 104), (RUBY, W.BLUE, JADE, W.BLUE)[x % 4])
    w.part = "striped cloth below"
    for x in range(-9, 10):
        for k in range(11):
            p = np.array([98.0 * x, -650 + 0.00010 * (98 * x) ** 2, 800.0 - 108 * k])
            if np.linalg.norm(p) < 1118:
                w.plate(p, UP, Z, (93, 18, 104), (RUBY, W.BLUE, JADE, W.BLUE)[x % 4])
    w.part = "button of the mattress"
    for x in (-490.0, 490.0):
        for z in (560.0, 160.0, -240.0):
            c = np.array([x, 652.0, z]); w.ring(c, UP, 30, 20, 26, 10, GOLD); w.rod([c, np.array([x, 200.0, z])], 6, 6, 60, GOLD, normal=Z)


def secrets(w):
    r = np.random.default_rng(40); w.part = "note on the floor"
    for i, (x, z) in enumerate(((-210.0, 850.0), (30.0, 800.0), (250.0, 860.0), (440.0, 760.0), (-480.0, 640.0), (130.0, 660.0), (-140.0, 700.0))):
        note(w, np.array([x, -622.0 + 8 * (i % 2), z]), UP + 0.12 * r.normal(size=3) + 0.35 * Z, np.array([math.cos(1.9 * i), 0, math.sin(1.9 * i)]), (GOLD, JADE, W.BLUE)[i % 3], 0.9)
    w.part = "mouse in a nest of notes"; c = np.array([500.0, -530.0, 700.0])
    for q in range(14):
        a = 2 * math.pi * q / 14; o = np.array([math.cos(a), 0, math.sin(a)]); w.plate(c + o * 124 - UP * (40 - 10 * (q % 2)), W.unit(o + UP * 0.7), W.unit(np.array([-o[2], 0.2 * (-1) ** q, o[0]])), (70, 9, 96), JADE if q % 2 else GOLD)
    orb(w, c, np.array([76, 54, 60]), 38, W.BLUE, 13); h = c + np.array([-62.0, 40, 34]); orb(w, h, 41, 24, W.BLUE, 11); w.plate(h + np.array([-26.0, -8, 38]), Z, UP, (13, 12, 13), RUBY)
    for e in (-1, 1):
        w.ring(h + np.array([26.0 * e, 44, 4]), W.unit(Z + X * 0.2), 17, 10, 17, 9, RUBY); w.plate(h + np.array([-8.0 + 15 * e, 12, 40]), Z, UP, (9, 8, 12), RUBY)
    w.part = "hand in at the slit"; a = np.array([-420.0, 760.0, 560.0]); b = np.array([-330.0, 430.0, 640.0]); g = W.unit(b - a); n = W.unit(Z - g * g[2]); s = np.cross(n, g)
    for m in range(5):
        w.ring(a + g * 62 * m, g, 76 - 5 * m, 58, 26, 15, GOLD if m > 1 else RUBY)
    for x in range(-2, 3):
        w.plate(b + g * 40 + s * 34 * x, W.unit(n + s * 0.1 * x), g, (32, 54, 104), GOLD)
    for q in range(4):
        P = b + g * 96 + s * 42 * (q - 1.5); L = (104, 130, 126, 96)[q]; w.rod([P, P + g * L * 0.6 + n * 20 + s * 14 * (q - 1.5), P + g * L * 1.0 + s * 26 * (q - 1.5) + n * 4], 34, 33, 36, GOLD, normal=n)
    P = b + g * 20 + s * 84; w.rod([P, P + s * 66 + g * 40, P + s * 84 + g * 110], 38, 36, 38, GOLD, normal=n); w.part = "slit with the stitches undone"
    for q in range(12):
        t = 2 * math.pi * q / 12; w.plate(np.array([-425 + 170 * math.cos(t), 676.0, 555 + 110 * math.sin(t)]), W.unit(UP + 0.4 * np.array([math.cos(t), 0, math.sin(t)])), W.unit(np.array([math.cos(t), -0.6, math.sin(t)])), (10, 9, 62), GOLD)
    w.part = "sock full of gold"; c = np.array([-690.0, -470.0, 660.0])
    for m in range(6):
        w.ring(c + np.array([12.0 * m, 34.0 * m, 0]), W.unit(UP + X * 0.3), 60 - 2 * m + 12 * (m == 5), 32, 15, 14, RUBY if m % 2 else W.BLUE)
    orb(w, c + np.array([-36.0, -44, 26]), np.array([84, 52, 60]), 34, RUBY, 13)
    for q in range(9):
        w.ring(c + np.array([140.0 + 34 * (q % 3), -90 + 16 * (q // 3), 60 + 30 * (q % 2)]), W.unit(UP + 0.4 * r.normal(size=3)), 17, 9, 20, 8, GOLD)
    w.part = "tin box and a key"; c = np.array([760.0, -520.0, 440.0]); w.plate(c, UP, W.unit(X - Z * 0.4), (120, 80, 170), JADE); w.plate(c + UP * 48, UP, W.unit(X - Z * 0.4), (128, 16, 178), GOLD); k = c + np.array([-30.0, 10, 90]); w.ring(k, W.unit(Z + X * 0.2), 24, 11, 12, 11, GOLD); w.plate(k - UP * 66, Z, UP, (13, 11, 82), GOLD); w.plate(k + np.array([16.0, -98, 0]), Z, X, (12, 11, 28), GOLD); w.part = "photograph of a lady"; c = np.array([330.0, 420.0, 700.0]); f = W.unit(np.array([-0.3, -0.1, 1.0])); s = W.unit(np.cross(UP, f)); w.plate(c, f, UP, (130, 9, 168), W.BLUE); w.plate(c + f * 9 - UP * 44, f, UP, (76, 9, 56), RUBY); w.ring(c + f * 10 + UP * 18, f, 17, 9, 32, 10, GOLD); w.ring(c + f * 10 + UP * 34, f, 38, 8, 14, 13, RUBY); w.part = "horse hair"
    for q in range(26):
        e = 1 if q % 2 else -1; c = np.array([r.uniform(420, 860) * e, r.uniform(-520, 560), r.uniform(120, 660)])
        if np.linalg.norm(c) < 1040:
            a0 = r.uniform(0, 6); w.rod([c + np.array([46 * math.cos(a0 + t), 46 * math.sin(a0 + t), 14 * t]) for t in np.linspace(0, r.uniform(2.5, 5.5), 8)], 6, 6, 24, RUBY, normal=Z)
    w.part = "feather"; c = np.array([-120.0, 520.0, 760.0]); g = W.unit(np.array([1.0, 0.25, 0.1])); s = W.unit(np.cross(Z, g)); w.rod([c, c + g * 190], 7, 7, 40, W.BLUE, normal=Z)
    for m in range(8):
        for e in (-1, 1):
            w.plate(c + g * (44 + 19 * m) + s * 22 * e, Z, W.unit(s * e + g * 0.6), (16, 6, 46 - 3 * abs(m - 3)), W.BLUE)


def build(w):
    bundle(w)
    secrets(w)
    cloth(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "string round the money", "knot", "bundle of money", "spring", "spring that has gone", "striped cloth above", "striped cloth below", "button of the mattress", "note on the floor", "mouse in a nest of notes", "hand in at the slit", "slit with the stitches undone", "sock full of gold", "tin box and a key", "photograph of a lady", "horse hair", "feather")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windings", "membrane": "Twentymattresses", "cytoplasm": ("Coin", "layers"), "sky": "Nowherefast"}
FLORA = [
    {"species": "CottonGrass", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.65},
    {"species": "Barley", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
