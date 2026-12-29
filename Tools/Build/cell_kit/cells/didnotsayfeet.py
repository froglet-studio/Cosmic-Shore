"""The square of a small town in a cave, with the cloths coming off."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "didnotsayfeet"
SEED = 6591
NAME = "He Put Six and He Did Not Put Feet"
DESCRIPTION = "The core is the left eye. It came on Monday, on two lorries. The town had put some money by for a statue of Mr Tibbs, who did the drains, and they had sent off for it, and it said on the form, how tall. The clerk put six. He did not put six what. They were a bit surprised by the thumb. It took up all of the car park. Then there was the ear, and they thought that it was a bath. They have got the hand up, and people have gone to live in the first two fingers, there is a very nice view. Nobody knows where the rest of him is going to go. His widow has been to see it. She walked round the nose, and it took her most of the morning, and she had a bit of a cry. She said that it was him to the life. She said that he was a lot shorter, but that was how he came into a room."
ORIGIN = {
    "maker": "a very large eye made of stone",
    "today": "the square of a small town in a cave with bits of a statue in it that is much too large",
    "needs": "a very large eye with a lid and lashes, a hand as tall as the cave with houses and lights in the fingers, a thumb, a nose, an ear, a shoe with laces, a moustache, a button, small houses with pointed roofs, a crane with a rope, lorries, people who point, flags on strings, pigeons, a stand with a sign, the wall of a cave",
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


def walker(w, c, f, k, t, t2, hat, arms=(-20, -20), name="walker"):
    """Somebody small, from the feet up: c between the feet, f the way they face."""
    f = W.unit(np.array([f[0], 0, f[2]])); s = np.cross(UP, f); w.part = "leg of a " + name; [w.rod([c + s * 17 * v * k + f * 14 * v * k, c + s * 17 * v * k + UP * 62 * k], 22 * k, 24 * k, 30 * k, t2, normal=f) for v in (-1, 1)]; w.part = name; [w.ring(c + UP * (76 + 24 * m) * k, UP, (34, 37, 36, 28)[m] * k, 22 * k, 18 * k, 9, t) for m in range(4)]; w.part = "head of a " + name; [w.ring(c + UP * (182 + 21 * m) * k, UP, (22, 25)[m] * k, 19 * k, 18 * k, 7, W.BLUE) for m in range(2)]; w.part = "hat of a " + name; [w.ring(c + UP * (224 + 17 * m) * k, UP, (34, 21)[m] * k, 15 * k, (24, 18)[m] * k, 8, hat) for m in range(2 if hat is not None else 0)]
    w.part = "arm of a " + name; [w.rod([c + UP * 146 * k + s * 38 * v * k, c + UP * (146 + arms[i] * 0.5) * k + s * 50 * v * k + f * 24 * k, c + UP * (146 + arms[i]) * k + s * 34 * v * k + f * 62 * k], 17 * k, 17 * k, 28 * k, t, normal=s) for i, v in enumerate((-1, 1))]


def stone(w, base, up, n, r, h, t, name):
    w.part = name
    for j in range(n): q = j / max(1, n - 1); w.ring(base + up * h * (j + 0.5), up, max(12, r * (1 - q) ** 0.8 * (1 + 0.16 * math.sin(j * 2.3 + r)) + 8), h * 0.93, max(12, 26 * (1 - 0.5 * q)), max(5, round(3 + r * (1 - q) / 9)), t[j % len(t)])


def on(w, x, y, a, size, t, n=508):
    d = np.array([x, y, math.sqrt(1 - x * x - y * y)]); v = np.array([math.cos(a), math.sin(a), 0.0]); w.plate(d * n, d, W.unit(v - d * (v @ d)), size, t)


def pixels(w, rows, q, y0, t, tall=1.0, n=512):
    mid = (len(rows[0]) - 1) / 2; [on(w, (mid - i) * q, y0 - j * q * tall, 0, (q * 508 * 0.95 * tall, 26, q * 508 * 0.95), t, n) for j, row in enumerate(rows) for i, ch in enumerate(row) if ch == '#']


def hanging(w, teams=((W.BLUE, JADE, W.BLUE), (W.BLUE, W.BLUE, GOLD)), low=0.80):
    for i, d in enumerate(W.fibonacci(520)):
        if d[1] > low and math.hypot(d[0], d[2]) > 0.36 and not (d[2] > 0 and abs(d[0]) < 0.32): stone(w, d * 1085, -UP, 2 + (i * 7) % 4, 32 + 6 * (i % 3), 48, teams[i % 2], "stone that hangs")




def ledges(w, thing, gap, rock, crown):
    """Rows of one thing all the way round on ledges, with the rock of the cave behind them."""
    for q, y in enumerate((-396, -264, -132, 0, 132, 264, 396, 528)):
        r = math.sqrt(1002.0 ** 2 - (y + 100 if y > 0 else y) ** 2); n = int(math.tau * r / gap)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n
            if math.cos(a) * r / 1002 < 0.51: thing(w, a, y, i + q * 3)
        m = int(math.tau * r / 92); w.part = "ledge"
        for i in range(m):
            a = math.tau * i / m
            if math.cos(a) * r / 1002 < 0.54: o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * (r - 4) + UP * (y - 7), UP, np.cross(UP, o), (50, 12, 86), W.BLUE)
    M, R = 27, 1078.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 8 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = rock; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), crown if d[1] > 0.93 else W.BLUE)


def picture(w, rows, teams, Q=0.084):
    """Filled squares on the core: one letter a square, a dot for none."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            x, y = (6 - i) * Q, (6 - j) * Q
            if ch == "." or math.hypot(x, y) > 0.77: continue
            t, w.part = teams[ch]; on(w, x, y, 0.0, (Q * 460, 36, Q * 460), t, 503)


def tube(w, pts, r, n, long, thick, colour, step=36.0):
    """Rings along a smooth line through pts; r and colour are asked at 0 to 1 along it."""
    p = np.array(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); line = []
    for i in range(1, len(p) - 2):
        for t in np.arange(0, 1, 0.05): line.append(0.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    line = np.array(line + [p[-2]]); far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]); k = int(far[-1] / step)
    for j in range(k):
        s = (j + 0.5) / k; a, c, b = [np.array([np.interp(x * far[-1], far, line[:, i]) for i in range(3)]) for x in (s - 0.3 / k, s, s + 0.3 / k)]; w.ring(c, W.unit(b - a), r(s), long, thick, n, colour(s, j))


def roof(w, name, colour):
    """Large stones laid over the top, with the sky between them."""
    w.part = name
    for m in range(7):
        v = 0.1 + 0.16 * m; n = max(5, int(math.tau * 1145 * math.sin(v) / 178))
        for q in range(n): a = math.tau * (q + 0.5 * (m % 2)) / n; d = np.array([math.sin(v) * math.cos(a), math.cos(v), math.sin(v) * math.sin(a)]); w.plate(d * 1146, d, np.cross(UP, d), (170, 16, 168), colour(m, q))


def person(w, p, f, h, T, U, name, up=False):
    f = W.unit(f); s = np.cross(UP, f); P = lambda x, y, d=0.0: p + (s * x + UP * y + f * d) * h; w.part = "leg of " + name; [w.plate(P(0.12 * v, 0.17, 0.1 * v), f, W.unit(UP - f * 0.35 * v), (0.14 * h, 0.14 * h, 0.33 * h), U) for v in (-1, 1)]; w.part = "coat of " + name; w.plate(P(0, 0.53), f, UP, (0.4 * h, 0.27 * h, 0.4 * h), T); w.part = "arm of " + name; [w.plate(P(0.27 * v, 0.76 if up else 0.55, 0.05 if up else 0.12), f, W.unit(UP + (s * 0.3 * v if up else -f * 0.9)), (0.12 * h, 0.12 * h, 0.36 * h), T) for v in (-1, 1)]; w.part = "head of " + name; w.plate(P(0, 0.87), f, UP, (0.26 * h, 0.24 * h, 0.27 * h), GOLD if T != GOLD else JADE); w.part = "hat of " + name; w.plate(P(0, 1.03), UP, s, (0.4 * h, 0.06 * h, 0.4 * h), U); w.plate(P(0, 1.1), UP, s, (0.26 * h, 0.09 * h, 0.26 * h), U)


def out(a):
    return np.array([math.sin(a), 0.0, math.cos(a)])


ROCK, PATCH = W.BLUE, W.BLUE
SQUARE = -780.0


def eye_of_stone(w):
    w.part = "middle of the eye"; [on(w, m * math.cos(b), m * math.sin(b), b + math.pi / 2, (32, 19, 30 + 40 * m), RUBY, 512) for m, n in ((0.10, 7), (0.19, 13)) for b in np.arange(n) * math.tau / n]; w.part = "ring of the eye"; [on(w, 0.40 * math.cos(b), 0.40 * math.sin(b), b, (17, 18, 62), GOLD, 510) for b in np.arange(30) * math.tau / 30]
    w.part = "lid of the eye"
    for v in (1, -1):
        for m in range(4):
            for i in range(34): a = -1.35 + 2.7 * i / 33; e = v * (0.44 + 0.13 * m) * (math.cos(a) ** 0.7 if m == 0 else 1.0) + (0 if m else v * 0.02); d = out(a) * math.cos(e) + UP * math.sin(e); g = W.unit(np.cross(UP, d)); w.plate(d * (520 + 7 * (3 - m)), d, g, (62, 20, 40 * math.cos(e) + 3), GOLD if m % 2 else JADE)
    w.part = "eyelash"
    for i in range(17): a = -1.15 + 2.3 * i / 16; e = 0.42 * math.cos(a) ** 0.7; d = out(a) * math.cos(e) + UP * math.sin(e); w.rod([d * 552, d * 600 + UP * 10, d * 640 + UP * 46], 15, 15, 40, RUBY)
    w.part = "very large eye"; shell(w, lambda d: (JADE if math.hypot(d[0], d[1]) < 0.40 else W.BLUE) if d[2] > 0 else GOLD, 37, 484.0, 46)


def stone(w, pts, radii, T, U, name, n=14, tall=52.0, lights=False):
    """A round bit of him, from one end to the other."""
    pts = [np.array(p, float) for p in pts]; w.part = name; L = [np.linalg.norm(b - a) for a, b in zip(pts, pts[1:])]; total = sum(L); m = max(2, int(total / tall))
    for j in range(m + 1):
        s = total * j / m; i = 0
        while i < len(L) - 1 and s > L[i]: s -= L[i]; i += 1
        t = min(1.0, s / L[i]); c = pts[i] + (pts[i + 1] - pts[i]) * t; r = radii[i] + (radii[i + 1] - radii[i]) * t; d = W.unit(pts[i + 1] - pts[i]); u = W.unit(np.cross(d, Z + X * 0.1)); v = np.cross(d, u)
        for k in range(n):
            b = math.tau * (k + 0.5 * (j % 2)) / n; e = u * math.cos(b) + v * math.sin(b); p = c + e * r
            if 548 < np.linalg.norm(p) < 1085: lit = lights and (k * 3 + j * 5) % 7 == 0; w.part = "window in the finger" if lit else name; w.plate(p, e, d, (math.tau * r / n - 3, 19, total / m - 3), RUBY if lit else (U if (j + k) % 6 == 0 else T))


def pieces(w):
    stone(w, ((-770, -760, 40), (-770, -330, 0)), (150, 172), GOLD, W.BLUE, "palm of the hand", 18)
    for i, (x, z, high) in enumerate(((-860, 170, 120), (-835, 40, 330), (-790, -110, 390), (-730, -260, 250))): c = np.array([x * 0.985, high + 40.0, z]); w.part = "nail"; [w.plate(c + np.array([74.0, -56 - 34 * j, 0]), X, UP, (64 - 8 * (j == 0), 13, 32), JADE) for j in range(3)]; w.part = "end of the finger"; [w.ring(c + UP * 24 * j, UP, 42 - 18 * j, 22, 22, 10 - 3 * j, GOLD) for j in range(2)]; stone(w, ((x, -290, z), (x * 0.985, high, z)), (62, 52), GOLD, W.BLUE, "finger", 11, 50.0, True)
    stone(w, ((-600, -520, 250), (-470, -430, 330), (-410, -330, 340)), (66, 62, 46), GOLD, W.BLUE, "thumb", 12)
    c = np.array([700.0, SQUARE, 250.0]); f = W.unit(np.array([-0.7, 0, 0.7])); s = np.cross(UP, f); w.part = "nose"
    for j in range(11): y = 24 + 40.0 * j; deep = 190 * (1 - j / 12.5) ** 1.1 + 24; wide = 150 - 9.5 * j; [w.plate(c + f * deep * (1 - q) + s * wide * q * v + UP * y, W.unit(f * wide + s * v * deep), W.unit(s * v * wide - f * deep), (38, 20, math.hypot(wide, deep) * 0.32), JADE if (j + int(q * 3)) % 4 else GOLD) for v in (-1, 1) for q in (0.17, 0.5, 0.83)]
    w.part = "side of the nose"; [w.ring(c + f * 62 + s * 128 * v + UP * 62, W.unit(f + s * 0.5 * v), 52, 30, 24, 12, JADE) for v in (-1, 1)]
    c = np.array([720.0, -240.0, -330.0]); f = W.unit(np.array([-1.0, 0.1, 0.55])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "ear"
    for m, (r, T) in enumerate(((190, GOLD), (138, JADE), (84, GOLD))): n = 26 - 6 * m; [w.plate(c + s * r * 0.68 * math.cos(b) + u * r * (1.0 if math.sin(b) > 0 else 1.25) * math.sin(b) - f * 24 * m, f, W.unit(-s * 0.68 * math.sin(b) + u * math.cos(b)), (40, 34, math.tau * r * 0.9 / n), T) for b in (0.5 + (math.tau - 0.9 - 0.35 * m) * i / n for i in range(n))]
    c = np.array([120.0, SQUARE, -640.0]); w.part = "shoe"
    for j in range(5): h = 30 + 46.0 * j; long = (330, 320, 270, 150, 140)[j]; mid = (0, 0, -30, -90, -95)[j]; n = 26 if j < 3 else 16; [w.plate(c + np.array([mid + long * math.cos(b), h, (104 - 7 * j) * math.sin(b)]), W.unit(np.array([math.cos(b) * 0.4, 0, math.sin(b)])), W.unit(np.array([-long * math.sin(b), 0, 104 * math.cos(b)])), (43, 20, math.tau * (long + 104) / 2 / n - 3), RUBY if j else W.BLUE) for b in np.arange(n) * math.tau / n if np.linalg.norm(c + np.array([mid + long * math.cos(b), h, 0])) < 1090]
    w.part = "lace"; [w.plate(c + np.array([-20.0 + 52 * i, 178 - 16 * i, 0]), W.unit(UP + X * 0.3), W.unit(Z + X * 0.35 * v), (12, 12, 120), GOLD) for i in range(4) for v in (-1, 1)]


def town(w):
    w.part = "stone of the square"
    for j in range(7): r = 50 + 88.0 * j; n = max(6, int(math.tau * r / 104)); [w.plate(out(b) * r + UP * (SQUARE - 14), UP, out(b), (math.tau * r / n - 5, 15, 83), (W.BLUE, JADE, W.BLUE, GOLD)[(i + 2 * j) % 4]) for i in range(n) for b in (math.tau * (i + 0.5 * (j % 2)) / n,)]
    for i, (a, r, y) in enumerate(((2.15, 900, -480), (2.45, 910, -430), (2.8, 900, -400), (-2.75, 900, -400), (-2.4, 910, -430), (1.55, 960, -520), (0.72, 900, -560), (-0.66, 850, -600), (3.1, 930, -360))):
        c = out(a) * r + UP * y; f = W.unit(-out(a) + Z * 0.35); s = np.cross(UP, f); T = (RUBY, JADE, GOLD)[i % 3]; high = 2 + i % 2
        if np.linalg.norm(c + UP * 230) > 1080: c = c * 0.93
        w.part = "small house"; [w.plate(c + s * 44 * e + UP * (30 + 62 * j), f, UP, (42, 84, 59), T if (e + j) % 2 else W.BLUE) for e in (-1, 0, 1) for j in range(high)]; w.part = "pointed roof"; [w.plate(c + s * 38 * v + UP * (62 * high + 34), W.unit(UP + s * 0.8 * v), f, (92, 12, 100), RUBY if T != RUBY else GOLD) for v in (-1, 1)]; w.part = "door of the house"; w.plate(c + UP * 24 + f * 46, f, UP, (22, 8, 44), GOLD if T != GOLD else JADE)
    p = np.array([500.0, SQUARE, -470.0]); w.part = "crane"; h = 1000.0; [w.plate(p + UP * (30 + 56 * j) + out(1.57 * q + 0.8) * 30, out(1.57 * q + 0.8), W.unit(UP + np.cross(UP, out(1.57 * q + 0.8)) * 0.55 * (-1) ** j), (11, 11, 60), GOLD) for j in range(int(h / 56)) for q in range(4) if np.linalg.norm(p + UP * (60 + 56 * j)) < 1050]; top = p + UP * 1000; arm = np.array([-330.0, top[1] + 330, -330.0]); w.rod([top, arm], 30, 30, 70, GOLD); w.part = "rope of the crane"; w.rod([arm, arm - UP * 200], 8, 8, 62, W.BLUE); w.part = "button on the rope"; b = arm - UP * 262; w.ring(b, Z, 58, 20, 24, 14, RUBY); [w.ring(b + np.array([20.0 * u, 20.0 * v, 0]), Z, 9, 10, 9, 6, GOLD) for u in (-1, 1) for v in (-1, 1)]
    for v, z in ((-1, 470.0), (1, 500.0)):
        c = np.array([330.0 * v, SQUARE, z]); w.part = "lorry"; [w.plate(c + np.array([44.0 * e, 44, 0]), UP, Z, (41, 14, 96), JADE if v > 0 else RUBY) for e in (-1, 0, 1, 2)]; w.plate(c + np.array([-104.0, 74, 0]), X, UP, (90, 58, 92), GOLD); [w.ring(c + np.array([x, 20, 48.0 * e]), Z, 19, 14, 12, 9, W.BLUE) for x in (-100.0, 0.0, 84.0) for e in (-1, 1)]; w.part = "eyebrow on the lorry"; [w.plate(c + np.array([30.0 * e + 20, 70 + 18 * math.cos(0.5 * e), 0]), W.unit(UP + X * 0.25 * e), Z, (28, 26, 70), W.BLUE if e % 2 else GOLD) for e in (-2, -1, 0, 1, 2)]
    c = np.array([0.0, SQUARE, 470.0]); w.part = "stand for the statue"; [w.ring(c + UP * (14 + 25 * j), UP, 66 - 14 * j, 23, 20, 12, GOLD if j % 2 else W.BLUE) for j in range(3)]
    for i, (x, z, h) in enumerate(((-110, 560, 200), (110, 565, 190), (-200, 420, 170), (195, 400, 180), (40, 585, 150))): person(w, np.array([float(x), SQUARE, float(z)]), W.unit(np.array([-x * 0.006, 0, 0.5])), h, (RUBY, JADE, GOLD)[i % 3], (GOLD, RUBY, JADE)[i % 3], "the town", True)
    w.part = "flag on a string"
    for k, (z, low) in enumerate(((520.0, 400.0), (330.0, 470.0), (90.0, 590.0), (-160.0, 580.0), (-400.0, 470.0))):
        r = math.sqrt(1060.0 ** 2 - z * z); c = lambda t: np.array([t * r * 0.66, low + (r * 0.72 - low) * t * t, z])
        for i in range(-13, 14): p = c(i / 13.5); d = W.unit(c(i / 13.5 + 0.02) - p); n = W.unit(np.cross(d, Z)); w.plate(p, n, d, (9, 9, r * 0.055), GOLD); [w.plate(p - UP * (16 + 19 * j), Z, X, (18, 8, 46 - 15 * j), (RUBY, JADE, GOLD)[(i + k) % 3]) for j in range(3)]
    w.part = "moustache"
    for v in (-1, 1): [w.plate(np.array([v * (34.0 + 40 * i), -330 - 62 * math.sin(i / 3.4) + 5.5 * max(0, i - 5) ** 2 + 24 * j, -800.0 + 1.5 * i * i]), W.unit(Z + X * -0.1 * v), W.unit(X * v + UP * (0.45 * (i - 4) / 4)), (25, 34 - 6 * abs(j), 42), RUBY if (i + j) % 3 else GOLD) for i in range(9) for j in (-2, -1, 0, 1, 2) if abs(j) < 3 - i // 4]
    w.part = "pigeon"
    for i in range(40): a = 2.4 * i; e = -0.25 + 1.1 * ((i * 0.618) % 1); d = out(a) * math.cos(e) + UP * math.sin(e); c = d * (650 + 200 * ((i * 0.377) % 1)); g = np.cross(UP, out(a)); w.ring(c, out(a + 1.2), 9, 26, 9, 6, W.BLUE if i % 2 else RUBY); [w.plate(c + g * 22 * v + UP * 10, W.unit(UP - g * 0.5 * v), g * v + UP * 0.5, (17, 7, 32), W.BLUE if i % 2 else JADE) for v in (-1, 1)]


def cave(w):
    for m in range(18):
        v = 0.12 + 0.135 * m; r = 1150 * math.sin(v); n = max(5, int(math.tau * r / 146)); w.part = "wall of the cave"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v)
            if (d[2] > 0.62 and m > 3) or d[1] < -0.72: continue
            h = 12 + 13 * ((5 * i + 3 * m) % 4); w.plate(d * (1158 - h / 2), d, np.cross(UP, d), (142, h, math.tau * r / n - 8), PATCH if (i + 2 * m) % 12 == 0 else ROCK)


def build(w):
    eye_of_stone(w)
    pieces(w)
    town(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "middle of the eye", "ring of the eye", "lid of the eye", "eyelash", "very large eye", "nail", "window in the finger", "end of the finger", "finger", "thumb", "palm of the hand", "side of the nose", "nose", "ear", "lace", "shoe", "button on the rope", "rope of the crane", "crane", "eyebrow on the lorry", "lorry", "stand for the statue", "hat of the town", "head of the town", "arm of the town", "coat of the town", "leg of the town", "door of the house", "pointed roof", "small house", "moustache", "flag on a string", "pigeon", "stone of the square", "wall of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Watchers", "cytoplasm": ("Sherd", "clumps"), "sky": "Overhang"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
