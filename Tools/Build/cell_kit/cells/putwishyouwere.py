"""A very small hut on a beach in a cave, on the first Saturday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "putwishyouwere"
SEED = 6600
NAME = "He Put That He Wished They Were Here"
DESCRIPTION = "The core is the egg. He had only got the one egg in. He had come down here for a bit of quiet. It has got a bed that folds, and a hook. And it was so nice that he bought some cards, and he did not know what to put, so he put what you put. He put it on forty-one of them. They have all come. They said, well, you did say. Grandma has brought her own chair. The Hendersons have brought the Pughs. There is a coach at the top that is still letting them off, and they are all very pleased with him, and they would like to know where they are sleeping. There are nine in the hut and eleven on it. He has gone for a little walk along the front to think, and he has met some more. He has still got the pan in his hand. He says, how does everybody like it done."
ORIGIN = {
    "maker": "a very large fried egg in a pan",
    "today": "a very small hut on a beach in a cave, with forty-one people and all of their bags",
    "needs": "a very large egg in a frying pan with a handle, a very small hut on legs with people out of the window and on the roof, a long line of people with cases and a bird in a cage and a tall clock and a rolled up bed who come down and round the cave, a coach, deck chairs, a row of buckets, sand, waves, a rock pool with a crab, gulls, striped screens, the wall of a cave",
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
SAND = -720.0


def egg(w):
    w.part = "shine on the yolk"; [on(w, 0.06 + 0.15 * math.cos(b), 0.08 + 0.15 * math.sin(b), b + math.pi / 2, (20, 19, 30), W.BLUE, 526) for b in (0.6, 0.95, 1.3, 1.65)]
    w.part = "yolk of the egg"; [on(w, 0.06 + m * math.cos(b), 0.05 + m * math.sin(b), b + math.pi / 2, (36, 24, math.tau * m * 508 / n - 3), GOLD, 516) for m, n in ((0.04, 4), (0.115, 9), (0.19, 15), (0.265, 21)) for b in np.arange(n) * math.tau / n]
    w.part = "edge of the pan"; [w.ring(Z * z, Z, r, 30, 34, 50, T) for z, r, T in ((190.0, 498.0, RUBY), (226.0, 512.0, GOLD), (262.0, 520.0, RUBY))]
    w.part = "handle of the pan"; d = W.unit(np.array([-0.86, 0.40, 0.10])); u = W.unit(np.cross(Z, d)); [w.plate(d * (590 + 52 * k) + Z * 190 + u * 26 * v, Z, d, (50, 34, 49), RUBY if k % 4 else GOLD) for k in range(8) for v in (-1, 1)]
    w.part = "very large egg"; shell(w, lambda d: (W.BLUE if math.hypot(d[0] - 0.02, d[1]) < 0.60 + 0.075 * math.sin(5 * math.atan2(d[1], d[0]) + 0.8) + 0.04 * math.sin(3 * math.atan2(d[1], d[0])) else JADE) if d[2] > 0.2 else (RUBY if int((d[2] + 1) * 8) % 2 else JADE), 37, 484.0, 46)


def way(t):
    """The way down to the beach from the coach, at 0, to the hut, at 1."""
    a = 0.95 - 7.05 * t; return out(a) * (740 + 110 * min(1.0, 3 * t) - 90 * t) + UP * (590 - 1310 * t ** 0.85)


def line_of_people(w):
    w.part = "step of the way down"; n = 230
    for i in range(n - 14): p, q = way(i / n), way((i + 1) / n); o = W.unit(p * np.array([1, 0, 1])); [w.plate(p + o * 30 * k - UP * 9, UP, W.unit(q - p), (56, 13, np.linalg.norm(q - p) - 3), (GOLD, W.BLUE)[i % 2] if k > 0 else (W.BLUE, JADE)[i % 2]) for k in (-1, 1)]
    for i in range(41):
        t = 0.035 + 0.90 * i / 41; p = way(t); f = W.unit((way(t + 0.01) - p) * np.array([1, 0, 1])); o = W.unit(p * np.array([1, 0, 1])); T = (RUBY, JADE, GOLD)[i % 3]; person(w, p + o * 16 * (-1) ** i, f, 128 + 16 * (i % 4), T, (GOLD, RUBY, JADE)[i % 3], "the people who came", False); w.part = "thing that they have brought"; g = p - o * 40 * (-1) ** i + f * 8; k = i % 7
        if k in (0, 3): w.plate(g + UP * 24, o, f, (44, 24, 58), GOLD if T != GOLD else RUBY); w.plate(g + UP * 50, o, f, (8, 8, 22), W.BLUE)
        elif k == 1: [w.ring(g + UP * (62 + 22 * m), UP, (24, 25, 14)[m], 7, 8, 10, GOLD) for m in range(3)]; w.plate(g + UP * 84, o, f, (15, 12, 20), JADE)
        elif k == 2: [w.plate(g + UP * (28 + 54 * m), f, UP, (46, 36, 51), RUBY if m != 2 else W.BLUE) for m in range(3)]; w.ring(g + UP * 136 + f * 22, f, 13, 8, 8, 9, GOLD)
        elif k == 4: [w.ring(g + UP * (30 + 38 * m), UP, 27, 36, 14, 10, JADE if m % 2 else W.BLUE) for m in range(3)]
        elif k == 5: w.plate(g + UP * 34, UP, f, (52, 11, 50), RUBY); w.plate(g + UP * 64 - f * 24, f, UP, (52, 10, 56), RUBY); [w.plate(g + UP * 14 + f * 19 * v, f, UP, (44, 9, 30), GOLD) for v in (-1, 1)]
        else: w.ring(g + UP * 30, o, 34, 13, 12, 13, GOLD)


def coach(w):
    p = way(0.0); f = W.unit((way(0.01) - p) * np.array([1, 0, 1])); o = W.unit(p * np.array([1, 0, 1])); c = p - f * 190 + UP * 14; w.part = "coach"; [w.plate(c + f * 54 * k + o * 58 * v + UP * y, o, f, (h, 18, 51), T) for k in range(-3, 4) for v in (-1, 1) for y, h, T in ((34, 56, RUBY), (128, 26, RUBY))]; [w.plate(c + f * 54 * k + UP * 150, UP, f, (128, 15, 51), GOLD if k % 2 else RUBY) for k in range(-3, 4)]; w.part = "wheel of the coach"; [w.ring(c + f * 118 * k + o * 72 * v + UP * 4, o, 27, 16, 15, 11, JADE) for k in (-1, 1) for v in (-1, 1)]; w.part = "face in the coach"; [w.ring(c + f * 54 * k - o * 50 + UP * 88, UP, 14, 34, 10, 7, GOLD if k % 2 else W.BLUE) for k in range(-3, 4)]


def hut(w):
    c = np.array([150.0, SAND + 84, 560.0]); f = W.unit(np.array([-0.1, 0, 1.0])); s = np.cross(UP, f); w.part = "leg of the hut"; [w.plate(c + s * 78 * v + f * 40 * e - UP * 42, f, UP, (17, 17, 80), JADE) for v in (-1, 1) for e in (-1, 1)]; w.part = "wall of the hut"; [w.plate(c + s * 33 * k + UP * (32 + 62 * j) + f * 52, f, UP, (30, 14, 59), RUBY if k % 2 else W.BLUE) for k in range(-3, 4) for j in range(3) if not (j == 1 and abs(k) < 2)]; [w.plate(c + s * 112 * v + UP * (32 + 62 * j) + f * 34 * e, s, UP, (62, 13, 59), RUBY if e > 0 else W.BLUE) for v in (-1, 1) for j in range(3) for e in (-0.8, 1)]; w.part = "roof of the hut"; [w.plate(c + s * (32 + 50 * k) * v + UP * (258 - 40 * k), W.unit(UP + s * 0.8 * v), f, (60, 13, 150), GOLD) for v in (-1, 1) for k in range(3)]
    w.part = "face at the window of the hut"; [w.ring(c + s * 27 * k + UP * (74 + 34 * j) + f * 56, UP, 11, 26, 10, 7, (JADE, GOLD, RUBY)[(k + j) % 3]) for k in (-1, 0, 1) for j in range(2)]
    [person(w, c + s * (34 * k) + UP * (296 - 27 * abs(k)) + f * 30 * (-1) ** k, f, 96, (JADE, RUBY, W.BLUE)[k % 3], (RUBY, GOLD, JADE)[k % 3], "the people on the roof", k % 2 == 0) for k in range(-3, 4)]
    q = np.array([-150.0, SAND, 600.0]); person(w, q, W.unit(np.array([0.3, 0, 1.0])), 300, JADE, RUBY, "him", False); w.part = "small pan"; g = q + np.array([-104.0, 176, 40]); w.ring(g, UP, 40, 13, 13, 14, RUBY); w.ring(g, UP, 13, 9, 26, 7, RUBY); [w.plate(g + X * (56 + 24 * k), UP, X, (13, 11, 23), RUBY) for k in range(2)]


def beach(w):
    w.part = "sand"
    for j in range(11):
        r = 60 + 72.0 * j; n = max(6, int(math.tau * r / 98))
        for i in range(n): b = math.tau * (i + 0.5 * (j % 2)) / n; p = out(b) * r + UP * (SAND - 14 + 5 * math.sin(3 * b + j)); np.linalg.norm(p) < 1088 and w.plate(p, UP, out(b), (math.tau * r / n - 4, 15, 68), GOLD if (i * 2 + j) % 5 else W.BLUE)
    w.part = "deck chair"
    for i in range(18): a = 0.62 + 5.05 * i / 17; c = out(a) * (560 + 70 * (i % 2)) + UP * SAND; f = W.unit(out(a) + Z * 0.7); s = np.cross(UP, f); T = (RUBY, JADE)[i % 2]; [w.plate(c + UP * (34 + 30 * k) - f * (6 + 21 * k), W.unit(f + UP * 0.7), W.unit(UP - f * 0.7), (56, 10, 33), T if k % 2 else W.BLUE) for k in range(4)]; [w.plate(c + s * 34 * v + UP * 34 + f * 6, s, W.unit(UP * 0.6 + f), (11, 10, 92), GOLD if T != GOLD else RUBY) for v in (-1, 1)]
    w.part = "striped screen"
    for a in (1.15, 2.0, 2.9, -2.4, -1.5): [w.plate(out(a + 0.052 * k) * 755 + UP * (SAND + 52 + 6 * math.sin(2 * k)), W.unit(-out(a + 0.052 * k) + np.cross(UP, out(a)) * 0.4 * (-1) ** k), UP, (39, 9, 104), (RUBY, W.BLUE, JADE)[k % 3]) for k in range(-4, 5)]
    w.part = "bucket"
    for i in range(14): a = -0.5 + 0.075 * i; c = out(a) * 510 + UP * SAND; w.ring(c + UP * 18, UP, 17, 32, 9, 9, (RUBY, JADE)[i % 2]); w.ring(c + UP * 40, UP, 21, 9, 8, 10, GOLD if i % 2 else W.BLUE)
    w.part = "wave"
    for j in range(5):
        for i in range(52): a = math.tau * i / 52; r = 842 + 30.0 * j; y = SAND + 10 + 50 * j + 15 * math.sin(3 * a + 1.3 * j); p = out(a) * r + UP * y; np.linalg.norm(p) < 1092 and w.plate(p, W.unit(UP - out(a) * 1.2), np.cross(UP, out(a)), (32, 13, math.tau * r / 52 - 6), JADE if (i + j) % 4 else W.BLUE)
    w.part = "gull"
    for i in range(44): a = 2.4 * i; e = 0.15 + 0.85 * ((i * 0.618) % 1); d = out(a) * math.cos(e) + UP * math.sin(e); c = d * (640 + 160 * ((i * 0.377) % 1)); g = np.cross(UP, out(a)); w.ring(c, out(a + 1.2), 10, 32, 10, 6, W.BLUE); [w.plate(c + g * (24 + 24 * k) * v + UP * (11 + 5 * k), W.unit(UP - g * 0.5 * v * (1 - k)), g * v + UP * 0.5 * (1 - k), (18 - 5 * k, 7, 26), RUBY if k else W.BLUE) for v in (-1, 1) for k in (0, 1)]


def cave(w):
    for m in range(18):
        v = 0.12 + 0.135 * m; r = 1150 * math.sin(v); n = max(5, int(math.tau * r / 146)); w.part = "wall of the cave"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v)
            if (d[2] > 0.62 and m > 3) or d[1] < -0.72: continue
            h = 12 + 13 * ((5 * i + 3 * m) % 4); w.plate(d * (1158 - h / 2), d, np.cross(UP, d), (142, h, math.tau * r / n - 8), PATCH if (i + 2 * m) % 12 == 0 else ROCK)


def build(w):
    egg(w)
    hut(w)
    coach(w)
    line_of_people(w)
    beach(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shine on the yolk", "yolk of the egg", "edge of the pan", "handle of the pan", "very large egg", "small pan", "face at the window of the hut", "hat of him", "head of him", "arm of him", "coat of him", "leg of him", "hat of the people on the roof", "head of the people on the roof", "arm of the people on the roof", "coat of the people on the roof", "leg of the people on the roof", "hat of the people who came", "head of the people who came", "arm of the people who came", "coat of the people who came", "leg of the people who came", "thing that they have brought", "face in the coach", "wheel of the coach", "coach", "roof of the hut", "leg of the hut", "wall of the hut", "bucket", "deck chair", "striped screen", "gull", "step of the way down", "wave", "sand", "wall of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Village", "membrane": "Bunting", "cytoplasm": ("Scallop", "streams"), "sky": "Shallows"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Pelican", "element": "Mass", "count": 3},
    {"species": "Egret", "element": "Time", "count": 4},
    {"species": "Goose", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
