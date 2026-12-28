"""The toy cupboard, on the night after Christmas, with the door not quite shut."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "capturedanorange"
SEED = 5491
NAME = "They Have Captured an Orange"
DESCRIPTION = "It was at the bottom of a stocking. They surrounded it at a quarter past nine. The core is the orange. It has not said anything. They have tied it up with wool, and they have asked it for its name and its number, and the general has walked all the way round it, which took him some time. There are three hundred of them, and they are all the same man. They have got a cannon that fires peas. The sergeant has only got one leg, and he is the bravest, and he says that it is the biggest one he has ever seen. In the end somebody looked under the wool. It has gone very quiet in the cupboard. There is a smell of holidays. They have written it down as a victory, and every man is going to have a piece, and there is a bit left over for the horse. The moth in the general's hat thinks this is the only war that she has ever liked."
ORIGIN = {
    "maker": "the moth",
    "today": "who lives in the general's hat",
    "needs": "a very big orange with a piece of the peel curled off and the segments showing, wool tied round it with a bow, rows of tin soldiers with tall hats and guns standing on shelves that go away from you, a fort with battlements and a flag, a cannon with wheels and peas in the air, a general on a horse with a feather in his hat, a sergeant with one leg and a crutch made of a match, a spinning top, a kite with a tail, marbles, a wooden brick with an A on it, a domino, a moon through the crack of the door, and a moth",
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
def orange(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]); d0 = f(0.34, 0.24); s0 = W.unit(np.cross(UP, d0)); u0 = np.cross(d0, s0); hole = lambda d: math.acos(max(-1, min(1, float(d @ d0)))) < 0.60
    w.part = "segment of the orange"; n = 9
    for q in range(n):
        a = 2 * math.pi * q / n; o = s0 * math.cos(a) + u0 * math.sin(a); t = np.cross(d0, o)
        for m in range(4):
            r = 60 + 58 * m; d = W.unit(d0 * 500 + o * r); w.plate(d * 482, d, o, (2 * r * math.tan(math.pi / n) - 17, 26, 54), RUBY if q % 2 else GOLD)
        for m in range(5):
            r = 48 + 50 * m; d = W.unit(d0 * 500 + (o * math.cos(math.pi / n) + t * math.sin(math.pi / n)) * r); w.plate(d * 496, d, W.unit(o * math.cos(math.pi / n) + t * math.sin(math.pi / n)), (10, 22, 47), W.BLUE)
    w.part = "white edge of the peel"
    for q in range(26):
        a = 2 * math.pi * q / 26; o = s0 * math.cos(a) + u0 * math.sin(a); d = W.unit(d0 * math.cos(0.60) + o * math.sin(0.60)); w.plate(d * 506, W.unit(d + o * 0.7), np.cross(d, o), (34, 20, 64), W.BLUE)
    w.part = "peel curled off"; P = []
    for q in range(17):
        t = q / 16; a = 0.8 + 5.2 * t; c = d0 * (560 + 170 * t) + s0 * (190 + 60 * t) - u0 * (150 + 230 * t); P.append(c + (s0 * math.cos(a) + u0 * math.sin(a)) * (86 - 20 * t))
    for k in range(16):
        p = (P[k] + P[k + 1]) / 2; g = P[k + 1] - P[k]; nn = W.unit(np.cross(g, d0)); w.plate(p, nn, g, (112 - 50 * k / 16, 13, np.linalg.norm(g) - 3), GOLD); w.plate(p + nn * 15, nn, g, (92 - 44 * k / 16, 10, np.linalg.norm(g) - 8), W.BLUE)
    w.part = "wool tied round it"
    for g, m in ((W.unit(np.array([0.25, 1.0, 0.1])), 0), (W.unit(np.array([1.0, 0.18, 0.05])), 1)):
        x = W.unit(np.cross(g, Z)); y = np.cross(g, x)
        for k in (-1, 1):
            for q in range(40):
                a = 2 * math.pi * (q + 0.5 * m) / 40; d = x * math.cos(a) + y * math.sin(a); p = d * 536 + g * (24 * k - 90 * (m == 0) - 230 * m)
                if not (hole(W.unit(p)) and p[2] > 0):
                    w.plate(p * 536 / np.linalg.norm(p), W.unit(p), W.unit(np.cross(g, d) + g * 0.16 * (-1) ** q), (21, 21, 78), JADE)
    w.part = "bow in the wool"; c = f(-0.44, -0.20) * 576
    for e in (-1, 1):
        w.rod([c, c + np.array([76.0 * e, 60, 20]), c + np.array([126.0 * e, 26, 20]), c + np.array([84.0 * e, -16, 14]), c + np.array([10.0 * e, 0, 14])], 23, 21, 32, JADE, normal=Z); w.rod([c + np.array([6.0 * e, -10, 10]), c + np.array([50.0 * e, -84, 16]), c + np.array([40.0 * e, -150, 10])], 21, 21, 34, JADE, normal=Z)
    w.part = "navel of the orange"; w.ring(UP * 512, UP, 48, 14, 30, 9, JADE); w.part = "peel with dimples"
    for i in range(330):
        v = 1 - 2 * (i + 0.5) / 330; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if not hole(d):
            w.plate(d * 490, d, W.unit(np.cross(d, UP) + 0.01 * X), (74, 19, 76), GOLD)


def soldier(w, c, f, k, T):
    s = W.unit(np.cross(UP, f)); w.plate(c + UP * 22 * k, f, UP, (24 * k, 16 * k, 44 * k), W.BLUE); w.plate(c + UP * 68 * k, f, UP, (36 * k, 22 * k, 46 * k), T); w.plate(c + UP * 68 * k + f * 14 * k, f, UP, (8 * k, 7, 44 * k), W.BLUE); w.plate(c + UP * 104 * k, f, UP, (22 * k, 20 * k, 22 * k), GOLD); w.plate(c + UP * 138 * k, f, UP, (32 * k, 28 * k, 44 * k), JADE if T == RUBY else RUBY); w.rod([c + s * 28 * k + UP * 40 * k, c + s * 28 * k + UP * 160 * k], 7, 7, 60 * k, W.BLUE, normal=f)


def cupboard(w):
    for lv, y in enumerate((-640.0, -290.0, 60.0, 410.0)):
        for e in (-1, 1):
            for k in range(6):
                z = 520.0 - 190 * k; p = np.array([810.0 * e, y, z])
                if 650 < np.linalg.norm(p) < 1080:
                    w.part = "shelf"; w.plate(p, UP, Z, (210, 22, 184), GOLD if k % 2 else RUBY); w.part = "tin soldier"
                    for q in range(2):
                        c = p + UP * 15 + np.array([-44.0 * e, 0, 46 - 92 * q])
                        if np.linalg.norm(c + UP * 150) < 1060 and np.linalg.norm(c) > 660:
                            soldier(w, c, W.unit(np.array([-e, 0, 0.6])), 1.05, RUBY if lv % 2 else JADE)
    w.part = "back of the cupboard"
    for q in range(7):
        for m in range(6):
            p = np.array([-570.0 + 190 * q, -500.0 + 200 * m, -780.0])
            if np.linalg.norm(p) < 1090:
                w.plate(p, Z, UP, (184, 14, 194), JADE if (q + m) % 2 else W.BLUE)


def army(w):
    w.part = "cannon"; c = np.array([500.0, -470.0, 700.0]); g = W.unit(np.array([-0.55, 0.62, 0.1]))
    for m in range(5):
        w.ring(c + g * (46 * m - 60), g, (56, 50, 45, 41, 48)[m], 43, 22, (13, 12, 11, 11, 11)[m], JADE if m % 2 else GOLD)
    orb(w, c - g * 110, 28, 14, GOLD, 10); w.part = "wheel of the cannon"; a = W.unit(np.cross(g, UP)); a = a if a[2] > 0 else -a; h = c - g * 40 - UP * 46 + a * 72; w.ring(h, a, 86, 24, 18, 17, RUBY); x = W.unit(np.cross(UP, a)); y = np.cross(a, x)
    for m in range(4):
        b = math.pi * m / 4; w.plate(h, a, x * math.cos(b) + y * math.sin(b), (13, 13, 146), RUBY)
    w.part = "pea in the air"
    for q in range(9):
        t = q / 8; orb(w, c + g * (170 + 330 * t) + np.array([-60.0 * t, -190 * t * t, 10 * (q % 3)]), 17, 7, JADE, 9)
    w.part = "horse of the general"; c = np.array([-520.0, 430.0, 640.0]); orb(w, c, np.array([100, 56, 46]), 40, W.BLUE, 13); w.rod([c + np.array([70.0, 30, 6]), c + np.array([124.0, 96, 10]), c + np.array([130.0, 130, 12])], 48, 40, 34, W.BLUE, normal=Z); h = c + np.array([158.0, 132, 14]); w.rod([h - X * 30, h + np.array([54.0, -26, 0])], 44, 34, 30, W.BLUE, normal=Z); w.ring(h + np.array([-6.0, 12, 26]), Z, 6, 8, 9, 7, RUBY)
    for x, x2, y2 in ((-70.0, -96.0, -150.0), (-50.0, -40.0, -150.0), (56.0, 66.0, -150.0), (76.0, 140.0, -100.0)):
        w.rod([c + np.array([x, -30, 8]), c + np.array([(x + x2) / 2 + 14, -90, 8]), c + np.array([x2, y2, 8])], 22, 22, 36, W.BLUE, normal=Z)
    w.rod([c + np.array([-96.0, 20, 0]), c + np.array([-140.0, 10, 0]), c + np.array([-160.0, -60, 0])], 24, 18, 34, RUBY, normal=Z); w.part = "general"
    for m in range(3):
        w.ring(c + UP * (66 + 28 * m), UP, 34 + 2 * m, 26, 13, 9, RUBY)
    h = c + UP * 164; w.ring(h + np.array([12.0, 4, 30]), Z, 5, 7, 8, 6, JADE); w.rod([h + np.array([-4.0, -14, 32]), h + np.array([42.0, -10, 26])], 11, 11, 24, W.BLUE, normal=Z); orb(w, h, np.array([33, 35, 32]), 18, GOLD, 10); w.part = "hat with a feather"
    for q in range(7):
        a = math.pi * q / 6; w.plate(h + np.array([math.cos(a) * 58, 30 + 34 * math.sin(a), 0]), Z, W.unit(np.array([-math.sin(a), math.cos(a) * 0.6, 0]) + X * 0.01), (31, 26, 32), JADE)
    w.rod([h + UP * 66, h + np.array([-30.0, 120, 0]), h + np.array([-90.0, 130, 0])], 26, 8, 32, RUBY, normal=Z); w.part = "sword"; w.rod([c + np.array([50.0, 130, 34]), c + np.array([170.0, 250, 40])], 11, 9, 54, W.BLUE, normal=Z); w.part = "sergeant with one leg"; c = np.array([-430.0, -560.0, 720.0]); w.plate(c + np.array([-16.0, 50, 0]), Z, UP, (34, 30, 98), W.BLUE)
    for m in range(3):
        w.ring(c + UP * (118 + 34 * m), UP, 44 + 2 * m, 32, 14, 11, RUBY)
    h = c + UP * 236
    for e in (-1, 1):
        w.ring(h + np.array([15.0 * e, 6, 38]), Z, 6, 8, 10, 7, JADE)
    w.rod([h + np.array([-30.0, -14, 38]), h + np.array([0, -8.0, 42]), h + np.array([30.0, -14, 38])], 13, 11, 28, RUBY, normal=Z); orb(w, h, np.array([38, 42, 38]), 22, GOLD, 10)
    for m in range(3):
        w.ring(h + UP * (44 + 27 * m), UP, 38, 25, 14, 10, JADE)
    w.part = "crutch made of a match"; w.rod([c + np.array([74.0, 0, 20]), c + np.array([60.0, 190, 20])], 19, 19, 48, GOLD, normal=Z); orb(w, c + np.array([58.0, 210, 20]), 22, 11, RUBY, 9)


def toys(w):
    w.part = "tower of the fort"; b = np.array([610.0, 330.0, 590.0])
    for e in (-1, 1):
        for m in range(4):
            w.ring(b + np.array([96.0 * e, 44.0 * m - 66, 0]), UP, 44, 41, 14, 10, JADE if m % 2 else GOLD)
        for q in range(5):
            a = 2 * math.pi * q / 5; w.plate(b + np.array([96.0 * e + 44 * math.cos(a), 106, 44 * math.sin(a)]), np.array([math.cos(a), 0, math.sin(a)]), UP, (24, 14, 28), GOLD)
    w.part = "gate of the fort"
    for q in range(5):
        w.plate(b + np.array([-40.0 + 20 * q, -40.0, 20]), Z, UP, (16, 14, 96), RUBY)
    for q in range(4):
        w.plate(b + np.array([-42.0 + 28 * q, 34.0 + 14 * (q % 2), 10]), Z, UP, (25, 24, 42), GOLD)
    w.part = "flag of the fort"; w.rod([b + np.array([96.0, 130, 0]), b + np.array([96.0, 250, 0])], 9, 9, 40, W.BLUE, normal=Z)
    for m in range(3):
        w.plate(b + np.array([72.0 - 34 * m, 226 - 6 * m, 6 * (-1) ** m]), Z, X, (46 - 8 * m, 8, 31), RUBY)
    w.part = "spinning top"; c = np.array([110.0, -640.0, 700.0]); g = W.unit(np.array([0.25, 1.0, 0.1]))
    for m in range(6):
        w.ring(c + g * (27 * m - 60), g, (14, 46, 74, 66, 36, 12)[m], 24, 14, (6, 11, 15, 14, 9, 6)[m], (GOLD, RUBY, W.BLUE, JADE, RUBY, GOLD)[m])
    w.part = "brick with an A on it"; c = np.array([-690.0, -300.0, 580.0]); g = W.unit(np.array([0.4, 0.1, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); write_(w, "A", c + g * 78, g, u, 17, 11, RUBY)
    for n, a in ((g, u), (s, u), (-s, u), (u, g), (-u, g)):
        w.plate(c + n * 64, n, a, (118, 13, 118), GOLD if n is not g else W.BLUE)
    w.part = "domino"; c = np.array([-150.0, -590.0, 750.0]); g = W.unit(np.array([0.1, 0.6, 1.0])); s = W.unit(np.cross(UP, g) + g * 0.0); u = np.cross(g, s)
    for x, y in ((-24, 62), (24, 30), (0, 46), (-24, -30), (24, -62), (-24, -62), (24, -30)):
        w.ring(c + s * x + u * y + g * 13, g, 6, 8, 8, 7, W.BLUE)
    w.plate(c, g, u, (88, 14, 180), RUBY); w.part = "marble"
    for x, y, z, R, T in ((300.0, -640.0, 730.0, 36, JADE), (380.0, -650.0, 690.0, 27, RUBY), (-290.0, -650.0, 720.0, 30, GOLD)):
        orb(w, np.array([x, y, z]), R, 18, T, 10)
    w.part = "kite with a tail"; c = np.array([250.0, 700.0, 590.0]); d = W.unit(np.array([-0.4, 1.0, 0]))
    for e in (-1, 1):
        for k, L in ((1, 60), (-1, 96)):
            w.plate(c + d * k * L / 2 + np.cross(Z, d) * e * 32, W.unit(Z + np.cross(Z, d) * 0.3 * e), W.unit(d * k - np.cross(Z, d) * e * 0.5), (54, 8, L), RUBY if e * k > 0 else JADE)
    for q in range(6):
        w.plate(c - d * (120 + 34 * q) + X * 20 * math.sin(q), Z, W.unit(X + UP * 0.4 * (-1) ** q), (17, 8, 44), GOLD if q % 2 else W.BLUE)
    w.part = "moon through the crack of the door"; orb(w, np.array([-90.0, 860.0, 330.0]), 62, 34, W.BLUE, 13); w.part = "moth"; c = np.array([-280.0, 700.0, 620.0]); w.rod([c - UP * 44, c + UP * 36], 19, 19, 27, RUBY, normal=Z)
    for e in (-1, 1):
        for k, (y, L, a) in enumerate(((20.0, 104, 0.35), (-16.0, 70, -0.5))):
            for m in range(3):
                w.plate(c + np.array([e * (22 + L * 0.5 * math.cos(a)), y + L * 0.5 * math.sin(a) + 21 * (m - 1), 4]), W.unit(Z + X * 0.4 * e), W.unit(np.array([e * math.cos(a), math.sin(a), 0])), (19, 8, L - 14 * abs(m - 1)), W.BLUE if m != 1 else GOLD)


def build(w):
    orange(w)
    army(w)
    toys(w)
    cupboard(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "segment of the orange", "white edge of the peel", "peel curled off", "wool tied round it", "bow in the wool", "navel of the orange", "peel with dimples", "shelf", "tin soldier", "back of the cupboard", "cannon", "wheel of the cannon", "pea in the air", "horse of the general", "general", "hat with a feather", "sword", "sergeant with one leg", "crutch made of a match", "tower of the fort", "gate of the fort", "flag of the fort", "spinning top", "brick with an A on it", "domino", "marble", "kite with a tail", "moon through the crack of the door", "moth")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Toytrain", "membrane": "Isthisoneanybodys", "cytoplasm": ("Pip", "whorl"), "sky": "Nowherefast"}
FLORA = [
    {"species": "Lemon", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
