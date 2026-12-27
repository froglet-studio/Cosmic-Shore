"""The hen house at the bottom of the orchard, on the straw, first thing."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "notoneofours"
SEED = 5619
NAME = "That Is Not One of Ours"
DESCRIPTION = "The core is an egg. It is nine feet high, and it is warm, and none of them can remember laying it, and Doris has been asked twice. They have drawn up a rota. They take it in turns to sit on it, two hours each, with a ladder. The cockerel has said that it is nothing to do with him, and he has said it to everybody. Last night it knocked. One of the hens knocked back, to be polite. There is a crack in it this morning, about as long as a broom, and there is an eye in the crack, a big yellow one, and it is looking at Doris, and she has gone all soft. She has begun to knit something. She has had to guess at the number of legs. The fox came by at six and put his head round the door, and he looked at the egg, and he said that he was sorry, he must have got the wrong house."
ORIGIN = {
    "maker": "Doris",
    "today": "who has had to guess at the number of legs",
    "needs": "an egg with speckles that is bigger than the hen house was made for, a yellow eye looking out through a crack in it, a hen in spectacles knitting something with six legs, a hen with a clip board, nine more hens on two perches, a cockerel, a ladder, a great nest of straw, nest boxes, a lamp and walls of planks",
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


def hen(w, c, f, k, t, name, comb=RUBY, wing=GOLD):
    """A hen that sits, c the middle of her head."""
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g = W.unit(np.array([f[0], 0, f[2]]))
    w.part = "eye of a hen"
    for e in (-1, 1): w.ring(c + (f * 28 + s * 24 * e + u * 8) * k, W.unit(f + s * 0.55 * e), 11 * k, 11, 8 * k, 9, W.BLUE if t != W.BLUE else JADE); w.plate(c + (f * 31 + s * 26 * e + u * 8) * k, W.unit(f + s * 0.55 * e), u, (8 * k, 9, 8 * k), RUBY)
    w.part = "beak of a hen"
    for m in range(3): w.plate(c + (f * (40 + 12 * m) - u * (4 + 3 * m)) * k, f, s, ((17 - 4 * m) * k, 13 * k, (22 - 6 * m) * k), GOLD if t != GOLD else JADE)
    w.part = "comb of a hen"
    for m in range(4): w.plate(c + (u * (44 - 2 * m * m + 4 * m) + f * (18 - 15 * m)) * k, s, u, (13 * k, 12 * k, (26 + 6 * (m % 2)) * k), comb)
    for e in (-1, 1): w.plate(c + (f * 36 + s * 9 * e - u * 28) * k, f, u, (13 * k, 11, 24 * k), comb)
    w.part = name; orb(w, c, 35 * k, 16, t, 9)
    for m, (r, z) in enumerate(((34, 0), (44, 6), (62, 14), (78, 20), (86, 24), (84, 26), (70, 26))): w.ring(c - UP * (42 + 27 * m) * k - g * z * k, UP, r * k, 25 * k, 16, max(9, int(r * k * 6.3 / 34)), t)
    w.part = "wing of a hen"
    for e in (-1, 1):
        for m in range(3):
            for q in range(4): w.plate(c + (s * e * (108 - 3 * m - 5 * abs(q - 1)) - UP * (112 + 28 * m) + g * (24 - 36 * q)) * k, W.unit(s * e + g * 0.1), W.unit(-g + UP * 0.25), (26 * k, 11, 35 * k), wing)
    w.part = "tail of a hen"
    for m in range(5): a = (m - 2) * 0.30; o = W.unit(-g * 0.75 + UP * 0.8 + s * math.sin(a)); w.rod([c - UP * 130 * k - g * 118 * k + o * r * k for r in (0, 44, 88, 120)], 24 * k, 11, 38 * k, wing if m % 2 else t, normal=g)


def egg(w):
    w.part = "eye in the crack"; d = F(-0.10, 0.16)
    disc(w, -0.10, 0.16, ((118, 26, GOLD), (90, 32, GOLD), (60, 28, GOLD)), 516); s = W.unit(np.cross(UP, d)); u = np.cross(d, s)
    for m in range(-4, 5): w.plate(d * 530 + u * 21 * m, d, u, (46 - 1.9 * m * m, 13, 20), RUBY)
    w.ring(d * 545 + u * 44 + s * 38, d, 12, 12, 11, 7, W.BLUE); w.part = "crack in the egg"
    def edge(x, sgn): return 0.16 + sgn * (0.36 - 0.30 * min(1.0, abs(x + 0.10) / 0.85)) + 0.05 * (1 if int(round((x + 2) / 0.10)) % 2 else -1)
    for sgn in (-1, 1): lay(w, [(x, edge(x, sgn)) for x in np.arange(-0.95, 0.76, 0.10)], 25, JADE, 512)
    for x, y in ((0.75, 0.16), (-0.95, 0.16)): lay(w, [(x + (0.12 * q if x > 0 else -0.12 * q), y + (0.07 if q % 2 else -0.05)) for q in range(5)], 14, JADE, 510)
    w.part = "dark inside the egg"
    for d2 in W.fibonacci(900):
        x, y = math.atan2(d2[0], d2[2]), math.asin(d2[1])
        if d2[2] > 0 and -0.93 < x < 0.73 and edge(x, -1) + 0.03 < y < edge(x, 1) - 0.03: w.plate(d2 * 484, d2, W.unit(np.cross(d2, UP)), (56, 11, 56), RUBY)
    w.part = "speckle on the egg"; r = np.random.default_rng(9)
    for q in range(74):
        v = W.unit(r.normal(0, 1, 3)); x, y = math.atan2(v[0], v[2]), math.asin(v[1])
        if v[2] > 0 and -1.1 < x < 0.9 and -0.32 < y < 0.62: continue
        R = 484 + 130 * max(0, v[1]) ** 2.2; k = r.uniform(14, 34); w.ring(v * (R + 20), v, k, 12, k * 0.8, 8, (JADE, GOLD)[q % 2])
    w.part = "shell of the egg"
    for m in range(24):
        v = math.pi * (m + 0.5) / 24; R = 486 + 130 * max(0, math.cos(v)) ** 2.2; rr = R * math.sin(v); n = max(6, int(2 * math.pi * rr / 68))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d2 = np.array([math.cos(a) * math.sin(v), math.cos(v), math.sin(a) * math.sin(v)]); x, y = math.atan2(d2[0], d2[2]), math.asin(d2[1])
            if d2[2] > 0 and -0.95 < x < 0.75 and edge(x, -1) - 0.02 < y < edge(x, 1) + 0.02: continue
            w.plate(d2 * R, W.unit(d2 - UP * 0.25 * max(0, d2[1]) * (1 - d2[1])), UP, (2 * math.pi * rr / n - 3, 13, math.pi * R / 24 - 2), W.BLUE)


def hens(w):
    hen(w, np.array([350.0, -165.0, 650.0]), (-0.40, 0.16, 0.9), 1.6, GOLD, "Doris", RUBY, JADE)
    h = np.array([350.0, -165.0, 650.0]); f = W.unit(np.array([-0.40, 0.16, 0.9])); s = W.unit(np.cross(UP, f)); w.part = "spectacles of Doris"
    for e in (-1, 1): w.ring(h + f * 66 + s * 36 * e + UP * 14, W.unit(f + s * 0.3 * e), 28, 10, 7, 13, JADE)
    w.part = "knitting"; o = h + f * 150 - s * 60 - UP * 150
    for e in (-1, 1): w.rod([o + s * 110 * e + UP * 70, o - s * 14 * e - UP * 6], 9, 9, 60, W.BLUE, normal=f)
    for i in range(4):
        for m in range(3): w.plate(o + s * (24 * i - 36) - UP * (30 + 24 * m), f, UP, (22, 11, 22), RUBY if m % 2 else W.BLUE)
    for i in range(6): 
        for m in range(2): w.plate(o + s * (19 * i - 48) - UP * (104 + 22 * m), f, UP, (12, 11, 20), RUBY if m % 2 else W.BLUE)
    hen(w, np.array([-350.0, -165.0, 650.0]), (0.40, 0.12, 0.9), 1.6, JADE, "hen with the rota", RUBY, GOLD)
    h = np.array([-350.0, -165.0, 650.0]); f = W.unit(np.array([0.30, 0.1, 0.95])); s = W.unit(np.cross(UP, f)); w.part = "rota"; o = h + f * 138 + s * 74 - UP * 160; w.plate(o, f, UP, (110, 11, 140), W.BLUE); w.plate(o + UP * 72 + f * 9, f, s, (17, 13, 46), GOLD)
    for m in range(5):
        for i in range(3): w.plate(o + f * 10 + UP * (44 - 22 * m) + s * (30 * i - 30), f, s, (12, 8, 24), (RUBY, JADE)[(m * 2 + i) % 3 == 0])


def house(w):
    w.part = "straw of the nest"; r = np.random.default_rng(6)
    for q in range(330):
        a = r.uniform(0, 2 * math.pi); R = r.uniform(530, 700); y = -575 + r.uniform(0, 1) * 200 * (1 - abs(R - 610) / 130); p = np.array([R * math.cos(a), y, R * math.sin(a)])
        if p[2] > 430 and abs(p[0]) > 180: continue
        t = W.unit(np.array([-math.sin(a), 0, math.cos(a)]) + r.normal(0, 0.42, 3)); w.plate(p, W.unit(np.cross(t, r.normal(0, 1, 3))), t, (12, 10, r.uniform(90, 170)), GOLD if q % 5 else JADE)
    w.part = "ladder against the egg"
    for e in (-1, 1): w.rod([np.array([700.0, -560 + 0 * e, 60 + 44 * e]), np.array([505.0, 330.0, 40 + 40 * e])], 18, 18, 74, JADE, normal=X)
    for m in range(13): t = (m + 0.5) / 13; w.plate(np.array([700 - 195 * t, -560 + 890 * t, 60 - 20 * t]), X, Z, (14, 20, 76), JADE)
    for k, (y, R) in enumerate(((60.0, 760), (330.0, 800))):
        w.part = "perch"; P = [np.array([R * math.cos(a), y - 235 * 0.78, R * math.sin(a)]) for a in np.linspace(math.pi * 1.0, math.pi * 2.0, 25)]
        for a1, b1 in zip(P, P[1:]): w.plate((a1 + b1) / 2, UP, W.unit(b1 - a1), (28, 22, np.linalg.norm(b1 - a1) * 0.95), RUBY)
        for q in range(5 if k == 0 else 5):
            a = math.pi * ((1.04 if k == 0 else 1.10) + (0.92 if k == 0 else 0.80) * q / 4); d = np.array([math.cos(a), 0, math.sin(a)])
            if (k, q) == (1, 1):
                hen(w, d * R + UP * (y + 30), -d + X * 0.2, 0.98, RUBY, "cockerel", GOLD, JADE); w.part = "tail of the cockerel"
                for m in range(7): b = 0.5 + 0.24 * m; o = -X * math.cos(b) + UP * math.sin(b); c0 = d * R + UP * (y - 70); w.rod([c0 + o * z - UP * 0.0012 * z * z for z in (70, 120, 170, 215)], 17, 10, 40, (GOLD, JADE)[m % 2], normal=d)
            else: hen(w, d * R + UP * y, W.unit(-d * 0.8 + Z * 0.5), 0.78, (W.BLUE, GOLD, JADE)[(q + k) % 3], "hen on the perch", RUBY, (JADE, RUBY, GOLD)[(q + k) % 3])
    w.part = "nest box"
    for q in range(7):
        a = math.pi * (1.02 + 0.96 * q / 6); d = np.array([math.cos(a), 0, math.sin(a)]); s = np.cross(UP, d); c = d * 890 - UP * 440
        for e in (-1, 1): w.plate(c + s * 84 * e - d * 30, s, UP, (110, 14, 150), JADE); w.plate(c + UP * 80 * e - d * 30, UP, s, (110, 14, 152), JADE)
        for m in range(5): w.plate(c - UP * 58 - d * 70 + s * 34 * (m - 2), -d, W.unit(s + UP * (0.5 if m % 2 else -0.5)), (10, 9, 60), GOLD)
    w.part = "plank of the wall"
    for q, p, n in back(958.0, 46, 0.92, 2.08):
        for m in range(5):
            c = p + UP * (-470 + 205 * m)
            if np.linalg.norm(c) < 1030 and (q % 9 != 4 or m != 3): w.plate(c, n, UP, (62, 14, 200), (RUBY, W.BLUE, RUBY, JADE)[(q + m) % 4] if q % 2 else W.BLUE)
    w.part = "lamp of the hen house"; c = np.array([-560.0, 520.0, 160.0]); w.rod([c + UP * 60, c + UP * 230], 9, 9, 50, W.BLUE, normal=X); w.ring(c + UP * 44, UP, 40, 26, 28, 12, GOLD); w.ring(c + UP * 16, UP, 78, 24, 34, 16, GOLD); orb(w, c - UP * 26, 36, 14, W.BLUE, 9)
    w.part = "floor of boards"; ground(w, lambda m, q: (JADE, RUBY)[(q + m) % 2])


def build(w):
    egg(w)
    hens(w)
    house(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye in the crack", "crack in the egg", "speckle on the egg", "shell of the egg", "dark inside the egg", "spectacles of Doris", "knitting", "eye of a hen", "beak of a hen", "comb of a hen", "Doris", "rota", "hen with the rota", "wing of a hen", "tail of a hen", "ladder against the egg", "cockerel", "tail of the cockerel", "hen on the perch", "perch", "straw of the nest", "nest box", "plank of the wall", "lamp of the hen house", "floor of boards")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Nest", "membrane": "Onetopofanother", "cytoplasm": ("Northbyabit", "rings"), "sky": "Walkinghouses"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Gallus", "element": "Mass", "count": 3},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
