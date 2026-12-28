"""The dentist's waiting room, on the shelf across from the big tank."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import Big, ball, eye, floor, limb, loose, seen, line, Big

KEY = "notallowedin"
SEED = 5613
NAME = "He Is Not Allowed In the Big Tank Any More"
DESCRIPTION = "There used to be nine of them, and then there was an incident with the angelfish, and now there are eight of them and there is him. The core is him. He has got a bowl of his own, on a shelf of his own, with a note stuck to the glass that says why, and from here he can see straight into the big tank, with the weed and the castle and everybody having a nice time. He does not think that it was fair. Kevin started it. Kevin always starts it, and then he turns side on and looks innocent, and that is the end of that. A boy with a toothache has been staring at him for ten minutes, and it has done them both some good. Every so often one of them swims right up to the wall of the tank and looks across at him for a long time, and neither of them says anything about it."
ORIGIN = {
    "maker": "the fish in the small bowl",
    "today": "who says that Kevin started it",
    "needs": "a huge sad goldfish with scales and fins in a glass bowl with bubbles, a note stuck to the glass that says he bites, a boy with a bandage tied round his jaw, a dentist with a round mirror on a headband, a long tank behind with a castle, weed, seven fish looking out and one angelfish side on, lamps and a floor of tiles",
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


def him(w):
    w.part = "note on the glass"; c = np.array([0.0, -345.0, 560.0]); n = W.unit(np.array([0, 0.18, 1.0])); v = W.unit(UP - n * n[1]); w.plate(c - n * 16, n, X, (190, 10, 290), W.BLUE)
    write_(w, "HE", c + v * 42, n, v, 9.6, 12, RUBY); write_(w, "BITES", c - v * 42, n, v, 9.0, 12, RUBY)
    for e in (-1, 1): w.plate(c + X * 142 * e + v * 90 + n * 6, n, W.unit(X * e + UP), (22, 8, 58), GOLD)
    w.part = "eye of the fish"
    for e in (-1, 1):
        disc(w, 0.50 * e, 0.16, ((16, 32, RUBY),), 536); disc(w, 0.50 * e, 0.16, ((112, 26, JADE), (82, 32, W.BLUE), (52, 32, W.BLUE)), 512)
        w.part = "eyelid of the fish"; lay(w, [(0.50 * e + 0.27 * t, 0.34 + 0.05 * (1 - t * t) - 0.10 * t * e) for t in np.linspace(-1, 1, 9)], 36, RUBY, 556); w.part = "eye of the fish"
    w.part = "mouth of the fish"
    for k, (a, b, t) in enumerate(((0.20, 28, RUBY), (0.13, 24, RUBY))): lay(w, [(a * math.cos(q), -0.26 + a * 0.62 * math.sin(q) - 0.05 * math.cos(q) ** 2) for q in np.linspace(0, 2 * math.pi, 17)], b, t, 520 + 14 * k)
    w.part = "scale of the fish"
    for d in W.fibonacci(230):
        x, y = math.atan2(d[0], d[2]), math.asin(d[1])
        if d[2] > 0.55 and abs(x) < 0.95 and -0.55 < y < 0.45: continue
        s = W.unit(np.cross(UP, d)); u = np.cross(d, s)
        for q in range(5): a = math.pi * (1.1 + 0.8 * q / 4); o = s * math.cos(a) + u * math.sin(a); w.plate(W.unit(d * 500 + o * 32) * 503, d, W.unit(s * -math.sin(a) + u * math.cos(a)), (10, 12, 21), RUBY)
    w.part = "the fish himself"; shell(w, lambda d: W.BLUE if d[1] < -0.62 else GOLD)
    w.part = "fin of the fish"
    for e in (-1, 1):
        for q in range(9):
            a = -0.55 + 0.17 * q; o = W.unit(X * e * math.cos(a) + UP * math.sin(a) + Z * 0.15); b = X * e * 480 - UP * 60 + UP * 14 * (q - 4)
            P = [b + o * r for r in (30, 90, 150, 200 - 8 * abs(q - 4))]; w.rod(P, 15 + 2 * (q % 2), 11, 54, RUBY if q % 2 else GOLD, normal=Z)
    for q in range(13):
        a = (q - 6) * 0.10; o = W.unit(UP + X * math.sin(a) - Z * 0.5 + X * 0.1); w.rod([o * 505, o * 575, o * (680 - 6 * abs(q - 6))], 26, 11, 50, RUBY if q % 2 else GOLD, normal=Z)


def bowl(w):
    w.part = "glass of the bowl"
    for m in range(16):
        a = 2 * math.pi * (m + 0.5) / 16; d = np.array([math.cos(a), 0, math.sin(a)])
        if d[2] > 0.6: continue
        w.rod([d * 715 * math.sin(v) - UP * 715 * math.cos(v) for v in np.linspace(0.65, 2.35, 18)], 12, 10, 52, JADE, normal=d)
    w.part = "rim of the bowl"; w.ring(UP * 505, UP, 520, 22, 30, 60, JADE); w.ring(UP * 540, UP, 540, 20, 20, 60, W.BLUE); w.ring(UP * -566, UP, 440, 22, 26, 50, JADE)
    w.part = "bubble"; r = np.random.default_rng(12)
    for q in range(26):
        a = r.uniform(0, 2 * math.pi); R = r.uniform(560, 640); c = np.array([R * math.cos(a), r.uniform(-330, 430), R * math.sin(a)]); k = r.uniform(12, 24)
        if c[2] > 340 or np.linalg.norm(c) > 1000: continue
        w.ring(c, W.unit(Z - c * 0.0004), k, 9, 8, 9, W.BLUE)


def fish(w, c, n, k, t, belly, name, side=1, tall=1.0):
    """A fish c in the tank, seen from its side with n towards us; side is the way it goes."""
    n = W.unit(n); s = W.unit(np.cross(UP, n)) * side; w.part = name
    w.ring(c + (s * 34 + UP * 6) * k + n * 14, n, 9 * k, 8, 6 * k, 8, W.BLUE)
    for m, h in enumerate((22, 40, 50, 48, 38, 24)): w.plate(c + s * (46 - 18 * m) * k, n, UP, (16 * k, 14, h * k), belly if m % 2 else t)
    for e in (-1, 1):
        w.plate(c + (s * -66 + UP * 15 * e) * k, n, W.unit(-s + UP * 0.9 * e), (17 * k, 11, 44 * k), t); w.plate(c + (s * -4 + UP * 34 * e * tall) * k, n, W.unit(UP * e - s * 0.5), (18 * k, 10, 30 * k * tall ** 1.6), belly)


def tank(w):
    w.part = "castle in the tank"; o = np.array([330.0, 0, -830.0]); n = W.unit(np.array([-0.35, 0, 1]))
    for x, H, r in ((-90, 4, 42), (0, 6, 52), (95, 3, 40)):
        for m in range(H): w.ring(o + X * x + UP * (-300 + 62 * m), UP, r, 58, 15, 10, GOLD)
        for m in range(3): w.ring(o + X * x + UP * (-300 + 62 * H + 30 * m - 12), UP, r + 8 - 18 * m, 28, 14, 10 - 2 * m, RUBY)
    for q, (a, y, k, sd) in enumerate(((1.08, 60, 1.35, 1), (1.17, 250, 1.2, -1), (1.24, 0, 1.5, 1), (1.36, 230, 1.2, 1), (1.64, 260, 1.25, -1), (1.86, 220, 1.35, -1), (1.94, 10, 1.4, 1))):
        d = np.array([math.cos(a * math.pi), 0, math.sin(a * math.pi)]); fish(w, d * 820 + UP * y, -d, k * 1.25, (JADE, W.BLUE, RUBY)[q % 3], (W.BLUE, JADE, GOLD)[q % 3], "fish in the tank", sd)
    a = 1.80 * math.pi; d = np.array([math.cos(a), 0, math.sin(a)]); fish(w, d * 800 + UP * 40, -d, 1.9, GOLD, RUBY, "the angelfish", -1, 2.2)
    w.part = "weed in the tank"
    for q, p, n in back(850.0, 34, 1.0, 2.0):
        s = np.cross(UP, n); H = 5 + (q * 7) % 6; w.rod([p + UP * (-330 + 48 * m) + s * 20 * math.sin(m * 1.1 + q) for m in range(H)], 17, 11, 50, JADE, normal=n)
    w.part = "frame of the tank"
    for q, p, n in back(935.0, 36, 0.97, 2.03):
        for y, t in ((-375.0, RUBY), (-340.0, GOLD), (410.0, GOLD), (445.0, RUBY)): 
            if np.linalg.norm(p + UP * y) < 1045: w.plate(p + UP * y, n, UP, (81, 34, 32), t)
        w.part = "gravel in the tank"; w.plate(p * 0.92 - UP * 340, UP, n, (76, 26, 90), (W.BLUE, GOLD, JADE)[q % 3]); w.part = "frame of the tank"
        if q % 5 == 0: w.plate(p + UP * 35, n, UP, (22, 24, 704), GOLD)


def waiting(w):
    h = np.array([350.0, -190.0, 640.0]); f, s, u = look(w, h, (-0.30, 0.16, 0.94), 1.35, GOLD, JADE, "flat"); w.part = "bandage of the boy"
    w.ring(h - f * 4, f, 62, 26, 15, 18, W.BLUE); orb(w, h - u * 26 + s * 46 + f * 30, 26, 10, RUBY, 9)
    for e in (-1, 1): w.plate(h + u * 92 + s * 32 * e, f, W.unit(s * e + u * 0.7), (32, 14, 62), W.BLUE); w.plate(h + u * 84 + s * 12 * e, f, u, (15, 15, 22), RUBY)
    w.part = "boy with a toothache"; coat(w, h, 1.35, 8, RUBY, (42, 58, 62, 64, 64, 64, 64, 64), W.BLUE); arm(w, h, s, -1, f, 1.35, (90, -110, 30), (52, -40, 62), RUBY); arm(w, h, s, 1, f, 1.35, (90, -120, 30), (52, -190, 80), RUBY)
    h = np.array([-350.0, -150.0, 640.0]); f, s, u = look(w, h, (0.32, 0.10, 0.94), 1.3, GOLD, JADE, "none"); w.part = "mask of the dentist"
    for q in range(-2, 3): w.plate(h + (f * (54 - 3 * abs(q)) + s * 17 * q - u * 26) * 1.3, W.unit(f + s * 0.25 * q), u, (21, 11, 42), W.BLUE)
    w.part = "mirror of the dentist"; w.ring(h + (u * 36 + f * 12) * 1.3, u, 50, 17, 14, 16, RUBY); w.ring(h + (u * 46 + f * 50) * 1.3, W.unit(f + u * 0.3), 34, 13, 15, 13, GOLD); w.ring(h + (u * 46 + f * 50) * 1.3, W.unit(f + u * 0.3), 14, 13, 13, 7, W.BLUE)
    w.part = "dentist"; coat(w, h, 1.3, 9, JADE, (44, 66, 74, 76, 76, 78, 80, 82, 84), W.BLUE); g = arm(w, h, s, 1, f, 1.3, (100, -110, 30), (70, -100, 70), JADE); arm(w, h, s, -1, f, 1.3, (100, -120, 30), (60, -190, 70), JADE)
    w.part = "small mirror on a stick"; w.rod([g - UP * 40, g + UP * 84 + s * 10], 11, 11, 34, GOLD, normal=f); w.ring(g + UP * 108 + s * 14, f, 24, 11, 12, 10, W.BLUE)
    w.part = "floor of tiles"; ground(w, lambda m, q: (RUBY, W.BLUE)[(m + q) % 2])


def build(w):
    him(w)
    bowl(w)
    waiting(w)
    tank(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "note on the glass", "eye of the fish", "eyelid of the fish", "mouth of the fish", "scale of the fish", "the fish himself", "fin of the fish", "bandage of the boy", "boy with a toothache", "mask of the dentist", "mirror of the dentist", "dentist", "small mirror on a stick", "rim of the bowl", "glass of the bowl", "bubble", "castle in the tank", "the angelfish", "fish in the tank", "weed in the tank", "frame of the tank", "gravel in the tank", "floor of tiles")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rootball", "membrane": "Veins", "cytoplasm": ("Drop", "clumps"), "sky": "Sayinggrace"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Morel", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Mass"), ("Harvestman", "Time"), ("Firefly", "Charge"), ("Silkmoth", "Space"))]
HIVES = []
