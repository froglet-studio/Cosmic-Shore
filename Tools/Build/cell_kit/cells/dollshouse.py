"""The inside of a doll's house, on a landing, on the wet Saturday when somebody opens the front."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, seen, line

KEY = "dollshouse"
SEED = 5403
NAME = "The Lady Upstairs Has Lost an Arm"
DESCRIPTION = "They have all sat very still since the last time. That is their job. He is in the kitchen with his plaster ham, and the baby is in the bath with his hat on, and the lady is upstairs, in bed, and she has lost an arm, and she is being good about it. Then there is a click, and the whole of the front of the house goes away, and there is an eye. It is as big as a sofa. Nobody screams. The core is her. She is six. She has got jam on, and she has a plaster on her nose. She has come about the arm. She found it in the hoover bag, and she has got it between two fingers, and she is holding her breath so that she does not knock over the piano. In the kitchen, at the small table, a real mouse has sat down in one of the chairs. She has seen it, and it has seen her, and they have both decided not to say."
ORIGIN = {
    "maker": "somebody's grandfather, over one winter",
    "today": "a rainy day",
    "needs": "a girl's face as big as a house with a fringe and two plaits and a plaster on her nose, a hand holding a very small arm, rooms on both sides with their floors and wall paper, a lady in a bed with one arm, a baby in a bath with his hat on, a cook with a ham on a table, a real mouse sitting on a chair, a piano, a grandfather clock, a stair that goes up through the middle, a lamp made of a bead, a stove with a pan on it, a stamp in a frame for a picture, a cotton reel for a stool, a rug, a bird cage, a cat made of wood, a front door with a wreath, roof tiles, a chimney, and rain on the window behind her",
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
def girl(w):
    N = 560
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); hair = d[2] < 0.12 or v > 0.60 or abs(d[0]) > 0.74 + 0.10 * max(0, -v); w.part = "hair of the girl" if hair else "face of the girl"; g = W.unit(np.array([0.0, 1.0, 0.0]) - d * d[1]) if abs(v) < 0.98 else X; w.plate(d * (506 if hair else 490), d, g, (46, 15, 62), GOLD if hair else W.BLUE)
    w.part = "fringe"
    for q in range(19):
        t = q / 9 - 1; b = 1.02 * t; L = 0.50 - 0.08 * abs(math.sin(4 * q))
        for m in range(3):
            h = 0.86 - 0.17 * m; d = np.array([math.sin(b) * math.cos(h), math.sin(h), math.cos(b) * math.cos(h)]); w.plate(d * 526, d, W.unit(UP - d * d[1] + X * 0.12 * math.sin(3 * q)), (50 * math.cos(h) + 3, 18, 80), GOLD)
    w.part = "eye of the girl"
    for e in (-1, 1):
        d = W.unit(np.array([0.40 * e, 0.13, 0.90])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 512; w.ring(c, d, 98, 20, 30, 24, W.BLUE); w.ring(c + d * 4, d, 66, 40, 20, 18, JADE); w.plate(c + d * 8, d, u, (62, 16, 62), RUBY); w.plate(c + d * 20 + u * 20 - s * 16, d, u, (22, 9, 24), W.BLUE); w.part = "eye lash of the girl"
        for q in range(7):
            b = math.pi * (0.16 + 0.68 * q / 6); o = s * math.cos(b) + u * math.sin(b); w.plate(c + o * 128 + d * 20, W.unit(d - o * 0.3), o, (11, 9, 38), RUBY)
        w.part = "eye of the girl"
    w.part = "nose of the girl"; orb(w, np.array([0, -70.0, 538.0]), np.array([62, 52, 52]), 28, GOLD, 13); w.part = "plaster on her nose"; w.plate(np.array([0, -38.0, 600.0]), W.unit(Z + UP * 0.45), W.unit(X + UP * 0.18), (40, 13, 130), RUBY); w.part = "mouth of the girl"
    for q in range(9):
        t = q / 4 - 1; d = W.unit(np.array([0.30 * t, -0.46 + 0.11 * t * t, 0.86])); w.plate(d * 526, d, W.unit(X + UP * 0.7 * t), (38, 18, 38), RUBY)
    w.part = "jam"
    for x, y in ((0.42, -0.34), (0.47, -0.40), (0.40, -0.46), (-0.43, -0.42)):
        d = W.unit(np.array([x, y, 0.86])); w.plate(d * 512, d, W.unit(UP + X * y), (24, 10, 30), RUBY)
    for e in (-1, 1):
        w.part = "plait"; P = W.resample(np.array([[480.0 * e, -130.0, 60.0], [545.0 * e, -300.0, 150.0], [500.0 * e, -470.0, 230.0]]), 50)
        for i, p in enumerate(P):
            for m in (-1, 1):
                w.plate(p + X * 30 * m + Z * 10 * (-1) ** i, W.unit(Z + X * 0.3 * m), W.unit(UP + X * 0.9 * m), (44, 40, 66), GOLD)
        w.part = "ribbon"; p = P[-1] - UP * 46
        for m in (-1, 1):
            for q in range(2):
                w.plate(p + X * (34 + 34 * q) * m + UP * (10 + 8 * q), Z, W.unit(X + UP * 0.35 * m), (36 + 24 * q, 13, 33), RUBY)
        w.plate(p, Z, UP, (26, 24, 26), JADE)


ROOMS = [(e, y) for e in (-1, 1) for y in (-560.0, -190.0, 180.0)]


def house(w):
    """Three rooms on each side, a floor to each, open to you and to her, with a stair on one side."""
    w.part = "floor of a room"
    for e in (-1, 1):
        for y in (-560.0, -190.0, 180.0, 540.0):
            for x in range(5):
                for z in range(6):
                    p = np.array([(590.0 + 78 * x) * e, y, 620.0 - 78 * z])
                    if np.linalg.norm(p) < 1115:
                        w.plate(p, UP, Z, (73, 22, 73), (GOLD if (x + z) % 2 else W.BLUE) if y == -560.0 else W.BLUE if y < 500 else RUBY)
    w.part = "wall paper"
    for i, (e, y) in enumerate(ROOMS):
        for x in range(5):
            for m in range(5):
                p = np.array([(590.0 + 78 * x) * e, y + 46 + 69 * m, 172.0])
                if 575 < np.linalg.norm(p) < 1115:
                    w.plate(p, Z, UP, (73, 16, 64), (JADE, RUBY, JADE)[i % 3] if x % 2 else W.BLUE)
    w.part = "side of the house"
    for e in (-1, 1):
        for y in range(15):
            for z in range(6):
                p = np.array([975.0 * e, -524.0 + 74 * y, 230.0 + 78 * z]); 
                if np.linalg.norm(p) < 1115 and (y + 1) % 5:
                    w.plate(p, X, Z, (68, 20, 73), JADE)
    w.part = "roof tile"
    for k in range(6):
        for q in range(-8, 9):
            p = np.array([82.0 * (q + 0.5 * (k % 2)), 610.0 + 52 * k, 420.0 - 80 * k])
            if np.linalg.norm(p) < 1115 and abs(p[0]) < 700 - 30 * k:
                w.plate(p, W.unit(UP + Z * 0.7), X, (76, 17, 77), RUBY if (q + k) % 4 else GOLD)
    w.part = "stair"
    for q in range(9):
        w.plate(np.array([-330.0 + 80 * q, -690.0 + 0 * q, 560.0 + 0 * q]) + np.array([0, 26.0 * q, -20.0 * q]) if False else np.array([-300.0 + 75 * q, -720.0 + 22 * q, 500.0]), UP, Z, (73, 20, 170), W.BLUE if q % 2 else GOLD)
        w.plate(np.array([-300.0 + 75 * q, -660.0 + 22 * q, 590.0]), Z, UP, (13, 13, 96), JADE)
    w.rod([np.array([-330.0, -615.0, 590.0]), np.array([330.0, -422.0, 590.0])], 20, 20, 70, RUBY, normal=Z)


def upstairs(w):
    f = Z; w.part = "bed"; c = np.array([740.0, 232.0, 400.0]); w.plate(c, UP, Z, (150, 34, 250), W.BLUE); w.plate(c + UP * 34 + Z * 40, UP, Z, (146, 26, 160), RUBY); w.plate(c + UP * 74 - Z * 134, Z, UP, (156, 18, 170), GOLD); w.plate(c + UP * 36 - Z * 82, UP, X, (56, 24, 110), W.BLUE); w.part = "lady with one arm"; h = c + np.array([0, 92.0, -66.0]); orb(w, h, 40, 24, W.BLUE, 10); w.ring(h + UP * 34, UP, 30, 26, 14, 10, GOLD)
    for e in (-1, 1):
        w.plate(h + np.array([14.0 * e, 6, 41]), Z, UP, (8, 7, 11), RUBY)
    w.plate(c + np.array([0, 64.0, -20]), W.unit(UP + Z * 0.6), Z, (64, 26, 58), JADE); w.rod([c + np.array([-36.0, 70, -20]), c + np.array([-62.0, 62, 60])], 17, 17, 40, W.BLUE, normal=UP); w.part = "baby in the bath"; c = np.array([720.0, -140.0, 420.0])
    for q in range(3):
        for i in range(16):
            b = math.tau * i / 16; o = np.array([math.cos(b) * (92 + 10 * q), 0, math.sin(b) * (62 + 8 * q)]); w.plate(c + o + UP * (30 * q - 14), W.unit(o), W.unit(np.array([-math.sin(b) * 92, 0, math.cos(b) * 62])), (28, 13, 32), JADE if q == 2 else W.BLUE)
    h = c + np.array([-20.0, 94, 0]); orb(w, h, 40, 24, W.BLUE, 10); w.plate(h + UP * 38, UP, X, (92, 11, 92), GOLD); w.ring(h + UP * 58, UP, 28, 32, 12, 10, GOLD)
    for e in (-1, 1):
        w.plate(h + np.array([14.0 * e, 4, 41]), Z, UP, (8, 7, 11), RUBY)
    for q in range(12):
        orb(w, c + np.array([70 * math.cos(2.4 * q), 66.0 + 8 * (q % 3), 44 * math.sin(2.4 * q)]), 13, 6, W.BLUE, 7)
    w.part = "stamp in a frame"
    for x, y in ((700.0, 60.0), (-720.0, 80.0)):
        c = np.array([x, y, 196.0]); w.plate(c, Z, UP, (52, 9, 66), RUBY if x > 0 else GOLD); w.plate(c + Z * 9, Z, UP, (24, 8, 36), W.BLUE)
    w.part = "piano"; c = np.array([-740.0, -110.0, 320.0]); w.plate(c, Z, X, (150, 70, 190), RUBY); w.plate(c + np.array([0, -10.0, 60]), UP, X, (62, 17, 186), W.BLUE)
    for q in range(8):
        w.plate(c + np.array([22.0 * q - 78, 6, 66]), UP, Z, (9, 12, 38), RUBY)
    w.plate(c + np.array([0, 100.0, 0]), UP, X, (78, 14, 204), GOLD); w.part = "bead lamp"; orb(w, c + np.array([56.0, 140, 0]), 28, 16, GOLD, 9); w.ring(c + np.array([56.0, 178, 0]), UP, 34, 26, 11, 12, JADE); w.part = "cotton reel"; k = np.array([-690.0, -156.0, 480.0]); w.ring(k, UP, 26, 38, 15, 11, JADE)
    for e in (-1, 1):
        w.ring(k + UP * 26 * e, UP, 30, 11, 26, 11, W.BLUE)
    w.part = "bird cage"; c = np.array([-700.0, 350.0, 420.0])
    for q in range(13):
        b = math.tau * q / 13; o = np.array([math.cos(b), 0, math.sin(b)]); w.rod([c + o * 58 - UP * 70, c + o * 58 + UP * 30, c + o * 34 + UP * 74, c + UP * 90 + o * 5], 6, 6, 40, GOLD, normal=o)
    w.ring(c - UP * 74, UP, 58, 13, 13, 14, GOLD); orb(w, c - UP * 10, np.array([22, 22, 34]), 12, RUBY, 8); w.plate(c + Z * 38, UP, Z, (9, 9, 16), JADE); w.part = "grandfather clock"; c = np.array([-880.0, 300.0, 360.0]); w.plate(c, W.unit(Z + X * 0.4), UP, (62, 44, 190), RUBY); w.plate(c + UP * 130, W.unit(Z + X * 0.4), UP, (84, 52, 74), RUBY); w.ring(c + UP * 130 + W.unit(Z + X * 0.4) * 30, W.unit(Z + X * 0.4), 24, 11, 14, 12, W.BLUE); w.plate(c + W.unit(Z + X * 0.4) * 27 - UP * 20, W.unit(Z + X * 0.4), UP, (11, 9, 100), GOLD); w.ring(c + W.unit(Z + X * 0.4) * 28 - UP * 70, W.unit(Z + X * 0.4), 11, 10, 11, 9, GOLD)


def kitchen(w):
    w.part = "table"; c = np.array([-700.0, -440.0, 470.0]); w.plate(c, UP, X, (120, 15, 190), GOLD)
    for x in (-1, 1):
        for z in (-1, 1):
            w.plate(c + np.array([80.0 * x, -56, 46.0 * z]), Z, UP, (14, 14, 94), GOLD)
    w.part = "plaster ham"; orb(w, c + np.array([34.0, 40, 0]), np.array([44, 32, 34]), 26, RUBY, 10); w.plate(c + np.array([90.0, 42, 0]), Z, X, (12, 12, 40), W.BLUE); w.part = "real mouse on a chair"; k = np.array([-850.0, -440.0, 520.0])
    if np.linalg.norm(k) < 1090:
        pass
    k = np.array([-570.0, -470.0, 560.0]); w.plate(k - UP * 26, UP, X, (72, 13, 72), RUBY); w.plate(k + np.array([38.0, 40, 0]), X, UP, (72, 12, 118), RUBY); orb(w, k + UP * 26, np.array([34, 42, 34]), 26, JADE, 10); h = k + np.array([-10.0, 86, 10]); orb(w, h, 31, 20, JADE, 9)
    for e in (-1, 1):
        w.ring(h + np.array([30.0 * e, 32, 0]), Z, 18, 13, 13, 10, JADE); w.plate(h + np.array([11.0 * e, 6, 32]), Z, UP, (8, 7, 10), RUBY); w.rod([h + np.array([8.0 * e, -8, 34]), h + np.array([58.0 * e, -14, 38])], 4, 4, 26, W.BLUE, normal=Z)
    w.part = "cook"; folk(w, np.array([-830.0, -548.0, 380.0]), Z, W.BLUE, 1.35, JADE); w.part = "stove"; c = np.array([760.0, -480.0, 380.0]); w.plate(c, Z, X, (130, 110, 170), JADE); w.plate(c + Z * 60, Z, X, (62, 13, 90), RUBY); w.plate(c + np.array([0, 72.0, 0]), UP, X, (120, 13, 182), W.BLUE); w.ring(c + np.array([-40.0, 104, 0]), UP, 36, 42, 13, 12, RUBY); w.plate(c + np.array([-104.0, 112, 0]), UP, X, (13, 11, 66), RUBY)
    for q in range(3):
        w.rod([c + np.array([-40.0 + 24 * (q - 1), 140, 0]), c + np.array([-30.0 + 24 * (q - 1), 170, 0]), c + np.array([-44.0 + 24 * (q - 1), 204, 0])], 8, 8, 28, W.BLUE, normal=Z)
    w.part = "wooden cat"; c = np.array([600.0, -496.0, 540.0]); w.plate(c, Z, UP, (40, 26, 84), GOLD); w.plate(c + np.array([0, 66.0, 4]), Z, X, (40, 28, 46), GOLD); w.rod([c + np.array([26.0, -30, 0]), c + np.array([62.0, -20, 0]), c + np.array([66.0, 34, 0])], 13, 13, 30, GOLD, normal=Z)
    for e in (-1, 1):
        w.plate(c + np.array([15.0 * e, 96, 4]), Z, W.unit(UP + X * 0.3 * e), (15, 12, 28), GOLD); w.plate(c + np.array([11.0 * e, 70, 22]), Z, UP, (9, 8, 13), JADE)


def hand(w):
    w.part = "hand of the girl"; c = np.array([420.0, 90.0, 690.0]); g = W.unit(np.array([-0.4, 0.75, 0.0])); s = W.unit(np.cross(Z, g))
    c = np.array([-420.0, -330.0, 640.0]); g = W.unit(np.array([0.55, 0.65, 0.05])); s = W.unit(np.cross(Z, g))
    for q in range(4):
        w.plate(c - g * (40 - 34 * q), Z, s, (32, 46, 100 - 6 * abs(q - 2)), W.BLUE)
    a = c + g * 190
    for e in (-1, 1):
        w.rod([c + g * 74 + s * 34 * e, c + g * 130 + s * 48 * e, a + s * 15 * e], 29, 30, 34, W.BLUE, normal=Z)
    for q in range(3):
        w.rod([c + g * 72 - s * (52 + 0 * q) + Z * (24 * q - 40), c + g * 104 - s * 84 + Z * (24 * q - 40), c + g * 70 - s * 104 + Z * (24 * q - 40)], 22, 24, 32, W.BLUE, normal=Z)
    w.part = "very small arm"; w.rod([a - s * 60 + g * 10, a + g * 16, a + s * 58 + g * 30], 20, 20, 30, JADE, normal=Z); w.plate(a + s * 78 + g * 36, Z, s, (21, 13, 22), GOLD); w.part = "rain on the window"; r = np.random.default_rng(2)
    for q in range(90):
        p = np.array([r.uniform(-700, 700), r.uniform(-250, 640), r.uniform(-760, -300)])
        if 640 < np.linalg.norm(p) < 1080:
            w.plate(p, Z, W.unit(UP + X * 0.12), (6, 5, r.uniform(30, 74)), W.BLUE)


def build(w):
    girl(w)
    hand(w)
    upstairs(w)
    kitchen(w)
    house(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hair of the girl", "face of the girl", "fringe", "eye of the girl", "eye lash of the girl", "nose of the girl", "plaster on her nose", "mouth of the girl", "jam", "plait", "ribbon", "floor of a room", "wall paper", "side of the house", "roof tile", "stair", "bed", "lady with one arm", "baby in the bath", "stamp in a frame", "piano", "bead lamp", "cotton reel", "bird cage", "grandfather clock", "table", "plaster ham", "real mouse on a chair", "cook", "stove", "wooden cat", "hand of the girl", "very small arm", "rain on the window")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Village", "membrane": "Hecametostay", "cytoplasm": ("Button", "rings"), "sky": "Nurserywindow"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Dachshund", "element": "Space", "count": 2},
]
HIVES = []
