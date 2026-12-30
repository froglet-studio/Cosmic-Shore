"""A dinner for the mayor in a cave, in between the fish and the goose."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, seen, line

KEY = "tableclothtrick"
SEED = 6513
NAME = "He Has Only Ever Done It with a Saucer"
DESCRIPTION = "The core is the jelly. It is a very big dinner, it is for the mayor, and it took eleven women since Thursday to lay the table. And in between the fish and the goose there was going to be a conjuror. He did the one with the cards. He did the one with the rabbit. And then he got hold of the edge of the table cloth. He rolled up his sleeves. He has seen it done. He has done it at home, with a saucer, and it was nearly all right. And the drum has started. They have all picked up their glass. Nobody told them to. They only looked at each other, and they did it. The jelly has begun to shake. The mayor has put one hand on the goose. And the rabbit has got back in the hat, and it has pulled the lid down."
ORIGIN = {
    "maker": "a very large jelly on a table",
    "today": "a round table laid for a dinner in a cave, and a conjuror who has got hold of the cloth",
    "needs": "a very large jelly with ribs and a cherry on it, a round table laid all the way round with plates, candles, pies, fruit, a goose and a wedding cake, a checked table cloth that hangs over the edge and is pulled tight at the front, a conjuror in a tall hat and a cape who leans back with the edge of the cloth in his hands, a lady who helps him, a rabbit in a hat, guests all round who hold a glass up, a band with a drum on a balcony, lamps, the stone roof and floor of a cave",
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


TABLE = -300.0
EDGE = 800.0
FEET = -660.0
PULL = np.array([110.0, -430.0, 870.0])


def jelly(w):
    w.part = "cherry on the jelly"; [w.ring(UP * (520 + 24 * j), UP, (52, 66, 60, 38)[j], 24, 16, (12, 14, 12, 8)[j], GOLD) for j in range(4)]; w.rod([UP * 610, UP * 690 + X * 20, UP * 740 + X * 66], 11, 11, 38, JADE)
    w.part = "rib of the jelly"
    for i in range(16):
        a = math.tau * (i + 0.5) / 16
        for j in range(9): b = -0.18 + 0.145 * j; d = W.unit(out(a + 0.03 * math.sin(4 * b)) * math.cos(b) + UP * math.sin(b)); e = -out(a) * math.sin(b) + UP * math.cos(b); w.plate(d * 510, d, e, (46 * math.cos(b) + 8, 24, 68), GOLD if j == 8 else W.BLUE if i % 2 else GOLD)
    w.part = "jelly"; shell(w, lambda d: GOLD if d[1] > 0.93 else RUBY, 31, 484.0, 50)


def pulled(a, r):
    """How much the cloth is drawn to the conjuror at a place on the table."""
    d = abs((a + math.pi) % math.tau - math.pi); return math.exp(-(d / 0.42) ** 2) * max(0.0, (r - 520) / 280.0)


def cloth(w):
    w.part = "table cloth"
    for j in range(6):
        r = 505 + 57.0 * j; n = 60
        for i in range(n): a = math.tau * (i + 0.5) / n; w.plate(out(a) * r + UP * (TABLE + 10 * pulled(a, r) * math.sin(6 * a)), UP, np.cross(UP, out(a)), (53, 13, math.tau * r / n - 3), JADE if (i // 2 + j // 2) % 2 else W.BLUE)
    w.part = "edge of the cloth"
    for i in range(84):
        a = math.tau * (i + 0.5) / 84; g = pulled(a, EDGE)
        for j in range(4):
            if g > 0.4: continue
            o = out(a); r = EDGE + 14 + 12 * math.cos(math.tau * i / 6); w.plate(o * r + UP * (TABLE - 30 - 46.0 * j), W.unit(o + np.cross(UP, o) * 0.3 * math.sin(math.tau * i / 6)), UP, (54, 9, 43), GOLD if j == 3 else JADE if (i // 3 + j) % 2 else W.BLUE)
    w.part = "tight cloth"
    for i in range(-7, 8):
        a = 0.075 * i + 0.09; p = out(a) * EDGE + UP * (TABLE - 6); q = PULL + X * 7 * i - Z * 20
        for t in np.arange(0.07, 0.98, 0.145): c = p + (q - p) * t - UP * 26 * math.sin(math.pi * t); d = W.unit(q - p); w.plate(c, W.unit(np.cross(d, X)), d, (54 * (1 - t) + 8, 9, np.linalg.norm(q - p) * 0.145 - 2), JADE if i % 2 else W.BLUE)


def dishes(w):
    k = 0; y = TABLE + 9
    for i in range(54):
        a = math.tau * (i + 0.5) / 54; o = out(a); c = o * 748 + UP * y; w.part = "plate"; w.ring(c + UP * 4, UP, 20, 7, 15, 10, W.BLUE if i % 2 else GOLD); s = np.cross(UP, o); w.part = "knife and fork"; [w.plate(c + s * 31 * v + UP * 3, UP, o, (5, 5, 36), GOLD) for v in (-1, 1)]
    for i in range(30):
        a = math.tau * (i + 0.5) / 30; o = out(a); s = np.cross(UP, o); c = o * (645 + 34 * (i % 2)) + UP * y; m = i % 6
        if m == 0: w.part = "candles"; w.ring(c + UP * 6, UP, 17, 12, 13, 8, GOLD); w.rod([c + UP * 12, c + UP * 92], 9, 9, 40, GOLD); [w.plate(c + s * 32 * v + UP * (96 if v else 112), o, UP, (10, 10, 42), W.BLUE) for v in (-1, 0, 1)]; [w.plate(c + s * 32 * v + UP * (126 if v else 142), o, UP, (9, 9, 14), GOLD) for v in (-1, 0, 1)]; w.plate(c + UP * 74, UP, s, (9, 8, 74), GOLD)
        elif m == 1: w.part = "pie"; w.ring(c + UP * 14, UP, 36, 26, 11, 13, GOLD); [w.ring(c + UP * (30 + 6 * j), UP, 28 - 14 * j, 8, 17, 11 - 4 * j, GOLD) for j in range(2)]; [w.plate(c + UP * (52 + 22 * j) + s * 5 * j, o, UP, (12 + 5 * j, 6, 17), W.BLUE) for j in range(3)]
        elif m == 2: w.part = "tower of fruit"; [w.ring(c + UP * (16 + 29 * j) + out(2.4 * q + j) * (26 - 9 * j) * (j < 3), UP, 13, 22, 8, 7, (JADE, GOLD, RUBY)[(q + j) % 3]) for j in range(4) for q in range((4, 3, 2, 1)[j])]
        elif m == 3: w.part = "soup bowl"; [w.ring(c + UP * (12 + 22 * j), UP, 26 + 7 * j, 20, 9, 12, JADE) for j in range(2)]; [w.ring(c + UP * (52 + 15 * j), UP, 30 - 15 * j, 13, 14, 11 - 4 * j, JADE) for j in range(2)]; w.plate(c + UP * 82, o, UP, (12, 12, 14), GOLD)
        elif m == 4: w.part = "goose"; [w.ring(c + UP * 30 + s * (17 * j), s, (18, 29, 31, 22)[j + 2], 16, 14, 9, GOLD) for j in (-2, -1, 0, 1)]; [w.rod([c + UP * 34 - s * 26 + o * 24 * v, c + UP * 58 - s * 52 + o * 28 * v], 11, 11, 34, GOLD) for v in (-1, 1)]; [w.plate(c + UP * 64 - s * 56 + o * 28 * v, UP, s, (17, 9, 17), W.BLUE) for v in (-1, 1)]; w.ring(c + UP * 5, UP, 44, 7, 17, 12, JADE)
        else: w.part = "wedding cake"; [w.ring(c + UP * (16 + 31 * j), UP, 41 - 9 * j, 29, 10, 13 - 2 * j, W.BLUE if j % 2 else RUBY) for j in range(4)]; w.plate(c + UP * 136, o, UP, (9, 8, 24), GOLD); w.plate(c + UP * 136 + s * 14, o, UP, (11, 9, 22), W.BLUE)


def guests(w):
    for i in range(48):
        a = 0.62 + (math.tau - 1.24) * (i + 0.5) / 48; o = out(a); s = np.cross(UP, o); c = o * (905 + 14 * (i % 2)) + UP * (TABLE - 116); T, U = ((RUBY, GOLD), (JADE, RUBY), (GOLD, JADE), (W.BLUE, RUBY), (RUBY, JADE))[i % 5]; h = 196 + 10 * (i % 3); w.part = "arm with a glass"; w.rod([c + UP * h * 0.68 + s * h * 0.30, c + UP * h * 0.86 + s * h * 0.36 - o * 26], 17, 17, 34, T); w.part = "glass"; g = c + UP * h * 1.0 + s * h * 0.37 - o * 32; w.ring(g + UP * 12, UP, 10, 22, 5, 7, GOLD if T != GOLD else JADE); w.plate(g - UP * 9, o, UP, (5, 5, 18), GOLD if T != GOLD else JADE); person(w, c, -o, h, T, U, "a guest")
        w.part = "chair"; [w.plate(c + o * 46 + UP * (40 + 48 * j), o, s, (42, 9, 62 - 14 * (j == 3)), GOLD if i % 2 else JADE) for j in range(4)]; w.rod([c * np.array([1, 0, 1]) + UP * (FEET + 6) + o * 30, c + o * 30 - UP * 8], 11, 11, 60, GOLD if i % 2 else JADE)


def show(w):
    p = np.array([210.0, FEET + 12, 850.0]); f = W.unit(-X * 0.75 - Z * 0.55); u = W.unit(UP - f * 0.24); s = np.cross(u, f); h = 330.0; P = lambda x, y, d=0.0: p + (s * x + u * y + f * d) * h; n = "the conjuror"
    w.part = "leg of " + n; w.plate(P(0.11, 0.2, 0.05), f, u, (44, 44, 126), JADE); w.plate(P(-0.11, 0.2, 0.2), f, W.unit(u - f * 0.5), (44, 44, 132), JADE); [w.plate(P(x, 0.02, d), UP, f, (40, 20, 74), RUBY) for x, d in ((0.11, 0.08), (-0.11, 0.42))]
    w.part = "coat of " + n; w.plate(P(0, 0.55), f, u, (124, 80, 126), JADE); w.part = "cape"; [w.plate(P(0.21 * i, 0.44, -0.2 - 0.03 * abs(i)), W.unit(-f + s * 0.4 * i), u, (62, 11, 214), RUBY) for i in (-1, 0, 1)]
    w.part = "arm of " + n; [w.rod([P(0.24 * v, 0.68), PULL + s * 26 * v + UP * 16], 32, 32, 52, JADE) for v in (-1, 1)]; [w.plate(PULL + s * 24 * v + UP * 4, f, UP, (30, 34, 30), W.BLUE) for v in (-1, 1)]; w.part = "head of " + n; w.plate(P(0, 0.87), f, u, (80, 74, 84), GOLD); w.part = "face of " + n; [w.plate(P(0.06 * v, 0.9, 0.125), f, u, (12, 9, 15), JADE) for v in (-1, 1)]; [w.plate(P(0.05 * v, 0.81, 0.125), f, W.unit(s * v + u * 0.7), (9, 9, 32), JADE) for v in (-1, 1)]
    w.part = "tall hat"; w.plate(P(0, 1.03), u, s, (118, 13, 118), RUBY); [w.ring(P(0, 1.09 + 0.1 * j), u, 38, 31, 11, 11, GOLD if j == 0 else RUBY) for j in range(3)]
    q = np.array([-330.0, FEET + 12, 780.0]); person(w, q, W.unit(Z * 0.6 + X), 290, RUBY, GOLD, "the lady who helps", True); c = np.array([-150.0, FEET + 10, 850.0]); w.part = "small table"; w.rod([c, c + UP * 96], 14, 14, 48, GOLD); w.ring(c + UP * 104, UP, 40, 12, 32, 12, GOLD); w.part = "rabbit in a hat"; [w.ring(c + UP * (124 + 27 * j), UP, 36 + 3 * j, 26, 9, 11, JADE) for j in range(3)]; w.ring(c + UP * 210, UP, 54, 9, 20, 13, JADE); [w.plate(c + UP * 238 + X * 15 * v, Z, W.unit(UP + X * 0.2 * v), (14, 10, 46), W.BLUE) for v in (-1, 1)]; [w.plate(c + UP * 207 + Z * 40 + X * 13 * v, Z, UP, (9, 8, 9), GOLD) for v in (-1, 1)]


def band(w):
    y = 330.0; w.part = "balcony"
    for i in range(38):
        a = 1.1 + 4.08 * (i + 0.5) / 38; o = out(a); w.plate(o * 985 + UP * (y - 10), UP, np.cross(UP, o), (150, 18, 104), RUBY if i % 2 else W.BLUE); w.plate(o * 908 + UP * (y + 20), o, UP, (30, 13, 62), GOLD); w.plate(o * 908 + UP * (y + 58), o, np.cross(UP, o), (13, 15, 100), GOLD)
    for i in range(17):
        a = 1.22 + 3.84 * i / 16; o = out(a); s = np.cross(UP, o); c = o * 985 + UP * y; T, U = ((JADE, GOLD), (GOLD, RUBY), (RUBY, JADE))[i % 3]; person(w, c, -o, 140, T, U, "somebody in the band", i % 4 == 0); g = c - o * 44 + UP * 62
        if i % 4 == 0: w.part = "drum"; [w.ring(g - UP * (4 + 26 * j), UP, 36, 24, 10, 12, RUBY if j else GOLD) for j in range(2)]; w.plate(g + UP * 10, UP, s, (56, 6, 56), W.BLUE)
        elif i % 4 == 2: w.part = "horn"; [w.ring(g - o * 14 * j, o, 8 + 1.1 * j * j, 13, 7, 9, GOLD if T != GOLD else JADE) for j in range(5)]
        else: w.part = "fiddle"; w.plate(g + UP * 26 + s * 14, W.unit(UP - o * 0.5), W.unit(s - o * 0.6), (24, 10, 40), GOLD if T != GOLD else JADE); w.rod([g + UP * 40 - s * 24, g + UP * 40 + s * 34 - o * 20], 4, 5, 32, W.BLUE)


def cave(w):
    w.part = "floor"
    for j in range(9):
        r = 60 + 104.0 * j; n = max(6, int(math.tau * r / 104))
        for i in range(n): a = math.tau * (i + 0.5 * (j % 2)) / n; w.plate(out(a) * r + UP * (FEET - 4), UP, np.cross(UP, out(a)), (98, 15, math.tau * r / n - 6), RUBY if (i + j) % 4 == 0 else W.BLUE)
    for m in range(16):
        v = 0.08 + 0.13 * m; r = 1146 * math.sin(v); n = max(5, int(math.tau * r / 150)); w.part = "roof of the cave"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v); h = 12 + 13 * ((5 * i + 3 * m) % 4)
            if d[2] > 0.66: continue
            w.plate(d * (1154 - h / 2), d, np.cross(UP, d), (142, h, math.tau * r / n - 8), RUBY if m % 5 == 3 and i % 3 else JADE if (i + 2 * m) % 9 == 0 else W.BLUE)
    for i in range(12): a = math.tau * (i + 0.5) / 12; c = out(a) * 660 + UP * (600 + 40 * (i % 2)); w.part = "lamp"; w.ring(c, UP, 36, 14, 11, 11, GOLD); [w.plate(c + out(math.tau * q / 5) * 36 + UP * 22, X, UP, (9, 9, 26), GOLD) for q in range(5)]; w.part = "chain of a lamp"; w.rod([c + UP * 20, out(a) * 660 + UP * 890], 7, 7, 52, W.BLUE)


def build(w):
    jelly(w)
    show(w)
    guests(w)
    dishes(w)
    cloth(w)
    band(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cherry on the jelly", "rib of the jelly", "jelly", "face of the conjuror", "head of the conjuror", "tall hat", "arm of the conjuror", "coat of the conjuror", "leg of the conjuror", "cape", "rabbit in a hat", "small table", "hat of the lady who helps", "head of the lady who helps", "arm of the lady who helps", "coat of the lady who helps", "leg of the lady who helps", "tight cloth", "glass", "arm with a glass", "hat of a guest", "head of a guest", "arm of a guest", "coat of a guest", "leg of a guest", "wedding cake", "goose", "candles", "pie", "tower of fruit", "soup bowl", "plate", "knife and fork", "table cloth", "edge of the cloth", "chair", "drum", "horn", "fiddle", "hat of somebody in the band", "head of somebody in the band", "arm of somebody in the band", "coat of somebody in the band", "leg of somebody in the band", "balcony", "lamp", "chain of a lamp", "floor", "roof of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Feast", "membrane": "PaperChains", "cytoplasm": ("Spoon", "rings"), "sky": "Lanterns"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Penguin", "element": "Charge", "count": 3},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
