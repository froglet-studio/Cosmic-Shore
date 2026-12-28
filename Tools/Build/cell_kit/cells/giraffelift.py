"""A cave with a house in it, on six floors, and a giraffe who has come to stay."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, picture, line

KEY = "giraffelift"
SEED = 6476
NAME = "He Is Only Stopping Until the Weekend"
DESCRIPTION = "The core is his middle. He is a cousin, he is called Desmond, and they had said, you must come and stay. They have the whole of the cave, and it is one room to a floor, with a hole for the ladder. So they said, come in, and he did, and nobody has been able to do anything about it since. His boots are in the cellar with the turnips. His middle is on the landing. He goes up through the kitchen, and he goes up through Gran, and his head is in the attic with the apples. He is no trouble. If you ask him something in the kitchen you have to wait a bit, because it has got to come down. They have put a shelf on him, and there is a clock up. The children go down his neck to breakfast. And Gran is doing him a scarf. She is not a fast knitter, but it has got as far as the parlour. That was in March. And last night he cleared his throat, and everybody held on to something. He said that they had been very kind, and he had been thinking, and they must come to him next. And they all said that that would be lovely, and what is it like. And he said, well, it is all on the one floor."
ORIGIN = {
    "maker": "the middle of a giraffe",
    "today": "a house in a cave where a giraffe goes through all of the floors",
    "needs": "the middle of a giraffe with a shelf and a clock on it, a long neck that goes up through three floors, a head with horns in an attic, four legs in boots in a cellar, a kitchen with a stove and a table, a parlour with a rocking chair and a very long scarf, a landing with beds and two baths, a hall with boots and pictures, ladders, children on the neck, apples, turnips",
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


def on(w, x, y, a, size, t, n=508):
    d = np.array([x, y, math.sqrt(1 - x * x - y * y)]); v = np.array([math.cos(a), math.sin(a), 0.0]); w.plate(d * n, d, W.unit(v - d * (v @ d)), size, t)


def pixels(w, rows, q, y0, t, tall=1.0, n=512):
    mid = (len(rows[0]) - 1) / 2; [on(w, (mid - i) * q, y0 - j * q * tall, 0, (q * 508 * 0.95 * tall, 26, q * 508 * 0.95), t, n) for j, row in enumerate(rows) for i, ch in enumerate(row) if ch == '#']


def hanging(w, teams=((W.BLUE, JADE, W.BLUE), (W.BLUE, W.BLUE, GOLD)), low=0.80):
    for i, d in enumerate(W.fibonacci(520)):
        if d[1] > low and math.hypot(d[0], d[2]) > 0.36 and not (d[2] > 0 and abs(d[0]) < 0.32): stone(w, d * 1085, -UP, 2 + (i * 7) % 4, 32 + 6 * (i % 3), 48, teams[i % 2], "stone that hangs")




def ledges(w, thing, gap, rock, crown):
    """Rows of one thing all the way round on ledges, with the rock of the cave behind them."""
    for q, y in enumerate((-396, -264, -132, 0, 132, 264, 396, 528)):
        r = math.sqrt(1002.0 ** 2 - (y + 100 if y > 0 else y) ** 2); n = int(math.tau * r / gap)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n
            if math.cos(a) * r / 1002 < 0.51: thing(w, a, y, i + q * 3)
        m = int(math.tau * r / 92); w.part = "ledge"
        for i in range(m):
            a = math.tau * i / m
            if math.cos(a) * r / 1002 < 0.54: o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * (r - 4) + UP * (y - 7), UP, np.cross(UP, o), (50, 12, 86), W.BLUE)
    M, R = 27, 1078.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 8 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = rock; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), crown if d[1] > 0.93 else W.BLUE)


def picture(w, rows, teams, Q=0.084):
    """Filled squares on the core: one letter a square, a dot for none."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            x, y = (6 - i) * Q, (6 - j) * Q
            if ch == "." or math.hypot(x, y) > 0.77: continue
            t, w.part = teams[ch]; on(w, x, y, 0.0, (Q * 460, 36, Q * 460), t, 503)


def tube(w, pts, r, n, long, thick, colour, step=36.0):
    """Rings along a smooth line through pts; r and colour are asked at 0 to 1 along it."""
    p = np.array(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); line = []
    for i in range(1, len(p) - 2):
        for t in np.arange(0, 1, 0.05): line.append(0.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    line = np.array(line + [p[-2]]); far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]); k = int(far[-1] / step)
    for j in range(k):
        s = (j + 0.5) / k; a, c, b = [np.array([np.interp(x * far[-1], far, line[:, i]) for i in range(3)]) for x in (s - 0.3 / k, s, s + 0.3 / k)]; w.ring(c, W.unit(b - a), r(s), long, thick, n, colour(s, j))


def roof(w, name, colour):
    """Large stones laid over the top, with the sky between them."""
    w.part = name
    for m in range(7):
        v = 0.1 + 0.16 * m; n = max(5, int(math.tau * 1145 * math.sin(v) / 178))
        for q in range(n): a = math.tau * (q + 0.5 * (m % 2)) / n; d = np.array([math.sin(v) * math.cos(a), math.cos(v), math.sin(v) * math.sin(a)]); w.plate(d * 1146, d, np.cross(UP, d), (170, 16, 168), colour(m, q))


def person(w, p, f, h, T, U, name, up=False):
    f = W.unit(f); s = np.cross(UP, f); P = lambda x, y, d=0.0: p + (s * x + UP * y + f * d) * h; w.part = "leg of " + name; [w.plate(P(0.12 * v, 0.17, 0.1 * v), f, W.unit(UP - f * 0.35 * v), (0.14 * h, 0.14 * h, 0.33 * h), U) for v in (-1, 1)]; w.part = "coat of " + name; w.plate(P(0, 0.53), f, UP, (0.4 * h, 0.27 * h, 0.4 * h), T); w.part = "arm of " + name; [w.plate(P(0.27 * v, 0.76 if up else 0.55, 0.05 if up else 0.12), f, W.unit(UP + (s * 0.3 * v if up else -f * 0.9)), (0.12 * h, 0.12 * h, 0.36 * h), T) for v in (-1, 1)]; w.part = "head of " + name; w.plate(P(0, 0.87), f, UP, (0.26 * h, 0.24 * h, 0.27 * h), GOLD if T != GOLD else JADE); w.part = "hat of " + name; w.plate(P(0, 1.03), UP, s, (0.4 * h, 0.06 * h, 0.4 * h), U); w.plate(P(0, 1.1), UP, s, (0.26 * h, 0.09 * h, 0.26 * h), U)


def out(a):
    return np.array([math.sin(a), 0.0, math.cos(a)])


def box(w, c, size, T, f=Z):
    """size is (wide, tall, deep), and f is the way that it faces."""
    w.plate(c, UP, np.cross(UP, W.unit(f)), (size[2], size[1], size[0]), T)


SPOTS = W.fibonacci(46)


def patch(d):
    near = np.sort(np.linalg.norm(SPOTS - d, axis=1)); return W.BLUE if near[1] - near[0] < 0.105 else RUBY if int(np.argmin(np.linalg.norm(SPOTS - d, axis=1))) % 7 == 3 else GOLD


def middle(w):
    w.part = "clock on Desmond"; [on(w, 0.17 * math.cos(b), 0.34 + 0.17 * math.sin(b), b + math.pi / 2, (24, 24, 41), RUBY, 516) for b in np.arange(12) * math.tau / 12]; on(w, 0.0, 0.34, 0, (62, 16, 62), JADE, 512); [on(w, 0.09 * math.cos(b), 0.34 + 0.09 * math.sin(b), b, (13, 16, 46), JADE, 514) for b in (0.6, 1.9)]
    w.part = "cup on the shelf"; [on(w, 0.12 * i, 0.04, 0, (44, 42, 38), (JADE, GOLD, RUBY)[i % 3], 528) for i in range(-3, 4)]; w.part = "shelf on Desmond"; [on(w, 0.1 * i, -0.04, 0, (17, 56, 49), RUBY, 532) for i in range(-4, 5)]
    w.part = "coat on a hook"
    for i, T in zip((-1.5, -0.5, 0.5, 1.5), (JADE, RUBY, JADE, RUBY)): on(w, 0.19 * i, -0.15, 0, (22, 24, 16), GOLD if i > 0 else W.BLUE, 518); [on(w, 0.19 * i, -0.215 - 0.066 * j, 0, (31, 24, 40 + 11 * j), T, 516) for j in range(4)]
    w.part = "middle of Desmond"; shell(w, patch, 45, 484.0, 35)


def spotted(t, j, k=5):
    return RUBY if j % k == k - 1 else W.BLUE if j % k == 2 else GOLD


def neck(w):
    c = np.array([0.0, 1004.0, 205.0]); w.part = "eye of Desmond"; [w.plate(c + X * 71 * v + UP * 28 + Z * 20, X * v, UP, (31, 12, 36), JADE) for v in (-1, 1)]; w.part = "nostril of Desmond"; [w.plate(c + Z * 252 + X * 20 * v - UP * 24, Z, UP, (13, 11, 17), RUBY) for v in (-1, 1)]
    w.part = "head of Desmond"; [w.ring(c + Z * (-60 + 37 * j) - UP * 5 * j, Z, (56, 66, 64, 58, 50, 46, 46, 40)[j], 34, 20, 11, RUBY if j == 7 else GOLD) for j in range(8)]; w.part = "horn of Desmond"; [w.ring(c + np.array([28.0 * v, 66 + 18 * j, -24.0]), UP, 12 if j < 2 else 16, 16, 9, 6, RUBY if j == 2 else GOLD) for v in (-1, 1) for j in range(3)]
    w.part = "ear of Desmond"; [w.plate(c + np.array([84.0 * v, 44.0, -52.0]), W.unit(Z + UP * 0.3), W.unit(X * v + UP * 0.4), (32, 11, 58), GOLD) for v in (-1, 1)]
    w.part = "neck of Desmond"; tube(w, [np.array([0.0, 470.0, 190.0]), np.array([0.0, 640.0, 168.0]), np.array([0.0, 800.0, 146.0]), np.array([0.0, 975.0, 134.0])], lambda t: 104 - 42 * t, 15, 32, 20, lambda t, j: spotted(t, j), 34.0)
    w.part = "leg of Desmond"
    for x, z in ((-190, 170), (190, 170), (-190, -190), (190, -190)):
        top, foot = np.array([x * 1.0, -470.0, z * 1.0]), np.array([x * 0.96, -872.0, z * 0.96]); w.part = "leg of Desmond"; tube(w, [top, (top + foot) / 2 + np.array([0.06 * x, 0, 14.0]), foot], lambda t: 55 - 11 * t + 9 * math.exp(-((t - 0.55) / 0.08) ** 2), 10, 32, 16, lambda t, j: spotted(t, j, 4), 34.0)
        w.part = "boot of Desmond"; [w.ring(foot + UP * (-8 - 21 * j), UP, 62 if j else 68, 19, 15, 11, GOLD if j == 0 else JADE) for j in range(3)]; box(w, foot + np.array([0, -58.0, 66.0]), (96, 38, 74), JADE)


def scarf(w):
    """It goes round him and off down the stairs."""
    w.part = "scarf"; n = 58
    for i in range(n): b = 0.6 + 0.29 * i; y = 900 - 2.7 * i; r = 112 + 0.42 * (900 - y); w.plate(np.array([0.0, y, 142 + 0.1 * (900 - y)]) + out(b) * r, out(b), np.cross(UP, out(b)), (44, 15, 0.28 * r), JADE if (i // 3) % 2 else RUBY)


def floors(w):
    """Every one of them is open at the front, and has a hole for him."""
    for y, inner, outer, T, name in ((-948.0, 0, 560, W.BLUE, "floor of the cellar"), (-566.0, 0, 900, JADE, "floor of the hall"), (-70.0, 600, 1080, RUBY, "floor of the landing"), (566.0, 0, 950, GOLD, "floor of the kitchen"), (742.0, 0, 830, JADE, "floor of the parlour"), (908.0, 0, 640, RUBY, "floor of the attic")):
        w.part = name
        for i in range(-14, 15):
            for j in range(-12, 13):
                x, z = 76.0 * i, 92.0 * j + 46 * (i % 2); r = math.hypot(x, z)
                if r > outer or r < inner or z > (420 if y < -100 else 330 if y < 0 else 105) or (y < 0 and any(math.hypot(x - a, z - b) < 118 for a in (-186, 186) for b in (168, -186)) and y > -900) or (y > 0 and math.hypot(x, z - 150) < 142 + (60 if y < 700 else 0)): continue
                w.plate(np.array([x, y, z]), UP, Z, (69, 17, 85), W.BLUE if (i + 2 * j) % 3 == 0 else T)


def kitchen(w):
    y = 575.0; w.part = "stove"; c = np.array([460.0, y, -290.0]); f = W.unit(-c * np.array([1, 0, 1]) + Z * 500); box(w, c + UP * 52, (150, 100, 90), RUBY, f); s = np.cross(UP, f); [w.plate(c + UP * 52 + f * 52 + s * 36 * v, f, UP, (48, 11, 52), GOLD) for v in (-1, 1)]; box(w, c + UP * 112 + s * 30, (52, 18, 52), JADE, f)
    c = np.array([-430.0, y, -120.0]); w.part = "cake"; [w.ring(c + UP * (72 + 18 * j), UP, 34 - 10 * j, 17, 13, 9, RUBY if j % 2 else GOLD) for j in range(3)]; w.part = "kitchen table"; box(w, c + UP * 54, (230, 14, 120), JADE); [box(w, c + np.array([92 * a, 24, 42 * b]), (15, 44, 15), RUBY) for a in (-1, 1) for b in (-1, 1)]
    for k, (x, z, T, U) in enumerate(((-300, -160, RUBY, JADE), (-560, -150, GOLD, RUBY), (330, -200, JADE, GOLD), (-430, -260, JADE, RUBY))): p = np.array([float(x), y, float(z)]); person(w, p, np.array([-0.25 * x, 0.0, 420.0]), 116, T, U, "one of the family")
    w.part = "plate on the dresser"
    for i in range(9):
        for j in range(2): a = math.pi + 0.105 * (i - 4); w.plate(out(a) * 868 + UP * (y + 48 + 62 * j), -out(a), UP, (44, 11, 44), (JADE, GOLD, RUBY)[(i + j) % 3])


def parlour(w):
    y = 751.0; c = np.array([330.0, y, -130.0]); person(w, c + UP * 26, np.array([-0.5, 0, 1.0]), 104, RUBY, JADE, "Gran"); w.part = "rocking chair"; f = W.unit(np.array([-0.5, 0, 1.0])); s = np.cross(UP, f); w.plate(c + UP * 72 - f * 38, f, UP, (76, 12, 112), GOLD); [w.plate(c + UP * (9 + 5 * abs(j)) + s * 40 * v + f * 33 * j, UP, f, (12, 12, 33), GOLD) for v in (-1, 1) for j in (-1, 0, 1)]
    w.part = "ball of wool"; [w.ring(np.array([200.0, y + 26 + 16 * j, -70.0]), UP, 26 if j == 0 else 17, 15, 11, 7, JADE) for j in (-1, 0, 1)]; w.part = "sofa"; c = np.array([-370.0, y, -190.0]); f = W.unit(np.array([0.5, 0, 1.0])); s = np.cross(UP, f); w.plate(c + UP * 28, UP, s, (72, 42, 210), JADE); w.plate(c + UP * 62 - f * 42, f, UP, (210, 17, 84), JADE); [w.plate(c + UP * 42 + s * 118 * v, s, UP, (74, 20, 72), RUBY) for v in (-1, 1)]
    w.part = "book"; [w.plate(out(math.pi + 0.048 * (i - 9)) * 752 + UP * (y + 36 + 52 * j), out(math.pi + 0.048 * (i - 9)), UP, (27, 30, 36 + 5 * ((i + j) % 3)), (RUBY, GOLD, JADE)[(2 * i + j) % 3]) for i in range(19) for j in range(2)]


def attic(w):
    dice = np.random.default_rng(3); w.part = "apple"
    for i in range(54): a = 1.9 + 2.5 * dice.random(); r = 250 + 330 * dice.random(); w.ring(out(a) * r + UP * 930, UP, 14, 22, 10, 6, RUBY if i % 3 else JADE)
    w.part = "trunk in the attic"; box(w, np.array([-330.0, 948.0, 20.0]), (120, 62, 70), JADE, Z); box(w, np.array([-330.0, 984.0, 20.0]), (126, 10, 76), GOLD, Z); box(w, np.array([330.0, 948.0, 10.0]), (96, 62, 70), RUBY, Z)


def landing(w):
    y = -60.0
    for k, a in enumerate((1.22, 1.52, 1.82, 2.12, 2.42, 2.72, 3.02, 3.32, 3.62, 3.92, 4.22, 4.52, 4.82, 5.06)):
        o = out(a); s = np.cross(UP, o); c = o * 900 + UP * y; T = (JADE, RUBY, GOLD)[k % 3]
        if k in (1, 12):
            w.part = "bath"; [w.plate(c + UP * 46 + out(b) * np.array([1.0, 0, 1.0]) * 78, out(b), UP, (58, 14, 72), W.BLUE if i % 2 else JADE) for i, b in enumerate(np.arange(9) * math.tau / 9)]; w.part = "bubble in the bath"; [w.ring(c + out(2.4 * i) * 13 * math.sqrt(i) + UP * (92 + 12 * (i % 3)), UP, 14, 14, 8, 6, GOLD) for i in range(12)]; continue
        w.part = "bed"; w.plate(c + UP * 34, UP, o, (104, 24, 190), W.BLUE); w.plate(c + UP * 52 - o * 28, UP, o, (106, 12, 124), T); w.plate(c + UP * 56 + o * 66, UP, s, (42, 20, 74), W.BLUE); w.plate(c + UP * 60 + o * 104, o, UP, (110, 14, 116), RUBY if T != RUBY else GOLD); w.part = "somebody in bed"; w.plate(c + UP * 80 + o * 62, UP, o, (32, 28, 34), GOLD if T != GOLD else JADE)
    for k in range(9):
        a = 1.72 + 0.355 * k; w.part = "window of the house"; [w.plate(out(a) * 1106 + UP * (y + 190 + 44 * j) + np.cross(UP, out(a)) * 23 * v, out(a), UP, (40, 14, 38), GOLD) for j in (0, 1) for v in (-1, 1)]


def hall(w):
    y = -557.0; w.part = "ladder"
    for x, z, lo, hi in ((520, -300, y, -80), (-520, -300, y, -80), (640, -330, -60, 555), (-640, -330, -60, 555), (240, -330, 575, 735), (-230, -330, 751, 900)):
        o = W.unit(np.array([-x * 1.0, 0, 330.0])); s = np.cross(UP, o); p = np.array([float(x), 0.0, float(z)])
        for v in (-1, 1): w.rod([p + s * 26 * v + UP * (lo + 12), p + s * 26 * v + UP * (hi + 40)], 10, 10, 46, GOLD)
        for h in np.arange(lo + 34, hi + 20, 40): w.plate(p + UP * h, o, s, (9, 9, 38), JADE)
    w.part = "umbrella in the stand"; c = np.array([430.0, y, 210.0]); w.ring(c + UP * 36, UP, 36, 64, 12, 9, RUBY); [w.plate(c + UP * 92 + out(b) * 16, out(b), W.unit(UP + out(b) * 0.2), (13, 13, 84), (JADE, GOLD, RUBY)[i]) for i, b in enumerate((0.3, 2.4, 4.5))]
    w.part = "mat in the hall"; [box(w, np.array([64.0 * i, y, 330.0]), (58, 10, 82), RUBY if i % 2 else GOLD) for i in range(-1, 2)]; [person(w, np.array([float(x), y, float(z)]), Z, 124, T, U, "one of the family") for x, z, T, U in ((-430, 230, RUBY, GOLD), (-560, 130, JADE, RUBY), (560, 40, GOLD, JADE))]
    dice = np.random.default_rng(5); w.part = "turnip"
    for i in range(44): a = math.tau * dice.random(); r = 330 + 190 * dice.random(); p = out(a) * r - UP * 918; w.ring(p, UP, 19, 17, 13, 7, RUBY); w.ring(p + UP * 17, UP, 13, 13, 9, 6, W.BLUE); w.plate(p + UP * 34, Z, UP, (8, 8, 24), JADE)


def children(w):
    for k, (y, v) in enumerate(((694, 1), (610, -1), (532, 1))): t = (y - 470) / 505; person(w, np.array([60.0 * v, y - 20, 190 - 56 * t + 104 - 30 * t + 34]), Z + X * 0.3 * v, 74, (JADE, RUBY, JADE)[k], GOLD, "a child on the neck", True)


def rock(w):
    w.part = "wall of the cave"
    for m in range(22):
        v = 0.07 + 0.1365 * m; r = 1138 * math.sin(v); n = max(5, int(math.tau * r / 150))
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; g = (a + math.pi) % math.tau - math.pi; d = math.sin(v) * out(a) + UP * math.cos(v)
            if (abs(g) < 1.02 and abs(d[1]) < 0.93) or d @ Z > 0.5: continue
            w.plate(d * 1138, d, np.cross(UP, d), (148, 14 + 13 * ((5 * i + m) % 3), math.tau * r / n - 8), paper(d[1] * 1138, i))


def paper(y, i):
    """Every floor has been papered in a different stripe."""
    return W.BLUE if i % 2 else JADE if y < -566 else RUBY if y < -70 else JADE if y < 566 else RUBY if y < 742 else GOLD if y < 908 else W.BLUE


def more(w):
    """What there is along the walls and overhead."""
    for i in range(26):
        a = 1.25 + 0.151 * i; o = out(a); q = np.cross(UP, o); c = o * 850 - UP * 557; w.part = "boots in the hall"; [(w.ring(c + q * 17 * v + UP * 28, UP, 14, 38, 8, 6, (JADE, GOLD, RUBY)[i % 3]), w.plate(c + q * 17 * v - o * 20 + UP * 7, UP, o, (22, 13, 38), (JADE, GOLD, RUBY)[i % 3])) for v in (-1, 1)]
        if i % 2: c = o * 960 - UP * 330; w.part = "picture on the wall"; w.plate(c, o, UP, (104, 12, 128), GOLD); w.plate(c - o * 13, o, UP, (76, 9, 98), JADE if i % 4 == 1 else RUBY); w.plate(c - o * 24 - UP * 6, o, UP, (30, 9, 56), GOLD)
    for i in range(13):
        a = 2.05 + 0.182 * i; o = out(a); c = o * (560 + 90 * (i % 3)) + UP * 700; w.part = "pan"; w.rod([c + UP * 34, c - UP * 8], 7, 7, 40, W.BLUE); w.ring(c - UP * 27, UP, 27 + 5 * (i % 3), 27, 10, 9, (RUBY, JADE, GOLD)[i % 3])
    for i in range(11):
        a = 1.3 + 0.35 * i; o = out(a); c = o * 1010 + UP * 340; w.part = "lamp on the landing"; w.rod([c + UP * 190, c + UP * 40], 7, 7, 46, GOLD); w.ring(c + UP * 20, UP, 40, 32, 12, 10, RUBY if i % 2 else JADE); w.ring(c - UP * 8, UP, 54, 20, 12, 12, RUBY if i % 2 else JADE); w.plate(c - UP * 14, UP, X, (30, 34, 30), GOLD)


def build(w):
    middle(w)
    neck(w)
    children(w)
    scarf(w)
    kitchen(w)
    parlour(w)
    attic(w)
    landing(w)
    hall(w)
    more(w)
    floors(w)
    rock(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of Desmond", "nostril of Desmond", "horn of Desmond", "ear of Desmond", "head of Desmond", "clock on Desmond", "cup on the shelf", "shelf on Desmond", "coat on a hook", "hat of Gran", "head of Gran", "arm of Gran", "coat of Gran", "leg of Gran", "hat of one of the family", "head of one of the family", "arm of one of the family", "coat of one of the family", "leg of one of the family", "hat of a child on the neck", "head of a child on the neck", "arm of a child on the neck", "coat of a child on the neck", "leg of a child on the neck", "scarf", "neck of Desmond", "boot of Desmond", "leg of Desmond", "cake", "stove", "kitchen table", "plate on the dresser", "rocking chair", "ball of wool", "sofa", "book", "apple", "trunk in the attic", "bath", "bubble in the bath", "bed", "somebody in bed", "window of the house", "ladder", "umbrella in the stand", "mat in the hall", "boots in the hall", "picture on the wall", "pan", "lamp on the landing", "turnip", "middle of Desmond", "floor of the attic", "floor of the parlour", "floor of the kitchen", "floor of the landing", "floor of the hall", "floor of the cellar", "wall of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Stairwell", "membrane": "Pawprints", "cytoplasm": ("Teacup", "clumps"), "sky": "Hearth"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Gallus", "element": "Charge", "count": 3},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
