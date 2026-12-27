"""A very full restaurant, half way between the kitchen and table nine."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "neverdroppedone"
SEED = 5503
NAME = "He Has Never Dropped One Yet"
DESCRIPTION = "His name is Anselm and he has been a waiter for forty-four years. He does not make two journeys. The core is the plates. There are sixty of them, and he has got them on one hand, and he is looking straight ahead, because if you look at them they know. He has never dropped one yet. People come here for the soup, but they stay for that. The whole room goes quiet when he comes through the door. Tonight there is a banana skin. There is a roller skate, and there is a small dog who has seen a sausage, and somebody has just washed a bit of the floor and put up a sign. He knows. He has seen all of it. He has got a plan for the skate. What he does not know about is the lady at table four, who is about to push back her chair, and what she does not know is that she has been his whole reason for coming to work since April."
ORIGIN = {
    "maker": "the crane",
    "today": "who is the only one who can stand on one leg for longer",
    "needs": "a very big tower of plates with coloured rims that leans one way and then the other, a white glove with its fingers up under it, a waiter with a moustache and a bow tie, round tables on both sides in rows that go away from you with cloths and candles and people with round eyes, a floor in squares, a banana skin, a roller skate, a small dog, a sign that says WET, a fish on a dish, a jelly, a teapot, a spoon on its way down, peas on the loose, and a menu that says SOUP",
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
def tower(w):
    n = 13; lean = lambda y: np.array([52 * math.sin(y / 190.0), 0, 14 * math.sin(y / 130.0)])
    for k in range(n):
        y = -492.0 + 82 * k; c = lean(y) + UP * y; g = W.unit(UP + X * 0.10 * math.sin(k * 1.9) + Z * 0.05 * math.cos(k * 2.3)); R = 596.0 - 14 * (k % 3) - 8 * k; T = (RUBY, JADE, GOLD)[k % 3]; f = R - 86
        w.part = "rim of a plate"; w.ring(c + g * 17, g, R, 15, 20, 44, T); w.part = "pattern on a plate"; m = 22
        for q in range(m):
            a = 2 * math.pi * q / m; s = W.unit(np.cross(g, Z)); u = np.cross(g, s); o = s * math.cos(a) + u * math.sin(a); w.plate(c + g * 6 + o * (R - 26), W.unit(g * 0.8 + o * 0.6), o, (17, 9, 24), GOLD if T != GOLD else RUBY)
        w.part = "side of a plate"; w.ring(c - g * 13, g, R - 42, 24, 58, 34, W.BLUE); w.part = "foot of a plate"; w.ring(c - g * 34, g, max(430.0, f - 44), 15, 30, 26, W.BLUE)


def waiter(w):
    w.part = "white glove"; c = np.array([10.0, -636.0, 110.0])
    for k, a in enumerate((-0.5, 0.35, 1.05, 1.75, 2.5)):
        o = np.array([math.cos(a), 0, math.sin(a)]); w.rod([c + o * 150 - UP * 36, c + o * 330 - UP * 14, c + o * 470 + UP * 26], 84, 62, 72, W.BLUE, normal=UP, taper=lambda t: 1 - 0.25 * t); orb(w, c + o * 500 + UP * 38, 38, 14, W.BLUE, 11)
    orb(w, c - UP * 44, np.array([176, 74, 170]), 50, W.BLUE, 15); w.part = "button on the glove"; w.ring(c + np.array([0, -70.0, 186]), Z, 17, 14, 17, 9, GOLD); w.part = "sleeve"; d = W.unit(np.array([0.55, -1.0, 0.15]))
    for m in range(4):
        w.ring(c + d * (150 + 62 * m), d, 116 + 8 * m, 56, 22, 16, RUBY if m else GOLD)
    w.part = "eye of the waiter"; h = np.array([640.0, 330.0, 560.0]); f = W.unit(np.array([-0.45, 0.0, 1.0])); s = W.unit(np.cross(UP, f)); at_ = lambda a, b, r=1.0: h + (s * a + UP * b + f * math.sqrt(max(0.05, 1 - a * a - b * b))) * 122 * r
    for e in (-1, 1):
        w.ring(at_(0.34 * e, 0.22, 1.16), f, 12, 13, 15, 9, RUBY); w.ring(at_(0.34 * e, 0.22, 1.09), f, 30, 12, 13, 12, W.BLUE)
    w.part = "moustache"
    for e in (-1, 1):
        w.rod([at_(0.03 * e, -0.26, 1.2), at_(0.34 * e, -0.32, 1.24), at_(0.66 * e, -0.20, 1.2), at_(0.74 * e, 0.0, 1.22)], 28, 20, 25, RUBY, normal=f, taper=lambda t: 1 - 0.55 * t); w.plate(at_(0.34 * e, 0.56, 1.1), f, W.unit(s + UP * 0.2 * e), (11, 13, 54), RUBY)
        for m in range(3):
            w.plate(at_(0.42 * e, 0.90 - 0.02 * m, 1.02) + UP * 12 * m, W.unit(UP + f * 0.5), W.unit(s + f * 0.3 * m), (22, 12, 74), JADE)
    w.part = "nose of the waiter"; w.rod([at_(0, 0.18, 1.12), at_(0, -0.10, 1.26)], 30, 26, 20, GOLD, normal=f); w.part = "face of the waiter"; orb(w, h, np.array([118, 132, 118]), 74, GOLD, 14); w.part = "bow tie"; c = h - UP * 174 + f * 60
    for e in (-1, 1):
        w.plate(c + s * 42 * e, f, UP, (28, 14, 56), RUBY); w.plate(c + s * 72 * e, f, UP, (24, 14, 84), RUBY)
    w.ring(c, f, 14, 17, 17, 8, GOLD); w.part = "shirt front"; w.plate(c - UP * 96 - f * 14, f, UP, (128, 14, 118), W.BLUE)
    for e in (-1, 1):
        w.plate(c - UP * 96 + s * 120 * e - f * 28, W.unit(f + s * 0.4 * e), W.unit(UP + s * 0.2 * e), (92, 16, 146), JADE)


def room_(w):
    k = 0
    for e in (-1, 1):
        for q in range(5):
            c = np.array([830.0 * e, -330.0 + 24 * q, 520.0 - 250 * q])
            if not 640 < np.linalg.norm(c) < 1010:
                continue
            T = (RUBY, JADE, GOLD)[k % 3]; w.part = "candle"; w.rod([c + UP * 22, c + UP * 74], 20, 20, 26, W.BLUE, normal=Z); w.plate(c + UP * 96, Z, UP, (15, 13, 32), GOLD); w.part = "little plate"
            for a in (0.8, 2.4):
                w.ring(c + np.array([math.cos(a) * 66, 14, math.sin(a) * 66]), UP, 22, 8, 12, 9, W.BLUE)
            w.part = "table cloth"; w.ring(c, UP, 66, 14, 124, 14, T); w.ring(c - UP * 44, UP, 128, 74, 11, 18, T); w.part = "round eye of a guest"
            for j, (dx, dz) in enumerate(((60.0 * e, -118.0), (120.0 * e, 60.0))):
                h = c + np.array([dx, 116.0, dz]); f = W.unit(np.array([-0.7 * e, 0.25, 0.75])); s = W.unit(np.cross(UP, f))
                if np.linalg.norm(h) > 1100:
                    continue
                w.part = "round eye of a guest"
                for g in (-1, 1):
                    p = h + (s * 0.42 * g + f * 0.98 + UP * 0.2) * 44; w.ring(p + f * 6, f, 5, 8, 9, 6, RUBY); w.ring(p, f, 15, 8, 9, 9, W.BLUE)
                w.ring(h + (f * 1.02 - UP * 0.42) * 44, f, 8, 9, 9, 7, RUBY); w.part = "guest"; orb(w, h, np.array([40, 44, 40]), 20, GOLD if T != GOLD else JADE, 10); w.ring(h - UP * 72, UP, 46, 52, 13, 10, (JADE, RUBY, W.BLUE)[(k + j) % 3])
            k += 1
    w.part = "square of the floor"
    for i in range(-4, 5):
        for j in range(-4, 5):
            p = np.array([168.0 * i, -800.0, 168.0 * j]); q = np.linalg.norm(p)
            if q < 1110:
                w.plate(p, UP, X, (160, 13, 160), W.BLUE if (i + j) % 2 else JADE)


def danger(w):
    w.part = "banana skin"; c = np.array([-330.0, -530.0, 660.0]); orb(w, c + UP * 34, np.array([24, 32, 24]), 12, GOLD, 10)
    for k in range(4):
        a = 0.5 + 1.57 * k; o = np.array([math.cos(a), 0, math.sin(a)]); w.rod([c + UP * 26 + o * 14, c + UP * 34 + o * 54, c + o * 98 - UP * 6, c + o * 142 - UP * 34], 42, 11, 32, GOLD, normal=UP, taper=lambda t: 1 - 0.55 * t)
    w.part = "roller skate"; c = np.array([600.0, -500.0, 640.0]); w.plate(c, UP, X, (70, 15, 190), W.BLUE)
    for x in (-62.0, 62.0):
        for z in (-32.0, 32.0):
            w.ring(c + np.array([x, -38, z]), Z, 21, 20, 18, 10, RUBY)
    for m in range(3):
        w.plate(c + np.array([20.0 + 14 * m, 26 + 30 * m, 0]), UP, X, (62, 28, 136 - 28 * m), JADE)
    w.part = "small dog"; c = np.array([330.0, -520.0, 690.0]); h = c + np.array([-70.0, 66, 26])
    for e in (-1, 1):
        w.ring(h + np.array([17.0 * e - 8, 12, 42]), Z, 7, 9, 12, 8, RUBY); w.plate(h + np.array([42.0 * e, 6, 0]), W.unit(X * e + Z * 0.3), UP, (30, 12, 66), JADE)
    w.plate(h + np.array([-10.0, -14, 60]), Z, X, (28, 40, 38), W.BLUE); w.plate(h + np.array([-10.0, -4, 86]), Z, X, (13, 11, 20), RUBY); orb(w, h, np.array([42, 42, 40]), 20, GOLD, 10); orb(w, c + np.array([20.0, 0, 0]), np.array([76, 42, 40]), 26, GOLD, 11); w.rod([c + np.array([92.0, 20, 0]), c + np.array([128.0, 74, 0])], 13, 13, 26, GOLD, normal=Z)
    for x in (-24.0, 62.0):
        w.plate(c + np.array([x, -62, 10]), Z, UP, (18, 18, 50), GOLD)
    w.part = "word on the sign"; c = np.array([-610.0, -430.0, 640.0]); g = W.unit(np.array([0.35, 0.15, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); write_(w, "WET", c + g * 15, g, u, 9, 11, RUBY); w.part = "wet floor sign"
    for m in range(3):
        w.plate(c + u * (66 * m - 66), g, s, (62, 11, 190 - 30 * (m - 1)), GOLD)
    w.part = "spoon on its way down"; c = np.array([-430.0, 170.0, 740.0]); d = W.unit(np.array([0.5, -1.0, 0.1])); orb(w, c + d * 76, np.array([30, 42, 15]), 14, W.BLUE, 9); w.rod([c + d * 34, c - d * 100], 15, 11, 44, W.BLUE, normal=Z)
    for m in range(3):
        w.rod([c - d * (120 + 24 * m) + X * (22 * m - 22), c - d * (178 + 24 * m) + X * (22 * m - 22)], 6, 6, 30, JADE, normal=Z)
    w.part = "pea on the loose"; r = np.random.default_rng(3)
    for k in range(16):
        orb(w, np.array([-460.0 + 62 * k, r.uniform(-500, -440), r.uniform(690, 760)]), 12, 6, JADE, 7)


def supper(w):
    b = np.array([0.0, 600.0, 0.0]); w.part = "fish on a dish"; c = b + np.array([-270.0, 40, 330.0]); w.ring(c - UP * 40, UP, 150, 13, 34, 20, GOLD)
    for m in range(6):
        w.ring(c + X * (44 * m - 120), X, (26, 46, 56, 50, 36, 20)[m], 40, 14, (9, 12, 13, 12, 10, 8)[m], RUBY if m % 2 else W.BLUE)
    for e in (-1, 1):
        w.plate(c + np.array([150.0, 26 * e, 0]), Z, W.unit(X + UP * 0.8 * e), (30, 12, 66), RUBY)
    w.ring(c + np.array([-104.0, 16, 50]), Z, 10, 9, 12, 9, GOLD); w.part = "jelly that wobbles"; c = b + np.array([210.0, 0, 330.0])
    for m in range(5):
        w.ring(c + np.array([9.0 * math.sin(m * 1.3), 36 * m, 0]), UP, 112 - 17 * m, 32, 28, 15, RUBY if m % 2 else JADE)
    orb(w, c + UP * 190, 21, 9, GOLD, 9); w.part = "teapot"; c = np.array([-20.0, 770.0, 250.0]); orb(w, c, np.array([88, 70, 84]), 46, W.BLUE, 13); w.rod([c + X * 84 - UP * 14, c + X * 130 + UP * 10, c + X * 158 + UP * 58], 30, 28, 28, GOLD, normal=Z); w.rod([c - X * 84 + UP * 34, c - X * 146 + UP * 24, c - X * 140 - UP * 30, c - X * 82 - UP * 36], 20, 18, 28, GOLD, normal=Z); w.ring(c + UP * 72, UP, 36, 13, 18, 11, RUBY); orb(w, c + UP * 98, 15, 7, GOLD, 9); w.part = "menu"; c = np.array([-660.0, 420.0, 600.0]); g = W.unit(np.array([0.4, -0.2, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); write_(w, "SOUP", c + g * 15 + u * 60, g, u, 8, 11, GOLD)
    for m in range(4):
        w.plate(c + g * 13 - u * (10 + 34 * m), g, s, (9, 8, 128 - 24 * (m % 2)), JADE)
    w.plate(c, g, u, (216, 9, 268), W.BLUE)


def build(w):
    tower(w)
    waiter(w)
    danger(w)
    supper(w)
    room_(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "rim of a plate", "pattern on a plate", "side of a plate", "foot of a plate", "white glove", "button on the glove", "sleeve", "eye of the waiter", "moustache", "nose of the waiter", "face of the waiter", "bow tie", "shirt front", "candle", "little plate", "table cloth", "round eye of a guest", "guest", "square of the floor", "banana skin", "roller skate", "small dog", "word on the sign", "wet floor sign", "spoon on its way down", "pea on the loose", "fish on a dish", "jelly that wobbles", "teapot", "menu")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Sushibelt", "membrane": "Restaurant", "cytoplasm": ("Spoon", "rings"), "sky": "Cupcakes"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Lycosa", "element": "Mass", "count": 3},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
