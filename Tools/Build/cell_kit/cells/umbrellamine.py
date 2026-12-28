"""A mine in a wet valley, where the umbrellas come up in the night."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "umbrellamine"
SEED = 6462
NAME = "You Must Not Open Them Indoors"
DESCRIPTION = "The core is the one that opened. They come up when it has been raining. You go down with a lamp, first thing, and there they are, all over the floor, with their heads up. The little ones are the best, you do those for ladies. And there are the long ones, that hang from the roof with their eyes shut, and you leave those until they drop. Mr Tull has done it since he was a boy. He has a knife with a string on it. And there is only the one rule, and it is up on a board. You must not open one indoors. It is seven years, or it might be your ladder. And it was a new lad, it was his second day, and he sneezed. And it went, fwump. It was the biggest one that they had ever had. It filled up the whole of the bottom level. And nobody breathed. They all stood there and they waited for it, the bad luck, with their eyes screwed up. There were nineteen of them and a pony. And there was a sort of a creak. And the roof let go, and it was the river, it was all of the rain since about eighteen seventy. It came down like a train. And they opened one eye, and then they opened the other one. It was going drip, drip, all the way round the outside. They had a sandwich. They have changed the board. It says, you must open one of them."
ORIGIN = {
    "maker": "a very large umbrella that has opened",
    "today": "a mine where umbrellas grow like mushrooms",
    "needs": "a very large open umbrella with a handle that goes down into the floor, open umbrellas of every size that grow from the floor like mushrooms, shut umbrellas that hang from the roof, water that comes down all the way round, miners with lamps on their hats, a pony, a truck on rails, a ladder, a notice",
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


def umbrella(w, p, h, r, T, U, name, lean=0.0, turn=0.0):
    """An umbrella that grows at p, h high, with a top r wide."""
    ax = W.unit(UP + (X * math.cos(turn) + Z * math.sin(turn)) * lean); u = W.unit(np.cross(ax, Z + X * 0.1)); v = np.cross(ax, u); c = p + ax * h; w.part = "stick of " + name; w.rod([p + ax * 6, c - ax * 0.04 * r], max(8, 0.09 * r), max(8, 0.09 * r), max(30, 0.4 * r), GOLD if T != GOLD else JADE); w.part = "top of " + name; n = 8 if r < 80 else 12 if r < 140 else 16
    for j, (q, l) in enumerate(((0.28, 0.36), (0.6, 0.36), (0.9, 0.33))):
        for i in range(n): b = math.tau * i / n; o = u * math.cos(b) + v * math.sin(b); w.plate(c + (o * math.sin(q * 1.22) + ax * (math.cos(q * 1.22) - 0.55)) * r, o * math.sin(q * 1.22) + ax * math.cos(q * 1.22), u * -math.sin(b) + v * math.cos(b), (l * 1.13 * r, 0.09 * r + 3, math.tau * r * math.sin(q * 1.22) / n * 0.93), T if (i // max(1, n // 8)) % 2 else U)
    w.plate(c + ax * 0.52 * r, ax, u, (0.1 * r, 0.24 * r, 0.1 * r), GOLD if T != GOLD else RUBY)


def opened(w):
    """The one that opened: the top half of the core is the cloth, and under it are the ribs and the stick."""
    w.part = "cloth of the one that opened"; rows = 13
    for m in range(rows):
        v = 0.06 + 1.72 * (m + 0.5) / rows; r = 500 * math.sin(v); n = 12 * max(1, round(math.tau * r / 12 / 52))
        for q in range(n):
            a = math.tau * (q + 0.5) / n; g = abs((a * 12 / math.tau) % 1 - 0.5) * 2
            if v > 1.65 and g < 0.5: continue
            d = np.array([math.sin(v) * math.cos(a), math.cos(v), math.sin(v) * math.sin(a)]); w.plate(d * (506 + 14 * g), d, np.cross(UP, d), (1.72 * 500 / rows - 3, 15, math.tau * r / n - 3), RUBY if int(a * 12 / math.tau) % 2 else GOLD)
    w.part = "point of the one that opened"; [w.ring(UP * (528 + 38 * j), UP, 30 - 6 * j, 36, 17, 8, JADE) for j in range(4)]; w.part = "dark under the one that opened"; shell(w, lambda d: W.BLUE if d[1] < -0.12 else None, 25, 478.0, 60); w.part = "rib of the one that opened"; [w.rod([np.array([math.cos(a) * math.sin(v), math.cos(v), math.sin(a) * math.sin(v)]) * 504 for v in np.linspace(1.8, 2.9, 9)], 15, 15, 56, JADE) for a in np.arange(12) * math.tau / 12]
    w.part = "handle of the one that opened"; w.ring(UP * -478, UP, 44, 40, 22, 10, JADE); [w.ring(UP * (-520 - 40 * j), UP, 30, 38, 19, 9, JADE if j % 2 else GOLD) for j in range(3)]


def patch(w):
    dice = np.random.default_rng(3); done = []
    for i in range(3000):
        u = dice.random(4); a = math.tau * u[0]; step = int(u[1] * 5.99); r = (430, 640, 830, 920, 985, 1010)[step] + 60 * (dice.random() - 0.5) * (3 if step < 2 else 0.6); size = 34 + 104 * u[2] ** 2.0 * min(1, (r - 250) / 420); h = (0.8 + 1.3 * u[3]) * size + 30; p = np.array([r * math.cos(a), (GROUND + 6, GROUND + 6, -508, -388, -248, -88)[step], r * math.sin(a)]); top = p + UP * (h + 0.5 * size)
        if np.linalg.norm(top) < 560 + size or np.linalg.norm(top) > 1100 - size * 0.8 or (p[2] > 420 and abs(p[0]) < 450): continue
        if any(math.hypot(p[0] - q[0], p[2] - q[2]) < 0.94 * (size + s) and abs(top[1] - q[1]) < 0.75 * (size + s) or math.hypot(p[0] - q[0], p[2] - q[2]) < 0.5 * max(size, s) for q, s in done): continue
        done.append((top, size)); k = len(done); umbrella(w, p, h, size, *((RUBY, W.BLUE), (JADE, GOLD), (GOLD, RUBY), (RUBY, JADE), (JADE, W.BLUE))[k % 5], "an umbrella", 0.22 * math.sin(3 * k), 2.1 * k)
        if k == 150: break
    w.part = "bank of the mine"
    for r, y in ((835, -520), (920, -400), (985, -260), (1010, -100)):
        n = int(math.tau * r / 104)
        for k in range(n):
            a = math.tau * k / n; o = np.array([math.cos(a), 0, math.sin(a)])
            if o[2] < 0.86: w.plate(o * (r + 6 * math.sin(5 * k)) + UP * (y - 8), UP, np.array([-o[2], 0, o[0]]), (84, 26, 96), JADE if k % 5 == 0 else W.BLUE); w.plate(o * (r - 38) + UP * (y - 58), -o, UP, (92, 18, 62), GOLD if k % 7 == 3 else W.BLUE)


def hanging(w):
    for k in range(66):
        a = 2.39996 * k; r = 990 * math.sqrt((k + 1.5) / 67); top = math.sqrt(1120.0 ** 2 - r * r); c = np.array([r * math.cos(a), top - 14, r * math.sin(a)]); T, U = ((RUBY, GOLD), (JADE, RUBY), (GOLD, JADE))[k % 3]
        if top < 460: continue
        g = 1.35 + 0.45 * math.sin(2.7 * k); w.part = "handle of a shut umbrella"; w.rod([c + X * 26 * g, c + X * 22 * g - UP * 24 * g, c - UP * 34 * g, c - UP * 74 * g], 10, 10, 25, GOLD if T != GOLD else JADE); w.part = "shut umbrella"; [w.ring(c - UP * (92 + 33 * j) * g, UP, (15, 24, 21, 15, 9)[j] * g, 31 * g, 11 * g, (6, 8, 7, 6, 5)[j], U if j == 1 else T) for j in range(5)]
    roof(w, "roof of the mine", lambda m, q: W.BLUE)


def water(w):
    """It comes down all the way round the outside of the one that opened, and it misses everybody."""
    w.part = "water off the edge"; [w.plate(np.array([R * math.cos(a), -150 - 74 * j - 18 * math.sin(3 * i), R * math.sin(a)]), np.array([math.cos(a), 0, math.sin(a)]), UP, (10, 9, 48), JADE) for i, a in enumerate(np.arange(40) * math.tau / 40) for R in [560 + 9 * (i % 3)] for j in range(5 + i % 2)]


def miner(w, p, f, h, T, U):
    f = W.unit(np.array(f, float)); s = np.cross(UP, f); P = lambda x, y, d=0.0: p + (s * x + UP * y + f * d) * h; w.part = "boot of a miner"; [w.plate(P(0.14 * v, 0.05, 0.05), UP, f, (0.16 * h, 0.1 * h, 0.27 * h), GOLD) for v in (-1, 1)]; w.part = "leg of a miner"; [w.plate(P(0.14 * v, 0.24), f, UP, (0.17 * h, 0.17 * h, 0.28 * h), U) for v in (-1, 1)]; w.part = "coat of a miner"; w.plate(P(0, 0.54), f, UP, (0.46 * h, 0.3 * h, 0.32 * h), T); w.part = "arm of a miner"; [w.plate(P(0.31 * v, 0.55, 0.13), f, W.unit(UP - f * 0.8), (0.13 * h, 0.13 * h, 0.36 * h), T) for v in (-1, 1)]; w.part = "sandwich of a miner"; w.plate(P(0, 0.52, 0.3), UP, s, (0.2 * h, 0.09 * h, 0.27 * h), GOLD); w.part = "eye of a miner"; [w.plate(P(0.08 * v, 0.84, 0.17), f, UP, (0.06 * h, 0.05 * h, 0.09 * h), RUBY if T != RUBY else JADE) for v in (-1, 1)]; w.part = "face of a miner"; w.plate(P(0, 0.82), f, UP, (0.3 * h, 0.27 * h, 0.24 * h), GOLD); w.part = "helmet of a miner"; w.plate(P(0, 0.98), UP, s, (0.4 * h, 0.08 * h, 0.4 * h), T); w.plate(P(0, 1.06), UP, s, (0.28 * h, 0.09 * h, 0.28 * h), T); w.part = "lamp of a miner"; w.plate(P(0, 1.05, 0.19), f, UP, (0.13 * h, 0.09 * h, 0.13 * h), GOLD)


def front(w):
    for k, (x, z) in enumerate(((-200, 560), (-95, 600), (95, 600), (200, 560), (-300, 500), (300, 500), (0, 640))): miner(w, np.array([float(x), GROUND + 6, float(z)]), (-x * 0.002, 0, 1), 112 - 14 * (k % 3), (RUBY, JADE)[k % 2], (JADE, RUBY)[k % 2])
    p = np.array([-335.0, GROUND + 6, 720.0]); w.part = "leg of the pony"; [w.plate(p + X * 34 * v + Z * 15 * e + UP * 25, Z, UP, (15, 15, 48), JADE) for v in (-1, 1) for e in (-1, 1)]; w.part = "pony"; [w.plate(p + X * 30 * i + UP * 70, X, UP, (42, 28, 46), JADE) for i in (-1, 0, 1)]; w.plate(p + X * 52 + UP * 106, W.unit(X + UP), UP, (28, 26, 52), JADE); w.plate(p + X * 78 + UP * 122, X, UP, (26, 44, 26), JADE); w.part = "mane of the pony"; [w.plate(p + X * (34 + 9 * j) + UP * (108 + 14 * j), Z, UP, (13, 34, 13), GOLD) for j in range(3)]; w.part = "tail of the pony"; w.rod([p - X * 48 + UP * 84, p - X * 68 + UP * 34], 12, 12, 26, GOLD)
    p = np.array([330.0, GROUND + 6, 720.0]); w.part = "rail in the mine"; [w.plate(p + X * (-150 + 60 * i) + Z * 27 * v + UP * 5, UP, X, (9, 10, 56), JADE) for i in range(6) for v in (-1, 1)]; w.part = "umbrella in the truck"; [w.rod([p + X * (-30 + 15 * i) + UP * 68 + Z * 10 * (-1) ** i, p + X * (-44 + 22 * i) + UP * 136 + Z * 16 * (-1) ** i], 12, 12, 32, (RUBY, JADE, GOLD)[i % 3]) for i in range(5)]; w.part = "truck"; [w.plate(p + UP * 48 + Z * 33 * v, Z, X, (42, 9, 106), GOLD) for v in (-1, 1)]; [w.plate(p + UP * 48 + X * 53 * v, X, Z, (42, 9, 58), GOLD) for v in (-1, 1)]; w.plate(p + UP * 28, UP, X, (58, 8, 98), GOLD); w.part = "wheel of the truck"; [w.plate(p + X * 34 * v + Z * 30 * e + UP * 15, Z, UP, (23, 9, 23), RUBY) for v in (-1, 1) for e in (-1, 1)]
    p = np.array([0.0, GROUND + 6, 800.0]); w.part = "word on the notice"; [w.plate(p + X * (-39 + 19 * i) + UP * (104 - 17 * j) + Z * 10, Z, X, (7, 7, 15), RUBY) for j in range(2) for i in range(5) if (i + 2 * j) % 4 != 3]; w.part = "notice"; w.plate(p + UP * 95, Z, X, (52, 11, 112), GOLD); w.rod([p + UP * 2, p + UP * 66], 11, 11, 31, GOLD)
    w.part = "floor of the mine"; ground(w, lambda m, q: JADE if (m * 3 + 2 * q) % 9 in (0, 4) else W.BLUE)


def build(w):
    opened(w)
    front(w)
    patch(w)
    water(w)
    hanging(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "point of the one that opened", "cloth of the one that opened", "handle of the one that opened", "rib of the one that opened", "dark under the one that opened", "word on the notice", "notice", "sandwich of a miner", "eye of a miner", "lamp of a miner", "helmet of a miner", "face of a miner", "arm of a miner", "boot of a miner", "leg of a miner", "coat of a miner", "mane of the pony", "tail of the pony", "pony", "leg of the pony", "umbrella in the truck", "truck", "wheel of the truck", "rail in the mine", "top of an umbrella", "stick of an umbrella", "handle of a shut umbrella", "shut umbrella", "water off the edge", "bank of the mine", "roof of the mine", "floor of the mine")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Parasols", "membrane": "Brollies", "cytoplasm": ("Umbrella", "rays"), "sky": "Smoke"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Otter", "element": "Time", "count": 3},
    {"species": "Cicada", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
