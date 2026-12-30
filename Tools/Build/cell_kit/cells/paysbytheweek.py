"""The second floor back at Sea View, at seven in the evening."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "paysbytheweek"
SEED = 5667
NAME = "He Pays by the Week"
DESCRIPTION = "The core is the moon, and he is just getting up. He took the room in the spring. He is very quiet and he has no visitors, and the landlady would have no complaint in the world if he did not stay out all night. She has told him about it. He says that it is his work. She has asked what sort of a job it is that a man has to do in the dark, and he went rather pale. She has got his supper under a cover. The gentleman from the first floor front, who travels in brushes, thinks that he is a burglar. Some weeks he comes down to breakfast and he looks so round and well, and a fortnight later there is hardly any of him. She has begun to put a bit extra on the plate. Then there is always the one night when nobody sees him at all, and she does not charge him for that."
ORIGIN = {
    "maker": "the moon, in a nightcap",
    "today": "who has got to be at work by eight",
    "needs": "a round face with craters, sleepy eyes and one side of him gone dark, a nightcap with a tassel, a brass bed with a patchwork quilt, a landlady in curlers with a covered plate, a lodger with a bowler hat and a case of brushes, a window with stars and the sea in it, a wardrobe, a washstand with a jug, slippers, a wall of striped paper and the boards",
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


def moon(w):
    w.part = "eye of the moon"
    for e in (-1, 1): d = F(0.32 * e, 0.12); [w.plate(F(0.32 * e + 0.15 * v, 0.10 - 0.055 * (1 - v * v)) * 512, d, W.unit(X + UP * 0.6 * v), (20, 18, 24), RUBY) for v in np.linspace(-1, 1, 7)]; w.ring(d * 512 - UP * 34, d, 20, 17, 18, 9, JADE); w.part = "eyelid of the moon"; [lay(w, [(0.32 * e - 0.19, 0.20 + 0.05 * m), (0.32 * e, 0.26 + 0.06 * m), (0.32 * e + 0.19, 0.20 + 0.05 * m)], 20, GOLD, 512) for m in range(2)]; w.part = "eye of the moon"
    w.part = "yawn of the moon"; d = F(0.02, -0.36); [w.ring(d * (514 + 6 * m), d, 40 + 27 * m, 20, 25, 12 + 7 * m, (JADE, RUBY)[m]) for m in range(2)]; w.part = "nose of the moon"; d = F(0, -0.05); orb(w, d * 545, 48, 20, GOLD, 14)
    w.part = "crater of the moon"; [disc(w, x, y, ((R, 15, RUBY), (R - 18, 13, W.BLUE)), 508) for x, y, R in ((0.55, -0.30, 48), (-0.56, -0.22, 40), (0.30, 0.50, 36), (-0.36, 0.48, 46), (0.24, -0.62, 38), (-0.30, -0.64, 34), (0.66, 0.16, 32))]
    w.part = "nightcap of the moon"; [w.ring(UP * (404 + 40 * m) + X * (3.2 * m * m), W.unit(UP + X * 0.10 * m), 296 - 23 * m, 40, 30, 38 - 3 * m, W.BLUE if m == 0 else (JADE, RUBY)[m % 2]) for m in range(8)]
    P = [np.array([215.0 + 70 * i, 712.0 - 4 * i - 14 * i * i, 60.0 + 34 * i]) for i in range(7)]; [w.ring(p, W.unit(P[min(i + 1, 6)] - P[max(i - 1, 0)]), 116 - 13 * i, 66, 22, 17 - 2 * i, (JADE, RUBY)[i % 2]) for i, p in enumerate(P)]; w.part = "tassel"; orb(w, P[-1] + X * 34 - UP * 60, 44, 22, GOLD, 12)
    w.part = "moon"; shell(w, lambda d: JADE if d[0] < -0.52 + 0.25 * d[1] * d[1] else W.BLUE, 25, 482.0, 60)


def bed(w):
    w.part = "patchwork quilt"
    for i in range(-6, 7):
        for j in range(6): t = j / 5; p = np.array([72.0 * i, -520.0 + 26 * math.cos(i * 0.5) - 14 * t, 130.0 + 66 * j + 10]); n = W.unit(UP + Z * 0.15); (w.plate(p, n, Z, (68, 16, 62), (RUBY, W.BLUE, GOLD, JADE)[(i * 2 + j * 3) % 4]) if 512 < np.linalg.norm(p) - 40 else None)
    w.part = "hanging side of the quilt"; [[w.plate(np.array([72.0 * i, -560.0 - 0 * j, 505.0 + 4 * j]), Z, UP, (68, 14, 52), (GOLD, RUBY, JADE, W.BLUE)[(i + 8) % 4]) for j in range(1)] for i in range(-6, 7)]
    w.part = "brass bed"; H = -330.0
    for x in np.linspace(-690, 690, 15): y1 = 330.0 - 0.00045 * x * x; (w.rod([np.array([x, -560.0, H]), np.array([x, y1, H])], 24, 24, 62, GOLD, normal=Z) if abs(x) > 390 else None)
    P = [np.array([x, 340.0 - 0.00045 * x * x + (0 if abs(x) > 1 else 0), H]) for x in np.linspace(-690, 690, 17)]; w.rod(P, 34, 34, 56, GOLD, normal=Z); [(orb(w, np.array([e * 715.0, 170.0, H]), 46, 22, GOLD, 13), w.rod([np.array([e * 715.0, -590.0, H]), np.array([e * 715.0, 120.0, H])], 42, 42, 60, GOLD, normal=Z)) for e in (-1, 1)]
    w.part = "pillow"; [[w.plate(np.array([e * (560 + 52 * i), -330.0 + 46 * j - 5 * i * i, -210.0 + 14 * j]), W.unit(Z + UP * 0.4), X, (44, 40 - 6 * abs(i), 50), W.BLUE if (i + j) % 2 else RUBY) for i in (-1, 0, 1) for j in range(3)] for e in (-1, 1)]
    w.part = "slipper"; [([w.ring(np.array([e * 78.0 + 6, -566.0, 742.0 + 34 * m]), Z, (34, 36, 32, 20)[m], 32, 16, (12, 13, 12, 8)[m], RUBY if m else GOLD) for m in range(4)], orb(w, np.array([e * 78.0 + 6, -520.0, 830.0]), 15, 9, W.BLUE, 8)) for e in (-1, 1)]


def pair(w):
    k = 1.42; h = np.array([352.0, -168.0, 655.0]); f, s, u = look(w, h, (-0.38, 0.18, 0.91), k, W.BLUE, RUBY, "o"); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "curler"; [w.ring(h + (u * (30 + 30 * math.cos(a)) + s * 56 * math.sin(a) + f * 10 * v) * k + (u * math.cos(a) + s * math.sin(a)) * 24, W.unit(s * math.cos(a) - u * math.sin(a)), 17, 40, 13, 8, RUBY if v > 0 else GOLD) for a in np.linspace(-1.9, 1.9, 7) for v in (3.2, -2.6)]; w.part = "mouth of the landlady"; [w.plate(h + (f * 60 + s * 9 * q - u * (32 - 1.2 * q * q * -1)) * k, f, s, (9, 12, 13), RUBY) for q in range(-2, 3)]
    w.part = "landlady"; coat(w, h, k, 6, JADE, (42, 66, 74, 80, 90, 98), W.BLUE); g1 = arm(w, h, s, 1, f, k, (114, -122, 26), (48, -134, 116), JADE); g2 = arm(w, h, s, -1, f, k, (114, -122, 26), (48, -134, 116), JADE); w.part = "covered plate"; c = (g1 + g2) / 2 + UP * 24 + g0 * 24; w.ring(c, UP, 86, 11, 42, 20, W.BLUE); [w.ring(c + UP * (18 + 20 * m), UP, (62, 52, 28)[m], 19, 17 if m < 2 else 40, (17, 14, 8)[m], GOLD) for m in range(3)]; orb(w, c + UP * 82, 14, 8, GOLD, 8); w.part = "apron"; [w.plate(h - UP * (210 + 40 * j) * 1.0 + g0 * (128 + 6 * j) + s * 38 * i, g0, UP, (35, 10, 37), W.BLUE) for i in (-1, 0, 1) for j in range(3)]
    h = np.array([-352.0, -196.0, 655.0]); f, s, u = look(w, h, (0.38, 0.22, 0.90), k, GOLD, JADE, "o"); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "moustache of the lodger"; [w.plate(h + (f * 63 + s * e * (12 + 16 * m) - u * (30 + 5 * m)) * k, f, W.unit(s * e - u * 0.3), (17 - 4 * m, 13, 21), RUBY) for e in (-1, 1) for m in range(2)]
    w.part = "bowler hat"; [w.ring(h + u * (y * k), u, R * k, H, T, N, RUBY) for y, R, H, T, N in ((44, 78, 13, 34, 21), (62, 52, 34, 19, 17), (82, 44, 26, 21, 15), (97, 22, 13, 42, 9))]; w.ring(h + u * 50 * k, u, 57 * k, 11, 12, 18, GOLD)
    w.part = "lodger"; coat(w, h, k, 6, RUBY, (44, 64, 74, 80, 86, 90), W.BLUE); g1 = arm(w, h, s, 1, f, k, (112, -120, 26), (70, -166, 104), RUBY); g2 = arm(w, h, s, -1, f, k, (110, -110, 26), (62, -52, 84), RUBY)
    w.part = "case of brushes"; c = g1 + g0 * 34 - UP * 38; [w.plate(c + s * 40 * i + UP * (-36 * j), g0, s, (32, 42, 37), GOLD) for i in (-1, 0, 1) for j in (0, 1)]; [(w.rod([c + s * (24 * i) + UP * 20, c + s * (30 * i) + UP * 84], 9, 9, 32, W.BLUE, normal=g0), w.plate(c + s * (32 * i) + UP * 102, g0, UP, (24, 20, 34), JADE if i % 2 else RUBY)) for i in range(-2, 3)]


def room_(w):
    c0 = np.array([770.0, 190.0, -20.0]); n = W.unit(np.array([-0.62, 0, 0.78])); s = W.unit(np.cross(UP, n)); w.part = "window frame"; [w.rod([c0 + s * 122 * a + UP * 165 * b, c0 + s * 122 * c + UP * 165 * d], 20, 26, 54, GOLD, normal=n) for a, b, c, d in ((-1, -1, -1, 1), (1, -1, 1, 1), (-1, 1, 1, 1), (-1, -1, 1, -1), (0, -1, 0, 1), (-1, 0, 1, 0))]
    w.part = "star in the window"; [w.plate(c0 + s * x + UP * y - n * 4 + W.unit(UP + s * a) * 13, n, W.unit(UP + s * a), (7, 8, 20), W.BLUE) for x, y in ((-62, 104), (62, 40), (62, 118), (-62, 30)) for a in (-1.7, 0, 1.7)]; w.part = "sea in the window"; [w.plate(c0 + s * (-94 + 38 * i) + UP * (-44 - 34 * j + 6 * math.sin(i * 1.7 + j)) - n * 8, n, s, (28, 9, 36), JADE if (i + j) % 2 else W.BLUE) for i in range(6) for j in range(4)]
    w.part = "curtain"; [[w.plate(c0 + s * e * (152 + 20 * i) + UP * (140 - 62 * j) + n * (16 + 9 * (i % 2)), W.unit(n + s * 0.4 * (-1) ** i), UP, (21, 12, 58), RUBY) for i in range(3) for j in range(6)] for e in (-1, 1)]
    c0 = np.array([-770.0, 60.0, -20.0]); n = W.unit(np.array([0.62, 0, 0.78])); s = W.unit(np.cross(UP, n)); w.part = "wardrobe"; [w.plate(c0 + s * (-105 + 42 * i) + UP * (-390 + 78 * j), n, UP, (40, 20, 74), GOLD if i in (0, 5) or j in (0, 9) else RUBY if (i + j) % 2 else JADE) for i in range(6) for j in range(10)]; [w.plate(c0 + s * 52 * i + UP * (372 - 5 * i * i), n, s, (32, 34, 50), GOLD) for i in range(-2, 3)]; w.part = "knob"; [orb(w, c0 + s * 22 * e + n * 26, 13, 8, W.BLUE, 7) for e in (-1, 1)]
    c = np.array([615.0, -350.0, 350.0]); w.part = "jug"; [w.ring(c + UP * (18 + 23 * m), UP, (30, 40, 40, 28, 22, 30)[m], 22, 13, (12, 15, 15, 11, 9, 12)[m], W.BLUE if m != 2 else JADE) for m in range(6)]; w.part = "washstand"; [w.plate(c + np.array([52.0 * i, 0, 52.0 * j]), UP, X, (50, 15, 50), GOLD) for i in (-1, 0, 1) for j in (-1, 0, 1)]; [w.rod([c + np.array([68.0 * a, -14.0, 68.0 * b]), c + np.array([68.0 * a, -230.0, 68.0 * b])], 16, 16, 50, GOLD, normal=X) for a in (-1, 1) for b in (-1, 1)]
    w.part = "striped paper"; [[w.plate(p + UP * (-420 + 96 * j), n, UP, (84, 11, 88), (W.BLUE, JADE, W.BLUE, RUBY)[q % 4]) for j in range(9) if np.linalg.norm(p + UP * (-420 + 96 * j)) < 1010] for q, p, n in back(880.0, 32, 0.96, 2.04)]
    w.part = "board of the floor"; ground(w, lambda m, q: GOLD if q % 3 == 0 else JADE if q % 3 == 1 else W.BLUE)


def build(w):
    moon(w)
    pair(w)
    bed(w)
    room_(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the moon", "eyelid of the moon", "yawn of the moon", "nose of the moon", "crater of the moon", "nightcap of the moon", "tassel", "moon", "mouth of the landlady", "curler", "covered plate", "landlady", "apron", "moustache of the lodger", "bowler hat", "case of brushes", "lodger", "slipper", "patchwork quilt", "hanging side of the quilt", "pillow", "brass bed", "star in the window", "sea in the window", "window frame", "curtain", "knob", "wardrobe", "jug", "washstand", "striped paper", "board of the floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "PaperChains", "cytoplasm": ("Feather", "streams"), "sky": "Nothingelseon"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
