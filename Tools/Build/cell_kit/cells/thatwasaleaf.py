"""The inside of a hollow log in a wet wood, where the orchestra practises."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "thatwasaleaf"
SEED = 5622
NAME = "Second Violins, That Was a Leaf"
DESCRIPTION = "The core is the big drum, which is a puffball, and it must on no account be hit hard. There are nine beetles and a cricket, and the cricket is the only one who was born with an instrument, and he does go on about it. The conductor is a stick insect. Nobody has ever been able to tell when she has started. The woodlouse on the triangle has got one note to play in the whole evening, and he has been counting since the interval, and he rolls up into a ball if anybody looks at him. It is raining outside, on the bark, in a different time altogether, and it is putting the second violins off. They are doing the slow movement. It is about a leaf. Half way through, a real one came down the hole in the roof and landed on the music, and they played it, and it was the best that it has ever gone."
ORIGIN = {
    "maker": "the conductor",
    "today": "who may or may not have started",
    "needs": "a hollow log with rings of bark running away from you and the rings of the tree at the far end, a puffball drum with hoops and cords, a stick insect with a baton at a music stand, a beetle with a violin, a woodlouse with a triangle, a cricket, eight more beetles with fiddles and horns, shelves of fungus, a leaf coming down, drips and a floor of moss",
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


def drum(w):
    w.part = "hoop of the drum"
    for e in (-1, 1):
        w.ring(UP * 205 * e, UP, 476, 36, 26, 60, GOLD)
    w.part = "cord of the drum"
    for q in range(28):
        a0, a1 = 2 * math.pi * q / 28, 2 * math.pi * (q + 0.5) / 28; pt = lambda a, y: np.array([math.sin(a) * math.sqrt(518 ** 2 - y * y), y, math.cos(a) * math.sqrt(518 ** 2 - y * y)])
        for i, j in ((a0, a1), (a0 + 2 * math.pi / 28, a1)):
            P = [pt(i + (j - i) * t, 180 - 360 * t) for t in np.linspace(0, 1, 6)]
            for x, y in zip(P, P[1:]): w.plate((x + y) / 2, W.unit(x + y), W.unit(y - x), (13, 14, np.linalg.norm(y - x) * 0.93), RUBY)
    w.part = "wart of the puffball"; r = np.random.default_rng(3)
    for d in W.fibonacci(150):
        if abs(d[1]) > 0.50 and d[1] < 0.985: w.ring(d * 500, d, 13 + 7 * r.uniform(0, 1), 22, 13, 7, GOLD if r.uniform(0, 1) < 0.6 else RUBY)
    w.part = "mouth of the puffball"; w.ring(UP * 512, UP, 40, 40, 22, 11, GOLD)
    w.part = "puffball"; shell(w, lambda d: W.BLUE if abs(d[1]) > 0.42 else JADE)


def feelers(w, h, f, s, u, k, t):
    w.part = "feelers"
    for e in (-1, 1): P = [h + (u * (42 + 62 * x - 14 * x * x) + s * e * (16 + 34 * x * x) + f * 16 * x) * k for x in np.linspace(0, 1.5, 6)]; w.rod(P, 8, 8, 26, t, normal=f); w.ring(P[-1], W.unit(P[-1] - P[-2]), 9 * k, 13, 8, 7, t)


def fiddle(w, c, n, u, k, t):
    n = W.unit(n); u = W.unit(np.asarray(u, float) - n * (np.asarray(u, float) @ n)); s = np.cross(u, n); w.part = "fiddle"
    for y, r in ((-34, 34), (26, 26)):
        for r2 in (r, r - 17):
            if r2 > 5: w.ring(c + u * y * k, n, r2 * k, 22, 16 * k, max(6, int(r2 * k / 4)), t)
    w.rod([c + u * 54 * k + n * 8, c + u * 150 * k + n * 8], 13 * k, 14, 32 * k, RUBY if t != RUBY else JADE, normal=n); w.plate(c - u * 34 * k + n * 18, n, s, (9 * k, 12, 34 * k), W.BLUE); w.part = "bow of a fiddle"; w.rod([c + s * 105 * k - u * 50 * k + n * 34, c - s * 105 * k + u * 4 * k + n * 34], 7, 7, 52 * k, W.BLUE, normal=n)


def beetle(w, h, f, k, t, back_, n=7, mouth="smile"):
    f, s, u = look(w, h, f, k, t, W.BLUE if t != W.BLUE else JADE, mouth, False); feelers(w, h, f, s, u, k, RUBY if t != RUBY else GOLD); w.part = "wing case of a beetle"; g = W.unit(np.array([f[0], 0, f[2]]))
    for m in range(n):
        R = (56, 74, 88, 96, 98, 94, 84)[min(m, 6)] * k
        for q in range(12):
            a = 2 * math.pi * (q + 0.5) / 12; d = g * math.cos(a) + s * math.sin(a); w.plate(h + UP * -(62 + 34 * m) * k + d * R, W.unit(d + UP * (0.35 - 0.1 * m)), UP, (2 * math.pi * R / 12 - (9 if q in (0, 11) else 3), 14, 32 * k), (W.BLUE if back_ != W.BLUE else GOLD) if abs(q - 5.5) > 4.2 else back_)
    return f, s, u


def players(w):
    h = np.array([350.0, -165.0, 640.0]); f, s, u = beetle(w, h, (-0.36, 0.12, 0.93), 1.35, JADE, RUBY, 8, "o"); fiddle(w, h - UP * 150 + f * 165 - s * 40, f + UP * 0.35, W.unit(s * 0.8 + UP * 0.5), 1.25, GOLD); w.part = "arm of a beetle"
    for e, y in ((-1, -96), (1, -96), (-1, -170), (1, -170)): w.rod([h + (s * 84 * e + UP * y * 0.9) * 1.2, h + (s * 128 * e + UP * (y - 10) + f * 40) * 1.2, h + (s * (70 if y > -120 else 92) * e + UP * (y - 16) + f * 104) * 1.2], 17, 16, 42, JADE, normal=f)
    w.part = "stick insect"; b = np.array([-335.0, GROUND, 640.0]); h = np.array([-335.0, -40.0, 650.0]); f, s, u = look(w, h, (0.36, -0.02, 0.93), 0.95, GOLD, JADE, "flat", False); w.part = "feelers"
    for e in (-1, 1): w.rod([h + u * 38 + s * 12 * e, h + u * 120 + s * 40 * e, h + u * 190 + s * 92 * e], 8, 8, 36, GOLD, normal=f)
    w.part = "stick insect"
    for m in range(11): c = h - UP * (56 + 41 * m) + s * 12 * math.sin(m * 0.9); w.ring(c, W.unit(UP + s * 0.12 * math.cos(m)), 24 + (6 if m % 3 == 0 else 0), 37, 14, 9, GOLD if m % 3 else JADE)
    for e, P in ((1, ((26, -110, 0), (104, -40, 30), (190, 70, 40))), (-1, ((26, -110, 0), (116, -60, 20), (150, -170, 60))), (1, ((26, -250, 0), (120, -200, 10), (150, -330, 0), (176, -520, 10))), (-1, ((26, -250, 0), (120, -200, 10), (150, -330, 0), (176, -520, 10)))):
        w.rod([h + s * x * e + UP * y + f * z for x, y, z in P], 14, 14, 46, GOLD, normal=f)
    w.part = "baton"; g = h + s * 190 + UP * 70 + f * 40; w.rod([g, g + W.unit(s * 0.5 + UP) * 130], 9, 9, 42, W.BLUE, normal=f); w.part = "music stand"; o = np.array([-150.0, -330.0, 690.0]); n = W.unit(np.array([-0.55, 0.62, -0.2])); w.rod([o - UP * 20, o - UP * 235], 13, 13, 52, RUBY, normal=X)
    for e in (-1, 1): w.plate(o + W.unit(np.array([0.34, 0, -0.94])) * 46 * e, n, W.unit(np.array([0.2, 0.45, 0.8])), (88, 10, 104), W.BLUE)
    w.part = "woodlouse"; o = np.array([60.0, GROUND + 80, 760.0])
    for m in range(7): a = math.pi * (m + 0.5) / 7; d = X * math.cos(a) + UP * math.sin(a); [w.plate(o + d * (62 - 7 * abs(i)) + Z * 24 * i, d, Z, (27, 13, 22), JADE if i % 2 else W.BLUE) for i in range(-2, 3)]
    for e in (-1, 1): w.ring(o + np.array([60 * 0.0 + 18 * e, 14, 62]), Z, 9, 10, 9, 8, GOLD)
    w.part = "triangle"; c = o + np.array([110.0, 70, 10]); V = [c + np.array([math.sin(a), math.cos(a), 0]) * 46 for a in (0, 2.094, 4.189)]
    for i in range(3): x, y = V[i], V[(i + 1) % 3]; w.plate((x + y) / 2, Z, W.unit(y - x), (9, 10, 70), GOLD)
    for q, (a, y, t, b_) in enumerate(((0.985, -180, W.BLUE, JADE), (1.10, -40, GOLD, RUBY), (1.23, -190, JADE, GOLD), (1.36, -30, RUBY, W.BLUE), (1.64, -30, GOLD, JADE), (1.77, -190, W.BLUE, RUBY), (1.90, -40, JADE, GOLD), (2.015, -180, RUBY, JADE))):
        d = np.array([math.cos(a * math.pi), 0, math.sin(a * math.pi)]); h = d * 690 + UP * y; f, s, u = beetle(w, h, -d * 0.3 + Z * 0.85, 1.0, t, b_, 6, "smile" if q % 2 else "o")
        if q % 3 != 1: fiddle(w, h - UP * 116 + f * 126, f + UP * 0.3, W.unit(s * (1 if q < 4 else -1) + UP * 0.5), 0.85, GOLD if t != GOLD else JADE)
        else:
            w.part = "horn"; [w.ring(h - UP * 60 + f * (78 + 24 * m), f, 9 + 2.2 * m * m, 24, 9, 8 + 2 * m, GOLD if t != GOLD else JADE) for m in range(5)]
        w.part = "shelf of fungus"; o = d * 720 + UP * (y - 278)
        for R in (118, 78, 38): w.ring(o - UP * (118 - R) * 0.12, UP, R, 20, 38, max(7, R // 6), RUBY if R == 118 else GOLD)


def log(w):
    w.part = "bark of the log"; r = np.random.default_rng(14)
    for i in range(14):
        z = 380.0 - 88 * i
        for q in range(46):
            a = 2 * math.pi * (q + 0.5 * (i % 2)) / 46; d = np.array([math.cos(a), math.sin(a), 0]); R = 900 + 16 * math.sin(5 * a + i * 0.5)
            if d[1] < -0.70 or (d[1] > 0.93 and i in (2, 3, 4)): continue
            c = d * R * (0.97 if d[1] > 0 else 1.0) + Z * z
            if np.linalg.norm(c) < 1050: w.plate(c, -d, Z, (118, 18 + 10 * (q % 2), 84), (GOLD, RUBY, GOLD, JADE)[(q * 3 + i // 3) % 4])
    w.part = "ring of the tree"
    for m in range(9):
        R = 60 + 88 * m; z = -math.sqrt(max(0, 1000 ** 2 - R * R)) * 0.93
        for q in range(max(8, int(2 * math.pi * R / 120))):
            n = max(8, int(2 * math.pi * R / 120)); a = 2 * math.pi * (q + 0.3 * m) / n; c = np.array([R * math.cos(a), R * math.sin(a), z])
            if c[1] > -560: w.plate(c, Z, np.array([-math.sin(a), math.cos(a), 0]), (80, 14, 2 * math.pi * R / n - 6), W.BLUE if m % 2 else GOLD)
    w.part = "leaf coming down"; c = np.array([-80.0, 640.0, 330.0]); g = W.unit(np.array([0.8, 0.5, 0.2])); n = W.unit(np.array([-0.3, 0.3, 0.9])); g = W.unit(g - n * (g @ n)); s = np.cross(n, g)
    for m in range(-4, 5):
        for e in (-1, 1): l = 62 * math.cos(m / 4.6 * 1.5); w.plate(c + g * 26 * m + s * e * l * 0.52, W.unit(n + s * 0.35 * e), W.unit(s * e + g * 0.35), (23, 9, l), JADE)
    w.rod([c - g * 110, c - g * 175], 9, 9, 32, GOLD, normal=n); w.part = "drip"
    for q in range(26):
        a = r.uniform(0, 2 * math.pi); R = r.uniform(600, 800); c = np.array([R * math.cos(a), r.uniform(-300, 480), R * math.sin(a)])
        if c[2] < 330 and np.linalg.norm(c) < 960: w.ring(c, UP, 8, 26, 9, 6, W.BLUE); w.plate(c + UP * 28, Z, UP, (8, 8, 26), W.BLUE)
    w.part = "floor of moss"; ground(w, lambda m, q: JADE if (q * 7 + m * 3) % 5 else RUBY)


def build(w):
    drum(w)
    players(w)
    log(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hoop of the drum", "cord of the drum", "wart of the puffball", "mouth of the puffball", "puffball", "fiddle", "bow of a fiddle", "feelers", "arm of a beetle", "wing case of a beetle", "stick insect", "baton", "music stand", "woodlouse", "triangle", "horn", "shelf of fungus", "bark of the log", "ring of the tree", "leaf coming down", "drip", "floor of moss")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Acorns", "membrane": "Toadstools", "cytoplasm": ("Note", "layers"), "sky": "Foothills"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Dragonfly", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
