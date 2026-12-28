"""The bottom of a cave, a long way in, with folding chairs."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "nobodycough"
SEED = 5687
NAME = "Would Everybody Please Not Cough"
DESCRIPTION = "The core is a drop of water, and it is about to fall. It is on the end of the long stone that comes down from the roof. The short stone is coming up from the floor. They have been growing towards each other for forty thousand years, one drip at a time, and this is the last one. After this they will be touching. Everybody has come. The newts have been here since Tuesday to get a good place. The bats are upstairs, the right way up for them. If you look into the drop you can see the whole crowd in it, and everybody is standing on their heads. That is only how drops work. The newt on the end has had a tickle in his throat since about four o'clock, and he has gone a very odd colour. His wife is looking straight in front of her and holding a cough sweet out to one side."
ORIGIN = {
    "maker": "a drop of water, about to fall",
    "today": "with everybody upside down in it",
    "needs": "a great drop hanging from the long stone with a bright window and a row of upside down faces in it, the short stone reaching up from the floor, a newt with his cheeks blown out and his hand over his mouth, his wife in a hat holding out a sweet, rows of small newts on folding chairs, bats hanging along a ledge, curtains of stone, a lantern, a pool with rings in it and a sign",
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


def drop(w):
    w.part = "window in the drop"; [w.plate(F(x, y) * 508, F(x, y), UP, (56, 16, 62), GOLD) for x in (0.36, 0.49) for y in (0.26, 0.39, 0.52)]; w.part = "upside down crowd"
    for x, y, t, k in ((-0.58, -0.10, RUBY, 1.0), (-0.30, -0.16, GOLD, 1.25), (0.02, -0.20, RUBY, 1.35), (0.34, -0.16, GOLD, 1.25), (0.61, -0.10, RUBY, 1.0)):
        c = F(x, y) * 520; n = F(x, y); s = W.unit(np.cross(UP, n)); u = np.cross(n, s); [w.plate(c + n * 14 + s * 22 * k * e - u * 12 * k, n, u, (19 * k, 14, 19 * k), W.BLUE) for e in (-1, 1)]; [w.plate(c + n * 14 + s * 13 * k * v + u * (13 + 4 * abs(v)) * k, n, s, (10 * k, 12, 14 * k), JADE) for v in (-1, 0, 1)]; w.ring(c, n, 24 * k, 18, 46 * k, 13, t); [w.ring(c + u * (62 + 21 * j) * k, n * 0.4 + u, (22 + 8 * j) * k, 18 * k, 14, 9 + 2 * j, W.BLUE if j % 2 else t) for j in range(3)]
    w.part = "light along the edge"; lay(w, [(-0.80, 0.10), (-0.76, 0.32), (-0.62, 0.55), (-0.42, 0.70)], 34, W.BLUE, 512); w.part = "drop"; shell(w, lambda d: JADE if d[1] < 0.55 or math.sin(12 * math.atan2(d[0], d[2])) > 0 else W.BLUE, 25, 482.0, 60)
    w.part = "long stone"; y = 480.0
    for m in range(8): R = (150, 104, 92, 100, 122, 152, 190, 236)[m]; w.ring(UP * (y + 58 * m), UP, R, 54, 30, max(12, int(R / 7)), W.BLUE if m == 0 else (GOLD, RUBY, GOLD, W.BLUE)[m % 4])
    w.part = "short stone"; [w.ring(np.array([0.0, GROUND + 14 + 27 * m, 0.0]), UP, R, 26, 34, max(12, int(R / 9)), (RUBY, GOLD, W.BLUE, GOLD)[m % 4]) for m, R in enumerate((330, 270, 215, 160))]; w.part = "ring in the pool"; [w.ring(np.array([0.0, GROUND - 6, 0.0]), UP, R, 16, 30, int(R / 14), t) for R, t in ((450, W.BLUE), (530, JADE))]


def newt(w, h, f, k, t, t2, puffed, name):
    f = W.unit(f); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of " + name
    [(w.ring(h + f * 42 * k + s * 46 * e * k + u * 44 * k, W.unit(f + s * 0.25 * e), 25 * k, 20, 17, 13, W.BLUE), w.ring(h + f * 50 * k + s * 46 * e * k + u * 44 * k, W.unit(f + s * 0.25 * e), 9 * k, 18, 14, 7, JADE if t != JADE else RUBY)) for e in (-1, 1)]
    if puffed: w.part = "blown out cheek"; [[w.ring(h + W.unit(s * e + f * 0.55 - u * 0.12) * (66 + 17 * m) * k, W.unit(s * e + f * 0.55 - u * 0.12), (46, 38, 20)[m] * k, 19 * k, 18, (17, 14, 8)[m], RUBY) for m in range(3)] for e in (-1, 1)]
    else: w.part = "mouth of " + name; [w.plate(h + (f * math.sqrt(max(0, 0.9 - (0.34 * v) ** 2)) - u * 0.32 + s * 0.34 * v) * 76 * k, W.unit(f - u * 0.3 + s * 0.3 * v), s, (12, 16, 25 * k), JADE) for v in (-1.5, -0.5, 0.5, 1.5)]
    w.part = name; orb(w, h, 68 * k, int(25 * k), t, 15); w.part = "body of " + name; [w.ring(h - UP * (80 + 31 * m) * k - g0 * 5 * m * k, UP, (52, 68, 78, 82, 80, 72)[m] * k, 28 * k, 22, int((11, 15, 17, 18, 17, 15)[m] * k), t2 if m in (1, 2, 3) else t) for m in range(6)]; w.part = "crest of " + name; [w.plate(h - f * (18 + 24 * m) * k + u * (78 - 11 * m) * k, s, W.unit(u - f * 0.3 * m), (21 * k, 20, 36 * k), t2) for m in range(4)]; return f, s, u


def crowd(w):
    h = np.array([-352.0, -215.0, 655.0]); w.part = "hand over his mouth"; f = W.unit(np.array([0.36, 0.24, 0.90])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); [w.plate(h + f * 108 - u * 26 + s * 17 * v, f, W.unit(u + s * 0.1 * v), (15, 18, 52), GOLD) for v in (-1.5, -0.5, 0.5, 1.5)]; w.rod([h + f * 92 - u * 62, h - UP * 150 + f * 100 + X * 60, h - UP * 135 + X * 84], 32, 26, 36, GOLD, normal=f); newt(w, h, f, 1.32, GOLD, W.BLUE, True, "the newt with the tickle")
    h = np.array([356.0, -205.0, 655.0]); g = W.unit(np.array([-0.40, 0.26, 0.90])); w.part = "hat of his wife"; [w.ring(h + UP * (94 + 23 * m), UP, (96, 58, 52)[m], 21, 40 if m == 0 else 20, (20, 14, 12)[m], RUBY if m != 1 else GOLD) for m in range(3)]; f, s, u = newt(w, h, g, 1.30, JADE, RUBY, False, "his wife"); w.part = "arm of his wife"; hand = np.array([168.0, -290.0, 735.0]); w.rod([h - UP * 140 - X * 86 + f * 40, h - UP * 150 - X * 130 + f * 70, hand + X * 34], 30, 26, 36, JADE, normal=UP); w.part = "cough sweet"; orb(w, hand - X * 6 + UP * 20, 27, 14, RUBY, 12); [w.plate(hand - X * 6 + UP * 20 + X * 45 * e, Z, X * e, (34, 12, 24), GOLD) for e in (-1, 1)]
    P = [(a, r_) for r_, n in ((640.0, 5), (790.0, 7)) for a in np.linspace(-1.0, 1.0, n) if not (r_ == 640.0 and abs(a) > 0.4 and False)]
    for i, (a, r_) in enumerate([(e * x, r_) for e in (-1, 1) for x, r_ in ((1.02, 640.0), (1.34, 640.0), (1.66, 640.0), (1.00, 830.0), (1.24, 820.0), (1.50, 810.0))]):
        b = np.array([math.sin(a) * r_, GROUND + 20, math.cos(a) * r_]); g = W.unit(-b * np.array([1, 0, 1])); q = np.cross(UP, g); up = 70 if r_ > 700 else 0; b = b + UP * up; w.part = "folding chair"; [w.plate(b + UP * 52 - q * 0 - g * 6 + 0 * X, UP, q, (62, 13, 74), W.BLUE)]; w.plate(b + UP * 104 - g * 44, g, q, (54, 12, 74), W.BLUE); [w.rod([b + q * 42 * e - g * 34 - UP * up, b + q * 42 * e + g * 20 + UP * 40], 13, 13, 40, W.BLUE, normal=q) for e in (-1, 1)]
        t = (GOLD, RUBY, JADE)[i % 3]; w.part = "small newt"; [w.ring(b + UP * (74 + 24 * m), UP, (34, 35, 29)[m], 22, 16, (11, 11, 9)[m], t) for m in range(3)]; orb(w, b + UP * 172 + g * 6, 37, 18, t, 12); w.part = "eye of a small newt"; [w.ring(b + UP * 194 + g * 38 + q * 21 * e, W.unit(g + q * 0.5 * e), 13, 14, 12, 8, W.BLUE) for e in (-1, 1)]


def cave(w):
    w.part = "sign"; c = np.array([0.0, -440.0, 655.0]); n = W.unit(np.array([0, 0.5, 0.86])); u = np.cross(n, X); write_(w, "SHH", c + n * 14, n, u, 14, 12, GOLD); w.plate(c, n, X, (130, 12, 330), W.BLUE)
    w.part = "bat"; r = np.random.default_rng(3)
    for i, a in enumerate((-1.24, -0.98, -0.74, 0.74, 0.98, 1.24)):
        c = np.array([math.sin(a) * 760, 455.0, math.cos(a) * 640]); g = W.unit(np.array([-c[0], -500.0, 300 - c[2]])); q = W.unit(np.cross(UP, g)); t = RUBY if i % 2 else GOLD; w.part = "eye of a bat"; [w.ring(c - UP * 92 + g * 34 + q * 16 * e, g, 11, 13, 13, 7, W.BLUE) for e in (-1, 1)]; w.part = "bat"; orb(w, c - UP * 88, 33, 16, t, 12); [w.plate(c - UP * 128 + q * 20 * e, g, W.unit(-UP + q * 0.35 * e), (20, 12, 34), t) for e in (-1, 1)]; [w.ring(c + UP * (-40 + 25 * m), UP, (30, 32, 24)[m], 23, 14, (9, 10, 8)[m], t) for m in range(3)]; [w.plate(c - UP * (24 - 4 * m) + q * e * (42 + 7 * m) - g * 5, W.unit(g + q * 0.6 * e), UP, (24, 10, 78 - 14 * m), JADE) for e in (-1, 1) for m in range(2)]; w.part = "ledge for the bats"; w.plate(c + UP * 54, UP, q, (76, 26, 118), RUBY if i % 2 == 0 else GOLD)
    w.part = "stone from the roof"
    for i, p in enumerate(W.fibonacci(70)):
        if p[1] < 0.42 or p[1] > 0.93: continue
        c = p * 985; L = 3 + i % 4; [w.ring(c - UP * (10 + 40 * m), UP, (44 - 9 * m) * (1.2 if i % 3 else 0.9), 37, 20, max(6, 11 - 2 * m), (GOLD, W.BLUE, RUBY)[i % 3]) for m in range(L)]
    w.part = "stone from the floor"
    for i, a in enumerate(np.linspace(1.75, 4.53, 13)):
        r_ = 700 + 120 * (i % 2); c = np.array([math.sin(a) * r_, GROUND + 20, math.cos(a) * r_]); [w.ring(c + UP * 42 * m, UP, 62 - 9 * m, 39, 24, max(7, 15 - 2 * m), (W.BLUE, GOLD, RUBY)[(i + m // 2) % 3]) for m in range(3 + i % 4)]
    w.part = "curtain of stone"; [[w.plate(p * (1 + 0.035 * math.sin(q * 1.9)) + UP * (-440 + 118 * j), W.unit(n + 0.3 * math.cos(q * 1.9) * np.cross(UP, n)), UP, (78, 15, 113), (JADE, RUBY, W.BLUE, RUBY)[(q + j // 3) % 4]) for j in range(8) if np.linalg.norm(p * 1.035 + UP * (-440 + 118 * j)) < 1010] for q, p, n in back(925.0, 38, 0.86, 2.14)]; w.part = "wet floor"; ground(w, lambda m, q: JADE if (q + 2 * m) % 4 == 0 else RUBY if (q + m) % 2 else W.BLUE)


def build(w):
    drop(w)
    crowd(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "window in the drop", "upside down crowd", "light along the edge", "drop", "long stone", "short stone", "ring in the pool", "hand over his mouth", "eye of the newt with the tickle", "blown out cheek", "the newt with the tickle", "body of the newt with the tickle", "crest of the newt with the tickle", "hat of his wife", "eye of his wife", "mouth of his wife", "his wife", "body of his wife", "crest of his wife", "cough sweet", "arm of his wife", "sign", "folding chair", "eye of a small newt", "small newt", "eye of a bat", "bat", "ledge for the bats", "stone from the roof", "stone from the floor", "curtain of stone", "wet floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Stairwell", "membrane": "Strata", "cytoplasm": ("Drop", "rays"), "sky": "Whatisitfor"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Dragonfly", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
