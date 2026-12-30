"""The evening class for witches, in the big cave behind the library, on a Tuesday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "witchcakes"
SEED = 6369
NAME = "Hers Has Come Out as a Sponge"
DESCRIPTION = "The core is what was in the pot. It should have been a curse. It says so on the board. You take the eye of a newt, and you take a toe, and a bit of a storm, and you go round nine times to the left and you say the word. And everybody has done it. There are a hundred and twenty of them, and there has been a lovely lot of green smoke, and somebody's has got teeth. And then there is Nettie. She did it all the same, she had her tongue out. And it went ping. It is a sponge. It has got jam in it. It has got a cherry on the top. Last week was a plague, and hers was scones. She did a love potion in September, and it was gravy, but it was such good gravy that two people got married. She has had to stand there and hold it, with everybody looking. She is so ashamed. And Miss Grimsdyke came all the way down between the pots with her stick. She looked at it. She has been a witch for four hundred years, and she has not been given a cake in any one of them. She prodded it. And she said, in a voice like a door, that it would have to be destroyed. She said that she had better see to it herself. She has sent somebody for a plate. She has said that next week they are all going to do it Nettie's way."
ORIGIN = {
    "maker": "a cake with a cherry on the top",
    "today": "an evening class for witches, where one of them can only make cakes",
    "needs": "a very large round picture of a cake with jam in it and a cherry on the top, witches' cauldrons on fires with smoke coming out of them in rows all the way round a cave, a young witch from behind holding up a cake, an old witch with a stick, a cat",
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


def cake(w):
    Q = 0.066
    for j, (h, T, name, th) in enumerate(((7, W.BLUE, "sugar on the cake", 34), (8, GOLD, "sponge of the cake", 24), (8, GOLD, "sponge of the cake", 24), (8, RUBY, "jam in the cake", 36), (8, W.BLUE, "cream in the cake", 38), (8, GOLD, "sponge of the cake", 24), (8, GOLD, "sponge of the cake", 24), (7, GOLD, "sponge of the cake", 24))):
        for i in range(-h, h + 1): w.part = name; x = i * Q; on(w, x, 0.17 - j * Q - 0.03 * (1 - (i / 8.0) ** 2), 0.0, (31, th, 31), T, 501 + th / 6)
    w.part = "drip of jam"; [on(w, x, -0.165, 0.0, (34, 34, 20), RUBY, 512) for x in (-0.36, -0.14, 0.05, 0.27, 0.45)]
    w.part = "cherry on the cake"; [on(w, 0.06 * i, 0.30 + 0.06 * j, 0.0, (28.5, 34, 28.5), RUBY, 506) for i in range(-2, 3) for j in range(-1, 4) if math.hypot(i, j - 1) < 2.4]; w.part = "shine on the cherry"; on(w, 0.06, 0.42, 0.0, (16, 12, 16), GOLD, 528); w.part = "stalk of the cherry"; [on(w, -0.02 - 0.05 * i, 0.50 + 0.055 * i, 0.9, (16, 28, 34), GOLD, 505) for i in range(4)]
    w.part = "plate of the cake"; [on(w, 0.075 * i, -0.41, 0.0, (28, 36, 35), RUBY, 507) for i in range(-8, 9)]; [on(w, 0.075 * i, -0.475, 0.0, (28, 30, 35), RUBY, 503) for i in range(-4, 5)]
    w.part = "dark behind the cake"; shell(w, lambda d: JADE, 27, 474.0, 56)


def pot(w, a, y, k):
    r = math.sqrt(1002.0 ** 2 - (y + 55) ** 2); o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o); t, t2 = ((RUBY, GOLD), (JADE, GOLD), (RUBY, JADE), (JADE, RUBY), (GOLD, JADE), (RUBY, GOLD), (GOLD, RUBY))[k % 7]; c = o * r + UP * (y - 2); P = lambda x, z, q=0.0: c + g * x + UP * z - o * q; m = (k + k // 7) % 6
    w.part = "fire under a pot"; [w.plate(P(13 * i, 8 + 3 * (i == 0), 4), o, W.unit(UP + g * 0.25 * i), (9, 14, 17 + 5 * (i == 0)), GOLD if t != GOLD else RUBY) for i in (-1, 0, 1)]; w.part = "pot on a fire"; [w.plate(P(0, z), o, g, (15, 36 - 4 * (abs(z - 40) > 10), L), t) for z, L in ((24, 40), (40, 58), (56, 50))]; w.part = "rim of a pot"; w.plate(P(0, 68), o, g, (8, 38, 62), t2)
    w.part = "smoke from a pot"
    if m in (0, 1, 4): s0 = 1 if m else -1; [w.plate(P(s0 * 13 * math.sin(1.3 * i + k), 80 + 14 * i), o, W.unit(UP + g * s0 * 0.6 * math.cos(1.3 * i + k)), (17 - 3 * i, 15, 15), t2 if i == 0 else W.BLUE) for i in range(4)]
    elif m == 2: [w.plate(P(x, z), o, W.unit(UP + g * 0.3), (z / 8, 14, z / 8), t2) for x, z in ((-14, 82), (6, 95), (-3, 112), (18, 80))]
    elif m == 3: w.part = "thing in a pot"; w.plate(P(0, 84), o, g, (20, 26, 40), t2); [w.plate(P(10 * v, 87, 15), o, UP, (9, 6, 9), t) for v in (-1, 1)]; [w.plate(P(24 * v, 98), o, W.unit(UP + g * 0.6 * v), (8, 12, 18), t2) for v in (-1, 1)]
    else: w.part = "thing in a pot"; [w.plate(P(7 * math.sin(1.1 * i), 80 + 12 * i), o, W.unit(UP + g * 0.6 * math.cos(1.1 * i)), (11 - 1.5 * i, 14, 14), t2) for i in range(4)]
    w.part = "spoon in a pot"; w.plate(P(24 if k % 2 else -24, 88, -6), o, W.unit(UP + g * (0.4 if k % 2 else -0.4)), (6, 8, 38), W.BLUE)


def cave(w):
    k = 0
    for q, y in enumerate((-398, -244, -90, 64, 218, 372, 526, 672)):
        r = math.sqrt(1002.0 ** 2 - (y + 55) ** 2); n = int(math.tau * r / 134)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n; k += 1
            if math.cos(a) * r / 1002 < 0.51: pot(w, a, y, i * 5 + q * 3 + k // 11)
        m = int(math.tau * r / 92); w.part = "ledge of the class"
        for i in range(m):
            a = math.tau * i / m
            if math.cos(a) * r / 1002 < 0.54: o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * r + UP * (y - 13 + 3 * math.sin(2.1 * i)), W.unit(UP + o * 0.08 * math.sin(1.7 * i)), np.cross(UP, o), (68, 12, 86), W.BLUE)
    M, R = 27, 1072.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 8 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "rock of the class"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), GOLD if d[1] > 0.93 else W.BLUE)


def front(w):
    def hat(h, T, T2, lean): w.ring(h, UP, 58, 12, 44, 14, T); [w.ring(h + UP * (18 + 24 * j) + lean * j * j, UP, (32, 23, 14)[j], 23, (28, 25, 20)[j], (9, 7, 5)[j], T2 if j == 0 else T) for j in range(3)]; w.plate(h + UP * 88 + lean * 11, Z, W.unit(UP + lean * 0.05), (13, 13, 26), T)
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "boot of Nettie"; [w.plate(c + s * 26 * v + UP * 10, UP, f, (28, 18, 54), GOLD) for v in (-1, 1)]; w.part = "stocking of Nettie"; [w.ring(c + s * 26 * v + UP * (34 + 27 * j), UP, 11, 26, 18, 6, JADE if j else RUBY) for v in (-1, 1) for j in range(2)]; w.part = "dress of Nettie"; [w.ring(c + UP * (92 + 31 * j), UP, (72, 60, 50, 42)[j], 30, 28, (14, 12, 11, 10)[j], RUBY) for j in range(4)]; w.part = "patch on her dress"; [w.plate(c + W.unit(-f + s * x) * rr + UP * z, W.unit(-f + s * x), UP, (24, 10, 24), JADE) for x, z, rr in ((-0.5, 92, 91), (0.45, 122, 79))]
    h = c + UP * 214; w.part = "head of Nettie"; w.ring(h, UP, 32, 26, 25, 9, GOLD); w.part = "hair of Nettie"; [w.plate(h - f * 50 + s * 15 * i + UP * (-6 - 4 * abs(i)), f, W.unit(UP + s * 0.12 * i), (14, 16, 50), GOLD) for i in (-2, -1, 0, 1, 2)]; w.part = "hat of Nettie"; hat(h + UP * 22, RUBY, JADE, s * -2.5); w.part = "arm of Nettie"; [w.rod([c + s * 48 * v + UP * 184, c + s * 88 * v + UP * 176 + f * 26, c + s * 40 * v + UP * 188 + f * 96], 17, 17, 30, RUBY) for v in (-1, 1)]
    w.part = "cake of Nettie"; e = c + s * 118 + UP * 24 - f * 6; [w.ring(e + UP * (14 + 17 * j), UP, 34, 16, 26, 10, GOLD if j != 1 else RUBY) for j in range(3)]; w.plate(e + UP * 60, UP, s, (54, 10, 54), GOLD); w.plate(e + UP * 74, UP, s, (17, 17, 17), RUBY)
    p = np.array([395.0, GROUND + 24, 640.0]); w.part = "shoe of the teacher"; [w.plate(p + X * 24 * v + Z * 34 + UP * 9, UP, Z, (26, 16, 62), GOLD) for v in (-1, 1)]; w.part = "gown of the teacher"; [w.ring(p + UP * (34 + 33 * j) + Z * (3 * j), UP, (68, 60, 52, 46, 40)[j], 32, 30, (14, 12, 11, 10, 9)[j], JADE) for j in range(5)]; w.part = "shawl of the teacher"; w.ring(p + UP * 178 + Z * 13, UP, 60, 19, 16, 13, GOLD); h = p + UP * 208 + Z * 18; w.part = "head of the teacher"; [w.ring(h + UP * 26 * j, UP, (30, 34)[j], 25, 26, 9, GOLD) for j in range(2)]
    w.part = "nose of the teacher"; [w.plate(h + Z * (58 + 17 * j) + UP * (14 - 9 * j), Z, W.unit(UP - Z * 0.5), (15 - 3 * j, 17, 22), RUBY) for j in range(2)]; w.part = "eye of the teacher"; [w.plate(h + Z * 54 + X * 19 * v + UP * 28, Z, W.unit(X * v + UP * 0.45), (9, 10, 20), RUBY) for v in (-1, 1)]; w.part = "hat of the teacher"; hat(h + UP * 46, JADE, RUBY, X * 3.5); w.part = "arm of the teacher"; w.rod([p + X * 50 + UP * 172, p + X * 92 + UP * 140 + Z * 26, p + X * 100 + UP * 156 + Z * 60], 16, 16, 29, JADE); w.rod([p - X * 50 + UP * 172, p - X * 88 + UP * 148 + Z * 34, p - X * 76 + UP * 128 + Z * 92], 16, 16, 29, JADE); w.part = "stick of the teacher"; w.rod([p + X * 104 + UP * 210 + Z * 66, p + X * 108 + UP * 6 + Z * 72], 11, 11, 30, RUBY)
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "cat of the class"; [w.ring(q + UP * (15 + 25 * j), UP, (30, 26, 18)[j], 24, 20, (9, 8, 7)[j], RUBY) for j in range(3)]; w.ring(q + UP * 88 + Z * 4, UP, 20, 26, 20, 7, RUBY); [w.plate(q + X * 17 * v + UP * 109, Z, W.unit(UP + X * 0.35 * v), (14, 11, 22), RUBY) for v in (-1, 1)]; w.part = "eye of the cat"; [w.plate(q + Z * 37 + X * 11 * v + UP * 92, Z, UP, (12, 8, 10), GOLD) for v in (-1, 1)]; w.part = "tail of the cat"; w.rod([q + X * 34 + UP * 10, q + X * 62 + UP * 20, q + X * 66 + UP * 58], 11, 11, 23, RUBY)
    w.part = "floor of the class"; ground(w, lambda m, q: JADE if (m * 3 + q) % 7 == 0 else RUBY if (m * 3 + q) % 7 == 3 else W.BLUE)


def build(w):
    cake(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shine on the cherry", "stalk of the cherry", "cherry on the cake", "drip of jam", "jam in the cake", "cream in the cake", "sugar on the cake", "sponge of the cake", "plate of the cake", "dark behind the cake", "cake of Nettie", "patch on her dress", "hat of Nettie", "hair of Nettie", "head of Nettie", "arm of Nettie", "boot of Nettie", "stocking of Nettie", "dress of Nettie", "eye of the teacher", "nose of the teacher", "stick of the teacher", "hat of the teacher", "shawl of the teacher", "head of the teacher", "arm of the teacher", "shoe of the teacher", "gown of the teacher", "eye of the cat", "tail of the cat", "cat of the class", "thing in a pot", "smoke from a pot", "spoon in a pot", "rim of a pot", "fire under a pot", "pot on a fire", "ledge of the class", "rock of the class", "floor of the class")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Crockery", "membrane": "Steam", "cytoplasm": ("Whelk", "whorl"), "sky": "Smoke"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Lycosa", "element": "Space", "count": 3},
]
HIVES = []
