"""A fancy dress party in the back room, at about nine o'clock."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "comeaseachother"
SEED = 5677
NAME = "They Have Both Come as Each Other"
DESCRIPTION = "The core is the cat, and he has come as a mouse. The ears are two plates. He has been practising being small. He has had to say excuse me all evening, and he has been offered cheese eleven times, and he has got to like it. The mouse has come as a cat. She has got paper ears and a fierce face done in felt pen, and she walked straight in by the front door, and the dog got out of her way. She has never been anywhere by the front door before. She has had the good chair since eight. The dog has come as a postman. It has been a very bad night for him, because every time that he goes past the mirror he has to bark. They are going to give a prize, and then everybody has got to take off the ears and go home, and those two have both said that there is no hurry."
ORIGIN = {
    "maker": "a cat who has come as a mouse",
    "today": "with two plates tied on for ears",
    "needs": "a cat's face with two round plates for ears, a pink paper nose and a string under his chin, a mouse in a striped jacket with paper cat's ears and drawn on fangs, a dog in a postman's cap with a bag of letters, a bowl of punch, a cheese with a knife in it, a silver cup, a mirror ball, paper chains, streamers and a checked floor",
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


def cat(w):
    w.part = "eye of the cat"; [(disc(w, 0.29 * e, 0.10, ((82, 28, GOLD), (54, 26, GOLD)), 516), [w.plate(F(0.29 * e, 0.10 + 0.055 * v) * 530, F(0.29 * e, 0.10), UP, (24 - 7 * abs(v), 22, 27), RUBY) for v in (-1, 0, 1)]) for e in (-1, 1)]; w.part = "paper nose"; d = F(0, -0.13); [w.ring(d * (520 + 24 * m), d, (66, 60, 42)[m], 25, 24, (20, 18, 13)[m], RUBY) for m in range(3)]; orb(w, d * 588, 22, 12, RUBY, 9)
    w.part = "whisker of the cat"; [w.rod([F(e * 0.24, -0.20 - 0.05 * j) * 528, F(e * 0.50, -0.17 - 0.10 * j) * 524, F(e * 0.74, -0.12 - 0.17 * j) * 520], 11, 14, 44, W.BLUE, normal=Z) for e in (-1, 1) for j in (0, 1, 2)]; w.part = "smile of the cat"; lay(w, [(-0.30, -0.32), (-0.20, -0.42), (-0.08, -0.44), (0, -0.36), (0.08, -0.44), (0.20, -0.42), (0.30, -0.32)], 22, RUBY, 516)
    w.part = "stripe of the cat"; [lay(w, [(0.16 * i, 0.62), (0.12 * i, 0.46)], 24, RUBY, 510) for i in (-1, 0, 1)]; [lay(w, [(e * 0.88, y), (e * 0.70, y - 0.03)], 22, RUBY, 510) for e in (-1, 1) for y in (0.28, 0.12, -0.46)]
    w.part = "plate for an ear"
    for e in (-1, 1): c = np.array([e * 415.0, 455.0, 40.0]); n = W.unit(np.array([-e * 0.10, -0.10, 1.0])); [w.ring(c + n * 7 * m, n, (178, 132, 78, 26)[m], 18, 44, (34, 26, 16, 6)[m], (W.BLUE, JADE, W.BLUE, JADE)[m]) for m in range(4)]
    w.part = "string under his chin"; [w.plate(np.array([math.sin(a) * 515, math.cos(a) * 515, 110.0]), np.array([math.sin(a), math.cos(a), 0]), np.array([math.cos(a), -math.sin(a), 0]), (13, 11, 52), W.BLUE) for a in np.linspace(1.0, 2 * math.pi - 1.0, 40)]; w.part = "cat"; shell(w, lambda d: JADE, 25, 482.0, 60)


def guests(w):
    h = np.array([356.0, -212.0, 665.0]); f = W.unit(np.array([-0.36, 0.20, 0.91])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the mouse"; [(w.ring(h + f * 66 + s * 38 * e + u * 20, f, 27, 16, 18, 13, W.BLUE), w.ring(h + f * 76 + s * 37 * e + u * 20, f, 10, 14, 12, 7, RUBY)) for e in (-1, 1)]; w.part = "fierce eyebrow"; [w.plate(h + f * 76 + s * 40 * e + u * 58, f, W.unit(s * e + u * 0.5), (15, 14, 56), RUBY) for e in (-1, 1)]; w.part = "fang in felt pen"; [w.plate(h + f * 72 + s * 15 * q - u * (34 + 9 * (q % 2)), f, W.unit(s + u * (0.6 if q % 2 else -0.6)), (9, 12, 17), RUBY) for q in range(-3, 4)]; w.part = "nose of the mouse"; [w.ring(h + f * (78 + 17 * m) - u * 10, f, 20 - 7 * m, 17, 13, 8 - m, W.BLUE if not m else RUBY) for m in range(2)]
    w.part = "felt pen whisker"; [w.plate(h + f * 62 + s * e * (56 + 0 * j) - u * (14 + 15 * j), W.unit(f + s * e * 0.5), W.unit(s * e - u * 0.2 * (j - 1)), (7, 9, 46), RUBY) for e in (-1, 1) for j in range(3)]; w.part = "paper ear of a cat"; [[w.plate(h + u * (74 + 28 * j) + s * (e * 46 + 21 * v), f, u, (20, 12, 27), GOLD if j else JADE) for j in range(4) for v in np.arange(-1.5 + 0.5 * j, 1.6 - 0.5 * j)] for e in (-1, 1)]; w.part = "round ear underneath"; [w.ring(h + u * 54 + s * e * 92 - f * 14, W.unit(f + s * e * 0.1), 38, 16, 30, 12, W.BLUE) for e in (-1, 1)]
    w.part = "mouse"; orb(w, h, 68, 32, W.BLUE, 15); w.part = "striped jacket"; [w.ring(h - UP * (82 + 25 * m) - g0 * 5 * m, UP, (54, 78, 92, 98, 102, 104, 100, 86)[m], 23, 21, (14, 18, 21, 22, 22, 23, 22, 19)[m], GOLD if m % 2 else RUBY) for m in range(8)]; [w.rod([h - UP * 118 + s * e * 88, h - UP * 170 + s * e * 122 + g0 * 30, h - UP * 198 + s * e * 78 + g0 * 92], 30, 30, 36, GOLD, normal=s) for e in (-1, 1)]; w.part = "string tail"; P = [h - UP * 250 + s * (96 + 40 * i) - g0 * 20 + UP * (16 * i + 9 * i * i) for i in range(6)]; w.rod(P, 17, 17, 38, W.BLUE, normal=g0)
    h = np.array([-356.0, -196.0, 655.0]); f = W.unit(np.array([0.36, 0.18, 0.91])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the dog"; [(w.ring(h + f * 72 + s * 40 * e + u * 26, f, 25, 16, 17, 12, W.BLUE), w.plate(h + f * 82 + s * 37 * e + u * 24, f, u, (14, 13, 18), RUBY)) for e in (-1, 1)]; w.part = "nose of the dog"; [w.ring(h + f * (78 + 24 * m) - u * (20 + 3 * m), f, 46 - 6 * m, 24, 22, 14 - m, W.BLUE) for m in range(2)]; orb(w, h + f * 130 - u * 10, 20, 11, RUBY, 9); [w.plate(h + f * 122 - u * (46 + 0 * q) + s * 13 * q, f, s, (9, 11, 14), RUBY) for q in (-1, 0, 1)]
    w.part = "ear of the dog"; [[w.plate(h + s * e * (78 + 11 * j - 2 * j * j) + u * (40 - 32 * j), W.unit(s * e + f * 0.4), u, (52 - 5 * abs(j - 2), 15, 31), RUBY) for j in range(5)] for e in (-1, 1)]; w.part = "postman's cap"; [w.ring(h + u * (64 + 24 * m), u, (72, 86, 50)[m], 24, 21 if m < 2 else 70, (19, 22, 13)[m], (JADE, RUBY, RUBY)[m]) for m in range(3)]; w.plate(h + u * 58 + f * 92, W.unit(u + f * 0.4), s, (42, 12, 104), JADE); w.ring(h + u * 82 + f * 84, f, 15, 12, 14, 9, GOLD); w.part = "dog"; orb(w, h, 72, 35, GOLD, 15)
    w.part = "coat of the dog"; coat(w, h - UP * 6, 1.4, 6, JADE, (48, 68, 78, 82, 88, 92), W.BLUE); arm(w, h, s, 1, f, 1.4, (116, -124, 26), (92, -186, 74), JADE); g = arm(w, h, s, -1, f, 1.4, (116, -124, 26), (60, -110, 110), JADE); w.part = "letter of the dog"; [w.plate(g + g0 * 28 + s * (-18 + 36 * i) + UP * 12, W.unit(g0 + UP * 0.2), UP, (34, 9, 52), W.BLUE) for i in (0, 1)]


def party(w):
    c = np.array([0.0, -530.0, 760.0]); w.part = "silver cup"; [w.ring(c + UP * y + X * 100, UP, R, 21, 12, n_, W.BLUE) for y, R, n_ in ((-24, 34, 11), (0, 12, 6), (24, 20, 8), (47, 38, 12), (70, 46, 14))]; w.part = "cheese with a knife in it"; [w.plate(c + np.array([-84.0 + 30 * i, -6.0 + 34 * j, 62.0 - 9 * i]), W.unit(Z + X * 0.3), X, (31, 15, 29), GOLD) for i in range(4) for j in range(2)]; [w.ring(c + np.array([-70.0 + 38 * i, 6.0 + 16 * (i % 2), 76.0 - 11 * i]), W.unit(Z + X * 0.3), 9, 10, 8, 7, RUBY) for i in range(3)]; w.rod([c + np.array([-40.0, 48.0, 20.0]), c + np.array([-40.0, 118.0, 20.0])], 15, 7, 44, W.BLUE, normal=Z); [w.ring(c - UP * 34 - X * 36, UP, 92, 10, 42, 22, JADE)]
    w.part = "mirror ball"; b = np.array([0.0, 815.0, 210.0]); orb(w, b, 84, 27, W.BLUE, 9); w.ring(b, UP, 95, 26, 12, 24, JADE); w.rod([b + UP * 90, b + UP * 165], 9, 9, 36, GOLD, normal=Z); w.part = "spot of light"; r = np.random.default_rng(4); [w.plate(np.array([math.sin(a) * R, y, math.cos(a) * R]) * 1.0, W.unit(np.array([-math.sin(a), -y / R, -math.cos(a)])), UP, (34, 9, 34), (W.BLUE, GOLD, RUBY)[i % 3]) for i in range(40) for a, y, R in ((r.uniform(math.pi * 0.40, math.pi * 1.60), r.uniform(-300, 480), 838.0),)]
    w.part = "streamer"; [w.rod([np.array([e * (300 + 90 * q), 760.0 - 120 * q - 0 * q, 120.0]), np.array([e * (420 + 95 * q), 640.0 - 125 * q, 170.0]), np.array([e * (400 + 105 * q), 540.0 - 125 * q, 190.0]), np.array([e * (520 + 95 * q), 440.0 - 125 * q, 200.0])], 26, 9, 44, (RUBY, GOLD, JADE, W.BLUE)[q], normal=Z) for e in (-1, 1) for q in range(4)]
    w.part = "punch bowl"; c = np.array([660.0, -430.0, 330.0]); [w.ring(c + UP * (26 * m), UP, (44, 76, 96, 104)[m], 25, 15, (12, 19, 23, 25)[m], W.BLUE if m % 2 else RUBY) for m in range(4)]; [w.ring(c + UP * 72, UP, 78 - 38 * m, 10, 34, 18 - 8 * m, GOLD) for m in range(2)]; w.part = "table"; [w.plate(c + np.array([64.0 * i, -28.0, 64.0 * j]), UP, X, (61, 16, 61), JADE) for i in (-1, 0, 1) for j in (-1, 0, 1)]; [w.rod([c + np.array([80.0 * a, -40.0, 80.0 * b]), c + np.array([80.0 * a, -160.0, 80.0 * b])], 18, 18, 52, JADE, normal=X) for a in (-1, 1) for b in (-1, 1)]
    w.part = "good chair"; c = np.array([-680.0, -470.0, 330.0]); g = W.unit(np.array([0.4, 0, 0.92])); q = np.cross(UP, g); [w.plate(c + q * 50 * i + UP * 56 * j - g * 60, g, UP, (47, 24, 53), RUBY if (i + j) % 2 else GOLD) for i in (-1, 0, 1) for j in range(1, 5)]; [w.plate(c + q * 50 * i + UP * 10 + g * (-10 + 50 * j), UP, g, (47, 28, 48), RUBY) for i in (-1, 0, 1) for j in (0, 1)]; [w.plate(c + q * 92 * e + UP * 52 + g * 18, UP, g, (30, 30, 116), GOLD) for e in (-1, 1)]; w.part = "wall of the room"; [[w.plate(p + UP * (-420 + 96 * j), n, UP, (86, 11, 90), (JADE if j < 3 else W.BLUE if q % 2 else RUBY)) for j in range(9) if np.linalg.norm(p + UP * (-420 + 96 * j)) < 1010] for q, p, n in back(910.0, 32, 0.96, 2.04)]
    w.part = "checked floor"; ground(w, lambda m, q: GOLD if (q + m) % 2 else W.BLUE if q % 4 else RUBY)


def build(w):
    cat(w)
    guests(w)
    party(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the cat", "paper nose", "whisker of the cat", "smile of the cat", "stripe of the cat", "string under his chin", "plate for an ear", "cat", "eye of the mouse", "fierce eyebrow", "fang in felt pen", "nose of the mouse", "felt pen whisker", "paper ear of a cat", "round ear underneath", "mouse", "striped jacket", "string tail", "eye of the dog", "nose of the dog", "postman's cap", "letter of the dog", "ear of the dog", "dog", "coat of the dog", "silver cup", "cheese with a knife in it", "mirror ball", "streamer", "punch bowl", "table", "good chair", "spot of light", "wall of the room", "checked floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Masks", "membrane": "Heisstandingin", "cytoplasm": ("Confetti", "clumps"), "sky": "Nothingelseon"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
