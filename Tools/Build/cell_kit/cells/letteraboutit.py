"""A doctor's waiting room, for insects, on a Monday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "letteraboutit"
SEED = 5689
NAME = "He Has Had a Letter About It"
DESCRIPTION = "The core is a bumblebee, and he has only come about the buzzing. But there is also the letter. It is from a university. They have done the sums, and they have measured his wings, and they have weighed him from a photograph, and it turns out that he can't fly. He has been flying since April. He flew here. He has read it four times and he has started to look at the ground a good deal. The moth opposite has done it again with the lamp, and she says that she does not want to talk about it. The grasshopper has got his leg up on a chair. He had only gone out to get the milk. The doctor is ready for the next patient, and she has said so twice. She is very good, everybody says so. She is a spider. Nobody has got up."
ORIGIN = {
    "maker": "a bumblebee",
    "today": "who has been told that he cannot fly",
    "needs": "a worried bumblebee with feelers and a pair of small wings, a letter held up in front of him, a moth with a singed wing and dark glasses and a bandage, a grasshopper with his leg in plaster on a chair, a door half open with eight eyes in the dark, a lamp, a row of chairs, a table of old magazines, a poster of a wing, a clock and the lino",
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


def bee(w):
    for e in (-1, 1):
        w.part = "eye of the bumblebee"; disc(w, 0.36 * e, 0.12, ((104, 27, JADE), (78, 25, JADE)), 512); disc(w, 0.33 * e, 0.04, ((44, 24, W.BLUE), (20, 22, W.BLUE)), 532); w.part = "brow of the bumblebee"; lay(w, [(0.13 * e, 0.50), (0.30 * e, 0.46), (0.48 * e, 0.36)], 30, RUBY, 520)
        w.part = "feeler"; w.rod([np.array([e * 130.0, 452.0, 200.0]), np.array([e * 190.0, 590.0, 260.0]), np.array([e * 300.0, 650.0, 300.0]), np.array([e * 380.0, 600.0, 330.0])], 28, 28, 42, JADE, normal=Z); w.ring(np.array([e * 398.0, 584.0, 336.0]), W.unit(np.array([e, -0.7, 0.3])), 25, 32, 23, 11, GOLD); w.part = "small wing"; o = np.array([e * 500.0, 250.0, -40.0]); n = W.unit(np.array([-e * 0.25, 0.1, 1.0]))
        for q in range(-3, 4):
            a = 0.62 + q * 0.17; d = W.unit(np.array([e * math.cos(a), math.sin(a), 0.1])); L = 5 - abs(q) // 2; [w.plate(o + d * (40 + 52 * m), n, d, (20 + 8.2 * m, 10, 49), W.BLUE if (m + q) % 3 else JADE) for m in range(L)]
    w.part = "mouth of the bumblebee"; lay(w, [(-0.22, -0.42), (-0.10, -0.35), (0.04, -0.37), (0.16, -0.33), (0.25, -0.40)], 26, RUBY, 514); w.part = "nose of the bumblebee"; d = F(0, -0.14); [w.ring(d * (514 + 20 * m), d, 34 - 9 * m, 21, 20, 11 - 2 * m, RUBY) for m in range(2)]; w.part = "bumblebee"; shell(w, lambda d: JADE if 0.62 < d[1] < 0.84 or -0.80 < d[1] < -0.55 else W.BLUE if d[1] >= 0.84 else GOLD, 25, 482.0, 60)
    w.part = "word in the letter"; c = np.array([0.0, -392.0, 655.0]); n = W.unit(np.array([0, 0.36, 0.93])); u = np.cross(n, X); write_(w, "DEAR SIR", c + n * 14 + u * 44, n, u, 6.6, 11, GOLD); [w.plate(c + n * 14 - u * (14 + 22 * j) + X * (0 if j < 2 else 34), n, X, (8, 10, 210 if j < 2 else 140), JADE) for j in range(3)]; w.part = "letter"; [w.plate(c + u * v * 48, n, X, (93, 12, 300), W.BLUE) for v in (-1, 1)]; w.part = "foot of the bumblebee"; [w.rod([np.array([e * 250.0, -420.0, 395.0]), np.array([e * 235.0, -400.0, 540.0]), np.array([e * 168.0, -385.0, 665.0])], 36, 34, 44, JADE, normal=UP) for e in (-1, 1)]


def patients(w):
    h = np.array([356.0, -190.0, 655.0]); f = W.unit(np.array([-0.40, 0.16, 0.91])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "dark glasses"; [(w.ring(h + f * 70 + s * 38 * e + u * 14, f, 35, 13, 13, 15, GOLD), w.ring(h + f * 68 + s * 38 * e + u * 14, f, 19, 13, 23, 9, JADE)) for e in (-1, 1)]; w.plate(h + f * 76 + u * 18, f, s, (10, 13, 18), GOLD); w.part = "mouth of the moth"; [w.plate(h + f * 72 - u * (40 + 7 * abs(v)) + s * 16 * v, f, s, (11, 13, 16), RUBY) for v in (-1, 0, 1)]
    w.part = "feather feeler"
    for e in (-1, 1):
        P = [h + u * 58 + s * 28 * e, h + u * 104 + s * 62 * e, h + u * 126 + s * 116 * e, h + u * 116 + s * 160 * e]; w.rod(P, 13, 15, 30, GOLD, normal=f); [w.plate(p + W.unit(u * v + s * e * 0.2) * 22, f, W.unit(u * v + s * e * 0.3), (12, 9, 32), W.BLUE) for p in P[1:] for v in (-1, 1)]
    w.part = "moth"; orb(w, h, 62, 30, W.BLUE, 14); w.part = "collar of the moth"; [w.ring(h - UP * (76 + 24 * m), UP, 62 + 16 * m, 23, 26, 17 + 3 * m, GOLD) for m in range(2)]; w.part = "moth"; [w.ring(h - UP * (128 + 30 * m) - g0 * 4 * m, UP, (76, 82, 82, 74)[m], 28, 22, 18, W.BLUE if m % 2 else RUBY) for m in range(4)]
    for e in (-1, 1):
        n = W.unit(f + s * e * 0.35)
        for q in range(-2, 4):
            a = -0.42 + 0.30 * q; d = W.unit(s * e * math.cos(a) + UP * math.sin(a)); L = 4 if not (e < 0 and q > 0) else 2
            for m in range(L): w.part = "wing of the moth" if m < 3 or L == 4 else "singed edge"; w.plate(h - UP * 112 - g0 * 26 + s * e * 72 + d * (40 + 45 * m), n, d, (26 + 13 * m, 11, 43), RUBY if m == 3 else GOLD if (m + q) % 2 else W.BLUE)
            if L == 2: w.part = "singed edge"; w.plate(h - UP * 112 - g0 * 26 + s * e * 62 + d * 112, n, d, (30, 11, 34), JADE)
    w.part = "bandage"; [w.plate(h - UP * 78 - s * (112 + 0 * v) + f * 12 + d * 20, f, t, (17, 12, 60), W.BLUE) for v, (d, t) in enumerate(((UP * 0, W.unit(s + UP)), (UP * 0.1, W.unit(s - UP))))]
    h = np.array([-350.0, -180.0, 650.0]); f = W.unit(np.array([0.38, 0.14, 0.91])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the grasshopper"; [(w.ring(h + W.unit(f + s * 0.95 * e + u * 0.35) * 58, W.unit(f + s * 0.95 * e + u * 0.35), 29, 25, 21, 13, W.BLUE), w.ring(h + W.unit(f + s * 0.95 * e + u * 0.35) * 72, W.unit(f + s * 0.95 * e + u * 0.35), 11, 15, 15, 7, RUBY)) for e in (-1, 1)]; w.part = "mouth of the grasshopper"; [w.plate(h + f * 62 - u * (62 + 6 * abs(v)) + s * 17 * v, f, s, (12, 15, 17), RUBY) for v in (-1, 0, 1)]; w.part = "feeler of the grasshopper"; [w.rod([h + u * 60 + s * 16 * e, h + u * 130 + s * 38 * e, h + u * 190 + s * 90 * e, h + u * 205 + s * 150 * e], 11, 11, 36, GOLD, normal=f) for e in (-1, 1)]
    w.part = "grasshopper"; [w.ring(h + u * (44 - 27 * m), u, (36, 48, 50, 42, 30)[m], 25, 22, (10, 13, 14, 12, 9)[m], JADE) for m in range(5)]; [w.ring(h - UP * (98 + 31 * m) - g0 * 6 * m, UP, (58, 72, 78, 78, 70)[m], 29, 22, (14, 17, 18, 18, 16)[m], GOLD if m % 2 else JADE) for m in range(5)]; w.part = "leg in plaster"; k_ = np.array([-168.0, -300.0, 735.0]); hip = h - UP * 235 + X * 60 + g0 * 40; w.rod([hip, h - UP * 150 + X * 118 + g0 * 60, np.array([-215.0, -330.0, 750.0])], 40, 36, 36, JADE, normal=g0); a = np.array([-205.0, -352.0, 762.0]); d = W.unit(np.array([0.9, -0.1, -0.12])); [w.ring(a + d * (12 + 27 * m), d, 33, 26, 18, 11, W.BLUE) for m in range(4)]; w.plate(a + d * 118 + UP * 22, d, UP, (52, 24, 78), JADE); w.part = "chair for the leg"; w.plate(a + d * 60 - UP * 62, UP, X, (92, 17, 120), RUBY); [w.rod([a + d * 60 + X * 48 * v + Z * 34 * q - UP * 74, a + d * 60 + X * 48 * v + Z * 34 * q - UP * 175], 15, 15, 48, RUBY, normal=Z) for v in (-1, 1) for q in (-1, 1)]


def room_(w):
    o = np.array([-735.0, 60.0, 260.0]); n = W.unit(np.array([0.62, 0, 0.78])); s = np.cross(UP, n); w.part = "eye in the doorway"; [w.ring(o + n * 28 + s * x + UP * y, n, R, 14, R * 0.9, 11, RUBY) for x, y, R in ((-34, 60, 25), (34, 60, 25), (-78, 92, 16), (78, 92, 16), (-48, 122, 14), (48, 122, 14), (-16, 138, 12), (16, 138, 12))]; w.part = "smile in the doorway"; [w.plate(o + n * 28 + s * 20 * v - UP * (14 - 3.4 * v * v), n, W.unit(s + UP * 0.34 * v), (12, 13, 20), W.BLUE) for v in (-2, -1, 0, 1, 2)]; w.part = "leg round the door"; [w.rod([o + n * 30 - s * 40 + UP * y, o + n * 62 - s * 100 + UP * (y + 34), o + n * 60 - s * 158 + UP * (y - 24)], 17, 17, 34, JADE, normal=n) for y in (-60, -130, -200)]
    w.part = "dark behind the door"; [w.plate(o + s * 58 * i + UP * (-420 + 112 * j), n, UP, (56, 10, 109), JADE) for i in (-1.5, -0.5, 0.5, 1.5) for j in range(6)]; w.part = "door frame"; [w.plate(o + n * 10 + s * 134 * e + UP * (-420 + 112 * j), n, UP, (34, 32, 108), GOLD) for e in (-1, 1) for j in range(6)]; [w.plate(o + n * 10 + s * 75 * i + UP * 216, n, s, (34, 32, 74), GOLD) for i in (-1.5, -0.5, 0.5, 1.5)]
    w.part = "lamp"; c = np.array([420.0, 730.0, 130.0]); w.rod([c + UP * 190, c + UP * 40], 12, 12, 50, W.BLUE, normal=Z); [w.ring(c - UP * 26 * m, UP, 40 + 27 * m, 28, 20, 12 + 5 * m, GOLD) for m in range(4)]; orb(w, c - UP * 100, 38, 18, W.BLUE, 13); w.part = "clock"; c = np.array([-90.0, 770.0, -80.0]); w.ring(c, Z, 88, 25, 26, 22, RUBY); w.ring(c - Z * 5, Z, 40, 11, 76, 13, W.BLUE); [w.rod([c + Z * 14, c + Z * 14 + (UP * math.cos(a) - X * math.sin(a)) * L], 12, 10, 30, JADE, normal=Z) for a, L in ((5.6, 42), (1.0, 58))]
    w.part = "poster of a wing"; o = np.array([735.0, 170.0, 230.0]); n = W.unit(np.array([-0.62, 0, 0.78])); s = np.cross(UP, n); [[w.plate(o + n * 18 - s * 100 - UP * 60 + W.unit(s * math.cos(a) + UP * math.sin(a)) * (34 + 42 * m), n, s * math.cos(a) + UP * math.sin(a), (14 + 11 * m, 9, 39), GOLD if m % 2 else RUBY) for m in range(5)] for a in (0.10, 0.36, 0.62, 0.88)]; [w.plate(o + s * 82 * i + UP * 92 * j, n, UP, (90, 11, 80), W.BLUE) for i in (-1, 0, 1) for j in (-1, 0, 1)]; w.part = "chair"
    for q, p, m_ in back(790.0, 11, 0.92, 2.08):
        s = np.cross(UP, m_); b = p + UP * (GROUND + 100); t = RUBY if q % 2 else JADE; w.plate(b + m_ * 40, UP, s, (120, 26, 158), t); [w.plate(b - m_ * 22 + UP * (44 + 50 * j), m_, s, (46, 22, 158), t) for j in range(3)]; [w.rod([b + m_ * (40 + 44 * v) + s * 66 * e - UP * 18, b + m_ * (40 + 44 * v) + s * 66 * e - UP * 92], 16, 16, 36, GOLD, normal=s) for v in (-1, 1) for e in (-1, 1)]
    w.part = "wallpaper"; [w.plate(p + UP * (-450 + 104 * j), n, UP, (102, 12, 101), GOLD if (q + j) % 5 == 0 else W.BLUE if j < 3 else JADE if q % 2 else RUBY) for q, p, n in back(945.0, 27, 0.92, 2.08) for j in range(8) if np.linalg.norm(p + UP * (-450 + 104 * j)) < 1015]; w.part = "lino"; ground(w, lambda m, q: W.BLUE if (q + m) % 2 else JADE if m % 2 else GOLD)


def build(w):
    bee(w)
    patients(w)
    room_(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the bumblebee", "brow of the bumblebee", "mouth of the bumblebee", "nose of the bumblebee", "feeler", "small wing", "bumblebee", "word in the letter", "letter", "foot of the bumblebee", "dark glasses", "mouth of the moth", "feather feeler", "bandage", "moth", "collar of the moth", "singed edge", "wing of the moth", "eye of the grasshopper", "mouth of the grasshopper", "feeler of the grasshopper", "grasshopper", "leg in plaster", "chair for the leg", "eye in the doorway", "smile in the doorway", "leg round the door", "dark behind the door", "door frame", "lamp", "clock", "poster of a wing", "chair", "wallpaper", "lino")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windcups", "membrane": "Signforhim", "cytoplasm": ("Bee", "streams"), "sky": "Reedtip"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Bee", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Cicada", "element": "Space", "count": 4},
]
HIVES = []
