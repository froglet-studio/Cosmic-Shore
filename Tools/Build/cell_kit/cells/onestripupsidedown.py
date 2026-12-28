"""A cave in a wood, on the last day of November, with the paste still wet."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, choose, line

KEY = "onestripupsidedown"
SEED = 6248
NAME = "One Strip of It Is Upside Down"
DESCRIPTION = "The core is the rose. It is on the wall paper. There is a bear, she is called Mrs. Halloran, and she has taken the cave for the winter, and she wanted it to look nice to wake up to. She was three weeks with the book. She could not choose. She had a stripe, and she had one with ducks, and she went back to the roses. And it is not a square room. It goes in and it goes out, and there are thirty stalactites, and you have to go round every one of those with a pair of nail scissors. She had paste in her ears. She had some on the moon at one point. And she did it. She did the last strip on the last day, and she got down, and she sat back to have a look at it, and it was just lovely. And she saw it. It was the one by the door. It was upside down. She thought, oh no. She thought, I shall never sleep. And she went off like a light. Well, it was April. And there was a bit of sun, and she opened one eye, and she had forgotten all about it, and then she remembered. She could hardly look. And it was all bats. There were two hundred of them, they had come in for the cold, and they had a whole cave to pick from. And they were every one of them under the one strip. They said, we do hope that you do not mind. They said that it was the only one that was the right way up."
ORIGIN = {
    "maker": "a rose on the wall paper",
    "today": "a cave that a bear has papered with roses, with one strip the wrong way up",
    "needs": "a very large round rose with petals that wrap round and round one another, walls that go in and out with strips of paper on them and rows of roses with stalks and leaves, stalactites that are papered too, one strip with the roses hanging down and bats in a crowd under it, a bear from behind in a scarf with a brush, a table with a roll of paper on it, a bucket of paste, a pair of scissors",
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


def rose(w):
    w.part = "petal of the big rose"
    for k, (r, m, am) in enumerate(((0.10, 3, 0.09), (0.30, 5, 0.12), (0.54, 6, 0.13), (0.76, 8, 0.10))):
        P = lambda q: (lambda e, h: (e * math.cos(h), e * math.sin(h)))(r + am * abs(math.sin(math.pi * q)) ** 0.6, 2 * math.pi * (q + 0.5 * k) / m); n = max(3, round(2 * math.pi * (r + am * 0.7) * 500 / m / 52))
        for i in range(m):
            for j in range(n): (x0, y0), (x1, y1) = P(i + (j + 0.04) / n), P(i + (j + 0.96) / n); on(w, (x0 + x1) / 2, (y0 + y1) / 2, math.atan2(y1 - y0, x1 - x0), (26 if k else 22, 16, min(62, math.hypot(x1 - x0, y1 - y0) * 500 * 0.96)), GOLD if k % 2 == 0 else W.BLUE, 497)
    w.part = "back of the big rose"; shell(w, lambda d: RUBY, 27, 474.0, 56)


def paper(w):
    N, NB = 22, 4; BAD = 17; bump = lambda a, th: 46 * math.sin(4 * a + 1.5 * math.sin(2 * th)) + 26 * math.sin(6 * th + 2 * a)
    M, R = 27, 985.0
    def at(a, th): o = np.array([math.sin(a), 0, math.cos(a)]); d = o * math.cos(th) + UP * math.sin(th); return d * (R + bump(a, th)), d, o
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); q = NB if cr > 0.62 else 2 if cr > 0.30 else 1; n = N * q
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n; c, d, o = at(a, th)
            if d[2] > 0.62 or c[1] < GROUND + 24 or th > 1.42: continue
            t = np.cross(UP, o); up = np.cross(d, t); e = 0.02; gu = (bump(a + e, th) - bump(a - e, th)) / (2 * e) / (R * max(0.3, cr)); gv = (bump(a, th + e) - bump(a, th - e)) / (2 * e) / R; edge = q == NB and i % NB == 0; w.part = "edge of a strip of paper" if edge else "wall paper"; w.plate(c, W.unit(d - t * np.clip(gu, -0.5, 0.5) - up * np.clip(gv, -0.5, 0.5)), t, (math.pi * R / M * 0.95, 18, 2 * math.pi * R * cr / n * 0.94), (JADE if i // NB % 2 else GOLD) if edge and k % 2 else W.BLUE)
    for i in range(N):
        a = 2 * math.pi * (i + 0.5 + 0.125) / N; sg = -1 if i == BAD else 1
        for j in range(6):
            th = -0.40 + 0.25 * j + 0.125 * (i % 2); c, d, o = at(a, th)
            if d[2] > 0.56 or c[1] < GROUND + 90 or math.cos(th) < 0.42: continue
            t = np.cross(UP, o); up = np.cross(d, t) * -1; up = up if up[1] > 0 else -up; up = up * sg; b = c - d * 32; w.part = "rose on the paper"; [w.plate(b + up * 30 + (t * math.cos(h) + up * math.sin(h)) * 33, d, t * math.cos(h) + up * math.sin(h), (34, 16, 36), RUBY) for h in np.arange(5) * 2 * math.pi / 5 + 0.3]; w.plate(b + up * 30 - d * 12, d, up, (24, 14, 24), GOLD); w.part = "stalk of a rose"; w.plate(b - up * 50, d, up, (13, 13, 62), JADE); [w.plate(b - up * 48 + t * 27 * v, d, W.unit(up + t * v * 0.9), (17, 12, 38), JADE) for v in (-1, 1)]
    w.part = "stalactite with paper on"
    for i, d in enumerate([d for d in W.fibonacci(150) if d[1] > 0.52 and d[2] < 0.45]):
        p = d * 930; m = 0
        while m < 7 + i % 4 and np.linalg.norm(p - UP * (m * 38 + 34)) > 600: m += 1
        [w.ring(p - UP * 38 * j, UP, 12 + 34 * (1 - j / (m + 0.4)), 36, 14 + 10 * (1 - j / m), 5 + int(5 * (1 - j / m)), GOLD if (j + i) % 3 == 0 else W.BLUE) for j in range(m)]
    a0 = 2 * math.pi * (BAD + 0.6) / N; w.part = "bat under the strip"
    for i in range(26):
        a = a0 + 0.30 * (((i * 0.618) % 1) - 0.5) * 1.5; th = 0.02 + 0.70 * ((i * 0.383) % 1); c, d, o = at(a, th); t = np.cross(UP, o); b = c - d * (74 + 34 * ((i * 0.27) % 1)); [w.ring(b - UP * 22 * j, UP, (13, 11)[j], 21, 16, 5, GOLD) for j in (0, 1)]; [w.plate(b + t * 25 * v + UP * 6, W.unit(o + t * 0.4 * v), W.unit(UP - t * v * 0.25), (24, 9, 50), JADE) for v in (-1, 1)]


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "Mrs. Halloran the bear"; [w.ring(c + UP * (24 + 36 * j), UP, (76, 84, 86, 80, 70, 56)[j], 35, 30, (16, 17, 17, 16, 15, 12)[j], GOLD) for j in range(6)]; w.part = "scarf of Mrs. Halloran"; w.ring(c + UP * 232, UP, 58, 20, 28, 13, JADE); [w.plate(c - f * 96 + s * 22 - UP * (-196 + 32 * j) - f * 6, f, UP, (32, 12, 29), JADE if j % 2 else RUBY) for j in range(3)]; w.part = "head of Mrs. Halloran"; [w.ring(c + UP * (258 + 29 * j), UP, (50, 54, 38)[j], 28, 30, (12, 12, 8)[j], GOLD) for j in range(3)]; w.part = "ear of Mrs. Halloran"; [w.ring(c + s * 50 * v + UP * 346, f, 15, 18, 18, 7, RUBY) for v in (-1, 1)]
    w.part = "arm of Mrs. Halloran"; w.rod([c + s * 84 + UP * 206, c + s * 128 + UP * 238, c + s * 134 + UP * 314], 32, 32, 40, GOLD); w.rod([c - s * 84 + UP * 206, c - s * 124 + UP * 160, c - s * 118 + UP * 118], 32, 32, 38, GOLD); w.part = "brush of Mrs. Halloran"; g = c + s * 136 + UP * 344; w.rod([g, g + UP * 40], 14, 14, 38, JADE); w.plate(g + UP * 54, f, s, (20, 18, 96), RUBY); w.plate(g + UP * 80, f, s, (28, 14, 92), W.BLUE)
    p = np.array([385.0, GROUND + 24, 650.0]); w.part = "pasting table"; q = p + X * 20 + UP * 112; [w.plate(q + X * 62 * (i - 2), UP, X, (110, 16, 59), JADE) for i in range(5)]; [w.rod([q + X * 128 * v + Z * 40 * z - UP * 12, q + X * 104 * v + Z * 40 * z - UP * 106], 14, 14, 44, GOLD) for v in (-1, 1) for z in (-1, 1)]; w.part = "roll of paper"; [w.ring(q + X * (-84 + 40 * i) + UP * 42, X, 26, 38, 18, 9, RUBY if i % 2 else W.BLUE) for i in range(4)]; w.part = "paper on the table"; [w.plate(q + X * (94 + 0 * j) + Z * (-30 + 34 * j) + UP * 14, UP, X, (31, 8, 62), W.BLUE if j != 1 else RUBY) for j in range(3)]; [w.plate(q + X * 94 + Z * 62 - UP * (18 + 32 * j), Z, UP, (62, 8, 30), W.BLUE if j % 2 else RUBY) for j in range(3)]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "bucket of paste"; [w.ring(q + UP * (16 + 24 * j), UP, (28, 34)[j], 22, 14, (9, 11)[j], JADE) for j in range(2)]; w.ring(q + UP * 44, UP, 13, 12, 22, 5, W.BLUE); w.part = "scissors"; g = q + np.array([-120.0, 8, -30]); [(w.ring(g + X * 17 * v, UP, 13, 11, 9, 6, RUBY), w.plate(g - Z * 40 - X * 9 * v, UP, W.unit(Z + X * v * -0.35), (11, 10, 50), GOLD)) for v in (-1, 1)]
    w.part = "floor of the papered cave"; ground(w, lambda m, q: GOLD if (m * 3 + q) % 11 == 0 else JADE if (m + 2 * q) % 9 == 0 else W.BLUE)


def build(w):
    rose(w)
    front(w)
    paper(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "petal of the big rose", "back of the big rose", "head of Mrs. Halloran", "ear of Mrs. Halloran", "scarf of Mrs. Halloran", "Mrs. Halloran the bear", "arm of Mrs. Halloran", "brush of Mrs. Halloran", "roll of paper", "paper on the table", "pasting table", "bucket of paste", "scissors", "bat under the strip", "rose on the paper", "stalk of a rose", "stalactite with paper on", "edge of a strip of paper", "wall paper", "floor of the papered cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Posy", "membrane": "Blossom", "cytoplasm": ("Petal", "streams"), "sky": "Hearth"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Hedgehog", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
