"""The workshop at the top of the stairs, where the clever answers are finished."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "cleveranswers"
SEED = 5760
NAME = "And Another Thing"
DESCRIPTION = "The core is the perfect answer. It is short, and it is quite polite, and there is nothing at all that anybody could say back. It was for a man called Clive. They start on it as soon as the door has shut. It comes in as only er, and they knock the er off, and it goes on the wheel. You would not believe how much comes off. By the time that it gets to the finishing bench it could take your eyebrows away. Then it goes on a cushion, and a boy runs down the stairs with it as fast as he can. There are four hundred stairs. When he gets to the bottom he can always see the bus going. So they bring them all back up and they put them on the shelf. They are beautiful. There is one there that would have finished the whole business with the piano in 1954. Now and then somebody dusts it."
ORIGIN = {
    "maker": "the perfect answer",
    "today": "for a man called Clive",
    "needs": "a great round shining speech bubble with a tail and big speech marks on it, shelves of speech bubbles in every shape all the way round, a long flight of stairs that winds down the walls with boys running on it with a bubble on a cushion, polishing wheels with sparks coming off, a man seen from behind who is chipping at a rough one, a heap of ers on the floor",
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


def answer(w):
    w.part = "speech mark"
    for v in (-1, 1):
        for q in (-1, 1):
            g = W.unit(np.array([0.27 * v + 0.105 * q, 0.10, 0.93])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); m = -1 if v > 0 else 1; w.plate(g * 528 , g, u, (58, 26, 58), GOLD); w.plate(g * 528 + u * 48 * m + s * 10, g, u, (38, 24, 30), GOLD); w.plate(g * 528 + u * 78 * m + s * 24, g, u, (22, 22, 24), GOLD)
    w.part = "tail of the answer"
    for m in range(6): c = np.array([215.0 + 34 * m, -352.0 - 33 * m, 400.0]); n = max(1, 5 - m); [w.plate(c + X * 40 * (i - (n - 1) / 2), W.unit(np.array([-0.1, -0.1, 1.0])), UP, (37, 40, 37 if m < 5 else 26), GOLD) for i in range(n)]
    w.part = "rim of the answer"; w.ring(Z * 205, Z, 516, 56, 36, 60, GOLD); w.part = "shine on the answer"
    for r, a0, a1 in ((0.70, 2.0, 2.75), (0.58, 2.2, 2.6)): w.rod([W.unit(np.array([math.cos(a) * r * -1, math.sin(a) * r, math.sqrt(1 - r * r)])) * 524 for a in np.linspace(a0, a1, 6)], 26, 22, 46, W.BLUE, normal=Z)
    w.part = "answer"; shell(w, lambda d: JADE, 27, 480.0, 58)


def bubble(w, c, g, k, kind, t, t2):
    g = W.unit(g); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.part = "clever answer"
    if kind == 0: [w.plate(c + s * 34 * k * x + u * 34 * k * y, g, u, (32 * k, 17, 32 * k), t) for x in (-1, 0, 1) for y in (-0.5, 0.5)]
    elif kind == 1: [w.ring(c, g, r * k, 17, 26 * k, max(5, int(r / 5)), t) for r in (14, 42)]
    else: [w.plate(c + (s * math.cos(b) + u * math.sin(b)) * (52 if i % 2 else 38) * k, g, s * math.cos(b) + u * math.sin(b), (20 * k, 17, 34 * k), t) for i, b in enumerate(2 * math.pi * np.arange(10) / 10)]; w.plate(c, g, u, (30 * k, 17, 30 * k), t)
    w.part = "tail of an answer"; [w.plate(c - u * (58 + 22 * m) * k + s * (22 + 9 * m) * k, g, u, ((24, 14)[m] * k, 16, 20 * k), t) for m in (0, 1)]; w.part = "mark on an answer"
    if kind == 0: [w.rod([c + g * 16 - s * 40 * k + u * y * k, c + g * 16 + s * (40 if y > 0 else 16) * k + u * y * k], 11 * k, 11, 26 * k, t2, normal=g) for y in (15, -15)]
    else: w.plate(c + g * 17 + u * 10 * k, g, u, (15 * k, 13, 38 * k), t2); w.plate(c + g * 17 - u * 24 * k, g, u, (15 * k, 13, 14 * k), t2)


def way(t): a = 0.86 + 2 * math.pi * 1.36 * t; R = 830.0; return np.array([math.sin(a) * R, 430 - 990 * t, math.cos(a) * R]), a


def stairs(w):
    n = 116; k = 0
    for i in range(n):
        c, a = way((i + 0.5) / n); d = (a + math.pi) % (2 * math.pi) - math.pi
        if abs(d) < 0.66: continue
        o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); w.part = "stair"; w.plate(c, UP, o, (56, 20, 124), W.BLUE if i % 2 else RUBY)
        if i % 3 == 0: w.part = "banister"; w.plate(c - o * 54 + UP * 56, o, UP, (14, 14, 84), GOLD)
        if i % 9 == 4:
            k += 1; f = np.cross(UP, o); walker(w, c + UP * 12 + o * 8, f, 0.80, (GOLD, JADE, RUBY)[k % 3], W.BLUE, (RUBY, GOLD, JADE)[k % 3], (0, 0), "boy who is running"); w.part = "cushion"; q = c + UP * 132 + f * 78 + o * 8; w.plate(q, UP, f, (66, 20, 66), RUBY if k % 3 != 2 else GOLD); bubble(w, q + UP * 74, -o, 0.62, k % 3, GOLD if k % 3 != 0 else JADE, W.BLUE)


def shelves(w):
    k = 0
    for j, (y, R, n) in enumerate(((-430.0, 945.0, 17), (-200.0, 1045.0, 17), (30.0, 1060.0, 17), (260.0, 1030.0, 17), (490.0, 930.0, 15))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (j % 2) + 0.25) / n; d = (a + math.pi) % (2 * math.pi) - math.pi
            if abs(d) < 0.62: continue
            k += 1; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); c = o * R + UP * y; q = 2 * math.pi * R / n; w.part = "board behind the shelves"; [w.plate(c + o * 46 + s * q * 0.25 * x + UP * 54 * z, o, UP, (q / 2 - 6, 16, 103), (RUBY, W.BLUE)[j % 2]) for x in (-1, 1) for z in (-1, 1)]; w.part = "shelf"; [w.plate(c - UP * 104 + s * q * 0.25 * x, UP, s, (86, 16, q / 2 - 6), W.BLUE) for x in (-1, 1)]; bubble(w, c + UP * 14, -o, 1.12, k % 3, (GOLD, JADE)[(k + j) % 2], (RUBY, W.BLUE)[(k + j) % 2])


def bench(w):
    walker(w, np.array([-345.0, GROUND + 16, 725.0]), np.array([0.42, 0, -0.9]), 1.5, RUBY, W.BLUE, GOLD, (-20, 100), "man at the bench"); w.part = "hammer"; c = np.array([-195.0, -300.0, 650.0]); w.rod([c - UP * 40, c + UP * 74], 17, 17, 38, GOLD, normal=Z); w.plate(c + UP * 92, UP, X, (36, 32, 88), W.BLUE); w.part = "rough answer"; r = np.random.default_rng(7); c = np.array([-90.0, GROUND + 100, 720.0]); [w.plate(c + W.unit(p) * np.array([84, 60, 50]), W.unit(p + r.normal(size=3) * 0.3), W.unit(np.cross(p, r.normal(size=3))), (36, 26, 40), RUBY) for p in W.fibonacci(38)]
    c = np.array([385.0, GROUND + 150, 640.0]); g = W.unit(np.array([-0.42, 0.05, 0.9])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.part = "polishing wheel"; [w.ring(c, g, r, 52, 30, int(r / 5), t) for r, t in ((20, W.BLUE), (56, RUBY), (92, GOLD))]; w.part = "frame of the wheel"; [w.rod([c + g * 40 * v, c + g * 40 * v + s * 40 * q - UP * 132], 22, 22, 46, W.BLUE, normal=s) for v in (-1, 1) for q in (-1, 1)]; w.part = "spark from the wheel"; [w.rod([c - s * 60 + u * 96 - s * (24 * i) + u * (30 * i * math.sin(b)), c - s * (60 + 24 * i + 24) + u * (96 + (30 * i + 22) * math.sin(b))], 11, 11, 26, GOLD, normal=g) for b in (0.1, 0.55, 1.0, 1.45) for i in (1, 2, 3, 4)]
    for a in (1.05, -1.05, 2.4, -2.4): o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); c = o * 660 + UP * (GROUND + 110); w.part = "polishing wheel"; [w.ring(c, s, r, 46, 28, int(r / 5), t) for r, t in ((26, W.BLUE), (66, JADE))]; walker(w, o * 780 + UP * (GROUND + 16), -o, 1.0, W.BLUE, RUBY, JADE, (0, 0), "polisher")
    w.part = "er"; r = np.random.default_rng(5)
    for i in range(13): a = r.uniform(-0.45, 0.45); q = r.uniform(600, 800); c = np.array([math.sin(a) * q, GROUND + 26, math.cos(a) * q]); e = W.unit(np.array([r.normal(), 0, r.normal()])); f = np.cross(UP, e); [w.rod([c + e * 24 * v - f * 17, c + e * 24 * v + f * 17], 11, 11, 32, GOLD, normal=UP) for v in (-1, 0, 1)]; w.rod([c - f * 24 - e * 24, c - f * 24 + e * 24], 11, 11, 46, GOLD, normal=UP)
    w.part = "floor of the workshop"; ground(w, lambda m, q: W.BLUE if (m + q) % 2 else GOLD if m % 2 else RUBY)


def build(w):
    answer(w)
    bench(w)
    stairs(w)
    shelves(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "speech mark", "tail of the answer", "rim of the answer", "shine on the answer", "answer", "hammer", "head of a man at the bench", "hat of a man at the bench", "man at the bench", "leg of a man at the bench", "arm of a man at the bench", "rough answer", "spark from the wheel", "polishing wheel", "frame of the wheel", "er", "head of a boy who is running", "hat of a boy who is running", "boy who is running", "leg of a boy who is running", "arm of a boy who is running", "cushion", "stair", "banister", "mark on an answer", "clever answer", "tail of an answer", "head of a polisher", "hat of a polisher", "polisher", "leg of a polisher", "arm of a polisher", "shelf", "board behind the shelves", "floor of the workshop")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Zoetrope", "membrane": "Script", "cytoplasm": ("Shaving", "streams"), "sky": "Lanterns"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
