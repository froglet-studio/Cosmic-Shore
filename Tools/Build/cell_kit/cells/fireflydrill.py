"""A cave full of fireflies, on the first Monday of the month, at ten."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "fireflydrill"
SEED = 6486
NAME = "This Is Only a Drill"
DESCRIPTION = "The core is the bell. It is a fire drill. You leave everything, and you do not run, and you get in your row, and if there is any fire then you put it out. It is all on the wall. And Mr Pratt goes along with a list. He is very careful, he is a beetle, he has brought his own bucket. There are three hundred of them and they are fireflies. So he does the first row, and he has a look, and he writes something down. And he says, is that yours. And they say, yes. And he says, could you put it out, please. And they do. He does the next row. They were all very good about it. And he got to the end, and he said, there, that is what I like to see. And nobody could. It was as black as your hat. You could hear him turning round. They had all been told to go out by the nearest door, and there is one, it is somewhere. And nobody liked to be the first. They have been stood there for a quarter of an hour. And there is a very small one, in the middle, and he says that he is sorry. He has been holding it in, and he does not think that he can."
ORIGIN = {
    "maker": "a very large bell",
    "today": "a cave where three hundred fireflies are having a fire drill",
    "needs": "a very large bell with a hammer, three hundred fireflies in straight rows in the air with helmets on and their lamps out, one very small firefly with his lamp lit, a beetle with a list and a bucket, buckets on hooks, arrows on the wall, a door with a sign over it, rings of sound, a hose on a wheel, stones that hang",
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


def out(a):
    return np.array([math.sin(a), 0.0, math.cos(a)])


def bell(w):
    w.part = "crown of the bell"; [w.ring(UP * (490 + 34 * j), UP, 96 - 18 * j, 32, 24, 13, JADE if j % 2 else GOLD) for j in range(3)]; w.rod([UP * 590, UP * 1090], 36, 36, 60, W.BLUE); w.part = "lip of the bell"
    for m, (r, y) in enumerate(((548, -196), (586, -236))): n = int(math.tau * r / 62); [w.plate(out(math.tau * i / n) * r + UP * y, W.unit(out(math.tau * i / n) + UP * 0.5), np.cross(UP, out(math.tau * i / n)), (46, 24, 58), GOLD if m else JADE) for i in range(n)]
    w.part = "clapper of the bell"; [w.ring(UP * (-506 - 34 * j), UP, (40, 62, 70, 48)[j], 32, 20, 11, RUBY) for j in range(4)]
    w.part = "hammer of the bell"; c = np.array([640.0, 210.0, 330.0]); d = W.unit(-c); w.ring(c, d, 62, 88, 22, 13, RUBY); w.ring(c - d * 54, d, 48, 20, 18, 11, GOLD); w.rod([c + UP * 60, c + UP * 330 + X * 90 - Z * 40], 24, 24, 50, JADE); w.part = "sound of the bell"
    for k, (rad, n) in enumerate(((0.28, 9), (0.42, 14), (0.56, 19))): [on(w, 0.36 + rad * math.cos(b), 0.2 + rad * math.sin(b), b + math.pi / 2, (17, 20, 40), RUBY, 510) for b in np.linspace(math.pi * 0.62, math.pi * 1.45, n)]
    w.part = "band of the bell"; shell(w, lambda d: JADE if 0.5 < d[1] < 0.6 or -0.22 < d[1] < -0.12 else None, 35, 492.0, 46); w.part = "bell"; shell(w, lambda d: None if 0.5 < d[1] < 0.6 or -0.22 < d[1] < -0.12 else W.BLUE if d[1] < -0.42 else GOLD, 35, 484.0, 46)


def firefly(w, p, f, k, T, U, name="firefly", lit=False):
    f = W.unit(f); s = np.cross(UP, f); r = k; w.part = "helmet of the " + name; w.ring(p + UP * 48 * r, UP, 15 * r, 14 * r, 9 * r, 7, U); w.plate(p + UP * 40 * r, UP, s, (42 * r, 5, 42 * r), U); w.part = name
    w.plate(p + UP * 24 * r, f, UP, (28 * r, 24 * r, 26 * r), T); w.plate(p - UP * 4 * r, f, UP, (24 * r, 24 * r, 26 * r), T); w.part = "wing of the " + name; [w.plate(p + UP * 18 * r - f * 15 * r + s * 34 * r * v, W.unit(f + s * 0.3 * v), W.unit(s * v + UP * 0.5), (22 * r, 5, 50 * r), W.BLUE if not lit else JADE) for v in (-1, 1)]
    w.part = "lamp of the " + name; w.plate(p - UP * 32 * r, f, UP, (27 * r, 27 * r, 25 * r), GOLD if lit else W.BLUE)
    if lit: [w.plate(p - UP * 32 * r + (s * math.cos(b) + UP * math.sin(b)) * (46 + 34 * j) * r, f, s * math.cos(b) + UP * math.sin(b), (9 * r, 9 * r, 24 * r), GOLD) for b in np.arange(12) * math.tau / 12 for j in range(2) if abs(math.cos(b - math.pi / 2)) < 0.98]


SMALL = np.array([-250.0, 330.0, 640.0])


def rows(w):
    """Straight lines, a hundred and thirty apart, the way that it says on the wall."""
    firefly(w, SMALL, Z, 1.15, JADE, RUBY, "small firefly", True); k = 0
    for i in range(-7, 8):
        for j in range(-3, 7):
            for m in range(-6, 7):
                p = np.array([132.0 * i, 150.0 * j + 10, 146.0 * m]); d = np.linalg.norm(p)
                if not 640 < d < 985 or p[1] < -470 or (abs(p[0]) < 420 and p[2] > 0 and abs(p[1]) < 480) or math.hypot(p[0], p[2]) < 170 or np.linalg.norm(p - SMALL) < 190 or np.linalg.norm(p - np.array([640.0, 330.0, 330.0])) < 210 or (i + j) % 2 and m % 2: continue
                firefly(w, p, Z, 0.92, (JADE, RUBY, GOLD)[(j + 9) % 3], (GOLD, JADE, RUBY)[(j + 9) % 3]); k += 1


def pratt(w):
    c = np.array([380.0, GROUND + 8, 760.0]); f = W.unit(np.array([-0.2, 0.0, 1.0])); s = np.cross(UP, f); w.part = "eye of Mr Pratt"; [w.plate(c + UP * 222 + f * 50 + s * 24 * v, f, UP, (20, 12, 26), GOLD) for v in (-1, 1)]; w.part = "helmet of Mr Pratt"; w.ring(c + UP * 262, UP, 48, 34, 20, 11, GOLD); w.ring(c + UP * 244, UP, 74, 10, 28, 14, GOLD); w.plate(c + UP * 286, UP, f, (30, 16, 90), GOLD)
    w.part = "Mr Pratt"; [w.ring(c + UP * (52 + 33 * j), UP, (52, 68, 74, 66, 50, 44)[j], 31, 20, 12, RUBY if j < 4 else JADE) for j in range(6)]; [w.plate(c + UP * 18 + s * 30 * v, f, UP, (26, 26, 40), JADE) for v in (-1, 1)]; w.part = "arm of Mr Pratt"; [w.rod([c + s * 70 * v + UP * 150, c + s * 112 * v + UP * 108 + f * 40, c + s * (78 if v < 0 else 128) * v + UP * (142 if v < 0 else 70) + f * 84], 17, 17, 40, JADE) for v in (-1, 1)]
    w.part = "list of Mr Pratt"; w.plate(c - s * 60 + UP * 160 + f * 104, W.unit(f + UP * 0.4), UP, (76, 9, 98), W.BLUE); [w.plate(c - s * 60 + UP * (190 - 18 * j) + f * (98 + 7 * j), W.unit(f + UP * 0.4), s, (6, 8, 50), RUBY) for j in range(4)]; w.part = "bucket of Mr Pratt"; b = c + s * 130 + f * 84; [w.ring(b + UP * (30 + 27 * j) - UP * 24, UP, 27 + 5 * j, 25, 9, 10, RUBY) for j in range(2)]; w.plate(b + UP * 34, UP, f, (44, 8, 44), GOLD)


def notices(w):
    for i in range(27):
        a = 0.95 + 0.158 * i; o = -out(a); q = np.cross(UP, o); c = out(a) * 1050 - UP * 420; w.part = "bucket on a hook"; w.plate(c + UP * 74, o, q, (15, 14, 70), W.BLUE); [w.ring(c + UP * (24 - 24 * j) + o * 14, UP, 29 - 5 * j, 22, 9, 9, RUBY) for j in range(2)]; [w.plate(c + UP * 54 + o * 14 + q * 13 * v, o, W.unit(UP - q * v * 0.8), (6, 6, 36), GOLD) for v in (-1, 1)]
    for i in range(13):
        a = 1.05 + 0.33 * i
        if abs(a - math.pi) < 0.25: continue
        o = -out(a); q = np.cross(UP, o) * (1 if a < math.pi else -1); c = out(a) * 1068 - UP * 250; w.part = "arrow on the wall"; [w.plate(c + q * 36 * j, o, q, (24, 13, 33), JADE) for j in (-1, 0, 1)]; [w.plate(c + q * 66 + UP * 17 * v, o, W.unit(q - UP * v), (22, 13, 56), JADE) for v in (-1, 1)]
    c = np.array([0.0, GROUND + 8, -900.0]); w.part = "door"; [w.plate(c + UP * (45 + 74 * j) + X * 37 * v, Z, UP, (71, 22, 71), RUBY) for j in range(3) for v in (-1, 1)]; w.plate(c + UP * 112 + X * 50 + Z * 18, Z, UP, (12, 14, 24), GOLD); [w.plate(c + UP * (45 + 74 * j) + X * 88 * v, Z, UP, (26, 34, 72), GOLD) for j in range(3) for v in (-1, 1)]; w.plate(c + UP * 240, Z, X, (26, 34, 202), GOLD); w.part = "sign over the door"
    [w.plate(c + np.array([-13.0 * (i - 2) - 78 * (k - 1), 352 - 13.0 * j, 24.0]), Z, UP, (12, 11, 12), JADE) for k, ch in enumerate("OUT"[::-1]) for j in range(7) for i in range(5) if GLYPH[ch][5 * j + 4 - i] == "1"]
    for v, z in ((-1, 420.0), (1, -300.0)): c = np.array([v * 800.0, GROUND + 130, z]); n = W.unit(np.array([-v * 1.0, 0, 0.5])); s = np.cross(UP, n); w.part = "hose on a wheel"; [w.ring(c + n * 18 * j, n, r, 17, 13, 16, T) for j, (r, T) in enumerate(((92, RUBY), (74, GOLD), (92, RUBY)))]; w.plate(c, n, UP, (40, 74, 40), JADE); w.rod([c - UP * 74, c - UP * 122 + n * 60, c - UP * 118 + n * 170 + s * 40, c - UP * 120 + n * 230 - s * 30], 13, 13, 34, GOLD)


def rock(w):
    for m in range(18):
        v = 0.07 + 0.1305 * m; r = 1138 * math.sin(v); n = max(5, int(math.tau * r / 150)); w.part = "wall of the cave"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v)
            if abs((a + math.pi) % math.tau - math.pi) < 0.85 and d[1] < 0.75: continue
            h = 15 + 20 * ((5 * i + 3 * m) % 4); w.plate(d * (1142 - h / 2), d, np.cross(UP, d), (142, h, math.tau * r / n - 8), RUBY if m % 6 == 4 else JADE if (2 * i + 3 * m) % 13 == 6 else W.BLUE)
    w.part = "stone that hangs"
    for i, v in enumerate(np.linspace(0.16, 0.8, 24)):
        d = math.sin(v) * out(2.4 * i) + UP * math.cos(v); h = 50 + 24 * (i % 4); [w.ring(d * 1100 - UP * h * (j + 0.5) / 3, UP, 40 * (1 - j / 3.4), h / 3 - 3, 13, 7, RUBY if j == 2 else W.BLUE) for j in range(3)]


def build(w):
    bell(w)
    pratt(w)
    rows(w)
    notices(w)
    rock(w)
    w.part = "floor of the cave"; ground(w, lambda m, q: GOLD if (m + q) % 7 == 0 else JADE if (m + q) % 7 == 4 else W.BLUE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "lamp of the small firefly", "helmet of the small firefly", "small firefly", "wing of the small firefly", "sound of the bell", "band of the bell", "crown of the bell", "lip of the bell", "clapper of the bell", "hammer of the bell", "bell", "eye of Mr Pratt", "helmet of Mr Pratt", "list of Mr Pratt", "bucket of Mr Pratt", "arm of Mr Pratt", "Mr Pratt", "helmet of the firefly", "firefly", "lamp of the firefly", "wing of the firefly", "sign over the door", "door", "arrow on the wall", "bucket on a hook", "hose on a wheel", "stone that hangs", "wall of the cave", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Butterflies", "cytoplasm": ("Spark", "layers"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Dragonfly", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Cicada", "element": "Space", "count": 4},
]
HIVES = []
