"""The stone age room of a small museum, on the hottest Tuesday of the year, at half past two."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "waxman"
SEED = 6340
NAME = "She Has Seen That He Has Got a Watch On"
DESCRIPTION = "The core is his watch. It is a quarter to four in it, because he forgot to wind it. There is a cave in the museum, it is a good one, it is a real cave, they have built the museum on the front. And there was a man in it made of wax. He was called Early Man. And on Tuesday it was so hot that he went, first his nose, and then the rest of him, and by dinner time there was a puddle and a club. And there was a school coming at two. So the night watchman said that he would do it. He is Wilbur, he has had that job for thirty years, and he has never once seen the museum with anybody in it. They put him in the fur. He was not to move. And they came round, thirty one of them, and they all looked at the hands on the walls, they were told not to touch the hands, and they went on to the coins. Only one of them stopped. She is called Maudie. She looked at him for a very long time. She looked at his wrist. And he could not help it, he winked. She did not say a word to anybody. She came again on the Saturday, with her own money, and she put half of a cheese sandwich down by the rope. They have had a new wax man since. It is in the cupboard. There were eleven letters, and they all said how well he had caught the eyes."
ORIGIN = {
    "maker": "a man who is being a man made of wax",
    "today": "the cave in a museum, with a night watchman standing in for a wax man",
    "needs": "a very large round picture of a wrist watch, painted hands all the way round a cave, a girl from behind with two plaits and a satchel, a man in a fur with a club and a watch, a puddle of wax with a nose in it",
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


def watch(w):
    w.part = "strap of the watch"
    for v in (-1, 1):
        for j in range(5):
            for i in range(5): on(w, (i - 2) * 0.083, v * (0.555 + 0.066 * j), 0.0, (31, 19, 37), RUBY if abs(i - 2) == 2 or j % 2 else W.BLUE, 500)
    w.part = "rim of the watch"; [on(w, 0.475 * math.cos(a), 0.475 * math.sin(a), a + math.pi / 2, (39, 34, 33), GOLD, 510) for a in np.arange(46) * math.tau / 46]; w.part = "winder of the watch"; [on(w, -0.575, 0.045 * j, 0.0, (20, 24, 34), GOLD, 505) for j in (-1, 0, 1)]
    w.part = "hour on the watch"
    for h in range(12):
        a = math.tau * h / 12; q = h % 3 == 0; [on(w, r * math.cos(a), r * math.sin(a), a, (22 if q else 13, 20, 24), RUBY, 506) for r in ((0.375, 0.32) if q else (0.375,))]
    w.part = "hand of the watch"; [on(w, 0.055 * j, 0.0, 0.0, (22, 26, 25), GOLD, 512) for j in range(1, 6)]; a = math.pi / 2 - math.tau * 3.75 / 12; [on(w, -0.055 * j * math.cos(a), 0.055 * j * math.sin(a), math.pi - a, (28, 26, 25), GOLD, 512) for j in range(1, 5)]; w.part = "pin of the watch"; on(w, 0, 0, 0, (38, 32, 38), RUBY, 516)
    w.part = "face of the watch"; shell(w, lambda d: JADE, 27, 474.0, 56)


def hand(w, d, k, R=1040.0):
    s0 = W.unit(np.cross(UP, d)); u0 = W.unit(np.cross(d, s0)); b = 0.36 * math.sin(k * 2.3); s = s0 * math.cos(b) + u0 * math.sin(b); u = u0 * math.cos(b) - s0 * math.sin(b); g = s * (1 if k % 2 else -1); c = d * R; t = (RUBY, GOLD, JADE, GOLD, RUBY, JADE, GOLD)[k % 7]
    w.part = "painted palm"; [w.plate(c + u * (-20 + 19 * j), d, g, (17, 13, (38, 48, 48)[j]), t) for j in range(3)]; w.part = "painted finger"
    for i in range(4): e = W.unit(u + g * 0.17 * (i - 1.5)); w.plate(c + g * 13.5 * (i - 1.5) + u * 28 + e * ((38, 47, 44, 32)[i] / 2 + 2), d, e, (10, 13, (38, 47, 44, 32)[i]), t)
    w.part = "painted thumb"; e = W.unit(g * -0.8 + u * 0.6); w.plate(c - g * 27 - u * 6 + e * 14, d, e, (11, 13, 36), t)
    if k % 6 == 0:
        w.part = "dot by a hand"; [w.plate(c + (s * math.cos(a) + u * math.sin(a)) * 76, d, u, (11, 12, 11), (GOLD, RUBY, GOLD, JADE)[k // 6 % 4]) for a in np.arange(9) * math.tau / 9]


def cave(w):
    k = 0
    for q in range(8):
        th = -0.36 + 0.187 * q; n = int(math.tau * 1040 * math.cos(th) / 150)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n; k += 1; tt = th + 0.022 * math.sin(k * 1.9); d = np.array([math.sin(a) * math.cos(tt), math.sin(tt), math.cos(a) * math.cos(tt)])
            if d[2] < 0.51: hand(w, d, k)
    M, R = 27, 1074.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 6 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "rock of the stone age room"; w.plate(d * r, W.unit(d + UP * 0.06 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), JADE if d[1] > 0.93 else W.BLUE)
    w.part = "stone hanging in the museum"
    for i in range(46):
        a = 2.4 * i; b = 0.98 + 0.30 * ((i * 7) % 11) / 11; d = np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)])
        if d[2] < 0.5: p = d * 1046; L = 60 + 26 * (i % 4); [w.plate(p - UP * (L * 0.36 * j + 16), d * np.array([1, 0, 1]) + X * 0.01, UP, (34 - 10 * j, 30 - 9 * j, L * 0.34), W.BLUE if i % 3 else RUBY) for j in range(3)]


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "sock of Maudie"; [w.ring(c + s * 24 * v + UP * (22 + 30 * j), UP, 11, 27, 18, 6, W.BLUE if j else RUBY) for v in (-1, 1) for j in range(2)]; w.part = "pinafore of Maudie"; [w.ring(c + UP * (84 + 31 * j), UP, (74, 64, 54, 46, 42)[j], 30, 27, (15, 13, 11, 10, 9)[j], JADE) for j in range(5)]
    w.part = "head of Maudie"; [w.ring(c + UP * (246 + 27 * j), UP, (36, 40, 30)[j], 26, 26, (9, 9, 7)[j], W.BLUE if j == 0 else GOLD) for j in range(3)]; w.plate(c + UP * 320, UP, f, (44, 14, 44), GOLD); w.part = "plait of Maudie"; [w.plate(c + s * (62 + 3 * j) * v - f * 8 + UP * (262 - 24 * j), f, W.unit(UP + s * 0.3 * (1 if j % 2 else -1)), (24, 22, 23), GOLD) for v in (-1, 1) for j in range(5)]; w.part = "bow of Maudie"; [w.plate(c + s * (77 + 14 * e) * v - f * 8 + UP * 142, f, W.unit(s + UP * 0.5 * e), (18, 14, 24), RUBY) for v in (-1, 1) for e in (-1, 1)]
    w.part = "satchel of Maudie"; [w.plate(c - f * 88 + s * 20 * i + UP * (112 + 21 * j), f, s, (19, 26, 18), RUBY if j < 2 else GOLD) for i in (-1, 0, 1) for j in range(3)]; w.part = "arm of Maudie"; w.rod([c + s * 54 + UP * 196, c + s * 84 + UP * 158, c + s * 92 + UP * 120], 17, 17, 32, W.BLUE); w.rod([c - s * 54 + UP * 196, c - s * 88 + UP * 172, c - s * 82 + UP * 214 + f * 30, c - s * 34 + UP * 236 + f * 58], 17, 17, 32, W.BLUE)
    p = np.array([395.0, GROUND + 24, 640.0]); w.part = "foot of Wilbur"; [w.plate(p + X * 33 * v + Z * 24 + UP * 11, UP, Z, (34, 20, 66), GOLD) for v in (-1, 1)]; w.part = "leg of Wilbur"; [w.ring(p + X * 33 * v + UP * (38 + 30 * j), UP, 13, 28, 20, 6, GOLD) for v in (-1, 1) for j in range(2)]; w.part = "fur of Wilbur"
    for j in range(5): w.ring(p + UP * (96 + 30 * j), UP, (74, 72, 70, 66, 56)[j], 28, 28, (15, 14, 14, 13, 11)[j], RUBY)
    for i in range(15): b = math.tau * i / 15; dr = X * math.cos(b) + Z * math.sin(b); w.plate(p + dr * 84 + UP * (74 - 9 * (i % 2)), dr, UP, (22, 14, 30), JADE)
    w.part = "spot on the fur"; [w.plate(p + W.unit(X * x + Z) * ((72, 70, 66)[j] + 21) + UP * (112 + 30 * j), W.unit(X * x + Z), UP, (17, 9, 17), JADE) for j, x in ((0, -0.5), (0, 0.35), (1, -0.1), (2, -0.55), (2, 0.4))]
    h = p + UP * 244; w.part = "head of Wilbur"; [w.ring(h + UP * 27 * j, UP, (32, 36, 34)[j], 26, 24, 9, GOLD) for j in range(3)]; w.part = "wig of Wilbur"
    for i in range(10):
        b = math.pi * (0.95 + 1.10 * i / 9); dr = X * math.cos(b) + Z * math.sin(b); [w.plate(h + dr * (70 - 4 * j) + UP * (2 + 32 * j), dr, UP, (22, 14, 29), RUBY) for j in range(3)]
    w.ring(h + UP * 84, UP, 26, 26, 38, 8, RUBY); w.plate(h + UP * 104, UP, X, (36, 16, 36), RUBY); w.part = "beard of Wilbur"; [w.plate(h + Z * 55 + X * 17 * i - UP * (6 + 9 * (i % 2 == 0)), Z, UP, (16, 14, 32), RUBY) for i in range(-2, 3)]; w.part = "eye of Wilbur"; w.plate(h + Z * 54 - X * 17 + UP * 42, Z, UP, (14, 10, 19), RUBY); w.plate(h + Z * 54 + X * 17 + UP * 42, Z, X, (6, 10, 23), RUBY); w.part = "nose of Wilbur"; w.plate(h + Z * 60 + UP * 24, Z, UP, (16, 22, 22), GOLD)
    w.part = "arm of Wilbur"; w.rod([p - X * 64 + UP * 208, p - X * 108 + UP * 176, p - X * 116 + UP * 190 + Z * 44], 22, 22, 32, GOLD); w.rod([p + X * 64 + UP * 208, p + X * 112 + UP * 182, p + X * 124 + UP * 236 + Z * 14], 22, 22, 32, GOLD); w.part = "watch of Wilbur"; w.plate(p - X * 117 + UP * 187 + Z * 72, Z, UP, (30, 12, 30), W.BLUE); w.plate(p - X * 117 + UP * 187 + Z * 84, Z, UP, (15, 10, 15), JADE); w.part = "club of Wilbur"; e = p + X * 128 + UP * 258 + Z * 14; ax = W.unit(UP + X * 0.12); [w.ring(e + ax * 28 * j, ax, (9, 14, 20, 25, 20)[j], 26, (18, 20, 22, 22, 24)[j], (5, 7, 8, 9, 8)[j], JADE) for j in range(5)]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "puddle of wax"; [w.ring(q + UP * 8, UP, r, 12, 25, n, GOLD) for r, n in ((22, 6), (51, 13), (79, 19))]; w.part = "nose in the puddle"; w.plate(q + UP * 27, Z, UP, (24, 26, 28), RUBY); w.plate(q + UP * 49, Z, UP, (13, 18, 14), RUBY); w.part = "foot in the puddle"; w.plate(q + X * 48 + UP * 26, UP, Z, (24, 22, 42), RUBY); w.part = "floor of the stone age room"; ground(w, lambda m, q: GOLD if (m * 3 + q) % 7 == 0 else RUBY if (m * 3 + q) % 7 == 3 else W.BLUE)


def build(w):
    watch(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "pin of the watch", "hand of the watch", "hour on the watch", "rim of the watch", "winder of the watch", "strap of the watch", "face of the watch", "bow of Maudie", "plait of Maudie", "satchel of Maudie", "head of Maudie", "arm of Maudie", "sock of Maudie", "pinafore of Maudie", "watch of Wilbur", "eye of Wilbur", "nose of Wilbur", "beard of Wilbur", "club of Wilbur", "wig of Wilbur", "head of Wilbur", "arm of Wilbur", "spot on the fur", "foot of Wilbur", "leg of Wilbur", "fur of Wilbur", "nose in the puddle", "foot in the puddle", "puddle of wax", "dot by a hand", "painted finger", "painted thumb", "painted palm", "stone hanging in the museum", "rock of the stone age room", "floor of the stone age room")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bones", "membrane": "Pawprints", "cytoplasm": ("Sherd", "even"), "sky": "Beacon"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
