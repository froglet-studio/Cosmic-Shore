"""A field on a fine morning, with a balloon in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "onefootonthefloor"
SEED = 5666
NAME = "She Is Keeping One Foot on the Floor"
DESCRIPTION = "The core is her head. It is only that they have to ask everybody. It is about the balloon. The man has been very nice, and he has turned the clipboard round so that nobody can see, and he has asked her if she has got anything in her pockets. She has given him a comb. She had a light breakfast. She has always been told that she is a big girl who carries it well. She has her good hat on, and she is looking straight at the church, and she has kept one foot on the floor, and the needle says eleven stone. He knows, and she knows that he knows. The stork who flies it has gone all round, and had a look at the ropes, and let out some sand. He says that he has always thought that eleven stone is just about right."
ORIGIN = {
    "maker": "her head",
    "today": "which is looking straight at the church",
    "needs": "a hippopotamus with small ears, big nostrils, two square teeth and a straw hat with cherries, one great foot with toenails on the floor in front, a man in a top hat with a clipboard, a stork in goggles and a scarf, a great dial with a needle, a scale plate with chains, a striped balloon with a basket, bags of sand, a church, bunting, trees and the grass",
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


def hippo(w):
    w.part = "eye of the hippo"; [disc(w, 0.35 * e, 0.36, ((56, 26, W.BLUE), (32, 24, JADE), (12, 22, RUBY)), 514) for e in (-1, 1)]; w.part = "lash of the hippo"; [w.plate(F(0.35 * e + 0.17 * math.sin(a), 0.36 + 0.17 * math.cos(a)) * 526, F(0.35 * e, 0.36), W.unit(UP * math.cos(a) + X * math.sin(a)), (12, 13, 42), RUBY) for e in (-1, 1) for a in (-0.8, -0.4, 0, 0.4, 0.8)]
    d = F(0, -0.24); s = X; u = W.unit(np.cross(d, s)); w.part = "nostril of the hippo"; [w.ring(d * 604 + s * 104 * e + u * 66, d, 34, 26, 25, 13, RUBY) for e in (-1, 1)]; w.part = "smile of the hippo"; [w.plate(d * 606 + s * 34 * q - u * (74 - 1.5 * q * q), d, W.unit(s + u * 0.09 * q), (17, 18, 32), RUBY) for q in range(-5, 6)]; w.part = "tooth of the hippo"; [w.plate(d * 612 + s * 84 * e - u * 40, d, u, (42, 20, 44), W.BLUE) for e in (-1, 1)]
    w.part = "nose of the hippo"
    for m, (rx, ry, z) in enumerate(((272, 172, 505), (268, 170, 535), (252, 158, 563), (222, 134, 586))):
        n_ = 44 - 3 * m; [w.plate(d * z + s * math.cos(a) * rx + u * math.sin(a) * ry, W.unit(s * math.cos(a) * ry + u * math.sin(a) * rx + d * 90 * m), W.unit(-s * math.sin(a) * rx + u * math.cos(a) * ry), (30, 26, 2 * math.pi * (rx + ry) / 2 / n_ * 0.94), GOLD if m % 2 else RUBY if m == 0 else GOLD) for a in 2 * math.pi * np.arange(n_) / n_]
    [w.plate(d * 588 + s * 48 * i + u * 46 * j, d, u, (45, 13, 43), GOLD) for i in range(-4, 5) for j in range(-2, 3) if (48 * i / 212) ** 2 + (46 * j / 126) ** 2 < 1]
    w.part = "ear of the hippo"; [[w.ring(np.array([e * (470 + 10 * m), 318.0, 60.0 + 12 * m]), W.unit(np.array([e * 0.35, 0.1, 0.93])), 64 - 26 * m, 24, 26, 15 - 6 * m, RUBY if m else GOLD) for m in range(2)] for e in (-1, 1)]
    w.part = "straw hat"; [w.ring(UP * (440 + 12 * m), UP, 350 + 72 * m, 15, 66, 40 + 8 * m, GOLD if m % 2 else W.BLUE) for m in range(2)]; [w.ring(UP * (482 + 46 * m), UP, (254, 246, 226)[m], 43, 26, (31, 30, 28)[m], RUBY if m == 0 else W.BLUE) for m in range(3)]; [w.ring(UP * 632, UP, 196 - 70 * m, 17, 66, 22 - 7 * m, W.BLUE) for m in range(3)]; w.part = "cherry on the hat"; [orb(w, np.array([x, 492.0, z]), 24, 12, RUBY, 11) for x, z in ((-150, 300), (-98, 322), (-124, 268))]; [w.plate(np.array([x, 540.0, 300.0]), Z, W.unit(UP + X * v), (8, 8, 52), JADE) for x, v in ((-138, 0.4), (-110, -0.4))]
    w.part = "hippo"; shell(w, lambda d: GOLD if d[1] > -0.75 else RUBY, 24, 482.0, 62)
    c = np.array([0.0, GROUND + 24, 700.0]); w.part = "toenail"; [w.plate(c + np.array([44.0 * i, 26.0, 98.0 - 9 * i * i]), W.unit(Z + UP * 0.3 + X * 0.2 * i), UP, (34, 15, 40), W.BLUE) for i in (-1.5, -0.5, 0.5, 1.5)]; w.part = "one great foot"; [w.ring(c + UP * (18 + 38 * m) - Z * 20 * m, UP, (98, 88, 82, 82)[m], 36, 22, (20, 18, 17, 17)[m], GOLD) for m in range(4)]


def people(w):
    k = 1.42; h = np.array([-358.0, -190.0, 655.0]); f, s, u = look(w, h, (0.36, 0.20, 0.91), k, GOLD, JADE, "o"); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "moustache of the man"; [w.plate(h + (f * 64 + s * e * (15 + 21 * m) - u * (30 - 5 * m * m)) * k, f, W.unit(s * e + u * 0.35 * m), (22 - 5 * m, 14, 25), RUBY) for e in (-1, 1) for m in range(3)]; w.part = "top hat"; [w.ring(h + u * (46 + (0 if m == 0 else 4 + 24 * m)) * k, u, (80, 52, 52, 54)[m] * k, 15 if m == 0 else 33, 34 if m == 0 else 19, (21, 17, 17, 17)[m], GOLD if m == 1 else RUBY) for m in range(4)]; w.ring(h + u * 134 * k, u, 34 * k, 12, 52, 11, RUBY)
    w.part = "man with a clipboard"; coat(w, h, k, 6, RUBY, (44, 64, 72, 76, 82, 88), W.BLUE); g1 = arm(w, h, s, 1, f, k, (112, -120, 26), (54, -138, 114), RUBY); g2 = arm(w, h, s, -1, f, k, (112, -120, 26), (54, -138, 114), RUBY); w.part = "clipboard"; c = (g1 + g2) / 2 + UP * 22 + g0 * 14; [w.plate(c + s * 36 * i + UP * 40 * j, g0, UP, (33, 11, 37), GOLD) for i in (-1, 0, 1) for j in (-1, 0, 1)]; w.plate(c + UP * 68, g0, s, (15, 17, 50), W.BLUE); w.part = "comb"; w.plate(c + g0 * 12 + UP * 14, g0, s, (12, 8, 74), JADE); [w.plate(c + g0 * 12 + s * (11 * i) - UP * 8, g0, UP, (6, 7, 26), JADE) for i in range(-3, 4)]
    h = np.array([356.0, -175.0, 655.0]); f = W.unit(np.array([-0.36, 0.20, 0.91])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "goggles of the stork"; [(w.ring(h + f * 68 + s * 36 * e + u * 16, W.unit(f + s * 0.25 * e), 34, 17, 14, 14, GOLD), w.ring(h + f * 70 + s * 36 * e + u * 16, W.unit(f + s * 0.25 * e), 14, 12, 17, 8, W.BLUE), w.plate(h + f * 80 + s * 36 * e + u * 16, f, u, (10, 12, 14), RUBY)) for e in (-1, 1)]; w.part = "beak of the stork"; [w.ring(h + f * (78 + 32 * m) - u * (18 + 13 * m), W.unit(f - u * 0.42), 27 - 4.4 * m, 32, 15, 10 - m, RUBY) for m in range(6)]
    w.part = "leather cap of the stork"; [w.ring(h + u * (38 + 22 * m) - f * 6, u, (68, 56, 32)[m], 24, 20 if m < 2 else 34, (16, 14, 9)[m], JADE) for m in range(3)]; w.part = "stork"; orb(w, h, 64, 30, W.BLUE, 15); [w.ring(h - UP * (70 + 27 * m) - g0 * 5 * m, UP, 34, 25, 16, 10, W.BLUE) for m in range(2)]; w.part = "scarf of the stork"; [w.ring(h - UP * (120 + 23 * m), UP, 46 + 8 * m, 22, 22, 13, RUBY if m % 2 else GOLD) for m in range(2)]; [w.plate(h - UP * (128 + 6 * i) + s * (70 + 38 * i) - g0 * 10, W.unit(g0 + UP * 0.2 * math.sin(i)), s, (32, 12, 36), RUBY if i % 2 else GOLD) for i in range(4)]
    w.part = "stork"; [w.ring(h - UP * (166 + 29 * m) - g0 * 13 * m, UP, (64, 82, 94, 98, 88, 62)[m], 27, 19, (14, 18, 20, 21, 19, 14)[m], W.BLUE) for m in range(6)]; w.part = "wing of the stork"; [[w.rod([h - UP * (180 + 28 * i) + s * e * (92 + 5 * i) + g0 * 40, h - UP * (214 + 30 * i) + s * e * (104 + 4 * i) - g0 * 40, h - UP * (262 + 30 * i) + s * e * 92 - g0 * 120], 25, 13, 46, JADE if i > 1 else W.BLUE, normal=s) for i in range(4)] for e in (-1, 1)]


def field(w):
    c = np.array([-745.0, 215.0, 210.0]); n = W.unit(np.array([0.5, -0.03, 0.86])); s = W.unit(np.cross(UP, n)); w.part = "needle of the dial"; a = -2.35; d = UP * math.cos(a) + s * math.sin(a); w.rod([c + n * 14 - d * 26, c + n * 14 + d * 92], 13, 11, 40, RUBY, normal=n); w.ring(c + n * 14, n, 15, 14, 14, 8, GOLD); w.part = "mark on the dial"; [w.plate(c + (UP * math.cos(b) + s * math.sin(b)) * 101, n, UP * math.cos(b) + s * math.sin(b), (9, 10, 22), W.BLUE) for b in np.linspace(-2.45, 2.45, 13)]; w.part = "dial"; w.ring(c, n, 142, 24, 27, 34, GOLD); w.ring(c - n * 12, n, 66, 9, 118, 18, JADE); w.part = "post of the scales"; w.rod([c - UP * 150, c - UP * 800], 38, 34, 62, RUBY, normal=n)
    w.part = "plate of the scales"; [w.ring(UP * -500, UP, R, 20, 62, int(R / 11), W.BLUE if m % 2 else JADE) for m, R in enumerate((240, 306, 372))]; w.part = "chain of the scales"; [[w.ring(np.array([e * (400 + 19 * i), -480.0 + 34 * i, 60.0 - 2 * i]), W.unit(X + Z * (i % 2) * 2 - X * (i % 2)), 13, 10, 9, 7, GOLD) for i in range(18)] for e in (-1, 1) if e < 0]
    c = np.array([735.0, 400.0, -60.0]); w.part = "striped balloon"
    for m in range(12): v = -1.05 + 0.205 * m; R = 212 * math.cos(v) * (1 if v > -0.3 else 1 - 0.28 * (-0.3 - v)); n_ = 24; [w.plate(c + np.array([math.cos(a) * R, 212 * math.sin(v) * 1.08, math.sin(a) * R]), W.unit(np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)])), W.unit(np.array([-math.cos(a) * math.sin(v), math.cos(v), -math.sin(a) * math.sin(v)])), (max(9, 2 * math.pi * R / n_ * 0.94), 11, 43), (RUBY, W.BLUE, GOLD)[(q // 2) % 3]) for q, a in enumerate(2 * math.pi * np.arange(n_) / n_) if np.linalg.norm(c + np.array([math.cos(a) * R, 212 * math.sin(v) * 1.08, math.sin(a) * R])) < 1035]
    b = c - UP * 400; w.part = "rope of the balloon"; [w.rod([b + np.array([38 * math.cos(a), 34.0, 38 * math.sin(a)]), c + np.array([100 * math.cos(a), -198.0, 100 * math.sin(a)])], 7, 7, 46, W.BLUE, normal=Z) for a in 2 * math.pi * np.arange(6) / 6]; w.part = "basket"; [w.ring(b + UP * (-44 + 24 * m), UP, 54 + 3 * m, 21, 15, 14, GOLD if m % 2 else RUBY) for m in range(4)]; w.part = "bag of sand"; [w.ring(b + np.array([84 * math.cos(a), -34.0 + 22 * m, 84 * math.sin(a)]), UP, 19 - 6 * m, 21, 13, 7, JADE) for a in 2 * math.pi * np.arange(5) / 5 for m in (0, 1)]; w.part = "rope to the ground"; [w.rod([b - UP * 60 + X * 40 * e, b + np.array([e * 90.0, -560.0, 60.0])], 7, 7, 52, W.BLUE, normal=Z) for e in (-1, 1)]
    w.part = "bag of sand"; [w.ring(np.array([x, GROUND + 26 + 25 * m, z]), UP, (36, 40, 24)[m], 24, 18, (11, 12, 8)[m], JADE) for x, z in ((600.0, 420.0), (690.0, 330.0), (-590.0, 440.0), (-170.0, 800.0), (180.0, 800.0)) for m in range(3)]
    c = np.array([-600.0, -420.0, -560.0]); w.part = "church"; [w.plate(c + np.array([44.0 * i, 60.0 * j, 0]), Z, UP, (42, 90, 57), W.BLUE if (i + j) % 2 else JADE) for i in range(-2, 3) for j in range(-1, 3)]; [w.plate(c + np.array([-130.0 + 0, 60.0 * j, 0]) + X * 24 * i, Z, UP, (46, 60, 57), W.BLUE) for i in (-0.5, 0.5) for j in range(-1, 7)]; [w.ring(c + np.array([-130.0, 420 + 44 * m, 0]), UP, 44 - 13 * m, 42, 20, 9 - 2 * m, RUBY) for m in range(4)]
    for q, p, n in back(910.0, 25, 0.93, 2.07): s = np.cross(UP, n); w.part = "tree by the field"; H = 2 + (q * 7) % 3; [w.ring(p + UP * (GROUND + 120 + 62 * m), UP, 62 - 13 * m, 54, 24, 12 - 2 * m, JADE if (q + m) % 3 else GOLD) for m in range(H)]; w.rod([p + UP * (GROUND + 20), p + UP * (GROUND + 90)], 24, 24, 34, RUBY, normal=n)
    w.part = "bunting"
    for e in (-1, 1):
        A, B = np.array([e * 430.0, 560.0, 430.0]), np.array([e * 840.0, 330.0 if e > 0 else 470.0, 150.0 if e < 0 else 330.0])
        for i in range(9): t = (i + 0.5) / 9; o = A + (B - A) * t - UP * 70 * math.sin(math.pi * t); w.plate(o, Z, W.unit(B - A), (7, 7, np.linalg.norm(B - A) / 9 * 0.94), W.BLUE); [w.plate(o - UP * (16 + 14 * m), Z, X, (13, 8, 36 - 13 * m), (RUBY, GOLD, JADE)[i % 3]) for m in range(3)]
    w.part = "grass"; ground(w, lambda m, q: JADE if (q + m) % 3 else GOLD if (q * 3 + m) % 7 == 0 else W.BLUE)


def build(w):
    hippo(w)
    people(w)
    field(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the hippo", "lash of the hippo", "nostril of the hippo", "smile of the hippo", "tooth of the hippo", "nose of the hippo", "ear of the hippo", "cherry on the hat", "straw hat", "hippo", "toenail", "one great foot", "moustache of the man", "top hat", "comb", "clipboard", "man with a clipboard", "goggles of the stork", "beak of the stork", "leather cap of the stork", "scarf of the stork", "stork", "wing of the stork", "needle of the dial", "mark on the dial", "dial", "post of the scales", "plate of the scales", "chain of the scales", "striped balloon", "rope of the balloon", "basket", "bag of sand", "rope to the ground", "church", "bunting", "tree by the field", "grass")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Balloons", "membrane": "Kites", "cytoplasm": ("Partytrick", "streams"), "sky": "Kiteflyers"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Bee", "element": "Time", "count": 4},
    {"species": "Macaw", "element": "Charge", "count": 4},
    {"species": "Osprey", "element": "Space", "count": 4},
]
HIVES = []
