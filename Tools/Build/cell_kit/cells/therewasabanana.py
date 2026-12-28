"""The bottom of a school bag, on the last day of term."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "therewasabanana"
SEED = 5502
NAME = "There Was a Banana"
DESCRIPTION = "It went in on the second of September. It was a good one. He was going to have it at break, but somebody had brought in a hamster, and by the time that was over the bell had gone. The core is the ball of foil off the sandwiches, and the banana has curled itself round it and gone to sleep. It has been there for a hundred and one days. It has been under the maths book, and the atlas, and a letter that nobody at home ever saw. It has gone from yellow to brown and out at the other side. It has got spots, and it has got ants, and they have got a leader. The crayons moved up to the front pocket in October. At four o'clock today he is going to put the bag down in the kitchen, and his mother is going to stop, and lift up her head, and say what is that. There is a very small fly in here who came in for a look round in November. She thinks it is the best restaurant in the world. She has told everybody."
ORIGIN = {
    "maker": "the fruit fly",
    "today": "who has told everybody",
    "needs": "a big old banana in a curl with brown spots and a black stalk, a ball of crumpled foil, rows of school books on both sides that go away from you with spines and lines on, a zip across the top with teeth and a pull tag, a long wooden ruler with marks, a letter that says SEE ME, crayons with points, a pencil with a rubber on the end, a pencil sharpener with curls of shavings, marbles, a sock with stripes, an apple with one bite out, a line of ants with a flag, a paper aeroplane, a conker on a string, and a fruit fly with a tiny napkin",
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
def banana(w):
    path = lambda t: np.array([math.cos(t) * 665, math.sin(t) * 640 + 30, 150 + 60 * math.cos(2 * t)]); T0, T1, n = 2.75, 6.75, 32; fat = lambda q: 128 * min(1.0, 0.42 + 2.4 * q, 0.34 + 2.6 * (1 - q)); w.part = "spot on the banana"; r = np.random.default_rng(8)
    fr = lambda t: (path(t), W.unit(path(t + 0.02) - path(t - 0.02)))
    for k in range(30):
        q = r.uniform(0.08, 0.9); c, g = fr(T0 + (T1 - T0) * q); o = W.unit(c * np.array([1, 1, 0])); s = W.unit(np.cross(g, o)); a = r.uniform(-0.9, 0.9); d = W.unit(o * math.sin(a) + Z * math.cos(a)); d = W.unit(d - g * np.dot(d, g)); L = r.uniform(18, 42); w.plate(c + d * (fat(q) + 13), d, g, (L * 0.7, 9, L), RUBY)
    w.part = "stalk of the banana"; c, g = fr(T1); w.rod([c, c + g * 60, c + g * 120 + X * 20], 56, 50, 40, RUBY, normal=Z); w.plate(c + g * 136 + X * 24, Z, X, (30, 62, 74), JADE); c, g = fr(T0); w.rod([c, c - g * 44], 44, 40, 36, RUBY, normal=Z); w.part = "edge of the peel"
    for i in range(n):
        q = (i + 0.5) / n; c, g = fr(T0 + (T1 - T0) * q); o = W.unit(c * np.array([1, 1, 0]))
        for a in (0.05, 1.15, -1.05):
            d = o * math.sin(a) + Z * math.cos(a); d = W.unit(d - g * np.dot(d, g)); w.plate(c + d * (fat(q) + 5), d, g, (15, 15, 74), JADE)
    w.part = "side of the banana"
    for i in range(n):
        q = (i + 0.5) / n; c, g = fr(T0 + (T1 - T0) * q); R = fat(q); m = 10; o = W.unit(c * np.array([1, 1, 0]))
        for j in range(m):
            a = 2 * math.pi * (j + 0.5) / m; d = o * math.sin(a) + Z * math.cos(a); d = W.unit(d - g * np.dot(d, g)); w.plate(c + d * (R - 6), d, g, (2 * math.pi * R / m - 5, 16, 80 + 26 * np.dot(d, o)), GOLD)


def foil(w):
    w.part = "crumpled foil"; r = np.random.default_rng(4); n = 210
    for i in range(n):
        v = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); e = W.unit(d + r.normal(size=3) * 0.24); w.plate(d * (486 + r.uniform(-14, 16)), e, W.unit(np.cross(e, r.normal(size=3))), (r.uniform(62, 104), 11, r.uniform(74, 116)), (W.BLUE, W.BLUE, JADE)[i % 3])


def books(w):
    k = 0; r = np.random.default_rng(6)
    for e in (-1, 1):
        z = 610.0
        while z > -640:
            t = (72.0, 96.0, 60.0, 84.0)[k % 4]; h = (720.0, 860.0, 640.0, 780.0, 900.0)[k % 5]; T = (RUBY, JADE, W.BLUE)[k % 3]; z -= t / 2; x = 860.0 if abs(z) < 430 else 800.0; x *= e; f = X * -e; y0 = -470.0
            if math.hypot(abs(x), z) < 1010:
                w.part = "band on the spine"
                for y in (y0 + 70, y0 + h - 70, y0 + h - 104):
                    if math.sqrt(x * x + y * y + z * z) < 1090:
                        w.plate(np.array([x, y, z]) + f * 17, f, Z, (17, 11, t - 16), GOLD)
                w.part = "title on the spine"; L = 0.34 * h; w.plate(np.array([x, y0 + h * 0.55, z]) + f * 17, f, UP, (t * 0.36, 11, L), W.BLUE if T != W.BLUE else RUBY); w.part = "spine of a school book"; m = 6
                for q in range(m):
                    p = np.array([x, y0 + h * (q + 0.5) / m, z])
                    if np.linalg.norm(p) < 1090:
                        w.plate(p, f, UP, (t - 7, 20, h / m - 4), T)
                w.part = "pages"; p = np.array([x + 100 * e, y0 + h - 8, z])
                if np.linalg.norm(p) < 1080:
                    w.plate(p, UP, X, (t - 22, 12, 150), W.BLUE if T != W.BLUE else GOLD)
            z -= t / 2 + 9; k += 1


def rubbish(w):
    w.part = "word on the letter"; c = np.array([-600.0, 250.0, 660.0]); g = W.unit(np.array([0.35, -0.1, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); write_(w, "SEE", c + g * 17 + u * 44, g, u, 10, 11, GOLD); write_(w, "ME", c + g * 17 - u * 50, g, u, 10, 11, GOLD); w.part = "letter from the school"
    for m in (-1, 1):
        w.plate(c + u * 57 * m, g, s, (112, 9, 270), W.BLUE)
    w.part = "mark on the ruler"; a, b = np.array([-520.0, -500.0, 640.0]), np.array([420.0, -565.0, 680.0]); d = W.unit(b - a); g = W.unit(np.array([0, 0.75, 1.0])); g = W.unit(g - d * np.dot(g, d)); u = np.cross(g, d); u = u if u[1] > 0 else -u; L = np.linalg.norm(b - a)
    for q in range(31):
        w.plate(a + d * (18 + q * (L - 36) / 30) + g * 14 + u * (27 if q % 5 else 19), g, u, (7, 9, 24 if q % 5 else 42), RUBY)
    w.part = "wooden ruler"
    for q in range(8):
        w.plate(a + d * L * (q + 0.5) / 8, g, d, (92, 14, L / 8 - 4), GOLD)
    w.part = "crayon"
    for (x, y, z), (dx, dy), T in (((-640.0, -250.0, 660.0), (0.5, 1.0), RUBY), ((-730.0, -300.0, 600.0), (0.2, 1.0), JADE), ((-560.0, -330.0, 690.0), (0.9, 0.7), W.BLUE)):
        c = np.array([x, y, z]); d = W.unit(np.array([dx, dy, 0.1]))
        for q in range(4):
            w.ring(c + d * (38 * q - 60), d, 25, 35, 15, 8, T if q % 3 else GOLD)
        w.ring(c + d * 92, d, 17, 22, 14, 7, T); w.plate(c + d * 114, Z, d, (13, 13, 22), T)
    w.part = "pencil with a rubber on the end"; a, b = np.array([700.0, 120.0, 610.0]), np.array([470.0, 480.0, 640.0]); d = W.unit(b - a); w.rod([a, b], 46, 42, 60, JADE, normal=Z); w.ring(a - d * 24, d, 26, 26, 14, 8, W.BLUE); w.ring(a - d * 54, d, 24, 34, 24, 8, RUBY); w.rod([b, b + d * 60], 40, 36, 20, GOLD, normal=Z, taper=lambda t: 1 - 0.75 * t); w.part = "pencil sharpener"; c = np.array([620.0, -400.0, 660.0]); w.plate(c, W.unit(Z + UP * 0.5), X, (72, 56, 112), RUBY); w.plate(c + np.array([0, 24.0, 40]), W.unit(Z + UP * 0.8), X, (42, 11, 104), W.BLUE); w.ring(c + np.array([68.0, 0, 6]), X, 21, 14, 14, 9, GOLD); w.part = "curl of shaving"
    for k, (x, y) in enumerate(((490.0, -450.0), (730.0, -300.0), (560.0, -290.0))):
        c = np.array([x, y, 670.0]); w.rod([c + np.array([math.cos(t) * (16 + 6 * t), math.sin(t) * (16 + 6 * t), 5 * t]) for t in np.linspace(0, 7.4, 15)], 24, 8, 21, (GOLD, JADE, GOLD)[k], normal=Z)
    w.part = "marble"
    for k, (x, y, z, R) in enumerate(((250.0, -470.0, 680.0, 44), (-150.0, -480.0, 690.0, 36), (120.0, -490.0, 720.0, 30))):
        c = np.array([x, y, z]); orb(w, c, R, 20, (JADE, W.BLUE, RUBY)[k], 10); w.ring(c, W.unit(np.array([0.5, 1.0, 0.6])), R + 12, 13, 9, 12, GOLD)
    w.part = "sock with stripes"; p = W.resample(np.array([np.array([660.0, 320.0, 560.0]), np.array([690.0, 230.0, 590.0]), np.array([650.0, 160.0, 620.0]), np.array([560.0, 130.0, 650.0])]), 32.0)
    for i in range(len(p) - 1):
        w.ring((p[i] + p[i + 1]) / 2 + X * 90, W.unit(p[i + 1] - p[i]), 46, 29, 15, 11, W.BLUE if i % 2 else RUBY)
    w.part = "apple with one bite out"; c = np.array([-440.0, 480.0, 640.0]); n = 60
    for i in range(n):
        v = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v * 0.92, q * math.sin(a)])
        if np.dot(W.unit(d), W.unit(np.array([0.75, 0.15, 0.65]))) < 0.82:
            w.plate(c + d * 72, W.unit(d), W.unit(np.cross(d, UP) + 0.01 * X), (34, 12, 34), RUBY)
    orb(w, c + np.array([22.0, 4, 20]), 40, 16, W.BLUE, 10); w.rod([c + UP * 66, c + np.array([-14.0, 112, 0])], 12, 12, 24, JADE, normal=Z); w.plate(c + np.array([20.0, 100, 4]), W.unit(Z + UP * 0.3), W.unit(X + UP * 0.4), (26, 8, 58), JADE)


def small(w):
    w.part = "flag of the ants"; path = lambda t: np.array([math.cos(t) * 800, math.sin(t) * 775 + 30, 260.0]); p = path(3.62); w.rod([p, p + np.array([-10.0, 110, 20])], 8, 8, 30, W.BLUE, normal=Z); w.plate(p + np.array([28.0, 92, 20]), Z, X, (42, 8, 66), GOLD); w.part = "ant"
    for k in range(13):
        t = 3.62 + 0.165 * k; c = path(t); g = W.unit(path(t + 0.02) - c); o = W.unit(c * np.array([1, 1, 0]))
        if np.linalg.norm(c) > 1080 or 4.4 < t < 5.0:
            continue
        for q, L in enumerate((22, 16, 24)):
            w.plate(c + g * (24 * q - 24), Z, g, (L * 0.86, 18, L), RUBY)
        for q in range(3):
            for e in (-1, 1):
                w.plate(c + g * (15 * q - 15) + o * 22 * e, Z, W.unit(o * e + g * 0.3 * (q - 1)), (5, 5, 25), JADE)
    w.part = "tooth of the zip"
    for q in range(29):
        x = -560.0 + 40 * q; y = 760 - 0.00018 * x * x
        for e in (-1, 1):
            p = np.array([x + 9 * e, y, 330.0 + 24 * e + 0.0002 * x * x]); w.plate(p, UP, Z, (17, 24, 34), W.BLUE if e > 0 else GOLD)
    w.part = "cloth beside the zip"
    for q in range(12):
        x = -560.0 + 102 * q; y = 760 - 0.00018 * x * x
        for e in (-1, 1):
            w.plate(np.array([x, y + 14, 330.0 + 100 * e + 0.0002 * x * x]), W.unit(UP - Z * 0.35 * e), X, (108, 14, 98), JADE if q % 2 else RUBY)
    w.part = "pull tag of the zip"; c = np.array([190.0, 690.0, 440.0]); w.plate(c + UP * 40, Z, UP, (54, 30, 44), GOLD); w.ring(c - UP * 26, Z, 34, 13, 14, 12, GOLD); w.plate(c - UP * 100, Z, UP, (30, 13, 78), W.BLUE); w.part = "paper aeroplane"; c = np.array([-80.0, 560.0, 700.0]); d = W.unit(np.array([-1.0, 0.25, 0.3])); u = W.unit(UP - d * np.dot(UP, d)); s = np.cross(d, u)
    for m in range(4):
        L = 150 - 30 * m
        for e in (-1, 1):
            w.plate(c - d * (18 * m) + s * e * (14 + 23 * m) + u * 5 * m, W.unit(u - s * 0.2 * e), d, (22, 8, L), W.BLUE)
    w.plate(c - d * 20 - u * 26, s, d, (42, 8, 104), GOLD); w.part = "conker on a string"; c = np.array([420.0, 270.0, 730.0]); orb(w, c, 40, 22, RUBY, 11); w.ring(c + UP * 34, UP, 17, 13, 10, 8, W.BLUE); w.rod([c + UP * 44, c + np.array([14.0, 140, -20]), c + np.array([-10.0, 230, -50])], 8, 8, 34, W.BLUE, normal=Z); w.part = "fruit fly with a napkin"; c = np.array([-280.0, -330.0, 760.0]); h = c + UP * 44
    for e in (-1, 1):
        w.ring(h + np.array([20.0 * e, 6, 18]), W.unit(Z + X * 0.5 * e), 9, 11, 15, 9, RUBY)
        for m in range(3):
            w.plate(c + np.array([e * (46 + 30 * m), 24 + 16 * m, -10]), W.unit(Z + UP * 0.3), W.unit(np.array([e, 0.5, 0])), (40 - 5 * abs(m - 1), 7, 28), W.BLUE)
    orb(w, h, 22, 12, GOLD, 8); w.plate(c + np.array([0, 10.0, 34]), Z, UP, (34, 8, 44), W.BLUE); orb(w, c - UP * 14, np.array([26, 40, 26]), 20, JADE, 9)


def build(w):
    banana(w)
    foil(w)
    rubbish(w)
    small(w)
    books(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "spot on the banana", "stalk of the banana", "edge of the peel", "side of the banana", "crumpled foil", "band on the spine", "title on the spine", "spine of a school book", "pages", "word on the letter", "letter from the school", "mark on the ruler", "wooden ruler", "crayon", "pencil with a rubber on the end", "pencil sharpener", "curl of shaving", "marble", "sock with stripes", "apple with one bite out", "flag of the ants", "ant", "tooth of the zip", "cloth beside the zip", "pull tag of the zip", "paper aeroplane", "conker on a string", "fruit fly with a napkin")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Icecreamvan", "membrane": "Lostproperty", "cytoplasm": ("Wonkywheel", "layers"), "sky": "Bookpiles"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Bee", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Cicada", "element": "Space", "count": 4},
]
HIVES = []
