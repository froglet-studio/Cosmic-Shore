"""The mole railway, eleven feet under a hill, with the quarter past eight just coming in."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "allstationshere"
SEED = 6305
NAME = "It Says That We Are Here"
DESCRIPTION = "The core is the sign. They got it off a man who had one over. Mr Bagnold dug the railway, he is a mole, he did it with his own two hands, and it has a hundred and thirty stations and it goes all the way round the hill. And he said that a station has got to have a sign. Moles do not see very well. They had one read to them, and it was HERE, and he said, that is exactly what you want to know. So they did a hundred and thirty of them. And it has been a great success. Nobody on that line has ever been lost. You get on, and it goes along for a bit, and you put your head out and you ask, and somebody says it is Here, and that is where you get off. They say it is a wonder how it always knows. And then there was a rabbit came down with a suitcase, on a Wednesday, and he said, a single, please, to There. Well, they had never been asked for it. They had a look on the map. Mr Bagnold took his hat off. And they have dug one, it was six weeks, it is right out at the end of the line, by the sea, and there is a sign up, THERE, it cost a bit extra for the T. The rabbit was the first one on. And when he got to it he had a look round, and he put his case down, and he said, oh, it is lovely here."
ORIGIN = {
    "maker": "the sign at the station",
    "today": "a railway that was dug by moles, where all of the stations are called Here",
    "needs": "a very large round sign that says HERE, station signs that say HERE all the way round a cave, trains with lit windows going round on rails, a mole from behind with a cap and a flag, a rabbit with long ears and a ticket, a suitcase with labels",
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


L3 = {"H": ("#.#", "#.#", "###", "#.#", "#.#"), "E": ("###", "#..", "##.", "#..", "###"), "R": ("##.", "#.#", "##.", "#.#", "#.#"), "T": ("###", ".#.", ".#.", ".#.", ".#.")}


def sign(w):
    Q = 0.064; w.part = "word on the big sign"; [on(w, (8.1 - 4.75 * m - i) * Q, (2 - j) * Q * 1.35, 0.0, (39, 24, 29.5), GOLD, 503) for m, c in enumerate("HERE") for j, r in enumerate(L3[c]) for i, ch in enumerate(r) if ch == "#"]
    w.part = "line on the big sign"; [on(w, (i - 7.5) * Q * (1.0 if v else 1.0) * (0.86), 0.36 * v, 0.0, (22, 25, 26), JADE, 503) for v in (-1, 1) for i in range(16)]
    w.part = "screw in the big sign"; [on(w, 0.60 * math.cos(a), 0.60 * math.sin(a), a + z, (12, 26, 40), GOLD, 505 + 8 * (z > 0)) for a in (math.pi / 2, -math.pi / 2) for z in (0, math.pi / 2)]
    w.part = "side of the big sign"; shell(w, lambda d: RUBY, 27, 474.0, 56)


def cave(w):
    M, R = 27, 1062.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 10 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "earth of the mole railway"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), (JADE if i % 2 else GOLD) if d[1] > 0.56 and (3 * i + 4 * k) % 3 == 0 else W.BLUE)
    for q, y in enumerate((-448, -212, 24, 260)):
        r = math.sqrt(985 ** 2 - (y + (170 if y > -120 else 0)) ** 2) - 56; n = int(2 * math.pi * r / 82); m = int(2 * math.pi * r / 126); t = (JADE, GOLD, RUBY, JADE)[q]
        for i in range(n):
            a = 2 * math.pi * i / n; o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o)
            if o[2] * r > 520: continue
            w.part = "platform"; w.plate(o * (r + 6) + UP * (y - 14), UP, g, (118, 18, 2 * math.pi * r / n * 0.94), W.BLUE if i % 2 else GOLD); w.part = "rail"; [w.plate(o * (r - 34 + 42 * z) + UP * (y + 1), UP, g, (9, 9, 2 * math.pi * (r - 34 + 42 * z) / n * 0.95), W.BLUE) for z in (0, 1)]
        for i in range(m):
            a = 2 * math.pi * (i + 0.5 * (q % 2)) / m; o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o); c = o * (r - 13) + UP * (y + 14); L = 2 * math.pi * r / m * 0.88
            if o[2] * r > 490: continue
            e = i % 9
            if e < 5:
                w.part = "carriage of a train"; w.plate(c - o * 27 + UP * 13, o, g, (22, 10, L), t); [w.plate(c - o * 27 + UP * 42 + g * L * (v - 1.5) / 3 * 0.96, o, UP, (9, 10, 32), t) for v in range(4)]; w.plate(c - o * 27 + UP * 66, o, g, (13, 10, L), t); w.plate(c + UP * 78, UP, g, (58, 10, L), t); w.part = "lit window of a train"; [w.plate(c - o * 21 + UP * 42 + g * L * (v - 1) / 3 * 0.96, o, UP, (L / 3 - 13, 6, 28), GOLD if t != GOLD else JADE) for v in range(3) if (i + v + q) % 4]
                w.part = "wheel of a train"; [w.plate(c - o * 30 - UP * 5 + g * L * 0.3 * v, o, UP, (15, 9, 13), W.BLUE) for v in (-1, 1)]
                if e in (0, 4): w.part = "lamp of a train"; w.plate(c - o * 6 + g * (L / 2 + 5) * (1 if e else -1) + UP * 26, g, UP, (16, 8, 16), W.BLUE)
    S = 15.5
    for q, y in enumerate((-338, -102, 134, 372)):
        r = math.sqrt(1022 ** 2 - (abs(y) + 40) ** 2) - 12; n = int(2 * math.pi * r / 372)
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (q % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o)
            if o[2] * r > 480: continue
            c = o * r + UP * (y + 6); t = (GOLD, JADE, RUBY)[(i + q) % 3]; w.part = "word on a station sign"; [w.plate(c - o * 12 + g * S * (5 * m + i2 - 8.5) + UP * S * (2 - j), o, UP, (S * 0.86, 13, S * 0.88), t) for m, ch in enumerate("HERE") for j, rr in enumerate(L3[ch]) for i2, z in enumerate(rr) if z == "#"]; w.part = "board of a station sign"; [w.plate(c + UP * 58 * v + g * (x - 1.5) * 72, o, g, (12, 13, 68), W.BLUE) for v in (-1, 1) for x in range(4)]


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "foot of Mr Bagnold"; [w.plate(c + s * 32 * v + f * 12 + UP * 12, UP, f, (36, 20, 58), GOLD) for v in (-1, 1)]; w.part = "coat of Mr Bagnold"; [w.ring(c + UP * (42 + 36 * j), UP, (70, 76, 74, 66, 52)[j], 35, 28, (15, 16, 16, 14, 11)[j], JADE) for j in range(5)]; w.part = "button of Mr Bagnold"; [w.plate(c - f * 93 + s * 18 * v + UP * 114, f, UP, (13, 10, 13), GOLD) for v in (-1, 1)]; w.part = "head of Mr Bagnold"; [w.ring(c + UP * (224 + 32 * j), UP, (43, 38)[j], 31, 28, (10, 9)[j], W.BLUE) for j in range(2)]
    w.part = "cap of Mr Bagnold"; w.ring(c + UP * 280, UP, 44, 16, 28, 10, RUBY); w.ring(c + UP * 298, UP, 55, 18, 30, 12, JADE); w.plate(c + UP * 304, UP, f, (70, 10, 70), JADE); w.part = "arm of Mr Bagnold"; w.rod([c + s * 62 + UP * 188, c + s * 108 + UP * 158, c + s * 116 + UP * 124 + f * 14], 26, 26, 36, JADE); w.rod([c - s * 62 + UP * 188, c - s * 112 + UP * 206 + f * 10, c - s * 128 + UP * 262 + f * 26], 26, 26, 36, JADE); w.part = "paw of Mr Bagnold"; [w.plate(c - s * (118 + 12 * i) + UP * (292 - 3 * i) + f * 30, f, UP, (10, 12, 30), GOLD) for i in range(3)]; [w.plate(c + s * (108 + 12 * i) + UP * 96 + f * 18, f, UP, (10, 12, 30), GOLD) for i in range(3)]
    w.part = "flag of Mr Bagnold"; e = c - s * 130 + f * 38; w.rod([e + UP * 262, e + UP * 398], 9, 9, 36, W.BLUE); [w.plate(e - s * (20 + 30 * i) + UP * (374 - 28 * j + 6 * math.sin(1.4 * i)), f, s, (26, 9, 28), GOLD) for i in range(3) for j in range(2)]
    p = np.array([395.0, GROUND + 24, 640.0]); w.part = "foot of the rabbit"; [w.plate(p + X * 34 * v + Z * 26 + UP * 13, UP, Z, (34, 24, 82), W.BLUE) for v in (-1, 1)]; w.part = "coat of the rabbit"; [w.ring(p + UP * (46 + 34 * j), UP, (70, 66, 58, 47)[j], 33, 28, (15, 14, 12, 10)[j], RUBY) for j in range(4)]; [w.plate(p + Z * (86 - 7 * j) + UP * (60 + 30 * j), Z, UP, (13, 10, 13), GOLD) for j in range(3)]; w.part = "scarf of the rabbit"; w.ring(p + UP * 172, UP, 42, 17, 26, 10, GOLD); w.part = "head of the rabbit"; [w.ring(p + UP * (198 + 31 * j), UP, (43, 38)[j], 30, 28, (10, 9)[j], W.BLUE) for j in range(2)]; w.part = "nose of the rabbit"; w.plate(p + Z * 64 + UP * 200, Z, UP, (13, 11, 11), RUBY); w.part = "eye of the rabbit"; [w.plate(p + Z * 58 + X * 18 * v + UP * 226, Z, UP, (12, 10, 18), JADE) for v in (-1, 1)]
    w.part = "ear of the rabbit"; [w.rod([p + X * 18 * v + UP * 248, p + X * 28 * v + UP * 300, p + X * (34 if v < 0 else 66) * v + UP * (356 if v < 0 else 326)], 24, 13, 36, W.BLUE) for v in (-1, 1)]; [w.plate(p + X * 24 * v + Z * 13 + UP * 282, Z, W.unit(UP + X * 0.18 * v), (11, 7, 46), RUBY) for v in (-1, 1)]; w.part = "arm of the rabbit"; w.rod([p + X * 52 + UP * 156, p + X * 98 + UP * 128 + Z * 18, p + X * 104 + UP * 164 + Z * 52], 21, 21, 34, RUBY); w.rod([p - X * 52 + UP * 156, p - X * 94 + UP * 118, p - X * 96 + UP * 84 + Z * 10], 21, 21, 34, RUBY); w.part = "ticket of the rabbit"; w.plate(p + X * 104 + UP * 196 + Z * 62, Z, X, (28, 8, 50), GOLD)
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "suitcase"; [w.plate(q + Z * 22 * v + X * 32 * z + UP * 42, Z, X, (76, 10, 62), JADE) for v in (-1, 1) for z in (-1, 1)]; [w.plate(q + X * 68 * v + UP * 42, X, UP, (34, 10, 74), JADE) for v in (-1, 1)]; w.plate(q + UP * 84, UP, X, (44, 9, 128), JADE); w.rod([q + X * 22 + UP * 92, q + X * 18 + UP * 112, q - X * 18 + UP * 112, q - X * 22 + UP * 92], 9, 9, 26, GOLD); w.part = "label on the suitcase"; [w.plate(q + Z * 32 + X * x + UP * y, Z, W.unit(X + UP * z), (22, 7, 32), t) for x, y, z, t in ((-34, 54, 0.3, GOLD), (6, 30, -0.2, RUBY), (38, 56, 0.1, W.BLUE))]
    w.part = "floor of the mole railway"; ground(w, lambda m, q: GOLD if (m * 3 + q) % 8 == 0 else JADE if (m * 3 + q) % 8 == 4 else W.BLUE)


def build(w):
    sign(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "word on the big sign", "line on the big sign", "screw in the big sign", "side of the big sign", "flag of Mr Bagnold", "paw of Mr Bagnold", "cap of Mr Bagnold", "head of Mr Bagnold", "arm of Mr Bagnold", "button of Mr Bagnold", "coat of Mr Bagnold", "foot of Mr Bagnold", "ticket of the rabbit", "eye of the rabbit", "nose of the rabbit", "ear of the rabbit", "scarf of the rabbit", "head of the rabbit", "arm of the rabbit", "coat of the rabbit", "foot of the rabbit", "label on the suitcase", "suitcase", "word on a station sign", "board of a station sign", "lamp of a train", "lit window of a train", "wheel of a train", "carriage of a train", "rail", "platform", "earth of the mole railway", "floor of the mole railway")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Railway", "membrane": "Rails", "cytoplasm": ("Spark", "rings"), "sky": "Beacon"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
