"""The room behind the big clock, up two hundred steps, on a Tuesday, at a minute to four."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "farasyouare"
SEED = 5993
NAME = "He Has Got as Far as You Are"
DESCRIPTION = "The core is the big wheel. It goes round once an hour. It is lovely and warm up here, out of the wind, and nobody else ever comes, and Mr Tull winds it up on a Tuesday and Mrs Lal brings a cake. They have got a table and two chairs and a pot with a cosy on. And they talk about everything. They talk about the bus, and her sister's knee. But it strikes every quarter, and when it strikes you cannot hear anything, not your own cup. You just have to stop, with your mouth open, and look at each other till it has done. He has been trying to say something since April. He has worked it out. It takes eleven seconds, if he does not say um. And every Tuesday he gets a good run at it, and he puts his cup down, and he says, Nita, I have been thinking, and what I think is that you are, and then the little wheel goes click, and the hammer goes up. She has heard that much twenty-six times. She has had it worked out since May. She is just waiting for it to stop."
ORIGIN = {
    "maker": "the big wheel",
    "today": "about to strike",
    "needs": "a great round wheel with teeth all round it and spokes and a hub, wheels of every size all round the walls with teeth that nearly touch, three big bells overhead with hammers lifted, ropes with weights on them, a man seen from behind with a cup held up, a table with a teapot in a cosy and a cake with a slice out of it, a spanner, an oil can",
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
    f = W.unit(np.array([f[0], 0, f[2]])); s = np.cross(UP, f); w.part = "leg of a " + name; [w.rod([c + s * 17 * v * k + f * 14 * v * k, c + s * 17 * v * k + UP * 62 * k], 22 * k, 24 * k, 30 * k, t2, normal=f) for v in (-1, 1)]; w.part = name; [w.ring(c + UP * (76 + 24 * m) * k, UP, (34, 37, 36, 28)[m] * k, 22 * k, 18 * k, 9, t) for m in range(4)]; w.part = "head of a " + name; [w.ring(c + UP * (182 + 21 * m) * k, UP, (22, 25)[m] * k, 19 * k, 18 * k, 7, W.BLUE) for m in range(2)]; w.part = "hat of a " + name; [w.ring(c + UP * (224 + 17 * m) * k, UP, (34, 21)[m] * k, 15 * k, (24, 18)[m] * k, 8, hat) for m in range(2 if hat is not None else 0)]
    w.part = "arm of a " + name; [w.rod([c + UP * 146 * k + s * 38 * v * k, c + UP * (146 + arms[i] * 0.5) * k + s * 50 * v * k + f * 24 * k, c + UP * (146 + arms[i]) * k + s * 34 * v * k + f * 62 * k], 17 * k, 17 * k, 28 * k, t, normal=s) for i, v in enumerate((-1, 1))]


def stone(w, base, up, n, r, h, t, name):
    w.part = name
    for j in range(n): q = j / max(1, n - 1); w.ring(base + up * h * (j + 0.5), up, max(12, r * (1 - q) ** 0.8 * (1 + 0.16 * math.sin(j * 2.3 + r)) + 8), h * 0.93, max(12, 26 * (1 - 0.5 * q)), max(5, round(3 + r * (1 - q) / 9)), t[j % len(t)])


def wheel(w, c, o, r, t, hub, n=None, deep=34, spokes=5, turn=0.0):
    x = W.unit(np.cross(UP + 0.001 * X, o)); y = np.cross(o, x); n = n or max(8, round(2 * math.pi * r / 44)); [w.plate(c + (x * math.cos(h) + y * math.sin(h)) * r, o, -x * math.sin(h) + y * math.cos(h), (24, deep, 2 * math.pi * r / n * 0.88), t) for h in 2 * math.pi * np.arange(n) / n + turn]
    m = max(8, round(2 * math.pi * (r + 24) / 46)); [w.plate(c + (x * math.cos(h) + y * math.sin(h)) * (r + 25), o, x * math.cos(h) + y * math.sin(h), (18, deep, 22), t) for h in 2 * math.pi * np.arange(m) / m + turn]
    w.ring(c, o, max(9, r * 0.14), deep + 8, max(14, r * 0.16), 7, hub); a, b = r * 0.25 + 4, r - 16
    if b - a > 16: q = max(1, round((b - a) / 60)); [w.plate(c + (x * math.cos(h) + y * math.sin(h)) * (a + (b - a) * (j + 0.5) / q), o, x * math.cos(h) + y * math.sin(h), (14, deep * 0.6, (b - a) / q * 0.9), hub) for h in 2 * math.pi * np.arange(spokes) / spokes + turn for j in range(q)]


def big(w):
    w.part = "tooth of the big wheel"
    for i in range(30): h = 2 * math.pi * i / 30; e = np.array([math.cos(h), math.sin(h), 0]); w.plate(e * 575 + Z * 60, Z, e, (56, 90, 58), GOLD)
    w.part = "rim of the big wheel"; w.ring(Z * 60, Z, 518, 90, 44, 56, GOLD)
    def on(x, y, a, size, t, n=508): d = np.array([x, y, math.sqrt(1 - x * x - y * y)]); v = np.array([math.cos(a), math.sin(a), 0.0]); w.plate(d * n, d, W.unit(v - d * (v @ d)), size, t)
    w.part = "spoke of the big wheel"; [on(0.18 * math.cos(h) + 0.098 * j * math.cos(h), 0.18 * math.sin(h) + 0.098 * j * math.sin(h), h, (50 + 6 * j, 46, 46 + 5 * j), GOLD) for h in np.arange(6) * math.pi / 3 + math.pi / 6 for j in range(1, 8) if 0.18 + 0.098 * j < 0.90]
    w.part = "hub of the big wheel"; w.ring(Z * 500, Z, 66, 60, 46, 12, W.BLUE); w.ring(Z * 520, Z, 18, 40, 26, 6, GOLD); w.part = "back of the big wheel"; shell(w, lambda d: RUBY, 27, 474.0, 56)


def works(w):
    S = ((0.80, -330, 120), (1.12, -190, 96), (1.38, -360, 88), (1.62, -190, 110), (1.94, -340, 104), (2.22, -170, 90), (2.50, -330, 100), (2.80, -170, 108), (3.14, -340, 112), (0.92, 20, 92), (1.26, 110, 118), (1.62, 60, 74), (1.90, 190, 104), (2.26, 90, 100), (2.60, 210, 92), (2.92, 80, 88)); i = 0
    for a, y, r in S:
        for v in (1, -1):
            if v < 0 and abs(a - 3.14) < 0.01: continue
            A = a if v > 0 else 2 * math.pi - a; o = np.array([math.sin(A), 0, math.cos(A)]); i += 1; t = (JADE, RUBY, W.BLUE)[i % 3]; w.part = "wheel on the wall"; R = math.sqrt(max(0, 1050 ** 2 - (abs(y) + r + 40) ** 2)); wheel(w, o * min(890, R - 20) + UP * y, o, r, t, GOLD if i % 2 else W.BLUE, turn=0.3 * i)
    w.part = "post of the clock room"
    for i in range(13):
        a = 0.78 + (2 * math.pi - 1.56) * i / 12; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o)
        for j in range(11): y = GROUND + 60 + 92 * j; r = min(985.0, math.sqrt(max(0, 1090 ** 2 - (abs(y) + 46) ** 2)) - 30); w.plate(o * r + UP * y, o, UP, (56, 46, 86), W.BLUE if (i + j) % 4 else JADE)
    w.part = "rope with a weight"
    for i in range(10):
        a = 0.98 + (2 * math.pi - 1.96) * i / 9; o = np.array([math.sin(a), 0, math.cos(a)]); c = o * 690; b = -260 + 150 * ((i * 3) % 4); w.rod([c + UP * 640, c + UP * b], 9, 9, 62, W.BLUE); [w.ring(c + UP * (b - 30 - 34 * j), UP, 24, 32, 20, 8, RUBY if i % 2 else JADE) for j in range(3)]
    for x, k in ((0, 1.25), (-330, 0.95), (330, 0.95)):
        c = np.array([x, 760.0 if x == 0 else 720.0, -40.0]); w.part = "big bell"; [w.ring(c + UP * k * (96 - 40 * j), UP, k * (46, 72, 84, 96, 122)[j], k * 38, k * 24, (9, 13, 15, 17, 21)[j], GOLD) for j in range(5)]; w.part = "clapper of a bell"; w.ring(c - UP * k * 92, UP, k * 18, k * 34, k * 18, 6, RUBY); w.part = "hammer that is lifted"; h = c + X * (k * 190) * (1 if x >= 0 else -1) - UP * 40; w.plate(h, X, UP, (44, 60, 50), RUBY); w.rod([h + UP * 34, h + UP * 130 - X * 20 * (1 if x >= 0 else -1)], 13, 13, 42, W.BLUE)


def front(w):
    c = np.array([-345.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); walker(w, c, f, 1.5, JADE, W.BLUE, None, (-20, 100), "man with a cup"); s = np.cross(UP, f); w.part = "cup of the man"; h = c + s * 78 + f * 132 + UP * 262; w.ring(h, UP, 20, 34, 12, 8, GOLD); w.plate(h + s * 40, f, UP, (10, 10, 24), GOLD); w.part = "hair of the man"; w.ring(c + UP * 332, UP, 52, 24, 14, 13, W.BLUE)
    k = np.array([385.0, GROUND + 24, 655.0]); w.part = "tea table"; w.ring(k + UP * 108, UP, 62, 16, 118, 14, RUBY); w.ring(k + UP * 52, UP, 14, 92, 18, 6, RUBY); w.ring(k + UP * 4, UP, 40, 12, 34, 10, RUBY); w.part = "teapot in a cosy"; e = k + X * 40 + UP * 116 - Z * 20; [w.ring(e + UP * (20 + 32 * j), UP, 40 - 8 * j, 30, 26, 10 - j, GOLD if j % 2 else JADE) for j in range(3)]; w.ring(e + UP * 116, UP, 8, 22, 14, 5, RUBY); [w.plate(e - X * (72 + 16 * j) + UP * (28 + 20 * j), Z, W.unit(UP - 0.8 * X), (15, 15, 25), JADE) for j in range(2)]
    w.part = "cake with a slice out of it"; [w.plate(k - X * 62 + Z * 34 + np.array([math.cos(h) * 25, 132 + 22 * j, math.sin(h) * 25]), UP, np.array([-math.sin(h), 0, math.cos(h)]), (34, 20, 24), W.BLUE if j else GOLD) for h in np.arange(6) * 2 * math.pi / 7 + 1.9 for j in range(2)]
    b = np.array([75.0, GROUND + 24, 735.0]); w.part = "spanner"; [w.plate(b + X * (-90 + 38 * j) + UP * 10, UP, X, (20, 14, 36), W.BLUE) for j in range(3)]; [w.plate(b + X * 14 + Z * 21 * v + UP * 10, UP, W.unit(X + 0.35 * v * Z), (16, 14, 44), W.BLUE) for v in (-1, 1)]; w.part = "oil can"; w.ring(b + X * 96 + UP * 20, UP, 26, 38, 26, 9, RUBY); w.ring(b + X * 96 + UP * 48, UP, 12, 16, 20, 6, RUBY); w.rod([b + X * 96 + UP * 58, b + X * 66 + UP * 118], 9, 9, 32, GOLD); w.part = "board of the clock room"; ground(w, lambda m, q: JADE if (m * 2 + q) % 5 == 0 else GOLD if (m + 3 * q) % 17 == 0 else W.BLUE)


def build(w):
    big(w)
    front(w)
    works(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hub of the big wheel", "spoke of the big wheel", "tooth of the big wheel", "rim of the big wheel", "back of the big wheel", "cup of the man", "hair of the man", "head of a man with a cup", "man with a cup", "leg of a man with a cup", "arm of a man with a cup", "teapot in a cosy", "cake with a slice out of it", "tea table", "spanner", "oil can", "hammer that is lifted", "clapper of a bell", "big bell", "rope with a weight", "wheel on the wall", "post of the clock room", "board of the clock room")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Clocks", "membrane": "Clockwork", "cytoplasm": ("Cog", "rings"), "sky": "Quarterpast"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Macaw", "element": "Space", "count": 4},
]
HIVES = []
