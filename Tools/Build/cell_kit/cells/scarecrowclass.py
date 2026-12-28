"""A cave behind a field, on a Wednesday evening, with a class in it for scarecrows."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, picture, line

KEY = "scarecrowclass"
SEED = 6395
NAME = "None of Them Has Ever Scared Anybody"
DESCRIPTION = "The core is the face that you are meant to do. It is up on the board. They are all very nice people, that is the trouble with them. There are a hundred and forty of them, and they have come in from all over, and they have wiped their feet, if they have got any. And every one of them has got a crow on. There is one from up by the church who has got four, and a nest, and she has asked if it would be all right to be let out early, because of the eggs. So the farmers have clubbed together, and they have got a man in. Well, they have got a crow in. Mr Corbett knows what frightens crows. He is one. He has got a stick and a small box to stand on, and he says, now, arms up, and what do we say, and they all think about it, and somebody at the back says, good evening. They are doing it one at a time now. It is Barnaby's go. He has practised at home. He put his arms out, and he took a big breath in, and he did it, he did the face and everything, and all of the crows went up in the air at once. And it was dreadfully quiet. And Barnaby has gone round to every one of them, and he has said that he is ever so sorry, and he did not mean it, and would they like to come and sit down again."
ORIGIN = {
    "maker": "the face of a cross scarecrow on a board",
    "today": "a cave, where a crow is teaching scarecrows to be frightening",
    "needs": "a very large round picture of a cross scarecrow's face in a hat, scarecrows with crows on their arms on ledges all the way round a cave, a crow with a stick on a box from behind, a scarecrow with his arms out, crows going up in the air, a row of small chairs",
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


PICTURE = ("....HHHHH....", "....HHHHH....", "...HHHHHHH...", "...BBBBBBB...", ".HHHHHHHHHHH.", "..FEFFFFFEF..", ".SFEEFFFEEFS.", "SSFFEFFFEFFSS", ".SFFFFNFFFFS.", "SSFFFNNNFFFSS", "..FEEEEEEEF..", "..FEFEFEFEF..", "...FFFFFFF...")


def board(w):
    Q = 0.084; T = {"H": (RUBY, "hat on the board"), "B": (JADE, "band on the hat"), "F": (GOLD, "face on the board"), "E": (RUBY, "eye and mouth on the board"), "N": (JADE, "nose on the board"), "S": (JADE, "straw on the board")}
    for j, row in enumerate(PICTURE):
        for i, ch in enumerate(row):
            x, y = (6 - i) * Q, (6 - j) * Q
            if ch == "." or math.hypot(x, y) > 0.735: continue
            t, w.part = T[ch]; on(w, x, y, 0.0, (Q * 460, 36, Q * 460), t, 503)
    w.part = "ring round the board"; [on(w, 0.83 * math.cos(b), 0.83 * math.sin(b), b + math.pi / 2, (32, 40, 60), GOLD if i % 2 else RUBY, 501) for i, b in enumerate(np.arange(38) * math.tau / 38)]
    w.part = "board"; shell(w, lambda d: W.BLUE, 27, 474.0, 56)


def crow(w, c, f, z, t, wings):
    s = np.cross(UP, f); w.part = "crow"; w.plate(c, W.unit(UP + f * 0.4), W.unit(f - UP * 0.5), (15 * z, 14 * z, 26 * z), t); w.plate(c + (UP * 14 + f * 12) * z, UP, f, (12 * z, 12 * z, 12 * z), t); w.part = "beak of a crow"; w.plate(c + (UP * 13 + f * 24) * z, UP, f, (6 * z, 6 * z, 10 * z), GOLD if t != GOLD else JADE)
    if wings: w.part = "wing of a crow"; [w.plate(c + (s * v * (18 + 18 * j) + UP * (8 + 11 * j)) * z, W.unit(UP - s * 0.6 * v), W.unit(s * v + UP * 0.6), ((22 - 6 * j) * z, 6 * z, 19 * z), t) for v in (-1, 1) for j in range(2)]


def straw(w, a, y, k):
    r = math.sqrt(1002.0 ** 2 - (y + 60) ** 2); o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o); c = o * r + UP * (y - 4); P = lambda x, h, d=0.0: c + g * x + UP * h - o * d; H, C = ((RUBY, JADE), (JADE, RUBY), (RUBY, GOLD), (JADE, GOLD))[(k + k // 7) % 4]
    w.part = "pole of a scarecrow"; w.plate(P(0, 14), o, UP, (9, 9, 26), W.BLUE); w.part = "coat of a scarecrow"; w.plate(P(0, 40), o, g, (24, 18, 31), C); w.plate(P(0, 63), o, g, (19, 18, 38), C); w.part = "arm of a scarecrow"; [w.plate(P(36 * v, 65 + 3 * ((k * 3) % 3 - 1) * v), o, g, (14, 15, 31), C) for v in (-1, 1)]; w.part = "straw in a sleeve"; [w.plate(P(58 * v, 65 + 3 * ((k * 3) % 3 - 1) * v + 6 * u), o, W.unit(g * v + UP * 0.5 * u), (4, 9, 13), GOLD if C != GOLD else JADE) for v in (-1, 1) for u in (-1, 1)]
    w.part = "head of a scarecrow"; w.plate(P(0, 85), o, g, (20, 20, 24), GOLD); w.part = "hat of a scarecrow"; w.plate(P(0, 99), o, g, (6, 28, 42), H); w.plate(P(0, 110), o, g, (14, 20, 22), H)
    if k % 3 != 1: v = 1 if k % 2 else -1; crow(w, P(38 * v, 86, 0), -o, 0.82, RUBY if C != RUBY else JADE, False)


def cave(w):
    for q, y in enumerate((-396, -258, -120, 18, 156, 294, 432, 570)):
        r = math.sqrt(1002.0 ** 2 - (y + 60) ** 2); n = int(math.tau * r / 142)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n
            if math.cos(a) * r / 1002 < 0.50: straw(w, a, y, i * 2 + q * 3)
        m = int(math.tau * r / 92); w.part = "ledge of the cave"
        for i in range(m):
            a = math.tau * i / m
            if math.cos(a) * r / 1002 < 0.54: o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * r + UP * (y - 13), UP, np.cross(UP, o), (62, 12, 86), W.BLUE)
    w.part = "crow"; rng = np.random.default_rng(6395)
    for i in range(26):
        a = 1.2 + (i % 13) * 0.33 + 0.1 * rng.random(); r = 700 + 150 * rng.random(); y = 380 + 330 * rng.random(); f = W.unit(np.array([math.cos(a), 0.1, -math.sin(a)]) * (-1) ** i)
        if math.hypot(r, y) < 1000: crow(w, np.array([math.sin(a) * r, y, math.cos(a) * r]), W.unit(f * np.array([1, 0, 1])), 1.25, (RUBY, JADE, GOLD)[i % 3], True)
    M, R = 27, 1080.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 8 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "rock of the cave"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), JADE if d[1] > 0.93 else W.BLUE)


def front(w):
    c = np.array([-350.0, GROUND + 24, 720.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); P = lambda x, y, d=0.0: c + s * x + UP * y + f * d; w.part = "box under Mr Corbett"; [w.plate(P(33 * i, 24, 33 * u), UP, s, (62, 46, 62), GOLD) for i in (-1, 1) for u in (-1, 1)]
    w.part = "foot of Mr Corbett"; [w.plate(P(22 * v + 10 * i, 53, 14), UP, W.unit(f + s * 0.5 * i), (8, 9, 36), GOLD) for v in (-1, 1) for i in (-1, 0, 1)]; w.part = "leg of Mr Corbett"; [w.plate(P(22 * v, 70, -2), f, UP, (11, 11, 26), GOLD) for v in (-1, 1)]; w.part = "back of Mr Corbett"; [w.ring(P(0, 100 + 29 * j), UP, (42, 54, 52, 40)[j], 28, 28, (10, 12, 12, 9)[j], RUBY) for j in range(4)]; w.part = "tail of Mr Corbett"; [w.plate(P(16 * i, 84, -74), W.unit(f + UP * 0.6), W.unit(UP - f * 0.8 + s * 0.2 * i), (15, 10, 58), RUBY) for i in (-1, 0, 1)]; w.part = "scarf of Mr Corbett"; w.ring(P(0, 210), UP, 38, 14, 24, 9, JADE); w.plate(P(20, 184, -64), f, UP, (20, 10, 44), JADE)
    w.part = "head of Mr Corbett"; [w.ring(P(0, 231 + 25 * j), UP, (32, 26)[j], 24, 26, (8, 7)[j], RUBY) for j in range(2)]; w.part = "beak of Mr Corbett"; [w.plate(P(0, 236, 62 + 26 * j), UP, f, (24 - 9 * j, 20 - 7 * j, 25), GOLD) for j in range(2)]; w.part = "wing of Mr Corbett"; w.rod([P(62, 182), P(98, 178, 10), P(112, 214, 26)], 34, 17, 30, RUBY); w.rod([P(-62, 182), P(-88, 150), P(-82, 112)], 34, 17, 30, RUBY); w.part = "stick of Mr Corbett"; w.rod([P(114, 230, 32), P(92, 330, 60)], 9, 9, 26, GOLD)
    p = np.array([375.0, GROUND + 24, 645.0]); w.part = "pole of Barnaby"; [w.plate(p + UP * (14 + 27 * j), Z, UP, (18, 18, 25), GOLD) for j in range(3)]; w.part = "coat of Barnaby"; [w.ring(p + UP * (96 + 28 * j), UP, (52, 46, 42, 42)[j], 27, 27, (11, 10, 9, 9)[j], JADE) for j in range(4)]; w.part = "patch on Barnaby"; [w.plate(p + X * x + UP * y + Z * 60, Z, UP, (20, 10, 20), RUBY) for x, y in ((-22, 104), (20, 150))]; w.part = "arm of Barnaby"; [w.rod([p + X * 50 * v + UP * 186, p + X * 140 * v + UP * 196], 27, 27, 30, JADE) for v in (-1, 1)]; w.part = "straw of Barnaby"; [w.plate(p + X * 158 * v + UP * (197 + 13 * u), Z, W.unit(X * v + UP * 0.5 * u), (8, 12, 27), GOLD) for v in (-1, 1) for u in (-1, 0, 1)]
    h = p + UP * 222; w.part = "head of Barnaby"; [w.ring(h + UP * 25 * j, UP, 32, 24, 26, 9, GOLD) for j in range(2)]; w.part = "eye of Barnaby"; [w.plate(h + Z * 50 + X * 15 * v + UP * 24, Z, W.unit(X + UP * v), (7, 9, 18), RUBY) for v in (-1, 1)]; w.part = "mouth of Barnaby"; [w.plate(h + Z * 50 + X * 11 * i + UP * (-1 - 4 * (i % 2)), Z, UP, (9, 8, 9), RUBY) for i in (-1, 0, 1)]; w.part = "hat of Barnaby"; w.ring(h + UP * 44, UP, 52, 10, 38, 13, RUBY); [w.ring(h + UP * (61 + 21 * j), UP, 26 - 7 * j, 20, 24, 8 - j, RUBY) for j in range(2)]
    for i in range(3): q = np.array([-60.0 + 88 * i, GROUND + 24, 750.0]); w.part = "small chair"; w.plate(q + UP * 30, UP, X, (36, 9, 36), JADE); w.plate(q + UP * 54 + Z * 20, Z, X, (30, 9, 36), JADE); [w.plate(q + X * 14 * v + Z * 14 * u + UP * 12, X, UP, (8, 8, 24), GOLD) for v in (-1, 1) for u in (-1, 1)]
    w.part = "floor of the cave"; ground(w, lambda m, q: JADE if (m * 3 + q) % 7 == 0 else RUBY if (m * 3 + q) % 7 == 3 else W.BLUE)


def build(w):
    board(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "nose on the board", "band on the hat", "eye and mouth on the board", "hat on the board", "straw on the board", "face on the board", "ring round the board", "board", "stick of Mr Corbett", "beak of Mr Corbett", "scarf of Mr Corbett", "head of Mr Corbett", "wing of Mr Corbett", "tail of Mr Corbett", "foot of Mr Corbett", "leg of Mr Corbett", "back of Mr Corbett", "box under Mr Corbett", "eye of Barnaby", "mouth of Barnaby", "hat of Barnaby", "head of Barnaby", "patch on Barnaby", "straw of Barnaby", "arm of Barnaby", "pole of Barnaby", "coat of Barnaby", "small chair", "beak of a crow", "crow", "wing of a crow", "head of a scarecrow", "hat of a scarecrow", "straw in a sleeve", "arm of a scarecrow", "coat of a scarecrow", "pole of a scarecrow", "ledge of the cave", "rock of the cave", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Carousel", "membrane": "Wheat", "cytoplasm": ("Feather", "whorl"), "sky": "Overhang"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
