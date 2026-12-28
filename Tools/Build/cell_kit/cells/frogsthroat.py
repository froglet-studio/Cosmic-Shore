"""The inside of a giant's throat, just past the tongue, during surgery hours."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "frogsthroat"
SEED = 6118
NAME = "It Pays Its Rent on a Friday"
DESCRIPTION = "The core is the frog. He has got a frog in it. He said so himself, at the desk, in a very small voice, and Dr Quill and Dr Quill have come in with a ladder. They have got the good lamp. They were going to be ever so firm. But it has got curtains. It has got a mat out, and a bell, and it came to the door in its slippers, and it said, oh, are you from the council. It has lived here for eleven years. It is a lovely position. It is warm, and there is the soup. It is very quiet as a tenant, it says, it only does the one croak, first thing, and he goes a-hem, and that is them for the day. They are company. And the thing is that he is in a singing competition, on Saturday. He wants to do the high one. He has got a new shirt. So Dr Quill looked at Dr Quill, and they went out to the teeth and they had a talk. They have told him to take it with honey. They have not said who for. And the frog has gone in and got its music out, and moved the lamp a bit, because it knows that song. It does the low part."
ORIGIN = {
    "maker": "a frog",
    "today": "that lives in a giant's throat",
    "needs": "a very large round frog with a wide mouth and two big eyes on the top, arches of a throat that close in all round one behind the other, big teeth at the front above and below, a long tongue for a floor, lace curtains on both sides, a thing that hangs down with a bell on it, a ladder with a small doctor on it, a doctor seen from behind with a lamp on their head, a bag, music on a stand, a jar of honey, two slippers",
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


def frog(w):
    w.part = "mouth of the frog"; [on(w, x, -0.16 + 0.42 * x * x, math.atan2(0.84 * x, 1), (44, 34, 46), GOLD, 514) for x in np.linspace(-0.80, 0.80, 19)]
    w.part = "nose of the frog"; [on(w, 0.10 * v, 0.14, 0.0, (30, 32, 26), RUBY, 514) for v in (-1, 1)]
    w.part = "eye of the frog"
    for v in (-1, 1):
        c = np.array([v * 278, 482.0, 200.0]); f = W.unit(np.array([v * 0.12, 0.05, 1.0])); s = np.cross(UP, f); w.plate(c + f * 116, f, UP, (52, 26, 118), RUBY); [w.plate(c + f * 100 + (s * math.cos(h) + UP * math.sin(h)) * 74, W.unit(f + 0.5 * (s * math.cos(h) + UP * math.sin(h))), -s * math.sin(h) + UP * math.cos(h), (44, 24, 56), GOLD) for h in np.arange(8) * math.pi / 4]; w.part = "lid of the eye"; [w.ring(c + f * 44 * j, f, (118, 124, 104)[j + 1], 43, 30, 16, JADE) for j in (-1, 0, 1)]; w.part = "eye of the frog"
    w.part = "spot of the frog"; [on(w, x, y, a, (62, 30, 74), W.BLUE, 508) for x, y, a in ((0.74, 0.30, 0.1), (-0.74, 0.30, 0.4), (0.0, 0.74, 0.0), (0.88, 0.10, 0.4), (-0.88, 0.10, 0.2))]
    w.part = "side of the frog"; shell(w, lambda d: JADE if d[1] > -0.22 else W.BLUE, 27, 474.0, 56)
    w.part = "foot of the frog"; [[w.rod([np.array([v * 330, GROUND + 44, 440.0]), np.array([v * 330 + 74 * k, GROUND + 40, 560.0 - 14 * abs(k)])], 34, 24, 60, JADE), w.plate(np.array([v * 330 + 78 * k, GROUND + 40, 588.0 - 14 * abs(k)]), UP, Z, (44, 28, 40), GOLD)] for v in (-1, 1) for k in (-1, 0, 1)]


def throat(w):
    H = 13
    for k in range(H):
        z = 560 - 112 * k; M = math.sqrt(1078 ** 2 - (abs(z) + 60) ** 2) - 34; big = k % 2 == 0; R = min(M, 860 - 14 * k) - (44 if big else 0); n = max(12, int(2 * math.pi * R / 92))
        for i in range(n):
            h = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.cos(h), math.sin(h), 0]); s = np.array([-math.sin(h), math.cos(h), 0]); p = o * (R + 34 * math.cos(2 * h) * (z < 400)) + Z * z
            if p[1] < GROUND + 40 or np.linalg.norm(p) < 640 or np.linalg.norm(p) > 1090: continue
            w.part = "arch of the throat"; w.plate(p, W.unit(o + 0.1 * math.sin(i * 2 + k) * Z), Z, (2 * math.pi * R / n * 0.94, 58 if big else 34, 100), (RUBY, W.BLUE, RUBY, GOLD)[i % 4] if big else (JADE if (i * 5 + k * 3) % 13 == 0 else W.BLUE))
    w.part = "back of the throat"
    for x in range(-4, 5):
        for y in range(-3, 6):
            p = np.array([x * 118.0 + 40 * (y % 2), y * 108.0, -835.0]); (math.hypot(p[0], p[1]) < 560 and np.linalg.norm(p) < 1040 and p[1] > GROUND + 60) and w.plate(p, Z, X, (98, 36, 104), (GOLD, JADE)[x % 2] if (x + y) % 3 == 0 else W.BLUE)
    w.part = "big tooth"
    for i in range(-5, 6):
        x = i * 128; z = 690 - 0.00085 * x * x; [w.plate(np.array([x, y + (0.00040 * x * x) * v, z - abs(y) * 0.10]), W.unit(Z + 0.0009 * x * X), X, (L, 60, 112), W.BLUE if i % 4 else JADE) for y, v, L in ((640, -1, 170),) if np.linalg.norm([abs(x) + 50, y + 70, z]) < 1110]
        if abs(i) > 3: w.plate(np.array([x * 1.0, GROUND + 100, z - 60]), W.unit(Z + 0.0009 * x * X), X, (140, 60, 108), W.BLUE)
    w.part = "thing that hangs down"; [w.ring(np.array([0, 880 - 52 * j, 330.0]), UP, (54, 46, 44, 58, 66, 46)[j], 51, 28, 13, GOLD if j < 5 else RUBY) for j in range(6)]


def flat(w):
    for v in (-1, 1):
        w.part = "lace curtain"
        for j in range(9):
            for k in range(8): x = v * (596 + 21 * j); y = 330 - 78 * k - 14 * (j % 2); q = np.array([x, y, 210.0 + 24 * (j % 2)]); (np.linalg.norm(q) > 580 and (j + k) % 5) and w.plate(q, W.unit(Z + 0.5 * (-1) ** j * X), UP, (19, 10, 64), W.BLUE if k < 7 else GOLD)
        w.part = "curtain rail"; w.rod([np.array([v * 560, 400, 222.0]), np.array([v * 800, 400, 222.0])], 18, 18, 60, GOLD)
    w.part = "ladder"; a = np.array([-560.0, GROUND + 30, 430]); b = np.array([-420.0, 160.0, 430]); s = Z; [w.rod([a + s * 34 * v, b + s * 34 * v], 16, 16, 70, GOLD) for v in (-1, 1)]; [w.plate(a + (b - a) * (j + 0.5) / 14, W.unit(b - a), s, (12, 12, 52), GOLD) for j in range(14)]; w.part = "small doctor"; c = np.array([-500.0, -40, 500.0]); walker(w, c, W.unit(X * 0.8 - Z * 0.4), 0.72, W.BLUE, JADE, None, (120, 60), "small doctor")
    for i in range(12):
        a = 1.05 + (2 * math.pi - 2.1) * i / 11; o = np.array([math.sin(a), 0, math.cos(a)]); g = o * 640 + UP * (GROUND + 24); w.part = "jar of honey" if i % 3 == 0 else "small pot"; [w.ring(g + UP * (20 + 32 * j), UP, 24 - 4 * (j == 2), 31, 17, 9, (GOLD if i % 3 == 0 else JADE) if j < 2 else W.BLUE) for j in range(3)]; (i % 3) and [w.rod([g + UP * 90, g + UP * 140 + X * 30 * v, g + UP * 168 + X * 62 * v], 11, 11, 36, JADE if v else GOLD) for v in (-1, 0, 1)]


def front(w):
    c = np.array([-345.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); walker(w, c, f, 1.45, W.BLUE, GOLD, None, (100, -20), "doctor"); w.part = "lamp of the doctor"; w.ring(c + UP * 306, UP, 58, 16, 13, 13, RUBY); w.ring(c + UP * 326 + f * 64, f, 18, 26, 22, 9, GOLD); w.part = "doctor's bag"; p = c - s * 132 + UP * 58; w.plate(p, s, UP, (110, 62, 78), RUBY); w.rod([p + UP * 40 - f * 26, p + UP * 74 - f * 16, p + UP * 74 + f * 16, p + UP * 40 + f * 26], 12, 12, 32, GOLD)
    k = np.array([385.0, GROUND + 24, 650.0]); q = W.unit(Z + 0.45 * UP); u = W.unit(np.cross(q, X)); u = u if u[1] > 0 else -u; w.part = "music"; [w.plate(k + UP * 236 + X * x + u * y + q * 18, q, X, (13, 13, 150), RUBY) for x in (-82, 82) for y in (-46, -16, 14, 44)]; [w.plate(k + UP * 236 + X * x + u * y + q * 28, q, X, (24, 12, 28), GOLD) for x, y in ((-130, -30), (-90, 0), (-50, 30), (40, 14), (84, -16), (126, 44))]; [w.plate(k + UP * 236 + X * 86 * v, W.unit(q + 0.12 * v * X), X, (170, 14, 166), W.BLUE) for v in (-1, 1)]; w.part = "music stand"; w.rod([k + UP * 14, k + UP * 170], 18, 18, 50, GOLD); [w.rod([k + UP * 50, k + UP * 6 + np.array([math.cos(h), 0, math.sin(h)]) * 80], 14, 14, 44, GOLD) for h in (0.4, 2.5, 4.6)]
    b = np.array([75.0, GROUND + 24, 735.0]); w.part = "slipper"; [(w.plate(b + X * 36 * v + UP * 8, UP, Z, (42, 14, 104), GOLD), w.plate(b + X * 36 * v + UP * 28 - Z * 24, UP, Z, (46, 24, 52), JADE)) for v in (-1, 1)]
    w.part = "tongue"; ground(w, lambda m, q: RUBY if (m + q) % 3 == 0 else W.BLUE)


def build(w):
    frog(w)
    front(w)
    flat(w)
    throat(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "mouth of the frog", "nose of the frog", "eye of the frog", "lid of the eye", "spot of the frog", "side of the frog", "foot of the frog", "lamp of the doctor", "head of a doctor", "doctor", "leg of a doctor", "arm of a doctor", "doctor's bag", "music", "music stand", "slipper", "head of a small doctor", "small doctor", "leg of a small doctor", "arm of a small doctor", "ladder", "lace curtain", "curtain rail", "jar of honey", "small pot", "thing that hangs down", "big tooth", "arch of the throat", "back of the throat", "tongue")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bronchi", "membrane": "Frogs", "cytoplasm": ("Tadpole", "streams"), "sky": "Tissue"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Dragonfly", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Cicada", "element": "Space", "count": 4},
]
HIVES = []
