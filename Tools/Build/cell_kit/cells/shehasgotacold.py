"""A clearing in a wood, on the second night, with nine scouts and one tin of matches that got wet."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "shehasgotacold"
SEED = 5607
NAME = "She Has Got a Cold"
DESCRIPTION = "They found her under the wood pile, and she is about the size of a pig. The core is the fire. There was not going to be one. The matches had been in Dennis's sock and Dennis had been in the river. And then she sneezed. So now they have got her sitting on a box with a blanket round her and her feet in a bowl of hot water, and somebody has given her a spoon of honey. It comes about every four minutes. First her nose goes up, and then her eyes shut, and then there is a very long wait, and everybody holds out a stick. They have got it down to a drill. Two of them stand behind her with a handkerchief, which is a table cloth. Mr Fairweather has got a badge in fire lighting, and he has got a badge in first aid, and he cannot find the page. She is feeling a lot better, as a matter of fact. She has been better since tea time. She has just never been asked to stay before."
ORIGIN = {
    "maker": "the small dragon",
    "today": "who has been better since tea time",
    "needs": "a great camp fire of logs, a small dragon with a blanket whose feet are in a bowl, a sneeze of fire, scouts with wide hats and long sticks, a very large handkerchief, a scout leader with a book, tents with flags, pine trees, a kettle on three poles, a moon, lanterns on a string and a floor of grass",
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
GROUND = -590.0


def look(w, h, f, k, skin, eye_t, mouth="smile", nose=True):
    """A head at h that faces f: eyes, nose and mouth first, then the ball. Gives its three directions."""
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.ring(h + (f * 46 + s * 18 * e + u * 9) * k, f, 15.5 * k, 10, 9 * k, 11, eye_t); w.plate(h + (f * 46 + s * 18 * e + u * 9) * k, f, u, (12.5 * k, 8, 12.5 * k), W.BLUE)
    if nose:
        w.plate(h + (f * 59 - u * 6) * k, f, u, (17 * k, 14, 14 * k), skin)
    if mouth == "smile":
        for q in (-1, 0, 1):
            w.plate(h + (f * 47 + s * 13 * q - u * (28 - 6 * abs(q))) * k, f, W.unit(s + u * 0.4 * q), (8, 9, 12 * k), RUBY if skin != RUBY else JADE)
    elif mouth == "o":
        w.ring(h + (f * 47 - u * 26) * k, f, 10 * k, 9, 8, 8, RUBY if skin != RUBY else JADE)
    else:
        w.plate(h + (f * 47 - u * 26) * k, f, s, (8, 9, 24 * k), RUBY if skin != RUBY else JADE)
    orb(w, h, 41 * k, 18, skin, 10); return f, s, u


def coat(w, h, k, n, t, radii=(44, 60, 64, 66, 70, 74, 78, 82), neck=None):
    for m in range(n):
        w.ring(h - UP * (62 + 35 * m) * k, UP, radii[min(m, len(radii) - 1)] * k, 32 * k, 17, 14, (neck if neck is not None else t) if m == 0 else t)


def arm(w, h, s, e, f, k, elbow, hand, t):
    """Elbow and hand are (along s times e, up, forwards) from the middle of the head."""
    P = [h + (s * v[0] * e + UP * v[1] + f * v[2]) * k for v in ((62, -86, 0), elbow, hand)]; w.rod(P, 26 * k, 24, 48 * k, t, normal=f); return P[-1]


def brim(w, h, u, f, k, t, band, r=66, back=8, tall=2):
    w.ring(h + (u * 38 - f * back) * k, u, r * k, 11, 30 * k, 15, t)
    for m in range(tall):
        w.ring(h + (u * (60 + 32 * m) - f * back) * k, u, 41 * k, 30 * k, 14, 12, band if m == 0 else t)
    w.plate(h + (u * (48 + 32 * tall) - f * back) * k, u, f, (56 * k, 11, 56 * k), t)


def fire(w):
    w.part = "log of the fire"
    for q in range(12):
        a = 2 * math.pi * (q + 0.5) / 12; d = np.array([math.cos(a), 0, math.sin(a)])
        if d[2] > 0.6: continue
        P = W.resample([d * 700 + UP * -540, d * 560 + UP * -240, d * 505 + UP * 30], 92)
        for m, p in enumerate(P[:-1]):
            w.ring((p + P[m + 1]) / 2, W.unit(P[m + 1] - p), 40, 88, 17, 9, GOLD if (q + m) % 3 else RUBY)
        w.ring(P[-1], W.unit(P[-1] - P[-2]), 20, 14, 30, 8, W.BLUE)
    w.part = "flame of the fire"
    for q in range(26):
        a = 2 * math.pi * (q + 0.5) / 26; d = np.array([math.cos(a), 0, math.sin(a)]); s = np.array([-math.sin(a), 0, math.cos(a)]); H = 4 + (q * 5) % 4
        for m in range(8):
            v = -0.35 + 0.21 * m; r = 488 + 10 * (q % 2); o = d * math.cos(v) + UP * math.sin(v); g = W.unit(-d * math.sin(v) + UP * math.cos(v) + s * 0.35 * math.sin(m * 1.5 + q))
            wd = 2 * math.pi * 488 * max(0.14, math.cos(v)) / 26 - 6
            w.plate(o * r, o, g, (wd, 15, 98), GOLD if m < H - 1 else RUBY if m < H + 2 else W.BLUE)
    for q in range(9):
        a = 2 * math.pi * q / 9; d = np.array([math.cos(a), 0, math.sin(a)])
        for m in range(4):
            w.plate(d * (190 - 44 * m) + UP * (500 + 62 * m + 40 * (q % 3)), W.unit(d + UP * 0.3), W.unit(UP - d * 0.5 + np.cross(UP, d) * 0.4 * math.sin(m + q)), (74 - 15 * m, 17, 62), RUBY if (m + q) % 2 else GOLD)
    w.part = "ember under the fire"
    for q in range(60):
        y = -0.42 - 0.56 * q / 60; a = q * 2.399963; h = math.sqrt(1 - y * y); d = np.array([math.cos(a) * h, y, math.sin(a) * h]); w.plate(d * 486, d, UP, (100, 14, 88), RUBY)


def dragon(w):
    f = W.unit(np.array([0.10, 0.16, 0.98])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); h = np.array([0.0, -262.0, 712.0]); w.part = "face of the dragon"
    for e in (-1, 1):
        w.ring(h + s * 36 * e + u * 26 + f * 54, W.unit(f + s * 0.2 * e), 21, 15, 15, 10, W.BLUE); w.plate(h + s * 36 * e + u * 26 + f * 63, f, u, (16, 11, 20), RUBY)
    n = h + f * 66 - u * 14; w.part = "nose of the dragon"; w.ring(n, f, 34, 34, 18, 13, GOLD); w.ring(n + f * 34, f, 28, 30, 16, 12, GOLD); w.plate(n + f * 52, f, u, (46, 13, 44), RUBY)
    for e in (-1, 1):
        w.plate(n + f * 62 + s * 13 * e + u * 6, f, u, (9, 9, 14), W.BLUE)
    w.part = "head of the dragon"; orb(w, h, 62, 26, JADE, 13); w.part = "horn of the dragon"
    for e in (-1, 1):
        w.rod([h + u * 52 + s * 26 * e, h + u * 88 + s * 38 * e - f * 10, h + u * 118 + s * 40 * e - f * 34], 20, 18, 38, GOLD, normal=f, taper=lambda t: 1 - 0.55 * t)
        for m in range(3):
            w.plate(h + s * (72 + 20 * m) * e + u * (4 + 14 * m) - f * 10, f, W.unit(s * e + u * 0.6), (40 - 12 * m, 11, 24), RUBY)
    w.part = "body of the dragon"; fl = Z
    for m in range(5):
        w.ring(h - UP * (76 + 37 * m) - Z * 14, UP, (38, 52, 62, 68, 66)[m], 35, 17, 13, JADE)
    for m in range(4):
        w.plate(h - UP * (112 + 37 * m) + Z * (44 + 8 * m), Z, X, (33, 13, 48), GOLD)
    w.part = "blanket of the dragon"
    for e in (-1, 1):
        for m in range(5):
            for i in range(3):
                a = 0.75 + 0.55 * i; o = Z * math.cos(a) + X * math.sin(a) * e; w.plate(h - UP * (90 + 40 * m) + o * (66 + 9 * m), W.unit(o + UP * 0.2), UP, (44, 11, 38), RUBY if (m + i) % 2 else W.BLUE)
    w.part = "foot of the dragon"
    for e in (-1, 1):
        w.rod([h - UP * 236 + X * 34 * e + Z * 40, h - UP * 236 + X * 38 * e + Z * 96, h - UP * 262 + X * 38 * e + Z * 104], 32, 30, 48, JADE, normal=X)
    w.part = "bowl of hot water"; b = np.array([0.0, -552.0, 818.0]); w.ring(b + UP * 30, UP, 84, 38, 13, 18, W.BLUE); w.ring(b, UP, 70, 26, 30, 16, GOLD); w.part = "box of the dragon"
    for i in (-1, 0, 1):
        for m in range(2):
            w.plate(np.array([62.0 * i, -526 - 46 * m + 20, 752.0 - 24]), Z, X, (42, 14, 59), GOLD if m else W.BLUE)
    w.part = "tail of the dragon"; w.rod(W.resample([np.array([-60.0, -500, 690]), np.array([-150.0, -540, 700]), np.array([-215.0, -500, 740]), np.array([-222.0, -430, 750])], 40), 34, 30, 38, JADE, normal=UP, taper=lambda t: 1 - 0.6 * t); w.plate(np.array([-226.0, -388, 752.0]), Z, W.unit(UP + X * 0.3), (50, 12, 50), RUBY)
    w.part = "sneeze of fire"
    for m in range(6):
        c = n + np.array([44 + 34.0 * m, 34 + 50 * m, 30 - 22 * m]); 
        for q in range(5):
            a = 2 * math.pi * q / 5 + m; o = UP * math.cos(a) + Z * math.sin(a); w.plate(c + o * (9 + 7 * m), W.unit(o - X * 0.3), W.unit(X * 0.6 + UP), (15 + 6 * m, 11, 44), GOLD if (m + q) % 2 else RUBY)


def scout(w, h, d, k, t, sk, sm, stick, big=True):
    w.part = "scout"; f, s, u = look(w, h, d, k, sk, JADE if t != JADE else RUBY, sm); w.part = "hat of a scout"
    w.ring(h + u * 36 * k - f * 6 * k, u, 74 * k, 10, 50 * k, 18, GOLD if t != GOLD else JADE); w.ring(h + u * 58 * k - f * 6 * k, u, 42 * k, 32 * k, 14, 12, GOLD if t != GOLD else JADE); w.ring(h + u * 88 * k - f * 6 * k, u, 24 * k, 28 * k, 20 * k, 9, GOLD if t != GOLD else JADE); w.ring(h + u * 46 * k - f * 6 * k, u, 50 * k, 11, 10, 12, W.BLUE); w.part = "neckerchief"; fl = W.unit(np.array([f[0], 0, f[2]]))
    for i in (-1, 1):
        for m in range(3):
            w.plate(h - UP * (78 + 26 * m) * k + (f * (66 + 6 * m) + s * (34 - 15 * m) * i) * k, W.unit(f + s * 0.4 * i), W.unit(-UP - s * 0.7 * i), (24 * k, 11, 33 * k), W.BLUE)
    w.part = "scout"; coat(w, h, k, 8 if big else 6, t, (44, 62, 68, 68, 66, 72, 76, 78), W.BLUE); arm(w, h, s, 1, f, k, (94, -120, 24), (60, -170, 60), t); g = arm(w, h, s, -1, f, k, (94, -110, 40), (50, -90, 110), t)
    if stick is not None:
        w.part = "long stick"; q = np.array(stick, float); v = W.unit(q - g); n = np.linalg.norm(q - g); w.rod(W.resample([g - v * 60, q], 60), 10, 10, 58, RUBY if t != RUBY else JADE, normal=UP); w.part = "marshmallow"; w.ring(q + v * 14, v, 20, 34, 18, 9, W.BLUE); w.plate(q + v * 34, v, UP, (30, 9, 30), W.BLUE)


def camp(w):
    scout(w, np.array([430.0, -215.0, 600.0]), (-0.46, 0.14, 0.88), 1.12, RUBY, GOLD, "o", None)
    scout(w, np.array([-355.0, -170.0, 620.0]), (0.46, 0.14, 0.88), 1.12, JADE, GOLD, "smile", (-215.0, 130.0, 575.0))
    scout(w, np.array([740.0, -170.0, 330.0]), (-0.56, 0.10, 0.82), 1.05, GOLD, W.BLUE, "smile", (560.0, 90.0, 430.0))
    scout(w, np.array([-650.0, -180.0, 440.0]), (0.56, 0.10, 0.82), 1.05, RUBY, GOLD, "o", (-400.0, 90.0, 590.0))
    w.part = "handkerchief"
    for i in range(-3, 4):
        for m in range(4):
            w.plate(np.array([i * 58.0, -90.0 - 58 * m - 12 * (9 - i * i) / 9.0 * (m == 0), 598.0 + 10 * math.sin(i * 1.5)]), W.unit(Z + X * 0.25 * math.cos(i * 1.5)), UP, (55, 9, 55), RUBY if i % 2 == 0 and m % 2 else W.BLUE)
    w.part = "scout leader"; h = np.array([-850.0, -110.0, 180.0]); f, s, u = look(w, h, (0.70, 0.0, 0.70), 1.15, GOLD, JADE, "flat"); w.ring(h + u * 36 - f * 6, u, 82, 11, 54, 18, JADE); w.ring(h + u * 62 - f * 6, u, 48, 38, 14, 12, JADE); coat(w, h, 1.15, 9, W.BLUE, (46, 72, 80, 84, 88, 86, 80, 78, 78), RUBY); a = arm(w, h, s, 1, f, 1.15, (102, -124, 20), (60, -120, 110), W.BLUE); arm(w, h, s, -1, f, 1.15, (102, -124, 20), (60, -120, 110), W.BLUE); w.part = "book of the leader"; p = h - UP * 126 + f * 130
    for e in (-1, 1):
        w.plate(p + s * 38 * e, W.unit(UP * 0.8 - f * 0.6 - s * 0.3 * e), W.unit(UP * 0.6 + f * 0.8), (74, 14, 96), GOLD)
    for x, z, t in ((780.0, -120.0, JADE), (640.0, -480.0, GOLD), (-640.0, -480.0, RUBY)):
        w.part = "tent"; b = np.array([x, 0.0, z]); d = W.unit(np.array([-x, 0, -z + 700.0])); s = np.cross(UP, d)
        for e in (-1, 1):
            for m in range(5):
                for i in range(3):
                    k = m / 4.0; w.plate(b + s * e * (150 * (1 - k) + 12) + UP * (GROUND + 40 + 264 * k) - d * (84 * (i - 1)), W.unit(s * e * 0.87 + UP * 0.5), W.unit(UP - s * e * 0.55), (80, 11, 72), t if (i + m) % 2 else W.BLUE)
        w.rod([b + UP * (GROUND + 340) + d * 110, b + UP * (GROUND + 440) + d * 110], 11, 11, 90, W.BLUE, normal=d)
        for i in range(3):
            w.plate(b + UP * (GROUND + 440) + d * 110 + s * (24 + 32 * i), d, s, (46 - 14 * i, 9, 30), RUBY if t != RUBY else GOLD)
    w.part = "pine tree"
    for q in range(11):
        a = -1.32 + 0.264 * q; x, z = 905 * math.sin(a), -905 * math.cos(a) * 0.98; H = (6, 8, 7)[q % 3]
        if -0.3 < math.sin(a) < 0.3 and False: continue
        for m in range(H):
            p = np.array([x, GROUND + 90 + 86 * m, z]) * 1.0
            if np.linalg.norm(p) < 1020: w.ring(p, UP, (100 - 92 * m / H), 62, 20, (12, 11, 10, 9, 8, 7, 6, 5)[m], JADE if m % 2 or q % 2 else W.BLUE)
        w.ring(np.array([x, GROUND + 28, z]), UP, 24, 50, 18, 7, GOLD)
    w.part = "lantern on a string"
    for e in (-1, 1):
        P = W.resample([np.array([870.0 * e, 280, 300]), np.array([800.0 * e, 250, 80]), np.array([830.0 * e, 330, -180]), np.array([740.0 * e, 380, -460])], 78); w.rod(P, 6, 6, 74, W.BLUE, normal=UP)
        for m in range(1, len(P) - 1, 2):
            w.ring(P[m] - UP * 34, UP, 25, 34, 12, 9, (GOLD, RUBY)[m // 2 % 2]); w.ring(P[m] - UP * 58, UP, 16, 10, 14, 8, JADE)
    w.part = "floor of grass"
    for m in range(10):
        R = 60 + 104.0 * m; n2 = max(6, int(2 * math.pi * R / 108))
        for q in range(n2):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n2; p = np.array([R * math.cos(a), GROUND - 6, R * math.sin(a)])
            if np.linalg.norm(p) < 1048 and p[2] < 880:
                w.plate(p, UP, np.array([-math.sin(a), 0, math.cos(a)]), (98, 14, 2 * math.pi * R / n2 - 6), (JADE if (q + m) % 3 else W.BLUE) if m > 5 or p[2] > 560 else (RUBY if q % 2 else GOLD))


def build(w):
    dragon(w)
    fire(w)
    camp(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "log of the fire", "flame of the fire", "ember under the fire", "face of the dragon", "nose of the dragon", "head of the dragon", "horn of the dragon", "body of the dragon", "blanket of the dragon", "foot of the dragon", "bowl of hot water", "box of the dragon", "tail of the dragon", "sneeze of fire", "scout", "hat of a scout", "neckerchief", "long stick", "marshmallow", "handkerchief", "scout leader", "book of the leader", "tent", "pine tree", "lantern on a string", "floor of grass")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Firs", "membrane": "Lasttoleave", "cytoplasm": ("Pappus", "clumps"), "sky": "Undertheotherarm"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
