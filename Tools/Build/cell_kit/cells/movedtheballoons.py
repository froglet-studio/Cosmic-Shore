"""A party in a burrow, at about ten past three."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "movedtheballoons"
SEED = 5669
NAME = "They Have Moved the Balloons"
DESCRIPTION = "The core is the hedgehog. Somebody asked him this year. He has brushed himself, and that has only made it worse. Everybody is so pleased to see him. There were some balloons over the door, and they have been moved. There was a bouncy castle, and it has been let down, and they have all said that they were tired of it anyway. The rabbit has put herself between him and the sofa, and she is being very natural about it. The little dog who is made of balloons has come over by himself and has put out a paw. He is shaking all over and he squeaks. It is far and away the bravest thing that anybody will do today. They are going to play pass the parcel, and they have told the hedgehog that he can be the one who does the music."
ORIGIN = {
    "maker": "a hedgehog in a paper hat",
    "today": "who has brought a present and is holding it very carefully",
    "needs": "a round smiling face with prickles all round it, a paper hat, a rabbit with her arms out, a small dog made of balloons, bunches of balloons as far off as they will go, a bouncy castle that has been let down, a cake with candles, jellies, parcels, bunting and a carpet",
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


def hedgehog(w):
    w.part = "eye of the hedgehog"; [disc(w, 0.27 * e, 0.10, ((68, 28, W.BLUE), (42, 26, RUBY), (16, 24, RUBY)), 520) for e in (-1, 1)]; w.part = "smile of the hedgehog"; lay(w, [(-0.36, -0.28), (-0.28, -0.38), (-0.15, -0.45), (0, -0.475), (0.15, -0.45), (0.28, -0.38), (0.36, -0.28)], 26, RUBY, 520); w.part = "cheek of the hedgehog"; [disc(w, 0.47 * e, -0.14, ((44, 14, RUBY), (28, 14, RUBY)), 517) for e in (-1, 1)]
    w.part = "nose of the hedgehog"; d = F(0, -0.10); [w.ring(d * (522 + 32 * m), d, (92, 76, 58)[m], 34, 26, (26, 22, 17)[m], GOLD) for m in range(3)]; orb(w, d * 636, 46, 24, RUBY, 14)
    w.part = "paper hat"; [w.plate(np.array([330 * math.sin(a), 512.0 + (0 if q % 2 else 0) + 32 * j, 330 * math.cos(a) * 0.9]) * (1 if j < 3 else 1), W.unit(np.array([math.sin(a), 0.1, math.cos(a)])), UP, (50 - (15 * j if j else 0), 13, 30), (GOLD, JADE)[q % 2]) for q, a in enumerate(np.linspace(-1.5, 1.5, 19)) for j in range(1, 4)]; [w.ring(UP * 512, UP, 318, 32, 14, 38, W.BLUE)]
    w.part = "prickle"
    for r, (z, n_, L) in enumerate(((205.0, 32, 230), (110.0, 32, 290), (-10.0, 30, 330))):
        R = math.sqrt(505 ** 2 - z * z)
        for q in range(n_):
            a = 2 * math.pi * (q + 0.5 * (r % 2)) / n_; d = np.array([math.cos(a), math.sin(a), 0]); o = d * R + Z * z; g = W.unit(d + Z * (0.12 - 0.12 * r)); l = L * (0.86 + 0.14 * math.sin(q * 2.4)); (None if d[1] < -0.80 else [w.plate(o + g * (l * (i + 0.5) / 4), W.unit(Z - g * g[2]), g, (46 - 11 * i, 26 - 5 * i, l / 4 - 3), (RUBY, RUBY, W.BLUE, GOLD)[i] if r % 2 else (GOLD, RUBY, RUBY, W.BLUE)[i]) for i in range(4)])
    w.part = "hedgehog"; shell(w, lambda d: GOLD if d[2] > 0.44 or d[1] < -0.8 else RUBY, 25, 484.0, 60)


def guests(w):
    k = 1.36; h = np.array([358.0, -205.0, 650.0]); f = W.unit(np.array([-0.36, 0.18, 0.92])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the rabbit"; [(w.ring(h + f * 66 + s * 36 * e + u * 20, f, 25, 16, 17, 12, W.BLUE), w.plate(h + f * 76 + s * 36 * e + u * 20, f, u, (14, 13, 20), RUBY)) for e in (-1, 1)]; w.part = "teeth of the rabbit"; w.ring(h + f * 78 - u * 12, f, 11, 14, 11, 7, RUBY); [w.plate(h + f * 76 + s * 9 * e - u * 44, f, u, (16, 11, 25), W.BLUE) for e in (-1, 1)]; [w.plate(h + f * 72 + s * 17 * q - u * (28 - 2 * q * q * 0.8), f, s, (8, 13, 15), RUBY) for q in range(-2, 3)]
    w.part = "ear of the rabbit"; [[w.plate(h + u * (70 + 38 * m) + s * e * (30 + 8 * m) - f * (2 * m) + s * 15 * v, W.unit(f + s * 0.3 * v), W.unit(u + s * e * 0.2), (27 - 3 * abs(m - 2), 13, 36), RUBY if v == 0 else W.BLUE) for m in range(5) for v in (-1.5, 0, 1.5)] for e in (-1, 1)]; w.part = "rabbit"; orb(w, h, 66, 32, W.BLUE, 15)
    w.part = "frock of the rabbit"; coat(w, h, k, 6, JADE, (40, 62, 72, 80, 90, 100), GOLD); w.part = "arm of the rabbit"; [w.rod([h - UP * 130 + s * e * 96, h - UP * 150 + s * e * 170 + g0 * 24, h - UP * 116 + s * e * 232 + g0 * 54], 40, 40, 42, JADE, normal=UP) for e in (-1, 1)]; [orb(w, h - UP * 110 + s * e * 256 + g0 * 60, 25, 14, W.BLUE, 9) for e in (-1, 1)]
    w.part = "dog made of balloons"; b = np.array([-400.0, -330.0, 660.0]); f = W.unit(np.array([0.86, 0.12, 0.5])); g = W.unit(np.array([f[0], 0, f[2]])); s = np.cross(UP, g)
    def sausage(a, c, R, t):
        a, c = np.array(a, float), np.array(c, float); d = c - a; L = np.linalg.norm(d); d = d / L; m = max(3, int(L / 25)); [w.ring(a + d * L * (i + 0.5) / m, d, R * math.sqrt(max(0.12, 1 - (2 * (i + 0.5) / m - 1) ** 2)) , L / m * 0.9, 13, max(6, int(R * math.sqrt(max(0.12, 1 - (2 * (i + 0.5) / m - 1) ** 2)) / 3.6)), t) for i in range(m)]
    P = lambda x, y, z: b + g * z + UP * y + s * x
    sausage(P(0, 20, -120), P(0, 20, 66), 50, RUBY); [sausage(P(34 * e, -30, zz), P(40 * e, -190, zz), 33, GOLD if zz > 0 else JADE) for e in (-1,) for zz in (52, -104)]; sausage(P(34, -30, -104), P(40, -190, -104), 33, JADE); sausage(P(34, -20, 60), P(30, 6, 200), 31, GOLD); sausage(P(0, 50, 62), P(0, 150, 96), 32, GOLD); sausage(P(0, 176, 70), P(0, 160, 214), 45, RUBY); [sausage(P(40 * e, 196, 74), P(76 * e, 292, 40), 31, JADE) for e in (-1, 1)]; sausage(P(0, 50, -130), P(0, 158, -196), 26, GOLD); orb(w, P(0, 182, -204), 32, 16, JADE, 10)
    w.part = "eye of the dog"; [(w.ring(P(48 * e, 190, 128), s * e, 22, 14, 15, 11, W.BLUE), w.plate(P(56 * e, 190, 128), s * e, UP, (12, 14, 16), RUBY)) for e in (-1, 1)]; orb(w, P(0, 176, 226), 15, 9, W.BLUE, 7)


def party(w):
    r = np.random.default_rng(12); w.part = "balloon"
    for e in (-1, 1):
        A = np.array([e * 900.0, -120.0, 130.0])
        for i in range(8): c = np.array([e * (712 + 82 * (i % 3) + 18 * (i // 3)), 215.0 + 102 * (i // 3) + 34 * (i % 2), 40.0 + 78 * ((i * 2) % 3)]); c = c * min(1, 985 / np.linalg.norm(c)); t = (RUBY, JADE, GOLD, W.BLUE)[i % 4]; orb(w, c, 48, 25, t, 13); w.ring(c - UP * 58, UP, 9, 13, 8, 5, t); w.part = "string of the balloons"; w.rod([c - UP * 66, (c + A) / 2 - UP * 30, A], 5, 5, 46, W.BLUE, normal=Z); w.part = "balloon"
        w.part = "parcel"; [([w.plate(np.array([e * x, y, z]) + np.array([S * 0.27 * a, 0, S / 2]), Z, UP, (S * 0.5, 14, S * 0.94), t) for a in (-1, 1)], w.plate(np.array([e * x, y, z + S / 2 + 13]), Z, UP, (12, 9, S), GOLD), w.plate(np.array([e * x, y + S / 2 + 6, z]), UP, X, (S, 13, S), t)) for x, y, z, S, t in ((720.0, -530.0, 330.0, 110, RUBY), (850.0, -540.0, 210.0, 92, JADE), (735.0, -420.0, 320.0, 80, W.BLUE))]
    w.part = "cake"; c = np.array([0.0, -540.0, 740.0]); [w.ring(c + UP * (28 * m), UP, (118, 114, 84, 80)[m], 26, 24, (25, 24, 18, 17)[m], (W.BLUE, RUBY, W.BLUE, JADE)[m]) for m in range(4)]; [w.ring(c + UP * 100, UP, 62 - 36 * m, 12, 30, 13 - 6 * m, W.BLUE) for m in range(2)]; w.part = "candle"; [(w.rod([c + np.array([58 * math.cos(a), 106.0, 58 * math.sin(a)]), c + np.array([58 * math.cos(a), 146.0, 58 * math.sin(a)])], 11, 11, 36, RUBY, normal=Z), w.plate(c + np.array([58 * math.cos(a), 162.0, 58 * math.sin(a)]), Z, UP, (11, 11, 20), GOLD)) for a in 2 * math.pi * np.arange(7) / 7]
    w.part = "bouncy castle, let down"
    for e in (-1, 1):
        for i in range(5):
            for j in range(4): p = np.array([e * (560 + 78 * i), -500.0 + 34 * math.sin(i * 1.7 + j) - 8 * j, -330.0 + 92 * j]); w.plate(p, W.unit(UP + X * 0.4 * math.cos(i * 1.7 + j)), Z, (74, 26, 86), (GOLD, RUBY)[(i + j) % 2])
        P = [np.array([e * (700 - 10 * i), -450.0 + 74 * i - 0.0 * i, -250.0]) + X * e * 7.0 * i * i for i in range(7)]; [w.ring(p, W.unit(UP + X * e * 0.25 * i), 48 - 3 * i, 44, 18, 13, (GOLD, RUBY)[i % 2]) for i, p in enumerate(P)]
    w.part = "wall of the burrow"; [[w.plate(p + UP * (-420 + 94 * j) + n * (8 * math.sin(q * 2.1 + j * 1.3)), W.unit(n + UP * 0.08 * math.sin(q + j)), UP, (86, 14, 86), W.BLUE if (q * 2 + j * 3) % 7 < 3 else JADE) for j in range(9) if np.linalg.norm(p + UP * (-420 + 94 * j)) < 1010] for q, p, n in back(900.0, 33, 0.96, 2.04)]
    w.part = "carpet"; ground(w, lambda m, q: JADE if m % 2 else W.BLUE if q % 2 else GOLD)


def build(w):
    hedgehog(w)
    guests(w)
    party(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the hedgehog", "smile of the hedgehog", "cheek of the hedgehog", "nose of the hedgehog", "paper hat", "hedgehog", "eye of the rabbit", "teeth of the rabbit", "ear of the rabbit", "rabbit", "frock of the rabbit", "arm of the rabbit", "eye of the dog", "dog made of balloons", "prickle", "balloon", "string of the balloons", "candle", "cake", "parcel", "bouncy castle, let down", "wall of the burrow", "carpet")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Balloons", "membrane": "Prisonbreak", "cytoplasm": ("Confetti", "clumps"), "sky": "Lanterns"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Hedgehog", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
