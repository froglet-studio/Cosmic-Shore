"""The bottom of a deep hole in a field, with a ladder in it, on a Sunday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "downforaglove"
SEED = 6245
NAME = "She Only Came Down for the Glove"
DESCRIPTION = "The core is a beach ball. There is a hole in Long Field, just by the stile, you would not know that it was there. And anything that you put down in the grass has gone by tea time. They all say it. And there is a mole down there called Mr. Orlando Fisk, and he hears it land, and he goes and picks it up, and he gives it a wipe, and he puts it on the shelf. He has got the gloves with the gloves. He has got two hundred keys. It is all in there with a label on. It says what it is, and it says what the weather was like. He has never had anybody come down for one. He keeps the book ready, for them to sign. And on the Sunday there was a ladder, and there was a pair of boots, and there was a lady in the boots. She is called Miss Corrie, and she is seventy one. She said, I am so sorry, I have dropped a glove. He said, left or right. She said, left. He said, wool? And he had it for her in under a minute. He was so proud that he had to have a sit down. And she signed the book. And he looked at the name, and he looked at it again, and he got the steps out. He went right up to the top shelf, at the back. He said, I think that this may be yours as well. It said on the label, ball. It said, sunny, bit of a wind, somebody was crying. She had to let some of the air out to get it up the ladder."
ORIGIN = {
    "maker": "a beach ball",
    "today": "the bottom of a hole in a field, where a mole keeps everything that anybody has dropped",
    "needs": "a very large round beach ball with wide stripes that meet at a small round top, shelves that go all the way round with a great many small things sorted on them, gloves with gloves and keys with keys and balls and boots and umbrellas, earth with stones in it and roots that hang down, a round hole at the top with grass at the edge, a mole from behind in a brown coat with a glove, a ladder, a book with a pen, a pair of boots",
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


def ball(w):
    w.part = "stripe of the beach ball"; q = np.array([0.18, 0.30])
    for k in range(9):
        r = 0.16 + 0.098 * k; n = max(6, int(2 * math.pi * r / 0.092 / 6) * 6)
        for i in range(n):
            h = 2 * math.pi * (i + 0.5) / n; x, y = q[0] + r * math.cos(h) * 1.0, q[1] + r * math.sin(h); s = int(h / (math.pi / 3))
            if x * x + y * y < 0.83 and s % 2 == 0: on(w, x, y, h + math.pi / 2, (44, 16, 2 * math.pi * r * 500 / n * 0.90), (GOLD, W.BLUE, JADE)[s // 2], 497)
    w.part = "top of the beach ball"; [on(w, q[0] + 0.055 * math.cos(h), q[1] + 0.055 * math.sin(h), h + math.pi / 2, (40, 16, 46), GOLD, 500) for h in np.arange(3) * 2 * math.pi / 3]
    w.part = "side of the beach ball"; shell(w, lambda d: RUBY, 27, 474.0, 56)


def thing(w, kind, c, t, o, a):
    """One dropped thing standing on a shelf: c is on the shelf, t along it, o outwards."""
    if kind == 0: w.part = "glove on a shelf"; w.plate(c + UP * 24, o, UP, (46, 15, 44), a); [w.plate(c + t * (-17 + 11.5 * j) + UP * (62 + 5 * (j in (1, 2))), o, UP, (10, 13, 30), a) for j in range(4)]; w.plate(c + t * 32 + UP * 32, o, W.unit(UP + t * 0.7), (12, 13, 28), a)
    elif kind == 1: w.part = "key on a shelf"; w.ring(c + UP * 78, o, 14, 13, 12, 7, a); w.plate(c + UP * 34, o, UP, (12, 12, 56), a); [w.plate(c + t * 15 + UP * (12 + 17 * j), o, t, (10, 11, 16), a) for j in (0, 1)]
    elif kind == 2: w.part = "ball on a shelf"; [w.ring(c + UP * (14 + 22 * j), UP, (18, 28, 18)[j], 21, 22, (6, 8, 6)[j], a if j != 1 else W.BLUE) for j in range(3)]
    elif kind == 3: w.part = "umbrella on a shelf"; w.plate(c + UP * 36, o, UP, (11, 11, 64), GOLD); [w.plate(c + UP * (76 + 10 * (1 - abs(j) / 1.0)) + t * 27 * j, W.unit(UP + t * 0.45 * j), t, (52, 12, 27), a) for j in (-1, 0, 1)]
    elif kind == 4: w.part = "boot on a shelf"; [w.plate(c + UP * (40 + 32 * j), o, UP, (32, 30, 31), a) for j in range(2)]; w.plate(c + UP * 12 - t * 10, UP, t, (32, 22, 62), a)
    else: w.part = "spoon on a shelf"; w.plate(c + UP * 32, o, UP, (11, 11, 58), a); w.ring(c + UP * 78, o, 9, 12, 14, 6, a)


def hole(w):
    Y = [GROUND + 70 + 142 * j for j in range(7)]
    for k, y in enumerate(Y):
        r = min(925, math.sqrt(1076 ** 2 - (abs(y) + 10) ** 2) - 62); n = int(2 * math.pi * r / 118); nb = n
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n; o = np.array([math.sin(a), 0, math.cos(a)]); t = np.cross(UP, o)
            if o[2] * r / 1000 > 0.60: continue
            w.part = "shelf"; w.plate(o * r + UP * y, UP, t, (104, 15, 2 * math.pi * r / n * 0.95), GOLD if (i // 4 + k) % 4 == 0 else W.BLUE); g = (i // 4 + 2 * k) % 6; thing(w, g, o * (r - 8) + UP * (y + 10), t, o, (JADE, GOLD, RUBY, JADE, RUBY, GOLD)[g]); w.part = "end of a shelf"; i % 4 == 0 and w.plate(o * (r + 6) - t * (math.pi * r / n) + UP * (y + 70), t, UP, (84, 13, 116), W.BLUE)
            w.part = "earth behind the shelves"; k < 7 and w.plate(o * (min(r + 92, math.sqrt(1088 ** 2 - (abs(y) + 126) ** 2) - 14)) + UP * (y + 68), o, t, (124, 18, 2 * math.pi * (r + 62) / n * 0.93), RUBY if (3 * i + k) % 14 == 0 else W.BLUE) if min(r + 92, math.sqrt(1088 ** 2 - (abs(y) + 126) ** 2) - 14) > r + 66 else None
    w.part = "earth at the top"
    for k in range(7):
        th = 0.50 + 0.10 * k; R = 1012; n = max(8, int(2 * math.pi * R * math.cos(th) / 98))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; d = np.array([math.sin(a) * math.cos(th), math.sin(th), math.cos(a) * math.cos(th)])
            if d[2] > 0.58: continue
            w.part = "stone in the earth" if (5 * i + 3 * k) % 8 == 0 else "earth at the top"; w.plate(d * (R + 8 * math.sin(3 * i + k)), d, np.cross(UP, W.unit(np.array([d[0], 0, d[2]]))), (94, 20, 2 * math.pi * R * math.cos(th) / n * 0.93), RUBY if (5 * i + 3 * k) % 8 == 0 else W.BLUE)
    w.part = "root"
    for i in range(17):
        a = 2.4 * i; r = 380 + 330 * ((i * 0.618) % 1); y = math.sqrt(max(1, 985 ** 2 - r * r)); c = np.array([math.sin(a) * r, y, math.cos(a) * r]); P = [c + X * 26 * math.sin(1.1 * j + i) + Z * 26 * math.cos(1.3 * j + 2 * i) - UP * 44 * j for j in range(7)]; P = [q for q in P if np.linalg.norm(q) > 610]; c[2] < 560 and len(P) > 2 and w.rod(P, 15, 15, 40, GOLD if i % 3 == 0 else JADE)
    w.part = "grass at the edge of the hole"; [w.plate(np.array([math.sin(a) * 372, 1000 + 0 * i, math.cos(a) * 372]) * 0.985, W.unit(np.array([math.sin(a), 0.1, math.cos(a)])), W.unit(UP + np.array([-math.sin(a), 0, -math.cos(a)]) * (0.3 + 0.3 * (i % 2))), (28, 12, 74), JADE) for i, a in enumerate(np.arange(44) * 2 * math.pi / 44)]


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "coat of Mr. Fisk"; [w.ring(c + UP * (24 + 35 * j), UP, (68, 72, 74, 72, 66, 54)[j], 34, 28, (15, 16, 16, 16, 14, 12)[j], GOLD) for j in range(6)]; w.part = "belt of Mr. Fisk"; w.ring(c + UP * 112, UP, 92, 18, 9, 20, RUBY); w.part = "head of Mr. Fisk"; [w.ring(c + UP * (238 + 28 * j) + f * 8, UP, (48, 46, 30)[j], 27, 28, (11, 10, 7)[j], JADE) for j in range(3)]; w.part = "nose of Mr. Fisk"; [w.ring(c + UP * 256 + f * (74 + 26 * j) + s * 30, W.unit(f + s * 0.4), (15, 11)[j], 25, 14, (6, 5)[j], (JADE, RUBY)[j]) for j in range(2)]
    w.part = "arm of Mr. Fisk"; w.rod([c + s * 78 + UP * 194, c + s * 122 + UP * 206, c + s * 144 + UP * 262], 24, 24, 38, GOLD); w.rod([c - s * 78 + UP * 194, c - s * 116 + UP * 146, c - s * 104 + UP * 104 + f * 20], 24, 24, 36, GOLD); w.part = "glove of Miss Corrie"; g = c + s * 146 + UP * 306; w.plate(g, f, UP, (52, 17, 48), RUBY); [w.plate(g + s * (-19 + 13 * j) + UP * (42 + 5 * (j in (1, 2))), f, UP, (11, 14, 32), RUBY) for j in range(4)]; w.plate(g + s * 37 + UP * 8, f, W.unit(UP + s * 0.7), (13, 14, 32), RUBY)
    p = np.array([385.0, GROUND + 24, 650.0]); w.part = "ladder"; L = W.unit(np.array([0.10, 0.94, -0.33])); q = p + X * 78 + Z * 20; [w.rod([q + X * 48 * v + L * e for e in np.arange(4, 420, 52)], 17, 17, 50, JADE) for v in (-1, 1)]; [w.plate(q + L * (36 + 52 * j), W.unit(np.cross(X, L)), X, (14, 14, 76), GOLD) for j in range(7)]
    w.part = "book on its stand"; q = p + np.array([-94.0, 0, 74.0]); [w.ring(q + UP * (18 + 34 * j), UP, 15, 33, 18, 6, GOLD) for j in range(3)]; n = W.unit(np.array([-0.15, 0.80, 0.60])); [w.plate(q + UP * 134 + X * 47 * v, W.unit(n + X * 0.18 * v), X, (92, 16, 88), W.BLUE) for v in (-1, 1)]; [w.plate(q + UP * 134 + X * 47 * v + n * 15 + W.unit(np.cross(X, n)) * (24 - 22 * j) * -1, W.unit(n + X * 0.18 * v), X, (9, 8, 58), RUBY) for v in (-1, 1) for j in range(3)]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "boots of Miss Corrie"; [(w.plate(q + X * 30 * v + UP * (38 + 30 * j) - Z * 14, Z, UP, (36, 34, 29), JADE), j == 0 and w.plate(q + X * 30 * v + UP * 11, UP, Z, (36, 20, 66), JADE)) for v in (-1, 1) for j in range(2)]
    w.part = "bottom of the hole"; ground(w, lambda m, q: RUBY if (m * 3 + q) % 13 == 0 else JADE if (m + 2 * q) % 9 == 0 else W.BLUE)


def build(w):
    ball(w)
    front(w)
    hole(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "stripe of the beach ball", "top of the beach ball", "side of the beach ball", "head of Mr. Fisk", "nose of Mr. Fisk", "coat of Mr. Fisk", "belt of Mr. Fisk", "arm of Mr. Fisk", "glove of Miss Corrie", "book on its stand", "ladder", "boots of Miss Corrie", "glove on a shelf", "key on a shelf", "ball on a shelf", "umbrella on a shelf", "boot on a shelf", "spoon on a shelf", "shelf", "end of a shelf", "grass at the edge of the hole", "root", "stone in the earth", "earth behind the shelves", "earth at the top", "bottom of the hole")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Allotment", "membrane": "Tussock", "cytoplasm": ("Button", "layers"), "sky": "Dawn"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Hedgehog", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
