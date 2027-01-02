"""The engine house at the back of the moon, on the night shift."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "untiltenpast"
SEED = 5624
NAME = "He Gives Them Until Ten Past"
DESCRIPTION = "The core is the lamp in it. Somebody has to trim it, a slice at a time, for a fortnight, and then somebody has to put all of the slices back, and in between they are kept in long drawers, in order, in tissue paper. One got dropped in March, and a tide went out and did not come in again until the Tuesday. The badger has been doing it for forty years. He has got a brass handle, and a flask, and a chair. He has never seen it from the front. Everybody tells him that it is very good. Most nights an owl comes up with a note from two people on a bench, who have got something to ask each other, and who would like it a little bit bigger, if that is all right. It is not allowed. He puts the note with the others. Then he leans on the handle, and he looks at his watch, and he gives them until ten past."
ORIGIN = {
    "maker": "the badger",
    "today": "who has never seen it from the front",
    "needs": "the moon with some of its slices taken out and the lamp showing through its ribs, craters, a badger in a cap at a brass handle, an owl with a note in its beak, five wheels with teeth and a chain, long drawers with slices of moon in them, a ladder on wheels, two slices hanging from a crane, a chair with a flask and a floor of iron plates",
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


def slice_(w, c, n, g, k, t):
    """A slice of the moon, thick in the middle and sharp at both ends."""
    n = W.unit(n); g = W.unit(np.asarray(g, float) - n * (np.asarray(g, float) @ n)); s = np.cross(n, g)
    for q in range(-5, 6): a = q * 0.27; d = s * math.cos(a) + g * math.sin(a); w.plate(c + (d * 120 - s * 74) * k, n, W.unit(g * math.cos(a) - s * math.sin(a)), ((9 + 40 * math.cos(q / 5.5 * 1.5)) * k, 14, 33 * k), t)


def moon(w):
    w.part = "crater of the moon"; r = np.random.default_rng(21); gap = lambda d: d[2] > -0.75 and -1.16 < math.atan2(d[0], d[2]) < -0.02 and abs(d[1]) < 0.93
    for q in range(60):
        d = W.unit(r.normal(0, 1, 3))
        if gap(d) or gap(W.unit(d - X * 0.12)) or gap(W.unit(d + X * 0.12)): continue
        k = r.uniform(18, 62)
        for R in (k, k * 0.5):
            if R > 12: w.ring(d * (512 if R == k else 502), d, R, 26 if R == k else 14, 14, max(6, int(R / 3.6)), GOLD if R == k else JADE)
    w.part = "rib of the moon"
    for q in range(6):
        a = -1.16 + 1.14 * q / 5; P = [(X * math.sin(a) + Z * math.cos(a)) * math.cos(b) * 494 + UP * math.sin(b) * 494 for b in np.linspace(-1.20, 1.20, 19)]
        for x, y in zip(P, P[1:]): w.plate((x + y) / 2, W.unit(np.cross(x, y)), W.unit(y - x), (34, 13, np.linalg.norm(y - x) - 2), GOLD)
    for b in (-0.8, -0.4, 0, 0.4, 0.8):
        for q in range(5): a = -1.16 + 1.14 * (q + 0.5) / 5; d = (X * math.sin(a) + Z * math.cos(a)) * math.cos(b) + UP * math.sin(b); w.plate(d * 496, d, W.unit(np.cross(UP, d)), (13, 13, 86 * math.cos(b)), RUBY)
    w.part = "face of the moon"
    for d in W.fibonacci(1150):
        if not gap(d): w.plate(d * 484, d, W.unit(np.cross(UP, d) + 1e-3 * X), (50, 13, 52), W.BLUE)


def shift(w):
    h = np.array([350.0, -165.0, 640.0]); f = W.unit(np.array([-0.34, 0.10, 0.93])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); k = 1.45; w.part = "stripe of the badger"
    for e in (-1, 1):
        w.ring(h + (f * 40 + s * 21 * e + u * 9) * k, W.unit(f + s * 0.25 * e), 9 * k, 14, 9 * k, 9, GOLD); w.plate(h + (f * 44 + s * 21 * e + u * 9) * k, f, u, (9 * k, 9, 9 * k), W.BLUE)
        for m in range(5): a = 0.1 + 0.33 * m; w.plate(h + (f * math.cos(a) * 45 + u * (math.sin(a) * 45 + 2) + s * (22 + 1.5 * m) * e) * k, W.unit(f * math.cos(a) + u * math.sin(a) + s * 0.3 * e), W.unit(u * math.cos(a) - f * math.sin(a)), (17 * k, 13, 15 * k), RUBY)
    w.part = "snout of the badger"
    for m in range(4): w.ring(h + (f * (42 + 13 * m) - u * (13 + m)) * k, f, (22 - 3 * m) * k, 18, 13, 10, W.BLUE)
    w.plate(h + (f * 92 - u * 14) * k, f, s, (14 * k, 13, 19 * k), RUBY); w.part = "cap of the badger"; w.ring(h + u * 58 - f * 10, u, 60, 26, 17, 15, JADE); w.ring(h + u * 80 - f * 10, u, 38, 18, 30, 11, JADE)
    for q in range(-2, 3): w.plate(h + u * 50 + f * (74 - 5 * abs(q)) + s * 22 * q, W.unit(u + f * 0.3), f, (21, 10, 44), GOLD)
    w.part = "badger"; orb(w, h, 42 * k, 24, W.BLUE, 10)
    for e in (-1, 1): w.ring(h + (s * 40 * e + u * 26) * k, f, 12 * k, 13, 11 * k, 8, RUBY)
    coat(w, h, k, 7, JADE, (46, 64, 72, 76, 80, 84, 86), W.BLUE); g = arm(w, h, s, -1, f, k, (100, -104, 26), (74, -112, 92), JADE); arm(w, h, s, 1, f, k, (100, -114, 24), (62, -160, 84), JADE)
    w.part = "brass handle"; o = np.array([90.0, -400.0, 690.0]); w.ring(o, Z, 96, 24, 22, 26, GOLD); w.ring(o, Z, 26, 30, 20, 10, RUBY)
    for q in range(5): a = 2 * math.pi * q / 5 + 0.5; d = X * math.cos(a) + UP * math.sin(a); w.plate(o + d * 60, Z, d, (15, 17, 46), GOLD)
    w.rod([o + (X * 0.75 + UP * 0.66) * 100 + Z * 18, o + (X * 0.75 + UP * 0.66) * 100 + Z * 80], 22, 22, 30, RUBY, normal=UP); w.rod([o - UP * 30 - Z * 20, o - UP * 185 - Z * 20], 30, 24, 50, RUBY, normal=X)
    h = np.array([-350.0, -165.0, 640.0]); f = W.unit(np.array([0.34, 0.10, 0.93])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of the owl"
    for e in (-1, 1): 
        for R, t in ((27, GOLD), (17, W.BLUE)): w.ring(h + (f * 42 + s * 24 * e + u * 8) * k, W.unit(f + s * 0.2 * e), R * k, 13, 9 * k, 14 if R > 20 else 9, t)
        w.plate(h + (f * 47 + s * 24 * e + u * 8) * k, W.unit(f + s * 0.2 * e), u, (14 * k, 9, 14 * k), JADE)
    w.part = "owl"
    for m in range(3): w.plate(h + (f * (54 + 5 * m) - u * (10 + 11 * m)) * k, f, u, ((17 - 5 * m) * k, 14, 12 * k), GOLD)
    for e in (-1, 1): [w.plate(h + (s * (34 + 6 * m) * e + u * (38 + 13 * m)) * k, f, W.unit(u + s * 0.4 * e), ((20 - 5 * m) * k, 14, 17 * k), RUBY) for m in range(3)]
    orb(w, h, 44 * k, 24, RUBY, 10)
    for m in range(8):
        R = (54, 66, 74, 78, 78, 74, 66, 52)[m] * k
        for q in range(14): a = 2 * math.pi * (q + 0.5 * (m % 2)) / 14; d = f * math.cos(a) + s * math.sin(a); d = W.unit(d * np.array([1, 0, 1])); w.plate(h - UP * (54 + 30 * m) * k + d * R, W.unit(d + UP * 0.3), UP, (2 * math.pi * R / 14 - 5, 13, 32 * k), W.BLUE if math.cos(a) > 0.55 and (q + m) % 2 else RUBY)
    w.part = "note for the badger"; w.plate(h + (f * 78 - u * 44) * k, W.unit(f + u * 0.2), s, (54, 9, 82), W.BLUE); w.plate(h + (f * 78 - u * 44) * k + f * 10, W.unit(f + u * 0.2), u, (18, 9, 18), RUBY)


def works(w):
    w.part = "wheel with teeth"
    for q, (x, y, z, r, t) in enumerate(((690.0, 230.0, 20.0, 130, GOLD), (740.0, -60.0, 60.0, 92, JADE), (590.0, 470.0, -120.0, 104, RUBY), (-640.0, 420.0, -120.0, 118, GOLD), (380.0, 700.0, -160.0, 96, JADE))):
        c = np.array([x, y, z]); n = int(r / 6); w.ring(c, Z, r, 24, 24, n + 4, t); w.ring(c, Z, 24, 30, 18, 8, W.BLUE)
        for m in range(n): b = 2 * math.pi * m / n; o = np.array([math.cos(b), math.sin(b), 0]); w.plate(c + o * (r + 24), Z, o, (14, 20, 22), t)
        for m in range(6): b = 2 * math.pi * m / 6 + q; o = np.array([math.cos(b), math.sin(b), 0]); w.plate(c + o * (r * 0.5 + 6), Z, o, (15, 16, r - 54), t)
    w.part = "chain"; P = [np.array([-640 + 118 * math.cos(a), 420 + 118 * math.sin(a), -85.0]) for a in np.linspace(0.3, 3.0, 9)] + [np.array([-757.0, 420 - 58 * m, -85.0 + 14 * m]) for m in range(1, 15)]
    for q, (x, y) in enumerate(zip(P, P[1:])): w.plate((x + y) / 2, Z if q % 2 else X, W.unit(y - x), (22, 9, 44), W.BLUE)
    w.part = "drawer for the slices"
    for q, p, n in back(935.0, 14, 0.96, 2.04):
        s = np.cross(UP, n)
        for m in range(6):
            c = p + UP * (-505 + 150 * m)
            if np.linalg.norm(c) > 1010: continue
            pull = 60 if (q * 3 + m) % 7 == 0 else 0; w.part = "drawer for the slices"
            for e in (-1, 1): w.plate(c + UP * 62 * e + n * pull, n, s, (15, 24, 186), GOLD); w.plate(c + s * 92 * e + n * pull, n, UP, (15, 24, 108), GOLD)
            w.plate(c + n * (pull - 14), n, s, (106, 11, 166), JADE if (q + m) % 2 else RUBY); w.part = "slice of moon"; k = 0.40
            if (q * 5 + m) % 4: slice_(w, c + n * (pull + 6) + s * 14, n, UP, k, W.BLUE)
    w.part = "slice on the crane"; slice_(w, np.array([-520.0, 90.0, 420.0]), W.unit(np.array([0.3, 0, 1.0])), UP + X * 0.2, 1.05, W.BLUE); slice_(w, np.array([-700.0, 60.0, 260.0]), W.unit(np.array([0.5, 0, 1.0])), UP - X * 0.15, 1.05, W.BLUE); w.part = "crane"
    for x, z in ((-520.0, 420.0), (-700.0, 260.0)): w.rod([np.array([x, 230.0, z]), np.array([x, 480.0, z])], 9, 9, 50, RUBY, normal=Z)
    w.rod([np.array([-430.0, 495.0, 500.0]), np.array([-790.0, 495.0, 180.0])], 34, 28, 74, GOLD, normal=UP)
    w.part = "ladder on wheels"
    for e in (-1, 1): w.rod([np.array([560.0 + 40 * e, -560, -480.0]), np.array([640.0 + 40 * e, 330, -590.0])], 17, 17, 76, W.BLUE, normal=Z); w.ring(np.array([560.0 + 40 * e, -568, -470.0]), X, 22, 13, 12, 9, RUBY)
    for m in range(12): t = (m + 0.5) / 12; w.plate(np.array([560 + 80 * t, -560 + 890 * t, -480 - 110 * t]), Z, X, (13, 19, 70), W.BLUE)
    w.part = "chair and flask"; o = np.array([640.0, GROUND + 100, 330.0]); w.plate(o, UP, X, (120, 17, 120), RUBY); w.plate(o + X * 58 + UP * 80, X, UP, (112, 15, 150), RUBY)
    for a in (-1, 1):
        for b in (-1, 1): w.rod([o + X * 48 * a + Z * 48 * b - UP * 12, o + X * 48 * a + Z * 48 * b - UP * 96], 14, 14, 42, RUBY, normal=X)
    w.ring(o + UP * 46 - X * 14, UP, 22, 70, 12, 9, JADE); w.ring(o + UP * 92 - X * 14, UP, 17, 20, 11, 8, W.BLUE)
    w.part = "floor of iron plates"
    for i in range(-9, 10):
        for j in range(-9, 10):
            c = np.array([i * 112.0, GROUND - 8, j * 112.0])
            if np.linalg.norm(c) < 1040: w.plate(c, UP, X, (107, 13, 107), JADE if (i + j) % 2 else RUBY if (i * j) % 3 == 0 else GOLD)


def build(w):
    moon(w)
    shift(w)
    works(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "crater of the moon", "rib of the moon", "face of the moon", "stripe of the badger", "snout of the badger", "cap of the badger", "badger", "brass handle", "eye of the owl", "note for the badger", "owl", "slice on the crane", "crane", "wheel with teeth", "chain", "slice of moon", "drawer for the slices", "ladder on wheels", "chair and flask", "floor of iron plates")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Moon", "membrane": "Chimneytops", "cytoplasm": ("Salt", "rings"), "sky": "Eyepieces"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
