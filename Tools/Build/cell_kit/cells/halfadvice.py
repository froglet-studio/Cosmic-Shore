"""A quiet street, with one space in it, and somebody who would like to put a car there."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, turned, line

KEY = "halfadvice"
SEED = 5846
NAME = "You Have Got Miles"
DESCRIPTION = "The core is the steering wheel. There was nobody in this street. He looked, and there was not a soul, and he put it into reverse, and they all came out. There is a man with a dog, and there is a man with a bun. There are eleven of them in the road now, and every one of them has got both arms up. Left hand down. Your other left. Come on, come on, come on, come on. They are all of them waving, and no two are waving the same way. Straighten her up. Whoa. You have got miles. He has been in that space three times, and each time he came out again for luck. A lady has moved her flower pots. You have got miles, says the man with the bun, and there is a crunch. They look at the lamp post. That was never there before, they say, and they have all gone in for their tea."
ORIGIN = {
    "maker": "the steering wheel",
    "today": "that has been turned both ways",
    "needs": "a great round steering wheel with three spokes and a horn in the middle, a car in a gap between two others, people all the way round with both arms up, arrows on the road that go both ways, houses with doors, a man seen from behind with his arms out, flower pots, a dog",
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


def wheel(w):
    def on(x, y, ux, uy, size, t, n=508): d = np.array([x, y, math.sqrt(1 - x * x - y * y)]); a = np.array([ux, uy, 0.0]); w.plate(d * n, d, W.unit(a - d * (a @ d)), size, t)
    w.part = "horn of the wheel"; on(0, 0, 0, 1, (92, 52, 92), RUBY, 516); [on(0.19 * math.cos(g), 0.19 * math.sin(g), -math.sin(g), math.cos(g), (70, 42, 52), GOLD) for g in np.arange(11) * 2 * math.pi / 11]
    w.part = "spoke of the steering wheel"; tl = 0.16
    for g in (tl, math.pi + tl, -math.pi / 2 + tl): [on(r * math.cos(g) + e * -math.sin(g), r * math.sin(g) + e * math.cos(g), math.cos(g), math.sin(g), (58, 40, 62 + 22 * (r > 0.6)), W.BLUE if e > 0 else GOLD) for r in (0.33, 0.47, 0.62, 0.78) for e in (-0.06, 0.06)]
    w.part = "rim of the steering wheel"
    for i in range(44):
        g = 2 * math.pi * i / 44; o = np.array([math.cos(g), math.sin(g), 0]); q = np.array([-o[1], o[0], 0]); t = RUBY if i % 11 in (0, 1, 2, 3) else JADE; [w.plate(o * (560 + 44 * math.cos(h)) + Z * (150 + 44 * math.sin(h)), o * math.cos(h) + Z * math.sin(h), q, (44, 26, 2 * math.pi * 560 / 44 - 5), t) for h in np.arange(6) * math.pi / 3 + 0.26]
    w.part = "steering wheel"; shell(w, lambda d: W.BLUE, 27, 480.0, 58)


def car(w, k, o, s, t, t2):
    w.part = "car in the street"; [w.plate(k + s * x - o * 60 + UP * 84, o, s, (66, 24, 82), t) for x in (-130, -44, 44, 130)]; [w.plate(k + s * x + UP * 126, UP, s, (108, 20, 66), t) for x in (-140, 140)]; [w.plate(k + s * x - o * 46 + UP * 164, W.unit(o - UP * 0.2), s, (54, 18, 80), t2) for x in (-44, 44)]; [w.plate(k + s * x + UP * 202, UP, s, (96, 20, 86), t) for x in (-45, 45)]; w.part = "wheel of a car"; [w.plate(k + s * (92 * v + 32 * math.cos(h)) - o * 74 + UP * (42 + 32 * math.sin(h)), W.unit(s * math.cos(h) + UP * math.sin(h)), W.unit(-s * math.sin(h) + UP * math.cos(h)), (26, 24, 25), t2) for v in (-1, 1) for h in np.arange(7) * 2 * math.pi / 7]


def street(w):
    for i in range(8):
        a = 0.98 + (2 * math.pi - 1.96) * i / 7; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); car(w, o * 890 + UP * (GROUND + 16), o, s if i != 3 else W.unit(s + o * 0.35), (RUBY, JADE, W.BLUE, GOLD)[i % 4], W.BLUE if i % 4 != 2 else GOLD)
    for i in range(13):
        a = 0.80 + (2 * math.pi - 1.60) * i / 12; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); c = o * (690 + 26 * (i % 2)) + UP * (GROUND + 16); t = (JADE, GOLD, RUBY)[i % 3]; t2 = (W.BLUE, JADE, W.BLUE)[i % 3]; w.part = "somebody with both arms up"; [w.plate(c + s * 23 * x + UP * (40 + 80 * j), s, UP, (38, 34, 76), t2) for x in (-1, 1) for j in range(2)]; [w.ring(c + UP * (186 + 43 * j), UP, 45 + 3 * j, 40, 24, 9, t) for j in range(2)]; w.ring(c + UP * 290, UP, 26, 50, 24, 8, W.BLUE if t2 != W.BLUE else GOLD if t != GOLD else JADE)
        w.part = "arm that waves"; k = (i * 5) % 4; [w.rod([c + s * 52 * v + UP * 240, c + s * (110 + 10 * k) * v + UP * (250 + 24 * ((k + (v > 0)) % 3)), c + s * (104 + 40 * ((k + v) % 2)) * v + UP * (330 + 20 * k)], 19, 19, 50, t) for v in (-1, 1)]
    n = 32
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n; dd = (a + math.pi) % (2 * math.pi) - math.pi
        if abs(dd) < 0.62: continue
        o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); L = 2 * math.pi * 1020 / n; t = (GOLD, W.BLUE, JADE, W.BLUE)[(i // 3) % 4]
        for j in range(6):
            m = i % 3; op = (j in (1, 4) and m != 1) or (j in (0, 1) and m == 1); w.part = "door of a house" if op and m == 1 else "window of a house" if op else "front of a house"; w.plate(o * (1018 - (10 if op else 0)) + UP * (-460 + 96 * j), o, UP, ((L - 40) if op else L - 6, 24, 90), RUBY if op and m == 1 else (JADE if t != JADE else GOLD) if op else t)
        w.part = "roof of a house"; [w.plate(o * (1000 - 40 * j) + UP * (110 + 44 * j), W.unit(UP + o * 0.9), s, (54, 20, L - 6), RUBY) for j in range(2)]


def front(w):
    c = np.array([-345.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); walker(w, c, f, 1.5, JADE, W.BLUE, GOLD, (150, 150), "man with a bun"); w.part = "bun in his hand"; k = c + s * 122 + UP * 565 + f * 20; [w.plate(k + e * 32, e, W.unit(np.cross(e, np.array([0.31, 0.5, 0.8]))), (30, 16, 30), RUBY) for e in W.fibonacci(16)]
    k = np.array([385.0, GROUND + 24, 655.0]); w.part = "flower pot"
    for x, z, h, t in ((-80, 20, 1.0, RUBY), (70, 40, 0.8, GOLD), (10, -80, 1.25, RUBY)):
        p = k + np.array([x, 0, z]); [w.ring(p + UP * (22 + 40 * j) * h, UP, (44 + 9 * j) * h, 38 * h, 18, 11, t) for j in range(3)]; w.ring(p + UP * 136 * h, UP, 74 * h, 26, 22, 14, t); w.part = "flower in the pot"; w.rod([p + UP * 130 * h, p + UP * 250 * h], 17, 17, 40, JADE); [w.plate(p + UP * 285 * h + np.array([math.cos(g), math.sin(g), 0.2]) * 42 * h, Z, np.array([math.cos(g), math.sin(g), 0]), (30 * h, 16, 46 * h), W.BLUE if t == RUBY else RUBY) for g in np.arange(6) * math.pi / 3]; w.plate(p + UP * 285 * h, Z, UP, (30 * h, 24, 30 * h), GOLD); w.part = "flower pot"
    b = np.array([75.0, GROUND + 24, 735.0]); w.part = "dog in the road"; [w.ring(b + UP * 60 + X * (-54 + 40 * j), X, (28, 34, 32)[j], 38, 20, (7, 8, 8)[j], W.BLUE) for j in range(3)]; [w.plate(b + X * 46 * v + Z * 20 * z + UP * 14, X, UP, (18, 16, 34), W.BLUE) for v in (-1, 1) for z in (-1, 1)]; w.ring(b + X * 62 + UP * 108, UP, 26, 42, 22, 7, GOLD); w.part = "arrow on the road"
    ground(w, lambda m, q: GOLD if (m == 3 and q % 4 < 2) or (m == 5 and q % 5 < 2) else W.BLUE if (m + q) % 2 else JADE)


def build(w):
    wheel(w)
    front(w)
    street(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "horn of the wheel", "spoke of the steering wheel", "rim of the steering wheel", "steering wheel", "bun in his hand", "head of a man with a bun", "hat of a man with a bun", "man with a bun", "leg of a man with a bun", "arm of a man with a bun", "flower in the pot", "flower pot", "dog in the road", "arm that waves", "somebody with both arms up", "wheel of a car", "car in the street", "door of a house", "window of a house", "front of a house", "roof of a house", "arrow on the road")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Traffic", "membrane": "Shutthedoorplease", "cytoplasm": ("Bolt", "streams"), "sky": "Didntfeelathing"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Gallus", "element": "Mass", "count": 3},
    {"species": "Goose", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
