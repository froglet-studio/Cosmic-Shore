"""A wall of clear ice down the middle of a cave, and it needs doing."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "windowice"
SEED = 6504
NAME = "There Is One of Him on the Other Side"
DESCRIPTION = "The core is the lump in the middle that will not come clean. There is a cave, and there is a wall of ice right down it, as clear as anything, and Stan does the windows. It is a big wall, so there are nine of them on it, with nine ladders. And there are nine on the other side. Stan goes left, and there is a man over there with a bucket who goes left. Stan lifts his hat, and so does he. They start at eight and they knock off at five, and in all that time they have not missed a dab. He is very good company. He does not say a lot. Stan did see him yawn once, a bit early, and he let it go. And today they have stopped for their dinner. They have both sat down, on their two buckets. And Stan has not got anything, he left it on the bus. And the other one has got a sandwich."
ORIGIN = {
    "maker": "a round lump in a wall of ice with a swirl wiped on it",
    "today": "a cave that is the same on both sides of a wall of ice",
    "needs": "a large round lump in a wall of clear ice with a swirl wiped on it from both sides, nine window cleaners on ladders on each side of the wall and a man at the bottom who holds each ladder, soap on the ice, two men who sit on buckets in front, one of them with a sandwich, a cat on each side, a hut with a chimney on each side, washing on a line, steps up to it, stones that hang from the roof, the same on both sides",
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


LOW = -600.0


def lump(w):
    w.part = "swirl on the lump"
    for e in (-1, 1):
        for v in (-1, 1):
            for i in range(30): t = i / 29; g = 0.3 + 9.0 * t; r = 0.05 + 0.27 * t; on_(w, v * (0.40 + r * math.cos(g)), 0.05 + r * math.sin(g), e, v * (g + math.pi / 2) if v > 0 else -(g + math.pi / 2), (24, 14, 15 + 34 * t), GOLD)
    w.part = "drop on the lump"; [on_(w, v * x, y, e, math.pi / 2, (13, 12, 26 + 18 * (j % 2)), JADE) for e in (-1, 1) for v in (-1, 1) for j, (x, y) in enumerate(((0.16, -0.42), (0.28, -0.52), (0.42, -0.40), (0.55, -0.50), (0.68, -0.36), (0.34, -0.66), (0.5, -0.64)))]
    w.part = "lump in the ice"; shell(w, lambda d: None if abs(d[0]) < 0.012 else RUBY if d[1] < -0.72 else JADE if (int(abs(d[0]) * 11) + int(d[1] * 9 + 20)) % 4 == 0 else W.BLUE, 33, 484.0, 46)


def on_(w, x, y, e, a, size, t, n=508):
    d = np.array([x, y, e * math.sqrt(max(0.02, 1 - x * x - y * y))]); v = np.array([math.cos(a), math.sin(a), 0.0]); w.plate(W.unit(d) * n, d, W.unit(v - d * (v @ d)), size, t)


def ice(w):
    """The wall, on the plane between the two sides."""
    w.part = "wall of ice"
    for i in range(-11, 11):
        for j in range(-6, 12):
            y = 48 + 98.0 * j; z = 49 + 98.0 * i; r = math.hypot(y, z)
            if 556 < r < 1098 and y > LOW and (z < 0 or y > 380): w.plate(np.array([0.0, y, z]), X, Z, (92, 15, 92), W.BLUE if (i * 3 + j * 5) % 7 else JADE)


def soap(w, m):
    w.part = "soap on the ice"
    for k in range(26):
        g = 2.39996 * k; r = 620 + 17.0 * k; y, z = r * math.cos(g), r * math.sin(g)
        if y < LOW + 60 or r > 1040 or z > -40 and y < 440: continue
        for i in range(7): b = 0.8 * i + k; q = 17 + 7.0 * i; w.plate(np.array([m * 17.0, y + q * math.cos(b), z + q * math.sin(b)]), X, np.array([0, -math.sin(b), math.cos(b)]), (13, 9, 14 + 3 * i), RUBY if k % 3 else GOLD)


LADDERS = ((340, 690), (160, 850), (-30, 720), (-210, 880), (-390, 700), (-560, 520), (-700, 300), (-830, 40), (-620, -190))


def cleaner(w, m, k, z, y):
    """A ladder at z that goes up to y, and the man on it, and the man who holds it."""
    M = np.array([m, 1.0, 1.0]); T, U = ((JADE, RUBY), (GOLD, JADE), (RUBY, GOLD))[k % 3]; run = 0.30 * (y + 60 - LOW); a, b = np.array([60.0 + run, LOW + 12, z]) * M, np.array([44.0, y + 60, z]) * M; u = W.unit(b - a); w.part = "ladder"
    near = abs(z) < 520
    if near: foot = math.sqrt(518.0 ** 2 - min(z * z, 200000.0) - 100.0 ** 2); a = np.array([m * (60 + 0.55 * (y + 60 - foot)), foot, z]); u = W.unit(b - a)
    for v in (-1, 1): w.rod([a + Z * 27 * v, b + Z * 27 * v], 9, 10, 74, GOLD)
    n = int(np.linalg.norm(b - a) / 34); [w.plate(a + (b - a) * (i + 0.5) / n, u, Z, (8, 9, 46), GOLD) for i in range(n)]
    t = 0.80; p = a + (b - a) * t + X * m * 50 - UP * 44; person(w, p, -X * m, 146, T, U, "a window cleaner", True); w.part = "cloth"; w.plate(np.array([m * 26.0, p[1] + 176, z + 34]), X, W.unit(UP + Z * 0.5), (34, 14, 54), JADE if T != JADE else GOLD)
    w.part = "bucket on a hook"; c = a + (b - a) * 0.62 + X * m * 44 + Z * 52; w.ring(c, UP, 17, 30, 8, 8, RUBY if T != RUBY else JADE)
    if not near: person(w, a + X * m * 44, -X * m, 132, U, T, "somebody who holds a ladder")


def dinner(w, m):
    c = np.array([m * 330.0, LOW + 8, 640.0]); f = W.unit(Z * 0.9 - X * m * 0.35); h = 300.0; s = np.cross(UP, f); P = lambda x, y, d=0.0: c + (s * x + UP * y + f * d) * h
    w.part = "bucket to sit on"; [w.ring(c + UP * (18 + 32 * j), UP, 58 + 6 * j, 30, 12, 15, JADE) for j in range(3)]
    w.part = "leg of Stan"; [w.plate(P(0.13 * v, 0.45, 0.18), UP, f, (41, 41, 105), RUBY) for v in (-1, 1)]; [w.plate(P(0.13 * v, 0.2, 0.36), f, UP, (38, 38, 115), RUBY) for v in (-1, 1)]; [w.plate(P(0.13 * v, 0.03, 0.42), UP, f, (38, 20, 65), JADE) for v in (-1, 1)]
    w.part = "coat of Stan"; w.plate(P(0, 0.7), f, UP, (118, 74, 139), GOLD); w.part = "arm of Stan"; [w.rod([P(0.25 * v, 0.87), P(0.32 * v, 0.62, 0.12), P(0.09 * v, 0.63, 0.42)], 32, 32, 54, GOLD) for v in (-1, 1)]
    w.part = "head of Stan"; w.plate(P(0, 1.08), f, UP, (82, 72, 86), RUBY); [w.plate(P(0.07 * v, 1.12, 0.14), f, UP, (11, 9, 12), JADE) for v in (-1, 1)]; w.plate(P(0, 1.05, 0.15), f, UP, (13, 20, 18), RUBY); w.part = "hat of Stan"; w.plate(P(0, 1.25), UP, s, (98, 13, 98), JADE); w.plate(P(0, 1.32), UP, s, (70, 28, 70), JADE)
    if m < 0: w.part = "sandwich"; [w.plate(P(0, 0.70 + 0.052 * j, 0.50), UP, s, (70, 12, 116 if j != 1 else 126), GOLD if j != 1 else JADE) for j in range(3)]


def cat(w, m):
    c = np.array([m * 560.0, LOW + 8, 560.0]); f = W.unit(Z - X * m * 0.3); s = np.cross(UP, f) * m; w.part = "cat"; w.plate(c + UP * 36, f, UP, (48, 44, 70), RUBY); w.plate(c + UP * 90 + f * 8, f, UP, (46, 38, 38), RUBY); [w.plate(c + UP * 116 + f * 8 + s * 15 * v, f, W.unit(UP + s * 0.2 * v), (14, 11, 20), RUBY) for v in (-1, 1)]; [w.plate(c + UP * 94 + f * 29 + s * 11 * v, f, UP, (9, 7, 11), GOLD) for v in (-1, 1)]; w.rod([c + UP * 14 + s * 26, c + UP * 12 + s * 70, c + UP * 34 + s * 92], 13, 13, 28, RUBY)


def side(w, m):
    """The floor of one side, its steps, its hut and its washing."""
    w.part = "floor"
    for i in range(10):
        for j in range(-10, 10):
            x, z = 58 + 92.0 * i, 46 + 92.0 * j; y = LOW - 8
            if x * x + z * z + y * y < 1090 ** 2 and math.hypot(x, z) > 60: w.plate(np.array([m * x, y, z]), UP, Z, (86, 13, 86), W.BLUE if (i + j) % 2 else RUBY if i % 3 == 0 else JADE)
    w.part = "step"
    for k in range(9): x = 560 + 38.0 * k; y = LOW + 30 * (k + 1); z = -40.0; [w.plate(np.array([m * x, y, z + 52 * q]), UP, Z, (42, 26, 49), GOLD if k % 2 else W.BLUE) for q in range(-3, 4)]
    w.part = "ledge of the hut"; [w.plate(np.array([m * (930 + 78.0 * i), -340.0, -40 + 86.0 * j]), UP, Z, (74, 22, 82), JADE if (i + j) % 2 else W.BLUE) for i in range(2) for j in range(-5, 6) if math.hypot(930 + 78 * i, 40 + 86 * abs(j)) < 1080]
    c = np.array([m * 960.0, -326.0, -40.0]); f = -X * m; w.part = "wall of the hut"; [w.plate(c + UP * (26 + 48 * i) + Z * (-88 + 44 * q) + f * 30, f, Z, (44, 15, 41), RUBY) for i in range(3) for q in range(5) if not (q == 2 and i < 2)]; [w.plate(c + UP * (26 + 48 * i) + Z * 104 * v - f * 12, Z, X, (44, 15, 78), RUBY) for i in range(3) for v in (-1, 1)]
    w.part = "roof of the hut"; [w.plate(c + UP * (164 + 30 * i) + Z * v * (104 - 38 * i) + f * 4, W.unit(UP * 0.8 + Z * v), X, (47, 13, 118), GOLD if i % 2 else JADE) for i in range(3) for v in (-1, 1)]; w.part = "chimney"; [w.ring(c + UP * (236 + 24 * i) - Z * 40, UP, 15, 22, 9, 7, RUBY) for i in range(3)]; w.part = "smoke"; [w.ring(c + UP * (330 + 46 * i) - Z * (40 + 14 * i * i) + f * 20 * i, W.unit(UP + Z * 0.3), 17 + 6 * i, 9, 8, 9, W.BLUE) for i in range(4)]
    w.part = "line of washing"; a, b = np.array([m * 760.0, -120.0, -520.0]), np.array([m * 800.0, -120.0, 480.0]); L = [a + (b - a) * t - UP * 160 * t * (1 - t) for t in np.linspace(0, 1, 11)]; w.rod(L, 6, 6, 60, W.BLUE); [w.rod([np.array([q[0], LOW, q[2]]), q + UP * 14], 15, 15, 80, GOLD) for q in (a, b)]
    w.part = "washing"; [w.plate(q - UP * 48, X, UP, (62 if i % 2 else 44, 9, 84 if i % 3 else 60), (JADE, GOLD, RUBY)[i % 3]) for i, q in enumerate(L[1:-1])]
    w.part = "bucket"; [w.ring(np.array([m * (470.0 + 60 * (i % 2)), LOW + 20, -560 + 92.0 * i]), UP, 22, 38, 9, 9, (GOLD, RUBY, JADE)[i % 3]) for i in range(11) if not 3 < i < 9]


def cave(w, m):
    """Half of the cave, laid out by its height and how far round it is from the ice."""
    for q in range(13):
        la = -0.42 + 0.155 * q; r = 1146 * math.cos(la); n = max(1, int(math.pi * r / 150)); w.part = "wall of the cave"
        for i in range(n):
            a = math.pi * (i + 0.5) / n; d = np.array([m * math.cos(la) * math.sin(a), math.sin(la), -math.cos(la) * math.cos(a)])
            if d[2] > 0.74: continue
            h = 14 + 16 * ((5 * i + 3 * q) % 4); w.plate(d * (1150 - h / 2), d, np.cross(UP, d), (150, h, math.pi * r / n - 8), RUBY if q % 4 == 2 and i % 3 else JADE if (i + 2 * q) % 7 == 0 else W.BLUE)
    w.part = "stone that hangs"
    for i in range(17): la = 0.62 + 0.052 * i; a = 0.25 + (1.9 * i) % 2.6; d = np.array([m * math.cos(la) * math.sin(a), math.sin(la), -math.cos(la) * math.cos(a)]); h = 110 + 46 * (i % 4); [w.ring(d * 1092 - UP * h * (j + 0.5) / 4, UP, 38 * (1 - j / 4.4), h / 4 - 3, 12, 7, GOLD if j == 3 else W.BLUE) for j in range(4)] if abs(d[0]) > 0.09 else None


def build(w):
    lump(w)
    ice(w)
    for m in (1, -1):
        dinner(w, m); cat(w, m)
        for k, (z, y) in enumerate(LADDERS): cleaner(w, m, k, float(z), float(y))
        soap(w, m); side(w, m); cave(w, m)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "swirl on the lump", "drop on the lump", "lump in the ice", "sandwich", "head of Stan", "hat of Stan", "arm of Stan", "coat of Stan", "leg of Stan", "bucket to sit on", "cat", "hat of a window cleaner", "head of a window cleaner", "arm of a window cleaner", "coat of a window cleaner", "leg of a window cleaner", "hat of somebody who holds a ladder", "head of somebody who holds a ladder", "arm of somebody who holds a ladder", "coat of somebody who holds a ladder", "leg of somebody who holds a ladder", "cloth", "bucket on a hook", "ladder", "wall of ice", "soap on the ice", "chimney", "smoke", "roof of the hut", "wall of the hut", "step", "washing", "line of washing", "bucket", "stone that hangs", "ledge of the hut", "floor", "wall of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Mobiles", "cytoplasm": ("Snowflake", "layers"), "sky": "Aquarium"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Penguin", "element": "Mass", "count": 3},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Goose", "element": "Charge", "count": 4},
    {"species": "Macaw", "element": "Space", "count": 4},
]
HIVES = []
