"""The inside of a mountain, at about eleven in the morning, with a balloon in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, seen, line

KEY = "balloonroof"
SEED = 6463
NAME = "It Has Got Very Dark for the Time of Year"
DESCRIPTION = "The core is the balloon, and it is going for the record. It is Mr Pym, and a Mr Tuttle. Nobody has ever been above seven miles. They went up at breakfast, and there was a good bit of cloud, and there was a hole in the side of a mountain, and they went in at that. And it got dark. Well, they had been told that it would. And there were the stars. Mr Tuttle has never seen so many, and he has drawn them all, there is one like a hat, and there is one like a duck. They are glow worms. They have been stuck at the same height since nine o'clock. So they have been throwing things out. They began with the sand, and then it was the table. It was the long clock, and it was the chairs, and it was the bath, Mr Pym has a bad back. And there is a family who live at the bottom. They have never had very much. They sat down there in the dark, on a stone, and there was a sort of a whistle, and there was a chair. They have got it lovely now. They have a rug down. Mrs Bott has only got to look at a corner and think. And they were ever so nearly straight, and she did not like to ask, but she put her hands round her mouth, and she called up. It took Mr Tuttle a good while to write it down, his hand was shaking. It is in the book. Eleven fifteen, it says, seven miles. We are not alone. They want to know if we have got a kettle."
ORIGIN = {
    "maker": "a very large striped balloon",
    "today": "a mountain that a balloon has gone up inside, by mistake",
    "needs": "a very large striped balloon with a belt of zigzags round the middle, ropes and a basket with two men in it, one with a telescope and one with a chair, a piano and a bath and a clock and chairs that fall down, hundreds of glow worms on threads, stars joined up into a hat and a duck and a teapot, folds of stone all the way down, a family with a sofa and a rug and a lamp",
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


LOW = -985.0


def balloon(w):
    w.part = "cloth of the balloon"
    for m in range(21):
        v = 0.09 + 2.62 * (m + 0.5) / 21; r = 488 * math.sin(v); n = 16 * max(1, round(math.tau * r / 16 / 40))
        for q in range(n):
            a = math.tau * (q + 0.5) / n; g = (a * 16 / math.tau) % 1; belt = 7 <= m <= 12; zig = belt and abs(m - 7.5 - 4 * abs(2 * g - 1)) < 0.9; d = np.array([math.sin(v) * math.cos(a), math.cos(v), math.sin(v) * math.sin(a)])
            w.plate(d * (488 + 12 * math.sin(math.pi * g)), d, np.cross(UP, d), (2.62 * 488 / 21 - 3, 16, math.tau * r / n - 3), GOLD if zig else JADE if belt else RUBY if int(a * 16 / math.tau) % 2 else GOLD)
    w.part = "mouth of the balloon"; [w.ring(UP * (-452 - 34 * j), UP, 150 - 26 * j, 32, 14, 20, JADE if j % 2 else RUBY) for j in range(4)]
    w.part = "rope of the basket"; [w.rod([np.array([math.cos(a) * r, y, math.sin(a) * r]) for r, y in ((300, -425), (190, -540), (98, -668))], 8, 8, 42, W.BLUE) for a in np.arange(8) * math.tau / 8 + 0.39]
    w.part = "burner"; w.ring(UP * -600, UP, 26, 26, 12, 8, JADE); [w.plate(UP * (-572 + 18 * j) + X * 3 * (-1) ** j, Z, UP, (26 - 8 * j, 18, 16), GOLD) for j in range(2)]


def basket(w):
    c = UP * -706; w.part = "basket"
    for j in range(4): w.ring(c - UP * 22 * j, UP, 92 - 4 * j, 19, 12, 18, GOLD if j % 2 else JADE)
    w.part = "floor of the basket"; w.plate(c - UP * 88, UP, X, (120, 10, 120), GOLD); w.part = "sack of sand"; [w.plate(np.array([math.cos(a) * 124, -735, math.sin(a) * 124]), np.array([math.cos(a), 0, math.sin(a)]), UP, (30, 26, 40), RUBY) for a in np.arange(5) * math.tau / 5 + 0.3]
    person(w, c + X * -42 + Z * 26 - UP * 66, Z, 104, RUBY, JADE, "Mr Tuttle", True); person(w, c + X * 40 + Z * 22 - UP * 66, X + Z * 0.5, 100, JADE, GOLD, "Mr Pym", True)
    w.part = "telescope"; w.rod([c + X * -50 + Z * 62 + UP * 26, c + X * -92 + Z * 128 + UP * 92], 15, 15, 30, GOLD)


def chair(w, p, f, h, T, name):
    f = W.unit(f); s = W.unit(np.cross(UP + X * 0.05, f)); u = np.cross(f, s); w.part = name; w.plate(p + u * 0.45 * h, u, f, (0.5 * h, 0.08 * h, 0.5 * h), T); w.plate(p + u * 0.76 * h - f * 0.25 * h, f, u, (0.5 * h, 0.08 * h, 0.5 * h), T); [w.plate(p + (s * 0.2 * e + f * 0.18 * v + u * 0.2) * h, f, u, (0.08 * h, 0.08 * h, 0.38 * h), T) for e in (-1, 1) for v in (-1, 1)]


def falling(w):
    """What has gone over the side since nine o'clock."""
    p = np.array([-330.0, -700.0, 250.0]); u = W.unit(UP + X * 0.45); s = W.unit(np.cross(u, Z)); w.part = "key of the piano"; [w.plate(p + s * (-60 + 15 * i) + Z * 48 + u * 6, u, Z, (12, 8, 34), W.BLUE if i % 2 else GOLD) for i in range(9)]; w.part = "piano"; w.plate(p + u * 34, Z, s, (100, 52, 150), RUBY); w.plate(p - u * 12 + Z * 40, u, s, (44, 18, 150), RUBY); [w.plate(p - u * 48 + Z * 48 + s * 62 * e, s, u, (15, 15, 48), RUBY) for e in (-1, 1)]
    p = np.array([340.0, -665.0, 200.0]); u = W.unit(UP - X * 0.6 + Z * 0.2); w.part = "bath"; w.ring(p, u, 62, 26, 11, 16, JADE); w.ring(p - u * 27, u, 50, 24, 11, 14, JADE); w.plate(p - u * 44, u, X, (74, 9, 74), JADE); w.part = "foot of the bath"; [w.plate(p - u * 58 + W.unit(np.cross(u, Z)) * 30 * e + Z * 26 * v, u, Z, (15, 18, 15), GOLD) for e in (-1, 1) for v in (-1, 1)]
    p = np.array([-190.0, -850.0, 400.0]); u = W.unit(X * 0.8 + UP); s = np.cross(u, Z); w.part = "face of the long clock"; w.ring(p + u * 70 + Z * 20, Z, 21, 10, 9, 10, GOLD); w.part = "long clock"; w.plate(p + u * 70, Z, u, (62, 26, 60), RUBY); w.plate(p - u * 6, Z, u, (40, 24, 88), RUBY); w.plate(p - u * 68, Z, u, (56, 26, 32), RUBY)
    chair(w, np.array([165.0, -800.0, 430.0]), Z + X, 92, GOLD, "chair on its way down"); chair(w, np.array([-440.0, -560.0, -260.0]), X - Z * 0.4, 88, JADE, "chair on its way down"); chair(w, np.array([420.0, -500.0, -330.0]), Z - X, 88, GOLD, "chair on its way down")
    w.part = "table on its way down"; p = np.array([60.0, -830.0, -330.0]); u = W.unit(UP + Z * 0.7); s = X; w.plate(p, u, s, (100, 11, 150), GOLD); [w.plate(p - u * 38 + s * 62 * e + np.cross(u, s) * 38 * v, s, u, (13, 13, 62), GOLD) for e in (-1, 1) for v in (-1, 1)]
    w.part = "sack of sand on its way down"; [w.plate(np.array([r * math.cos(a), y, r * math.sin(a)]), W.unit(X * math.sin(i) + UP), W.unit(X - UP * math.sin(i)), (30, 26, 40), JADE) for i, (a, r, y) in enumerate(((0.4, 520, -480), (1.2, 330, -860), (2.6, 560, -440), (3.6, 400, -760), (4.4, 480, -640), (5.4, 300, -880)))]


def family(w):
    y = LOW + 14; F = lambda x, z: np.array([float(x), y, float(z)]); w.part = "rug"; [w.plate(F(-120 + 48 * i, 330 + 48 * j) - UP * 3, UP, X, (44, 7, 44), GOLD if (i + j) % 2 else RUBY) for i in range(6) for j in range(3)]
    w.part = "sofa"; w.plate(F(0, 235) + UP * 26, UP, X, (66, 26, 200), RUBY); w.plate(F(0, 196) + UP * 62, Z, X, (54, 22, 200), RUBY); [w.plate(F(114 * e, 235) + UP * 40, X, UP, (76, 22, 56), JADE) for e in (-1, 1)]
    for i, (x, z, h, T, U) in enumerate(((-52, 238, 84, JADE, GOLD), (0, 238, 62, GOLD, JADE), (50, 238, 78, JADE, RUBY))): person(w, F(x, z) + UP * 34, Z, h, T, U, "one of the family")
    person(w, F(-190, 370), Z + X * 0.3, 104, RUBY, GOLD, "Mrs Bott", True); w.part = "lamp of the family"; w.rod([F(185, 230), F(185, 230) + UP * 118], 9, 9, 38, GOLD); w.ring(F(185, 230) + UP * 134, UP, 26, 30, 9, 10, GOLD)
    chair(w, F(180, 365), Z - X * 0.6, 84, JADE, "chair of the family"); w.part = "picture on the wall"; p = F(-215, 205) + UP * 96; w.plate(p, Z, X, (62, 9, 80), JADE); w.plate(p + Z * 8, Z, X, (40, 5, 56), GOLD)
    w.part = "floor of the mountain"
    for m in range(5):
        r = 62 + 116 * m; n = max(5, int(math.tau * r / 112)); [w.plate(np.array([r * math.cos(a), LOW, r * math.sin(a)]), UP, np.array([-math.sin(a), 0, math.cos(a)]), (110, 16, math.tau * r / n - 6), JADE if (2 * m + i) % 7 == 0 else W.BLUE) for i, a in enumerate(np.arange(n) * math.tau / n)]


def folds(w):
    """The stone hangs in folds, like a curtain, all the way down to the family."""
    w.part = "fold of stone"
    for i in range(84):
        a = 0.62 + (math.tau - 1.24) * (i + 0.5) / 84; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.array([math.cos(a), 0, -math.sin(a)]); foot = -880 + 60 * math.sin(2.3 * i)
        for j in range(12):
            y = 470 - 118 * j - 30 * math.sin(1.9 * i)
            if y < foot: break
            r = min(985, math.sqrt(1095.0 ** 2 - (abs(y) + 60) ** 2)) - 44 * (1 + math.sin(a * 13 + 0.5 * math.sin(y / 260))); w.plate(o * r + UP * y, W.unit(o + s * 0.7 * math.cos(a * 13)), UP, (54, 20, 112), JADE if i % 9 == 4 else RUBY if i % 9 == 8 else GOLD if (i + 2 * j) % 23 == 0 else W.BLUE)


def sky(w):
    picture = lambda q, k, size: [((x - q[1]) * size, (y - q[2]) * size) for x, y in q[0]]; UPS = ((-0.62, 0.62), (0.0, 0.52), (0.62, 0.62))
    hat = [(0, 0), (8, 0), (6.4, 0.6), (6, 5), (2, 5), (1.6, 0.6), (0, 0)]; duck = [(0, 2), (2, 0), (6, 0), (8, 3), (5, 2.6), (4.4, 5), (2.4, 5), (1, 4.2), (2.2, 3.4), (0, 2)]; pot = [(1.5, 0), (5.5, 0), (6, 2), (8, 4), (5.6, 3.4), (5, 4.4), (3.5, 5), (2, 4.4), (0, 3.4), (0.4, 1.4), (1.5, 0)]
    for (sx, lift), q in zip(UPS, ((duck, 4, 2.5), (hat, 4, 2.5), (pot, 4, 2.5))):
        d = W.unit(X * sx + UP * lift + Z * 0.62); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); line = [W.unit(d * 1092 + s * x + u * y) * 1092 for x, y in picture(q, 0, 44)]; w.part = "star that is a glow worm"; [w.plate(p, d, s, (25, 15, 25), GOLD) for p in line[:-1]]; w.part = "line that Mr Tuttle drew"; [w.rod([a + (b - a) * 0.2, a + (b - a) * 0.8], 7, 7, 60, JADE) for a, b in zip(line[:-1], line[1:])]
    dice = np.random.default_rng(11); done = []
    for i in range(1500):
        a, r = dice.random() * math.tau, 1000 * math.sqrt(dice.random()); top = math.sqrt(1116.0 ** 2 - r * r); p = np.array([r * math.cos(a), top, r * math.sin(a)]); n = 3 + int(5 * dice.random()); foot = p - UP * (30 + 42 * n)
        if top < 430 or np.linalg.norm(foot) < 545 or p[2] > 420 and abs(p[0]) < 900 or any(math.hypot(p[0] - q[0], p[2] - q[2]) < 52 for q in done): continue
        done.append(p); w.part = "thread of a glow worm"; [w.plate(p - UP * (24 + 42 * j), Z, UP, (6, 6, 34), JADE) for j in range(n)]; w.part = "drop on a thread"; w.plate(p - UP * (24 + 42 * n - 6), Z, UP, (15, 15, 22), GOLD)
        if len(done) == 170: break
    roof(w, "roof of the mountain", lambda m, q: W.BLUE)


def build(w):
    balloon(w)
    basket(w)
    falling(w)
    family(w)
    sky(w)
    folds(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cloth of the balloon", "mouth of the balloon", "burner", "rope of the basket", "telescope", "head of Mr Tuttle", "hat of Mr Tuttle", "arm of Mr Tuttle", "coat of Mr Tuttle", "leg of Mr Tuttle", "head of Mr Pym", "hat of Mr Pym", "arm of Mr Pym", "coat of Mr Pym", "leg of Mr Pym", "head of Mrs Bott", "hat of Mrs Bott", "arm of Mrs Bott", "coat of Mrs Bott", "leg of Mrs Bott", "head of one of the family", "hat of one of the family", "arm of one of the family", "coat of one of the family", "leg of one of the family", "basket", "floor of the basket", "sack of sand", "key of the piano", "piano", "foot of the bath", "bath", "face of the long clock", "long clock", "chair on its way down", "table on its way down", "sack of sand on its way down", "sofa", "lamp of the family", "chair of the family", "picture on the wall", "rug", "star that is a glow worm", "line that Mr Tuttle drew", "drop on a thread", "thread of a glow worm", "fold of stone", "roof of the mountain", "floor of the mountain")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Balloons", "membrane": "Constellation", "cytoplasm": ("Star", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Dragonfly", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
