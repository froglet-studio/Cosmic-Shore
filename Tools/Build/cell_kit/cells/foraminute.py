"""Over the front door of a grand hotel, since 1889."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, turned, line

KEY = "foraminute"
SEED = 5678
NAME = "He Was Only Asked to Hold It for a Minute"
DESCRIPTION = "The core is the head of a stone man who is holding up a balcony. The builder asked him if he would mind for a minute, and then the builder went to get something from the cart. He has got it on his neck and both his hands. The lady in number twelve comes out every morning to do the geraniums, and most of it goes down his back. He has got an itch behind the left ear, and he has had it since the old king's birthday. The pigeon is very good about that. There were two of them, one for each side, and the other one is on his holidays. He put up a card. It has turned out that the balcony stays up quite well by itself on that side, and the pigeon has seen it, and she has not known how to tell him."
ORIGIN = {
    "maker": "a stone man",
    "today": "who is starting to think that the builder has forgotten",
    "needs": "a stone face with a curled beard, a frown and ivy in his hair, two great arms up to a balcony with railings, a lady with a watering can, pots of geraniums, a large pigeon with a twig, a porter in a round cap with a suitcase, an empty place with a card that says BACK SOON, windows with shutters, a revolving door mat, and the paving",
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


def stone(w):
    w.part = "eye of the stone man"; [(disc(w, 0.27 * e, 0.08, ((64, 26, W.BLUE), (38, 24, W.BLUE)), 516), w.plate(F(0.27 * e, 0.13) * 536, F(0.27 * e, 0.1), UP, (26, 20, 28), RUBY)) for e in (-1, 1)]; w.part = "brow of the stone man"; [lay(w, [(0.08 * e, 0.27), (0.22 * e, 0.33), (0.42 * e, 0.24)], 38, JADE, 522) for e in (-1, 1)]; [lay(w, [(-0.22, y), (0, y + 0.03), (0.22, y)], 13, RUBY, 510) for y in (0.42, 0.50)]
    w.part = "nose of the stone man"; [w.plate(F(0, 0.14 - 0.10 * j) * (524 + 15 * j), F(0, -0.1), UP, (40 + 13 * j, 40 + 14 * j, 50), GOLD) for j in range(4)]; w.part = "gritted teeth"; [w.plate(F(0.055 * i, -0.36) * 522, F(0.055 * i, -0.36), UP, (24, 18, 36), W.BLUE) for i in range(-4, 5)]
    w.part = "curled beard"; [w.ring(F(x, y) * (512 + 12 * m), F(x, y), 41 - 21 * m, 20 + 6 * m, 19, 11 - 4 * m, JADE if m == 0 else GOLD) for x, y in [(0.62 * math.sin(a) * k, -0.30 - 0.42 * math.cos(a) * k) for k, L in ((1.0, 11), (0.66, 7)) for a in np.linspace(-1.5, 1.5, L)] + [(-0.33, -0.27), (0.33, -0.27)] if x * x + y * y < 0.88 for m in (0, 1)]
    w.part = "curl of his hair"; [w.ring(F(x, y) * (512 + 12 * m), F(x, y), 38 - 19 * m, 20 + 6 * m, 18, 10 - 4 * m, JADE if m == 0 else GOLD) for a in np.linspace(-1.35, 1.35, 13) for x, y in ((0.80 * math.sin(a), 0.72 * math.cos(a)),) for m in (0, 1)]; w.part = "leaf of the ivy"; r = np.random.default_rng(3); [w.plate(F(0.50 + 0.05 * i + 0.05 * math.sin(i * 2), 0.52 - 0.13 * i) * 530, F(0.55, 0.3), W.unit(UP + X * r.uniform(-1, 1)), (32, 11, 40), RUBY) for i in range(8)]
    w.part = "stone man"; shell(w, lambda d: GOLD, 25, 482.0, 60)
    for e in (-1, 1):
        P = [np.array([e * 330.0, -400.0, 200.0]), np.array([e * 560.0, -330.0, 210.0]), np.array([e * 735.0, -130.0, 190.0]), np.array([e * 720.0, 120.0, 170.0]), np.array([e * 640.0, 350.0, 150.0])]; Q = [P[i] + (P[i + 1] - P[i]) * t for i in range(4) for t in (0.1, 0.35, 0.6, 0.85)]; w.part = "arm of the stone man"; [w.ring(p, W.unit(Q[min(i + 1, 15)] - Q[max(i - 1, 0)]), (92, 96, 100, 102, 98, 92, 88, 86, 84, 80, 74, 68, 62, 58, 54, 50)[i], 66, 17, (19, 20, 21, 21, 20, 19, 18, 18, 17, 17, 15, 14, 13, 12, 11, 11)[i], GOLD) for i, p in enumerate(Q)]; w.part = "hand of the stone man"; b = np.array([e * 620.0, 415.0, 160.0]); [w.plate(b + X * e * (-42 + 28 * i) + UP * (14 if i else -10) + Z * 16, Z, W.unit(UP + X * e * 0.12 * (i - 1.5)), (25, 32, 78 if i else 52), GOLD) for i in range(4)]


def balcony(w):
    w.part = "floor of the balcony"; [w.plate(np.array([70.0 * i, 512.0, 60.0 + 82 * j]), UP, X, (79, 34, 67), W.BLUE if j == 2 else JADE) for i in range(-10, 11) for j in range(-1, 3)]; w.part = "edge of the balcony"; [w.plate(np.array([70.0 * i, 512.0 - 10, 285.0]), Z, X, (56, 18, 67), W.BLUE if i % 2 else RUBY) for i in range(-10, 11)]
    w.part = "rail of the balcony"; w.rod([np.array([-725.0, 672.0, 255.0]), np.array([725.0, 672.0, 255.0])], 22, 26, 66, GOLD, normal=UP); w.part = "bar of the balcony"; [w.rod([np.array([60.0 * i, 536.0, 255.0]), np.array([60.0 * i, 660.0, 255.0])], 12, 12, 58, GOLD, normal=Z) for i in range(-12, 13)]
    w.part = "geranium"; [([w.ring(np.array([x, 545.0 + 25 * m, 175.0]), UP, 28 + 6 * m, 23, 12, 10, RUBY) for m in range(2)], [orb(w, np.array([x + 34 * v, 622.0 + 24 * (v == 0), 175.0]), 26, 14, JADE if v else RUBY, 9) for v in (-1, 0, 1)]) for x in (-600.0, -440.0, -280.0, 420.0, 580.0)]
    h = np.array([110.0, 775.0, 150.0]); k = 1.0; f, s, u = look(w, h, (-0.1, -0.35, 0.93), k, GOLD, JADE, "o"); w.part = "hair of the lady"; [w.ring(h + u * (34 + 17 * m) - f * 8, u, 50 - 11 * m, 20, 18, 14 - 3 * m, RUBY) for m in range(3)]; w.part = "lady in number twelve"; [w.ring(h - UP * (62 + 25 * m), UP, (34, 50, 56, 60, 68)[m], 24, 17, (10, 14, 15, 16, 18)[m], JADE) for m in range(5)]; b = np.array([-20.0, 722.0, 285.0]); [w.rod([h - UP * 78 + X * 48 * e, h - UP * 90 + X * (20 * e - 40) + Z * 66, b + UP * 26 + X * 14 * e], 20, 20, 32, JADE, normal=Z) for e in (-1, 1)]
    w.part = "watering can"; [w.ring(b + UP * (-14 + 22 * m), UP, 36, 21, 11, 13, W.BLUE) for m in range(3)]; w.rod([b - X * 40 + UP * 4, b - X * 104 + UP * 34], 13, 13, 34, W.BLUE, normal=Z); w.ring(b - X * 116 + UP * 40, W.unit(-X + UP * 0.4), 20, 9, 14, 9, GOLD); w.part = "drop of water"; [w.plate(b + np.array([-128.0 - 16 * i - 8 * j, 22.0 - 44 * j - 5 * i * i, 14.0 * (i - 1)]), Z, W.unit(UP + X * 0.3), (9, 9, 28), JADE) for i in range(3) for j in range(4)]


def street(w):
    h = np.array([356.0, -200.0, 660.0]); f = W.unit(np.array([-0.50, 0.24, 0.83])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the pigeon"; [(w.ring(h + f * 46 + s * 44 * e + u * 16, W.unit(f + s * e * 0.7), 24, 15, 16, 12, GOLD), w.ring(h + f * 54 + s * 50 * e + u * 16, W.unit(f + s * e * 0.7), 9, 13, 11, 6, RUBY)) for e in (-1, 1)]; w.part = "beak of the pigeon"; [w.ring(h + f * (66 + 19 * m) - u * (6 + 5 * m), f, 19 - 4 * m, 19, 12, 8 - m, GOLD) for m in range(3)]; orb(w, h + f * 66 + u * 14, 15, 9, W.BLUE, 7); w.part = "twig of the pigeon"; w.rod([h + f * 92 - u * 12 - s * 84, h + f * 96 - u * 12 + s * 84], 9, 9, 40, GOLD, normal=f); [w.plate(h + f * 96 - u * 2 + s * x, f, W.unit(u + s * 0.5), (15, 8, 28), JADE) for x in (-70, 62, 84)]
    w.part = "pigeon"; orb(w, h, 58, 28, W.BLUE, 14); w.part = "shining neck"; [w.ring(h - UP * (66 + 25 * m) - g0 * 6 * m, UP, 48 + 13 * m, 24, 20, 14 + 3 * m, (JADE, RUBY, JADE)[m]) for m in range(3)]; w.part = "pigeon"; [w.ring(h - UP * (142 + 27 * m) - g0 * (20 + 9 * m), UP, (100, 114, 122, 118, 102, 74)[m], 25, 24, (20, 23, 24, 24, 21, 16)[m], W.BLUE) for m in range(6)]; w.part = "wing of the pigeon"; [[w.rod([h - UP * (150 + 30 * i) + s * e * (114 + 4 * i) + g0 * 30, h - UP * (174 + 34 * i) + s * e * (126 + 2 * i) - g0 * 60, h - UP * (214 + 32 * i) + s * e * 100 - g0 * 160], 27, 14, 50, RUBY if i in (1, 3) else W.BLUE, normal=s) for i in range(4)] for e in (-1, 1)]
    k = 1.4; h = np.array([-356.0, -196.0, 655.0]); f, s, u = look(w, h, (0.34, 0.40, 0.85), k, GOLD, JADE, "o"); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "round cap of the porter"; [w.ring(h + u * (48 + 17 * m) * k, u, 50 * k, 23, 18, 17, RUBY if m != 1 else GOLD) for m in range(3)]; w.ring(h + u * 92 * k, u, 26 * k, 12, 52, 11, RUBY); w.part = "porter"; coat(w, h, k, 6, RUBY, (42, 60, 68, 72, 78, 84), W.BLUE); w.part = "button of the porter"; [w.ring(h - UP * (150 + 34 * j) + g0 * (116 + 5 * j) + s * 26 * e, g0, 9, 10, 9, 6, GOLD) for j in range(4) for e in (-1, 1)]; w.part = "porter"; g = arm(w, h, s, 1, f, k, (112, -120, 26), (112, -190, 50), RUBY); arm(w, h, s, -1, f, k, (112, -120, 26), (92, -30, 70), RUBY); w.part = "suitcase"; c = g - UP * 84 + g0 * 10; [w.plate(c + s * (-52 + 35 * i) - UP * 36 * j + g0 * 26, g0, UP, (32, 12, 33), JADE if i in (0, 3) else GOLD) for i in range(4) for j in range(2)]; [w.plate(c + UP * 24, UP, s, (56, 12, 140), GOLD)]
    c = np.array([0.0, -466.0, 640.0]); n = W.unit(np.array([0, 0.55, 0.84])); u = W.unit(UP - n * n[1]); w.part = "words on the card"; write_(w, "BACK", c + n * 18 + u * 46, n, u, 10.5, 13, RUBY); write_(w, "SOON", c + n * 18 - u * 46, n, u, 10.5, 13, RUBY); w.part = "card"; [w.plate(c + X * 56 * i + u * 62 * j, n, X, (59, 12, 53), W.BLUE) for i in range(-2, 3) for j in (-1, 0, 1)]
    r = np.random.default_rng(2); w.part = "window with shutters"; wall = []
    for q, p, n in back(900.0, 32, 0.95, 2.05):
        for j in range(8):
            c = p + UP * (-420 + 98 * j)
            if np.linalg.norm(c) < 1010: wall.append((c, n, q, j)); lit = q % 4 in (1, 2) and j % 3 in (1, 2); sh = q % 4 in (0, 3) and j % 3 in (1, 2); w.part = "window with shutters" if lit or sh else "wall of the hotel"; w.plate(c + n * (14 if sh else -8 if lit else 0), n, UP, (84, 11, 93), W.BLUE if lit else JADE if sh else (JADE if j % 3 == 0 and q % 2 else RUBY))
    w.part = "paving"; ground(w, lambda m, q: JADE if (q + m) % 2 else W.BLUE if m % 2 else RUBY)


def build(w):
    stone(w)
    balcony(w)
    street(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the stone man", "brow of the stone man", "nose of the stone man", "gritted teeth", "curled beard", "curl of his hair", "leaf of the ivy", "stone man", "hand of the stone man", "words on the card", "card", "eye of the pigeon", "beak of the pigeon", "twig of the pigeon", "shining neck", "pigeon", "wing of the pigeon", "round cap of the porter", "button of the porter", "porter", "suitcase", "hair of the lady", "watering can", "drop of water", "lady in number twelve", "geranium", "rail of the balcony", "bar of the balcony", "edge of the balcony", "floor of the balcony", "arm of the stone man", "window with shutters", "wall of the hotel", "paving")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Masonry", "cytoplasm": ("Feather", "streams"), "sky": "Harbour"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Macaw", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
