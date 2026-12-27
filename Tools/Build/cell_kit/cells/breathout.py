"""A long pit under a hill, with an army in it, one minute after the last visitor has gone."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "breathout"
SEED = 6032
NAME = "They All Breathe Out at Five"
DESCRIPTION = "The core is the captain. He has been holding his breath since ten o'clock. There are four hundred of them, and they are stone, and they stand in rows, and people come from all over the world and lean on the rail and say, look at the detail on that. They are very good at it. They have done it for two thousand years, and nobody has ever been caught. There was a very bad minute in 1987, with a wasp. And at five o'clock the door shuts, and you hear the key, and you hear the lady with the umbrellas say goodnight. And nobody moves. They count to sixty. And then the captain lets go, and they all let go, all at once, and it goes right down the hill, and people in the car park say that there is a wind getting up. And they sit down. They get their feet out. There is a man in the ninth row who has had an itch since a quarter past eleven, and three of them see to him. Somebody has put the kettle on. The horses have got a very good story about a school from Leicester."
ORIGIN = {
    "maker": "the captain",
    "today": "who is letting go of his breath",
    "needs": "a great round stone head with round cheeks and a moustache and a knot of hair on top and a small round mouth, breath that goes out in rings, rows of stone soldiers on steps all round, some who stand up straight and some who sit with a cup, spears that lean, stone horses, a soldier seen from behind who stretches with both arms up, a large kettle on a fire, a pair of stone boots, a cup",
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


def captain(w):
    def on(x, y, a, size, t, n=508): d = np.array([x, y, math.sqrt(1 - x * x - y * y)]); v = np.array([math.cos(a), math.sin(a), 0.0]); w.plate(d * n, d, W.unit(v - d * (v @ d)), size, t)
    w.part = "eye of the captain"; [on(v * 0.30 + x, 0.20 + 0.9 * x * x, 1.4 * x, (24, 28, 36), RUBY) for v in (-1, 1) for x in (-0.12, -0.06, 0.0, 0.06, 0.12)]; w.part = "eyebrow of the captain"; [on(v * (0.14 + 0.075 * i), 0.40 + 0.045 * i - 0.012 * i * i, 0.35 * v, (32, 34, 40), RUBY, 512) for v in (-1, 1) for i in range(5)]
    w.part = "nose of the captain"; [on(0, 0.22 - 0.075 * j, 0, (56 + 24 * j, 50 + 12 * j, 36), GOLD, 516) for j in range(4)]
    w.part = "cheek of the captain"
    for v in (-1, 1): d = W.unit(np.array([0.50 * v, -0.22, 0.84])); [w.ring(d * (510 + 26 * j), d, 92 - 34 * j, 28, 50, 16 - 4 * j, GOLD) for j in range(2)]; w.ring(d * 552, d, 12, 26, 22, 6, GOLD)
    w.part = "moustache of the captain"; [on(v * (0.09 + 0.08 * i), -0.14 - 0.018 * i * i, -0.10 * i * v - 0.1 * v, (36 - 5 * i, 44, 42), RUBY, 528) for v in (-1, 1) for i in range(5)]; f = W.unit(np.array([0, -0.33, 0.94])); w.part = "mouth of the captain"; w.ring(f * 520, f, 36, 40, 26, 11, RUBY)
    w.part = "breath of the captain"; [w.ring(f * (585 + 52 * j) - UP * 6 * j, f, 34 + 20 * j, 16, 13, 10 + 4 * j, W.BLUE) for j in range(3)]
    w.part = "hair of the captain"; [w.ring(UP * (486 + 34 * j) - Z * 20 * j, W.unit(UP - 0.2 * Z), 190 - 44 * j, 34, 52, 22 - 4 * j, RUBY) for j in range(2)]; w.part = "knot of hair"; [w.ring(UP * (560 + 46 * j) + X * 36 - Z * 30, UP, (44, 66, 40)[j], 44, 40, (10, 12, 9)[j], RUBY if j != 1 else GOLD) for j in range(3)]
    w.part = "stone of the captain"; shell(w, lambda d: W.BLUE, 27, 474.0, 56)


def soldier(w, c, o, i, sit):
    s = np.cross(UP, o); t = (W.BLUE, JADE, W.BLUE)[i % 3]; h = 0 if not sit else -24; w.part = "stone soldier"
    if sit: [w.rod([c + UP * 26 + s * 16 * v, c + UP * 26 - o * 66 + s * 22 * v], 22, 22, 36, t) for v in (-1, 1)]; w.part = "foot of a stone soldier"; [w.plate(c - o * 78 + s * 24 * v + UP * 34, o, UP, (22, 16, 38), GOLD) for v in (-1, 1)]; w.part = "stone soldier"; [w.ring(c + UP * (26 + 38 * j), UP, 29 - 3 * j, 35, 20, 8, t) for j in range(2)]; y = 102
    else: [w.ring(c + UP * (20 + 40 * j), UP, (30, 24, 29, 25)[j], 37, 19, 8, t) for j in range(4)]; y = 180
    w.part = "head of a stone soldier"; w.ring(c + UP * (y + 2), UP, 17, 34, 16, 7, GOLD); w.part = "knot of a stone soldier"; w.ring(c + UP * (y + 30) + s * 6, UP, 8, 20, 14, 6, RUBY)
    if sit and i % 2: w.part = "small cup"; w.ring(c - o * 46 + UP * 74 + s * 26, UP, 9, 20, 10, 7, RUBY)


def army(w):
    g = 2 * math.pi - 1.60
    for k in range(4):
        r = 640 + 104 * k; y = GROUND + 28 + 74 * k; m = 13 + 3 * k; n = 34 + 6 * k; w.part = "step of the pit"; k and [w.plate(np.array([math.sin(0.80 + g * (i + 0.5) / n), 0, math.cos(0.80 + g * (i + 0.5) / n)]) * r + UP * (y - 34), UP, np.array([math.cos(0.80 + g * (i + 0.5) / n), 0, -math.sin(0.80 + g * (i + 0.5) / n)]), (94, 30, g * r / n * 0.92), RUBY if (i + k) % 6 == 0 else W.BLUE) for i in range(n)]
        for i in range(m):
            a = 0.87 + (g - 0.14) * (i + 0.5 * (k % 2)) / (m - 0.5); o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); c = o * r + UP * y; q = i * 7 + k * 5
            if q % 11 == 4: w.part = "stone horse"; [w.ring(c + UP * 88 + s * 38 * (j - 1), s, 28, 36, 24, 9, JADE) for j in range(3)]; [w.rod([c + UP * 58 + s * 40 * v + o * 16 * z, c + UP * 4 + s * 40 * v + o * 16 * z], 15, 15, 32, JADE) for v in (-1, 1) for z in (-1, 1)]; w.rod([c + UP * 112 + s * 56, c + UP * 172 + s * 82], 32, 26, 34, JADE); w.part = "head of a stone horse"; w.plate(c + UP * 184 + s * 104, UP, W.unit(s - 0.4 * UP), (24, 28, 62), GOLD); continue
            soldier(w, c, o, q, q % 5 in (1, 3))
            if q % 5 == 0: w.part = "spear"; w.rod([c + s * 46, c + s * 62 + UP * 250], 9, 9, 50, GOLD); w.plate(c + s * 64 + UP * 276, o, UP, (18, 9, 40), RUBY)
    T = ((W.BLUE, JADE, W.BLUE), (W.BLUE, W.BLUE, JADE), (JADE, W.BLUE, W.BLUE))
    w.part = "beam of the roof"
    for i in range(18):
        a = 2 * math.pi * (i + 0.5) / 18; o = np.array([math.sin(a), 0, math.cos(a)]); [w.plate(o * R_ + UP * y, W.unit(np.cross(np.cross(UP, o), o * dx + UP * dy)), W.unit(o * dx + UP * dy), (44, 40, 118), JADE if i % 3 == 0 else W.BLUE) for R_, y, dx, dy in ((250, 920, 1, -0.3), (370, 876, 1, -0.45), (482, 818, 1, -0.6), (584, 748, 1, -0.8), (672, 664, 1, -1.1), (742, 566, 1, -1.6), (790, 458, 1, -2.6))]
    w.part = "ring of the roof"
    for r, y in ((190, 940), (535, 830), (764, 560)): n = round(2 * math.pi * r / 84); [w.plate(np.array([math.sin(h) * r, y + 44, math.cos(h) * r]), UP, np.array([math.cos(h), 0, -math.sin(h)]), (34, 26, 2 * math.pi * r / n * 0.9), GOLD) for h in 2 * math.pi * np.arange(n) / n]


def front(w):
    c = np.array([-345.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); walker(w, c, f, 1.5, JADE, W.BLUE, None, (150, 150), "soldier who stretches"); w.part = "knot of hair on the soldier"; w.ring(c + UP * 330, UP, 46, 24, 20, 13, RUBY); [w.ring(c + UP * (356 + 28 * j) + X * 10, UP, 20 + 8 * (j == 0), 26, 20, 8, RUBY) for j in range(2)]
    k = np.array([385.0, GROUND + 24, 655.0]); w.part = "large kettle"; [w.ring(k + UP * (112 + 44 * j), UP, (74, 82, 62, 30)[j], 42, 32, (15, 16, 13, 9)[j], RUBY) for j in range(4)]; w.ring(k + UP * 272, UP, 8, 24, 14, 6, GOLD); w.part = "spout of the kettle"; w.rod([k - X * 96 + UP * 140, k - X * 158 + UP * 216], 32, 32, 40, RUBY); w.part = "handle of the kettle"; [w.plate(k + np.array([math.cos(p) * 92, 246 + math.sin(p) * 84, 0]), np.array([math.cos(p), math.sin(p), 0]), np.array([-math.sin(p), math.cos(p), 0]), (24, 16, 36), GOLD) for p in np.linspace(0.05, math.pi - 0.05, 8)]
    w.part = "fire under the kettle"; [w.plate(k + UP * (30 + 20 * (i % 2)) + 62 * np.array([math.cos(a), 0, math.sin(a)]), np.array([math.cos(a), 0, math.sin(a)]), W.unit(UP + 0.3 * np.array([-math.sin(a), 0, math.cos(a)])), (34, 16, 56), GOLD) for i, a in enumerate(2 * math.pi * np.arange(10) / 10)]
    b = np.array([75.0, GROUND + 24, 735.0]); w.part = "stone boot"; [([w.ring(b + X * (54 * v - 20) + UP * (44 + 32 * j), UP, 16, 31, 14, 8, W.BLUE) for j in range(2)], w.plate(b + X * (54 * v - 20) - Z * 16 + UP * 14, UP, Z, (36, 26, 76), W.BLUE)) for v in (-0.5, 0.5)]; w.part = "cup of tea"; [w.ring(b + X * 82 + UP * (10 + 22 * j), UP, 18 + 4 * j, 20, 11, 9, GOLD if j else RUBY) for j in range(2)]; w.part = "floor of the pit"; ground(w, lambda m, q: JADE if (m * 2 + q) % 5 == 0 else W.BLUE)


def build(w):
    captain(w)
    front(w)
    army(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the captain", "eyebrow of the captain", "mouth of the captain", "moustache of the captain", "nose of the captain", "cheek of the captain", "breath of the captain", "knot of hair", "hair of the captain", "stone of the captain", "knot of hair on the soldier", "head of a soldier who stretches", "soldier who stretches", "leg of a soldier who stretches", "arm of a soldier who stretches", "large kettle", "spout of the kettle", "handle of the kettle", "fire under the kettle", "stone boot", "cup of tea", "small cup", "knot of a stone soldier", "head of a stone soldier", "stone soldier", "foot of a stone soldier", "head of a stone horse", "stone horse", "spear", "step of the pit", "beam of the roof", "ring of the roof", "floor of the pit")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Castle", "membrane": "Watchers", "cytoplasm": ("Leaf", "streams"), "sky": "Barometer"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
