"""Underneath a very old oak tree, in January, where its feet come through the ceiling."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "rootsocks"
SEED = 6456
NAME = "It Has Got Another Toe"
DESCRIPTION = "The core is the wool. It is all one ball, Edna has been winding it since the summer. She is a badger, and she has the front room under the tree. And its feet come through. They always have. And in January you can hear it, at night, the whole tree, it goes, oooh, and it stamps. You would, if you were standing in that. It has been standing in it for nine hundred years. So she thought, well, it is only a sock. That was eleven years ago. She did not know then that they grow. She gets to the end of the row, and she counts them, and she has a cup of tea, and there is a new one come through over by the clock. There are small ones for the small ones. She did a few with a pattern. She had some left over, and she has done the walls. And it has never said a thing. It is a tree, you do not expect a card. It has stopped stamping. It was a very quiet winter, and there was not a sound from up there, only a sort of a hum. And in April she went up to do her step, and everybody was in the lane, looking. They had stopped a bus. It had come into leaf in the night. She had to go and get her glasses. They were red and yellow, all of them, right up to the top, in stripes. It had done the heels."
ORIGIN = {
    "maker": "a very large ball of wool with two needles in it",
    "today": "a badger's front room under an oak tree, whose roots all have a sock on",
    "needs": "a very large ball of wool with needles, thick roots that come down from the roof all the way round with a striped sock on every one, small roots with small socks, a wall that is knitted in zigzags, a badger in a rocking chair, a basket of wool, a tea cup on a table, a rug",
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


def wool(w):
    """Three windings laid over one another, each on its own axis."""
    axes = [W.unit(np.array(a, float)) for a in ((0.3, 1, 0.25), (1, -0.25, 0.45), (-0.55, 0.35, 0.9))]
    def colour(d):
        k = int(np.argmin([abs(d @ a) for a in axes])); return (RUBY, GOLD, JADE)[k]
    w.part = "ball of wool"; n = 1500
    for k in range(n):
        y = 1 - 2 * (k + 0.5) / n; a = 2.39996 * k; r = math.sqrt(1 - y * y); d = np.array([r * math.cos(a), y, r * math.sin(a)]); q = int(np.argmin([abs(d @ x) for x in axes])); w.plate(d * 488, d, W.unit(np.cross(axes[q], d)), (30, 15, 49), colour(d))
    w.part = "needle in the wool"; [w.rod([d * 498, d * 860], 25, 25, 44, GOLD if v > 0 else RUBY) for v in (-1, 1) for d in [W.unit(np.array([0.62 * v, 0.95, 0.5]))]]; [w.plate(d * 880, d, X, (62, 28, 62), JADE) for v in (-1, 1) for d in [W.unit(np.array([0.62 * v, 0.95, 0.5]))]]


def sock(w, top, r, o, s, A, B, C, n=10):
    """A sock r wide whose top is at top; the foot goes along s."""
    h = 0.62 * r; w.part = "top of a sock"; w.ring(top, UP, r * 1.12, h, 0.3 * r, n, C); w.part = "sock"; [w.ring(top - UP * h * 1.08 * j, UP, r, h, 0.3 * r, n, A if j % 2 else B) for j in range(1, 6)]
    q = top - UP * h * 1.08 * 6.4; w.part = "heel of a sock"; w.ring(q - s * 0.25 * r, W.unit(UP + s), r * 0.95, h * 1.2, 0.3 * r, n, C); w.part = "foot of a sock"; [w.ring(q + s * (0.75 * r + h * 1.08 * j) - UP * 0.45 * r, s, r * (0.86 - 0.05 * j), h, 0.28 * r, n, A if j % 2 else B) for j in range(3)]; w.part = "toe of a sock"; e = q + s * (0.75 * r + h * 3.3) - UP * 0.45 * r; w.ring(e, s, r * 0.58, h, 0.28 * r, n - 2, C); w.plate(e + s * h * 0.75, s, UP, (r * 0.75, 0.24 * r, r * 0.75), C)


def feet(w):
    SETS = ((RUBY, GOLD, JADE), (JADE, GOLD, RUBY), (RUBY, JADE, GOLD))
    for k in range(13):
        a = math.tau * (k + 0.5) / 13
        if math.cos(a) > 0.8: continue
        o = np.array([math.sin(a), 0, math.cos(a)]); s = np.array([math.cos(a), 0, -math.sin(a)]) * (1 if k % 2 else -1); low = 60 + 90 * math.sin(2.3 * k); P = lambda r, y, b=0.0: o * r + UP * y + s * b; w.part = "root of the oak"; tube(w, [P(150, 1080), P(430, 930, 30), P(690, 720, -20), P(850, 450, 25), P(890, 200, -10), P(885, low + 20)], lambda t: 66 - 17 * t, 8, 38, 24, lambda t, j: W.BLUE if j % 5 else JADE, 42.0); sock(w, P(885, low), 60, o, s, *SETS[k % 3])
    for k in range(15):
        a = math.tau * (k + 0.2) / 15 + 0.1; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.array([math.cos(a), 0, -math.sin(a)]); low = 640 + 55 * math.sin(1.9 * k); r = 560 + 60 * math.sin(2.7 * k); w.part = "small root"; w.rod([o * r * 0.8 + UP * 960, o * r * 0.95 + UP * (low + 130), o * r + UP * low], 27, 27, 40, W.BLUE); sock(w, o * r + UP * (low - 12), 27, o, s, *SETS[(k + 1) % 3], 8)


def wall(w):
    """The wall is knitted: every stitch is two plates that lean together."""
    w.part = "stitch in the wall"; rows = 13
    for t in range(rows):
        y = -500 + 74 * t; r = math.sqrt(1125.0 ** 2 - y * y); n = 6 * int(math.tau * r / 98 / 6)
        for k in range(n):
            a = math.tau * k / n; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.array([math.cos(a), 0, -math.sin(a)])
            if o[2] > 0.66: continue
            z = abs(k % 6 - 3); T = RUBY if (t + z) % 7 == 0 else GOLD if (t + z) % 7 == 3 else JADE if t % 6 == 5 and k % 2 else W.BLUE
            [w.plate(o * r + s * 20 * v + UP * y, W.unit(-o - UP * y / r), W.unit(UP + s * 0.5 * v), (31, 18, 72), T) for v in (-1, 1)]


def edna(w):
    p = np.array([395.0, GROUND + 34, 640.0]); f = W.unit(np.array([-0.3, 0, 0.95])); s = np.cross(UP, f); P = lambda x, y, d=0.0: p + s * x + UP * y + f * d; w.part = "rocking chair"; [w.rod([P(66 * v, 22, -88), P(66 * v, 4, -30), P(66 * v, 4, 30), P(66 * v, 22, 88)], 15, 15, 31, GOLD) for v in (-1, 1)]; [w.plate(P(-44 + 22 * i, 132, -64), f, UP, (14, 13, 178), GOLD) for i in range(5)]; w.plate(P(0, 230, -64), f, s, (24, 18, 124), GOLD); w.plate(P(0, 52, 0), UP, s, (104, 13, 124), GOLD)
    w.part = "dress of Edna"; [w.ring(P(0, 78 + 29 * j, -4), UP, (50, 47, 41)[j], 28, 27, 10, RUBY) for j in range(3)]; [w.rod([P(24 * v, 76, 44), P(24 * v, 70, 82), P(24 * v, 34, 92)], 24, 24, 28, RUBY) for v in (-1, 1)]; w.part = "slipper of Edna"; [w.plate(P(24 * v, 15, 102), UP, f, (28, 18, 44), JADE) for v in (-1, 1)]; h = P(0, 186, 2); w.part = "stripe on Edna"; [w.plate(h + s * 17 * v + f * 41 + UP * 6, f, UP, (15, 11, 46), JADE) for v in (-1, 1)]; w.part = "nose of Edna"; w.plate(h + f * 60 - UP * 12, f, s, (15, 18, 18), RUBY); w.part = "face of Edna"; w.plate(h + f * 42 + UP * 4, f, UP, (15, 12, 50), GOLD); w.plate(h + f * 46 - UP * 14, f, s, (17, 9, 17), GOLD); w.part = "head of Edna"; [w.ring(h + UP * (22 * j - 10), UP, 28, 21, 22, 8, W.BLUE) for j in range(2)]; w.plate(h + UP * 26, UP, s, (36, 9, 36), W.BLUE)
    w.part = "arm of Edna"; [w.rod([P(50 * v, 140), P(76 * v, 108, 22), P(34 * v, 112, 66)], 18, 18, 30, RUBY) for v in (-1, 1)]; w.part = "needle of Edna"; [w.plate(P(17 * v, 128, 86), f, W.unit(UP + s * 0.7 * v), (7, 7, 78), GOLD) for v in (-1, 1)]; w.part = "sock on the needles"; [w.plate(P(0, 98 - 20 * j, 90), f, s, (18, 13, 44), JADE if j % 2 else GOLD) for j in range(3)]


def front(w):
    e = np.array([330.0, GROUND + 150, 730.0]); w.part = "wool that goes to Edna"; w.rod([np.array([170.0, -455, 190]), np.array([150.0, -560, 420]), np.array([200.0, -572, 640]), e], 11, 11, 32, RUBY); q = np.array([-330.0, GROUND + 8, 640.0]); w.part = "wool in the basket"; [w.ring(q + np.array([x, y, z]), W.unit(np.array([x, 60, z + 9.0])), 25, 32, 20, 8, T) for x, y, z, T in ((-34, 82, 0, RUBY), (34, 82, 6, JADE), (0, 92, -34, GOLD), (0, 118, 6, RUBY))]; w.part = "basket"; [w.ring(q + UP * (16 + 25 * j), UP, 56 + 6 * j, 23, 14, 14, GOLD if j != 1 else W.BLUE) for j in range(3)]
    q = np.array([-120.0, GROUND + 8, 690.0]); w.part = "tea cup"; w.ring(q + UP * 88, UP, 15, 24, 9, 8, RUBY); w.plate(q + UP * 74, UP, X, (46, 6, 46), RUBY); w.part = "small table"; w.plate(q + UP * 64, UP, X, (86, 11, 86), GOLD); w.rod([q + UP * 2, q + UP * 57], 14, 14, 27, GOLD)
    w.part = "rug and floor"; ground(w, lambda m, q: (RUBY, GOLD, JADE)[m % 3] if m < 7 and (q + m) % 2 == 0 else W.BLUE); roof(w, "ceiling", lambda m, q: W.BLUE)


def build(w):
    wool(w)
    edna(w)
    front(w)
    feet(w)
    wall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "needle in the wool", "ball of wool", "needle of Edna", "sock on the needles", "slipper of Edna", "stripe on Edna", "nose of Edna", "face of Edna", "head of Edna", "arm of Edna", "dress of Edna", "rocking chair", "wool that goes to Edna", "wool in the basket", "basket", "tea cup", "small table", "top of a sock", "heel of a sock", "toe of a sock", "sock", "foot of a sock", "root of the oak", "small root", "stitch in the wall", "rug and floor", "ceiling")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windings", "membrane": "Knitting", "cytoplasm": ("Mitten", "clumps"), "sky": "Hearth"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Hedgehog", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
