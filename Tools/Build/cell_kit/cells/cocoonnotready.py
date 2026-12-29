"""The inside of a cocoon, on a twig, with somebody in it who is not ready."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, picture, seen, turned, line

KEY = "cocoonnotready"
SEED = 6122
NAME = "The Taxi Has Been Outside since Ten"
DESCRIPTION = "The core is the mirror. It is a round one, with lights. She went in on the first of the month, and she was a caterpillar, and she knew exactly what she was going to wear. She had got a picture of it, out of a magazine. She has been at it for three weeks. And she got the left one on this morning, and she turned round to look at it, and she said, oh. She does not know that it is her. It was more of a lemon, in the picture. She has got the right one over the back of a chair. There are eleven pairs of shoes out, she has only just gone down to three. And there is a hoot. That is the taxi. It is Barbara in the taxi, she was done by eight, she is a cabbage white, she had the one frock and she put it on. Barbara has been up twice and talked through the wall. She has said that nobody will be looking. She has said that it is only a garden. And it has gone very quiet in there. And then there was a sort of a voice, and it said, Barbara, does it do up at the back. And Barbara said, they do not do up, love. She said, you just open them. There was a long wait. She said, all of them are like this, the first time."
ORIGIN = {
    "maker": "a mirror with lights round it",
    "today": "in a cocoon that somebody is getting dressed in",
    "needs": "a very large round mirror with bulbs all round it, the inside of a cocoon that closes in all round in winding silk threads with a slit of light down one side, dresses on rails, many pairs of small shoes, hat boxes, a butterfly seen from behind with one big wing on, the other wing hung over a chair, a dressing table stool, a powder puff",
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


def mirror(w):
    w.part = "bulb of the mirror"; [(w.ring(np.array([math.cos(h) * 560, math.sin(h) * 560, 96]), Z, 17, 46, 24, 9, GOLD)) for h in np.arange(20) * math.pi / 10 if math.sin(h) * 560 > GROUND + 70]
    w.part = "frame of the mirror"; [w.plate(np.array([math.cos(h) * 560, math.sin(h) * 560, 20]), Z, np.array([-math.sin(h), math.cos(h), 0]), (92, 74, 80), RUBY) for h in np.arange(44) * math.pi / 22 if math.sin(h) * 560 > GROUND + 60]
    w.part = "shine on the mirror"; [on(w, x + 0.34 * t, -0.34 * 1.0 + t * 0.9 + 0.10, math.atan2(0.9, 0.34), (wd, 30, 62), JADE, 514) for x, wd, T in ((-0.22, 60, np.linspace(-0.30, 0.52, 8)), (0.02, 30, np.linspace(-0.22, 0.44, 7))) for t in T]
    w.part = "side of the mirror"; shell(w, lambda d: W.BLUE, 27, 474.0, 56)


def silk(w):
    H = 26
    for k in range(H):
        for q in (0, 1):
            y0 = GROUND + 60 + 1500 * k / (H - 1); n = 30
            def at(i):
                a = 2 * math.pi * i / n; y = y0 + (92 if q else -92) * math.sin(a + k * 0.33 + q * 2.0); R = 900 * math.cos(max(0, abs(y - 40) - 180) / 900 * 1.10) + 16 * q - 8; R = min(R, math.sqrt(max(1, 1080 ** 2 - (abs(y) + 40) ** 2)) - 24); return np.array([math.sin(a) * R, y, math.cos(a) * R])
            if q and k % 2: continue
            for i in range(n):
                p, e = at(i), at(i + 1); c = (p + e) / 2; o = np.array([c[0], 0, c[2]]); r = np.linalg.norm(o); o = o / max(r, 1); a = math.atan2(o[0], o[2])
                if o[2] > (0.68 if y0 < 420 else 0.86) or np.linalg.norm(c) < 640 or c[1] < GROUND + 34 or np.linalg.norm(p - e) < 30: continue
                if abs(a + 1.75 + 0.05 * math.sin(k)) < 0.10 and abs(c[1] - 60) < 440: continue
                w.part = "thread of silk"; w.plate(c, W.unit(o - 0.0006 * c[1] * UP), W.unit(e - p), (38, 26, np.linalg.norm(e - p) * 0.99), W.BLUE if q == 0 and (k * 3 + i // 4) % 9 else (JADE if q == 0 else (GOLD if (k // 2) % 2 else RUBY)))
    w.part = "slit of light"; [w.plate(np.array([math.sin(-1.75) * 915, 60 + 62 * j, math.cos(-1.75) * 915]), np.array([math.sin(-1.75), 0, math.cos(-1.75)]), UP, (34 + 60 * math.cos(j / 7.0 * 1.5), 18, 58), GOLD) for j in range(-6, 7)]


def shoe(w, c, d, k, t):
    s = np.cross(UP, d); w.part = "small shoe"; [(w.plate(c + s * 15 * v * k + UP * 9 * k + d * 12 * k, W.unit(UP + 0.3 * d), d, (18 * k, 12 * k, 42 * k), t), w.plate(c + s * 15 * v * k + UP * 13 * k - d * 24 * k, d, UP, (9 * k, 9 * k, 28 * k), t)) for v in (-1, 1)]


def clothes(w):
    m = 0
    for q, y in enumerate((-290, 10, 310)):
        n = 11
        for i in range(n):
            a = 0.98 + 0.30 * (q % 2) * 0.5 + (2 * math.pi - 1.96) * i / (n - 1); o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); R = 745 if abs(y) < 300 else 720; c = o * R + UP * y
            if o[2] > 0.60 or abs((a - 2 * math.pi) + 1.75) < 0.22: continue
            m += 1
            if m % 3 == 1:
                w.part = "clothes rail"; w.plate(c + UP * 96, o, s, (12, 12, 190), GOLD); w.part = "dress on a rail"
                for v in (-1, 0, 1): t = (RUBY, JADE, GOLD, W.BLUE)[(m + v) % 4]; p = c + s * 58 * v; [w.plate(p + UP * (58 - 44 * j), W.unit(o + 0.1 * v * s), s, (42, 13, (30, 26, 40, 52)[j]), t) for j in range(4)]
            elif m % 3 == 2: w.part = "shoe shelf"; w.plate(c - UP * 40, UP, s, (110, 20, 190), W.BLUE); w.plate(c + UP * 50, UP, s, (110, 20, 190), W.BLUE); [shoe(w, c + s * 56 * v + UP * (h + 10), -o, 1.0, (GOLD, RUBY, JADE)[(m + v + (h > 0)) % 3]) for v in (-1, 0, 1) for h in (-40, 50)]
            else: w.part = "hat box"; w.plate(c - UP * 40, UP, s, (120, 20, 170), JADE); [w.ring(c + UP * (6 + 62 * j), UP, 42 - 8 * j, 54, 24, 12, (RUBY, GOLD)[j]) for j in range(2)]
    for i in range(12): a = 1.05 + (2 * math.pi - 2.1) * i / 11; o = np.array([math.sin(a), 0, math.cos(a)]); shoe(w, o * (600 + 50 * (i % 2)) + UP * (GROUND + 24), W.unit(np.cross(UP, o) + 0.4 * o), 1.5, (GOLD, RUBY, JADE, W.BLUE)[i % 4])


def wing(w, root, s, u, f, k, name):
    w.part = name
    for h0, L, W0 in ((0.62, 5, 74), (0.10, 5, 72), (-0.55, 3, 66)):
        d = W.unit(s * math.cos(h0) + u * math.sin(h0))
        for j in range(L): r = (44 + 58 * j) * k; w.plate(root + d * r, W.unit(f + 0.12 * math.sin(j) * u), d, (W0 * (0.62 + 0.20 * j if j < 3 else 1.18 - 0.16 * (j - 3)) * k, 16, 55 * k), GOLD if j < L - 1 else RUBY)
    w.part = "spot on a wing"; [w.plate(root + W.unit(s * math.cos(h0) + u * math.sin(h0)) * r * k - f * 18, f, u, (30 * k, 14, 30 * k), JADE) for h0, r in ((0.62, 218), (0.10, 218))]


def front(w):
    c = np.array([-330.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "butterfly"; [w.ring(c + UP * (30 + 42 * j), UP, (26, 34, 36, 40, 34)[j], 41, 24, (9, 10, 10, 11, 10)[j], W.BLUE if j % 2 else RUBY) for j in range(5)]; w.part = "head of the butterfly"; w.ring(c + UP * 262, UP, 28, 48, 26, 11, W.BLUE); w.part = "feeler of the butterfly"; [w.rod([c + UP * 290 + s * 14 * v, c + UP * 350 + s * 40 * v + f * 10, c + UP * 384 + s * 84 * v + f * 14], 10, 10, 38, GOLD) for v in (-1, 1)]; [w.plate(c + UP * 392 + s * 98 * v + f * 14, f, UP, (18, 18, 20), GOLD) for v in (-1, 1)]
    wing(w, c - f * 50 + UP * 170 - s * 30, -s, UP, f, 0.92, "wing that she has on"); w.part = "arm of the butterfly"; w.rod([c + s * 48 + UP * 206, c + s * 100 + f * 20 + UP * 170, c + s * 78 + f * 44 + UP * 226], 14, 14, 44, RUBY)
    k = np.array([395.0, GROUND + 24, 640.0]); w.part = "chair"; w.plate(k + UP * 96, UP, X, (126, 20, 126), W.BLUE); [w.rod([k + X * 52 * u + Z * 52 * v, k + X * 52 * u + Z * 52 * v + UP * 84], 16, 16, 42, W.BLUE) for u in (-1, 1) for v in (-1, 1)]; [w.rod([k + X * 52 * u - Z * 58 + UP * 108, k + X * 52 * u - Z * 58 + UP * 268], 16, 16, 50, W.BLUE) for u in (-1, 1)]; wing(w, k + UP * 150 - X * 118 + Z * 6, W.unit(X + 0.15 * UP), UP, -Z, 0.92, "wing over the chair")
    b = np.array([75.0, GROUND + 24, 735.0]); w.part = "powder puff"; w.ring(b + UP * 14, UP, 38, 26, 24, 13, GOLD); w.part = "fluff"; w.ring(b + UP * 44, UP, 26, 26, 30, 11, RUBY); w.plate(b + UP * 72, UP, X, (20, 22, 20), JADE)
    w.part = "floor of the cocoon"; ground(w, lambda m, q: RUBY if (m * 2 + q) % 6 == 0 else W.BLUE)


def build(w):
    mirror(w)
    front(w)
    clothes(w)
    silk(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bulb of the mirror", "frame of the mirror", "shine on the mirror", "side of the mirror", "spot on a wing", "head of the butterfly", "butterfly", "feeler of the butterfly", "wing that she has on", "arm of the butterfly", "wing over the chair", "chair", "powder puff", "fluff", "small shoe", "shoe shelf", "dress on a rail", "clothes rail", "hat box", "slit of light", "thread of silk", "floor of the cocoon")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Peel", "membrane": "Tendrils", "cytoplasm": ("Butterfly", "layers"), "sky": "Hehasntgotalicence"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Bee", "element": "Time", "count": 4},
    {"species": "Cicada", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
