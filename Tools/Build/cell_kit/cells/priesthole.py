"""The inside of a wall of a big old house, on the twenty-fourth of December."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "priesthole"
SEED = 5986
NAME = "There Is a Very Good Alto in the Wall"
DESCRIPTION = "The core is his eye. There is a knot in the oak that comes out, and that is where he puts it. They knocked at supper time, so he got into the wall, as you did, behind the bookcase, and he said that he would be ten minutes. That was on Tuesday. They had a look round. There were twenty of them, with boots on, and a captain. They tapped on everything. And then it snowed. So the captain said that he hoped it was not a trouble, and they stayed. They have been very nice about it. They have chopped the wood. They are doing the bit now where everybody has got a candle and stands round the fire and sings, and they have got a good loud bottom, and nothing at all in the middle. It is killing him. He has got his hand over his mouth. And it comes to the third verse, and it just comes out. The captain put his finger up. He went along the wall with his ear against it, very slowly. He said, could he do that again."
ORIGIN = {
    "maker": "his eye",
    "today": "at the knot hole",
    "needs": "a great round eye in a ring of wood, walls of oak panels in squares all round, a bookcase with books, a ring of soldiers with candles who sing with their mouths open, garlands with berries, beams overhead, a captain seen from behind with his ear out and a finger up, a fire with logs, a plate with a pie, a hat with a feather",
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


def knothole(w):
    def on(x, y, a, size, t, n=508): d = np.array([x, y, math.sqrt(1 - x * x - y * y)]); v = np.array([math.cos(a), math.sin(a), 0.0]); w.plate(d * n, d, W.unit(v - d * (v @ d)), size, t)
    w.part = "middle of his eye"; [w.ring(Z * (math.sqrt(512 ** 2 - r * r) + 8), Z, r, 34, 44, n, RUBY) for r, n in ((26, 6), (70, 12), (112, 18))]; w.part = "shine in his eye"; [on(0.13 + 0.07 * i, 0.15 + 0.07 * j, 0, (32, 34, 32), W.BLUE, 552) for i, j in ((0, 0), (1, 0), (0, 1), (1, 1))]
    w.part = "colour of his eye"; [w.plate(np.array([math.cos(h) * r, math.sin(h) * r, math.sqrt(512 ** 2 - r * r)]), W.unit(np.array([math.cos(h) * r, math.sin(h) * r, math.sqrt(512 ** 2 - r * r)])), np.array([-math.sin(h), math.cos(h), 0]), (42, 40, 2 * math.pi * r / n * 0.88), GOLD if (i + (r > 170)) % 2 else JADE) for r, n in ((160, 22), (206, 28)) for i, h in enumerate(np.arange(n) * 2 * math.pi / n)]
    w.part = "ring of the knot hole"
    for k in range(4):
        r = 420 + 50 * k; n = round(r / 8.5)
        for i in range(n): h = 2 * math.pi * i / n; R = r + 9 * math.sin(3 * h + k) + 6 * math.sin(5 * h); w.plate(np.array([math.cos(h) * R, math.sin(h) * R, 372 - 44 * k]), Z, np.array([-math.sin(h), math.cos(h), 0]), (46, 44, 2 * math.pi * r / n * 0.93), RUBY if k % 2 else GOLD)
    w.part = "eyelid"; [on(x, 0.60 - 0.55 * x * x, math.atan(-1.1 * x), (56, 46, 52), GOLD, 508) for x in np.linspace(-0.56, 0.56, 12)]
    w.part = "eye"; shell(w, lambda d: W.BLUE, 27, 474.0, 56)


def panels(w):
    g = 2 * math.pi - 1.44; n = 32
    for k in range(5):
        y = GROUND + 190 + 156 * k; r = min(985.0, math.sqrt(1085 ** 2 - (abs(y) + 74) ** 2) - 34)
        for i in range(n):
            a = 0.72 + g * (i + 0.5) / n; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); L = g * r / n; c = o * r + UP * y
            if i in range(20, 25) and k < 4:
                w.part = "bookcase"; w.plate(c - UP * 70, UP, s, (80, 14, L * 0.97), JADE); x = -L / 2 + 14; j = 0
                w.part = "book in the bookcase"
                while x < L / 2 - 14: h = 84 + 14 * ((i * 3 + j * 5 + k) % 4); w.plate(c + s * x + UP * (h / 2 - 60), o, UP, (22, 54, h), (RUBY, JADE, GOLD, W.BLUE, RUBY)[(i + j * 2 + k) % 5]); x += 26; j += 1
                continue
            w.part = "frame of the panel"; [w.plate(c + UP * 68 * v, o, s, (20, 40, L * 0.96), W.BLUE) for v in (-1, 1)]; w.plate(c + s * (L / 2 - 8), o, UP, (18, 40, 110), W.BLUE); w.part = "panel of the wall"; w.plate(c + o * 12, o, s, (108, 18, L * 0.74), JADE if (i + k) % 2 else W.BLUE); (i + k) % 2 or (setattr(w, "part", "carving on the panel"), [w.plate(c - o * 6 + (s * math.cos(h) + UP * math.sin(h)) * 28, o, s * math.cos(h) + UP * math.sin(h), (18, 12, 32), RUBY) for h in np.arange(4) * math.pi / 2 + math.pi / 4])
    m = 20
    for i in range(m):
        a = 0.84 + (2 * math.pi - 1.68) * i / (m - 1); o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); c = o * (710 + 60 * (i % 2)) + UP * (GROUND + 58 + 30 * (i % 2)); t = (RUBY, W.BLUE, JADE)[i % 3]; w.part = "soldier who is singing"; [w.ring(c + UP * (18 + 40 * j), UP, 36 - 4 * j, 37, 21, 8, t) for j in range(4)]; w.rod([c - o * 24 + s * 28 + UP * 96, c - o * 62 + s * 20 + UP * 104], 13, 13, 36, t); w.part = "head of a soldier"; w.ring(c + UP * 188, UP, 24, 40, 21, 8, GOLD); w.part = "helmet of a soldier"; w.ring(c + UP * 216, UP, 32, 14, 32, 10, W.BLUE); w.ring(c + UP * 234, UP, 18, 20, 24, 7, W.BLUE); w.part = "mouth that is open"; w.plate(c - o * 38 + UP * 180, o, UP, (15, 10, 18), RUBY); w.part = "candle of a soldier"; e = c - o * 74 + s * 20; w.ring(e + UP * 124, UP, 9, 34, 11, 5, W.BLUE); w.plate(e + UP * 156, o, UP, (12, 12, 26), GOLD)
    w.part = "garland"
    N = 116
    for i in range(N):
        a = 0.74 + (2 * math.pi - 1.48) * (i + 0.5) / N; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); y = 372 - 74 * abs(math.sin((a - 0.74) * 5.2)); c = o * 830 + UP * y; w.part = "garland"; [w.plate(c + UP * 6 * v, o, W.unit(s + 0.8 * v * UP), (14, 20, 42), JADE) for v in (-1, 1)]; i % 4 == 2 and (setattr(w, "part", "berry"), w.ring(c - UP * 28, UP, 10, 20, 13, 6, RUBY))
    w.part = "beam overhead"
    for i in range(7): z = -720 + 200 * i; X0 = math.sqrt(max(0, 1040 ** 2 - 640 ** 2 - z * z)); q = max(2, round(2 * X0 / 86)); [w.plate(np.array([-X0 + 2 * X0 * (j + 0.5) / q, 640, z]), UP, X, (60, 54, 2 * X0 / q * 0.95), W.BLUE if i % 2 else JADE) for j in range(q)]


def front(w):
    c = np.array([-345.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); walker(w, c, f, 1.5, RUBY, JADE, W.BLUE, (-20, 124), "captain"); s = np.cross(UP, f); w.part = "feather in the hat"; [w.plate(c + UP * (392 + 26 * j) - f * (30 + 34 * j) + s * 20, s, W.unit(UP * (0.9 - 0.4 * j) - f), (34 - 7 * j, 11, 42), GOLD) for j in range(3)]; w.part = "finger up"; h = c + s * 78 + f * 96 + UP * 306; w.plate(h, f, UP, (30, 30, 34), GOLD); w.plate(h + UP * 44, f, UP, (14, 14, 50), GOLD)
    k = np.array([385.0, GROUND + 24, 655.0]); w.part = "stone of the fireplace"; [w.plate(k + np.array([v * 108, 34 + 58 * j, 0]), Z, UP, (54, 80, 55), W.BLUE if j % 2 else JADE) for v in (-1, 1) for j in range(4)]; [w.plate(k + np.array([x, 268, 0]), UP, X, (96, 34, 88), W.BLUE) for x in (-92, 0, 92)]; w.part = "log on the fire"; [w.ring(k + np.array([x, y, 0]), Z, 18, 84, 20, 7, RUBY) for x, y in ((-34, 18), (34, 18), (0, 54))]; w.part = "flame of the fire"; [w.plate(k + np.array([x, 110 + h / 2, 10]), Z, W.unit(UP + 0.004 * x * X), (20, 16, h), GOLD) for x, h in ((-46, 50), (-22, 84), (4, 110), (30, 80), (52, 46))]
    b = np.array([75.0, GROUND + 24, 735.0]); w.part = "pie on a plate"; w.ring(b - X * 20 + UP * 6, UP, 66, 12, 40, 14, W.BLUE); w.ring(b - X * 20 + UP * 32, UP, 40, 36, 46, 12, GOLD); w.part = "leaf on the pie"; [w.plate(b - X * 20 + np.array([math.cos(h) * 20, 58, math.sin(h) * 20]), UP, np.array([math.cos(h), 0, math.sin(h)]), (14, 9, 30), RUBY) for h in (0.5, 2.6, 4.7)]; w.part = "mug"; w.ring(b + X * 82 + UP * 26, UP, 22, 50, 14, 8, JADE); w.plate(b + X * 114 + UP * 26, Z, UP, (12, 12, 34), JADE); w.part = "board of the floor"; ground(w, lambda m, q: RUBY if (m * 2 + q) % 6 == 0 else W.BLUE if m % 2 else JADE)


def build(w):
    knothole(w)
    front(w)
    panels(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shine in his eye", "middle of his eye", "colour of his eye", "eyelid", "ring of the knot hole", "eye", "head of a captain", "hat of a captain", "captain", "leg of a captain", "arm of a captain", "feather in the hat", "finger up", "flame of the fire", "log on the fire", "stone of the fireplace", "leaf on the pie", "pie on a plate", "mug", "candle of a soldier", "mouth that is open", "head of a soldier", "helmet of a soldier", "soldier who is singing", "berry", "garland", "carving on the panel", "book in the bookcase", "bookcase", "panel of the wall", "frame of the panel", "beam overhead", "board of the floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Croziers", "membrane": "Woodgrain", "cytoplasm": ("Spark", "streams"), "sky": "Hearth"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
