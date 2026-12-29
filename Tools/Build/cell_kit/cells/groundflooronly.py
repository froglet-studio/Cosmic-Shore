"""Number four, Pantiles, a tall thin house that is let by the room."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "groundflooronly"
SEED = 5573
NAME = "He Only Rents the Ground Floor"
DESCRIPTION = "He was very honest about it. He told the landlady when he came that he was a bit on the tall side, and she said that all the ceilings were nine foot, and that settled it. The core is the boiler, which does for everybody. He took the ground floor back, with use of the garden. That was on a Monday. On the Tuesday he stood up. They were all extremely nice about it. The hens on the first floor have put a rug round him, and they hang their stockings on him in the evening. The pigs on the second floor say that you would hardly know that he was there. On the third floor there is a very old badger who had not talked to anybody since the war, and now somebody looks in on him every morning at eight, on the way up. He pays for one room. The landlady has thought about it a good deal. She has decided to charge him for the view."
ORIGIN = {
    "maker": "the lodger on the ground floor",
    "today": "who is a bit on the tall side",
    "needs": "a boiler with a dial, bolts and a small door with a fire in it, pipes to all the rooms, a tall giraffe with patches and small horns whose neck goes through four floors, rugs round his neck, hens on a sofa, pigs in a bath, a badger with a lamp and a chair, an owl in the attic, a landlady with an apron and a list, floors of boards, walls with paper in stripes, a roof with tiles, a chimney and a front path",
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
FL = (-560.0, -255.0, 50.0, 355.0)


def boiler(w):
    w.part = "dial of the boiler"; c = np.array([0.0, 170.0, 490.0]); n = W.unit(np.array([0, 0.3, 1.0])); w.ring(c, n, 92, 26, 18, 20, GOLD); w.plate(c, n, UP, (126, 13, 126), W.BLUE); u = W.unit(UP - n * (UP @ n)); s = np.cross(u, n); w.plate(c + n * 18 + (u + s * 0.7) * 24, n, W.unit(u + s * 0.7), (14, 10, 74), RUBY); w.part = "fire of the boiler"; c = np.array([0.0, -165.0, 500.0]); n = W.unit(np.array([0, -0.28, 1.0])); w.ring(c, n, 112, 28, 22, 22, JADE)
    for q in range(5):
        w.plate(c + n * 6 + X * (30 * q - 60) + UP * (10 - 9 * abs(q - 2)), n, UP, (26, 14, 120 - 22 * abs(q - 2)), GOLD if q % 2 == 0 else RUBY)
    w.part = "boiler"
    for m in range(11):
        v = -1.2 + 0.24 * m; R = 474 * math.cos(v); k = 24 if abs(v) < 0.8 else 12
        for q in range(k):
            a = 2 * math.pi * (q + 0.5) / k; d = np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)]); w.plate(d * 472, d, np.array([-math.sin(a), 0, math.cos(a)]), (106, 14, 2 * math.pi * R / k - 8), JADE if m in (1, 5, 9) else W.BLUE)
    w.part = "bolt of the boiler"
    for q in range(16):
        a = 2 * math.pi * q / 16; d = np.array([math.cos(a), 0.0, math.sin(a)]); w.plate(d * 497, d, UP, (24, 18, 24), GOLD)
    w.part = "pipe"
    for e in (-1, 1):
        for y in (-330.0, 200.0):
            w.rod([np.array([x * e, y, 250.0]) for x in (430, 480, 530)], 34, 34, 52, GOLD, normal=Z)
    w.rod([np.array([0.0, y, -40.0]) for y in (520, 610, 700, 790)], 74, 74, 86, JADE, normal=Z); w.ring(np.array([0.0, 850.0, -40.0]), UP, 66, 34, 24, 12, GOLD)


def giraffe(w):
    c = np.array([-660.0, FL[0] + 14, 390.0]); f = W.unit(np.array([0.42, 0.0, 0.9])); s = W.unit(np.cross(UP, f)); w.part = "horn of the giraffe"; H = np.array([-560.0, 585.0, 430.0]); g = W.unit(np.array([0.50, -0.42, 0.75])); q = W.unit(np.cross(UP, g)); u = np.cross(g, q)
    for e in (-1, 1):
        w.rod([H + (u * 48 + q * 26 * e), H + (u * 92 + q * 32 * e)], 15, 15, 42, W.BLUE, normal=g); w.ring(H + u * 122 + q * 35 * e, u, 13, 20, 13, 7, RUBY)
    w.part = "eye of the giraffe"
    for e in (-1, 1):
        w.ring(H + g * 26 + q * 50 * e + u * 22, W.unit(g + q * 0.9 * e), 17, 14, 12, 9, W.BLUE); w.plate(H + g * 32 + q * 57 * e + u * 22, W.unit(g + q * 0.9 * e), u, (13, 10, 16), RUBY); w.rod([H + q * 58 * e + u * 34 - g * 26, H + q * 124 * e + u * 40 - g * 34], 30, 13, 60, GOLD, normal=u)
    w.part = "head of the giraffe"; w.rod([H - g * 44, H + g * 20, H + g * 84, H + g * 138], 92, 80, 58, GOLD, normal=u, taper=lambda t: 1.05 - 0.42 * t); w.ring(H + g * 160 - u * 4, g, 34, 26, 20, 10, W.BLUE)
    for e in (-1, 1):
        w.plate(H + g * 178 + q * 14 * e + u * 8, g, u, (9, 9, 14), RUBY)
    w.part = "neck of the giraffe"; P = [c + UP * 330 + f * 20, c + UP * 470 + f * 40, c + UP * 700 + f * 30, c + UP * 920 + f * 24, H - g * 30 - UP * 40]; L = W.resample(P, 34)[0] if isinstance(W.resample(P, 34), tuple) else W.resample(P, 34)
    for m, p in enumerate(L):
        t = m / (len(L) - 1.0); w.ring(p, UP, 74 - 30 * t, 29, 18, 9, RUBY if m % 4 in (1, 2) and m % 8 != 6 else GOLD)
    w.part = "giraffe"
    for m in range(6):
        w.ring(c + UP * (262 - 6 * m) - f * (50 * m - 60), W.unit(f + UP * (0.4 if m == 0 else 0.05)), (70, 84, 88, 88, 84, 62)[m], 46, 20, 12, GOLD if m % 2 else RUBY)
    for e in (-1, 1):
        for b in (34, -160):
            w.rod([c + s * 48 * e + f * b + UP * y for y in (186, 120, 60, 10)], 34, 32, 58, GOLD if b > 0 else RUBY, normal=f, taper=lambda t: 1.15 - 0.45 * t)


def tenant(w, c, f, k, t, sort):
    """Somebody small who stands or sits at c and looks along f."""
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); h = c + UP * 128 * k; w.part = {"hen": "hen", "pig": "pig", "badger": "badger", "owl": "owl"}[sort]
    for e in (-1, 1):
        R = 17 if sort == "owl" else 10; w.ring(h + (f * 38 + s * 17 * e + UP * 9) * k, W.unit(f + s * 0.25 * e), R * k, 10, 9 * k, 8, W.BLUE if t != W.BLUE else GOLD); w.plate(h + (f * 42 + s * 18 * e + UP * 9) * k, f, UP, (8, 8, 11), JADE if t == RUBY else RUBY)
    if sort in ("hen", "owl"):
        w.rod([h + (f * 40 - UP * 8) * k, h + (f * 62 - UP * 14) * k], 17 * k, 15, 22 * k, GOLD if t != GOLD else RUBY, normal=UP, taper=lambda v: 1.1 - 0.6 * v)
    if sort == "hen":
        for m in range(3):
            w.plate(h + (UP * (48 - 5 * abs(m - 1)) + f * (22 - 20 * m)) * k, s, UP, (18 * k, 12, 30 * k), RUBY)
    elif sort == "pig":
        w.ring(h + (f * 50 - UP * 8) * k, f, 17 * k, 24 * k, 14, 9, t)
        for e in (-1, 1):
            w.plate(h + (UP * 42 + s * 26 * e + f * 10) * k, f, W.unit(UP + s * 0.5 * e), (24 * k, 11, 30 * k), t)
    elif sort == "badger":
        for e in (-1, 0, 1):
            w.rod([h + (UP * 42 + f * 16 + s * 22 * e) * k, h + (UP * 22 + f * 38 + s * 17 * e) * k, h + (-UP * 12 + f * 54 + s * 9 * e) * k], 15 * k, 11, 30 * k, W.BLUE if e == 0 else JADE, normal=f)
    elif sort == "owl":
        for e in (-1, 1):
            w.plate(h + (UP * 46 + s * 26 * e) * k, f, W.unit(UP + s * 0.5 * e), (18 * k, 11, 36 * k), t)
    orb(w, h, 34 * k, 13, t, 9)
    for m in range(3):
        w.ring(c + UP * (22 + 34 * m) * k, UP, (46, 48, 38)[m] * k, 31 * k, 14, 10, t if m != 1 or sort == "hen" else W.BLUE if t != W.BLUE else GOLD)


def house(w):
    giraffe(w); w.part = "rug round his neck"
    for m in (1, 2, 3):
        c = np.array([-642.0, FL[m] + 22, 412.0]); w.ring(c, UP, 122, 15, 44, 20, JADE if m % 2 else W.BLUE)
    # the hens on the first floor, on their sofa
    c = np.array([690.0, FL[1] + 16, 400.0]); w.part = "sofa"
    for i in range(3):
        w.plate(c + np.array([80.0 * i - 80, 36, 0]), UP, X, (96, 30, 76), JADE); w.plate(c + np.array([80.0 * i - 80, 96, -58]), Z, UP, (76, 24, 116), JADE)
    for e in (-1, 1):
        w.plate(c + np.array([136.0 * e, 58, 0]), X, Z, (90, 22, 100), RUBY)
    for i, t in enumerate((W.BLUE, GOLD, W.BLUE)):
        tenant(w, c + np.array([80.0 * i - 80, 56, 6]), (-0.6, 0, 0.8), 0.82, t, "hen")
    # the pigs on the second floor, in their bath
    c = np.array([700.0, FL[2] + 16, 400.0]); w.part = "bath"; w.rod([c + X * v + UP * 54 for v in (-130, -65, 0, 65, 130)], 126, 22, 62, W.BLUE, normal=UP)
    for i in range(5):
        w.plate(c + np.array([66.0 * i - 132, 82, 70]), Z, UP, (62, 16, 70), W.BLUE); w.plate(c + np.array([66.0 * i - 132, 122, 74]), UP, X, (22, 14, 62), GOLD)
    for e in (-1, 1):
        w.plate(c + np.array([172.0 * e, 86, 0]), X, UP, (130, 16, 76), W.BLUE); w.ring(c + np.array([120.0 * e, 22, 64]), Z, 13, 18, 12, 8, GOLD)
    for i in (0, 1):
        tenant(w, c + np.array([110.0 * i - 55, 76, -4]), (-0.55, 0, 0.85), 0.95, RUBY, "pig")
    w.part = "bubble of the bath"
    for q in range(7):
        w.ring(c + np.array([-120.0 + 42 * q, 158 + 18 * (q % 3), 46]), Z, 13 + 4 * (q % 2), 9, 8, 9, JADE)
    # the badger on the third floor
    c = np.array([680.0, FL[3] + 16, 370.0]); w.part = "chair of the badger"
    for a, b in ((UP * 30, UP), (UP * 100 - Z * 62, Z)):
        w.plate(c + a, b, X, (118, 22, 126), GOLD)
    tenant(w, c + UP * 42, (-0.6, -0.1, 0.8), 1.0, W.BLUE, "badger"); w.part = "lamp of the badger"; a = c + X * 128; w.rod([a + UP * y for y in (16, 80, 140)], 12, 12, 60, RUBY, normal=Z)
    for m in range(3):
        w.ring(a + UP * (206 - 22 * m), UP, 20 + 15 * m, 22, 11, 9 + m, GOLD)
    tenant(w, np.array([0.0, 690.0, 330.0]), (0, -0.3, 1), 1.0, GOLD, "owl")
    w.part = "landlady"; h = np.array([70.0, -330.0, 640.0]); f = W.unit(np.array([-0.62, 0.50, 0.62])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.ring(h + f * 47 + s * 18 * e + u * 8, f, 13, 11, 9, 9, W.BLUE); w.plate(h + f * 51 + s * 18 * e + u * 10, f, u, (8, 8, 9), RUBY)
    orb(w, h, 46, 18, GOLD, 10); w.part = "hair of the landlady"; orb(w, h + UP * 72 - f * 10, 34, 13, RUBY, 10); w.ring(h + UP * 42 - f * 8, UP, 46, 18, 15, 13, RUBY); w.part = "landlady"
    for m in range(6):
        w.ring(h - UP * (68 + 38 * m), UP, (46, 58, 56, 60, 70, 80)[m], 35, 16, 14, JADE)
    w.part = "apron"
    for m in range(4):
        w.plate(h - UP * (110 + 38 * m) + np.array([-0.2, 0, 0.98]) * (74 + 5 * m), np.array([-0.2, 0, 0.98]), UP, (72 + 7 * m, 10, 35), W.BLUE)
    w.part = "list"; g = h - UP * 80 - X * 104 + Z * 40; w.plate(g, W.unit(np.array([-0.2, 0.5, 0.85])), UP, (66, 9, 90), W.BLUE)
    for v in (-26, -8, 10, 28):
        w.plate(g + UP * v + np.array([-0.2, 0.5, 0.85]) * 13, W.unit(np.array([-0.2, 0.5, 0.85])), X, (6, 8, 48), RUBY)
    w.part = "floor of boards"
    for m, y in enumerate(FL):
        for e in (-1, 1):
            for i in range(4):
                for j in range(3):
                    p = np.array([(540.0 + 104 * i) * e, y, 470.0 - 124 * j])
                    if np.linalg.norm(p) < 1062:
                        w.plate(p, UP, Z, (99, 15, 119), (GOLD if m % 2 else RUBY) if j == 0 else W.BLUE)
    for i in range(-4, 5):
        for j in range(5):
            w.plate(np.array([i * 104.0, FL[0], 470.0 - 124 * j]), UP, Z, (99, 15, 119), RUBY if j == 0 else W.BLUE if (i + j) % 2 else GOLD)
    w.part = "wall with paper"
    for m, y in enumerate(FL):
        for e in (-1, 1):
            for i in range(8):
                p = np.array([(500.0 + 52 * i) * e, y + 152, 130.0])
                if 590 < np.linalg.norm(p) < 1055:
                    w.plate(p, Z, UP, (48, 12, 278), ((JADE, RUBY, GOLD, JADE)[m] if e > 0 else (RUBY, JADE, RUBY, JADE)[m]) if i % 2 else W.BLUE)
    w.part = "roof with tiles"
    for e in (-1, 1):
        for i in range(7):
            for j in range(3):
                p = np.array([(890.0 - 118 * i) * e, 640.0 + 40 * i, 440.0 - 116 * j])
                if np.linalg.norm(p) < 1075 and not (e < 0 and 1 < i < 4 and j < 2):
                    w.plate(p, W.unit(np.array([0.32 * e, 0.95, 0])), X, (111, 15, 118), RUBY if (i + j) % 2 else JADE)
    w.part = "front path"
    for i in range(-5, 6):
        for j in range(4):
            p = np.array([i * 118.0 + (59 if j % 2 else 0), -590.0, 860.0 - 118 * j + 0.0])
            if np.linalg.norm(p) < 1060:
                w.plate(p, UP, X, (112, 14, 112), W.BLUE if (i + j) % 2 else JADE)


def build(w):
    boiler(w)
    house(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "dial of the boiler", "fire of the boiler", "boiler", "bolt of the boiler", "pipe", "horn of the giraffe", "eye of the giraffe", "head of the giraffe", "neck of the giraffe", "giraffe", "rug round his neck", "sofa", "hen", "bath", "pig", "bubble of the bath", "chair of the badger", "badger", "lamp of the badger", "owl", "landlady", "hair of the landlady", "apron", "list", "floor of boards", "wall with paper", "roof with tiles", "front path")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Stairwell", "membrane": "Mindthecarpet", "cytoplasm": ("Sock", "even"), "sky": "Giraffes"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
