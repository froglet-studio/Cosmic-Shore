"""The place where the sea is made, in the small hours."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "onlytheonepond"
SEED = 5635
NAME = "It Was Only Supposed to Be the One Pond"
DESCRIPTION = "The core is the tap. Somebody has left it on. There is a small man asleep in a chair with his feet in a bucket, and the bucket has gone, and the chair has gone, and he is a good way out now, and he is dreaming about the sea. There are seals in the office. One of them has answered the telephone, and has taken down a message, and nobody will ever be able to read it. A crab is reading the instructions out loud to a lot of other crabs. It is quite clear, it says righty tighty, but there is not one of them that knows what a righty is. They only go sideways."
ORIGIN = {
    "maker": "the tap",
    "today": "which somebody has left on",
    "needs": "a brass tap as big as a house with a cross handle and a spout, water that pours out of it and spreads, a small man asleep in an armchair in his nightcap, a crab who holds up the instructions, nine smaller crabs, five seals, filing cabinets that have floated off, a row of great waves with curled tops and a floor that is the sea",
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


def tap(w):
    w.part = "handle of the tap"
    for m in range(4): w.ring(UP * (512 + 30 * m), UP, (110, 78, 62, 74)[m], 27, 26, (22, 16, 13, 15)[m], GOLD if m % 2 else RUBY)
    o = UP * 640
    for q in range(4):
        a = math.pi * (0.22 + q / 2); d = np.array([math.cos(a), 0, math.sin(a)]); w.rod([o + d * 40, o + d * 130, o + d * 225], 54, 44, 60, GOLD, normal=UP); orb(w, o + d * 262, 40, 16, RUBY, 14)
    w.ring(o + UP * 34, UP, 62, 20, 30, 14, W.BLUE); w.ring(o + UP * 40, UP, 26, 16, 24, 8, RUBY); w.part = "spout of the tap"
    P = [np.array([0, 30, 520.0]), np.array([0, 56, 590.0]), np.array([0, 40, 660.0]), np.array([0, -10, 712.0]), np.array([0, -76, 735.0]), np.array([0, -140, 740.0])]
    for i, (a, b) in enumerate(zip(P, P[1:])): g = b - a; w.ring((a + b) / 2, W.unit(g), 74 - 3 * i, np.linalg.norm(g) * 0.80, 20, 17, GOLD)
    w.ring(np.array([0, -158, 740.0]), UP, 78, 22, 24, 18, RUBY); w.part = "water from the tap"
    for m in range(9): w.ring(np.array([0, -196.0 - 38 * m, 740]), UP, 48 + 1.2 * m + (12 * (m - 6) if m > 6 else 0), 35, 13, 12, JADE if m % 3 else W.BLUE)
    w.part = "band of the tap"
    for v in (-0.62, 0.62): w.ring(Z * 500 * v * 0.2 + UP * 505 * math.sin(v), UP, 505 * math.cos(v) + 14, 34, 20, 52, RUBY)
    w.part = "name on the tap"; write_(w, "COLD", F(0, 0.36) * 512, F(0, 0.36), W.unit(UP - F(0, 0.36) * F(0, 0.36)[1]), 9.0, 13, W.BLUE); w.part = "pipe of the tap"
    for m in range(5): w.ring(Z * (-520 - 90 * m), Z, 170, 82, 24, 26, GOLD if m % 2 else RUBY)
    w.part = "tap"; shell(w, lambda d: None if d[2] < -0.93 else GOLD, 23, 484.0, 70)


def crab(w, h, f, k, t, nm):
    f = W.unit(np.array([f[0], 0.10, f[2]], float)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of a crab"
    for e in (-1, 1): w.ring(h + (s * 27 * e + u * 78 + f * 20) * k, f, 17 * k, 13 * k, 11 * k, max(6, int(7 * k)), W.BLUE); w.plate(h + (s * 27 * e + u * 78 + f * 26) * k, f, u, (11 * k, 10, 11 * k), RUBY if t != RUBY else JADE)
    w.part = nm; [w.ring(h + u * y * k, u, r * k, 19 * k, 14, max(8, int(r * k / 6)), t) for r, y in ((44, -30), (68, -10), (68, 12), (44, 32))]
    for e in (-1, 1):
        w.rod([h + (s * 25 * e + u * 42 + f * 18) * k, h + (s * 27 * e + u * 62 + f * 20) * k], 9 * k, 9 * k, 17 * k, t, normal=f)
        for m in range(3): w.rod([h + (s * e * 72 + f * (24 - 28 * m)) * k, h + (s * e * (116 + 5 * m) + f * (28 - 34 * m) + u * 24) * k, h + (s * e * (150 + 6 * m) + f * (30 - 40 * m) - u * 62) * k], 14 * k, 13 * k, 33 * k, t, normal=f)
        o = h + (s * e * 96 + f * 74 + u * 30) * k; w.rod([h + (s * e * 60 + f * 50) * k, o], 18 * k, 16 * k, 30 * k, t, normal=f); [w.rod([o + (s * 11 * i + u * 10) * k, o + (s * 28 * i + u * 36) * k, o + (s * 11 * i + u * 63) * k], 18 * k, 15 * k, 26 * k, t, normal=f) for i in (-1, 1)]
    return f, s, u


def others(w):
    h = np.array([350.0, -255.0, 665.0]); f, s, u = crab(w, h, (-0.36, 0, 0.93), 1.45, RUBY, "crab who reads"); w.part = "instructions"; c = h + f * 104 + u * 176 + s * 128; n = W.unit(f + UP * 0.35); v = W.unit(UP - n * n[1]); z = np.cross(v, n); w.plate(c, n, v, (180, 11, 122), W.BLUE); [w.plate(c + n * 12 + v * (28 - 24 * m) - z * (52 - 10 * (m % 2)), n, z, (8, 8, 52 + 10 * (m % 2)), JADE) for m in range(4)]; w.ring(c + n * 13 + z * 42, n, 27, 9, 11, 11, GOLD); w.plate(c + n * 13 + z * 42 + v * 34, n, z, (13, 10, 27), RUBY)
    r = np.random.default_rng(5)
    for q in range(9): a = 0.22 + 0.115 * q + (0.9 if q > 4 else 0); crab(w, np.array([math.cos(a) * (560 + 90 * (q % 2)), -490.0 - 14 * (q % 2), 60 + math.sin(a) * (590 + 60 * (q % 2))]), (-math.cos(a) * 0.5, 0, 0.8), 0.62, (GOLD, RUBY, JADE)[q % 3], "small crab")
    k = 1.25; h = np.array([-350.0, -205.0, 650.0]); f, s, u = look(w, h, (0.38, 0.02, 0.92), k, GOLD, JADE, "shut"); w.part = "nightcap"
    for m in range(6): w.ring(h + u * (60 + 25 * m) * k + s * 3.2 * m * m * k, W.unit(u + s * 0.12 * m), (56 - 9 * m) * k, 24 * k, 13, 15 - 2 * m, W.BLUE if m % 2 else RUBY)
    orb(w, h + u * 176 * k + s * 116 * k, 21, 9, W.BLUE, 11); w.part = "small man asleep"; coat(w, h, k, 5, W.BLUE, (42, 60, 70, 78, 84), JADE); [w.rod([h - UP * 270 + s * 42 * e + f * 30, h - UP * 285 + s * 44 * e + f * 150, h - UP * 350 + s * 44 * e + f * 176], 38, 32, 52, JADE, normal=f) for e in (-1, 1)]
    w.part = "armchair"
    for m in range(5): [w.plate(h - UP * (70 + 62 * m) - f * 122 + s * 58 * i, f, UP, (54, 34, 60), RUBY) for i in (-1.5, -0.5, 0.5, 1.5)]
    for e in (-1, 1): [w.plate(h - UP * 232 + s * 150 * e + f * (-86 + 56 * m), UP, f, (46, 40, 54), GOLD) for m in range(4)]; [w.plate(h - UP * 298 + s * 150 * e + f * (-86 + 56 * m), s, f, (88, 24, 54), RUBY) for m in range(4)]


def sea(w):
    w.part = "seal"
    for q, (x, y, z) in enumerate(((705.0, -330.0, 210.0), (-700.0, -340.0, 170.0), (760.0, -300.0, -120.0), (-770.0, -300.0, -160.0), (600.0, -350.0, -470.0))):
        f = W.unit(np.array([-x * 0.25, 0, 420.0])); s = np.cross(UP, f); o = np.array([x, y, z]); t = (JADE, W.BLUE)[q % 2]; w.part = "face of a seal"; h = o + UP * 170 + f * 30; [w.plate(h + f * 48 + s * 19 * e + UP * 9, f, UP, (15, 11, 17), RUBY) for e in (-1, 1)]; w.ring(h + f * 54 - UP * 12, f, 11, 18, 13, 7, GOLD); [w.rod([h + f * 52 - UP * (18 + 6 * i) + s * 14 * e, h + f * 60 - UP * (20 + 14 * i) + s * 66 * e], 5, 5, 26, W.BLUE if t == JADE else GOLD, normal=f) for e in (-1, 1) for i in (0, 1)]
        w.part = "seal"; orb(w, h, 44, 18, t, 12)
        for m in range(9): a = m / 8; w.ring(o + UP * (130 - 200 * a ** 0.8) - f * (180 * a ** 2.2), W.unit(UP * (1 - a * 0.8) + f * a), (40, 52, 64, 72, 76, 72, 60, 44, 26)[m], 25, 16, (10, 12, 14, 15, 15, 14, 12, 10, 7)[m], t)
        for e in (-1, 1): w.rod([o + s * 66 * e + UP * 24, o + s * 118 * e - UP * 40 + f * 34, o + s * 146 * e - UP * 84 + f * 62], 34, 13, 40, t, normal=f)
    w.part = "filing cabinet"
    for q, (x, y, z, a) in enumerate(((560.0, -120.0, -640.0, 0.3), (-620.0, -60.0, -560.0, -0.35), (-820.0, 60.0, 190.0, 0.25))):
        o = np.array([x, y, z]); u = W.unit(UP + X * a); s = W.unit(np.cross(u, Z)); f = np.cross(s, u)
        if f[2] < 0: f = -f
        for m in range(4): c = o + u * (105 - 70 * m); w.plate(c + f * 44, f, s, (66, 12, 100), GOLD if m % 2 else RUBY); w.plate(c + f * 56, f, s, (9, 11, 36), W.BLUE); [w.plate(c + s * 54 * e, s, u, (84, 11, 66), JADE) for e in (-1, 1)]
    w.part = "great wave"
    for q, p, n in back(890.0, 21, 0.90, 2.10):
        s = np.cross(UP, n); H = 230 + 80 * math.sin(q * 1.7); y0 = -470; P = [p + UP * (y0 + H * t) + n * (-46 + 95 * t * t) for t in np.linspace(0, 1, 6)]; c = P[-1] + n * 62; P += [c + UP * 62 * math.sin(a) - n * 62 * math.cos(a) for a in (0.7, 1.4, 2.1, 2.9, 3.7)]
        for i, (a, b) in enumerate(zip(P, P[1:])): g = W.unit(b - a); w.plate((a + b) / 2, np.cross(g, s), g, (122, 15, np.linalg.norm(b - a) * 0.94), W.BLUE if i > 6 else (JADE, JADE, RUBY)[(q + i) % 3])
    w.part = "floor that is the sea"
    for m in range(9):
        R = 60 + 104 * m; n = max(6, int(2 * math.pi * R / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; y = GROUND - 2 + 20 * math.sin(m * 1.9 + 3 * a); p = np.array([R * math.cos(a), y, R * math.sin(a)]); d = np.array([math.cos(a), 0, math.sin(a)])
            if np.linalg.norm(p) < 1040: w.plate(p, W.unit(UP - d * 0.22 * math.cos(m * 1.9 + 3 * a)), np.cross(UP, d), (96, 13, 2 * math.pi * R / n - 7), (JADE, W.BLUE, RUBY)[(m + q // 3) % 3])


def build(w):
    tap(w)
    others(w)
    sea(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "name on the tap", "handle of the tap", "spout of the tap", "water from the tap", "band of the tap", "pipe of the tap", "tap", "instructions", "eye of a crab", "crab who reads", "small crab", "nightcap", "small man asleep", "armchair", "face of a seal", "seal", "filing cabinet", "great wave", "floor that is the sea")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Splash", "membrane": "Holdthereins", "cytoplasm": ("Bubbles", "clumps"), "sky": "Inthecurl"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Otter", "element": "Mass", "count": 3},
    {"species": "Pelican", "element": "Time", "count": 3},
    {"species": "Pike", "element": "Charge", "count": 4},
    {"species": "Penguin", "element": "Space", "count": 3},
]
HIVES = []
