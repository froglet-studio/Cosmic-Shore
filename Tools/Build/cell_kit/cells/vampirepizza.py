"""An Italian restaurant in a crypt, on a Saturday night, with every table taken."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, seen, line

KEY = "vampirepizza"
SEED = 6365
NAME = "It Just Needs a Little Something"
DESCRIPTION = "The core is the special. Orsino makes them himself. He has got the oven, and he has got the flour from Naples, and he throws them up and he catches them, he has been doing it for three hundred years. The candles are lovely. He has got a hundred and ten tables. And everybody is ever so nice about it. They say that the base is wonderful. And then they put down the fork, and they look up at the ceiling, and they do this with their fingers. They say that it just needs a little something. They can not think what it is. And Orsino says, basil. He says, a little more salt. He says it a bit too fast. He knows what it is. There was a new boy in the kitchen, in 1911, and he put some in, only the one, to be helpful, and Orsino had to lie down until the war. And there has never been any in the building since. He looks in your bag. And tonight there is a lady at table nine, on her own, with a very large hat. And she had a mouthful, and she did not do the thing with her fingers. She smiled. She said that it was perfect. And he has just seen her put something back in the hat. His eyes have started to water. He is serving table nine from table six, with a pole."
ORIGIN = {
    "maker": "a pizza with a slice taken out",
    "today": "a restaurant kept by a vampire, where there is one thing that he will not put in",
    "needs": "a very large round picture of a pizza with one slice pulled out, tables with cloths and candles and pizzas on them in rows all the way round a crypt, a vampire from behind with a pizza held up, a lady in a large hat at a table, a pepper mill",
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


def pizza(w):
    gone = lambda b: 0.42 < b % math.tau < 1.14
    def ring(r, wide, n, T, thick, R, dx=0.0, dy=0.0, test=lambda b: not gone(b)): [on(w, r * math.cos(b) + dx, r * math.sin(b) + dy, b + math.pi / 2, (wide, thick, math.tau * r / n * 500 * 0.95), T, R) for b in (np.arange(n) + 0.5) * math.tau / n if test(b)]
    w.part = "crust of the pizza"; ring(0.605, 46, 41, GOLD, 40, 508); w.part = "cheese on the pizza"; [ring(r, 34, n, GOLD, 9, 491) for r, n in ((0.52, 39), (0.447, 34), (0.374, 28), (0.301, 23), (0.228, 17), (0.155, 12), (0.082, 6))]
    w.part = "slice pulled out"; d = 0.78; dx, dy = 0.17 * math.cos(d), 0.17 * math.sin(d); test = lambda b: 0.52 < b < 1.04; ring(0.555, 40, 40, GOLD, 40, 508, dx, dy, test); [ring(r, 34, n, GOLD, 9, 491, dx, dy, test) for r, n in ((0.475, 36), (0.402, 30), (0.329, 25), (0.256, 19))]
    w.part = "sausage on the pizza"
    for x, y in ((-0.30, 0.33), (0.02, 0.40), (-0.42, 0.02), (-0.10, 0.12), (0.42, -0.06), (0.17, -0.18), (-0.27, -0.28), (0.02, -0.43), (0.36, -0.36), (0.28 + dx, 0.27 + dy)): [on(w, x + u, y + v, 0.0, (29, 24, 29), RUBY, 510) for u, v in ((-0.061, 0), (0, 0), (0.061, 0), (-0.031, 0.061), (0.031, 0.061), (-0.031, -0.061), (0.031, -0.061))]
    w.part = "leaf on the pizza"; [on(w, x + 0.038 * v * math.cos(h), y + 0.038 * v * math.sin(h), h, (22, 24, 34), JADE, 510) for x, y, h in ((-0.15, 0.31, 0.5), (-0.29, 0.17, 1.9), (0.03, -0.02, 2.6), (-0.43, -0.17, 0.9), (-0.09, -0.28, 0.2), (0.20, -0.38, 1.3), (0.25, 0.02, 0.1), (0.31, -0.21, 2.2)) for v in (-1, 1)]
    w.part = "dark behind the pizza"; shell(w, lambda d: JADE, 27, 474.0, 56)


def table(w, a, y, k):
    r = math.sqrt(1002.0 ** 2 - (y + 50) ** 2); o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o); t, t2 = ((RUBY, GOLD), (RUBY, JADE), (JADE, GOLD), (GOLD, RUBY), (RUBY, GOLD), (JADE, RUBY), (GOLD, JADE))[k % 7]; c = o * r + UP * (y - 2); v0 = 1 if k % 2 else -1
    w.part = "leg of a table"; w.plate(c + UP * 12, o, UP, (12, 12, 22), W.BLUE); w.part = "cloth of a table"; w.plate(c + UP * 40, UP, g, (44, 8, 78), t); [w.plate(c + g * 20 * i + UP * (28 - 2 * (i % 2)) - o * 22, o, UP, (18, 6, 20), t if i % 2 else W.BLUE) for i in (-1.5, -0.5, 0.5, 1.5)]
    w.part = "bottle with a candle"; w.plate(c + UP * 54 - g * 22 * v0, o, UP, (12, 12, 18), t2); w.plate(c + UP * 70 - g * 22 * v0, o, UP, (7, 8, 13), W.BLUE); w.part = "flame of a candle"; w.plate(c + UP * 85 - g * 22 * v0, o, W.unit(UP + g * 0.2 * math.sin(k)), (9, 9, 15), GOLD); w.part = "pizza on a table"; w.plate(c + UP * 48 + g * 12 * v0 - o * 5, W.unit(UP - o * 0.35), g, (27, 6, 29), t2); [w.plate(c + UP * 54 + g * (12 * v0 + 7 * i) - o * (5 + 5 * (-1) ** i), W.unit(UP - o * 0.35), g, (7, 5, 7), t) for i in (-1, 0, 1)]
    w.part = "chair at a table"
    for v in (-1, 1): w.plate(c + g * 55 * v + UP * 25, UP, g, (26, 7, 22), t2); w.plate(c + g * 65 * v + UP * 44, g, UP, (24, 7, 36), t2); w.plate(c + g * 57 * v + UP * 11, o, UP, (20, 6, 20), W.BLUE)


def cave(w):
    k = 0
    for q, y in enumerate((-398, -256, -114, 28, 170, 312, 454, 596)):
        r = math.sqrt(1002.0 ** 2 - (y + 50) ** 2); n = int(math.tau * r / 158)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n; k += 1
            if math.cos(a) * r / 1002 < 0.50: table(w, a, y, i * 5 + q * 3 + k // 11)
        m = int(math.tau * r / 92); w.part = "gallery of the crypt"
        for i in range(m):
            a = math.tau * i / m
            if math.cos(a) * r / 1002 < 0.54: o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * r + UP * (y - 12), UP, np.cross(UP, o), (78, 14, 88), W.BLUE)
    M, R = 27, 1072.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 8 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "stone of the crypt"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), RUBY if d[1] > 0.93 else W.BLUE)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "shoe of Orsino"; [w.plate(c + s * 26 * v + UP * 9, UP, f, (28, 16, 60), RUBY) for v in (-1, 1)]; w.part = "cape of Orsino"
    for j in range(5):
        for i in range(-3, 4): b = i * 0.36; wide = (92, 82, 72, 62, 54)[j]; w.plate(c + UP * (38 + 36 * j) + (s * math.sin(b) - f * math.cos(b)) * wide, s * math.sin(b) - f * math.cos(b), UP, (wide * 0.34, 14, 34), JADE if i % 2 else RUBY)
    w.part = "front of Orsino"; [w.ring(c + UP * (52 + 33 * j), UP, 36, 32, 26, 9, W.BLUE) for j in range(4)]; w.part = "collar of Orsino"; [w.plate(c + s * 45 * v - f * 22 + UP * 226, W.unit(s * v - f * 0.7), W.unit(UP + s * 0.35 * v), (56, 11, 56), RUBY) for v in (-1, 1)]; h = c + UP * 222; w.part = "head of Orsino"; w.ring(h, UP, 28, 26, 26, 8, GOLD); w.part = "hair of Orsino"; w.ring(h + UP * 26, UP, 32, 22, 28, 9, RUBY); w.ring(h + UP * 46, UP, 14, 16, 26, 6, RUBY)
    w.part = "arm of Orsino"; w.rod([c + s * 58 + UP * 194, c + s * 98 + UP * 196, c + s * 108 + UP * 248], 17, 17, 30, W.BLUE); w.rod([c - s * 58 + UP * 194, c - s * 94 + UP * 160, c - s * 84 + UP * 136 + f * 44], 17, 17, 30, W.BLUE); w.part = "hand of Orsino"; [w.plate(c + s * (108 + 13 * i) + UP * 272, f, W.unit(UP + s * 0.4 * i), (9, 12, 22), GOLD) for i in (-1, 0, 1)]; w.part = "pizza held up"; e = c + s * 108 + UP * 296; w.ring(e, UP, 46, 13, 18, 13, GOLD); w.ring(e, UP, 24, 11, 22, 7, GOLD); [w.plate(e + UP * 11 + (s * math.cos(b) + f * math.sin(b)) * 26, UP, s, (15, 9, 15), RUBY) for b in np.arange(5) * math.tau / 5]
    p = np.array([395.0, GROUND + 24, 640.0]); w.part = "cloth of table nine"; w.ring(p + Z * 62 + UP * 106, UP, 52, 12, 56, 13, RUBY); [w.plate(p + Z * 62 + (X * math.cos(b) + Z * math.sin(b)) * 84 + UP * 79, X * math.cos(b) + Z * math.sin(b), UP, (32, 9, 40), RUBY if i % 2 else W.BLUE) for i, b in enumerate(np.arange(14) * math.tau / 14)]; w.part = "leg of table nine"; [w.plate(p + Z * 62 + UP * (16 + 32 * j), Z, UP, (20, 20, 31), GOLD) for j in range(2)]; w.part = "plate at table nine"; w.ring(p + Z * 88 + UP * 119, UP, 24, 10, 15, 9, GOLD); w.plate(p + Z * 88 + UP * 121, UP, X, (30, 10, 30), JADE)
    q0 = p - Z * 46; w.part = "dress of the lady"; [w.ring(q0 + UP * (30 + 33 * j), UP, (56, 52, 48, 50, 42)[j], 32, 30, (12, 11, 11, 11, 10)[j], JADE) for j in range(5)]; h = q0 + UP * 200; w.part = "head of the lady"; [w.ring(h + UP * 26 * j, UP, (32, 35)[j], 25, 26, 9, GOLD) for j in range(2)]; w.part = "eye of the lady"; [w.plate(h + Z * 55 + X * 17 * v + UP * (22 + 4 * u), Z, W.unit(X * u + UP * 0.45), (6, 10, 11), RUBY) for v in (-1, 1) for u in (-1, 1)]; w.part = "smile of the lady"; [w.plate(h + Z * 53 + X * 11 * i + UP * (-4 + 4 * abs(i)), Z, W.unit(X + UP * 0.4 * i), (7, 10, 12), RUBY) for i in (-1, 0, 1)]
    w.part = "very large hat"; w.ring(h + UP * 50, UP, 84, 13, 60, 18, RUBY); w.ring(h + UP * 50, UP, 34, 13, 38, 9, RUBY); [w.ring(h + UP * (69 + 24 * j), UP, (36, 30)[j], 23, 28, 9, RUBY if j else GOLD) for j in range(2)]; w.part = "thing in the hat"; [w.plate(h + Z * 62 + X * (34 + 9 * i) + UP * (74 - 3 * abs(i)), Z, W.unit(UP + X * 0.25 * i), (9, 16, 24), JADE) for i in (-1, 0, 1)]; w.plate(h + Z * 62 + X * 34 + UP * 95, Z, UP, (7, 9, 15), JADE); w.part = "arm of the lady"; w.rod([q0 + X * 50 + UP * 170, q0 + X * 78 + UP * 138 + Z * 40, q0 + X * 46 + UP * 134 + Z * 96], 16, 16, 29, GOLD); w.rod([q0 - X * 50 + UP * 170, q0 - X * 84 + UP * 152 + Z * 34, q0 - X * 60 + UP * 180 + Z * 84], 16, 16, 29, GOLD); w.part = "fork of the lady"; w.rod([q0 - X * 58 + UP * 190 + Z * 92, q0 - X * 50 + UP * 236 + Z * 96], 7, 8, 24, W.BLUE)
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "pepper mill"; [w.ring(q + UP * z, UP, r1, hh, 14, n, T) for z, r1, hh, n, T in ((10, 26, 18, 9, GOLD), (30, 17, 20, 7, RUBY), (51, 12, 20, 6, RUBY), (72, 18, 20, 7, GOLD))]; w.plate(q + UP * 92, UP, X, (26, 18, 26), RUBY); w.plate(q + UP * 108, UP, X, (12, 12, 12), GOLD)
    w.part = "floor of the crypt"; ground(w, lambda m, q: GOLD if (m * 3 + q) % 7 == 0 else RUBY if (m * 3 + q) % 7 == 3 else W.BLUE)


def build(w):
    pizza(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "sausage on the pizza", "leaf on the pizza", "crust of the pizza", "slice pulled out", "cheese on the pizza", "dark behind the pizza", "pizza held up", "hand of Orsino", "collar of Orsino", "hair of Orsino", "head of Orsino", "arm of Orsino", "shoe of Orsino", "cape of Orsino", "front of Orsino", "thing in the hat", "eye of the lady", "smile of the lady", "fork of the lady", "very large hat", "head of the lady", "plate at table nine", "arm of the lady", "cloth of table nine", "leg of table nine", "dress of the lady", "pepper mill", "flame of a candle", "pizza on a table", "bottle with a candle", "chair at a table", "cloth of a table", "leg of a table", "gallery of the crypt", "stone of the crypt", "floor of the crypt")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Feast", "membrane": "Cutlery", "cytoplasm": ("Candle", "rings"), "sky": "Hearth"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Lycosa", "element": "Space", "count": 3},
]
HIVES = []
