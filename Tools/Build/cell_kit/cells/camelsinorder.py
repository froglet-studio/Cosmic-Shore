"""A road across the desert in Persia, about a thousand years ago, and the library is coming too."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "camelsinorder"
SEED = 5295
NAME = "The Camels Had to Walk in Alphabetical Order"
DESCRIPTION = "He was the prime minister and he could not bear to be without his books. He had a hundred and seventeen thousand of them. He was also in charge of a war, and it was not at home. So he took them. They went on four hundred camels, and it was no good having them just anyhow, because he might want one. So the first camel was A. The camels had been taught to walk in order, and they did not mind, because a camel will always follow whatever is in front of it. If he thought of a poem in the middle of the night then somebody ran along the line with a lamp until he got to the right letter, and made that camel sit down. It was more than a mile from one end to the other. In a sandstorm they closed the covers. When he was asked to go and be prime minister for somebody else, who was a king and offered him a great deal, he wrote back very politely, and said that he was sorry, but there was the matter of the books. It may not all be true. It has been told by people who love books, and they are not always careful. The core is all of them. They have just got to M."
ORIGIN = {
    "maker": "a man who could not choose",
    "today": "if you cannot decide which ones to take then take the camels",
    "needs": "a great round heap of books packed side by side with their backs outwards, all sizes and in three colours, with bands on, some sticking out and one open, a long line of camels that goes round and round it up a winding road, each with a box of books on both sides and a letter on a flag, a man running with a lamp, one camel sitting down so that somebody can look for something, a man reading on top of a camel with a sunshade, sand hills with ridges, tents with a carpet, pages in the air, a guard asleep on a pile of books, a palm tree with a small pool, and a very young camel at the end that has only one book",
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



FL = -690.0
GLYPH = {"A": "01110100011000111111100011000110001", "B": "11110100011000111110100011000111110", "C": "01110100011000010000100001000101110", "D": "11110100011000110001100011000111110", "F": "11111100001000011110100001000010000", "G": "01110100011000010111100011000101110", "H": "10001100011000111111100011000110001", "I": "01110001000010000100001000010001110", "K": "10001100101010011000101001001010001", "L": "10000100001000010000100001000011111", "M": "10001110111010110101100011000110001", "N": "10001110011010110011100011000110001", "P": "11110100011000111110100001000010000", "R": "11110100011000111110101001001010001", "S": "01111100001000001110000010000111110", "T": "11111001000010000100001000010000100", "V": "10001100011000110001100010101000100", "X": "10001100010101000100010101000110001", "Y": "10001100010101000100001000010000100", "Z": "11111000010001000100010001000011111", "0": "01110100011000110001100011000101110", "1": "00100011000010000100001000010001110", "2": "01110100010000100110010001000011111", "3": "11110000010000101110000010000111110", "4": "00010001100101010010111110001000010", "5": "11111100001111000001000011000101110", "6": "01110100001000011110100011000101110", "7": "11111000010001000100010000100001000", "8": "01110100011000101110100011000101110", "9": "01110100011000101111000010000101110", "E": "11111100001000011110100001000011111", "Q": "01110100011000110001101011001001101", "U": "10001100011000110001100011000101110", "J": "00111000100001000010000101001001100", "W": "10001100011000110101101011010101010", "O": "01110100011000110001100011000101110", "!": "00100001000010000100001000000000100"}


def write_(w, text, c, n, up, size, thick, t):
    """a line of letters made of upright and level strokes; c is its middle, size is one dot"""
    n = W.unit(n); s = W.unit(np.cross(n, up)); up = np.cross(s, n); wide = 6 * len(text) - 1
    for q, ch in enumerate(text):
        g = GLYPH[ch]
        for row in range(7):
            col = 0
            while col < 5:
                if g[row * 5 + col] == "0":
                    col += 1; continue
                e = col
                while e < 5 and g[row * 5 + e] == "1":
                    e += 1
                w.plate(c + s * size * (q * 6 + (col + e - 1) / 2 - (wide - 1) / 2) + up * size * (3 - row), n, s, (size * 0.86, thick, size * (e - col) * 0.95), t); col = e

FL = -590.0


def books(w):
    """books stood on a ball in rows, spines outwards; every one its own height and thickness"""
    r = np.random.default_rng(117); y = -0.94
    while y < 0.94:
        hh = r.uniform(92, 128); la0 = math.asin(y); la1 = min(1.35, la0 + hh / 500); la = (la0 + la1) / 2; q = math.cos(la); a = r.uniform(0, 1); end = a + math.tau
        while a < end - 0.03:
            th = r.uniform(24, 52); da = th / (505 * q); d = np.array([q * math.cos(a + da / 2), math.sin(la), q * math.sin(a + da / 2)]); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); h = (la1 - la0) * 505 * r.uniform(0.80, 0.97); T = (GOLD, JADE, RUBY, W.BLUE, W.BLUE)[int(r.integers(5))]; out = r.uniform(-10, 14) + (52 if r.random() < 0.035 else 0); lean = 0.12 * r.normal() if r.random() < 0.2 else 0.0; c = d * (486 + out); w.part = "back of a book"; w.plate(c, d, W.unit(u + s * lean), (th - 5, 44, h), T)
            if th > 33:
                w.part = "band on a book"
                for v in (-0.30, 0.30):
                    w.plate(c + d * 24 + u * h * v, d, s, (8, 7, th - 9), GOLD if T != GOLD else RUBY)
            a += da
        y = math.sin(min(1.35, la1 + 0.012))
        if la1 >= 1.35:
            break
    w.part = "open book on the top"
    for e in (-1, 1):
        w.plate(np.array([92.0 * e, 572.0, 60.0]), W.unit(UP - X * 0.30 * e), Z, (176, 13, 230), W.BLUE); w.plate(np.array([92.0 * e, 556.0, 60.0]), W.unit(UP - X * 0.30 * e), Z, (188, 9, 244), RUBY)
        for q in range(6):
            w.plate(np.array([92.0 * e, 589.0, -26.0 + 34 * q]), W.unit(UP - X * 0.30 * e), W.unit(X + UP * 0.30 * e), (6, 6, 130), JADE)


def way(t):
    """the winding road: twice round the core and up"""
    a = 2.15 + math.tau * 2.0 * t; return on_(a, FL + 40 + 600 * t ** 1.15, 800 - 75 * t)


def camel(w, c, f, k, T, box=2, sit=False):
    f = W.unit(f); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); drop = -52 * k if sit else 0; w.part = "camel sitting down" if sit else "camel"
    B = lambda x, y, z: c + (f * x + u * y + s * z) * k + u * drop
    for q in range(3):
        w.plate(B(-38 + 38 * q, 98, 0), f, u, (44 * k, 34 * k, 50 * k), GOLD)
    for q in (-1, 1):
        w.plate(B(24 * q, 134, 0), u, f, (28 * k, 27 * k, 27 * k), GOLD)
    w.rod([B(56, 96, 0), B(88, 90, 0), B(104, 146, 0)], 19 * k, 18 * k, 30 * k, GOLD, normal=s); w.plate(B(122, 158, 0), u, f, (20 * k, 20 * k, 44 * k), GOLD); w.plate(B(108, 174, 0), f, u, (22 * k, 7, 12 * k), GOLD)
    for e in (-1, 1):
        for x in (-42, 42):
            if sit:
                w.plate(B(x + 14, 62, 20 * e), u, f, (14 * k, 13 * k, 52 * k), GOLD)
            else:
                w.rod([B(x, 74, 12 * e), B(x + 7 * e, 38, 12 * e), B(x, 4, 12 * e)], 11 * k, 11 * k, 34 * k, GOLD, normal=f)
        if box:
            w.part = "box of books"; w.plate(B(0, 92, 45 * e), s, f, (50 * k, 30 * k, 78 * k), T)
            for q in range(5):
                w.plate(B(-28 + 14 * q, 120 + (22 + 7 * (q % 3)) / 2, 45 * e), f, u, (24 * k, 10 * k, (22 + 7 * (q % 3)) * k), (W.BLUE, RUBY, JADE)[(q + (e > 0)) % 3])
            w.part = "camel"


def caravan(w):
    n = 170; w.part = "winding road"
    for i in range(n):
        A, B = way(i / n), way((i + 1) / n); c = (A + B) / 2; d = W.unit(B - A); s = W.unit(np.cross(UP, d))
        if c[2] > 560 and abs(c[0]) < 420 and c[1] > -200:
            continue
        w.part = "winding road"; w.plate(c - UP * 9, np.cross(d, s), d, (104, 16, float(np.linalg.norm(B - A)) * 0.97), W.BLUE)
        w.plate(c + s * 54, np.cross(d, s), d, (9, 26, float(np.linalg.norm(B - A)) * 0.97), JADE if i % 2 else RUBY)
    L = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"; m = 25
    for i in range(m):
        t = 0.985 - 0.955 * i / (m - 1); c = way(t); d = way(t + 0.004) - way(t - 0.004)
        if c[2] > 540 and abs(c[0]) < 430 and c[1] > -200:
            continue
        T = (RUBY, JADE)[i % 2]; camel(w, c, d, 0.80, T, sit=(i == 12)); f = W.unit(d); s = W.unit(np.cross(UP, f)); w.part = "flag with a letter"; p = c - f * 6 + UP * (124 if i != 12 else 82); w.plate(p + UP * 34, f, UP, (6, 6, 72), W.BLUE); o = W.unit(c * np.array([1, 0, 1])); w.plate(p + UP * 58, -o, UP, (50, 7, 52), W.BLUE)
        write_(w, L[i], p + UP * 58 - o * 9, -o, UP, 6.0, 6, T)


def desert(w):
    r = np.random.default_rng(400); w.part = "sand hill"
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 90.0 * i, 90.0 * j + 45 * (i % 2)
            if x * x + z * z < 890 ** 2:
                h = 26 * math.sin(0.012 * x + 0.017 * z + 1.1 * math.sin(0.006 * x)); w.plate(np.array([x, FL - 28 + h, z]), W.unit(np.array([-0.28 * math.cos(0.012 * x + 0.017 * z), 1, -0.38 * math.cos(0.012 * x + 0.017 * z)])), W.unit(X + 0.2 * Z), (90, 18, 90), W.BLUE if h < 17 else GOLD)
    w.part = "page in the air"
    for i in range(40):
        a = 2.4 * i; q = 640 + 6 * i; y = -250 + 20 * i
        if math.sin(a) > 0.82 or q * q + y * y > 1060 ** 2:
            continue
        w.plate(on_(a, y, q), W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (30, 5, 40), W.BLUE if i % 3 else JADE)
    c = np.array([-330.0, FL, 700.0]); w.part = "tent"
    for q in range(8):
        a = math.tau * (q + 0.5) / 8
        if q == 1:
            continue
        w.plate(c + on_(a, 96, 60), W.unit(on_(a, 0.75, 1)), W.unit(UP - on_(a, 0, 0.62)), (62, 9, 128), RUBY if q % 2 else W.BLUE); w.plate(c + on_(a, 24, 104), on_(a, 0, 1), UP, (80, 9, 50), GOLD if q % 2 else JADE)
    w.part = "carpet"
    for q in range(5):
        w.plate(c + np.array([96.0 + 30 * q, 2, 70.0]), UP, Z, (28, 8, 130), (RUBY, GOLD, JADE, GOLD, RUBY)[q])
    w.part = "guard asleep on a pile of books"; b = np.array([-80.0, FL, 780.0])
    for q in range(4):
        w.plate(b + UP * (14 + 21 * q) + X * 6 * (q % 2), UP, X, (70, 18, 104 - 8 * q), (JADE, RUBY, GOLD, W.BLUE)[q])
    w.plate(b + UP * 104, UP, X, (42, 30, 70), JADE); w.plate(b + UP * 108 + X * 50, UP, X, (27, 25, 26), GOLD); w.rod([b + UP * 98 - X * 34, b + UP * 92 - X * 72, b + UP * 52 - X * 86], 18, 17, 32, RUBY, normal=Z); w.plate(b + UP * 110 + X * 68, X, UP, (34, 13, 34), W.BLUE)
    w.part = "man running with a lamp"; b = np.array([80.0, FL + 2, 740.0]); man(w, b, X, RUBY, 0.72, GOLD, ((0.7, 0.7), (-0.4, 0.1)), W.BLUE); w.ring(b + np.array([76.0, 150, 22]), UP, 11, 24, 7, 8, GOLD)
    w.part = "palm tree"; b = np.array([400.0, FL, 680.0]); P = [b + np.array([26 * math.sin(0.8 * q), 46.0 * q, 0]) for q in range(6)]; w.rod(P, 24, 22, 44, RUBY, normal=Z); t = P[-1]
    for q in range(8):
        a = math.tau * q / 8; w.rod([t + UP * 6, t + on_(a, 34, 58), t + on_(a, 12, 112)], 27, 8, 44, JADE, normal=UP)
    w.part = "small pool"
    for q in range(7):
        a = math.tau * q / 6; w.plate(b + np.array([-20.0, 2, 82.0]) + (on_(a, 0, 48) if q < 6 else 0.0), UP, on_(a, 0, 1), (50, 9, 52), JADE if q % 2 else W.BLUE)
    w.part = "very young camel"; camel(w, np.array([250.0, FL + 2, 790.0]), X, 0.46, JADE, box=0); b = np.array([250.0, FL + 2, 790.0]); w.part = "only one book"; w.plate(b + UP * 78, UP, X, (30, 13, 40), RUBY)


def reader(w):
    c = way(0.42); f = W.unit(way(0.425) - way(0.415)); s = W.unit(np.cross(UP, f)); w.part = "man reading under a sunshade"; b = c + UP * 132 + f * 60; w.plate(b + UP * 24, f, UP, (36, 26, 50), W.BLUE); w.plate(b + UP * 62, f, UP, (24, 23, 25), GOLD); w.plate(b + UP * 34 + f * 34, W.unit(UP - f), s, (30, 6, 44), RUBY)
    for q in range(8):
        a = math.tau * q / 8; w.plate(b + UP * 116 + on_(a, 0, 34), W.unit(on_(a, 1.5, 0.6)), on_(a, -0.4, 1), (29, 7, 46), JADE if q % 2 else RUBY)
    w.plate(b + UP * 84 - f * 16, f, UP, (6, 6, 62), GOLD)


def build(w):
    books(w)
    desert(w)
    caravan(w)
    reader(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "back of a book", "band on a book", "open book on the top", "winding road", "camel", "camel sitting down", "box of books", "flag with a letter", "sand hill", "page in the air", "tent", "carpet", "guard asleep on a pile of books", "man running with a lamp", "palm tree", "small pool", "very young camel", "only one book", "man reading under a sunshade")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Camels", "membrane": "Couldyouturnitdown", "cytoplasm": ("Scriptorium", "streams"), "sky": "Justtheonemore"}
FLORA = [
    {"species": "DesertRose", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Palm", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Acacia", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Camel", "element": "Mass", "count": 4},
    {"species": "Sidewinder", "element": "Time", "count": 3},
    {"species": "Solifuge", "element": "Charge", "count": 3},
    {"species": "Fennec", "element": "Space", "count": 2},
]
HIVES = []
