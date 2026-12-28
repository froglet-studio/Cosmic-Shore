"""A very small office in a cave at the back of a quarry, with a table for two."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "fossildating"
SEED = 6411
NAME = "He Has Taken Off Fifteen Million Years"
DESCRIPTION = "The core is Derek. He is an ammonite. He is a hundred and ninety million, and he has put a hundred and seventy five. They all do that. Miss Pocock has the cards up on the walls, and she started it when the quarry shut. You would not believe how shy they are. They have been lying next to the same person since there were dinosaurs, and nobody has ever introduced them, and they have not liked to say anything. So there is a form. It says, what do you like, and he has put, the sea. They have all put the sea. It says, what do you not like, and he has put, mud, and then he has gone on about the mud for two pages. And she has found him somebody. She is a trilobite. She is a good deal older than him, and she has put that she does not mind if he does not. He asked what she looked like. And Miss Pocock said, well, you know a woodlouse, and he said, oh. But he has come. He has had himself polished. They have been sitting there for ten minutes, with the candle, and neither of them can think of a single thing. And Miss Pocock has gone and stood behind the filing. And then he says, do you remember when it was warm. And she puts down her menu, and she says, oh, I do. That was at half past seven. They have been asked twice now if they would like the lights on."
ORIGIN = {
    "maker": "an ammonite, curled up, with his arms out",
    "today": "an office in a cave where fossils are introduced to one another",
    "needs": "a very large round picture of an ammonite, cards with ammonites and trilobites and hearts in rows all the way round, a lady from behind with a card, a trilobite sitting at a small round table with a candle on it, a filing cabinet, a rose",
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


def ammonite(w):
    b = 0.0; n = 0
    while b < 10.2:
        rho = 0.49 * math.exp(-0.165 * b); wide = 0.60 * rho; step = max(0.036, 0.16 * rho); a = -0.55 + b; x, y = rho * math.cos(a), rho * math.sin(a); m = 3 if wide > 0.19 else 2 if wide > 0.09 else 1; T = GOLD if n % 3 else RUBY; w.part = "shell of the ammonite" if n % 3 else "rib of the ammonite"
        for i in range(m):
            q = rho + wide * ((i + 0.5) / m - 0.5); on(w, q * math.cos(a), q * math.sin(a), a + math.pi / 2, (wide / m * 445, 34 + (8 if n % 3 == 0 else 0), step * 0.88 * 460 * (q / rho)), T, 503)
        b += step / rho; n += 1
    w.part = "rib of the ammonite"; [on(w, 0.028 * math.cos(q), 0.028 * math.sin(q), q, (24, 40, 24), RUBY, 503) for q in (0.4, 2.5, 4.6)]; a = -0.55; w.part = "arm of the ammonite"
    for i in range(6):
        q = 0.49 + 0.30 * ((i + 0.5) / 6 - 0.5); x, y = q * math.cos(a), q * math.sin(a); t = a - math.pi / 2 + 0.16 * (i - 2.5)
        for j in range(3): d = 0.075 + 0.085 * j; u = t + 0.18 * j * math.sin(2 * i); X1, Y1 = x + d * math.cos(u), y + d * math.sin(u); on(w, X1, Y1, u, (16, 30, 36), JADE, 503) if math.hypot(X1, Y1) < 0.79 else None
    w.part = "eye of the ammonite"; on(w, 0.49 * math.cos(a + 0.12), 0.49 * math.sin(a + 0.12), a, (38, 14, 38), JADE, 531)
    w.part = "ring round the ammonite"; [on(w, 0.86 * math.cos(b), 0.86 * math.sin(b), b + math.pi / 2, (32, 40, 60), JADE if i % 2 else GOLD, 501) for i, b in enumerate(np.arange(38) * math.tau / 38)]
    w.part = "stone behind the ammonite"; shell(w, lambda d: W.BLUE, 27, 474.0, 56)


def card(w, a, y, k):
    r = math.sqrt(1002.0 ** 2 - (y + 100 if y > 0 else y) ** 2); o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o); c = o * r + UP * y; P = lambda x, z, d=0.0: c + g * x + UP * z - o * d; kind = k % 3; T, S = ((GOLD, RUBY), (RUBY, GOLD), (JADE, GOLD))[(k // 3 + k) % 3]
    if kind == 0:
        w.part = "ammonite on a card"
        for i in range(12): b = 0.62 * i; q = 34 * math.exp(-0.17 * b); w.plate(P(q * math.cos(b), 48 + q * math.sin(b)), o, -g * math.sin(b) + UP * math.cos(b), (max(9, 0.62 * q), 16, max(8, 0.56 * q)), T if i % 2 else S)
    elif kind == 1:
        w.part = "trilobite on a card"; w.plate(P(0, 80), o, g, (18, 18, 46), T); w.plate(P(0, 93), o, g, (8, 18, 30), T); [w.plate(P(13 * v, 82, 13), o, UP, (9, 8, 9), S) for v in (-1, 1)]
        for j in range(5): [w.plate(P((14 - 1.2 * j) * v, 64 - 11 * j), o, W.unit(g * v - UP * 0.35), (8.5, 15, 24 - 3 * j), T) for v in (-1, 1)]; w.plate(P(0, 64 - 11 * j, 4), o, g, (8.5, 15, 8), S)
    else:
        w.part = "heart on a card"
        for j, row in enumerate(("HH.HH", "HHHHH", "HHHHH", ".HHH.", "..H..")):
            [w.plate(P((i - 2) * 13, 76 - 13 * j), o, UP, (12, 15, 12), RUBY if (k // 3) % 2 else GOLD) for i, ch in enumerate(row) if ch == "H"]


def cave(w):
    for q, y in enumerate((-396, -264, -132, 0, 132, 264, 396, 528)):
        r = math.sqrt(1002.0 ** 2 - (y + 100 if y > 0 else y) ** 2); n = int(math.tau * r / 86)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n
            if math.cos(a) * r / 1002 < 0.51: card(w, a, y, i + q)
        m = int(math.tau * r / 92); w.part = "ledge for the cards"
        for i in range(m):
            a = math.tau * i / m
            if math.cos(a) * r / 1002 < 0.54: o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * (r - 4) + UP * (y - 3), UP, np.cross(UP, o), (50, 12, 86), W.BLUE)
    M, R = 27, 1078.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 8 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "rock of the cave"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), JADE if d[1] > 0.93 else W.BLUE)


def front(w):
    c = np.array([-350.0, GROUND + 24, 720.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); P = lambda x, y, d=0.0: c + s * x + UP * y + f * d; w.part = "shoe of Miss Pocock"; [w.plate(P(23 * v, 10, 6), UP, f, (27, 18, 48), RUBY) for v in (-1, 1)]; w.part = "leg of Miss Pocock"; [w.ring(P(23 * v, 33), UP, 11, 25, 18, 6, GOLD) for v in (-1, 1)]; w.part = "skirt of Miss Pocock"; [w.ring(P(0, 62 + 28 * j), UP, (54, 52, 46)[j], 27, 28, (12, 11, 10)[j], RUBY) for j in range(3)]; w.part = "jacket of Miss Pocock"; [w.ring(P(0, 146 + 27 * j), UP, (48, 41)[j], 26, 28, (10, 9)[j], JADE) for j in range(2)]; w.part = "head of Miss Pocock"; [w.ring(P(0, 209 + 23 * j), UP, 28, 22, 24, 8, GOLD if j == 0 else RUBY) for j in range(2)]; w.part = "hair of Miss Pocock"; [w.plate(P(0, 212 + 16 * j, -47), f, s, (14, 14, 50 - 8 * j), RUBY) for j in range(3)]; w.plate(P(0, 250), UP, s, (40, 12, 40), RUBY); w.part = "bow of Miss Pocock"; [w.plate(P(15 * v, 226, -60), f, W.unit(s + UP * 0.4 * v), (15, 9, 24), GOLD) for v in (-1, 1)]
    w.part = "arm of Miss Pocock"; w.rod([P(-54, 168), P(-98, 160, 20), P(-124, 188, 58)], 19, 19, 30, JADE); w.rod([P(54, 168), P(76, 132), P(72, 100, 12)], 19, 19, 29, JADE); w.part = "card of Miss Pocock"; w.plate(P(-132, 224, 72), f, UP, (44, 7, 54), GOLD); w.plate(P(-132, 224, 62), f, UP, (18, 6, 18), RUBY)
    p = np.array([405.0, GROUND + 24, 640.0]); w.part = "chair of the trilobite"; w.plate(p + UP * 48, UP, X, (70, 13, 76), RUBY); [w.rod([p + X * 32 * v + Z * 30 * u + UP * 3, p + X * 32 * v + Z * 30 * u + UP * 40], 11, 11, 34, RUBY) for v in (-1, 1) for u in (-1, 1)]; w.part = "tail of the trilobite"; w.plate(p + UP * 66 + Z * 12, W.unit(Z + UP * 0.25), X, (22, 22, 46), GOLD); w.part = "side of the trilobite"; [w.plate(p + X * 34 * v + UP * (88 + 22 * j) + Z * 6, Z, W.unit(X * v - UP * 0.35), (19, 24, 40 + 5 * j), GOLD if j % 2 else JADE) for v in (-1, 1) for j in range(5)]; w.part = "back of the trilobite"; [w.plate(p + UP * (90 + 22 * j) + Z * 10, Z, X, (19, 26, 24), RUBY) for j in range(5)]
    w.part = "head of the trilobite"; [w.plate(p + X * 25 * i + UP * (206 - 5 * abs(i)) + Z * 8, Z, UP, (23, 32, 34), GOLD) for i in (-2, -1, 0, 1, 2)]; w.plate(p + UP * 232 + Z * 8, Z, X, (15, 28, 78), GOLD); w.part = "eye of the trilobite"; [w.plate(p + X * 26 * v + UP * 212 + Z * 29, Z, UP, (18, 9, 20), JADE) for v in (-1, 1)]; w.part = "smile of the trilobite"; w.plate(p + UP * 194 + Z * 29, Z, X, (7, 9, 26), RUBY); w.part = "feeler of the trilobite"; [w.rod([p + X * 28 * v + UP * 244, p + X * 58 * v + UP * 270, p + X * 92 * v + UP * 268], 9, 9, 25, JADE) for v in (-1, 1)]
    q = np.array([235.0, GROUND + 24, 700.0]); w.part = "table for two"; [w.plate(q + X * 30 * i + Z * 30 * u + UP * 88, UP, X, (28, 10, 28), W.BLUE if (i + u) % 2 else GOLD) for i in (-1, 0, 1) for u in (-1, 0, 1)]; w.rod([q + UP * 14, q + UP * 78], 14, 14, 31, RUBY); w.plate(q + UP * 6, UP, X, (48, 11, 48), RUBY); w.part = "candle on the table"; w.rod([q + UP * 96 - X * 6, q + UP * 128 - X * 6], 11, 11, 15, JADE); w.part = "candle flame"; w.plate(q + UP * 143 - X * 6, Z, UP, (8, 8, 18), GOLD); w.part = "rose"; w.rod([q + X * 34 + UP * 96, q + X * 38 + UP * 120], 6, 6, 22, JADE); w.ring(q + X * 39 + UP * 133, UP, 8, 14, 9, 5, RUBY)
    q = np.array([-55.0, GROUND + 24, 755.0]); w.part = "filing cabinet"; [w.plate(q + UP * (17 + 30 * j), UP, X, (48, 26, 56), JADE if j == 1 else GOLD) for j in range(3)]; w.part = "handle of the cabinet"; [w.plate(q + UP * (17 + 30 * j) + Z * 29, Z, X, (6, 7, 22), RUBY) for j in range(3)]
    w.part = "floor of the office"; ground(w, lambda m, q: RUBY if (m * 3 + q) % 7 == 0 else GOLD if (m * 3 + q) % 7 == 3 else W.BLUE)


def build(w):
    ammonite(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the ammonite", "arm of the ammonite", "rib of the ammonite", "shell of the ammonite", "ring round the ammonite", "stone behind the ammonite", "card of Miss Pocock", "bow of Miss Pocock", "hair of Miss Pocock", "head of Miss Pocock", "arm of Miss Pocock", "shoe of Miss Pocock", "leg of Miss Pocock", "jacket of Miss Pocock", "skirt of Miss Pocock", "eye of the trilobite", "smile of the trilobite", "feeler of the trilobite", "head of the trilobite", "back of the trilobite", "side of the trilobite", "tail of the trilobite", "chair of the trilobite", "candle flame", "candle on the table", "rose", "table for two", "handle of the cabinet", "filing cabinet", "heart on a card", "trilobite on a card", "ammonite on a card", "ledge for the cards", "rock of the cave", "floor of the office")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Nautilus", "membrane": "Ammonites", "cytoplasm": ("Whelk", "rings"), "sky": "Hearth"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Penguin", "element": "Space", "count": 3},
]
HIVES = []
