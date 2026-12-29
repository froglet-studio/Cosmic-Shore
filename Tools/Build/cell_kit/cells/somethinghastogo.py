"""A balloon in a very deep shaft, with people living all the way up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "somethinghastogo"
SEED = 6501
NAME = "Something Else Will Have to Go"
DESCRIPTION = "The core is the balloon. They wanted to see what was at the top. And it goes up a little way, and it stops, and they all look at each other, and somebody throws something out. It was the sand to begin with. And then it was the tent, and the piano, and the stool that goes with the piano. And off it goes again. Now there are people who live in that shaft, they have got a ledge each, and they had never had anything. And one morning there was a sofa. They have done very well. Number eight has got the piano, and number nine has got the stool, and they had not spoken before that. There is somebody with a wedding cake. It has stopped again. There is nothing left in the basket but a flask, and the four of them. And they have all looked at the flask, and then they looked at Uncle Bert. And he said that he had been thinking. There is a lady on the next ledge with a piano. He has been listening to her since Tuesday. And he plays the violin."
ORIGIN = {
    "maker": "a very large balloon with stripes and a net over it",
    "today": "a deep shaft with a balloon in it and people on ledges who catch things",
    "needs": "a very large balloon with stripes and a net over it, a basket on ropes with four people in it, a man with a violin, a round shaft with ledges all the way up, people on the ledges with things that they have caught, a piano, a sofa, a clock, a wedding cake, a bath, a bicycle, things that are still on the way down, sand bags, lamps, doors",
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


def balloon(w):
    w.part = "net on the balloon"
    for i in range(24):
        for v in (-1, 1): pts = [W.unit(out(math.tau * i / 24 + v * 0.13 * (j - 2)) * math.cos(0.42 * j - 0.75) + UP * math.sin(0.42 * j - 0.75)) * 523 for j in range(5)]; w.rod(pts, 8, 8, 66, W.BLUE)
    w.part = "patch on the balloon"; [on(w, 0.27 + 0.062 * i, 0.21 + 0.06 * j, 0, (28, 14, 28), JADE, 508) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    w.part = "crown of the balloon"; [w.ring(UP * (494 + 14 * j), UP, 84 - 30 * j, 13, 34, 16 - 4 * j, JADE if j else GOLD) for j in range(3)]; w.part = "neck of the balloon"; [w.ring(-UP * (496 + 24 * j), UP, 122 - 16 * j, 23, 24, 18 - 2 * j, RUBY if j % 2 else GOLD) for j in range(4)]; w.part = "balloon"; shell(w, lambda d: (RUBY, GOLD, RUBY, W.BLUE)[int(8 * math.atan2(d[0], d[2]) / math.pi + 16.5) % 4], 37, 484.0, 42)


BASKET = np.array([0.0, -880.0, 0.0])


def basket(w):
    c = BASKET; w.part = "rope of the basket"
    for i in range(12): b = math.tau * i / 12; w.rod([out(b) * 330 - UP * 400, out(b) * 230 - UP * 560, out(b) * 118 + c + UP * 74], 7, 7, 44, W.BLUE)
    w.part = "basket"
    for j in range(5): n = 18; [w.plate(c + out(math.tau * (i + 0.5 * (j % 2)) / n) * (118 + 3 * j) + UP * (-62 + 27 * j), out(math.tau * (i + 0.5 * (j % 2)) / n), np.cross(UP, out(math.tau * (i + 0.5 * (j % 2)) / n)), (24, 13, math.tau * 120 / n - 3), GOLD if (i + j) % 3 else RUBY) for i in range(n)]
    w.plate(c - UP * 78, UP, X, (170, 12, 170), GOLD)
    for k, (x, z, T, U, n) in enumerate(((56, 46, JADE, RUBY, "Uncle Bert"), (-56, 46, RUBY, JADE, "somebody in the basket"), (-50, -50, W.BLUE, GOLD, "somebody in the basket"), (52, -50, RUBY, W.BLUE, "somebody in the basket"))): person(w, c + np.array([x, -44.0, z]), W.unit(np.array([x * 0.5, 0, z])), 158, T, U, n, k == 1)
    w.part = "violin"; v = c + np.array([72.0, 84.0, 106.0]); w.plate(v, Z, W.unit(UP + X * 0.6), (26, 11, 42), RUBY); w.plate(v + W.unit(UP + X * 0.6) * 40, Z, W.unit(UP + X * 0.6), (8, 9, 36), GOLD); w.rod([v + np.array([-34.0, 10.0, 14.0]), v + np.array([44.0, -12.0, 14.0])], 4, 5, 40, W.BLUE); w.part = "last bag of sand"; [w.ring(c + out(b) * 146 + UP * (6 - 18 * j), UP, 13 + 4 * j, 17, 10, 7, JADE) for b in (1.6, 3.2, 4.8) for j in range(2)]


def thing(w, c, f, k):
    """Something that has been thrown out. Its bottom is at c."""
    s = np.cross(UP, f); T, U = ((RUBY, GOLD), (JADE, RUBY), (GOLD, JADE))[k % 3]; kind = k % 9
    if kind == 0: w.part = "piano"; [w.plate(c + UP * (24 + 42 * j) - f * 14, f, s, (40, 34, 116), T) for j in (0, 1)]; w.plate(c + UP * 52 + f * 18, UP, s, (32, 13, 116), T); [w.plate(c + UP * 62 + f * 20 + s * 14 * i, UP, f, (11, 7, 28), W.BLUE if i % 2 else U) for i in range(-3, 4)]
    elif kind == 1: w.part = "sofa"; w.plate(c + UP * 26, UP, f, (128, 24, 54), T); w.plate(c + UP * 58 - f * 30, f, s, (52, 17, 128), T); [w.plate(c + UP * 38 + s * 74 * v, s, f, (48, 17, 58), U) for v in (-1, 1)]
    elif kind == 2: w.part = "clock"; [w.plate(c + UP * (25 + 50 * j), f, UP, (54 - 14 * (j == 1), 36, 48), T) for j in range(3)]; w.ring(c + UP * 126 + f * 21, f, 20, 8, 7, 9, U)
    elif kind == 3: w.part = "cake"; [w.ring(c + UP * (13 + 24 * j), UP, 44 - 12 * j, 23, 24, 12 - 2 * j, T if j % 2 else W.BLUE) for j in range(4)]; w.plate(c + UP * 112, f, UP, (13, 10, 24), U)
    elif kind == 4: w.part = "bath"; w.ring(c + UP * 30 - s * 24, UP, 36, 40, 10, 10, T); w.ring(c + UP * 30 + s * 24, UP, 36, 40, 10, 10, T); w.plate(c + UP * 10, UP, s, (56, 9, 112), T); [w.plate(c + s * 52 * v + UP * 58, UP, f, (12, 8, 22), U) for v in (-1, 1)]
    elif kind == 5: w.part = "bicycle"; [w.ring(c + UP * 32 + s * 46 * v, f, 27, 7, 7, 13, T) for v in (-1, 1)]; w.rod([c + UP * 32 - s * 46, c + UP * 70 - s * 18, c + UP * 70 + s * 32, c + UP * 32 + s * 46], 7, 7, 40, U); w.plate(c + UP * 82 - s * 22, UP, s, (16, 8, 30), U)
    elif kind == 6: w.part = "tent"; [w.plate(c + UP * (18 + 26 * j) + s * v * (56 - 23 * j), W.unit(UP * 0.7 + s * v), f, (33, 10, 104), T if j % 2 else U) for j in range(3) for v in (-1, 1)]
    elif kind == 7: w.part = "lamp with a shade"; w.ring(c + UP * 7, UP, 20, 12, 14, 8, T); w.rod([c + UP * 14, c + UP * 92], 8, 8, 36, W.BLUE); [w.ring(c + UP * (92 + 18 * j), UP, 34 - 9 * j, 17, 8, 11, U) for j in range(3)]
    else: w.part = "chest"; w.plate(c + UP * 24, UP, s, (56, 44, 90), T); w.plate(c + UP * 53, UP, s, (52, 13, 92), U); w.plate(c + UP * 42 + f * 30, f, UP, (15, 7, 18), W.BLUE)


def shaft(w):
    """The round shaft, its ledges and who lives there."""
    k = 0
    for m, y in enumerate((-760, -560, -360, -160, 40, 240, 440, 640)):
        r = min(985.0, math.sqrt(1100.0 ** 2 - (abs(y + 60) + 80) ** 2)); n = 9
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n + 0.11 * m
            if abs((a + math.pi) % math.tau - math.pi) < 0.62 and y > -500: continue
            o = out(a); s = np.cross(UP, o); c = o * (r - 40) + UP * y; w.part = "ledge"; [w.plate(c + s * 62 * j - UP * 13 + o * (4 * abs(j)), UP, s, (128 - 22 * abs(j), 22, 60), (JADE if m % 2 else GOLD) if j % 2 else W.BLUE) for j in (-2, -1, 0, 1, 2)]; w.part = "door of a ledge"; [w.plate(c + o * 66 - s * 96 + UP * (20 + 38 * j), o, s, (36, 13, 52), RUBY if m % 2 else JADE) for j in range(3)]; w.plate(c + o * 60 - s * 80 + UP * 56, o, UP, (9, 9, 9), GOLD)
            if y + 170 < 800:
                person(w, c + s * 86 - o * 6, W.unit(-o - s * 0.5), 128, (JADE, GOLD, RUBY)[(i + m) % 3], (RUBY, W.BLUE, JADE)[(i + 2 * m) % 3], "somebody on a ledge", k % 2 == 0); thing(w, c - s * 14 - o * 22, -o, k * 4 + m)
            k += 1


def falling(w):
    for k in range(20):
        a = 0.55 + 2.39996 * k; y = 330 - 47.0 * k; o = out(a)
        if abs((a + math.pi) % math.tau - math.pi) < 0.35: continue
        tip = W.unit(out(1.9 * k)); c = o * (690 + 40 * (k % 3)) + UP * y; thing(w, c, tip, k * 5 + 2); w.part = "wind behind a thing"; [w.plate(c + UP * (190 + 18 * abs(j)) + np.cross(UP, tip) * 34 * j, o, UP, (6, 6, 58), W.BLUE) for j in (-1, 0, 1)]


def rock(w):
    for m in range(16):
        y = -900 + 116.0 * m; r = min(1060.0, math.sqrt(1158.0 ** 2 - (abs(y) + 56) ** 2)); n = int(math.tau * r / 142); w.part = "wall of the shaft"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n
            if abs((a + math.pi) % math.tau - math.pi) < 0.70 and y > -640: continue
            h = 14 + 14 * ((5 * i + 3 * m) % 4); w.plate(out(a) * (r + 14 - h / 2) + UP * y, out(a), np.cross(UP, out(a)), (108, h, math.tau * r / n - 7), RUBY if m % 5 == 3 and i % 2 else JADE if (i + 3 * m) % 9 == 0 else W.BLUE)
    w.part = "light at the top"; [w.plate(out(math.tau * i / 14) * (290 - 80 * j) + UP * (1052 + 26 * j), W.unit(UP - out(math.tau * i / 14) * 0.4), out(math.tau * i / 14), (34, 11, 72), GOLD) for i in range(14) for j in range(3)]


def build(w):
    balloon(w)
    basket(w)
    falling(w)
    shaft(w)
    rock(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "net on the balloon", "patch on the balloon", "crown of the balloon", "neck of the balloon", "balloon", "violin", "hat of Uncle Bert", "head of Uncle Bert", "arm of Uncle Bert", "coat of Uncle Bert", "leg of Uncle Bert", "hat of somebody in the basket", "head of somebody in the basket", "arm of somebody in the basket", "coat of somebody in the basket", "leg of somebody in the basket", "hat of somebody on a ledge", "head of somebody on a ledge", "arm of somebody on a ledge", "coat of somebody on a ledge", "leg of somebody on a ledge", "last bag of sand", "basket", "rope of the basket", "piano", "sofa", "clock", "cake", "bath", "bicycle", "tent", "lamp with a shade", "chest", "wind behind a thing", "door of a ledge", "ledge", "light at the top", "wall of the shaft")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Balloons", "membrane": "Geese", "cytoplasm": ("Splinter", "streams"), "sky": "Well"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Macaw", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
