"""The inside of a round hat box, on top of a wardrobe, since the spring of 1911."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "onlyworeitonce"
SEED = 5480
NAME = "She Only Wore It Once"
DESCRIPTION = "It was for a wedding, and it was not her wedding. The core is the hat. It has got cherries on, and a rose, and a veil, and a whole bird. The bird is not a real one. It has got a real opinion. It sat on the top of that hat in the second row, and everybody behind it had to look at the wedding round the edge, and somebody at the back said something about it, and somebody next to him laughed. He had a nice laugh. He carried the box home for her. He wrote to her, afterwards, and she wrote to him, and she did not post it. It is under the hat. The bird has read it. It is a very good letter. The bird has been trying to think, ever since, how you would get a thing like that out of a box with a lid on."
ORIGIN = {
    "maker": "the bird",
    "today": "that has read the letter",
    "needs": "a wide hat with a rolled brim and a tall crown and a band with a bow, a whole bird on the top with its wings up and a long tail, cherries on stalks, a big rose, a veil with spots that hangs over the front, a round box with stripes that goes away behind it, sheets of tissue paper all scrunched up, a letter with a heart for a seal and no stamp, cords with tassels, a lid just off, long hat pins with coloured heads, a pair of gloves with buttons, a fan, a photograph in a frame, moth balls, and a moth who does not care for them",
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
def hat(w):
    ring = lambda a: (np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)])); r = np.random.default_rng(11); w.part = "bow on the hat"; c = np.array([-330.0, -110.0, 470.0]); f = W.unit(c * np.array([1, 0, 1])); s = W.unit(np.cross(UP, f)); orb(w, c + f * 20, 34, 16, RUBY, 12)
    for e in (-1, 1):
        for v in (-1, 1):
            for q in range(5):
                h = (14, 34, 48, 46, 24)[q]; w.plate(c + s * e * (44 + 32 * q) + UP * h * v + f * (10 - 3 * q), f, W.unit(s * e + UP * v * (0.7 - 0.4 * q)), (15, 30, 36), RUBY)
    w.part = "cherry"
    for q in range(7):
        a = 0.30 + 0.17 * q; o, t = ring(a); c = o * (590 + 12 * (q % 2)) + UP * (-20 - 62 * (q % 3)); orb(w, c, 38, 24, RUBY, 12); w.plate(c + W.unit(np.array([0.3, 0.5, 1.0])) * 38, W.unit(np.array([0.3, 0.5, 1.0])), X, (9, 6, 13), W.BLUE); w.rod([c + UP * 38, c + UP * 92 - t * 14, o * 570 + UP * 130], 8, 8, 34, JADE, normal=o)
    w.part = "rose on the hat"; o0, t0 = ring(0.02); c0 = o0 * 560 + UP * -60
    for m, (n, R, L) in enumerate(((3, 14, 30), (5, 38, 42), (8, 66, 48), (10, 94, 54))):
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * m) / n; o = t0 * math.cos(a) + UP * math.sin(a); w.plate(c0 + o * R + o0 * (52 - 16 * m), W.unit(o + o0 * (0.4 + 0.3 * m)), np.cross(o0, o), (44, 11, L), GOLD if m % 2 else W.BLUE)
    w.part = "band of the hat"; n = 44
    for m in range(3):
        for q in range(n):
            o, t = ring(2 * math.pi * (q + 0.5 * (m % 2)) / n); w.plate(o * 512 + UP * (-160 + 58 * m), o, t, (54, 26, 2 * math.pi * 512 / n - 5), JADE if m != 1 else W.BLUE)
    w.part = "crown of the hat"
    for m in range(9):
        b = 0.10 + 0.155 * m; R = 500 * math.cos(b); k = max(6, int(2 * math.pi * R / 74))
        for q in range(k):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / k; o, t = ring(a); d = o * math.cos(b) + UP * math.sin(b); w.plate(d * 498 + UP * 18, d, t, (72, 22, 2 * math.pi * R / k - 5), GOLD if m % 3 else RUBY)
    w.part = "rolled brim"
    for m in range(4):
        R = 540 + 62 * m; k = int(2 * math.pi * R / 86); y = -206 - 10 * m + 9 * m * m
        for q in range(k):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / k; o, t = ring(a); w.plate(o * R + UP * (y + 14 * math.sin(3 * a)), W.unit(UP - o * (0.32 * m - 0.2)), t, (60, 18, 2 * math.pi * R / k - 5), GOLD if m < 3 else RUBY)
    w.part = "under the hat"
    for i in range(300):
        v = 1 - 2 * (i + 0.5) / 300; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if v < 0.2:
            w.plate(d * 474, d, W.unit(np.cross(d, UP) + 0.01 * X), (74, 15, 76), JADE)
    w.part = "bird with an opinion"; c = np.array([30.0, 588.0, 270.0]); orb(w, c, np.array([128, 78, 74]), 40, JADE, 14); h = c + np.array([-128.0, 84, 20]); orb(w, h, 54, 26, JADE, 12); w.ring(h + np.array([-14.0, 12, 52]), Z, 13, 12, 18, 9, GOLD); w.ring(h + np.array([-14.0, 12, 60]), Z, 5, 10, 8, 6, RUBY); w.plate(h + np.array([-72.0, -6, 8]), Z, W.unit(-X - UP * 0.2), (22, 20, 52), GOLD)
    for q in range(3):
        w.rod([h + np.array([8.0 + 12 * q, 50, 0]), h + np.array([24.0 + 30 * q, 116 - 8 * q, 0])], 8, 8, 30, RUBY, normal=Z); orb(w, h + np.array([26.0 + 33 * q, 130 - 8 * q, 0]), 11, 6, GOLD, 8)
    w.part = "wing that is up"
    for e in (-1, 1):
        for q in range(7):
            g = W.unit(np.array([0.10 + 0.17 * q, 1.0 - 0.10 * q, 0.62 * e])); b = c + np.array([-34.0 + 17 * q, 60, 40 * e])
            for m in range(4):
                w.plate(b + g * (34 + 50 * m), W.unit(np.cross(g, X) + 0.2 * Z * e), g, (30 - 5 * m, 9, 48), (JADE, W.BLUE, RUBY, W.BLUE)[m])
    w.part = "long tail"
    for q in range(5):
        P = [c + np.array([124.0, 6 + 12 * q - 24, 0]), c + np.array([240.0, 40 + 34 * q - 90, -10 * q]), c + np.array([360.0, 20 + 58 * q - 170, -20 * q]), c + np.array([440.0, -50 + 74 * q - 240, -30 * q])]; w.rod(P, 26, 9, 46, lambda i, n, q=q: RUBY if (i + q) % 3 == 0 else JADE, normal=Z)


def veil(w):
    w.part = "veil"; K = 15
    for i in range(K):
        a = -0.95 + 1.9 * i / (K - 1)
        for m in range(7):
            o = np.array([math.sin(a), 0, math.cos(a)]); t = np.array([math.cos(a), 0, -math.sin(a)]); p = o * (742 + 8 * math.sin(i)) + UP * (-226 - 48 * m)
            for e in (-1, 1):
                w.plate(p + t * 25 * e * (1 if m % 2 else -1), o, W.unit(UP + t * 0.95 * e), (4, 4, 62), W.BLUE)
    w.part = "spot of the veil"
    for i in range(6):
        for m in range(3):
            a = -0.8 + 0.32 * i + 0.16 * (m % 2); o = np.array([math.sin(a), 0, math.cos(a)]); w.ring(o * 756 + UP * (-270 - 96 * m), o, 7, 7, 14, 6, RUBY)


def box_(w):
    n = 40
    for k in range(7):
        y = -560.0 + 178 * k
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; o = np.array([math.cos(a), 0, math.sin(a)]); p = o * 905 + UP * y
            if o[2] > 0.50 or not 640 < np.linalg.norm(p) < 1094:
                continue
            w.part = "stripe of the box"; w.plate(p, o, UP, (2 * math.pi * 905 / n - 8, 14, 168), (RUBY, W.BLUE)[q % 2])
    w.part = "floor of the box"
    for m in range(4):
        R = 230 + 170 * m; k = int(2 * math.pi * R / 170)
        for q in range(k):
            a = 2 * math.pi * q / k; p = np.array([math.cos(a) * R, -690.0, math.sin(a) * R])
            if np.linalg.norm(p) < 1085:
                w.plate(p, UP, np.array([-math.sin(a), 0, math.cos(a)]), (156, 12, 2 * math.pi * R / k - 8), JADE)
    r = np.random.default_rng(1911); w.part = "tissue paper"
    for i in range(130):
        a = r.uniform(0, 6.28); R = r.uniform(560, 830); y = r.uniform(-640, -520); p = np.array([math.cos(a) * R, y, math.sin(a) * R])
        if 660 < np.linalg.norm(p) < 1060:
            w.plate(p, W.unit(np.array([r.uniform(-1, 1), r.uniform(0.2, 1), r.uniform(-1, 1)])), W.unit(np.cross(np.array([r.uniform(-1, 1), 0.3, r.uniform(-1, 1)]), UP)), (r.uniform(40, 80), 5, r.uniform(50, 100)), W.BLUE)
    w.part = "lid just off"; c = np.array([-430.0, 760.0, 380.0]); g = W.unit(np.array([0.5, -0.8, 0.5]))
    for m in range(3):
        w.ring(c, g, 60 + 62 * m, 11, 56, 12 + 8 * m, RUBY if m != 1 else W.BLUE)
    w.ring(c + g * 26, g, 216, 52, 13, 30, GOLD)


def keepsakes(w):
    w.part = "letter that was not posted"; c = np.array([330.0, -520.0, 740.0]); f = W.unit(np.array([-0.1, 0.55, 1.0])); s = W.unit(np.array([1.0, 0.15, 0])); s = W.unit(s - f * np.dot(s, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.plate(c + f * 11 + s * 46 * e + u * 26, f, W.unit(s * e + u * 0.75), (7, 7, 118), JADE)
    w.plate(c, f, s, (132, 9, 196), W.BLUE); w.part = "heart for a seal"
    for e in (-1, 1):
        w.plate(c + f * 20 + s * 9 * e - u * 6, f, W.unit(u + s * 0.8 * e), (20, 11, 36), RUBY)
    w.part = "hat pin"
    for q in range(3):
        c = np.array([610.0 + 44 * q, 200.0 - 60 * q, 600.0]); g = W.unit(np.array([0.25 + 0.2 * q, 1.0, 0.1])); w.rod([c - g * 150, c + g * 110], 8, 8, 52, W.BLUE, normal=Z); orb(w, c + g * 134, 24, 13, (RUBY, JADE, GOLD)[q], 11)
    w.part = "glove with buttons"
    for q in range(2):
        c = np.array([-560.0 - 60 * q, -330.0 + 90 * q, 660.0 - 30 * q]); f = W.unit(np.array([0.4, 0.3, 1.0])); g = W.unit(np.array([0.5 - 0.3 * q, 1.0, -0.3])); g = W.unit(g - f * np.dot(f, g)); s = np.cross(g, f); w.plate(c, f, g, (62, 20, 70), GOLD); w.rod([c - g * 40, c - g * 170], 58, 20, 44, GOLD, normal=f)
        for m in range(4):
            w.plate(c + s * (16 * m - 24) + g * (66 - 5 * abs(m - 1.5)), f, W.unit(g + s * 0.1 * (m - 1.5)), (13, 16, 62), GOLD)
        w.plate(c - s * 42 + g * 6, f, W.unit(g - s * 0.7), (14, 16, 50), GOLD)
        for m in range(4):
            w.ring(c - g * (56 + 28 * m) + f * 15, f, 5, 7, 8, 6, RUBY)
    w.part = "fan"; c = np.array([620.0, -330.0, 650.0]); f = W.unit(np.array([-0.4, 0.2, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in range(11):
        a = 0.35 + 2.45 * q / 10; o = s * math.cos(a) + u * math.sin(a); w.plate(c + o * 74 - u * 60, f, o, (8, 8, 96), GOLD); w.plate(c + o * 158 - u * 60, W.unit(f + np.cross(f, o) * 0.35 * (-1) ** q), o, (34, 7, 72), JADE if q % 2 else RUBY)
    w.part = "photograph in a frame"; c = np.array([-640.0, 130.0, 590.0]); f = W.unit(np.array([0.45, 0, 1.0])); s = W.unit(np.cross(UP, f))
    for e in (-1, 1):
        w.plate(c + s * 66 * e, f, UP, (18, 20, 176), GOLD); w.plate(c + UP * 80 * e, f, s, (18, 20, 118), GOLD)
    w.plate(c - f * 6, f, UP, (114, 7, 142), JADE); w.part = "photograph in a frame"; orb(w, c + f * 14 + UP * 22, np.array([23, 27, 12]), 10, W.BLUE, 10); w.plate(c + f * 10 - UP * 36, f, s, (52, 13, 84), RUBY); w.plate(c + f * 26 + UP * 10, f, s, (6, 6, 26), RUBY); w.part = "moth who does not care"; c = np.array([-170.0, -560.0, 790.0]); w.plate(c, Z, UP, (13, 13, 58), RUBY)
    for e in (-1, 1):
        for q in range(3):
            w.plate(c + np.array([(26.0 + 20 * q) * e, 16 - 6 * q, 4]), W.unit(Z + X * 0.4 * e), W.unit(UP * 1.0 + X * 0.6 * e), (19, 6, 62 - 13 * q), GOLD); w.plate(c + np.array([(22.0 + 15 * q) * e, -28, 4]), W.unit(Z + X * 0.4 * e), W.unit(-UP + X * 0.6 * e), (15, 6, 38 - 8 * q), W.BLUE)
    w.part = "moth ball"
    for q in range(6):
        orb(w, np.array([-60.0 + 46 * q, -600.0 - 14 * (q % 2), 770.0]), 16, 9, W.BLUE, 9)
    w.part = "tassel"
    for e in (-1, 1):
        c = np.array([760.0 * e, 420.0, 420.0]); w.rod([c + UP * 190, c + UP * 30], 14, 14, 34, GOLD, normal=Z); orb(w, c, 26, 13, RUBY, 11)
        for q in range(8):
            a = 2 * math.pi * q / 8; w.plate(c + np.array([math.cos(a) * 17, -64, math.sin(a) * 17]), np.array([math.cos(a), 0, math.sin(a)]), UP, (10, 8, 82), GOLD)


def build(w):
    hat(w)
    veil(w)
    keepsakes(w)
    box_(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bow on the hat", "cherry", "rose on the hat", "band of the hat", "crown of the hat", "rolled brim", "under the hat", "bird with an opinion", "wing that is up", "long tail", "veil", "spot of the veil", "stripe of the box", "floor of the box", "tissue paper", "lid just off", "letter that was not posted", "heart for a seal", "hat pin", "glove with buttons", "fan", "photograph in a frame", "moth who does not care", "moth ball", "tassel")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Jackinthebox", "membrane": "Lostproperty", "cytoplasm": ("Cherries", "streams"), "sky": "Snowmen"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.59},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
