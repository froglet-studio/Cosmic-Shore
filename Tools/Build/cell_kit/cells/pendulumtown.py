"""A cavern with a pendulum in it as big as a town, and there is a town on it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, seen, line

KEY = "pendulumtown"
SEED = 6483
NAME = "Only for a Moment at Each End"
DESCRIPTION = "The core is the town. It is on the end of a pendulum. It goes over to the left, and it stops, and it goes over to the right, and it stops, and that is when you do your shopping. The baker is on the left. The fish is on the right. You get about one second. You have the money ready, and you lean. It is very hard to get a whole loaf. And everybody on the left has got one word for you, and that is all that there is time for, so they do think about it. Now there is Colin. He has got the shop with the lamps, on the right, and there is somebody called Margaret on the town, at the rail, in a green hat, and he had seen her go by. So on Monday he said, will. And off she went. And he had to wait for her to go all the way over and come back, and he said, you. He has got as far as marry. It could still be anything. It could be marry my brother. But she has been over to the left, and her mother lives on the left, and she had time to say one word to her mother. And she has got the cake."
ORIGIN = {
    "maker": "a town on the end of a pendulum",
    "today": "a cavern where a town swings from one side to the other",
    "needs": "a town on the end of a pendulum with a street of houses round it and a rail, a very long rod with a ladder on it, the beam that it hangs from, a cliff on the left with a baker and people who lean out with loaves, a cliff on the right with a fish shop and a lamp shop and a man who leans out, marks in the air where the town has been, a groove for the town to go along, stones that hang and stones that stand",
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


def bob(w):
    w.part = "window of the town"
    for y in (0.06, -0.12): [(on(w, x, y, 0, (44, 20, 52), GOLD, 512), on(w, x, y + 0.075, 0, (16, 26, 60), JADE, 514)) for x in np.linspace(-0.72, 0.72, 7)]
    w.part = "door of the town"; [on(w, 0.045 * i, -0.33 - 0.075 * j, 0, (36, 22, 21), RUBY, 512) for i in (-1.5, -0.5, 0.5, 1.5) for j in range(3)]; on(w, 0.05, -0.4, 0, (13, 16, 13), GOLD, 530)
    w.part = "town"; shell(w, lambda d: GOLD if abs(d[1] - 0.24) < 0.045 or abs(d[1] + 0.24) < 0.04 else RUBY if d[1] < -0.62 else JADE if d[1] > 0.3 else W.BLUE, 35, 484.0, 46)
    w.part = "weight under the town"; [w.ring(UP * (-506 - 32 * j), UP, 128 - 34 * j, 30, 22, 15 - 3 * j, GOLD if j % 2 == 0 else RUBY) for j in range(4)]


def street(w):
    y = 196.0; w.part = "street of the town"
    for m, r in enumerate((500, 566)):
        n = int(math.tau * r / 68); [w.plate(out(math.tau * i / n) * r + UP * (y - 9), UP, np.cross(UP, out(math.tau * i / n)), (62, 18, math.tau * r / n - 4), RUBY if (i + m) % 3 == 0 else W.BLUE) for i in range(n)]
    for i in range(26):
        a = math.tau * (i + 0.5) / 26; o = out(a); q = np.cross(UP, o); h = 88 + 34 * ((5 * i) % 4); T = (GOLD, RUBY, JADE, GOLD)[i % 4]; U = (JADE, GOLD, RUBY, RUBY)[i % 4]; c = o * 492 + UP * y
        w.part = "window of a house"; [w.plate(c + o * 40 + UP * (30 + 36 * j) + q * 19 * v, o, UP, (17, 10, 22), W.BLUE) for j in range(int(h / 40)) for v in (-1, 1)]; w.part = "house of the town"; w.plate(c + UP * h / 2, UP, q, (66, h, 84), T); w.part = "roof of the town"; [w.plate(c + UP * (h + 17) + q * 25 * v, W.unit(UP + q * v * 0.8), W.unit(q * v - UP * 0.8), (74, 10, 66), U) for v in (-1, 1)]
    w.part = "rail of the town"
    for i in range(44): a = math.tau * i / 44; w.plate(out(a) * 602 + UP * (y + 23), out(a), UP, (9, 9, 48), JADE); w.plate(out(a + 0.071) * 602 + UP * (y + 50), out(a), np.cross(UP, out(a)), (11, 11, 82), JADE)
    for i in range(18): a = math.tau * (i + 0.3) / 18; person(w, out(a) * 570 + UP * (y + 1), out(a), 82, (JADE, GOLD, RUBY)[i % 3], (GOLD, JADE, W.BLUE)[i % 3], "somebody at the rail", i % 4 == 0)


def rod_(w):
    w.part = "rod of the pendulum"; [w.ring(UP * (486 + 38 * j), UP, 62, 36, 19, 12, GOLD if j % 5 == 0 else JADE) for j in range(12)]; w.part = "ladder up the rod"; [w.rod([np.array([22.0 * v, 480.0, 80.0]), np.array([22.0 * v, 940.0, 80.0])], 9, 9, 46, RUBY) for v in (-1, 1)]; [w.plate(np.array([0.0, 500 + 30.0 * j, 80.0]), Z, X, (8, 8, 36), RUBY) for j in range(15)]
    w.part = "beam that it hangs from"; [w.ring(np.array([48.0 * j, 992.0, 0.0]), X, 66 if abs(j) != 3 else 88, 45, 20, 12, RUBY if abs(j) == 3 else GOLD) for j in range(-7, 8)]; [w.plate(np.array([370.0 * v, 992.0 - 6, 0.0]), X, UP, (190, 34, 160), W.BLUE) for v in (-1, 1)]


def swing(w):
    """Where it has just been, and where it is going to be. The middle of it is the beam."""
    w.part = "mark in the air"; c = UP * 992.0
    for k, b in enumerate((-0.62, -0.34, 0.34, 0.62)):
        o = np.array([math.sin(b), -math.cos(b), 0.0]); q = c + o * 992 - Z * (540 - 130 * abs(k - 1.5)); T = JADE if k in (1, 2) else GOLD
        for i in range(44):
            e = math.tau * i / 44; d = np.array([math.cos(e), math.sin(e), 0.0]); p = q + d * 470
            if i % 4 != 3 and 560 < np.linalg.norm(p) < 1085: w.plate(p, Z, np.array([-math.sin(e), math.cos(e), 0]), (22, 12, 58), T)
        for h in np.arange(60, 480, 58): p = c + o * h - Z * (540 - 130 * abs(k - 1.5)); np.linalg.norm(p) < 1085 and w.plate(p, Z, o, (20, 12, 42), T)
    w.part = "groove in the floor"
    for i in range(-11, 12):
        b = i * 0.05; R = 1660; o = np.array([math.sin(b), -math.cos(b), 0.0]); t = np.array([math.cos(b), math.sin(b), 0]); [w.plate(c + o * (R + (0 if abs(e) < 1.5 else -34)) + Z * 78 * e, W.unit(-o - Z * 0.5 * (e if abs(e) > 1.5 else 0)), t, (74, 15, 79), GOLD if abs(e) > 1.5 else RUBY if i % 3 == 0 else W.BLUE) for e in (-2, -1, 0, 1, 2)]


def cliff(w, v):
    y = -66.0; w.part = "cliff"; dice = np.random.default_rng(5 + v)
    for i in range(11):
        z = -480 + 92.0 * i; edge = 676 + 36 * math.sin(1.7 * i)
        for j in range(5):
            x = edge + 88 * j
            if math.hypot(x, z) < 1085: w.plate(np.array([v * x, y - 9, z]), UP, Z, (83, 18, 87), (GOLD if v > 0 else RUBY) if j == 0 else JADE if (i + 2 * j) % 5 == 0 else W.BLUE)
        for m in range(5):
            h = y - 66 - 96 * m; x = edge + 26 + 44 * m + 24 * dice.random()
            if math.sqrt(x * x + z * z + h * h) < 1080: w.plate(np.array([v * x, h, z]), W.unit(np.array([-v * 1.0, -0.35, 0.3 * dice.random()])), UP, (86, 50, 90), RUBY if (i + m) % 6 == 0 else W.BLUE)


def shop(w, v, z, T, U, name):
    c = np.array([v * 908.0, -56.0, z]); f = W.unit(np.array([-v * 1.0, 0, 0.18])); q = np.cross(UP, f); w.part = "awning of " + name; [w.plate(c + f * 112 + UP * 150 + q * 34 * i, W.unit(UP + f * 0.7), W.unit(f - UP * 0.7), (31, 10, 96), T if i % 2 else W.BLUE) for i in range(-3, 4)]
    w.part = "counter of " + name; [w.plate(c + f * 98 + UP * 30 + q * 62 * i, f, UP, (58, 20, 58), U) for i in (-1, 0, 1)]; w.part = "wall of " + name; [w.plate(c + UP * (38 + 74 * j) + q * 80 * i + f * 28, f, UP, (76, 18, 71), T) for i in (-1, 0, 1) for j in range(4)]; w.part = "roof of " + name; [w.plate(c + UP * 344 + q * 62 * e + f * 14, W.unit(UP + q * 0.7 * e), W.unit(q * e - UP * 0.7), (110, 13, 150), U) for e in (-1, 1)]
    return c, f, q


def left(w):
    cliff(w, 1); c, f, q = shop(w, 1, -90.0, GOLD, RUBY, "the baker"); w.part = "loaf on the counter"; [w.plate(c + f * 98 + UP * (72 + 20 * (i % 2)) + q * (24 * i - 72), UP, f, (20, 18, 50), GOLD) for i in range(7)]
    for i in range(9): z = -400 + 96.0 * i; p = np.array([720 + 34 * math.sin(1.7 * i), -56.0, z]); person(w, p, np.array([-1.0, 0, 0.1]), 124 - 8 * (i % 3), (RUBY, JADE, GOLD)[i % 3], (JADE, GOLD, RUBY)[i % 3], "somebody on the left", i % 2 == 0); w.part = "loaf held out"; i % 2 == 0 and w.plate(p + np.array([-58.0, 104.0, 24.0]), UP, W.unit(X + Z * 0.3), (22, 20, 76), GOLD)
    c = np.array([840.0, -56.0, 330.0]); w.part = "wedding cake"; [w.ring(c + UP * (24 + 44 * j), UP, 60 - 17 * j, 41, 17, 13 - 2 * j, W.BLUE if j % 2 == 0 else RUBY) for j in range(3)]; w.plate(c + UP * 142, Z, UP, (24, 12, 28), GOLD); person(w, c + np.array([-104.0, 0, -8.0]), np.array([-1.0, 0, 0.3]), 120, RUBY, GOLD, "her mother", True)


def right(w):
    cliff(w, -1); c, f, q = shop(w, -1, -270.0, JADE, GOLD, "the fish shop"); w.part = "fish on the counter"; [(w.plate(c + f * 98 + UP * 68 + q * (30 * i - 60), UP, f, (20, 13, 46), JADE), w.plate(c + f * 66 + UP * 68 + q * (30 * i - 60), UP, q, (12, 9, 24), RUBY)) for i in range(5)]
    c, f, q = shop(w, -1, 130.0, RUBY, JADE, "the lamp shop"); w.part = "lamp in the shop"
    for i in range(10): p = c + f * (92 if i < 5 else 134) + q * (44 * (i % 5) - 88) + UP * (92 if i < 5 else 216); w.ring(p, UP, 14, 22, 9, 7, GOLD); w.ring(p + UP * 19, UP, 9, 13, 7, 6, JADE)
    for i in range(7): z = -420 + 92.0 * i; p = np.array([-720 - 34 * math.sin(1.7 * i), -56.0, z]); person(w, p, np.array([1.0, 0, 0.1]), 122 - 8 * (i % 3), (JADE, RUBY, GOLD)[i % 3], (GOLD, JADE, RUBY)[i % 3], "somebody on the right", i % 3 == 0)
    p = np.array([-700.0, -56.0, 326.0]); person(w, p, np.array([1.0, 0, 0.35]), 150, GOLD, RUBY, "Colin", True); w.part = "flower for Margaret"; [w.plate(p + np.array([52.0, 150 - 15.0 * j, 26.0]), Z, UP, (6, 6, 14), JADE) for j in range(3)]; [w.plate(p + np.array([52 + 12 * math.cos(b), 172 + 12 * math.sin(b), 26.0]), Z, UP, (13, 9, 13), RUBY) for b in np.arange(5) * math.tau / 5]


def rock(w):
    for m in range(18):
        v = 0.07 + 0.1305 * m; r = 1138 * math.sin(v); n = max(5, int(math.tau * r / 150)); w.part = "wall of the cavern"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v)
            if abs((a + math.pi) % math.tau - math.pi) < 0.85 and d[1] < 0.72: continue
            h = 15 + 24 * ((5 * i + 3 * m) % 4); w.plate(d * (1142 - h / 2), d, np.cross(UP, d), (142, h, math.tau * r / n - 8), RUBY if m % 5 == 2 else JADE if (2 * i + 3 * m) % 13 == 0 else W.BLUE)
    w.part = "floor of the cavern"; ground(w, lambda m, q: GOLD if (m + 2 * q) % 9 == 0 else JADE if m % 3 == 1 else W.BLUE, y=-838.0)
    w.part = "stone that stands"
    for i in range(30): a = 0.21 * i; r = 480 + 60 * (i % 4); h = 90 + 56 * ((3 * i) % 4); [w.ring(out(a) * r + UP * (-830 + h * (j + 0.5) / 4), UP, 40 * (1 - j / 4.6), h / 4 - 3, 14, 8, RUBY if j == 3 else W.BLUE) for j in range(4)]
    w.part = "stone that hangs"
    for i, v in enumerate(np.linspace(0.36, 1.05, 36)):
        d = math.sin(v) * out(2.4 * i) + UP * math.cos(v); h = 90 + 46 * (i % 4)
        if abs(d[0]) > 0.12: [w.ring(d * 1096 - UP * h * (j + 0.5) / 4, UP, 44 * (1 - j / 4.4), h / 4 - 3, 14, 7, GOLD if j == 3 else W.BLUE) for j in range(4)]


def build(w):
    bob(w)
    street(w)
    rod_(w)
    left(w)
    right(w)
    swing(w)
    rock(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "window of the town", "door of the town", "weight under the town", "window of a house", "roof of the town", "house of the town", "hat of Colin", "head of Colin", "arm of Colin", "coat of Colin", "leg of Colin", "hat of her mother", "head of her mother", "arm of her mother", "coat of her mother", "leg of her mother", "hat of somebody at the rail", "head of somebody at the rail", "arm of somebody at the rail", "coat of somebody at the rail", "leg of somebody at the rail", "hat of somebody on the left", "head of somebody on the left", "arm of somebody on the left", "coat of somebody on the left", "leg of somebody on the left", "hat of somebody on the right", "head of somebody on the right", "arm of somebody on the right", "coat of somebody on the right", "leg of somebody on the right", "flower for Margaret", "wedding cake", "rail of the town", "street of the town", "town", "ladder up the rod", "rod of the pendulum", "beam that it hangs from", "loaf held out", "loaf on the counter", "fish on the counter", "lamp in the shop", "awning of the baker", "counter of the baker", "roof of the baker", "wall of the baker", "awning of the fish shop", "counter of the fish shop", "roof of the fish shop", "wall of the fish shop", "awning of the lamp shop", "counter of the lamp shop", "roof of the lamp shop", "wall of the lamp shop", "cliff", "groove in the floor", "mark in the air", "stone that hangs", "stone that stands", "wall of the cavern", "floor of the cavern")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Clocks", "membrane": "Pendulums", "cytoplasm": ("Ladybird", "rings"), "sky": "Leadlight"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Gallus", "element": "Mass", "count": 3},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
