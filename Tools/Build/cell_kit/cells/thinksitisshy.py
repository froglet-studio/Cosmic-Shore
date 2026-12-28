"""The lamp room of a lighthouse, and somebody who has come nine hundred miles."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "thinksitisshy"
SEED = 5646
NAME = "He Thinks That It Is Shy"
DESCRIPTION = "The core is the lamp. He is a moth, and he is quite a small one at home, and he has brought a suitcase and a bunch of clover. He has asked it twice. Each time it has turned and looked at him, straight at him, brighter than anybody ever has, and he has forgotten all of it, and then it has looked away. He has written it down in a book. It is every eleven seconds. He is a patient sort of person. There are four hundred ships out there tonight who all think that it is looking at them. The keeper has not said anything. The keeper has been here for thirty years. He has put out a saucer, and a second chair, and he has turned his own chair round a little, so that it faces the same way."
ORIGIN = {
    "maker": "the lamp",
    "today": "which looks at him every eleven seconds",
    "needs": "a great lamp with rings of glass prisms round it and four beams, a moth in a bow tie with feathered feelers and patterned wings, a bunch of clover, a suitcase, an old keeper in a cap with a beard and a saucer, two chairs, a round room of windows with ships going by outside, a gallery rail and a floor of iron squares",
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


def lamp(w):
    w.part = "eye of the lamp"; [w.ring(Z * z, Z, r, b2, b, k, t) for r, b, b2, k, z, t in ((74, 26, 22, 18, 512, GOLD), (118, 20, 22, 26, 512, W.BLUE), (160, 20, 24, 34, 508, GOLD), (204, 20, 26, 42, 494, W.BLUE), (250, 20, 28, 50, 474, JADE), (298, 20, 30, 58, 448, W.BLUE))]
    w.part = "glass of the lamp"
    for k in range(3):
        a0 = math.pi * (0.5 + 0.5 * (k + 1)); d = np.array([math.cos(a0), 0, math.sin(a0)]); [w.ring(d * z, d, r, 26, 20, n, t) for r, z, n, t in ((80, 512, 18, GOLD), (150, 505, 32, W.BLUE), (222, 482, 44, JADE), (296, 444, 56, W.BLUE))]
    for y in (-420, -385, -350, 350, 385, 420): R = math.sqrt(max(1, 540 ** 2 - y * y)); w.ring(UP * y, W.unit(UP), R, 24, 22, int(R / 9), W.BLUE if abs(y) != 385 else RUBY)
    w.part = "frame of the lamp"
    for k in range(4): a = math.pi * (0.25 + k / 2); d = np.array([math.cos(a), 0, math.sin(a)]); w.rod([(d * math.cos(v) + UP * math.sin(v)) * 530 for v in np.linspace(-0.86, 0.86, 15)], 34, 26, 62, GOLD, normal=d)
    [w.ring(UP * (470 + 30 * m), UP, 230 - 62 * m, 28, 40, 26 - 6 * m, GOLD if m % 2 else RUBY) for m in range(4)]; w.ring(UP * 588, UP, 24, 38, 20, 8, GOLD); w.part = "stand of the lamp"; [w.ring(UP * (-468 - 30 * m), UP, (240, 210, 250, 310)[m], 28, 32, (26, 24, 28, 34)[m], (GOLD, RUBY)[m % 2]) for m in range(4)]
    w.part = "beam"
    for e in (-1, 1):
        d = W.unit(np.array([e * 1.0, 0.10, -0.05])); s = np.cross(d, Z)
        for i in (-1, 0, 1): g = W.unit(d + UP * 0.17 * i); w.rod([g * 580, g * 1015], 20, 12, 54, GOLD if i else W.BLUE, normal=Z)


def moth(w):
    h = np.array([352.0, -170.0, 655.0]); f = W.unit(np.array([-0.42, 0.14, 0.90])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the moth"; [w.ring(h + f * 58 + s * 38 * e + u * 8, W.unit(f + s * 0.35 * e), r2, 18, b, k, t) for e in (-1, 1) for r2, b, k, t in ((33, 17, 14, GOLD),)]; [w.plate(h + f * 66 + s * 37 * e + u * 9, W.unit(f + s * 0.35 * e), u, (24, 14, 26), RUBY) for e in (-1, 1)]
    w.part = "smile of the moth"; [w.plate(h + f * 70 + s * 9 * q - u * (36 - 1.6 * q * q), f, W.unit(s + u * 0.25 * q), (9, 12, 12), RUBY) for q in range(-3, 4)]; w.part = "feeler"
    for e in (-1, 1): P = [h + u * (58 + 34 * m) + s * e * (20 + 15 * m + 3.2 * m * m) + f * 14 for m in range(5)]; w.rod(P, 11, 11, 32, GOLD, normal=f); [w.plate(p + d * 20, f, d, (8, 8, 32), W.BLUE) for p in P[1:] for d in (W.unit(s * e * 0.6 - u * 0.8), W.unit(-s * e * 0.6 + u * 0.8) * 1.0)]
    w.part = "moth"; orb(w, h, 60, 28, W.BLUE, 13); w.part = "bow tie of the moth"; [w.plate(h - UP * 76 + g0 * 62 + s * e * (16 + 18 * m), g0, UP, (15, 15, 24 + 18 * m), RUBY) for e in (-1, 1) for m in range(2)]; w.part = "moth"; [w.ring(h - UP * (84 + 31 * m) - g0 * 6 * m, UP, (52, 68, 78, 82, 82, 78, 70, 60, 48)[m], 27, 18, (13, 15, 17, 18, 18, 17, 15, 13, 11)[m], JADE if m % 2 else W.BLUE) for m in range(9)]
    w.part = "wing of the moth"
    for e in (-1, 1):
        O = h - UP * 120 - g0 * 72; d1 = W.unit(s * e + UP * 0.62 - g0 * 0.25); d2 = W.unit(s * e * 0.8 - UP * 0.62 - g0 * 0.2); nn = W.unit(np.cross(d1, d2)); 
        for i in range(6):
            for j in range(6 - (i > 3)):
                t = (j + 0.5) / 6; v = W.unit(d1 * (1 - i / 5.0) + d2 * (i / 5.0) + s * e * 0.15); L = (270, 262, 232, 196, 214, 206)[i]; w.plate(O + v * (62 + L * t * 0.82), nn, v, (17 + 40 * t, 11, L * 0.82 / 6 - 3), (GOLD if j == 3 else RUBY if j == 4 else JADE if (i + j) % 2 else W.BLUE))
    w.part = "bunch of clover"; o = h - UP * 190 + g0 * 142 + s * -18; [w.rod([o - UP * 66 + s * 3 * i, o + s * 15 * i], 7, 7, 34, JADE, normal=g0) for i in range(-2, 3)]; [w.ring(o + s * 24 * i + UP * (28 + 14 * (i % 2)), g0, 16, 20, 15, 8, RUBY if i % 2 else W.BLUE) for i in range(-2, 3)]; w.part = "arm of the moth"; [w.rod([h - UP * 120 + s * 66 * e + g0 * 24, h - UP * 176 + s * 74 * e + g0 * 90, o - UP * 30 + s * 14 * e], 14, 14, 36, GOLD, normal=g0) for e in (-1, 1)]
    w.part = "suitcase"; c = np.array([170.0, -520.0, 800.0]); [w.plate(c + Z * 27 * i, Z, UP, (110, 13, 84), RUBY) for i in (-1, 1)]; [w.plate(c + X * 60 * i, X, UP, (40, 13, 84), GOLD) for i in (-1, 1)]; w.ring(c + UP * 60, Z, 23, 12, 10, 9, GOLD); [w.plate(c + X * 32 * i + Z * 37, Z, UP, (12, 9, 84), W.BLUE) for i in (-1, 1)]


def keeper(w):
    k = 1.38; h = np.array([-355.0, -205.0, 655.0]); f, s, u = look(w, h, (0.42, 0.14, 0.89), k, GOLD, JADE, "o"); w.part = "beard of the keeper"; [w.plate(h + (f * (56 - 3 * abs(i)) + s * 17 * i - u * (44 + 23 * j)) * k, W.unit(f + s * 0.2 * i), u, (25, 14, 30), W.BLUE) for j in range(3) for i in range(-3 + j, 4 - j)]; w.part = "cap of the keeper"; [w.ring(h + u * (50 + 19 * m) * k, u, (55, 57, 40)[m] * k, 25, 18 if m < 2 else 34, 17, RUBY if m else GOLD) for m in range(3)]; [w.plate(h + u * 46 * k + f * 76 * k + s * 25 * q, W.unit(u + f * 0.25), f, (24, 12, 44), RUBY) for q in (-1, 0, 1)]
    w.part = "keeper"; coat(w, h, k, 5, JADE, (44, 64, 72, 78, 84), GOLD); g = arm(w, h, s, -1, f, k, (106, -118, 30), (56, -130, 112), JADE); arm(w, h, s, 1, f, k, (110, -124, 14), (112, -196, 40), JADE); [w.rod([h - UP * 285 + s * 44 * e + f * 20, h - UP * 292 + s * 46 * e + f * 140, h - UP * 375 + s * 46 * e + f * 158], 40, 32, 54, W.BLUE, normal=f) for e in (-1, 1)]; w.part = "saucer"; [w.ring(g + UP * (20 + 12 * m), UP, 20 + 22 * m, 11, 22, 9 + 5 * m, W.BLUE if m % 2 else RUBY) for m in range(3)]
    w.part = "chair"
    for o, f_ in ((h - UP * 318, np.array([f[0], 0, f[2]])), (np.array([610.0, -500.0, 400.0]), np.array([-0.8, 0, -0.3]))): f_ = W.unit(f_); s_ = np.cross(UP, f_); [w.plate(o + f_ * 46 * (j - 0.5) + s_ * 46 * (i - 0.5), UP, f_, (43, 15, 43), RUBY) for i in (0, 1) for j in (0, 1)]; [w.rod([o + f_ * 40 * a + s_ * 40 * b - UP * 12, o + f_ * 40 * a + s_ * 40 * b - UP * (74 if o[1] > -505 and o[0] > 0 else 90)], 14, 14, 36, GOLD, normal=f_) for a in (-1, 1) for b in (-1, 1)]; [w.rod([o - f_ * 58 + s_ * 40 * b, o - f_ * 74 + s_ * 40 * b + UP * 190], 15, 15, 46, GOLD, normal=f_) for b in (-1, 1)]; [w.plate(o - f_ * (63 + 4 * j) + UP * (60 + 46 * j), f_, s_, (28, 12, 64), RUBY) for j in range(3)]


def tower(w):
    for q, p, n in back(885.0, 25, 0.90, 2.10):
        s = np.cross(UP, n); w.part = "bar of the window"; [w.plate(p + s * 57 + UP * (-330 + 150 * m), n, UP, (17, 24, 146), GOLD) for m in range(6) if np.linalg.norm(p + UP * (-330 + 150 * m)) < 1015]; [w.plate(p + UP * y, n, s, (17, 24, 96), GOLD) for y in (-250, 60, 370)]; w.part = "wall under the window"; [w.plate(p + UP * (-420 - 68 * j), n, s, (64, 20, 110), (W.BLUE, RUBY)[(q + j) % 2]) for j in range(2)]
        if q % 4 == 1:
            w.part = "ship outside"; c = p * 1.045 + UP * (-70 + 60 * (q % 3)); [w.plate(c + UP * 17 * j, n, s, (16, 12, 58 + 16 * j), JADE if j else RUBY) for j in range(3)]; [w.plate(c + UP * (62 + 17 * j) + s * 14 * i, n, UP, (24, 11, 15), W.BLUE) for i in (-1, 1) for j in range(3)]
        elif q % 4 == 3: w.part = "star outside"; c = p * 1.05 + UP * (180 + 40 * (q % 5)); [w.plate(c, n, W.unit(UP * math.cos(a) + s * math.sin(a)), (9, 9, 46), W.BLUE) for a in (0,)]; w.plate(c + n * 10, n, s, (9, 9, 46), W.BLUE)
    w.part = "rail of the gallery"
    for q, p, n in back(690.0, 24, 0.95, 2.05): w.rod([p + UP * -570, p + UP * -440], 11, 11, 44, W.BLUE, normal=n); w.plate(p + UP * -428, UP, np.cross(UP, n), (20, 17, 92), RUBY)
    w.part = "floor of iron squares"; ground(w, lambda m, q: (JADE, RUBY)[(q + m) % 2] if m % 3 else W.BLUE)


def build(w):
    lamp(w)
    moth(w)
    keeper(w)
    tower(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the lamp", "frame of the lamp", "glass of the lamp", "stand of the lamp", "beam", "eye of the moth", "smile of the moth", "feeler", "bow tie of the moth", "bunch of clover", "arm of the moth", "moth", "wing of the moth", "suitcase", "beard of the keeper", "cap of the keeper", "saucer", "keeper", "chair", "ship outside", "star outside", "bar of the window", "wall under the window", "rail of the gallery", "floor of iron squares")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Balconyscene", "membrane": "Matsatthebottom", "cytoplasm": ("Moth", "rings"), "sky": "Beacon"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Osprey", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
