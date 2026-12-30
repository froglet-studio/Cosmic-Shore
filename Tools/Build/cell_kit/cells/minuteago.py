"""The place where a thing goes when you have only just put it down."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "minuteago"
SEED = 5754
NAME = "It Was Here a Minute Ago"
DESCRIPTION = "The core is the glasses. They are on your head. They have been on your head the whole time, and there is nothing that anybody here can do about that. Everything else is only borrowed. You put down the scissors, and you look the other way, and a hand comes up and has them. They need them for ten minutes. There is a very small lady who does nothing but the ends of sticky tape. The one with the tape measure has been down four times today for the same tape measure. The rule is that it all goes back, and it has to go back exactly where you have looked already. If you have looked there twice then they are allowed to put it on top. Somebody is up there now with the cushions off. They are all standing very still, with the pencil. She has said that it cannot have just walked."
ORIGIN = {
    "maker": "a pair of glasses",
    "today": "that is on your head",
    "needs": "a great round head with hair all over the top and a big pair of glasses pushed up on it, hands that reach down out of the ceiling and up through the floor, scissors and pencils and keys and spoons as big as people, all round the walls on hooks with the shape of each one drawn behind it, people carrying a pair of scissors between them, a tape measure pulled out across the floor, somebody seen from behind with a very big pencil",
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
    f = W.unit(np.array([f[0], 0, f[2]])); s = np.cross(UP, f); w.part = "leg of a " + name; [w.rod([c + s * 17 * v * k + f * 14 * v * k, c + s * 17 * v * k + UP * 62 * k], 22 * k, 24 * k, 30 * k, t2, normal=f) for v in (-1, 1)]; w.part = name; [w.ring(c + UP * (76 + 24 * m) * k, UP, (34, 37, 36, 28)[m] * k, 22 * k, 18 * k, 9, t) for m in range(4)]; w.part = "head of a " + name; [w.ring(c + UP * (182 + 21 * m) * k, UP, (22, 25)[m] * k, 19 * k, 18 * k, 7, W.BLUE) for m in range(2)]; w.part = "hat of a " + name; [w.ring(c + UP * (224 + 17 * m) * k, UP, (34, 21)[m] * k, 15 * k, (24, 18)[m] * k, 8, hat) for m in range(2)]
    w.part = "arm of a " + name; [w.rod([c + UP * 146 * k + s * 38 * v * k, c + UP * (146 + arms[i] * 0.5) * k + s * 50 * v * k + f * 24 * k, c + UP * (146 + arms[i]) * k + s * 34 * v * k + f * 62 * k], 17 * k, 17 * k, 28 * k, t, normal=s) for i, v in enumerate((-1, 1))]


def head(w):
    w.part = "lens of the glasses"; gl = []
    for v in (-1, 1):
        g = W.unit(np.array([0.40 * v, 0.50, 0.80])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); gl.append((g, s, u)); c = g * 566; w.part = "rim of the glasses"; w.ring(c, g, 142, 32, 32, 26, GOLD); w.part = "lens of the glasses"; [w.plate(c + s * 44 * x + u * 44 * y, g, u, (40, 15, 40), W.BLUE) for x in range(-2, 3) for y in range(-2, 3) if x * x + y * y < 7]
    w.part = "bridge of the glasses"; w.rod([W.unit(np.array([x, 0.60, 0.92])) * 566 for x in np.linspace(-0.11, 0.11, 4)], 30, 30, 30, GOLD, normal=Z); w.part = "arm of the glasses"
    for v in (-1, 1): w.rod([W.unit(np.array([v * math.cos(b) , 0.50 - 0.3 * b, math.sin(b)])) * 548 for b in np.linspace(0.62, -0.7, 14)], 34, 24, 44, GOLD, normal=UP)
    w.part = "eye"
    for v in (-1, 1): g = W.unit(np.array([0.36 * v, -0.02, 0.93])); [w.ring(g * 518, g, r, 28, 26, int(r / 4.4) + 3, W.BLUE if r > 20 else GOLD) for r in (14, 46)]; w.part = "eyebrow"; w.rod([W.unit(np.array([x * v, 0.21 + 0.05 * math.sin(3 * x), 0.93])) * 520 for x in (0.2, 0.32, 0.44, 0.54)], 30, 24, 40, W.BLUE, normal=Z); w.part = "eye"
    w.part = "nose"; w.rod([W.unit(np.array([0, y, 1.0])) * (526 + 60 * k) for y, k in ((-0.02, 0.2), (-0.14, 0.6), (-0.25, 1.0))], 58, 48, 50, RUBY, normal=X); w.part = "mouth"; w.rod([W.unit(np.array([x, -0.50 + 0.07 * math.cos(9 * x), 0.88])) * 520 for x in np.linspace(-0.26, 0.26, 9)], 26, 22, 34, GOLD, normal=Z)
    w.part = "hair"; r = np.random.default_rng(6)
    for i, p in enumerate(W.fibonacci(900)):
        if p[1] > (0.40 if p[2] > 0.1 else -0.15 + 0.77 * max(0, (p[2] + 0.1) * 5)): w.plate(p * (530 + r.uniform(-4, 10)), p, W.unit(np.cross(X, p) + r.normal(size=3) * 0.22), (27, 34, 62), GOLD if i % 3 else W.BLUE)
    w.part = "head"; shell(w, lambda d: RUBY, 27, 480.0, 58)


def shape(w, kind, c, g, u, k, t, t2):
    s = np.cross(u, g); P = lambda x, y: c + s * x * k + u * y * k; R = lambda pts, a, tt: w.rod([P(*q) for q in pts], a * k, 15, 30 * k, tt, normal=g)
    if kind == 0:
        w.part = "scissors"; [w.ring(P(36 * v, -78), g, 26 * k, 14 * k, 16, 11, t2) for v in (-1, 1)]; R(((22, -50), (-26, 92)), 16, t); R(((-22, -50), (-12, -20)), 16, t); R(((10, 22), (30, 92)), 16, t)
    elif kind == 1: w.part = "pencil"; R(((0, -100), (0, 58)), 30, t); R(((0, 62), (0, 84)), 18, t2); R(((0, -124), (0, -104)), 32, t2)
    elif kind == 2: w.part = "key"; w.ring(P(0, 62), g, 34 * k, 17 * k, 16, 13, t); R(((0, 24), (0, -92)), 17, t); R(((14, -58), (36, -58)), 16, t2); R(((14, -86), (42, -86)), 16, t2)
    elif kind == 3: w.part = "spoon"; [w.plate(P(20 * x, 56 + 24 * y), g, u, (18 * k, 15, 22 * k), t) for x in (-1, 0, 1) for y in (-1, 0, 1)]; w.plate(P(0, 104), g, u, (26 * k, 15, 16 * k), t); R(((0, 16), (0, -110)), 15, t2)
    else: w.part = "reel of sticky tape"; [w.ring(P(0, 0), g, r * k, 18 * k, 24, int(r / 3.6), t if r > 40 else t2) for r in (34, 58)]; R(((66, -12), (72, -74)), 20, t)


def hand(w, c, d, k, t):
    d = W.unit(d); g = W.unit(np.array([0, 0, 1060.0]) - c); g = W.unit(g - d * (g @ d)); s = np.cross(d, g); w.part = "palm of a hand"; [w.plate(c + s * 30 * k * x + d * 34 * k * y, g, d, (28 * k, 26, 31 * k), t) for x in (-1, 0, 1) for y in (0, 1)]; w.part = "finger"; [w.rod([c + s * 27 * k * x + d * 56 * k, c + s * 30 * k * x + d * 104 * k + g * 10, c + s * 27 * k * x + d * 132 * k + g * 34], 20 * k, 22, 30 * k, t, normal=g) for x in (-1.2, -0.4, 0.4, 1.2)]; w.rod([c - s * 46 * k + d * 10 * k, c - s * 78 * k + d * 56 * k], 22 * k, 22, 28 * k, t, normal=g); w.part = "sleeve"; [w.ring(c - d * (32 + 30 * m) * k, d, (40 + 3 * m) * k, 18 * k, 26 * k, 12, W.BLUE if m == 0 else GOLD if t is not GOLD else JADE) for m in range(5)]


def borrowed(w):
    k = 0
    for j, (y, R, n) in enumerate(((-300.0, 1010.0, 19), (-20.0, 1050.0, 19), (270.0, 1010.0, 19), (530.0, 890.0, 15))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (j % 2) + 0.25) / n; d = (a + math.pi) % (2 * math.pi) - math.pi
            if abs(d) < 0.62: continue
            k += 1; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); c = o * R + UP * y; w.part = "board on the wall"; q = 2 * math.pi * R / n - 16; [w.plate(c + o * 22 + s * q * x / 3 + UP * 84 * p, o, UP, (q / 3 - 5, 16, 79), W.BLUE if j % 2 else JADE) for x in (-1, 0, 1) for p in (-1, 0, 1)]
            if k % 5: shape(w, (0, 1, 2, 3, 4, 2, 0)[k % 7], c - o * 10, -o, UP, 0.98, (GOLD, RUBY)[k % 2], (RUBY, W.BLUE)[k % 2])
            else: w.part = "shape of a thing that is out"; [w.plate(c - o * 2 + UP * (30 * m - 60), o, UP, (16, 13, 17), GOLD) for m in range(5)]
    for i, a in enumerate((0.78, 1.65, 2.6, -0.78, -1.65, -2.6)): o = np.array([math.sin(a), 0, math.cos(a)]); hand(w, o * 700 + UP * (640 - 20 * (i % 3)), W.unit(-UP * 0.95 + o * 0.12), 1.15, (RUBY, GOLD)[i % 2])
    for i, a in enumerate((1.02, 2.05, -1.02, -2.05, 3.1)): o = np.array([math.sin(a), 0, math.cos(a)]); c = o * 745 + UP * (GROUND + 190); hand(w, c, UP, 1.1, (GOLD, RUBY)[i % 2]); shape(w, (3, 0, 1, 2, 0)[i], c + UP * 250, W.unit(np.array([0, 0, 1060.0]) * 1.0 - o * 700), UP, 0.95, JADE, GOLD)


def carriers(w):
    f = W.unit(np.array([0.42, 0, -0.9])); walker(w, np.array([-345.0, GROUND + 16, 725.0]), f, 1.5, JADE, W.BLUE, GOLD, (60, 95), "borrower"); g = W.unit(np.array([0.1, 0.1, 1.0])); shape(w, 1, np.array([-165.0, -300.0, 640.0]), g, W.unit(np.array([0.42, 0.9, 0])), 1.25, GOLD, RUBY)
    w.part = "tape measure"; c = np.array([375.0, GROUND + 92, 660.0]); g = W.unit(np.array([-0.3, 0.1, 0.95])); [w.ring(c, g, r, 54, 24, int(r / 4.2), t) for r, t in ((28, W.BLUE), (56, RUBY), (84, RUBY))]; w.part = "tape that is pulled out"; [w.plate(np.array([270.0 - 62 * i, GROUND + 26, 690.0 + 10 * i]), UP, X, (44, 13, 58), GOLD if i % 2 else W.BLUE) for i in range(7)]
    for q, a in enumerate((0.95, -0.95, 2.3, -2.3)): o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); [walker(w, o * 860 + s * 100 * v + UP * (GROUND + 16), s, 0.85, (RUBY, JADE)[q % 2], W.BLUE, GOLD, (150, 150), "carrier") for v in (-1, 1)]; shape(w, (0, 3, 2, 1)[q], o * 860 + UP * (GROUND + 312), W.unit(-o), s, 1.15, GOLD, RUBY)
    w.part = "floor of the place"; ground(w, lambda m, q: W.BLUE if (m + q) % 2 else JADE if m % 2 else RUBY)


def build(w):
    head(w)
    carriers(w)
    borrowed(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "lens of the glasses", "rim of the glasses", "bridge of the glasses", "arm of the glasses", "eye", "eyebrow", "nose", "mouth", "hair", "head", "head of a borrower", "hat of a borrower", "borrower", "leg of a borrower", "arm of a borrower", "tape that is pulled out", "tape measure", "palm of a hand", "finger", "sleeve", "scissors", "pencil", "key", "spoon", "reel of sticky tape", "shape of a thing that is out", "head of a carrier", "hat of a carrier", "carrier", "leg of a carrier", "arm of a carrier", "board on the wall", "floor of the place")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Keys", "cytoplasm": ("Button", "streams"), "sky": "Lanterns"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
