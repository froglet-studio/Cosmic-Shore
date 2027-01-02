"""The barn, on the fourth day, with the lights left on."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "hasnotblinked"
SEED = 5675
NAME = "Neither of Them Has Blinked"
DESCRIPTION = "The core is an owl who is in a staring contest. She has been the champion of the whole valley since she was an egg. Her eyes have gone rather dry. The other one is a goldfish, and he is in a bowl on a box, and he looks as fresh as he did on Tuesday. Nobody has liked to tell her that he has not got any eyelids. The stork who holds the watch found it out on the first night, in a book, and he has not slept since. The mouse has brought her drops, and a sandwich, and is holding up a very small flannel. The bats sold out of seats by Thursday. The goldfish has got a memory of about a minute, so every time that he comes round to the front of the bowl there is an owl, and it is a wonderful surprise."
ORIGIN = {
    "maker": "the owl",
    "today": "who is not going to be the first to look away",
    "needs": "an owl with enormous dry eyes, tufts and a sharp beak, a goldfish in a round bowl on a box, a stork with a stopwatch and a whistle, a mouse with a flannel and a bottle of drops, a board with the number of the day on it, rows of small faces on the beams, lamps, bales of straw and the barn floor",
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


def owl(w):
    w.part = "eye of the owl"
    for e in (-1, 1): d = F(0.345 * e, 0.13); disc(w, 0.345 * e, 0.13, ((150, 28, GOLD), (118, 26, W.BLUE), (88, 26, W.BLUE), (60, 24, JADE), (26, 24, RUBY)), 518); [w.plate(d * 536 + W.unit(X * math.cos(a) + UP * math.sin(a)) * 100 + W.unit(X * math.cos(a + 0.1) + UP * math.sin(a + 0.1)) * 0, d, W.unit(X * math.cos(a + 0.35) + UP * math.sin(a + 0.35)), (6, 8, 36), RUBY) for a in 2 * math.pi * np.arange(11) / 11]
    w.part = "beak of the owl"; d = F(0, -0.16); u = W.unit(np.cross(d, X)); u = u if u[1] > 0 else -u; [w.ring(d * (530 + 25 * m) - u * (4 + 9 * m * m), W.unit(d - u * (0.2 + 0.3 * m)), 66 - 12 * m, 30, 24, 18 - 3 * m, GOLD) for m in range(5)]
    w.part = "brow of the owl"; [lay(w, [(0.05 * e, 0.40), (0.20 * e, 0.58), (0.42 * e, 0.68)], 34, RUBY, 520) for e in (-1, 1)]
    w.part = "tuft of the owl"; [[w.plate(np.array([e * (250 + 32 * m) + 46 * v * (1 - 0.13 * m), 440.0 + 48 * m, 60.0]), W.unit(Z), W.unit(UP + X * e * 0.62), (42 - 5 * m, 26, 48), RUBY if v == 0 else GOLD) for m in range(6) for v in (-1, 0, 1)] for e in (-1, 1)]
    w.part = "feather of the owl"; [lay(w, [(x - 0.06, y + 0.04), (x, y - 0.02), (x + 0.06, y + 0.04)], 13, GOLD, 508) for j, y in enumerate((-0.42, -0.54, -0.66, -0.78)) for x in np.linspace(-0.36 + 0.03 * j, 0.36 - 0.03 * j, 6 - j % 2) if x * x + y * y < 0.8]
    w.part = "owl"; shell(w, lambda d: W.BLUE if d[1] < -0.34 and d[2] > 0.3 else RUBY, 25, 482.0, 60)


def rest(w):
    c = np.array([0.0, -420.0, 720.0]); w.part = "goldfish"; f = W.unit(np.array([-0.35, 0.12, -0.93])); f = W.unit(np.array([0.93, 0.05, 0.35])); q = np.cross(UP, f); [w.ring(c + f * z, f, R, 21, 12, max(7, int(R / 3.4)), GOLD if i % 2 else RUBY) for i, (z, R) in enumerate(((-34, 15), (-12, 30), (12, 36), (36, 30), (54, 17)))]; [w.plate(c - f * (54 + 18 * m) + UP * v * (10 + 14 * m), q, W.unit(-f + UP * 0.6 * v), (19, 8, 22), RUBY) for m in range(2) for v in (-1, 1)]; [(w.ring(c + f * 38 + q * 31 * v + UP * 10, q * v, 14, 12, 10, 8, W.BLUE)) for v in (-1, 1)]
    w.part = "bowl"; R = 128.0
    for m in range(9): b = 0.45 + 0.265 * m; n_ = max(8, int(2 * math.pi * R * math.sin(b) / 44)); [w.plate(c + np.array([math.sin(b) * math.cos(a), math.cos(b), math.sin(b) * math.sin(a)]) * R, np.array([math.sin(b) * math.cos(a), math.cos(b), math.sin(b) * math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)]), (5, 6, 2 * math.pi * R * math.sin(b) / n_ * 0.94), W.BLUE if m != 2 else JADE) for a in 2 * math.pi * np.arange(n_) / n_]
    w.ring(c + UP * 122, UP, 66, 13, 17, 18, W.BLUE); w.part = "box under the bowl"; [w.plate(np.array([44.0 * i, -580.0 + 0, 720.0 + 88 * v]), Z, UP, (40, 18, 44), GOLD if i % 2 else JADE) for i in range(-2, 3) for v in (1,)]; [w.plate(np.array([44.0 * i, -556.0, 690.0 + 60 * j]), UP, Z, (41, 14, 56), GOLD) for i in range(-2, 3) for j in (0, 1)]
    h = np.array([358.0, -150.0, 655.0]); f = W.unit(np.array([-0.40, 0.10, 0.91])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "tired eye of the stork"; [(w.ring(h + f * 66 + s * 36 * e + u * 16, f, 25, 16, 17, 12, W.BLUE), w.plate(h + f * 76 + s * 36 * e + u * 10, f, u, (13, 13, 14), RUBY), w.plate(h + f * 78 + s * 36 * e + u * 30, f, s, (18, 13, 52), JADE), w.plate(h + f * 64 + s * 38 * e - u * 18, f, s, (9, 12, 34), RUBY)) for e in (-1, 1)]; w.part = "beak of the stork"; [w.ring(h + f * (80 + 31 * m) - u * (24 + 14 * m), W.unit(f - u * 0.45), 26 - 4.2 * m, 31, 15, 10 - m, RUBY) for m in range(6)]
    w.part = "referee's cap"; [w.ring(h + u * (46 + 21 * m), u, (62, 56, 26)[m], 20, 20 if m < 2 else 44, (17, 16, 9)[m], JADE if m % 2 else W.BLUE) for m in range(3)]; w.part = "stork"; orb(w, h, 63, 30, W.BLUE, 14); [w.ring(h - UP * (72 + 26 * m) - g0 * 6 * m, UP, 33, 24, 16, 10, W.BLUE) for m in range(4)]; w.part = "striped shirt of the stork"; [w.ring(h - UP * (182 + 28 * m) - g0 * (22 + 6 * m), UP, (62, 86, 98, 102, 98, 86, 66)[m], 26, 20, (14, 18, 20, 21, 20, 18, 14)[m], W.BLUE if m % 2 else RUBY) for m in range(7)]
    w.part = "wing of the stork"; a = h - UP * 214 + s * 104; w.rod([a, a - UP * 34 + g0 * 70, h - UP * 196 + g0 * 156 + s * 40], 36, 15, 40, W.BLUE, normal=UP); [w.rod([h - UP * (208 + 28 * i) - s * 122 + g0 * 30, h - UP * (250 + 28 * i) - s * 134 - g0 * 40, h - UP * (300 + 28 * i) - s * 100 - g0 * 110], 22, 13, 44, JADE if i == 2 else W.BLUE, normal=s) for i in range(3)]; w.part = "stopwatch"; c = h - UP * 170 + g0 * 178 + s * 26; w.ring(c, g0, 52, 20, 17, 17, GOLD); w.ring(c - g0 * 4, g0, 22, 9, 42, 9, W.BLUE); w.plate(c + g0 * 10 + UP * 16, g0, UP, (8, 9, 34), RUBY); w.ring(c + UP * 66, UP, 9, 16, 9, 6, GOLD); w.part = "whistle"; w.ring(h - UP * 176 + g0 * 34 - s * 36, s, 17, 24, 11, 9, JADE)
    h = np.array([-352.0, -262.0, 685.0]); f = W.unit(np.array([0.40, 0.42, 0.81])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the mouse"; [(w.ring(h + f * 60 + s * 34 * e + u * 20, f, 24, 16, 17, 12, W.BLUE), w.ring(h + f * 68 + s * 33 * e + u * 22, f, 9, 14, 11, 6, RUBY)) for e in (-1, 1)]; w.part = "nose of the mouse"; [w.ring(h + f * (72 + 19 * m) - u * 14, f, 30 - 8 * m, 19, 15, 10 - 2 * m, W.BLUE if m < 2 else RUBY) for m in range(3)]; w.part = "ear of the mouse"; [[w.ring(h + u * 70 + s * e * 70, W.unit(f + s * e * 0.15), 56 - 27 * m, 18, 26, 16 - 6 * m, RUBY if m else JADE) for m in range(2)] for e in (-1, 1)]; w.part = "mouse"; orb(w, h, 62, 30, JADE, 14); [w.ring(h - UP * (76 + 26 * m) - g0 * 6 * m, UP, (56, 74, 84, 88, 84, 70)[m], 24, 19, (15, 17, 19, 20, 19, 16)[m], GOLD if m in (1, 2, 3) else JADE) for m in range(6)]
    w.part = "arm of the mouse"; a = h - UP * 104 + s * 78; w.rod([a, a + s * 34 + UP * 50 + g0 * 40, a + s * 24 + UP * 150 + g0 * 70], 24, 24, 36, JADE, normal=g0); w.rod([h - UP * 110 - s * 78, h - UP * 150 - s * 80 + g0 * 60, h - UP * 134 - s * 40 + g0 * 112], 24, 24, 36, JADE, normal=UP); w.part = "very small flannel"; b = a + s * 24 + UP * 158 + g0 * 78; [w.plate(b + s * (-22 + 33 * i) + UP * (20 - 33 * j) + g0 * 5 * math.sin(i * 2 + j), W.unit(g0 + s * 0.15 * i), UP, (31, 9, 31), RUBY if (i + j) % 2 else W.BLUE) for i in range(3) for j in range(3)]; w.part = "bottle of drops"; b = h - UP * 122 - s * 34 + g0 * 134; [w.ring(b + UP * 22 * m, UP, (20, 20, 11)[m], 20, 11, (9, 9, 6)[m], JADE if m < 2 else GOLD) for m in range(3)]


def barn(w):
    c = np.array([715.0, 360.0, 60.0]); n = W.unit(np.array([-0.42, -0.05, 0.9])); s = W.unit(np.cross(UP, n)); u = np.cross(n, s); w.part = "day"; write_(w, "DAY 4", c + n * 20, n, u, 8.6, 13, GOLD); w.part = "board with the day on it"; [w.plate(c + s * 58 * i + u * 62 * j, n, s, (58, 14, 54), RUBY if abs(i) < 3 and j == 0 else JADE) for i in range(-2, 3) for j in (-1, 0, 1)]
    c = np.array([-725.0, 400.0, 60.0]); w.part = "lamp of the barn"
    for x, y, z in ((-690.0, 430.0, 90.0), (-850.0, 330.0, 60.0)): b = np.array([x, y, z]); w.rod([b + UP * 200, b + UP * 70], 9, 9, 42, W.BLUE, normal=Z); [w.ring(b + UP * (56 - 26 * m), UP, 26 + 22 * m, 27, 14, 9 + 5 * m, RUBY) for m in range(3)]; orb(w, b - UP * 34, 27, 14, GOLD, 10)
    r = np.random.default_rng(6); w.part = "eye in the crowd"; B = []
    for q, p, n in back(870.0, 30, 0.95, 2.05):
        for j in range(4):
            b = p + UP * (-330 + 160 * j); s = np.cross(UP, n)
            if np.linalg.norm(b + UP * 90) > 1000: continue
            B.append((b, n, s, q, j)); t = (JADE, RUBY, GOLD, W.BLUE)[r.integers(4)]; o = b + UP * 44 + n * 30; w.part = "eye in the crowd"; [w.ring(o + n * 36 + s * 15 * e + UP * 8, n, 13, 10, 11, 8, W.BLUE if t != W.BLUE else RUBY) for e in (-1, 1)]; w.part = "somebody in the crowd"; w.ring(o, n, 25, 34, 20, 11, t); w.ring(o + n * 20, n, 9, 14, 24, 7, t); [w.plate(o + UP * 46 + s * 20 * e, n, W.unit(UP + s * 0.4 * e), (17, 11, 30), t) for e in (-1, 1)]
    w.part = "beam of the barn"; [w.plate(b + n * 16 - UP * 8, UP, s, (64, 20, 88), GOLD) for b, n, s, q, j in B]; w.part = "wall of the barn"; [w.plate(b - n * 34 + UP * 72, n, UP, (84, 10, 146), JADE if q % 2 else W.BLUE) for b, n, s, q, j in B]
    w.part = "bale of straw"; [[w.plate(np.array([e * x, y, z]) + np.array([-34.0 + 34 * i, 0, 44.0]), Z, UP, (31, 15, 74), RUBY if i == 1 else GOLD) for i in range(3)] + [w.plate(np.array([e * x, y + 44, z - 10]), UP, X, (76, 14, 100), GOLD)] for e in (-1, 1) for x, y, z in ((600.0, -545.0, 460.0), (720.0, -545.0, 330.0), (660.0, -450.0, 390.0))]
    w.part = "floor of the barn"; ground(w, lambda m, q: GOLD if q % 4 == 0 else JADE if (q + m) % 2 else W.BLUE)


def build(w):
    owl(w)
    rest(w)
    barn(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the owl", "beak of the owl", "brow of the owl", "tuft of the owl", "feather of the owl", "owl", "goldfish", "bowl", "box under the bowl", "tired eye of the stork", "beak of the stork", "whistle", "referee's cap", "stopwatch", "stork", "striped shirt of the stork", "wing of the stork", "eye of the mouse", "nose of the mouse", "ear of the mouse", "mouse", "very small flannel", "bottle of drops", "arm of the mouse", "day", "board with the day on it", "lamp of the barn", "eye in the crowd", "somebody in the crowd", "beam of the barn", "bale of straw", "wall of the barn", "floor of the barn")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Clutch", "membrane": "Watchers", "cytoplasm": ("Bubbles", "rays"), "sky": "Vigil"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
