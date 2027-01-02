"""A dragon's cave, at twenty past two in the morning, with somebody in it in his socks."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "onecoin"
SEED = 6002
NAME = "It Was Only the One Coin"
DESCRIPTION = "The core is the coin. It is all gold in here, up to the ceiling. It has been a thousand years, and she has got everything, she has got crowns, and cups, and somebody's bath, and she goes to sleep on it, all the way round, with her nose on her tail. And he is a sensible burglar. He does not want the bath. He has only come for the one. It was a small one, down at the side, she would not ever miss it. He took it out with two fingers. And there was a little noise, like a teaspoon. And the one that had been leaning on that one came down to see. And then two more. He put his foot against it. He has got one foot against it, and his back, and his elbow, and it is coming down very slowly, all of it, all the way round, tink, tink, tink, and there is a goblet walking down the side. He has put the coin back. It does not go. It is the wrong way round. She has not opened her eyes yet. But she has just said, with her mouth shut, left a bit."
ORIGIN = {
    "maker": "the coin",
    "today": "which will not go back",
    "needs": "a great round coin with a head on it in a crown and dots round the edge, a dragon with spikes on her back who lies all the way round with her nose on her tail, heaps of gold that slide, goblets and crowns in the heap, stones that hang down, a burglar seen from behind with a hand held out, a sack, a pair of shoes, a candle",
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


def coin(w):
    def on(x, y, a, size, t, n=508): d = np.array([x, y, math.sqrt(1 - x * x - y * y)]); v = np.array([math.cos(a), math.sin(a), 0.0]); w.plate(d * n, d, W.unit(v - d * (v @ d)), size, t)
    P = ["#.#.#.#..", "#######..", "#######..", ".######..", ".#######.", ".########", ".######..", ".#######.", "..####...", "..###....", ".#####...", "#######.."]
    q = 0.074; w.part = "head on the coin"
    for j, row in enumerate(P):
        for i, ch in enumerate(row):
            if ch == '#': on((3.6 - i) * q, 0.40 - j * q, 0, (q * 508 * 0.93, 24, q * 508 * 0.93), RUBY)
    w.part = "dot on the coin"; [on(0.74 * math.cos(h), 0.74 * math.sin(h), h, (30, 30, 34), RUBY) for h in np.arange(36) * math.pi / 18]
    w.part = "edge of the coin"; n = 72; [w.plate(np.array([math.cos(h) * 524, math.sin(h) * 524, 150]), np.array([math.cos(h), math.sin(h), 0]), Z, (2 * math.pi * 524 / n * 0.84, 52, 150), GOLD if i % 2 else RUBY) for i, h in enumerate(2 * math.pi * np.arange(n) / n)]
    w.part = "coin"; shell(w, lambda d: GOLD, 27, 470.0, 56)


def dragon(w):
    N = 92; prev = None
    for i in range(N):
        t = i / (N - 1); a = 0.92 + (2 * math.pi - 1.90) * t; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); r = 104 * min(1, 0.18 + 1.9 * t) * (1 - 0.35 * max(0, t - 0.86) / 0.14); c = o * (842 - 0.2 * r) + UP * (-235 + 34 * math.sin(6 * t * math.pi) + 0.25 * r); u = W.unit(s + UP * 0.10 * math.cos(6 * t * math.pi)); w.part = "dragon"; n = max(5, round(2 * math.pi * r / 58)); x = W.unit(np.cross(u, UP)); y = np.cross(x, u); L = 842 * (2 * math.pi - 1.9) / N
        for h in 2 * math.pi * (np.arange(n) + 0.5 * (i % 2)) / n: e = x * math.cos(h) + y * math.sin(h); w.plate(c + e * r, W.unit(e - 0.22 * u), u, (2 * math.pi * r / n * 0.88, 15, L * 0.86), W.BLUE if y @ UP * math.sin(h) < -0.4 else JADE)
        if i % 3 == 1 and t < 0.9: w.part = "spike on the dragon"; f = 0.5 + 0.7 * min(1, 2 * t); [w.plate(c + UP * (r + 16 + 30 * f * j), s, W.unit(UP - 0.4 * s * j * 0.5), (34 * f * (1 - 0.36 * j), 14, 29 * f), RUBY) for j in range(2)]
        prev = (c, u, r, x, y, o)
    c, u, r, x, y, o = prev; h = c + u * 90 + UP * 6; w.part = "head of the dragon"; [w.ring(h + u * 58 * j - UP * 9 * j, u, (84, 80, 62, 52)[j], 56, 34, (12, 12, 10, 9)[j], JADE) for j in range(4)]; w.part = "eye of the dragon, which is shut"; [w.plate(h + u * (30 + 20 * j) - o * 104 + UP * (26 - 8 * (j == 1)), -o, W.unit(u + UP * 0.4 * (j - 1)), (12, 14, 22), RUBY) for j in range(3)]; w.part = "nose of the dragon"; [w.ring(h + u * 206 + UP * (30) - o * 26 * v, W.unit(UP + u), 12, 22, 14, 6, RUBY) for v in (-1, 1)]; w.part = "horn of the dragon"; [w.rod([h - u * 8 + UP * 84 - o * 44 * v, h - u * 130 + UP * 170 - o * 70 * v], 24, 24, 48, GOLD) for v in (-1, 1)]


def hoard(w):
    g = 2 * math.pi - 1.5; w.part = "coin in the heap"
    for k in range(9):
        r = 640 + 40 * k; n = round(g * r / 66)
        for i in range(n):
            a = 0.75 + g * (i + 0.5 * (k % 2) + 0.2) / n; o = np.array([math.sin(a), 0, math.cos(a)]); b = 0.55 + 0.45 * math.sin(a * 5 + 0.4); y = GROUND + 44 + max(0, k - 1) * 24 * b
            if (i * 7 + k * 5) % 13 == 0: continue
            q = W.unit(UP + 0.30 * np.array([math.sin(i * 2.1), 0, math.cos(i * 1.7)]) - o * 0.32 * b); w.plate(o * r + UP * y, q, W.unit(np.cross(q, o)), (44, 17, 46), (GOLD, W.BLUE, GOLD, W.BLUE, JADE)[(i * 3 + k) % 5])
    for i in range(26):
        a = 0.84 + (g - 0.18) * i / 25; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); c = o * (660 + 44 * (i % 2)) + UP * (GROUND + 84); u = W.unit(UP + 0.5 * s * math.sin(i * 1.9) - 0.3 * o)
        if i % 3 == 0: w.part = "crown in the heap"; w.ring(c + u * 10, u, 36, 28, 13, 11, RUBY); x = W.unit(np.cross(u, s)); y = np.cross(u, x); [w.plate(c + u * 40 + (x * math.cos(h) + y * math.sin(h)) * 36, x * math.cos(h) + y * math.sin(h), u, (16, 11, 28), GOLD) for h in np.arange(6) * math.pi / 3]
        elif i % 3 == 1: w.part = "goblet in the heap"; w.ring(c, u, 20, 12, 26, 9, W.BLUE); w.ring(c + u * 30, u, 7, 44, 12, 4, W.BLUE); w.ring(c + u * 76, u, 27, 44, 14, 10, RUBY)
        else: w.part = "sword in the heap"; w.rod([c + u * 20, c + u * 150], 17, 9, 62, W.BLUE); w.plate(c + u * 158, o, W.unit(np.cross(u, o)), (14, 14, 66), GOLD); w.rod([c + u * 168, c + u * 212], 14, 14, 40, RUBY)
    T = ((W.BLUE, JADE, W.BLUE), (W.BLUE, W.BLUE, RUBY), (JADE, W.BLUE, W.BLUE))
    for i, d in enumerate(W.fibonacci(330)):
        if d[1] > 0.52 and math.hypot(d[0], d[2]) > 0.28 and not (d[2] > 0 and abs(d[0]) < 0.40): stone(w, d * 1078, -UP, 1 + (i * 7) % 5, 32 + 5 * (i % 3), 48, T[i % 3], "stone that hangs down")


def front(w):
    c = np.array([-345.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); walker(w, c, f, 1.5, RUBY, W.BLUE, W.BLUE, (-20, 92), "burglar"); s = np.cross(UP, f); w.part = "stripe of the burglar"; [w.ring(c + UP * y, UP, r, 15, 12, 15, W.BLUE) for y, r in ((150, 80), (206, 76))]; w.part = "small coin"; h = c + s * 78 + f * 146 + UP * 244; w.ring(h, W.unit(f + 0.3 * UP), 12, 12, 22, 7, GOLD)
    k = np.array([385.0, GROUND + 24, 655.0]); w.part = "sack"; [w.ring(k + UP * (22 + 40 * j), UP, (66, 82, 78, 56, 26)[j], 38, 24, (15, 18, 17, 13, 7)[j], JADE if j != 2 else W.BLUE) for j in range(5)]; w.ring(k + UP * 218, UP, 34, 30, 22, 9, JADE); w.part = "string of the sack"; w.ring(k + UP * 192, UP, 42, 13, 13, 11, GOLD)
    b = np.array([75.0, GROUND + 24, 735.0]); w.part = "pair of shoes"; [(w.plate(b + X * (-70 + 44 * v) + UP * 14 - Z * 22, UP, Z, (34, 24, 40), RUBY), w.plate(b + X * (-70 + 44 * v) + UP * 24 + Z * 20, UP, Z, (34, 42, 34), RUBY)) for v in (0, 1)]; w.part = "candle"; w.ring(b + X * 72 + UP * 6, UP, 26, 11, 34, 10, GOLD); [w.ring(b + X * 72 + UP * (30 + 34 * j), UP, 11, 33, 16, 6, W.BLUE) for j in range(2)]; w.plate(b + X * 72 + UP * 100, Z, UP, (20, 20, 40), GOLD); w.part = "floor of the cave"; ground(w, lambda m, q: JADE if (m * 2 + q) % 5 == 0 else W.BLUE)


def build(w):
    coin(w)
    front(w)
    dragon(w)
    hoard(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "head on the coin", "dot on the coin", "edge of the coin", "coin", "small coin", "stripe of the burglar", "head of a burglar", "hat of a burglar", "burglar", "leg of a burglar", "arm of a burglar", "sack", "string of the sack", "pair of shoes", "candle", "eye of the dragon, which is shut", "nose of the dragon", "horn of the dragon", "head of the dragon", "spike on the dragon", "dragon", "goblet in the heap", "crown in the heap", "sword in the heap", "coin in the heap", "stone that hangs down", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Vault", "membrane": "Scales", "cytoplasm": ("Coin", "rings"), "sky": "Hornsforeverything"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Lycosa", "element": "Mass", "count": 3},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
