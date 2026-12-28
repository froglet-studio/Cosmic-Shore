"""A cave with a giant in it, at half past seven in the morning, about one second afterwards."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, line, Big

KEY = "putitupself"
SEED = 6274
NAME = "He Put That Sign Up Himself"
DESCRIPTION = "The core is the bump. It is today's. There is a giant in the side of Hart Fell and he is called Big Lennard, and it is a nice dry cave, only there is a beam. It is right across where you come out of the bedroom. He hit his head on it the first morning. So he put a sign up, he did it very carefully, it says DUCK, and he did it in gold. And he has hit his head on it every morning since. It is four hundred and eleven years. There is a dent in the beam and it fits him. You can hear it in the village, they put their clocks right by it. And there is a small man next door, a Mr. Tibb, and he could not stand it. So he went in at night, with a jack, when Lennard was snoring. He put that beam up by the width of one penny, and he did it the next night, and the next. He never said. He did eleven years of that. And it was this morning, and it was high enough at last, you could have got a horse through on its back legs. Mr. Tibb was behind the coal to watch. And Lennard came out of the bedroom, and he stopped, and he looked at the sign. And he remembered. He was so pleased. It was the first time in his life. He ducked. He went right down, he did it beautifully, and he hit his head on the table."
ORIGIN = {
    "maker": "a bump on the head",
    "today": "a giant's cave with a low beam in it, and a sign that he put up himself",
    "needs": "a very large round bump with two sticking plasters crossed on it, stars going round it, a cave with thick beams and with onions and pans and hams and boots hanging from them on hooks all the way round, a sign that says duck, a small man from behind with a jack and a lantern, a coal bucket",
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


def bump(w):
    w.part = "plaster on the bump"; Q = 0.078
    for v, t in ((1, W.BLUE), (-1, W.BLUE)):
        h = v * 0.70; e, n = (math.cos(h), math.sin(h)), (-math.sin(h), math.cos(h))
        for i in range(-10, 11):
            for j in (-1.5, -0.5, 0.5, 1.5):
                x, y = e[0] * i * Q + n[0] * j * Q, e[1] * i * Q + n[1] * j * Q
                if math.hypot(x, y) < 0.86 and (v > 0 or abs(i * Q) > 0.17): on(w, x, y, h, (36, 17, 36), JADE if (i % 3 == 0 and abs(j) < 1) and abs(i) < 9 else t, 497)
    w.part = "side of the bump"; shell(w, lambda d: RUBY, 27, 474.0, 56); w.part = "star going round"
    for i in range(14):
        a = 2 * math.pi * i / 14; A = W.unit(np.array([0.10, 1.0, -0.34])); x = W.unit(np.cross(A, Z)); y = np.cross(A, x); c = (x * math.cos(a) + y * math.sin(a)) * 612; o = W.unit(c); p, q = W.tangent_pair(o); S = 48 if i % 2 else 40
        [w.plate(c + (p * math.cos(h) + q * math.sin(h)) * S * 0.98, o, p * math.cos(h) + q * math.sin(h), (S * 0.60, 16, S * 1.2), GOLD) for h in np.arange(5) * 2 * math.pi / 5 + i]


def hang(w, c, o, k):
    g = np.cross(UP, o); m = k % 5; w.part = "hook"; w.rod([c, c - UP * 40], 9, 9, 38, W.BLUE); c = c - UP * 46
    if m == 0: w.part = "string of onions"; [w.ring(c - UP * (18 + 30 * j) + g * 11 * (-1) ** j, UP, 19, 24, 20, 6, GOLD) for j in range(5)]
    elif m == 1: w.part = "pan on a hook"; w.plate(c - UP * 34, o, UP, (12, 11, 64), JADE); w.ring(c - UP * 112, o, 40, 26, 14, 10, JADE); w.plate(c - UP * 112, o, UP, (54, 10, 54), W.BLUE)
    elif m == 2: w.part = "ham"; [w.ring(c - UP * (14 + 32 * j), UP, (12, 26, 40, 34)[j], 31, 24, (5, 7, 9, 8)[j], RUBY if j else W.BLUE) for j in range(4)]
    elif m == 3: w.part = "boot on a hook"; [w.ring(c - UP * (18 + 34 * j), UP, 26, 33, 20, 7, GOLD if j else RUBY) for j in range(3)]; w.plate(c - UP * 118 + g * 22, UP, g, (50, 32, 92), GOLD)
    else: w.part = "bunch of herbs"; [w.plate(c - UP * (30 + 22 * j) + g * 23 * z, W.unit(o + g * 0.3 * z), W.unit(UP - g * 0.25 * z), (13, 11, 19), JADE) for j in range(4) for z in ((-1, 0, 1) if j else (0,))]


def cave(w):
    M, R = 25, 1012.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 108))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 12 * math.sin(4 * a + 5 * th) + 8 * math.sin(9 * a)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "rock of the giant's cave"; w.plate(d * r, W.unit(d + np.cross(UP, o) * 0.09 * math.sin(3 * i + k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), W.BLUE if (2 * i + 5 * k) % 13 else JADE)
    k = 0
    for q, y in enumerate((-190, 60, 310, 545)):
        r = math.sqrt(945 ** 2 - y * y) - 40; n = int(2 * math.pi * r / 104)
        for i in range(n):
            a = 2 * math.pi * i / n; o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o)
            if o[2] * r > 520: continue
            w.part = "beam"; w.plate(o * r + UP * y, o, g, (58, 40, 2 * math.pi * r / n * 0.95), RUBY if q % 2 else GOLD); k += 1
            if i % 2 == q % 2: hang(w, o * (r - 34) + UP * (y - 34), o, (k * 3 + q) // 2)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "leg of Mr. Tibb"; [w.ring(c + s * 27 * v + UP * (18 + 34 * j), UP, (25, 20, 21)[j], 33, 22, 7, RUBY if j == 0 else W.BLUE) for v in (-1, 1) for j in range(3)]; w.part = "coat of Mr. Tibb"; [w.ring(c + UP * (110 + 34 * j), UP, (60, 54, 56, 52)[j], 33, 28, (13, 12, 12, 11)[j], GOLD if j != 1 else RUBY) for j in range(4)]; w.part = "head of Mr. Tibb"; w.ring(c + UP * 246, UP, 31, 27, 26, 8, JADE); w.part = "cap of Mr. Tibb"; [w.ring(c + UP * (270 + 20 * j), UP, (42, 34)[j], 19, 28, (10, 8)[j], RUBY) for j in range(2)]; w.plate(c + UP * 266 + f * 58, W.unit(UP + f * 0.2), s, (34, 11, 54), RUBY)
    w.part = "arm of Mr. Tibb"; w.rod([c + s * 58 + UP * 208, c + s * 106 + UP * 188 + f * 12, c + s * 130 + UP * 216 + f * 26], 21, 21, 36, GOLD); w.rod([c - s * 58 + UP * 208, c - s * 100 + UP * 164, c - s * 104 + UP * 124], 21, 21, 36, GOLD); w.part = "lantern of Mr. Tibb"; e = c + s * 132 + UP * 236 + f * 28; w.ring(e, UP, 25, 12, 16, 7, RUBY); w.ring(e + UP * 28, UP, 18, 40, 14, 6, GOLD); w.ring(e + UP * 56, UP, 25, 12, 16, 7, RUBY); w.part = "jack"; g = c - s * 122; [w.ring(g + UP * (12 + 26 * j), UP, (44, 28, 20, 14)[j], 25, 22, (9, 7, 6, 5)[j], JADE if j % 2 == 0 else W.BLUE) for j in range(4)]; w.plate(g + UP * 112, UP, s, (56, 14, 56), JADE)
    p = np.array([385.0, GROUND + 24, 650.0]); w.part = "post of the sign"; q = p + X * 12; [w.rod([q + X * 118 * v - Z * 14 + UP * 4, q + X * 118 * v - Z * 14 + UP * 330], 20, 20, 48, RUBY) for v in (-1, 1)]; w.part = "board of the sign"; S = 14.5; e = q + UP * 226; [w.plate(e + X * 56 * (i - 2) + UP * 60 * (j - 1), Z, UP, (54, 16, 57), JADE) for i in range(5) for j in range(3)]; w.part = "letter on the sign"
    [w.plate(e + X * (7.75 - 4.5 * m - z % 3) * 16.4 + UP * (2 - z // 3) * 20 + Z * 15, Z, UP, (15, 11, 18.6), GOLD) for m, ch in enumerate("DUCK") for z, b in enumerate({"D": "##.#.##.##.###.", "U": "#.##.##.##.####", "C": "####..#..#..###", "K": "#.##.###.#.##.#"}[ch]) if b == "#"]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "coal bucket"; [w.ring(q + UP * (14 + 26 * j), UP, 26 + 7 * j, 25, 16, 8 + j, GOLD) for j in range(3)]; w.part = "coal"; [w.plate(q + UP * (74 + 8 * (i % 2)) + X * 22 * math.cos(2.1 * i) + Z * 22 * math.sin(2.1 * i), W.unit(UP + X * math.sin(i)), Z, (24, 20, 22), JADE) for i in range(4)]
    w.part = "floor of the giant's cave"; ground(w, lambda m, q: JADE if (m * 3 + q) % 9 == 0 else GOLD if (m + 2 * q) % 11 == 0 else W.BLUE)


def build(w):
    bump(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "plaster on the bump", "star going round", "side of the bump", "letter on the sign", "board of the sign", "post of the sign", "lantern of Mr. Tibb", "cap of Mr. Tibb", "head of Mr. Tibb", "arm of Mr. Tibb", "coat of Mr. Tibb", "leg of Mr. Tibb", "jack", "coal", "coal bucket", "string of onions", "pan on a hook", "ham", "boot on a hook", "bunch of herbs", "hook", "beam", "rock of the giant's cave", "floor of the giant's cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Turbine", "membrane": "Constellation", "cytoplasm": ("Star", "rings"), "sky": "Barometer"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
