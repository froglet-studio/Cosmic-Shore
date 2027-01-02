"""A cave with half of a kitchen in it, on a Tuesday, three hundred years after the Monday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "gonetogetapart"
SEED = 6262
NAME = "He Has Just Gone to Get a Part"
DESCRIPTION = "The core is the hob. It is not connected. They are trolls, they are called the Grimshaws, and they had always wanted a nice kitchen. So they had a man in. He was very good, he did forty cupboards by dinner time. And he had a look at the back of the hob, and he scratched his ear, and he said that he had just got to go and get a part. He said that he would be ten minutes. He left his bag, and he left his cup of tea on the side. That was in 1725. She has not liked to move it. They have all sorts of doors that do not shut, and there is a wire that nobody is to touch, and one drawer that is only the front of a drawer. They have been cooking on a candle. It is mostly eggs. And they had just got used to it, she had said so that morning, and there was a knock. It was him. He had got a beard down to his belt, and he had got the part. It was about as big as a pea. She did not know what to say, so she put the kettle on, and it took till Thursday. And he got down on his knees and he looked in at the back, and he was a very long time. And he came out backwards. He said that it was the right part, only it was for the left hand one. And he had a look round, and he saw his cup, and he picked it up and he finished it. He said that he would be ten minutes."
ORIGIN = {
    "maker": "a hob that has never been connected",
    "today": "a troll's cave that is having a new kitchen put in, and the man has gone to get a part",
    "needs": "a very large round hob with four rings on it and a row of knobs, cupboards all the way round a cave in four rows with their doors on and off and open, a shelf with pans on it, wires and lamps that hang from a roof of rock, a lady troll from behind with a tail and large ears and a pan with an egg in it, a tool bag with a saw and a hammer in it, a step ladder, a cup of tea",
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
    for i, d in enumerate(W.fibonacci(400)):
        if d[1] > low and math.hypot(d[0], d[2]) > 0.36 and not (d[2] > 0 and abs(d[0]) < 0.32): stone(w, d * 1085, -UP, 2 + (i * 7) % 4, 32 + 6 * (i % 3), 48, teams[i % 2], "stone that hangs")


def hob(w):
    for i, (x, y, S) in enumerate(((0.36, 0.40, 1.0), (-0.36, 0.40, 0.8), (0.36, -0.24, 0.8), (-0.36, -0.24, 1.0))):
        w.part = "ring of the hob"
        for r, t in ((0.285 * S, GOLD), (0.185 * S, RUBY), (0.085 * S, GOLD)): m = max(5, round(2 * math.pi * r * 500 / 46)); [on(w, x + r * math.cos(h), y + r * math.sin(h), h + math.pi / 2, (36, 16, 2 * math.pi * r * 500 / m * 0.93), t, 497) for h in np.arange(m) * 2 * math.pi / m]
    w.part = "knob of the hob"; [on(w, x + 0.055 * math.cos(h), -0.69 + 0.055 * math.sin(h), h + math.pi / 2, (24, 16, 30), RUBY if j else GOLD, 497) for j, x in enumerate((-0.36, -0.12, 0.12, 0.36)) for h in np.arange(5) * 2 * math.pi / 5]; w.part = "top of the hob"; shell(w, lambda d: JADE, 27, 474.0, 56)


def door(w, c, n, u, S, H, t, how):
    g = np.cross(u, n); w.part = "inside of a cupboard"; [w.plate(c + g * S * 0.25 * v - n * 4, n, u, (S * 0.47, 12, H * 0.90), W.BLUE) for v in (-1, 1)]
    if how == 1: w.part = "shelf in a cupboard"; w.plate(c + n * 26, u, g, (44, 11, S * 0.86), GOLD); w.part = "pot in a cupboard"; [w.plate(c + n * 26 + g * S * 0.25 * v + u * 28, n, u, (S * 0.28, 26, 36), RUBY if v > 0 else JADE) for v in (-1, 1)]; return
    a = 0.0 if how == 0 else 1.0; dg = W.unit(g * math.cos(a) + n * math.sin(a)); dn = W.unit(n * math.cos(a) - g * math.sin(a)); lean = 0.22 if how == 3 else 0.0; du = W.unit(u * math.cos(lean) + dg * math.sin(lean)); dg = W.unit(dg * math.cos(lean) - u * math.sin(lean)); p = c - g * S * 0.46 + n * 20 + dg * S * 0.46 - u * (12 if lean else 0)
    w.part = "door of a cupboard"; [w.plate(p + dg * S * 0.38 * v, dn, du, (S * 0.15, 16, H * 0.88), t) for v in (-1, 1)]; [w.plate(p + du * H * 0.37 * v, dn, dg, (H * 0.13, 16, S * 0.58), t) for v in (-1, 1)]; [w.plate(p + dg * S * 0.14 * v, dn, du, (S * 0.26, 9, H * 0.58), W.BLUE if t != GOLD else JADE) for v in (-1, 1)]; w.part = "handle of a cupboard"; w.plate(p + dg * S * 0.38 + dn * 17, dn, du, (11, 13, 34), RUBY if t != RUBY else GOLD)


def wall(w):
    M, R = 25, 1012.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 112))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + (16 * math.sin(4 * a + 6 * th) + 9 * math.sin(9 * a - 3 * th) if th > 0.5 else 4)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "rock of the troll's cave"; w.plate(d * r, W.unit(d + np.cross(UP, o) * 0.07 * math.sin(3 * i + k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), W.BLUE if (2 * i + 5 * k) % 13 else RUBY)
    T = (GOLD, RUBY, JADE)
    for q, (th, H) in enumerate(((-0.43, 168), (-0.13, 150), (0.10, 150), (0.34, 160))):
        cr = math.cos(th); r = 950; n = int(2 * math.pi * r * cr / 138)
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (q % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th)
            if d[2] > 0.54: continue
            door(w, d * r, -d, W.unit(UP - d * d[1]), 128, H, GOLD if q % 2 else RUBY if q == 2 else JADE, (0, 0, 2, 0, 1, 0, 3, 0, 0, 1, 0)[(i * 3 + q) % 11])
    w.part = "top of the kitchen"; r = 868; n = 58
    for i in range(n):
        a = 2 * math.pi * i / n; o = np.array([math.sin(a), 0, math.cos(a)]); y = -262
        if o[2] < 0.50 and i % 13 != 5: w.plate(o * r + UP * y, UP, np.cross(UP, o), (112, 22, 2 * math.pi * r / n * 0.94), W.BLUE if i % 2 else RUBY)
        if o[2] < 0.48 and i % 5 == 0: w.part = "pan"; c = o * (r - 14) + UP * (y + 30); [w.ring(c + UP * 24 * j, UP, 34, 23, 18, 9, GOLD if i % 2 else JADE) for j in range(2)]; w.plate(c + np.cross(UP, o) * 72 + UP * 26, UP, np.cross(UP, o), (14, 12, 62), RUBY); w.part = "top of the kitchen"
    for i, d in enumerate([d for d in W.fibonacci(130) if d[1] > 0.74 and d[2] < 0.42]):
        p = d * 975; L = 3 + (i * 5) % 4; q = [p - UP * 38 * j + X * 10 * math.sin(1.7 * j + i) for j in range(L + 1)]; w.part = "wire"; w.rod(q, 9, 9, 38, RUBY if i % 2 else GOLD); w.part = "lamp"; i % 2 == 0 and [w.ring(q[-1] - UP * (16 + 22 * j), UP, (15, 25)[j], 21, 14, (6, 8)[j], GOLD if j else W.BLUE) for j in range(2)]


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "foot of Mrs. Grimshaw"; [w.plate(c + s * 36 * v + UP * 13 + f * 6, UP, f, (52, 26, 78), JADE) for v in (-1, 1)]; w.part = "skirt of Mrs. Grimshaw"; [w.ring(c + UP * (46 + 36 * j), UP, (80, 76, 68)[j], 35, 28, (15, 15, 13)[j], GOLD if j % 2 else RUBY) for j in range(3)]; w.part = "back of Mrs. Grimshaw"; [w.ring(c + UP * (154 + 36 * j), UP, (70, 74, 60)[j], 35, 30, (14, 14, 12)[j], W.BLUE) for j in range(3)]; w.part = "bow of the apron"; [w.plate(c - f * 104 + s * 26 * v + UP * 150, f, W.unit(s + UP * 0.5 * v), (30, 13, 46), GOLD) for v in (-1, 1)]; w.part = "tail of Mrs. Grimshaw"; w.rod([c - f * 88 + UP * 66, c - f * 124 + UP * 40 + s * 40, c - f * 116 + UP * 66 + s * 92], 17, 17, 36, JADE); w.ring(c - f * 114 + UP * 84 + s * 106, UP, 19, 32, 18, 6, RUBY)
    w.part = "head of Mrs. Grimshaw"; [w.ring(c + UP * (258 + 30 * j), UP, (44, 46, 34)[j], 29, 29, (10, 10, 8)[j], JADE) for j in range(3)]; w.part = "ear of Mrs. Grimshaw"; [w.plate(c + s * (72 + 32 * j) * v + UP * (288 + 14 * j), f, W.unit(s * v + UP * 0.45), (46 - 20 * j, 15, 32), JADE if j == 0 else RUBY) for v in (-1, 1) for j in range(2)]; w.part = "arm of Mrs. Grimshaw"; w.rod([c + s * 74 + UP * 220, c + s * 124 + UP * 200 + f * 12, c + s * 150 + UP * 226 + f * 28], 24, 24, 38, JADE); w.rod([c - s * 74 + UP * 220, c - s * 118 + UP * 178, c - s * 90 + UP * 140], 24, 24, 38, JADE); w.part = "pan with an egg in it"; g = c + s * 152 + UP * 252 + f * 72; w.ring(g, UP, 44, 18, 14, 11, RUBY); w.plate(g, UP, f, (62, 9, 62), W.BLUE); w.ring(g + UP * 12, UP, 11, 13, 13, 5, GOLD)
    p = np.array([385.0, GROUND + 24, 650.0]); w.part = "tool bag"; q = p + X * 4; [w.plate(q + Z * 50 * v + X * 50 * (i - 1) + UP * (30 + 48 * j), Z, UP, (47, 18, 46), RUBY) for v in (-1, 1) for i in range(3) for j in range(2)]; [w.plate(q + X * 84 * v + UP * (30 + 48 * j), X, UP, (78, 18, 46), RUBY) for v in (-1, 1) for j in range(2)]; w.rod([q - X * 60 + UP * 104, q - X * 46 + UP * 158, q + X * 46 + UP * 158, q + X * 60 + UP * 104], 14, 14, 44, GOLD); w.part = "saw"; [w.plate(q + X * (10 + 28 * j) + UP * (124 + 40 * j) - Z * 16, Z, W.unit(X * 0.6 + UP), (62 - 11 * j, 10, 44), W.BLUE) for j in range(3)]; w.part = "hammer"; w.rod([q - X * 34 + UP * 96, q - X * 58 + UP * 190], 13, 13, 46, JADE); w.plate(q - X * 60 + UP * 204, UP, X, (28, 26, 74), GOLD)
    w.part = "step ladder"; b = p + X * 150 - Z * 40; [w.rod([b + X * 44 * v + UP * 4, b + X * 28 * v + UP * 330 - Z * 40], 16, 16, 50, GOLD) for v in (-1, 1)]; [w.plate(b + UP * (56 + 62 * j) - Z * (6 + 8 * j), UP, X, (30, 13, 66 - 6 * j), JADE) for j in range(5)]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "cup of tea"; [w.ring(q + UP * (12 + 24 * j), UP, 32, 23, 14, 9, W.BLUE if j != 1 else JADE) for j in range(3)]; w.plate(q + UP * 52, UP, X, (42, 8, 42), GOLD); [w.plate(q - X * (48 + 12 * (j == 1)) + UP * (16 + 20 * j), Z, UP if j == 1 else X, (12, 14, 22), W.BLUE) for j in range(3)]
    w.part = "floor of the kitchen"; ground(w, lambda m, q: JADE if (m * 3 + q) % 11 == 0 else RUBY if (m + 2 * q) % 9 == 0 else W.BLUE)


def build(w):
    hob(w)
    front(w)
    wall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ring of the hob", "knob of the hob", "top of the hob", "pan with an egg in it", "ear of Mrs. Grimshaw", "head of Mrs. Grimshaw", "arm of Mrs. Grimshaw", "bow of the apron", "back of Mrs. Grimshaw", "skirt of Mrs. Grimshaw", "tail of Mrs. Grimshaw", "foot of Mrs. Grimshaw", "cup of tea", "hammer", "saw", "tool bag", "step ladder", "handle of a cupboard", "door of a cupboard", "pot in a cupboard", "shelf in a cupboard", "inside of a cupboard", "pan", "top of the kitchen", "lamp", "wire", "rock of the troll's cave", "floor of the kitchen")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Crockery", "membrane": "Cutlery", "cytoplasm": ("Bolt", "layers"), "sky": "Nearlycalm"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
