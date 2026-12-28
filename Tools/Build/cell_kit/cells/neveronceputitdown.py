"""A stone admiral in a square, and everybody who lives on him."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "neveronceputitdown"
SEED = 5632
NAME = "He Has Never Once Put It Down"
DESCRIPTION = "The core is his head, and it is mostly pigeons. He has been pointing at the enemy for a hundred and ninety years. It is a shoe shop now. He was very fierce, they say, and he had a wooden leg, and nobody ever saw him smile. There is a nest in his hat, and somebody has put a traffic cone on top of that. Every evening the starlings come in to sleep on the arm, all along it, pushing up, and it gets so heavy, and he has never once put it down, because the little ones are at the end. A man came from the council to see whether it was safe. He stayed until it got dark. He looked at it for a long time, and then he wrote down that it was sound."
ORIGIN = {
    "maker": "the admiral",
    "today": "who has been pointing at the enemy for a hundred and ninety years",
    "needs": "a stone admiral whose head is the core, with a great moustache and a hat with a nest and a traffic cone on it, his arm held out with ten starlings asleep along it, a pigeon as big as a man, pigeons on his shoulders and his hat, a man from the council with a clipboard, a square of houses with lit windows, lamp posts and paving",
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


def bird(w, c, f, k, t, beak, name, down=0.0):
    f = W.unit(np.array([f[0], 0, f[2]], float)); s = np.cross(UP, f); g = W.unit(f + UP * 0.8); w.part = "beak"; h = c + (g * 44 + UP * 12) * k; w.plate(h + (f * 29 - UP * 5) * k, UP, f, (9 * k, 9 * k, 21 * k), beak); w.part = "eye of a bird"; [w.ring(h + (s * 21 * e + f * 9 + UP * 4) * k, s * e, 6.5 * k, 8, 6 * k, 6, beak) for e in (-1, 1)]; w.part = name
    for m, r in enumerate((13, 26, 32, 30, 24)): w.ring(c + g * (-36 + 19 * m) * k, g, r * k, 17 * k, 11, max(7, int(r * k / 4.4)), t)
    w.ring(h - UP * 7 * k, UP, 16 * k, 15 * k, 11, 8, t); w.ring(h + UP * 9 * k, UP, 13 * k, 14 * k, 12, 7, t); w.plate(c - g * 66 * k, W.unit(np.cross(s, g)), g, (24 * k, 9, 38 * k), t)
    w.rod([c - UP * 30 * k + s * 9 * k, c - UP * 48 * k + s * 9 * k], 6 * k, 6 * k, 18 * k, beak, normal=f)


def admiral(w):
    w.part = "eye of the admiral"
    for e in (-1, 1): disc(w, 0.28 * e, 0.06, ((58, 26, JADE), (34, 20, JADE)), 508); disc(w, 0.28 * e, 0.05, ((13, 24, RUBY),), 526)
    w.part = "eyebrow of the admiral"
    for e in (-1, 1): lay(w, [(e * (0.09 + 0.08 * t), 0.19 + 0.045 * t + (0.03 if t == 4 else 0)) for t in range(6)], 46, GOLD, 520)
    w.part = "nose of the admiral"; [w.ring(np.array([0, 10.0 - 32 * m, 518 + 13 * m]), W.unit(Z + UP * 0.2), 24 + 8 * m, 24, 20, 9 + m, W.BLUE) for m in range(4)]
    w.part = "moustache"
    for e in (-1, 1):
        P = [F(e * (0.05 + 0.115 * t), -0.27 - 0.10 * math.sin(t * 0.62) + 0.032 * max(0, t - 4) ** 1.7) for t in range(8)]
        for i, (a, b) in enumerate(zip(P, P[1:])): c = (a + b) / 2; g = W.unit(b - a); [w.plate(c * 524 + np.cross(c, g) * 25 * j, c, g, (24, 24, 54), GOLD) for j in ((-1, 0, 1) if i < 5 else (0,))]
    w.part = "hat of the admiral"
    for z, l in ((250.0, 0), (180.0, 1)):
        for q in range(-9, 10):
            x = 72.0 * q; top = 372 + 300 * math.cos(q / 9 * 1.35) ** 1.0; lo = 330 + 0.9 * abs(x) * 0.25; n = max(1, int((top - lo) / 50))
            for m in range(n): c = np.array([x, lo + (top - lo) * (m + 0.5) / n, z - 0.12 * abs(x)]); (w.plate(c, Z, UP, (68, 17, (top - lo) / n - 3), RUBY if l or m < n - 1 else GOLD) if np.linalg.norm(c) > 505 else None)
    c = np.array([0, 520.0, 275.0]); w.ring(c, Z, 52, 16, 14, 14, GOLD); w.ring(c, Z, 22, 20, 14, 8, W.BLUE); w.part = "traffic cone"; o = UP * 716 + Z * 200
    for m in range(6): w.ring(o + UP * 31 * m, UP, 62 - 9.5 * m, 29, 13, max(6, 14 - 2 * m), W.BLUE if m in (2, 3) else GOLD)
    w.plate(o - UP * 22, UP, X, (164, 13, 164), GOLD); w.part = "nest"; r = np.random.default_rng(2); o = np.array([-330.0, 590.0, 205.0])
    for q in range(34): a = 2 * math.pi * q / 34 * 2; d = np.array([math.cos(a), 0, math.sin(a)]); w.rod([o + d * 60 + UP * (q % 4) * 15 - np.cross(UP, d) * 40 , o + d * 66 + UP * (8 + (q % 4) * 15) + np.cross(UP, d) * 40], 8, 8, 78, GOLD, normal=d)
    for e in (-1, 1): bird(w, o + UP * 62 + X * 25 * e, np.array([0.4 * e, 0, 1.0]), 0.62, JADE, W.BLUE, "pigeon")
    w.part = "admiral"; shell(w, lambda d: None if d[1] > 0.68 else W.BLUE, 23, 484.0, 68)
    w.part = "collar and coat"
    for m in range(4): w.ring(UP * (-405 - 40 * m) + Z * 10, UP, (330, 420, 520, 600)[m], 36, 30, (34, 42, 52, 60)[m], (GOLD, RUBY, RUBY, RUBY)[m])
    for e in (-1, 1): [w.ring(np.array([600.0 * e, -392 - 24 * m, 20]), UP, 112 + 10 * m, 21, 40, 22, GOLD) for m in range(3)]


def arm_(w):
    A = np.array([-600.0, -350.0, 60.0]); B = np.array([-985.0, 40.0, 190.0]); P = [A + (B - A) * t + UP * 60 * math.sin(math.pi * t) for t in np.linspace(0, 1, 15)]; w.part = "arm of the admiral"
    for i, (a, b) in enumerate(zip(P, P[1:])): g = b - a; w.ring((a + b) / 2, W.unit(g), 62 - 2.0 * i, np.linalg.norm(g) * 0.93, 18, 13, RUBY if i < 11 else GOLD if i == 11 else W.BLUE)
    g = W.unit(P[-1] - P[-2]); w.rod([P[-1] + g * 8, P[-1] + g * 58], 25, 24, 48, W.BLUE, normal=Z); w.part = "starling"
    N = 10; Q = [A + (B - A) * t + UP * (60 * math.sin(math.pi * t) + 62 - 28 * t + 34) for t in np.linspace(0.08, 1.0, N)]
    for i, p in enumerate(Q): bird(w, p + UP * 0, np.array([0.25, 0, 1.0]), 0.84 - 0.22 * i / N, (JADE, JADE, RUBY)[i % 3], GOLD, "starling")
    for e, x, z in ((1, 640.0, 60.0), (1, 545.0, 160.0), (1, 720.0, -40.0)): bird(w, np.array([x, -315.0, z]), np.array([-0.3, 0, 1.0]), 1.05, (W.BLUE, JADE, W.BLUE)[int(z) // 80 % 3], GOLD, "pigeon")
    for x in (120.0, 235.0): bird(w, np.array([x, 745.0 - 0.5 * x, 205.0]), np.array([0.5, 0, 1.0]), 0.9, JADE, W.BLUE, "pigeon")


def people(w):
    h = np.array([352.0, -165.0, 650.0]); f = W.unit(np.array([-0.55, 0.05, 0.84])); s = W.unit(np.cross(UP, f)); w.part = "eye of a bird"; [w.ring(h + s * 58 * e + f * 34 + UP * 12, W.unit(s * e + f * 0.9), r2, 13 + 8 * (r2 < 15), 12, 9, t) for e in (-1, 1) for r2, t in ((25, GOLD), (10, RUBY))]
    w.part = "beak"; [w.ring(h + f * (72 + 19 * m) - UP * (10 + 5 * m), f, 21 - 6 * m, 18, 12, 8 - m, GOLD) for m in range(3)]; [w.ring(h + f * 66 + s * 13 * e + UP * 11, f, 11, 12, 9, 7, W.BLUE) for e in (-1, 1)]
    w.part = "big pigeon"; orb(w, h, 60, 30, W.BLUE, 12)
    for m in range(12): R = (58, 66, 80, 98, 116, 130, 138, 140, 134, 122, 104, 80)[m]; w.ring(h - UP * (66 + 28 * m) - f * (8 * math.sin(m * 0.28) * m * 0.6), UP, R, 24, 20, int(R / 5.6), (JADE, RUBY, JADE)[m] if m < 3 else W.BLUE)
    w.part = "wing of the pigeon"
    for e in (-1, 1): [w.rod([h + s * e * (148 - 3 * m) - UP * (165 + 30 * m) + f * (60 - 10 * m), h + s * e * (172 - 3 * m) - UP * (190 + 34 * m) - f * 30, h + s * e * (148 - 3 * m) - UP * (230 + 38 * m) - f * 130], 27, 15, 50, JADE if m % 2 else W.BLUE, normal=s) for m in range(5)]
    w.part = "leg of the pigeon"; [w.rod([h - UP * 385 + s * 34 * e, h - UP * 415 + s * 34 * e], 19, 19, 26, RUBY, normal=f) for e in (-1, 1)]
    k = 1.38; h = np.array([-355.0, -195.0, 660.0]); f, s, u = look(w, h, (0.46, 0.30, 0.84), k, GOLD, JADE, "o"); w.part = "hat of the man"; w.ring(h + u * 54 * k, u, 66 * k, 12, 34, 18, RUBY); [w.ring(h + u * (70 + 21 * m) * k, u, (41 - 4 * m) * k, 27, 16, 13, RUBY if m else W.BLUE) for m in range(2)]; w.plate(h + u * 104 * k, u, s, (70, 11, 70), RUBY)
    w.part = "man from the council"; coat(w, h, k, 8, JADE, (42, 60, 68, 74, 80, 86, 92, 98), GOLD); g = arm(w, h, s, -1, f, k, (104, -112, 28), (52, -106, 88), JADE); g2 = arm(w, h, s, 1, f, k, (104, -112, 28), (48, -84, 104), JADE); w.part = "clipboard"; n = W.unit(f * 0.8 + UP * 0.6); c = g + s * 44 + f * 16 + UP * 10; v = W.unit(UP - n * n[1]); w.plate(c, n, v, (100, 11, 134), W.BLUE); [w.plate(c + n * 12 + v * (36 - 24 * m), n, s, (8, 8, 70 - 18 * (m == 3)), RUBY) for m in range(4)]; w.plate(c + n * 13 + v * 62, n, s, (16, 14, 42), GOLD)


def square(w):
    for q, p, n in back(850.0, 17, 0.90, 2.10):
        s = np.cross(UP, n); H = (3, 4, 3, 5, 4)[q % 5]; w.part = "house"
        for m in range(H + 1):
            c = p + UP * (-500 + 146 * m)
            if np.linalg.norm(c) > 1020: break
            for i in (-1, 1): w.plate(c + s * 58 * i, n, UP, (36, 16, 140), (JADE, W.BLUE, RUBY)[q % 3])
            w.plate(c + UP * 54, n, s, (34, 16, 76), (JADE, W.BLUE, RUBY)[q % 3]); w.part = "lit window"; w.plate(c - UP * 14, n, UP, (66, 10, 92), GOLD if (q * 3 + m) % 4 else RUBY); w.part = "house"
        w.part = "roof"; c = p + UP * (-500 + 146 * m + (0 if np.linalg.norm(p + UP * (-500 + 146 * m)) > 1020 else 146) - 40)
        for i in range(4): (w.plate(c + UP * 27 * i, n, s, (25, 30, 152 - 38 * i), RUBY if q % 3 != 2 else JADE) if np.linalg.norm(c + UP * 27 * i) < 1030 else None)
    w.part = "lamp post"
    for x, z in ((735.0, 330.0), (-735.0, 380.0)):
        o = np.array([x, GROUND, z]); w.rod([o + UP * 14, o + UP * 200, o + UP * 390], 19, 19, 62, GOLD, normal=Z); [w.ring(o + UP * (418 + 27 * m), UP, (24, 37, 37, 22)[m], 23, 13, 10, W.BLUE if m < 3 else GOLD) for m in range(4)]
    w.part = "paving"; ground(w, lambda m, q: (W.BLUE, JADE, GOLD)[(q + m) % 3])


def build(w):
    admiral(w)
    arm_(w)
    people(w)
    square(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the admiral", "nose of the admiral", "moustache", "eyebrow of the admiral", "traffic cone", "nest", "beak", "eye of a bird", "wing of the pigeon", "big pigeon", "leg of the pigeon", "starling", "pigeon", "hat of the admiral", "admiral", "collar and coat", "arm of the admiral", "hat of the man", "clipboard", "man from the council", "lit window", "house", "roof", "lamp post", "paving")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flock", "membrane": "Autumn", "cytoplasm": ("Feather", "streams"), "sky": "Allfrill"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Osprey", "element": "Time", "count": 4},
    {"species": "Goose", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
