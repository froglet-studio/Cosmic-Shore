"""A banshee's cave over a village, at five to ten at night, in the second week of February."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "bansheevoice"
SEED = 6387
NAME = "She Has Lost Her Voice and They Are All Very Worried"
DESCRIPTION = "The core is the bell. They have lent it to her, it is off the school. Ferelith is a banshee, she has the cave at the top of the hill, and at ten o'clock every night she comes to the front of it and she lets go. It goes right down the valley. It is a terrible noise. It is like a cat in a drain pipe. They have had it for two hundred years, and they had always thought that they would like it to stop. And on Monday it did. She has got a cold. She came out, and she filled up, and she put her head back, and it went, eep. And nobody in the village has been to bed since. They do not know when. The baker got up at one in the morning, and the clock on the church has always been set by her, so that has gone. The dogs have been sat at the window. So they have all come up the hill with something. There are a hundred and fifty pots and bottles up there, there is honey, there is lemon, there is a thing with an onion in it that has been in somebody's family for years. And she has sat there with a scarf on, and she has not been able to say thank you. She had not known that anybody could hear her. She had thought that she was only doing it for herself."
ORIGIN = {
    "maker": "a school bell",
    "today": "a banshee's cave, where a whole village has sent something for her throat",
    "needs": "a very large round picture of a bell with a handle, pots of honey and bottles and lemons and mugs and jars on ledges all the way round a cave, a lady from behind holding up a spoon, a banshee with her hair blowing and a scarf round her neck, a bowl of hot water with steam",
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


BELL = (".....HHH.....", ".....HHH.....", ".....HHH.....", ".....HHH.....", ".............", "....BBBBB....", "...BBBBBBB...", "...BBBBBBB...", "...BBBBBBB...", "..BBBBBBBBB..", "..BBBBBBBBB..", ".RRRRRRRRRRR.", "BBBBBBBBBBBBB", ".....JJJ.....", ".....JJJ.....")


def bell(w):
    Q = 0.076; T = {"H": (RUBY, "handle of the bell"), "B": (GOLD, "bell"), "R": (RUBY, "band of the bell"), "J": (RUBY, "tongue of the bell")}
    for j, row in enumerate(BELL):
        for i, c in enumerate(row):
            if c != ".": t, w.part = T[c]; on(w, (6 - i) * Q, (7 - j) * Q, 0.0, (35, 26 if c == "B" else 34, 35), t, 499 if c == "B" else 503)
    w.part = "ringing of the bell"
    for v in (-1, 1):
        for R, m in ((0.60, 3), (0.72, 5)): [on(w, v * R * math.cos(b), -0.20 + R * math.sin(b), b * v + math.pi / 2, (20, 26, 46), RUBY, 498) for b in (np.arange(m) - (m - 1) / 2) * 0.13 / (R / 0.72)]
    w.part = "dark behind the bell"; shell(w, lambda d: JADE, 27, 474.0, 56)


def remedy(w, a, y, k):
    r = math.sqrt(1002.0 ** 2 - (y + 50) ** 2); o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o); c = o * r + UP * (y - 2); P = lambda x, z, q=0.0: c + g * x + UP * z - o * q; m = (k + k // 6) % 6; t, t2 = ((JADE, RUBY), (RUBY, GOLD), (JADE, GOLD), (RUBY, JADE))[k % 4]
    if m == 0:
        w.part = "pot of honey"; [w.plate(P(0, 11 + 20 * j), o, g, (18, 36, (52, 64, 52)[j]), GOLD) for j in range(3)]; w.part = "cloth on a pot"; w.plate(P(0, 64), o, g, (9, 38, 62), RUBY); w.plate(P(0, 74), o, g, (9, 30, 40), RUBY); w.part = "label of a remedy"; w.plate(P(0, 31, 22), o, g, (18, 7, 30), JADE)
    elif m == 1:
        w.part = "bottle of a remedy"; [w.plate(P(0, 11 + 21 * j), o, g, (19, 32, 44), t) for j in range(3)]; w.plate(P(0, 73), o, UP, (19, 22, 18), t); w.part = "cork of a remedy"; w.plate(P(0, 90), o, UP, (15, 18, 13), t2); w.part = "label of a remedy"; w.plate(P(0, 32, 19), o, UP, (30, 7, 26), t2)
    elif m == 2:
        w.part = "lemon"; [w.plate(P(x, z), o, g, (wd, 30, L), GOLD) for x, z, wd, L in ((-20, 9, 15, 26), (-20, 24, 12, 34), (-20, 36, 9, 22), (22, 9, 15, 26), (22, 24, 12, 34), (22, 36, 9, 22), (1, 50, 14, 26), (1, 64, 11, 32), (1, 76, 9, 20))]; w.part = "leaf of a lemon"; w.plate(P(13, 88), o, W.unit(g + UP * 0.5), (10, 9, 22), JADE)
    elif m == 3:
        w.part = "mug of something hot"; [w.plate(P(-4, 12 + 22 * j), o, g, (20, 34, 46), t) for j in range(2)]; w.part = "handle of a mug"; w.plate(P(29, 24), o, UP, (8, 13, 25), t); w.part = "steam of a mug"; [w.plate(P(-14 + 18 * i + 4 * (-1) ** j, 58 + 19 * j), o, W.unit(UP + g * 0.5 * (-1) ** j), (6, 9, 18), t2) for i in range(2) for j in range(2)]
    elif m == 4:
        w.part = "tin of a remedy"; w.plate(P(0, 10), o, g, (18, 36, 72), t); w.plate(P(0, 26), o, g, (11, 38, 78), t2); w.part = "sweet for a throat"; [w.plate(P(-24 + 24 * i, 42 + 4 * (i == 1)), o, W.unit(UP + g), (14, 22, 14), GOLD) for i in range(3)]
    else:
        w.part = "onion"; [w.plate(P(0, 10 + 17 * j), o, g, (15, 32, (38, 52, 34)[j]), RUBY) for j in range(3)]; w.part = "top of an onion"; [w.plate(P(9 * i, 62), o, W.unit(UP + g * 0.35 * i), (7, 10, 28), JADE) for i in (-1, 0, 1)]


def cave(w):
    k = 0
    for q, y in enumerate((-398, -264, -130, 4, 138, 272, 406, 540, 668)):
        r = math.sqrt(1002.0 ** 2 - (y + 50) ** 2); n = int(math.tau * r / 114)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n; k += 1
            if math.cos(a) * r / 1002 < 0.51: remedy(w, a, y, i * 5 + q * 3 + k // 11)
        m = int(math.tau * r / 92); w.part = "ledge of the cave"
        for i in range(m):
            a = math.tau * i / m
            if math.cos(a) * r / 1002 < 0.54: o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * r + UP * (y - 13 + 3 * math.sin(2.1 * i)), W.unit(UP + o * 0.08 * math.sin(1.7 * i)), np.cross(UP, o), (62, 12, 86), W.BLUE)
    M, R = 27, 1072.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 8 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "rock of the cave"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), GOLD if d[1] > 0.93 else W.BLUE)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "boot of the baker"; [w.plate(c + s * 24 * v + f * 6 + UP * 10, UP, f, (28, 18, 50), JADE) for v in (-1, 1)]; w.part = "leg of the baker"; [w.ring(c + s * 24 * v + UP * 33, UP, 11, 25, 18, 6, GOLD) for v in (-1, 1)]; w.part = "night gown of the baker"; [w.ring(c + UP * (62 + 30 * j), UP, (72, 64, 56, 54, 42)[j], 29, 30, (14, 13, 11, 11, 9)[j], RUBY) for j in range(5)]; h = c + UP * 222; w.part = "head of the baker"; w.ring(h, UP, 30, 25, 25, 8, GOLD)
    w.part = "night cap of the baker"; w.ring(h + UP * 24, UP, 36, 20, 30, 10, JADE); w.ring(h + UP * 44, UP, 24, 18, 24, 8, JADE); [w.plate(h + UP * (60 - 7 * j * j) - s * (8 + 26 * j) - f * 20, f, W.unit(s + UP * (0.3 + 0.5 * j)), (26 - 5 * j, 20, 28), JADE) for j in range(3)]; w.part = "bobble of the night cap"; w.plate(h + UP * 6 - s * 82 - f * 22, f, UP, (20, 20, 20), RUBY); w.part = "arm of the baker"; w.rod([c + s * 54 + UP * 188, c + s * 96 + UP * 200, c + s * 114 + UP * 246], 20, 20, 31, RUBY); w.rod([c - s * 54 + UP * 188, c - s * 94 + UP * 152, c - s * 92 + UP * 112], 20, 20, 31, RUBY); w.part = "spoon of honey"; e = c + s * 116 + UP * 280; w.plate(e, f, UP, (10, 11, 44), JADE); w.plate(e + UP * 40, f, UP, (30, 16, 34), GOLD)
    p = np.array([395.0, GROUND + 24, 640.0]); w.part = "rag of the banshee"; [w.plate(p + (X * math.sin(b) + Z * math.cos(b)) * (62 + 4 * (i % 2)) + UP * (26 + 12 * (i % 3)), X * math.sin(b) + Z * math.cos(b), W.unit(UP + (X * math.cos(b) - Z * math.sin(b)) * 0.25 * (-1) ** i), (24, 14, 44), JADE) for i, b in enumerate(np.arange(14) * math.tau / 14)]; w.part = "gown of the banshee"; [w.ring(p + UP * (72 + 29 * j), UP, (58, 52, 46, 44, 36)[j], 28, 28, (12, 11, 10, 9, 8)[j], JADE) for j in range(5)]; w.part = "scarf of the banshee"; [w.ring(p + UP * (214 + 17 * j), UP, 42 - 3 * j, 15, 26, 9, RUBY if j else GOLD) for j in range(2)]; [w.plate(p + X * 26 + Z * 60 + UP * (192 - 23 * j), Z, UP, (27, 12, 21), RUBY if j % 2 else GOLD) for j in range(4)]
    h = p + UP * 258; w.part = "face of the banshee"; [w.ring(h + UP * 25 * j, UP, 33, 24, 25, 9, GOLD) for j in range(2)]; w.part = "eye of the banshee"; [w.plate(h + Z * 49 + X * 15 * v + UP * 27, Z, W.unit(X * v - UP * 0.4), (11, 9, 18), RUBY) for v in (-1, 1)]; w.part = "mouth of the banshee"; w.plate(h + Z * 49 - UP * 1, Z, UP, (17, 9, 20), RUBY); w.part = "hair of the banshee"; [w.plate(h + W.unit(X * math.sin(b) + Z * math.cos(b)) * 26 + UP * 50, W.unit(UP + X * 0.4 * math.sin(b) + Z * 0.4 * math.cos(b)), X * math.cos(b) - Z * math.sin(b), (30, 22, 20), RUBY) for b in np.arange(8) * math.tau / 8]
    [w.plate(h + X * v * (58 + 24 * j) + UP * (46 - 24 * i + (9 * j if i == 0 else 3 * j) + 6 * math.sin(2 * j + i)) - Z * (6 + 7 * i), Z, W.unit(X * v + UP * (0.45 * math.cos(2 * j + i))), (13, 13, 24), RUBY) for v in (-1, 1) for i in range(4) for j in range(3 if i < 3 else 2)]
    w.part = "arm of the banshee"; [w.rod([p + X * 46 * v + UP * 184, p + X * 78 * v + UP * 148 + Z * 20, p + X * 36 * v + UP * 138 + Z * 72], 17, 17, 29, JADE) for v in (-1, 1)]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "bowl of hot water"; [w.ring(q + UP * (9 + 17 * j), UP, 26 + 9 * j, 15, 13, 9 + 2 * j, GOLD) for j in range(2)]; w.part = "water in the bowl"; w.plate(q + UP * 22, UP, X, (32, 8, 32), JADE); w.part = "steam of the bowl"; [w.plate(q + X * (18 * i + 5 * (-1) ** j) + UP * (48 + 21 * j), Z, W.unit(UP + X * 0.5 * (-1) ** j), (9, 9, 20), JADE) for i in (-1, 0, 1) for j in range(3 if i == 0 else 2)]
    w.part = "floor of the cave"; ground(w, lambda m, q: JADE if (m * 3 + q) % 7 == 0 else RUBY if (m * 3 + q) % 7 == 3 else W.BLUE)


def build(w):
    bell(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "handle of the bell", "band of the bell", "tongue of the bell", "bell", "ringing of the bell", "dark behind the bell", "spoon of honey", "bobble of the night cap", "night cap of the baker", "head of the baker", "arm of the baker", "boot of the baker", "leg of the baker", "night gown of the baker", "mouth of the banshee", "eye of the banshee", "scarf of the banshee", "face of the banshee", "hair of the banshee", "arm of the banshee", "rag of the banshee", "gown of the banshee", "steam of the bowl", "water in the bowl", "bowl of hot water", "label of a remedy", "cloth on a pot", "cork of a remedy", "leaf of a lemon", "steam of a mug", "handle of a mug", "sweet for a throat", "top of an onion", "lemon", "onion", "tin of a remedy", "mug of something hot", "bottle of a remedy", "pot of honey", "ledge of the cave", "rock of the cave", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Moon", "membrane": "Carillon", "cytoplasm": ("Note", "streams"), "sky": "Vigil"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
