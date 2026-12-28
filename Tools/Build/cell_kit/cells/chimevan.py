"""The back of an ice cream van, on the front at Filey, in the rain."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "chimevan"
SEED = 5449
NAME = "It Has Been Playing the Same One Since May"
DESCRIPTION = "It is stuck. It plays the first eight notes, and then it plays them again. It has been doing it since the second of May. Mr Rossi has had the lid off it. He has hit it with a wafer tin. He has asked a man. The core is the big one off the roof, with the chocolate stick in it, and it has had to come inside because of the wind. There is a wasp on it. There is a queue. It is raining, and there are four children and a nun at the hatch, and every one of them is humming it. He does not hear it now. He heard it stop once, for a second, in July, and he woke up. He had been asleep at the time, at home, eleven miles away."
ORIGIN = {
    "maker": "the wasp",
    "today": "who is not in the queue",
    "needs": "an enormous ice cream in a cone with a waffle pattern, a swirl that goes round to a point, a chocolate stick in the side of it and a cherry, the inside of a van with ribs and a rounded roof that runs away to a windscreen, a hatch with a striped awning and four children and a nun looking in, a chart of lollies, a row of cones stacked in each other, a big tap for the ice cream, jars of sprinkles and sauce, a music box with a drum of pins and a comb, notes coming out of it, eight and then the same eight, a steering wheel, a man in a paper hat with a tin, rain, and a wasp",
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
def cornet(w):
    """The swirl is the ball; the cone comes down below it."""
    w.part = "cherry"; orb(w, np.array([0, 742.0, 60.0]), 56, 34, RUBY, 14); w.rod([np.array([0, 806.0, 60.0]), np.array([40.0, 880.0, 60.0])], 10, 10, 30, JADE, normal=Z); w.part = "chocolate stick"; g = W.unit(np.array([-0.62, 0.92, 0.42])); c = np.array([-210.0, 330.0, 370.0])
    for m in range(9):
        q = c + g * (30 + 44 * m); s = W.unit(np.cross(g, Z)); u = np.cross(g, s)
        for e in range(4):
            o = s * math.cos(e * math.pi / 2 + 0.5) + u * math.sin(e * math.pi / 2 + 0.5); w.plate(q + o * 34, o, g, (44, 22, 40), RUBY)
    w.part = "rim of the cone"
    for m in range(1):
        w.ring(np.array([0, -352.0 - 34 * m, 0]), UP, 446 - 22 * m, 30, 36, 34, GOLD)
    w.part = "swirl of ice cream"; T = 6.0; n = 380
    for i in range(n):
        t = i / (n - 1.0); a = 2 * math.pi * T * t; y = -300 + 900 * t; R = 560 * (1 - t) ** 0.55 * (0.80 + 0.2 * math.sin(math.pi * min(1, t * 2.4))); R = max(R, 26)
        c = np.array([R * math.sin(a), y, R * math.cos(a)]); o = np.array([math.sin(a), 0, math.cos(a)]); t2 = W.unit(np.array([math.cos(a), 0.18, -math.sin(a)]))
        if np.linalg.norm(c) < 436:
            c = c * 440 / np.linalg.norm(c)
        w.plate(c + o * 14 + UP * 34, W.unit(o + UP * 0.75), t2, (74, 26, max(20, 2 * math.pi * R * T / n * 1.0 - 4)), W.BLUE); w.plate(c + o * 40 - UP * 24, W.unit(o - UP * 0.30), t2, (62, 26, max(20, 2 * math.pi * R * T / n * 1.0 - 4)), W.BLUE if i % 9 else JADE)
    w.part = "waffle of the cone"
    for m in range(8):
        y = -400.0 - 58 * m; R = 400 - 48 * m; n = max(7, int(2 * math.pi * R / 74))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; o = W.unit(np.array([math.sin(a), -0.6, math.cos(a)])); t = np.array([math.cos(a), 0, -math.sin(a)]); u = np.cross(o, t); c = np.array([R * math.sin(a), y, R * math.cos(a)])
            for e in (-1, 1):
                w.plate(c + o * 13 * e, o, W.unit(u + t * 0.8 * e), (15, 20, 92), GOLD)


def van(w):
    """Ribs with rounded corners, one after the other, to the windscreen."""
    w.part = "rib of the van"; n = 38
    for k in range(9):
        z = 640.0 - 138 * k
        for q in range(n):
            b = 2 * math.pi * (q + 0.5) / n; cx, cy = math.cos(b), math.sin(b); s = (abs(cx) ** 3.4 + abs(cy) ** 3.4) ** (-1 / 3.4); p = np.array([770 * s * cx, 700 * s * cy, z]); b2 = b + 0.01; s2 = (abs(math.cos(b2)) ** 3.4 + abs(math.sin(b2)) ** 3.4) ** (-1 / 3.4); t = W.unit(np.array([770 * s2 * math.cos(b2), 700 * s2 * math.sin(b2), z]) - p); N = np.array([t[1], -t[0], 0.0])
            if not 640 < np.linalg.norm(p) < 1090:
                continue
            hatch = cx < -0.55 and abs(cy) < 0.62 and k in (1, 2, 3)
            w.part = "rib of the van"
            if not hatch:
                w.plate(p, N, t, (34, 34, 106 * s), JADE if k % 2 else RUBY)
            c = p - Z * 69
            if hatch or (cx < -0.55 and abs(cy) < 0.62 and k == 0) or np.linalg.norm(c) > 1085:
                continue
            if q % 3 == 0:
                w.part = "panel of the van"; w.plate(c, N, Z, (62, 13, 88), (GOLD, W.BLUE)[(q // 3 + k) % 2])
    w.part = "windscreen"
    for e in (-1, 1):
        w.rod([np.array([620.0 * e, 60.0, -760.0]), np.array([560.0 * e, 520.0, -690.0]), np.array([20.0 * e, 580.0, -690.0])], 34, 34, 70, W.BLUE, normal=Z)
    w.part = "steering wheel"; c = np.array([440.0, 640.0, -330.0]); w.ring(c, W.unit(Z + UP * 0.4), 108, 22, 24, 20, RUBY)


def custom(w):
    w.part = "striped awning"
    for q in range(8):
        z = 560.0 - 56 * q; w.plate(np.array([-690.0, 372.0, z]), W.unit(UP - X * 0.8), W.unit(np.array([-0.8, -1.0, 0]) * -1), (50, 14, 150), RUBY if q % 2 else W.BLUE); w.plate(np.array([-636.0, 302.0, z]), X, UP, (40, 12, 40), RUBY if q % 2 else W.BLUE)
    w.part = "counter"
    for q in range(4):
        w.plate(np.array([-690.0, -270.0, 520.0 - 108 * q]), UP, Z, (120, 24, 100), GOLD)
    for i, (x, z, T, k, H) in enumerate(((-690.0, 545.0, JADE, 1.15, RUBY), (-705.0, 430.0, GOLD, 1.35, W.BLUE), (-700.0, 315.0, RUBY, 1.05, JADE), (-720.0, 205.0, JADE, 1.25, GOLD))):
        w.part = "child at the hatch"; folk(w, np.array([x, -246.0, z]), W.unit(np.array([1.0, 0, 0.9])), T, k, H)
    w.part = "nun"; c = np.array([-740.0, -40.0, 90.0]); orb(w, c + UP * 170, 52, 26, GOLD, 12)
    for q in range(9):
        a = 0.2 + 2.74 * q / 8; w.plate(c + UP * 176 + np.array([0, math.sin(a) * 72, 0]) + W.unit(np.array([1.0, 0, -1.0])) * math.cos(a) * 72, W.unit(UP * math.sin(a) + W.unit(np.array([1.0, 0, -1.0])) * math.cos(a)), W.unit(np.array([1.0, 0, 1.0])), (34, 14, 90), W.BLUE)
    for m in range(4):
        w.ring(c + UP * (92 - 46 * m), UP, 50 + 14 * m, 42, 14, 12, RUBY)


def shop(w):
    r = np.random.default_rng(15); w.part = "chart of lollies"; c = np.array([640.0, 300.0, 520.0]); f = W.unit(np.array([-1.0, 0, 0.8])); s = np.cross(UP, f); w.plate(c, f, UP, (240, 14, 300), W.BLUE); w.part = "lolly on the chart"
    for i in range(3):
        for j in range(3):
            p = c + f * 16 + s * (76 * i - 76) + UP * (94 * j - 82); T = (RUBY, JADE, GOLD)[(i + j) % 3]
            if (i + 2 * j) % 3 == 0:
                w.ring(p, f, 21, 14, 20, 9, T)
            else:
                w.plate(p, f, UP, (34, 14, 52), T)
            w.plate(p - UP * 40, f, UP, (8, 10, 24), GOLD if T != GOLD else RUBY)
    w.part = "cones in a stack"
    for j in range(3):
        for q in range(7):
            c = np.array([470.0 + 88 * j, -300.0 + 30 * q, 640.0 - 40 * j]); w.ring(c, UP, 38, 15, 9, 10, JADE)
        w.rod([np.array([470.0 + 88 * j, -320.0, 640.0 - 40 * j]), np.array([470.0 + 88 * j, -400.0, 640.0 - 40 * j])], 40, 40, 26, GOLD, normal=Z, taper=lambda t: 1 - 0.75 * t)
    w.part = "tap for the ice cream"; c = np.array([660.0, -40.0, 520.0]); w.plate(c, W.unit(np.array([-1.0, 0, 0.8])), UP, (130, 90, 190), JADE); w.rod([c + np.array([-52.0, 10, 42]), c + np.array([-104.0, 10, 84]), c + np.array([-104.0, -46, 84])], 30, 30, 28, W.BLUE, normal=Z); w.rod([c + np.array([-88.0, 34, 72]), c + np.array([-130.0, 110, 100])], 15, 15, 34, RUBY, normal=Z); orb(w, c + np.array([-136.0, 126, 104]), 22, 12, RUBY, 9)
    w.part = "jar of sprinkles"
    for q in range(4):
        c = np.array([-560.0 + 78 * q, -470.0, 690.0 + 12 * q]); T = (RUBY, JADE, GOLD, W.BLUE)[q]
        for m in range(3):
            w.ring(c + UP * (28 * m - 28), UP, 32, 24, 9, 10, T if m < 2 else W.BLUE)
        w.plate(c + UP * 52, UP, X, (44, 12, 44), GOLD)
    w.part = "music box"; c = np.array([-120.0, -600.0, 760.0]); w.plate(c - UP * 40, UP, X, (150, 14, 330), JADE); w.part = "drum of pins"
    for q in range(11):
        a = 2 * math.pi * q / 11; o = np.array([0, math.cos(a), math.sin(a)]); w.plate(c + UP * 26 + o * 44, o, X, (22, 12, 250), GOLD)
        for m in range(3):
            w.plate(c + UP * 26 + o * 55 + X * (-100 + 80 * m + 9 * (q % 5)), o, X, (8, 12, 8), RUBY)
    w.part = "comb"
    for q in range(12):
        w.plate(c + np.array([-110.0 + 20 * q, -18, 82]), UP, Z, (12, 9, 40 + 2.4 * q), W.BLUE)
    w.part = "note, the same eight"
    for k in range(2):
        for q in range(8):
            t = (q + 8 * k) / 15.0; a = 3.55 + 2.2 * t + 0; p = np.array([700 * math.cos(-0.65 + 3.35 * t), 90 + 620 * math.sin(-0.65 + 3.35 * t) + (0, 34, 60, 34, 60, 90, 34, 0)[q], 560.0])
            if np.linalg.norm(p) > 1060 or p[0] < -480:
                continue
            orb(w, p, np.array([22, 17, 12]), 10, RUBY if k else JADE, 9); w.plate(p + np.array([19.0, 40, 0]), Z, UP, (7, 7, 76), RUBY if k else JADE); w.plate(p + np.array([32.0, 66, 0]), Z, W.unit(X - UP * 0.9), (9, 7, 28), RUBY if k else JADE)
    w.part = "Mr Rossi with a tin"; c = np.array([420.0, -480.0, 700.0]); folk(w, c - UP * 60, W.unit(np.array([-0.6, 0, 1.0])), RUBY, 1.6, W.BLUE); w.part = "wafer tin"; w.plate(c + np.array([-60.0, 110, 50]), Z, UP, (56, 44, 66), GOLD)
    w.part = "wasp"; c = np.array([330.0, 430.0, 520.0])
    for m in range(6):
        w.ring(c + X * (24 * m - 60) - UP * 3 * m, X, (15, 25, 30, 28, 21, 11)[m], 21, 11, 10, GOLD if m % 2 else RUBY)
    orb(w, c - X * 92 + UP * 4, 24, 14, GOLD, 9)
    for e in (-1, 1):
        w.plate(c + np.array([-20.0, 54, 26 * e]), W.unit(UP * 0.3 + Z), W.unit(X * 0.8 + UP), (34, 7, 100), W.BLUE); w.rod([c + np.array([-104.0, 20, 8 * e]), c + np.array([-134.0, 48, 18 * e])], 6, 6, 18, RUBY, normal=Z)
    w.part = "rain"
    for q in range(60):
        p = np.array([r.uniform(-1000, -790), r.uniform(-300, 640), r.uniform(-300, 480)])
        if np.linalg.norm(p) < 1080:
            w.plate(p, Z, W.unit(UP + X * 0.2), (7, 7, 46), W.BLUE)


def build(w):
    cornet(w)
    shop(w)
    custom(w)
    van(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cherry", "chocolate stick", "swirl of ice cream", "waffle of the cone", "rim of the cone", "rib of the van", "panel of the van", "windscreen", "steering wheel", "striped awning", "counter", "child at the hatch", "nun", "chart of lollies", "lolly on the chart", "cones in a stack", "tap for the ice cream", "jar of sprinkles", "music box", "drum of pins", "comb", "note, the same eight", "Mr Rossi with a tin", "wafer tin", "wasp", "rain")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Icecreamvan", "membrane": "Idontknowhowitstaysup", "cytoplasm": ("Cherries", "streams"), "sky": "Notthefishone"}
FLORA = [
    {"species": "Strawberry", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Cotton", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Marram", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Dachshund", "element": "Space", "count": 2},
]
HIVES = []
