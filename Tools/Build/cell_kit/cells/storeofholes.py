"""The store where they keep the holes, before anybody needs one."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "storeofholes"
SEED = 5723
NAME = "Whatever You Do, Do Not Put It Down"
DESCRIPTION = "The core is a ball of the big ones. They are kept folded in on each other, so that none of them can get at the floor. A hole is no trouble at all as long as you hold it up. They hang on pegs, by size, buttonholes at that end and wells at this. Golf is a whole wall. You can carry one under your arm, if you mind where your arm goes. Last week a man came in for a small one, for a flute, and the telephone rang, and he put down the one that he had got while he answered it. It was only for a second. They have put a rail round it. That was the ground floor, and they have found some very interesting things down there, and one of them has asked if it could have the light left on."
ORIGIN = {
    "maker": "the ball of holes",
    "today": "that must not touch the floor",
    "needs": "a great ball made of round holes with gold rims, dark inside, walls hung with hundreds of hoops in rows from small to large, stacks of hoops like plates, a storeman with a hoop under his arm seen from behind, a hole in the floor with a rail round it and a hat and two hands coming up, a telephone on a stand with its receiver hanging, a tall ladder on wheels",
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


def walker(w, c, f, k, t, t2, hat, arms=(-20, -20), name="walker"):
    """Somebody small, from the feet up: c between the feet, f the way they face."""
    f = W.unit(np.array([f[0], 0, f[2]])); s = np.cross(UP, f); w.part = "leg of a " + name; [w.rod([c + s * 17 * v * k + f * 14 * v * k, c + s * 17 * v * k + UP * 62 * k], 22 * k, 24 * k, 30 * k, t2, normal=f) for v in (-1, 1)]; w.part = name; [w.ring(c + UP * (76 + 24 * m) * k, UP, (34, 37, 36, 28)[m] * k, 22 * k, 18 * k, 9, t) for m in range(4)]; w.part = "head of a " + name; [w.ring(c + UP * (182 + 21 * m) * k, UP, (22, 25)[m] * k, 19 * k, 18 * k, 7, W.BLUE) for m in range(2)]; w.part = "hat of a " + name; [w.ring(c + UP * (224 + 17 * m) * k, UP, (34, 21)[m] * k, 15 * k, (24, 18)[m] * k, 8, hat) for m in range(2)]
    w.part = "arm of a " + name; [w.rod([c + UP * 146 * k + s * 38 * v * k, c + UP * (146 + arms[i] * 0.5) * k + s * 50 * v * k + f * 24 * k, c + UP * (146 + arms[i]) * k + s * 34 * v * k + f * 62 * k], 17 * k, 17 * k, 28 * k, t, normal=s) for i, v in enumerate((-1, 1))]


def ball_of_holes(w):
    C = [W.unit(p) for p in ((-0.28, 0.22, 0.93), (0.52, 0.02, 0.85), (0.10, 0.80, 0.58), (-0.05, -0.55, 0.83), (-0.86, 0.10, 0.50), (0.70, -0.62, 0.40), (0.72, 0.62, 0.32), (-0.62, 0.72, 0.30), (-0.62, -0.62, 0.48), (0.98, 0.0, -0.18), (-0.98, -0.1, -0.2), (0.4, 0.3, -0.87), (-0.4, 0.4, -0.82), (0.1, -0.4, -0.9), (0.0, 0.98, -0.2), (-0.2, -0.95, -0.2))]; A = [0.40, 0.33, 0.30, 0.31, 0.30, 0.26, 0.25, 0.27, 0.26, 0.30, 0.30, 0.36, 0.30, 0.34, 0.2, 0.24]
    w.part = "rim of a hole"; [w.ring(d * 508 * math.cos(q), d, 508 * math.sin(q), 40, 34, int(508 * math.sin(q) * 6.28 / 42), GOLD) for d, q in zip(C, A)]; w.part = "inside of a hole"; [w.ring(d * 478 * math.cos(q * 0.80), d, 478 * math.sin(q * 0.80), 22, 30, int(478 * math.sin(q * 0.80) * 6.28 / 40), RUBY) for d, q in zip(C[:5], A)]; w.part = "ball of holes"; rows = 27
    for j in range(rows):
        b = -math.pi / 2 + math.pi * (j + 0.5) / rows; n = max(4, int(6.283 * 486 * math.cos(b) / 58))
        for i in range(n):
            a = 6.283 * (i + 0.5 * (j % 2)) / n; d = np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)])
            if any(d @ c > math.cos(q) for c, q in zip(C, A)): continue
            w.plate(d * 486, d, np.array([math.cos(a), 0, -math.sin(a)]), (3.1416 * 486 / rows - 4, 18, 6.283 * 486 * math.cos(b) / n - 4), W.BLUE)


def pegs(w):
    for j, (y, r) in enumerate(((-440, 88), (-245, 82), (-70, 68), (75, 56), (195, 46), (296, 38), (380, 30), (452, 25), (515, 21))):
        R = min(985.0, math.sqrt(1060 ** 2 - (abs(y) + r) ** 2)); n = int(2 * math.pi * R / (2.36 * r + 14))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (j % 2)) / n
            if abs((a + math.pi) % (2 * math.pi) - math.pi) < 0.62: continue
            o = np.array([math.sin(a), 0, math.cos(a)]); w.part = "hole on a peg"; w.ring(o * R + UP * y, -o, r - 8, 14 + r * 0.17, 16, max(7, int(r / 3.6)), (JADE, RUBY, W.BLUE)[j % 3])
            if r > 40: w.part = "peg"; w.plate(o * (R - 8) + UP * (y + r + 9), UP, o, (13, 13, 44), GOLD)


def stacks(w):
    for i, (a, R, r, n) in enumerate(((0.92, 660.0, 74, 7), (1.30, 720.0, 92, 5), (1.72, 660.0, 66, 9), (2.2, 700.0, 88, 6), (2.75, 680.0, 74, 8), (-0.95, 690.0, 88, 6), (-1.42, 680.0, 70, 8), (-1.9, 720.0, 92, 5), (-2.4, 670.0, 72, 9))): c = np.array([math.sin(a) * R, GROUND + 26, math.cos(a) * R]); w.part = "stack of holes"; [w.ring(c + UP * 24 * m + X * 5 * math.sin(m * 2.1), UP, r, 21, 19, int(r / 5), (GOLD, RUBY, JADE)[(i + m) % 3]) for m in range(n)]
    w.part = "ladder on wheels"; o = np.array([math.sin(1.12), 0, math.cos(1.12)]); s = np.array([math.cos(1.12), 0, -math.sin(1.12)]); A, B = o * 800 + UP * (GROUND + 44), o * 905 + UP * 330; [w.rod([A + s * 34 * v, B + s * 34 * v], 15, 15, 62, GOLD, normal=o) for v in (-1, 1)]; [w.plate(A + (B - A) * t, UP, s, (14, 14, 52), GOLD) for t in np.linspace(0.03, 0.97, 20)]; [w.ring(A + s * 34 * v - UP * 8, s, 15, 15, 11, 8, RUBY) for v in (-1, 1)]


def shop(w):
    walker(w, np.array([-345.0, GROUND + 16, 725.0]), np.array([0.42, 0, -0.9]), 1.55, RUBY, W.BLUE, GOLD, (-40, 20), "storeman"); w.part = "hole under his arm"; g = W.unit(np.array([0.92, 0.1, 0.38])); w.ring(np.array([-222.0, -390.0, 700.0]), g, 118, 38, 24, 22, JADE)
    c = np.array([20.0, GROUND + 14, 640.0]); w.part = "edge of the hole in the floor"; w.ring(c + UP * 6, UP, 150, 26, 34, 24, GOLD); w.part = "rail round the hole"
    for i in range(12): b = 2 * math.pi * (i + 0.5) / 12; p = c + np.array([math.sin(b), 0, math.cos(b)]) * 176; w.rod([p, p + UP * 92], 13, 13, 40, W.BLUE, normal=X) if abs(p[2] - c[2]) < 172 else None
    w.ring(c + UP * 100, UP, 176, 13, 15, 26, W.BLUE); w.part = "hat coming up"; q = c + np.array([0, 44, -20]); [w.ring(q + UP * 19 * m, UP, (54, 34, 26)[m], 18, (26, 20, 18)[m], (12, 9, 8)[m], RUBY) for m in range(3)]; w.part = "hand on the edge"; [w.rod([c + np.array([x * v, 20, 116]), c + np.array([x * v, 30, 160])], 13, 17, 26, GOLD if False else JADE, normal=UP) for v in (-1, 1) for x in (44, 60, 76)]
    b = np.array([360.0, GROUND + 14, 690.0]); w.part = "stand of the telephone"; w.rod([b, b + UP * 215], 34, 34, 54, GOLD, normal=Z); w.ring(b + UP * 228, UP, 66, 20, 44, 14, GOLD); w.part = "telephone"; [w.ring(b + UP * (252 + 26 * m), UP, 52 - 11 * m, 25, 26, 11 - 2 * m, RUBY) for m in range(3)]; g = W.unit(np.array([-0.2, 0.5, 0.85])); w.ring(b + UP * 290 + g * 40, g, 26, 17, 13, 9, W.BLUE); w.part = "receiver"; h = b + np.array([-92.0, 90.0, 40.0]); w.rod([b + np.array([-34, 262, 26]), b + np.array([-70, 200, 34]), h + UP * 74], 9, 9, 30, W.BLUE, normal=Z); w.rod([h + UP * 56, h - UP * 40], 22, 22, 34, RUBY, normal=Z); [w.ring(h + UP * y + np.array([-12, 0, 0]), X, 15, 26, 14, 8, RUBY) for y in (62, -48)]


def room_(w):
    w.part = "board of the floor"
    for j, R in enumerate(np.arange(150, 1000, 84)):
        n = max(6, int(2 * math.pi * R / 92))
        for i in range(n):
            a = 2 * math.pi * i / n; p = np.array([math.sin(a) * R, GROUND, math.cos(a) * R])
            if math.hypot(p[0] - 20, p[2] - 640) < 182 or math.hypot(R + 40, GROUND) > 1130: continue
            w.plate(p, UP, np.array([math.cos(a), 0, -math.sin(a)]), (78, 16, 2 * math.pi * R / n - 6), W.BLUE if (i + j) % 2 else RUBY if j % 2 else JADE)
    w.part = "hoop of the roof"; [w.ring(UP * 760, UP, R, 34, 34, int(R / 9), t) for R, t in ((640, GOLD), (520, W.BLUE), (400, RUBY))]


def build(w):
    ball_of_holes(w)
    shop(w)
    stacks(w)
    pegs(w)
    room_(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "rim of a hole", "inside of a hole", "ball of holes", "hole under his arm", "head of a storeman", "hat of a storeman", "storeman", "leg of a storeman", "arm of a storeman", "hat coming up", "hand on the edge", "edge of the hole in the floor", "rail round the hole", "receiver", "telephone", "stand of the telephone", "ladder on wheels", "stack of holes", "hole on a peg", "peg", "hoop of the roof", "board of the floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Contours", "cytoplasm": ("Ring", "rings"), "sky": "Fourthattempt"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
