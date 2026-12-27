"""The place where they take the stars down in the day, and do them."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "breatheonitfirst"
SEED = 5660
NAME = "You Have to Breathe on It First"
DESCRIPTION = "The core is a star. They come down at six in the morning, on a rope. People think that they are up there all the time and it is only that you can not see them, and that is what everybody has agreed to say. The magpies do it. They were the only ones who asked. You breathe on it first, and then you go round, and you never go backwards. This one is half done. It has a dull side, and that is a hundred thousand years of wishing, and it does not come off with soap. They have to be back by dusk, in the right order. There is one short. It is only a little one. There is a magpie in the corner who has kept her wing down all the morning, and there is a light coming out from underneath it."
ORIGIN = {
    "maker": "a star",
    "today": "which has been done as far as the middle",
    "needs": "a great star with long points that is bright on one side and dull on the other, a magpie with a duster, a magpie with a tin of polish and a small star under her wing, ladders with more magpies on them, small stars on hooks and on shelves, a bucket and a mop, ropes with pulleys, a crescent moon leaning on the wall, tins of polish and a floor of dark slabs",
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


def star(w):
    w.part = "point of the star"
    for q in range(5):
        a = math.pi / 2 + 2 * math.pi * q / 5; d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-math.sin(a), math.cos(a), 0]); L = 6 if q in (0, 1, 4) else 4
        for m in range(L):
            r = 188 - 30 * m; o = d * (488 + 62 * m)
            if np.linalg.norm(o) > 890: continue
            k_ = max(5, int(2 * math.pi * r / 66)); [w.plate(o + (s * math.cos(b) + Z * math.sin(b)) * r, W.unit(s * math.cos(b) + Z * math.sin(b) + d * 0.45), W.unit(d - (s * math.cos(b) + Z * math.sin(b)) * 0.45), (2 * math.pi * r / k_ - 4, 16, 64), (GOLD if (o + s * math.cos(b) * r)[0] < 0 else RUBY) if (i + m) % 5 else W.BLUE) for i, b in enumerate(2 * math.pi * np.arange(k_) / k_)]
    w.part = "small point of the star"
    for q, d in enumerate((F(-0.30, 0.02), F(0.30, 0.02), F(-0.22, -0.40), F(0.22, -0.40), F(0.0, 0.34))):
        s = W.unit(np.cross(UP, d)); u = np.cross(d, s); [[w.plate(d * (505 + 30 * m) + (s * math.cos(b) + u * math.sin(b)) * (62 - 17 * m), W.unit(s * math.cos(b) + u * math.sin(b) + d * 0.6), W.unit(d - (s * math.cos(b) + u * math.sin(b)) * 0.6), (max(12, 47 - 13 * m), 13, 32), W.BLUE if d[0] <= 0.001 else JADE) for b in 2 * math.pi * np.arange(8) / 8] for m in range(3)]
    w.part = "edge of the polish"; [w.plate(F(0.035 * math.sin(t * 1.5), y) * 520, F(0, y), UP, (18, 14, 62), W.BLUE) for t, y in enumerate(np.linspace(-0.78, 0.80, 13)) if abs(y - 0.34) > 0.17]; w.part = "smear"; [lay(w, [(x + 0.055 * t, y + 0.10 * math.sin(t * 0.8)) for t in range(4)], 10, JADE, 506) for x, y in ((0.44, 0.30), (0.52, -0.12), (0.34, -0.62), (0.18, 0.62))]
    w.part = "star"; shell(w, lambda d: GOLD if d[0] < 0 else RUBY, 25, 482.0, 60)


def little(w, c, n, R, t, dpt=13):
    n = W.unit(n); s = W.unit(np.cross(UP, n)); u = np.cross(n, s); w.ring(c, n, R * 0.36, dpt + 4, R * 0.30, 7, t); [w.plate(c + (s * math.cos(a) + u * math.sin(a)) * R * 0.80, n, s * math.cos(a) + u * math.sin(a), (R * 0.30, dpt, R * 0.46), t) for a in math.pi / 2 + 2 * math.pi * np.arange(5) / 5]


def magpie(w, h, look_, nm, up):
    f = W.unit(np.array(look_)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of " + nm; [(w.ring(h + f * 62 + s * 38 * e + u * 16, W.unit(f + s * 0.45 * e), 23, 17, 16, 11, W.BLUE), w.plate(h + f * 72 + s * 42 * e + u * 16, W.unit(f + s * 0.45 * e), u, (15, 13, 17), RUBY)) for e in (-1, 1)]; w.part = "beak of " + nm; [w.ring(h + f * (76 + 26 * m) - u * (12 + 3 * m * m), W.unit(f - u * 0.15 * m), 26 - 7 * m, 25, 17, 10 - 2 * m, GOLD) for m in range(4)]
    w.part = "head of " + nm; orb(w, h, 72, 36, RUBY, 15); w.part = nm; [w.ring(h - UP * (78 + 31 * m) - g0 * 9 * m, UP, (58, 78, 94, 106, 112, 112, 106, 92, 70)[m], 28, 19, (13, 17, 20, 22, 23, 23, 22, 19, 15)[m], RUBY if m < 2 else W.BLUE) for m in range(9)]
    w.part = "wing of " + nm
    for e in (-1, 1):
        if e == up: O = h - UP * 128 + s * e * 104; d = W.unit(s * e * 0.8 + UP * 0.75 + g0 * 0.55); [w.plate(O + d * (24 + 36 * i) - UP * (28 * j) * (1 - 0.08 * i), W.unit(np.cross(d, UP)), d, (25, 13, 34), JADE if j == 0 else W.BLUE if j == 1 else RUBY) for i in range(5) for j in range(3)]; tip = O + d * 200
        else: [w.plate(h - UP * (122 + 38 * i) + s * e * (118 + 4 * i - 1.5 * i * i) + g0 * (52 - 38 * j) - g0 * 9 * i, W.unit(s * e + g0 * (0.6 - 0.45 * j)), UP, (35, 13, 36), JADE if (i + j) % 3 == 0 else RUBY) for i in range(7) for j in range(3)]
    w.part = "tail of " + nm; [w.rod([h - UP * 330 - g0 * 130 + s * 22 * i, h - UP * 372 - g0 * 250 + s * 32 * i], 26, 11, 60, JADE if i % 2 else RUBY, normal=UP) for i in (-1, 0, 1)]
    return f, s, u, g0, tip


def birds(w):
    f, s, u, g0, tip = magpie(w, np.array([-356.0, -200.0, 655.0]), (0.38, 0.24, 0.89), "the magpie with a duster", 1); w.part = "duster"; [w.plate(tip + UP * (24 - 27 * j) + s * (25 * i - 12) + f * 7 * math.sin(i * 1.9 + j), W.unit(f + s * 0.25 * math.sin(i * 1.9 + j)), UP, (23, 9, 25), GOLD if (i + j) % 2 else W.BLUE) for i in range(-2, 3) for j in range(4)]
    h = np.array([356.0, -200.0, 655.0]); f, s, u, g0, tip = magpie(w, h, (-0.38, 0.24, 0.89), "the magpie in the corner", -1); w.part = "tin of polish"; [w.ring(tip + UP * (-18 + 23 * m), UP, 40, 21, 13, 13, JADE if m != 1 else GOLD) for m in range(3)]; w.ring(tip + UP * 36, UP, 21, 9, 26, 10, W.BLUE); w.part = "star under her wing"; c = h - UP * 300 + s * 158 + g0 * 62; little(w, c, g0 + s * 0.3, 54, GOLD); [w.plate(c + (s * math.cos(a) + UP * math.sin(a)) * 78, g0, s * math.cos(a) + UP * math.sin(a), (6, 6, 24), W.BLUE) for a in 2 * math.pi * (np.arange(10) + 0.5) / 10]


def loft(w):
    for e, x, z in ((-1, -640.0, 330.0), (1, 650.0, 300.0)):
        a = np.array([x * 1.1, -575.0, z]); b = np.array([x * 0.92, 420.0, z - 110]); s = W.unit(np.cross(b - a, Z)); w.part = "ladder"; [w.rod([a + s * 46 * v, b + s * 46 * v], 17, 17, 60, GOLD, normal=Z) for v in (-1, 1)]; [w.plate(a + (b - a) * t, Z, s, (12, 12, 72), W.BLUE) for t in np.linspace(0.04, 0.96, 16)]; w.part = "magpie on the ladder"
        for t in (0.55, 0.88): c = a + (b - a) * t + Z * 44; [w.ring(c + UP * (24 * m - 24), UP, (30, 36, 30)[m], 22, 15, (11, 13, 11)[m], W.BLUE if m < 2 else RUBY) for m in range(3)]; w.ring(c + UP * 46, UP, 21, 26, 15, 9, RUBY); w.plate(c + UP * 50 + X * -e * 34, Z, X, (11, 11, 30), GOLD); [w.plate(c + X * 40 * v, X, UP, (34, 10, 58), JADE) for v in (-1, 1)]; w.rod([c - UP * 40 - Z * 10, c - UP * 110 - Z * 22], 22, 10, 40, JADE, normal=Z)
    for q, p, n in back(880.0, 13, 0.92, 2.08):
        s = np.cross(UP, n)
        for r in range(4):
            y = -470 + 175 * r; w.part = "shelf for the stars"; w.plate(p + UP * y, UP, s, (72, 14, 190), RUBY if r % 2 else W.BLUE); w.part = "star on the shelf"; [little(w, p + UP * (y + 58) + s * 56 * i, W.unit(n + s * 0.15 * i), 44, (GOLD, GOLD, W.BLUE, JADE)[(q + 2 * r + i) % 4]) for i in (-1, 0, 1)]
    w.part = "rope"
    for q, (x, y, z) in enumerate(((-520, 420, 350), (540, 440, 340), (-330, 560, -500), (330, 560, -500), (-740, 380, 0), (760, 380, -40))): o = np.array([float(x), float(y), float(z)]); w.part = "rope"; w.rod([o + UP * 62, o + UP * (300 if abs(x) > 400 else 240)], 7, 7, 46, W.BLUE, normal=Z); w.part = "star on a rope"; little(w, o, Z, 62, GOLD if q % 3 else JADE, 16); w.part = "pulley"; pp = o + UP * (200 if abs(x) > 400 else 170) + X * 24; w.ring(pp, Z, 21, 14, 12, 8, RUBY)
    c = np.array([-750.0, -230.0, -190.0]); w.part = "crescent moon"; [w.plate(c + np.array([math.cos(a) * r, math.sin(a) * r, 0]) + X * (0 if r > 150 else -26), Z, np.array([-math.sin(a), math.cos(a), 0]), (b, 26, 44), GOLD) for r, b, n_, lo, hi in ((178, 30, 21, 1.25, 5.05), (146, 30, 15, 1.75, 4.55)) for a in np.linspace(lo, hi, n_) if np.linalg.norm(c + np.array([math.cos(a) * r, math.sin(a) * r, 0])) < 1000]
    c = np.array([0.0, -560.0, 740.0]); w.part = "bucket"; [w.ring(c + UP * 24 * m, UP, 50 + 7 * m, 22, 12, 15, W.BLUE if m != 2 else RUBY) for m in range(4)]; w.part = "mop"; w.rod([c + UP * 30, c + UP * 190 + X * 90], 13, 13, 50, GOLD, normal=Z); w.part = "suds"; [w.ring(c + np.array([26 * math.cos(a), 88.0, 26 * math.sin(a)]), UP, 15, 15, 9, 7, JADE) for a in 2 * math.pi * np.arange(5) / 5]
    w.part = "tin on the floor"; [([w.ring(np.array([x, GROUND + 24 + 22 * m, z]), UP, 34, 20, 13, 11, (JADE, GOLD, JADE)[m]) for m in range(3)],) for x, z in ((-170.0, 790.0), (165.0, 800.0), (-520.0, 480.0), (530.0, 470.0))]
    w.part = "dark slab"; ground(w, lambda m, q: JADE if (q * 3 + m) % 5 == 0 else W.BLUE if (q + m) % 2 else RUBY if m % 2 else JADE)


def build(w):
    star(w)
    birds(w)
    loft(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "edge of the polish", "small point of the star", "smear", "point of the star", "star", "eye of the magpie with a duster", "beak of the magpie with a duster", "head of the magpie with a duster", "duster", "the magpie with a duster", "wing of the magpie with a duster", "tail of the magpie with a duster", "eye of the magpie in the corner", "beak of the magpie in the corner", "head of the magpie in the corner", "tin of polish", "star under her wing", "the magpie in the corner", "wing of the magpie in the corner", "tail of the magpie in the corner", "magpie on the ladder", "ladder", "star on the shelf", "shelf for the stars", "star on a rope", "rope", "pulley", "crescent moon", "bucket", "mop", "suds", "tin on the floor", "dark slab")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shattered", "membrane": "Orbits", "cytoplasm": ("Star", "clumps"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
