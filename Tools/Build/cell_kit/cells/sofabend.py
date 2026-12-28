"""The bend in a cave where a sofa has got stuck."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, picture, line

KEY = "sofabend"
SEED = 6522
NAME = "It Must Have Got In Somehow"
DESCRIPTION = "The core is the corner. It would go round if you tipped it. That is what Uncle Len said. So they have tipped it. It is a very long sofa, and there are forty men on it, and the one at the front says, to me, and the one at the back says, to you, but they are so far apart that nobody knows who is me. That was nine days ago. Some of the people have sat down on it. There is a lamp, and a cat has had kittens in the one by the arm. The front end has gone right the way round and has met the back end coming in. They shook hands. It must have got in somehow. The door is just there, and it is that big, and nobody wants to be the one to look at it."
ORIGIN = {
    "maker": "the corner of a cave, with scrapes on it",
    "today": "a passage that goes round a corner, with a very long sofa stuck in it",
    "needs": "a round rock with long scrapes and a paper that says mind the paint, a sofa that goes nearly all of the way round it with cushions in three colours and buttons and two fat arms, forty men under it who hold it up, people who sit on it with cups and newspapers, a standard lamp, a cat with kittens, two men who shake hands, a very small door in a frame, a floor of boards, lamps, a cave wall with scrapes",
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


FLOOR_Y = -720.0
LEAN = W.unit(UP + Z * 0.36)
SIDE = X
FRONT = W.unit(np.cross(SIDE, LEAN))
START, STOP = 0.34, math.tau - 0.34


def about(a, r, y):
    """A place on the sofa. a goes round the corner, r is how far in from the front of it and y how far up."""
    return (SIDE * math.sin(a) + FRONT * math.cos(a)) * (1412.0 - r) + LEAN * (y - 130.0)


def corner(w):
    w.part = "scrape"
    for i in range(11):
        y = -0.50 + 0.085 * i; a = 0.7 * i; L = 9 + (i * 5) % 8
        for j in range(L): d = W.unit(out(a + 0.105 * j) * math.sqrt(1 - y * y) + UP * (y + 0.004 * j)); w.plate(d * 509, d, np.cross(UP, d), (11 + 4 * (i % 3), 14, 50), GOLD if i % 3 else JADE)
    w.part = "paper on the corner"; [on(w, -0.10 + 0.10 * i, 0.60 - 0.085 * j, 0.0, (40, 15, 47), JADE if j == 1 or (j == 2 and i == 1) else GOLD, 512) for i in range(3) for j in range(4)]
    w.part = "corner"; shell(w, lambda d: RUBY if math.sin(5.0 * d[0] + 3 * d[1]) + math.sin(6 * d[1] - 4.0 * d[2]) > 1.0 else W.BLUE, 31, 484.0, 54)


def sofa(w):
    n = 48; g = (STOP - START) / n
    for i in range(n):
        a = START + g * (i + 0.5); o = -W.unit(about(a, 1, 130)); s = np.cross(LEAN, o); T = (RUBY, JADE, GOLD)[(i // 2) % 3]
        w.part = "seat of the sofa"; [w.plate(about(a, r, 0), LEAN, s, (84, 42, (1412 - r) * g - 6), T) for r in (648, 736)]; w.part = "front of the sofa"; w.plate(about(a, 600, -48), o, s, (62, 18, 812 * g - 4), T)
        w.part = "back of the sofa"; [w.plate(about(a, 806 + 13 * j, 40 + 62 * j), W.unit(o - LEAN * 0.2), s, (58, 36, 606 * g - 6), T) for j in range(3)]; w.part = "button"; w.plate(about(a, 784, 104), o, LEAN, (15, 13, 15), W.BLUE); w.part = "rail of the sofa"; w.plate(about(a, 852, 214), LEAN, s, (52, 28, 560 * g - 4), GOLD if i % 2 else W.BLUE)
        w.part = "bottom of the sofa"; w.plate(about(a, 716, -52), LEAN, s, (190, 14, 696 * g - 8), W.BLUE)
        if i % 4 == 1: w.part = "foot of the sofa"; [w.ring(about(a, r, -84 - 20 * j), LEAN, 18 - 5 * j, 19, 10, 8, GOLD) for r in (628, 800) for j in range(2)]
    for e, a in ((-1, START - 0.055), (1, STOP + 0.055)):
        o = -W.unit(about(a, 1, 130)); s = np.cross(LEAN, o); w.part = "arm of the sofa"; [w.plate(about(a, 700, -30 + 52 * j), s, o, (48, 60, 220), RUBY) for j in range(3)]; [w.ring(about(a, 588, 146), o, 22 + 22 * k, 20, 20, 7 + 6 * k, GOLD if k else JADE) for k in range(3)]; [w.plate(about(a, 640 + 52 * j, 146) + (LEAN * math.cos(b) + s * math.sin(b)) * 58, LEAN * math.cos(b) + s * math.sin(b), o, (40, 18, 48), RUBY) for j in range(4) for b in (-1.4, -0.7, 0.0, 0.7, 1.4)]


def sitters(w):
    k = 0
    for i in range(28):
        a = START + 0.16 + (STOP - START - 0.32) * i / 27; o = -W.unit(about(a, 1, 130)); s = np.cross(LEAN, o); p = about(a, 742, 24); q = "somebody on the sofa"; T, U = ((GOLD, RUBY), (JADE, W.BLUE), (RUBY, GOLD))[(i * 2 + i // 3) % 3]
        if i % 5 == 2: w.part = "lamp"; w.ring(p + LEAN * 6, LEAN, 30, 14, 22, 10, GOLD); w.rod([p, p + LEAN * 196], 10, 10, 48, GOLD); [w.ring(p + LEAN * (206 + 26 * j), LEAN, 58 - 13 * j, 25, 10, 13, JADE if j else W.BLUE) for j in range(3)]; continue
        if i == 4 or i == 24:
            for e, z in ((0, 1.0), (62, 0.5), (92, 0.5), (122, 0.5)): c = p + s * (e - 30) - o * 30; w.part = "cat"; w.plate(c + LEAN * 20 * z, LEAN, s, (40 * z, 36 * z, 66 * z), GOLD if z == 1 else W.BLUE); w.plate(c + LEAN * 46 * z - o * 16 * z, o, s, (32 * z, 26 * z, 32 * z), GOLD if z == 1 else W.BLUE); [w.plate(c + LEAN * 70 * z - o * 16 * z + s * 10 * z * v, o, LEAN, (9 * z, 8, 16 * z), RUBY) for v in (-1, 1)]
            continue
        w.part = "coat of " + q; w.plate(p + LEAN * 46, LEAN, s, (38, 84, 56), T); w.part = "head of " + q; w.ring(p + LEAN * 112, LEAN, 18, 33, 13, 8, U); w.part = "hat of " + q; [w.ring(p + LEAN * (138 + 15 * j), LEAN, 27 - 11 * j, 13, 13, 10 - 3 * j, T) for j in range(2)]; w.part = "leg of " + q; [(w.plate(p + s * 16 * v - o * 52 + LEAN * 26, LEAN, o, (20, 18, 66), U), w.plate(p + s * 16 * v - o * 104 - LEAN * 20, o, LEAN, (19, 18, 66), U)) for v in (-1, 1)]
        if i % 2: w.part = "newspaper"; [w.plate(p - o * 62 + s * 26 * v + LEAN * 74, W.unit(o + s * 0.4 * v), LEAN, (48, 8, 64), W.BLUE if U != W.BLUE else GOLD) for v in (-1, 1)]
        else: w.part = "cup"; [w.ring(p - o * 58 + s * 20 + LEAN * (62 + 13 * j), LEAN, 9 + 3 * j, 12, 6, 8, W.BLUE if T != W.BLUE else GOLD) for j in range(2)]


def carriers(w):
    n = 40
    for i in range(n):
        a = START + 0.05 + (STOP - START - 0.1) * i / (n - 1); r = 800 if i % 2 else 640; b = about(a, r, -62); y = FLOOR_Y + 6; h = min(205.0, max(120.0, (b[1] - y) / 1.12)); f = np.cross(UP, W.unit(np.array([b[0], 0.0, b[2]]))) * (1 if i % 5 else -1); p = np.array([b[0], b[1] - h * 1.16, b[2]]); person(w, p, f, h, (JADE, RUBY, GOLD, W.BLUE)[i % 4], (GOLD, W.BLUE, RUBY, JADE)[i % 4], "somebody who carries", True)
        if p[1] - y > 14: w.part = "box to stand on"; g = max(1, int((p[1] - y) / 54)); d = (p[1] - y) / g; [w.plate(np.array([p[0], y + d * (j + 0.5), p[2]]), UP, f, (92 - 4 * (j % 2), d - 4, 92 - 4 * (j % 2)), GOLD if j % 2 else RUBY) for j in range(g)]
    for v, q, T in ((-1, "the man at the front", RUBY), (1, "the man at the back", JADE)): p = np.array([88.0 * v, FLOOR_Y + 6, 560.0]); person(w, p, -X * v, 236, T, GOLD, q); w.part = "hands that shake"; w.plate(p + UP * 138 - X * v * 52, UP, X, (17, 17, 62), T)


def place(w):
    w.part = "board of the floor"
    for j in range(8):
        r = 60 + 104.0 * j; n = max(6, int(math.tau * r / 124)); [w.plate(out(math.tau * (i + 0.5 * (j % 2)) / n) * r + UP * (FLOOR_Y - 9), UP, np.cross(UP, out(math.tau * (i + 0.5 * (j % 2)) / n)), (98, 16, math.tau * r / n - 6), GOLD if (i + 2 * j) % 6 == 0 else W.BLUE) for i in range(n)]
    c = np.array([0.0, FLOOR_Y, 730.0]); w.part = "frame of the door"; [w.plate(c + X * 62 * v + UP * 74, Z, UP, (20, 24, 148), GOLD) for v in (-1, 1)]; w.plate(c + UP * 158, Z, X, (20, 24, 146), GOLD); w.part = "door"; [w.plate(c + X * (-34 + 34 * i) + UP * 72, Z, UP, (31, 12, 140), JADE) for i in range(3)]; w.part = "handle of the door"; w.plate(c + X * 30 + UP * 74 + Z * 13, Z, UP, (12, 13, 12), RUBY)
    for m in range(18):
        v = 0.12 + 0.135 * m; r = 1148 * math.sin(v); n = max(5, int(math.tau * r / 142)); w.part = "wall of the cave"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v)
            if (d[2] > 0.66 and 3 < m) or m > 15: continue
            h = 12 + 13 * ((5 * i + 3 * m) % 4); w.plate(d * (1157 - h / 2), d, np.cross(UP, d), (142, h, math.tau * r / n - 8), RUBY if (2 * i + m) % 9 == 0 else JADE if (i + 3 * m) % 14 == 0 else W.BLUE)
    w.part = "scrape on the wall"
    for i in range(9):
        y = 330 - 84.0 * i + 20 * (i % 2); r = math.sqrt(1106.0 ** 2 - y * y)
        for j in range(9 + (i * 7) % 9): a = 1.0 + 0.62 * i + 0.075 * j; o = out(a); w.plate(o * r + UP * (y + 3 * j), o, np.cross(UP, o), (13, 14, r * 0.075 - 6), GOLD) if o[2] < 0.6 else None
    for i in range(9): a = 0.95 + (math.tau - 1.9) * i / 8; o = out(a); c = o * 930 + UP * 520; w.part = "lamp of the passage"; w.rod([c + UP * 40, c + UP * 112], 8, 8, 34, GOLD); [w.ring(c + UP * (34 - 24 * j), UP, 20 + 15 * j, 22, 10, 9 + 3 * j, GOLD if j < 2 else JADE) for j in range(3)]


def build(w):
    corner(w)
    sofa(w)
    sitters(w)
    carriers(w)
    place(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "scrape", "paper on the corner", "corner", "hat of somebody on the sofa", "head of somebody on the sofa", "coat of somebody on the sofa", "leg of somebody on the sofa", "cup", "newspaper", "cat", "lamp", "button", "rail of the sofa", "back of the sofa", "seat of the sofa", "front of the sofa", "arm of the sofa", "bottom of the sofa", "foot of the sofa", "hat of the man at the front", "head of the man at the front", "arm of the man at the front", "coat of the man at the front", "leg of the man at the front", "hat of the man at the back", "head of the man at the back", "arm of the man at the back", "coat of the man at the back", "leg of the man at the back", "hat of somebody who carries", "head of somebody who carries", "arm of somebody who carries", "coat of somebody who carries", "leg of somebody who carries", "hands that shake", "handle of the door", "door", "frame of the door", "box to stand on", "lamp of the passage", "board of the floor", "scrape on the wall", "wall of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Castle", "membrane": "Columns", "cytoplasm": ("Button", "rings"), "sky": "Lanterns"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
