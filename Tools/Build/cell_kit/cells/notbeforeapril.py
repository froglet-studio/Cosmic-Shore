"""A hotel cut into the side of a hill, in the second week of November."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "notbeforeapril"
SEED = 5658
NAME = "Do Not Knock Before April"
DESCRIPTION = "The core is the night porter. He is a badger, and it is a long night. It starts on Thursday and it goes on until the snowdrops. There are four hundred rooms, and there is one pair of boots outside each door, and he does the boots in December. In January he winds the clocks. Everybody wants a call, and nobody wants the same one. The hedgehog is late, and he is sorry, and he has walked, and he would like something not too near the lift. The bear in number nine has come down in her night things, to ask if it is spring. She came down yesterday. He says, not yet, madam. He gives her a hot bottle and he takes her back up, and he has never, in all of these years, let anybody see him yawn."
ORIGIN = {
    "maker": "the night porter's head",
    "today": "which has never been seen to yawn",
    "needs": "a badger with a striped face, round ears and a porter's hat with a chin strap, a hedgehog with a suitcase, a scarf and a candle, a bear in a night cap with a hot water bottle, rows of doors with numbers and boots outside them, a rack of keys, alarm clocks on shelves, a brass bell, lanterns, roots coming through the roof and a long carpet",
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


def porter(w):
    w.part = "eye of the porter"; [disc(w, 0.32 * e, 0.12, ((68, 27, W.BLUE), (40, 26, GOLD), (15, 25, RUBY)), 518) for e in (-1, 1)]; w.part = "eyelid of the porter"; [w.plate(F(0.32 * e + 0.058 * i, 0.285 - 0.008 * i * i) * 548, F(0.32 * e, 0.23), W.unit(X - UP * 0.14 * i), (22, 24, 25), JADE) for i in range(-3, 4) for e in (-1, 1)]
    w.part = "nose of the porter"; d = F(0, -0.27); [w.ring(d * (505 + 27 * m), d, (142, 124, 98, 66)[m], 30, 32, (30, 27, 22, 16)[m], W.BLUE) for m in range(4)]; [[w.plate(d * (608 - 5 * abs(i)) + X * 31 * i + UP * (22 - 29 * j), d, UP, (28, 28, 26), RUBY) for i in range(-(1 + (j == 0)), 2 + (j == 0))] for j in range(2)]
    w.part = "mouth of the porter"; [w.plate(F(0.055 * q, -0.66 + 0.0032 * q * q) * 532, F(0.055 * q, -0.55), W.unit(X + UP * 0.10 * q), (15, 17, 26), RUBY) for q in range(-5, 6)]; w.part = "whisker of the porter"; [w.rod([F(0.30 * e, -0.26 + 0.05 * i) * 545, F(0.50 * e, -0.27 + 0.10 * i) * 560, F(0.70 * e, -0.31 + 0.15 * i) * 580], 7, 7, 44, W.BLUE, normal=Z) for e in (-1, 1) for i in (-1, 0, 1)]
    w.part = "ear of the porter"; [[w.ring(np.array([e * 430.0, 372.0, 40.0 + 14 * m]), W.unit(np.array([e * 0.3, 0.1, 1.0])), 78 - 32 * m, 26, 32, 18 - 7 * m, W.BLUE if m == 0 else RUBY) for m in range(2)] for e in (-1, 1)]
    w.part = "hat of the porter"; [w.ring(UP * (448 + 48 * m), UP, (270, 276, 276, 276)[m], 46, 24, 32, RUBY if m else GOLD) for m in range(4)]; [w.ring(UP * 618, UP, 240 - 74 * m, 18, 70, 26 - 8 * m, RUBY if m % 2 == 0 else GOLD) for m in range(3)]; [w.ring(np.array([0.0, 548.0, 292.0]), Z, 34 - 17 * m, 16, 16, 11 - 4 * m, GOLD) for m in range(2)]; w.part = "chin strap"; [w.plate(W.unit(np.array([math.sin(a) * 0.93, math.cos(a), 0.26])) * 530, W.unit(np.array([math.sin(a), math.cos(a), 0.2])), W.unit(np.array([math.cos(a), -math.sin(a), 0])), (24, 13, 52), GOLD) for a in np.linspace(0.62, 2 * math.pi - 0.62, 48) if abs(a - math.pi) > 0.05]
    w.part = "porter"; shell(w, lambda d: None if d[1] > 0.86 else (W.BLUE if abs(d[0]) < 0.13 or abs(d[0]) > 0.56 else RUBY) if d[2] > 0 and d[1] > -0.30 else W.BLUE if d[2] > 0 else JADE, 26, 482.0, 52)


def guests(w):
    h = np.array([358.0, -215.0, 655.0]); f = W.unit(np.array([-0.36, 0.26, 0.90])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the hedgehog"; [w.ring(h + f * 70 + s * 33 * e + u * 20, f, 21, 15, 17, 11, W.BLUE) for e in (-1, 1)]; [w.plate(h + f * 79 + s * 32 * e + u * 22, f, u, (14, 12, 16), RUBY) for e in (-1, 1)]; w.part = "nose of the hedgehog"; [w.ring(h + f * (66 + 24 * m) - u * (22 - 4 * m), f, 36 - 9 * m, 23, 18, 13 - 3 * m, GOLD) for m in range(3)]; w.plate(h + f * 144 - u * 10, f, s, (22, 18, 24), RUBY)
    w.part = "spike of the hedgehog"
    for q, d in enumerate(W.fibonacci(120)):
        v = d if np.dot(d, f) < 0.38 else None
        if v is None or v[1] < -0.45: continue
        g = W.unit(v + f * -0.3 + UP * 0.2); w.plate(h + v * 84 + g * 34, W.unit(np.cross(g, s + UP * 0.3)), g, (12, 12, 62 + 12 * (q % 2)), W.BLUE if q % 3 else RUBY)
    w.part = "hedgehog"; orb(w, h, 64, 32, GOLD, 15); w.part = "scarf of the hedgehog"; [w.ring(h - UP * (84 + 25 * m), UP, 62 + 7 * m, 24, 24, 15, JADE if m else RUBY) for m in range(2)]; [w.plate(h - UP * (142 + 34 * m) + g0 * 92 + s * 30, g0, UP, (36, 14, 32), RUBY if m % 2 else JADE) for m in range(4)]; w.part = "hedgehog"; [w.ring(h - UP * (134 + 31 * m) - g0 * 6 * m, UP, (74, 82, 86, 84, 76, 64)[m], 28, 18, (16, 18, 19, 18, 17, 14)[m], GOLD if m % 2 else W.BLUE) for m in range(6)]
    k = 1.3; g = arm(w, h, s, -1, f, k, (112, -104, 26), (112, -58, 92), GOLD); w.part = "candle"; w.ring(g + UP * 14, UP, 30, 9, 28, 11, W.BLUE); w.rod([g + UP * 20, g + UP * 84], 19, 19, 30, W.BLUE, normal=Z); [w.plate(g + UP * (104 + 17 * m), f, UP, (17 - 6 * m, 15 - 5 * m, 21), GOLD if m == 0 else RUBY) for m in range(2)]; g = arm(w, h, s, 1, f, k, (108, -130, 20), (92, -186, 82), GOLD); w.part = "suitcase"; c = g - UP * 78; [w.plate(c + s * 40 * i, f, UP, (37, 52, 84), RUBY) for i in (-1, 0, 1)]; [w.plate(c + s * 40 * i + f * 32, f, UP, (10, 9, 84), GOLD) for i in (-1, 1)]; w.ring(c + UP * 54, f, 18, 11, 10, 8, GOLD)
    h = np.array([-358.0, -205.0, 655.0]); f = W.unit(np.array([0.36, 0.20, 0.91])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the bear"; [w.ring(h + f * 80 + s * 32 * e + u * 20, f, 18, 14, 16, 10, W.BLUE) for e in (-1, 1)]; [w.plate(h + f * 88 + s * 32 * e + u * 15, f, s, (13, 12, 21), RUBY) for e in (-1, 1)]; [w.plate(h + f * 88 + s * 32 * e + u * 34, W.unit(f + u * 0.4), s, (18, 14, 44), GOLD) for e in (-1, 1)]
    w.part = "snout of the bear"; [w.ring(h + f * (76 + 21 * m) - u * 24, f, (42, 36, 24)[m], 20, 24, (15, 13, 9)[m], W.BLUE) for m in range(3)]; w.plate(h + f * 138 - u * 12, f, s, (22, 18, 34), RUBY); w.part = "ear of the bear"; [w.ring(h + s * 66 * e + u * 58, W.unit(f + s * 0.2 * e), 26, 18, 19, 11, GOLD) for e in (-1, 1)]; w.part = "night cap"; P = [h + u * 66 - f * 4, h + u * 108 - s * 6, h + u * 146 - s * 34, h + u * 158 - s * 80, h + u * 132 - s * 122]; w.ring(P[0], u, 62, 26, 24, 17, W.BLUE); [w.ring(P[i] + (P[i + 1] - P[i]) * 0.5, W.unit(P[i + 1] - P[i]), 54 - 12 * i, 41, 18, 14 - 3 * i, JADE if i % 2 else RUBY) for i in range(4)]; orb(w, P[4] - UP * 26 - s * 14, 17, 9, W.BLUE, 10); w.part = "bear"; orb(w, h, 70, 34, GOLD, 15)
    coat(w, h, 1.42, 7, JADE, (46, 66, 76, 82, 88, 94, 98), W.BLUE); arm(w, h, s, 1, f, 1.42, (112, -126, 24), (44, -146, 116), JADE); arm(w, h, s, -1, f, 1.42, (112, -126, 24), (44, -146, 116), JADE); w.part = "hot water bottle"; c = h - UP * 236 + g0 * 164; [w.plate(c + s * 30 * i + UP * 33 * j, g0, UP, (28, 30, 31), RUBY) for i in (-1, 0, 1) for j in (-1, 0, 1, 2)]; w.ring(c + UP * 100, UP, 17, 25, 12, 8, W.BLUE)


def hotel(w):
    for q, p, n in back(900.0, 11, 0.88, 2.12):
        s = np.cross(UP, n)
        for r in range(4):
            y = -545 + 245 * r + 18
            R = 1.0 if r < 3 else 0.93
            o = p * R + UP * y
            if np.linalg.norm(o + UP * 210) > 1030: continue
            t = (RUBY, JADE, GOLD)[(q + r) % 3]; w.part = "number on the door"; write_(w, str(1 + (q * 4 + r * 7) % 9), o + UP * 148 + n * 18, n, UP, 6.5, 8, W.BLUE); w.part = "door of the hotel"; [w.plate(o + s * 28 * i + UP * (56 + 84 * j), n, UP, (26, 14, 80), t) for i in (-1, 0, 1) for j in (0, 1)]; w.part = "door frame"; [w.plate(o + s * 54 * e + UP * (50 + 84 * j), n, UP, (15, 26, 80), W.BLUE) for e in (-1, 1) for j in (0, 1)]; [w.plate(o + s * 38 * math.cos(a) * 1.3 + UP * (188 + 24 * math.sin(a)), n, W.unit(-s * math.sin(a) * 1.3 + UP * 0.6 * math.cos(a)), (15, 26, 34), W.BLUE) for a in np.linspace(0.15, math.pi - 0.15, 4)]
            w.part = "boot outside the door"; [([w.ring(o + s * 16 * e + n * 52 + UP * (14 + 17 * m), UP, 12, 16, 8, 6, RUBY if t != RUBY else JADE) for m in (0, 1)], w.plate(o + s * 16 * e + n * 72 + UP * 8, UP, n, (19, 13, 28), RUBY if t != RUBY else JADE)) for e in (-1, 1)]; w.part = "landing"; [w.plate(o + s * 62 * i + n * 46 - UP * 10, UP, s, (92, 13, 59), GOLD if t != GOLD else W.BLUE) for i in (-1, 0, 1)] if r else None
    c = np.array([-720.0, -90.0, 300.0]); n = W.unit(np.array([0.5, 0.05, 0.86])); s = W.unit(np.cross(UP, n)); w.part = "key on the rack"; [(w.ring(c + s * 46 * i + UP * (62 - 72 * j) + n * 20, n, 11, 11, 7, 7, GOLD), w.plate(c + s * 46 * i + UP * (34 - 72 * j) + n * 20, n, UP, (7, 7, 30), GOLD), w.plate(c + s * (46 * i + 8) + UP * (24 - 72 * j) + n * 20, n, s, (7, 7, 11), GOLD)) for i in (-2, -1, 0, 1, 2) for j in range(3)]; w.part = "rack of keys"; [w.plate(c + s * 46 * i + UP * (45 - 72 * j), n, UP, (43, 12, 69), RUBY if (i + j) % 2 else W.BLUE) for i in (-2, -1, 0, 1, 2) for j in range(3)]
    c = np.array([740.0, -60.0, 280.0]); n = W.unit(np.array([-0.5, 0.05, 0.86])); s = W.unit(np.cross(UP, n)); w.part = "shelf of clocks"; [w.plate(c + s * 80 * i + UP * (-90 + 118 * j), UP, s, (66, 13, 76), GOLD) for i in (-1, 0, 1) for j in range(3)]; w.part = "alarm clock"
    for i in (-1, 0, 1):
        for j in range(3): o = c + s * 78 * i + UP * (-46 + 118 * j); t = (JADE, RUBY, W.BLUE)[(i + j) % 3]; w.ring(o, n, 32, 20, 12, 12, t); w.ring(o - n * 3, n, 15, 11, 16, 8, W.BLUE if t != W.BLUE else GOLD); [w.ring(o + UP * 42 + s * 18 * e, W.unit(UP + s * 0.4 * e), 11, 10, 12, 6, GOLD) for e in (-1, 1)]; w.plate(o + n * 13 + UP * 9, n, UP, (6, 7, 19), RUBY)
    c = np.array([0.0, -540.0, 745.0]); w.part = "desk of the porter"; [w.plate(c + X * 60 * i + Z * 62 * j - UP * 12, UP, X, (58, 16, 56), RUBY if (i + j) % 2 else GOLD) for i in (-2, -1, 0, 1, 2) for j in (-1, 0, 1)]; w.part = "brass bell"; [w.ring(c + UP * (10 + 17 * m), UP, (64, 58, 42, 14)[m], 16, (19, 17, 24, 13)[m], (17, 16, 12, 6)[m], GOLD) for m in range(4)]; w.part = "book for the guests"; [w.plate(c + np.array([-118.0 + 33 * e, 6.0, 8.0]), W.unit(UP + X * -0.15 * e), Z, (62, 10, 82), W.BLUE) for e in (-1, 1)]
    r = np.random.default_rng(2); w.part = "root through the roof"
    for q in range(15): a = math.pi * (0.95 + 1.1 * q / 14); o = np.array([700 * math.cos(a), 660.0, 700 * math.sin(a)]); L = 3 + q % 3; w.rod([o + np.array([26 * math.sin(m * 1.3 + q), -58.0 * m, 26 * math.cos(m * 1.1 + q)]) for m in range(L + 1)], 24, 24, 50, JADE if q % 2 else GOLD, normal=Z)
    w.part = "lantern"
    for x, y, z in ((-500, 430, 420), (510, 430, 420), (-650, 330, 60), (650, 330, 60)): o = np.array([float(x), float(y), float(z)]); w.rod([o + UP * 50, o + UP * 170], 7, 7, 40, W.BLUE, normal=Z); [w.ring(o + UP * y_, UP, r_, 13, 17, 9, RUBY) for y_, r_ in ((34, 22), (-34, 26))]; w.ring(o, UP, 17, 48, 11, 7, GOLD)
    w.part = "long carpet"; ground(w, lambda m, q: RUBY if m % 4 == 0 else W.BLUE if (q + m) % 2 else JADE)


def build(w):
    porter(w)
    guests(w)
    hotel(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the porter", "eyelid of the porter", "nose of the porter", "mouth of the porter", "whisker of the porter", "ear of the porter", "hat of the porter", "chin strap", "porter", "eye of the hedgehog", "nose of the hedgehog", "candle", "suitcase", "scarf of the hedgehog", "spike of the hedgehog", "hedgehog", "eye of the bear", "snout of the bear", "ear of the bear", "night cap", "hot water bottle", "bear", "number on the door", "door of the hotel", "door frame", "boot outside the door", "landing", "key on the rack", "rack of keys", "alarm clock", "shelf of clocks", "brass bell", "book for the guests", "desk of the porter", "root through the roof", "lantern", "long carpet")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Clocks", "membrane": "Keys", "cytoplasm": ("Candle", "clumps"), "sky": "Whichwayisit"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Hedgehog", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
