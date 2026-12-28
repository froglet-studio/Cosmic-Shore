"""A larder in a hollow tree, on the morning after."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "hearaboutmice"
SEED = 5643
NAME = "You Do Hear About Mice"
DESCRIPTION = "The core is his stomach. It was the whole of the winter, for eleven squirrels, and it was going to last until March, and he has had it in the one night. He is a bear. He has jam down his front. He says that it was like that when he came in. Nobody has raised a voice. The one with the clipboard has walked all the way round him, and it took her some time, and she has written down mice, and shown it to him, and he has nodded, slowly, and said that you do hear about mice. There are two mice in the doorway with a small suitcase, holding their hats. They have only this minute got here. They came about the room."
ORIGIN = {
    "maker": "his stomach",
    "today": "which has got the whole of the winter in it",
    "needs": "a bear sitting down whose great round stomach is the core, with jam and crumbs on it, his head with a guilty face, two feet sticking out, two paws folded, a squirrel in glasses with a clipboard that says MICE, a mouse with a suitcase and a hat, nine squirrels standing on the shelves, five rows of empty jars and bowls, a honey pot on its side and a floor of boards",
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


def squirrel(w, c, f, k, t, nm):
    f = W.unit(np.array([f[0], 0, f[2]], float)); s = np.cross(UP, f); w.part = "eye of a squirrel"; [w.plate(c + (f * 27 + s * 11 * e + UP * 5) * k, f, UP, (9 * k, 10, 10 * k), RUBY if t != RUBY else W.BLUE) for e in (-1, 1)]; w.part = nm; orb(w, c, 26 * k, 12, t, 10); [w.plate(c + (s * 15 * e + UP * 34) * k, f, UP, (11 * k, 9, 19 * k), t) for e in (-1, 1)]; [w.ring(c - UP * (32 + 19 * m) * k, UP, (24, 29, 30)[m] * k, 17 * k, 12, 9, t if m != 1 else W.BLUE if t != W.BLUE else GOLD) for m in range(3)]
    w.part = "tail of a squirrel"; P = [c + (s * x - f * 34 + UP * y) * k for x, y in ((24, -76), (56, -62), (68, -26), (58, 12), (38, 34))]; w.rod(P, 32 * k, 14, 30 * k, t, normal=f)


def bear(w):
    w.part = "jam"
    for q, (x, y, L) in enumerate(((-0.02, 0.52, 7), (0.17, 0.56, 4), (-0.21, 0.55, 5), (0.36, 0.50, 2), (-0.38, 0.48, 3))): [w.plate(F(x, y - 0.075 * m) * 512, F(x, y - 0.075 * m), UP, ((62, 50, 42, 36, 34, 38, 46)[m], 17, 36), RUBY) for m in range(L)]
    r = np.random.default_rng(4); w.part = "crumb"; [w.plate(F(x, y) * 509, F(x, y), W.unit(UP + X * r.uniform(-1, 1)), (18, 15, 22), GOLD) for x, y in zip(r.uniform(-0.6, 0.6, 26), r.uniform(-0.55, 0.2, 26))]
    w.part = "button that has gone"; d = F(0, -0.22); [w.ring(d * 511, d, r2, 15, b, k, JADE) for r2, b, k in ((34, 14, 11),)]
    w.part = "stomach"; shell(w, lambda d: W.BLUE if d[2] > 0.52 and d[1] < 0.72 else GOLD, 23, 484.0, 68)
    h = np.array([0.0, 588.0, 215.0]); f = W.unit(np.array([0.0, -0.30, 0.95])); s = X; u = W.unit(np.cross(f, s)); u = u if u[1] > 0 else -u; w.part = "eye of the bear"
    for e in (-1, 1): [w.ring(h + f * 123.2 + s * 48.4 * e + u * 26.5, f, r2, 16, b, k, t) for r2, b, k, t in ((27, 16, 12, W.BLUE),)]; w.plate(h + f * 127.9 + s * (48 * e + 8) + u * 31.2, f, u, (19, 15, 19), RUBY)
    w.part = "eyebrow of the bear"; [w.plate(h + f * 123.2 + s * 48.4 * e + u * 65.5, f, W.unit(s - u * 0.35 * e), (17, 15, 58), W.BLUE) for e in (-1, 1)]; w.part = "muzzle of the bear"; [w.ring(h + f * (118.6 + 17.9 * m) - u * 26.5, f, 50 - 8 * m, 17, 19, 17 - 2 * m, W.BLUE) for m in range(3)]; [w.plate(h + f * 173.2 - u * (12.5 + 13.3 * m), f, s, (15, 18, 50 - 18 * m), RUBY) for m in range(2)]; w.ring(h + f * 166.9 - u * 48.4, f, 15, 15, 12, 8, RUBY)
    w.part = "ear of the bear"; [w.ring(h + s * 99.8 * e + u * 92.0 - f * 7.8, f, r2, 24, b, k, t) for e in (-1, 1) for r2, b, k, t in ((42, 22, 12, GOLD), (19, 24, 7, RUBY))]; w.part = "head of the bear"; orb(w, h, 114, 74, GOLD, 15)
    w.part = "foot"
    for e in (-1, 1):
        c = np.array([255.0 * e, -470.0, 500.0]); n = W.unit(np.array([0.22 * e, 0.42, 0.88])); [w.ring(c + n * 26 * (m - 1), n, (84, 96, 90)[m], 24, 30, 20, GOLD) for m in range(3)]; w.ring(c + n * 34, n, 40, 15, 40, 9, RUBY); v = W.unit(UP - n * n[1]); z = np.cross(v, n); [w.ring(c + n * 34 + (v * math.cos(a) + z * math.sin(a)) * 76, n, 15, 15, 14, 7, RUBY) for a in (-0.9, -0.3, 0.3, 0.9)]
    w.part = "paw"
    for e in (-1, 1): P = [np.array(p) for p in ((400.0 * e, 420.0, 130.0), (545.0 * e, 250.0, 230.0), (520.0 * e, 60.0, 380.0), (330.0 * e, -40.0, 530.0))]; [[w.ring(a + (b - a) * (m + 0.5) / 3, W.unit(b - a), 60, np.linalg.norm(b - a) / 3 - 3, 18, 13, GOLD if m else JADE) for m in range(3)] for a, b in zip(P, P[1:])]; [w.rod([P[-1] + np.array([-10.0 * e, 30 - 30 * i, 30]), P[-1] + np.array([-70.0 * e, 20 - 30 * i, 74])], 25, 22, 34, GOLD, normal=Z) for i in range(3)]


def guests(w):
    h = np.array([355.0, -190.0, 660.0]); f = W.unit(np.array([-0.42, 0.18, 0.89])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "glasses of the squirrel"; [w.ring(h + f * 84 + s * 39 * e + u * 14, f, 37, 13, 11, 15, RUBY) for e in (-1, 1)]; w.part = "eye of a squirrel"; [w.ring(h + f * 74 + s * 38 * e + u * 13, f, 19, 15, 17, 9, W.BLUE) for e in (-1, 1)]; [w.plate(h + f * 80 + s * 37 * e + u * 11, f, u, (14, 13, 16), RUBY) for e in (-1, 1)]
    w.part = "nose of the squirrel"; [w.ring(h + f * (82 + 19 * m) - u * (27 + 3 * m), f, 32 - 9 * m, 18, 15, 10 - m, W.BLUE if m < 2 else RUBY) for m in range(3)]; [w.plate(h + f * 104 + s * 9 * e - u * 58, f, u, (15, 11, 22), W.BLUE) for e in (-1, 1)]; w.part = "squirrel with the clipboard"; orb(w, h, 74, 38, JADE, 13); [w.rod([h + s * 42 * e + u * 66, h + s * 56 * e + u * 108, h + s * 58 * e + u * 142], 28 , 15, 36, JADE, normal=f) for e in (-1, 1)]
    for m in range(10): R = (74, 88, 98, 106, 112, 116, 116, 112, 106, 98)[m]; [w.plate(h - UP * (86 + 33 * m) + d * R, d, UP, (2 * math.pi * R / 18 - 3, 18, 29), W.BLUE if d @ f > 0.62 else JADE) for d in (np.array([math.cos(a), 0, math.sin(a)]) for a in 2 * math.pi * np.arange(18) / 18)]
    w.part = "tail of the squirrel"; P = [h + s * x + UP * y - f * 60 for x, y in ((110, -350), (180, -300), (214, -200), (212, -90), (170, 0), (190, 80), (240, 96))]; [w.rod([p + s * 34 * i for p in P], 32, 20, 52, GOLD if i == 0 else JADE, normal=f) for i in (-1, 0, 1)]
    g = h - s * 74 - UP * 150 + f * 120; w.part = "clipboard"; n = W.unit(f + UP * 0.45); v = W.unit(UP - n * n[1]); z = np.cross(v, n); c = g + UP * 20; w.plate(c, n, v, (256, 12, 140), GOLD); write_(w, "MICE", c + n * 14 - v * 4, n, v, 8.0, 11, W.BLUE); w.plate(c + v * 78 + n * 6, n, z, (18, 18, 60), RUBY); w.part = "squirrel with the clipboard"; [w.rod([h + s * 84 * e - UP * 130, h + s * (110 if e > 0 else -130) - UP * 180 + f * 60, c + z * 98 * (-1 if e > 0 else 1) * 0 + s * 90 * e * 0.9 - UP * 40 + f * -10], 28, 22, 40, JADE, normal=f) for e in (1,)]
    k = 1.75; h = np.array([-355.0, -215.0, 665.0]); f = W.unit(np.array([0.40, 0.18, 0.90])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of the mouse"; [w.ring(h + (f * 44 + s * 21 * e + u * 9) * k, f, 20, 17, 17, 11, GOLD) for e in (-1, 1)]; [w.plate(h + (f * 47 + s * 21 * e + u * 8) * k, f, u, (14, 13, 16), RUBY) for e in (-1, 1)]; w.part = "nose of the mouse"; [w.ring(h + (f * (50 + 14 * m) - u * (12 + 3 * m)) * k, f, (22 - 6 * m) * k, 24, 16, 12 - 2 * m, W.BLUE if m < 2 else RUBY) for m in range(3)]
    w.part = "ear of the mouse"; [w.ring(h + (s * 54 * e + u * 48 - f * 4) * k, W.unit(f + s * 0.2 * e), r2 * k, 18, b * k, n2, t) for e in (-1, 1) for r2, b, n2, t in ((36, 16, 17, W.BLUE), (17, 17, 9, RUBY))]; w.part = "mouse about the room"; orb(w, h, 46 * k, 40, W.BLUE, 13); [w.ring(h - UP * (94 + 32 * m), UP, (72, 88, 100, 108, 114, 116, 112, 104)[m], 28, 19, 18, RUBY if m % 3 else JADE) for m in range(8)]
    w.part = "hat of the mouse"; g = h - UP * 170 + f * 134 + s * 26; n = W.unit(f + UP * 0.5); w.ring(g, n, 62, 12, 32, 18, GOLD); [w.ring(g + n * (16 + 21 * m), n, 36, 20, 15, 12, JADE if m == 0 else GOLD) for m in range(2)]; w.part = "suitcase"; c = np.array([-165.0, -515.0, 790.0]); [w.plate(c + Z * 26 * i, Z, UP, (120, 13, 88), RUBY) for i in (-1, 1)]; [w.plate(c + X * 65 * i, X, UP, (38, 13, 88), GOLD) for i in (-1, 1)]; w.ring(c + UP * 62, Z, 24, 12, 10, 9, GOLD); [w.plate(c + X * 34 * i + Z * 36, Z, UP, (13, 9, 88), GOLD) for i in (-1, 1)]


def larder(w):
    for m in range(5):
        y = -440.0 + 205 * m; R = 860.0 if m < 4 else 800
        for q, p, n in back(R, 25, 0.89, 2.11):
            s = np.cross(UP, n); c = p + UP * y
            if np.linalg.norm(c + UP * 110) > 1015: continue
            w.part = "shelf"; w.plate(c, UP, s, (112, 15, 3.83 * R / 25 - 4), GOLD if m % 2 else RUBY); z = (q * 5 + m * 3) % 7
            if z == 1 and q % 2: squirrel(w, c + UP * 92 + n * 10, n, 0.95, (JADE, GOLD, W.BLUE)[(q + m) % 3], "squirrel on a shelf")
            elif z in (0, 3, 5): w.part = "empty jar"; t = (W.BLUE, JADE)[(q + m) % 2]; [w.ring(c + UP * (24 + 27 * i), UP, 36, 24, 9, 9, t) for i in range(3)]; w.ring(c + UP * 100, UP, 30, 15, 13, 8, RUBY if m % 2 else GOLD)
            elif z in (2, 6): w.part = "empty bowl"; [w.ring(c + UP * (20 + 19 * i), UP, 24 + 15 * i, 17, 12, 8 + 2 * i, (JADE, W.BLUE, JADE)[i]) for i in range(3)]
    w.part = "honey pot"; c = np.array([60.0, -500.0, 815.0]); d = W.unit(np.array([-0.85, 0.05, 0.45])); [w.ring(c + d * (-50 + 27 * m), d, (34, 50, 56, 50, 40)[m], 25, 14, (10, 13, 14, 13, 11)[m], JADE if m != 4 else RUBY) for m in range(5)]; w.part = "honey"; w.rod([c + d * 84 - UP * 20, c + d * 110 - UP * 60, c + d * 150 - UP * 72], 46, 12, 40, GOLD, normal=UP)
    w.part = "floor of the larder"; ground(w, lambda m, q: (JADE, W.BLUE, RUBY)[(q + 2 * m) % 3])


def build(w):
    bear(w)
    guests(w)
    larder(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "jam", "crumb", "button that has gone", "stomach", "eye of the bear", "eyebrow of the bear", "muzzle of the bear", "ear of the bear", "head of the bear", "foot", "paw", "glasses of the squirrel", "eye of a squirrel", "nose of the squirrel", "clipboard", "squirrel with the clipboard", "tail of the squirrel", "eye of the mouse", "nose of the mouse", "ear of the mouse", "hat of the mouse", "mouse about the room", "suitcase", "honey pot", "honey", "squirrel on a shelf", "tail of a squirrel", "empty jar", "empty bowl", "shelf", "floor of the larder")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Slices", "cytoplasm": ("Acorn", "streams"), "sky": "Bothsides"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
