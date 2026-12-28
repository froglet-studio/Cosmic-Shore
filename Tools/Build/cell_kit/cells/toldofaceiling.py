"""A grocer's shop, with somebody who has taken the cellar."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "toldofaceiling"
SEED = 5647
NAME = "He Was Told There Would Be a Ceiling"
DESCRIPTION = "The core is his head. He has got the room underneath. It is a very nice room, and it has a bed in it and a jug, and he was told that there would be a ceiling, and there was, on the first day. He has said that he is sorry about the floorboards. The grocer is a man who sells things, and he has put a price on him, because it looked untidy without. It is quite a high price. A lady has come in twice now to look, and she would like to know if he comes in a smaller one. He is very good with the top shelf. In the evening they turn the lamp down and he says good night, and all of him goes down through the hole, and it takes about a minute and a half."
ORIGIN = {
    "maker": "his head",
    "today": "which has come up through the floor of the shop",
    "needs": "a giraffe's head with two knobbed horns, long ears, big eyes with lashes, a wide nose and brown patches, a price ticket on a string from his ear, his neck going down through a hole of broken floorboards, a grocer in an apron with a pencil behind his ear, a lady in a feathered hat with a basket of eggs, a pair of scales, shelves of tins and jars, hanging hams, sacks and a floor of planks",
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


def F(x, y):
    """A way out from the middle by its place on the face: x to the left and y up, in radians."""
    return W.unit(X * math.sin(x) * math.cos(y) + UP * math.sin(y) + Z * math.cos(x) * math.cos(y))


def shell(w, colour, rows=23, R=484.0, wide=66):
    for m in range(rows):
        v = math.pi * (m + 0.5) / rows; r = R * math.sin(v); n = max(5, int(2 * math.pi * r / wide))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.sin(v), math.cos(v), math.sin(a) * math.sin(v)]); t = colour(d)
            if t is not None:
                w.plate(d * R, d, UP, (2 * math.pi * r / n - 3, 13, math.pi * R / rows - 3), t)


def lay(w, pts, wide, t, R=506.0):
    """A line drawn on the ball through places on its face."""
    P = [F(*p) * R for p in pts]
    for a, b in zip(P, P[1:]):
        c = (a + b) / 2; g = b - a; w.plate(c, W.unit(c), W.unit(g), (wide, 13, np.linalg.norm(g) * 0.94), t)


def disc(w, x, y, rings, R=507.0):
    d = F(x, y)
    for r, b, t in rings:
        w.ring(d * R, d, r, 17, b, max(5, int(2 * math.pi * r / 26)), t)


def ground(w, colour, step=104.0, y=GROUND - 6):
    for m in range(9):
        R = 60 + step * m; n = max(6, int(2 * math.pi * R / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; p = np.array([R * math.cos(a), y, R * math.sin(a)])
            if np.linalg.norm(p) < 1045:
                w.plate(p, UP, np.array([-math.sin(a), 0, math.cos(a)]), (step - 6, 13, 2 * math.pi * R / n - 6), colour(m, q))


def back(R, n, lo=1.0, hi=2.0):
    """Places on the far half of a circle: the place on the floor, and the way in from it."""
    for q in range(n):
        a = math.pi * (lo + (hi - lo) * (q + 0.5) / n); d = np.array([math.cos(a), 0, math.sin(a)]); yield q, d * R, -d


def head(w):
    w.part = "eye of the giraffe"
    for e in (-1, 1): disc(w, 0.42 * e, 0.24, ((74, 27, W.BLUE), (46, 27, RUBY), (19, 26, RUBY)), 512); disc(w, 0.42 * e - 0.05, 0.31, ((9, 13, W.BLUE),), 530); w.part = "eyelash"; [w.plate(F(0.42 * e + 0.215 * math.sin(a), 0.24 + 0.215 * math.cos(a)) * 526, F(0.42 * e, 0.24), W.unit(UP * math.cos(a) + X * math.sin(a)), (14, 13, 54), RUBY) for a in (-1.0, -0.6, -0.2, 0.2, 0.6, 1.0)]; w.part = "eye of the giraffe"
    w.part = "nostril of the giraffe"; [w.ring(F(0.15 * e, -0.24) * 594, F(0.15 * e, -0.24), 23, 17, 19, 11, RUBY) for e in (-1, 1)]; w.part = "mouth of the giraffe"; [w.plate(F(0.052 * q, -0.565 + 0.0042 * q * q) * 582, F(0.052 * q, -0.565), W.unit(X + UP * 0.10 * q), (17, 15, 25), RUBY) for q in range(-5, 6)]
    w.part = "nose of the giraffe"; d = F(0, -0.40); [w.ring(d * (505 + 22 * m), d, 206 - 9 * m * m, 24, 34, 46 - 4 * m, W.BLUE if m % 2 else GOLD) for m in range(4)]; [w.ring(d * (572 + 3 * m), d, 142 - 40 * m, 15, 37, 30 - 8 * m, GOLD if m % 2 else W.BLUE) for m in range(4)]
    w.part = "horn of the giraffe"
    for e in (-1, 1): a = F(0.30 * e, 0.98) * 500; d = W.unit(UP + X * 0.20 * e); [w.ring(a + d * (28 + 42 * m), d, 40 - 2 * m, 39, 21, 13, GOLD if m % 2 else RUBY) for m in range(5)]; orb(w, a + d * 262, 50, 20, RUBY, 15)
    w.part = "ear of the giraffe"
    for e in (-1, 1): a = np.array([e * 478.0, 235.0, 190.0]); d = W.unit(np.array([e * 0.95, 0.22, 0.05])); s = W.unit(np.cross(Z, d)); [[w.plate(a + d * (18 + 50 * i) + s * 38 * j * math.sin((i + 0.8) / 6.9 * math.pi), Z, d, (36, 19, 47), RUBY if j == 0 else GOLD) for j in (-1, 0, 1)] for i in range(6)]
    c = np.array([-725.0, 60.0, 260.0]); w.part = "string of the ticket"; w.rod([np.array([-722.0, 262.0, 225.0]), np.array([-725.0, 190.0, 235.0]), np.array([-725.0, 132.0, 255.0])], 9, 9, 30, W.BLUE, normal=Z); w.part = "price ticket"; [w.plate(c + X * 50 * i + UP * 48 * j - Z * 10, Z, UP, (46, 11, 44), W.BLUE) for i in (-1, 0, 1) for j in (-1, 0, 1)]; w.part = "writing on the ticket"; write_(w, "40", c + Z * 8, Z, UP, 13, 9, RUBY)
    patches = [W.unit(p) for p in W.fibonacci(44)]; w.part = "giraffe"; shell(w, lambda d: RUBY if min(np.linalg.norm(d - p) for p in patches) < 0.17 and not (abs(d[0]) < 0.5 and -0.75 < d[1] < 0.5 and d[2] > 0) else GOLD, 24, 486.0, 66)
    w.part = "neck of the giraffe"
    for m in range(5): n = 26 + m; R = 236 + 8 * m; y = -476 - 48 * m; [w.plate(np.array([R * math.cos(a), y, R * math.sin(a)]), np.array([math.cos(a), 0, math.sin(a)]), UP, (2 * math.pi * R / n - 4, 17, 45), RUBY if math.sin(5 * a + 2.2 * m) > 0.15 else GOLD) for a in 2 * math.pi * np.arange(n) / n]


def people(w):
    k = 1.42; h = np.array([-358.0, -190.0, 655.0]); f, s, u = look(w, h, (0.36, 0.20, 0.90), k, W.BLUE, JADE, "o"); w.part = "moustache of the grocer"; [w.plate(h + (f * 62 + s * e * (15 + 21 * m) - u * (30 - 5 * m * m)) * k, f, W.unit(s * e + u * 0.32 * m), (20 - 4 * m, 14, 25), RUBY) for e in (-1, 1) for m in range(3)]; w.part = "pencil behind his ear"; w.rod([h + (s * 58 + u * 34 - f * 24) * k, h + (s * 66 + u * 20 + f * 78) * k], 13, 13, 42, GOLD, normal=u); w.part = "hair of the grocer"; [w.plate(h + (u * 57 - f * 10 + s * 21 * q) * k, W.unit(u + s * 0.35 * q), f, (25, 14, 62), RUBY) for q in (-2, -1, 0, 1, 2)]
    w.part = "apron of the grocer"; g0 = W.unit(np.array([f[0], 0, f[2]])); [[w.plate(h - UP * (190 + 44 * j) + g0 * (112 + 10 * j) + s * 38 * i, g0, UP, (34, 11, 40), W.BLUE if (i + 9) % 2 else JADE) for i in (-1, 0, 1)] for j in range(4)]; w.part = "grocer"; coat(w, h, k, 6, RUBY, (44, 64, 72, 76, 80, 84), W.BLUE); arm(w, h, s, 1, f, k, (112, -116, 20), (66, -126, 104), RUBY); g = arm(w, h, s, -1, f, k, (116, -90, 30), (96, -22, 92), RUBY); w.part = "pot of paste"; [w.ring(g + UP * (16 + 20 * m), UP, 23, 18, 12, 9, JADE) for m in range(2)]
    h = np.array([356.0, -205.0, 655.0]); f, s, u = look(w, h, (-0.36, 0.22, 0.90), k, GOLD, RUBY, "o"); w.part = "hat of the lady"; [w.ring(h + u * (46 + 15 * m) * k, u, (84, 58, 44)[m] * k, 17 if m == 0 else 27, 44 if m == 0 else 20, (22, 18, 14)[m], (JADE, RUBY, JADE)[m]) for m in range(3)]; w.part = "feather of the hat"; [w.plate(h + u * (92 + 28 * m) * k + s * (30 + 9 * m * m) * k, f, W.unit(u + s * (0.32 + 0.5 * m)), (44 - 6 * m, 10, 40), W.BLUE if m % 2 else RUBY) for m in range(4)]
    w.part = "lady"; coat(w, h, k, 6, JADE, (42, 60, 68, 78, 92, 106), W.BLUE); arm(w, h, s, 1, f, k, (110, -112, 20), (54, -112, 104), JADE); g = arm(w, h, s, -1, f, k, (110, -130, 30), (96, -166, 88), JADE); w.part = "basket of eggs"; c = g - UP * 76 + f * 14; [w.ring(c + UP * (-26 + 23 * m), UP, 50 + 9 * m, 20, 13, 16, GOLD if m % 2 else RUBY) for m in range(3)]; [w.plate(c + np.array([64 * math.cos(a) * 0.95, 78 * math.sin(a) + 24, 0]), np.array([math.cos(a), math.sin(a), 0]), Z, (24, 11, 16), GOLD) for a in np.linspace(0.12, math.pi - 0.12, 9)]; [w.ring(c + np.array([27 * math.cos(a), 36.0, 27 * math.sin(a)]), UP, 11, 24, 10, 7, W.BLUE) for a in 2 * math.pi * np.arange(5) / 5]


def shop(w):
    for q in range(26):
        a = 2 * math.pi * (q + 0.5) / 26; r = 1.0 + 0.13 * (-1) ** q; d = np.array([math.cos(a), 0, math.sin(a)]); w.part = "broken board"; w.rod([d * 318 * r + UP * -585, d * 395 * r + UP * (-520 + 24 * math.sin(q * 2.3)), d * 420 * r + UP * (-462 + 40 * math.sin(q * 1.7))], 52, 16, 62, (GOLD, RUBY)[q % 2], normal=d)
    c = np.array([-690.0, -350.0, 330.0]); w.part = "scales"; w.rod([c - UP * 170, c + UP * 75], 24, 24, 48, GOLD, normal=Z); w.rod([c + UP * 88 - X * 128 + UP * 22, c + UP * 88 + X * 128 - UP * 22], 19, 19, 42, GOLD, normal=Z)
    for e in (-1, 1): o = c + X * 128 * e + UP * (88 - 22 * e); [w.rod([o - UP * 14, o - UP * 112 + X * 40 * i], 7, 7, 34, W.BLUE, normal=Z) for i in (-1, 1)]; w.ring(o - UP * 124, UP, 36, 14, 40, 14, GOLD)
    w.part = "cheese on the scales"; [w.ring(c + X * 128 - UP * (16 + 24 * m), UP, 13, 21, 22, 6, RUBY if m else W.BLUE) for m in range(2)]; w.part = "counter"; [w.plate(c + X * 62 * i - UP * 186 + Z * 52 * j, UP, X, (48, 19, 58), RUBY) for i in range(-3, 4) for j in (-1, 0, 1)]; [w.plate(c + X * 62 * i - UP * 228 + Z * 74, Z, UP, (56, 14, 58), JADE if i % 2 else GOLD) for i in range(-3, 4)]
    w.part = "ham on a hook"
    for q, (x, z) in enumerate(((420, 440), (560, 250), (-470, 430), (-590, 420), (690, 60))): o = np.array([float(x), 650.0 - 40 * (q % 2), float(z)]); w.rod([o, o - UP * 95], 8, 8, 44, W.BLUE, normal=Z); [w.ring(o - UP * (112 + 25 * m), UP, (17, 31, 42, 44, 33)[m], 23, 15, (7, 10, 12, 12, 10)[m], RUBY if m % 2 else GOLD) for m in range(5)]
    for q, p, n in back(880.0, 31, 0.92, 2.08):
        s = np.cross(UP, n)
        for r in range(3):
            y = -400 + 158 * r
            if np.linalg.norm(p + UP * (y + 110)) > 1020: continue
            w.part = "shelf"; w.plate(p + UP * y, UP, s, (92, 15, 82), GOLD); g = (q * 3 + r * 5) % 4; t = (JADE, RUBY, W.BLUE)[(q + 2 * r) % 3]
            if g < 2: w.part = "tin"; [w.ring(p + UP * (y + 26 + 34 * j) + s * 21 * i, UP, 17, 31, 9, 8, t if j else W.BLUE) for i in (-1, 1) for j in range(2 + (q % 2))]
            elif g == 2: w.part = "jar"; [w.ring(p + UP * (y + 25 + 32 * j), UP, (29, 32, 27)[j], 29, 9, 11, JADE) for j in range(3)]; w.ring(p + UP * (y + 114), UP, 18, 15, 21, 8, RUBY)
            else: w.part = "box on the shelf"; [w.plate(p + UP * (y + 47) + s * 23 * i + n * 18 * e, n, UP, (42, 11, 76), t) for i in (-1, 1) for e in (1,)]
        w.part = "post of the shelf"; [w.plate(p + s * 45 + UP * (-330 + 158 * r) - n * 38, n, UP, (13, 16, 150), RUBY) for r in range(2)]
    w.part = "sack of flour"
    for q, (x, z) in enumerate(((640, 330), (740, 200), (590, 480))): [w.ring(np.array([float(x), -560.0 + 36 * m, float(z)]), UP, (52, 62, 62, 48, 26)[m], 34, 20, (13, 15, 15, 12, 8)[m], W.BLUE if m != 2 else JADE) for m in range(5)]
    w.part = "floor of planks"
    for q in range(-11, 12):
        for j in range(-9, 10):
            p = np.array([82.0 * q, GROUND, 104.0 * j + 50 * (q % 2)]); (w.plate(p, UP, Z, (74, 15, 98), (JADE, RUBY, W.BLUE)[(q + 2 * j) % 3]) if 415 < math.hypot(p[0], p[2]) and np.linalg.norm(p) < 1020 else None)


def build(w):
    head(w)
    people(w)
    shop(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the giraffe", "eyelash", "nostril of the giraffe", "mouth of the giraffe", "nose of the giraffe", "horn of the giraffe", "ear of the giraffe", "writing on the ticket", "string of the ticket", "price ticket", "giraffe", "neck of the giraffe", "broken board", "moustache of the grocer", "pencil behind his ear", "hair of the grocer", "apron of the grocer", "pot of paste", "grocer", "hat of the lady", "feather of the hat", "basket of eggs", "lady", "scales", "cheese on the scales", "counter", "ham on a hook", "sack of flour", "shelf", "tin", "jar", "box on the shelf", "post of the shelf", "floor of planks")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Crockery", "membrane": "Exactchange", "cytoplasm": ("Eggshell", "clumps"), "sky": "Hearth"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
