"""A town for moles that hangs from the roof of a cave, in the evening."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "molehigh"
SEED = 6470
NAME = "No View in Any Direction"
DESCRIPTION = "The core is the flat at the bottom, and it is the best one that there is. They build them downwards. You start with the grass, and that is the ground floor, and nobody wants to be on the ground floor, you can hear feet, and it gets light. And then you go down. Every floor that you go down is a bit darker, and it is a bit dearer. And right at the bottom there is the round one. It has got a balcony that goes all the way round, and there is no view in any direction. And it came free on a Thursday. Everybody put their name in the bucket. And Mr Grubb had his sleeve rolled up, and he felt about, and it was Miss Delve. She is ninety four. She has had the one by the door mat since she was a girl. She has had boots go over her bed. So they all came down with her, with the lamp, and the cat, and they stood there on the balcony, and it was beautiful. You could not see a thing. And then somebody coughed. There was a crack in the floor of the cave. It was only a small one. And it went right the way through, and there was a star in it. Mr Grubb did not know where to look. He said that it had never been there before. He said that they would have somebody round with a cork. And she had gone up to the rail, and she had taken off her glasses. She was a long time. She said, is it always on. And he said that he was afraid that it was. And she said, leave it, then. She said that it would be somebody to say good night to."
ORIGIN = {
    "maker": "a round flat with a balcony at the bottom of a tower",
    "today": "a town for moles where all of the houses hang down from the roof",
    "needs": "a round flat with shutters and a balcony at the bottom of a tower, fourteen more towers that hang from the roof with rows of windows, moles in dark glasses on the balconies, rope bridges between the towers, a lift in a bucket, the roots of the grass, a floor with a crack in it and one star",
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


def mole(w, p, f, h, T, name, up=False):
    """A mole stands on p, looks along f, and has got dark glasses on."""
    f = W.unit(f); s = np.cross(UP, f); P = lambda x, y, d=0.0: p + (s * x + UP * y + f * d) * h; w.part = "glasses of " + name; [w.plate(P(0.14 * v, 0.83, 0.23), f, s, (0.17 * h, 0.07 * h, 0.21 * h), JADE if T != JADE else GOLD) for v in (-1, 1)]; w.part = "nose of " + name; w.plate(P(0, 0.68, 0.33), W.unit(f), UP, (0.16 * h, 0.24 * h, 0.15 * h), RUBY if T != RUBY else GOLD); w.part = "hand of " + name; [w.plate(P(0.36 * v, 0.74 if up else 0.42, 0.18), W.unit(f + s * 0.3 * v), UP, (0.24 * h, 0.09 * h, 0.24 * h), RUBY if T != RUBY else GOLD) for v in (-1, 1)]
    w.part = "head of " + name; w.plate(P(0, 0.79), f, UP, (0.42 * h, 0.36 * h, 0.32 * h), W.BLUE); w.part = "coat of " + name; w.plate(P(0, 0.35), f, UP, (0.52 * h, 0.4 * h, 0.5 * h), T); w.part = "foot of " + name; [w.plate(P(0.16 * v, 0.045, 0.1), UP, f, (0.2 * h, 0.08 * h, 0.32 * h), RUBY if T != RUBY else GOLD) for v in (-1, 1)]


def flat(w):
    w.part = "shutter of the flat"
    for k in range(10):
        a = math.tau * (k + 0.5) / 10
        for v in (-1, 1): b = a + 0.095 * v; d = W.unit(np.array([math.sin(b), 0.34, math.cos(b)])); u = W.unit(UP - d * d[1]); [w.plate(d * 513 + u * 47 * (j - 1), d, u, (84, 22, 42), RUBY) for j in range(3)]
    w.part = "frame of a shutter"
    for k in range(10): a = math.tau * (k + 0.5) / 10; d = W.unit(np.array([math.sin(a), 0.34, math.cos(a)])); u = W.unit(UP - d * d[1]); s = np.cross(u, d); [w.plate(d * 516 + u * 82 * v, d, s, (19, 26, 214), GOLD) for v in (-1, 1)]; [w.plate(d * 516 + s * 108 * v, d, u, (19, 26, 140), GOLD) for v in (-1, 1)]
    w.part = "flat at the bottom"; shell(w, lambda d: None if -0.24 < d[1] < -0.12 else GOLD if abs(d[1] - 0.66) < 0.03 or abs(d[1] + 0.6) < 0.03 else JADE, 35, 482.0, 54)
    w.part = "balcony"; [w.ring(UP * -92, UP, r, 16, 74, n, T) for r, n, T in ((532, 48, W.BLUE), (612, 54, GOLD))]; w.part = "rail of the balcony"; w.ring(UP * 4, UP, 634, 12, 13, 76, GOLD); [w.plate(np.array([634 * math.sin(a), -40, 634 * math.cos(a)]), np.array([math.sin(a), 0, math.cos(a)]), UP, (10, 10, 76), GOLD) for a in np.arange(38) * math.tau / 38]
    for k in range(15): a = -1.35 + 2.7 * k / 14 + (0.09 if k > 7 else 0); mole(w, np.array([580 * math.sin(a), -83, 580 * math.cos(a)]), np.array([math.sin(a), 0, math.cos(a)]), (108, 92, 100)[k % 3] if k != 7 else 122, (RUBY, GOLD, JADE)[k % 3] if k != 7 else RUBY, "Miss Delve" if k == 7 else "a mole on the balcony", k % 4 == 2)


def tower(w, x, z, wide, foot, T, U, k):
    """It hangs from the grass, and the roof of it is at the bottom."""
    top = math.sqrt(1096.0 ** 2 - (math.hypot(x, z) + 0.6 * wide) ** 2) - 8; n = max(2, int((top - foot) / 84)); tall = (top - foot) / n; e = 0.5 * wide
    for j in range(n):
        y = foot + tall * (j + 0.5); c = np.array([x, y, z]); w.part = "window of a tower"
        for o, s in ((Z, X), (-Z, X), (X, Z), (-X, Z)): [w.plate(c + o * (e + 7) + s * wide * q + UP * 4, o, UP, (wide * 0.2, 10, 38), GOLD if (3 * j + 5 * i + k) % 7 == 0 else U) for i, q in enumerate((-0.29, 0.0, 0.29))]
        w.part = "wall of a tower"; [w.plate(c + o * (e - 7), o, UP, (wide - (28 if o[0] else 0), 14, tall - 14), T) for o in (Z, -Z, X, -X)]; w.part = "floor of a tower"; w.plate(np.array([x, y - tall / 2, z]), UP, X, (wide + 26, 11, wide + 26), GOLD if T != GOLD else JADE)
    w.part = "point of a tower"; [w.plate(np.array([x, foot - 22 - 26 * j, z]), UP, X, (wide * (0.86 - 0.24 * j), 23, wide * (0.86 - 0.24 * j)), U) for j in range(3 if foot - 100 > -480 else 2)]


PLACES = [(330, 640, 118, 330), (-330, 640, 118, 390), (640, 560, 128, 40), (-650, 540, 128, -120), (800, 200, 132, 220), (-800, 180, 132, 70), (850, -190, 124, -210), (-850, -210, 124, 250), (640, -540, 132, 60), (-640, -560, 132, -60), (330, -780, 124, -250), (-330, -790, 124, 180), (0, -620, 128, 300), (30, -900, 112, -40)]


def town(w):
    w.part = "window of a tower"; n = 6
    for j in range(n): y = 560 + 84 * j; r = 150 + 12 * (j == 0); [w.plate(np.array([(r + 6) * math.sin(a), y, (r + 6) * math.cos(a)]), np.array([math.sin(a), 0, math.cos(a)]), UP, (30, 10, 42), RUBY) for a in (np.arange(12) + 0.5) * math.tau / 12]
    w.part = "tower over the flat"; [w.ring(UP * (560 + 84 * j), UP, 142, 68, 18, 16, JADE) for j in range(n)]; [w.ring(UP * (518 + 84 * j), UP, 158, 12, 34, 18, GOLD) for j in range(n)]
    for k, (x, z, wide, foot) in enumerate(PLACES): tower(w, x, z, wide, foot, *((RUBY, W.BLUE), (JADE, RUBY), (GOLD, JADE), (W.BLUE, RUBY))[k % 4], k)
    for (i, j, y) in ((2, 4, 330), (3, 5, 250), (4, 6, 300), (5, 7, 330), (6, 8, 130), (7, 9, 320), (8, 10, 140), (9, 11, 250), (3, 5, 440), (6, 8, 380), (0, 2, 470), (1, 3, 470)):
        a, b = [np.array([PLACES[q][0], y, PLACES[q][1]], float) for q in (i, j)]; d = W.unit(b - a); a, b = a + d * 98, b - d * 98; far = np.linalg.norm(b - a); n = int(far / 24); sag = lambda t: a + (b - a) * t - UP * 34 * math.sin(math.pi * t); s = np.cross(UP, d); w.part = "plank of a rope bridge"; [w.plate(sag((q + 0.5) / n), UP, s, (18, 8, 44), GOLD) for q in range(n)]; w.part = "rope of a bridge"; [w.rod([sag(t) + s * 23 * v + UP * 34 for t in np.linspace(0, 1, 7)], 6, 6, 40, W.BLUE) for v in (-1, 1)]
        mole(w, sag(0.5) + UP * 7, d, 58, (JADE, RUBY, GOLD)[i % 3], "a mole on a bridge", True)
    w.part = "root of the grass"; dice = np.random.default_rng(4)
    for i in range(150):
        a, r = dice.random() * math.tau, 980 * math.sqrt(dice.random()); c = np.array([r * math.cos(a), math.sqrt(1106.0 ** 2 - r * r) - 12, r * math.sin(a)]); far = 60 + 120 * dice.random()
        if math.hypot(c[0], c[2]) < 230 or any(abs(c[0] - x) < 0.5 * wide + 34 and abs(c[2] - z) < 0.5 * wide + 34 for x, z, wide, _ in PLACES): continue
        b = 6.28 * dice.random(); w.rod([c, c - UP * far * 0.5 + X * 14 * math.sin(b), c - UP * far + X * 26 * math.sin(b + 1) + Z * 20 * math.cos(b)], 9, 9, 34, JADE)
    w.part = "underneath of the grass"
    for m in range(8):
        v = 0.07 + 0.128 * m; r = 1130 * math.sin(v); n = max(5, int(math.tau * r / 140)); [w.plate(d * 1130, d, np.cross(UP, d), (136, 16, math.tau * r / n - 8), GOLD if (2 * i + m) % 9 == 0 else W.BLUE) for i, a in enumerate((np.arange(n) + 0.5 * (m % 2)) * math.tau / n) for d in [np.array([math.sin(v) * math.cos(a), math.cos(v), math.sin(v) * math.sin(a)])]]


def below(w):
    p = np.array([265.0, 0.0, 700.0]); w.part = "rope of the lift"; w.rod([p + UP * 780, p - UP * 210], 9, 9, 58, W.BLUE); w.part = "lift in a bucket"; [w.ring(p - UP * (252 + 24 * j), UP, 46 - 4 * j, 22, 11, 12, GOLD if j % 2 else RUBY) for j in range(3)]; w.plate(p - UP * 318, UP, X, (58, 10, 58), GOLD); mole(w, p - UP * 306 + Z * 2, Z, 96, JADE, "Mr Grubb", True)
    c = np.array([0.0, -760.0, 640.0]); d = W.unit(c); u = W.unit(np.cross(d, X)); w.part = "star in the crack"; [w.plate(c + (X * math.cos(b) + u * math.sin(b)) * 58, d, X * math.cos(b) + u * math.sin(b), (24, 16, 78), GOLD) for b in np.arange(8) * math.tau / 8]; w.plate(c, d, X, (34, 16, 34), GOLD)
    w.part = "floor of the cave"
    for m in range(8):
        v = 0.1 + 0.135 * m; r = 1112 * math.sin(v); n = max(5, int(math.tau * r / 128))
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; q = np.array([math.sin(v) * math.sin(a), -math.cos(v), math.sin(v) * math.cos(a)])
            if abs(q[0] - 0.07 * math.sin(9 * q[2])) < 0.085 and 0.3 < q[2] < 0.76: continue
            w.plate(q * 1112, q, np.cross(UP, q), (138, 16 + 18 * ((5 * i + m) % 3), math.tau * r / n - 8), JADE if (2 * i + m) % 10 == 0 else RUBY if (2 * i + m) % 10 == 5 else W.BLUE)


def build(w):
    flat(w)
    below(w)
    town(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shutter of the flat", "frame of a shutter", "flat at the bottom", "glasses of Miss Delve", "nose of Miss Delve", "hand of Miss Delve", "head of Miss Delve", "coat of Miss Delve", "foot of Miss Delve", "glasses of a mole on the balcony", "nose of a mole on the balcony", "hand of a mole on the balcony", "head of a mole on the balcony", "coat of a mole on the balcony", "foot of a mole on the balcony", "glasses of Mr Grubb", "nose of Mr Grubb", "hand of Mr Grubb", "head of Mr Grubb", "coat of Mr Grubb", "foot of Mr Grubb", "glasses of a mole on a bridge", "nose of a mole on a bridge", "hand of a mole on a bridge", "head of a mole on a bridge", "coat of a mole on a bridge", "foot of a mole on a bridge", "balcony", "rail of the balcony", "star in the crack", "lift in a bucket", "rope of the lift", "tower over the flat", "window of a tower", "wall of a tower", "floor of a tower", "point of a tower", "plank of a rope bridge", "rope of a bridge", "root of the grass", "underneath of the grass", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bronchi", "membrane": "Roots", "cytoplasm": ("Splinter", "streams"), "sky": "Coal"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Hedgehog", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Cicada", "element": "Space", "count": 4},
]
HIVES = []
