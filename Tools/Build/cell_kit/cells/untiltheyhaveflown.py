"""The instrument cupboard of the Netherby Silver Band, behind the chapel, in the last week of May."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "untiltheyhaveflown"
SEED = 5533
NAME = "Please Do Not Play Until They Have Flown"
DESCRIPTION = "Somebody left the window open in March. The core is the nest, and it is in the tuba. She went in with a bit of moss while they were having their tea. By the time that Mr Oakley came to pick it up there were six eggs in it, about as big as peas, and she looked at him. So he put it down. The band has played without a tuba since then. They did the Easter hymns, and everybody said that there was something missing, and it was all of the bottom. Mr Oakley comes along to every practice. He sits in his place, and he does the notes with his mouth, quietly, so as not to wake them. There is a notice on the cupboard door. The cornets take their shoes off. The big drum has been put out in the yard with a blanket on. On Tuesday, in the slow part of The Old Rugged Cross, there was a very small voice from inside the cupboard, and it was in tune. It came in one bar early. Mr Oakley was so proud that he had to go outside."
ORIGIN = {
    "maker": "the wren",
    "today": "who weighs as much as a pound coin",
    "needs": "a ball of woven twigs, moss and feathers with a round door in it, a wren with her tail up and six open beaks, the wide bell of a tuba round it with a bright rim, three wide loops of tube, one inside the other, three valves with buttons, a mouth piece on a bent pipe, cornets that hang on pegs on both sides, a row of music stands with sheets, a pair of shoes in front, and faces of the band that look round the edge of the door in caps with badges",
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
def nest(w):
    r = np.random.default_rng(3); D = W.unit(np.array([0.0, 0.10, 1.0])); s = X; u = W.unit(np.cross(D, s)); w.part = "open beak"
    for q in range(6):
        c = D * 520 + s * (-120.0 + 48 * q) + u * (-44 + 0.0022 * (-120.0 + 48 * q) ** 2 + 30 * (q % 2) - 30); g = W.unit(np.array([0.1 * (q - 2.5), 0.62, 0.8])); k = W.unit(np.cross(g, X))
        for e in (-1, 1):
            w.plate(c + g * 52 + k * 24 * e, W.unit(k * e - g * 0.55), W.unit(g + k * 0.55 * e), (38, 8, 58), GOLD)
        w.plate(c + g * 30, g, X, (28, 8, 32), RUBY); w.part = "small wren"; orb(w, c, 21, 10, W.BLUE, 8); w.part = "open beak"
    w.part = "wren with her tail up"; b = np.array([-165.0, 130.0, 590.0]); orb(w, b, np.array([56, 50, 50]), 27, RUBY, 11); h = b + np.array([44.0, 62, 24]); orb(w, h, 32, 17, RUBY, 9); w.rod([h + np.array([28.0, 0, 12]), h + np.array([72.0, -14, 26])], 10, 9, 24, GOLD, normal=UP); w.plate(h + np.array([14.0, 12, 30]), Z, UP, (11, 9, 11), GOLD); w.rod([h + np.array([-18.0, 26, 22]), h + np.array([26.0, 24, 26])], 9, 8, 22, W.BLUE, normal=Z)
    for q in range(3):
        o = W.unit(np.array([-0.42 - 0.15 * q, 1.0, 0])); w.rod([b + np.array([-44.0, 18, 0]), b + np.array([-44.0, 18, 0]) + o * 96], 19, 8, 32, W.BLUE if q % 2 else RUBY, normal=Z)
    for m in range(3):
        w.plate(b + np.array([-14.0 + 4 * m, -4 - 15 * m, 52]), Z, X, (11, 8, 56 - 9 * m), W.BLUE)
    w.part = "round door of the nest"
    for m in range(2):
        w.ring(D * (496 + 12 * m) - u * 10, D, 168 + 26 * m, 30, 26, 26, JADE if m else GOLD)
    w.part = "twig"
    for q in range(170):
        d = W.unit(r.normal(size=3)); d = d if d[2] > -0.35 else d * np.array([1, 1, -1]); t = W.unit(np.cross(d, r.normal(size=3)))
        if d @ D > 0.90:
            continue
        L = r.uniform(170, 280); w.rod([W.unit(d * 500 + t * L * k) * (502 + 11 * (q % 3)) for k in (-0.5, -0.17, 0.17, 0.5)], 19, 9, L / 3.1, (GOLD, W.BLUE, GOLD, RUBY)[q % 4], normal=d)
    w.part = "moss of the nest"
    for m in range(15):
        b = -1.35 + 0.193 * m; R = 484 * math.cos(b); n = max(6, int(2 * math.pi * R / 100))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)])
            if d @ D < 0.955:
                w.plate(d * 478, d, np.array([-math.sin(a), 0, math.cos(a)]), (84, 12, 2 * math.pi * R / n - 6), JADE)


def tuba(w):
    w.part = "bright rim"; w.ring(Z * 176, Z, 628, 34, 30, 60, W.BLUE); w.part = "bell of the tuba"
    for m in range(8):
        t = m / 7.0; R = 545 + 64 * t ** 2.2; z = -250.0 + 400 * t; n = 40; sl = 64 * 2.2 * t ** 1.2 / 400
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a), math.sin(a), 0]); w.plate(d * R + Z * z, W.unit(d - Z * sl), W.unit(Z + d * sl), (2 * math.pi * R / n - 5, 13, 55), GOLD)
    w.part = "coil of tube"
    for k, (R, t) in enumerate(((735.0, GOLD), (845.0, RUBY), (955.0, JADE))):
        up = 330.0 - 40 * k; P = [np.array([-R, up * (1 - q / 4), 130.0]) for q in range(4)] + [np.array([R * math.cos(a), R * math.sin(a) * 0.93, 130.0]) for a in np.linspace(math.pi, 2 * math.pi, 26)] + [np.array([R, up * (q + 1) / 4, 130.0]) for q in range(4)]; w.rod(P, 84 - 8 * k, 70, 88, t, normal=Z)
        for e in (-1, 1):
            w.ring(np.array([R * e, up + 24, 130.0]), UP, 46, 26, 16, 12, W.BLUE)
        for a in (-0.6, -1.2, -1.94, -2.54):
            d = np.array([math.cos(a), 0.93 * math.sin(a), 0]); w.ring(d * R + Z * 130, W.unit(np.array([-math.sin(a), 0.93 * math.cos(a), 0])), 62, 22, 16, 14, W.BLUE)
    w.part = "valve"
    for q in range(3):
        c = np.array([-500.0 + 92 * q, -500.0, 480.0 + 12 * q])
        for m in range(4):
            w.ring(c + UP * (44 * m - 66), UP, 34, 42, 15, 12, GOLD if m % 3 else W.BLUE)
        w.rod([c + UP * 92, c + UP * 130], 12, 12, 32, W.BLUE, normal=Z); w.ring(c + UP * 144, UP, 14, 14, 26, 9, RUBY)
    w.part = "mouth piece"; w.rod([np.array([610.0, 420.0, 420.0]), np.array([520.0, 520.0, 520.0]), np.array([400.0, 520.0, 610.0])], 24, 24, 50, GOLD, normal=Z); g = W.unit(np.array([-0.75, -0.05, 0.65]))
    for m in range(3):
        w.ring(np.array([385.0, 519.0, 624.0]) + g * 24 * m, g, 16 + 12 * m, 24, 11, 9 + m, W.BLUE)


def cornet(w, c, k, t, e):
    w.part = "cornet on a peg"; u = np.array([0, -1.0, 0]); s = X * e
    for m in range(4):
        w.ring(c + u * (60 + 26 * m) * k, u, (13 + 3.6 * m * m) * k, 25 * k, 9 * k, 9 + 2 * m, t)
    w.rod([c - u * 150 * k, c + u * 56 * k], 14 * k, 14 * k, 40 * k, t, normal=Z); w.rod([c - u * 90 * k + s * 12 * k, c - u * 84 * k + s * 64 * k, c + s * 78 * k, c + u * 36 * k + s * 62 * k, c + u * 40 * k + s * 12 * k], 12 * k, 12 * k, 30 * k, t, normal=Z); w.ring(c - u * 160 * k, u, 11 * k, 18 * k, 9 * k, 8, W.BLUE)
    for m in range(3):
        w.ring(c + s * (30.0 * k) + u * (-50 + 26 * m) * k + Z * 16 * k, s, 9 * k, 46 * k, 8 * k, 7, W.BLUE)


def cupboard(w):
    for e in (-1, 1):
        for q in range(4):
            for i in range(3):
                c = np.array([930.0 * e, 590.0 - 330 * i, 380.0 - 250 * q])
                if np.linalg.norm(c) < 1000:
                    cornet(w, c, 0.92, (RUBY, GOLD, JADE)[(q + i) % 3], -e)
    w.part = "face at the edge of the door"
    for e in (-1, 1):
        for i in range(3):
            h = np.array([(640.0 - 26 * (i % 2)) * e, 330.0 - 200 * i, 640.0]); f = W.unit(np.array([-0.75 * e, 0, 0.65])); s = W.unit(np.cross(UP, f)); w.part = "eye that looks in"
            for k in (-1, 1):
                w.ring(h + f * 50 + s * 17 * k + UP * 4, f, 11, 11, 11, 9, RUBY)
            w.part = "cap with a badge"; w.ring(h + UP * 40, UP, 46, 26, 16, 14, JADE); w.ring(h + UP * 60, UP, 30, 12, 60, 13, JADE); w.plate(h + UP * 28 + f * 64, W.unit(UP + f * 0.35), s, (36, 9, 70), RUBY); w.plate(h + UP * 42 + f * 60, f, UP, (20, 9, 20), GOLD); w.part = "face at the edge of the door"; orb(w, h, 46, 24, GOLD if i != 1 else W.BLUE, 11)
            for k in range(4):
                w.plate(h + np.array([24.0 * e, -44 + 24 * k, 0]) + f * 46 - s * 34, f, s, (17, 15, 30), GOLD if i == 1 else W.BLUE) if k < 2 else None
    w.part = "music stand"
    for q in range(4):
        x = -330.0 + 220 * q; c = np.array([x, -430.0 - 20 * (q in (1, 2)), 690.0]); g = W.unit(Z + UP * 0.6); u = W.unit(np.cross(g, X)); u = u if u[1] > 0 else -u
        w.part = "note of music"
        for i in range(3):
            for j in range(4):
                if (i + j * 2 + q) % 3:
                    w.plate(c + g * 15 + X * (-51 + 34 * j) + u * (26 - 26 * i), g, X, (11, 7, 14), RUBY)
        w.part = "music stand"
        for k in (-1, 1):
            w.plate(c + X * 36 * k, W.unit(g + X * 0.08 * -k), u, (68, 8, 96), W.BLUE)
        w.rod([c - g * 22 - UP * 20, c - g * 22 - UP * 130], 12, 12, 38, JADE, normal=Z)
    w.part = "shoe"
    for e in (-1, 1):
        c = np.array([34.0 * e, -540.0, 740.0]); w.rod([c - Z * 34, c + Z * 12, c + Z * 54], 40, 28, 32, JADE, normal=UP); w.ring(c - Z * 26 + UP * 26, UP, 17, 24, 9, 10, RUBY)


def build(w):
    nest(w)
    tuba(w)
    cupboard(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "open beak", "small wren", "wren with her tail up", "round door of the nest", "twig", "moss of the nest", "bright rim", "bell of the tuba", "coil of tube", "valve", "mouth piece", "cornet on a peg", "eye that looks in", "cap with a badge", "face at the edge of the door", "note of music", "music stand", "shoe")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "MusicBox", "membrane": "School", "cytoplasm": ("Marchpast", "streams"), "sky": "Veryloud"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Goose", "element": "Space", "count": 4},
]
HIVES = []
