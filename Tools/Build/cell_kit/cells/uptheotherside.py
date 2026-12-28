"""The inside of an iceberg, half way through turning over."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "uptheotherside"
SEED = 5681
NAME = "Everybody Up the Other Side"
DESCRIPTION = "The core is a bubble. It has got some air in it from before there was anybody. The iceberg has been melting away underneath since the spring, and it has got to the point where the bottom would rather be the top. It does not hurry. All the blue lines that used to lie flat have stood up on their ends. One penguin has a spirit level, and he said this would happen, and he has said so to each of them. They have got up without any fuss and have set off for the other side. They do it four or five times in a summer. The one at the back always takes the deckchair. The seal was asleep, and has woken up on the ceiling. In about ten minutes there will be a new top, all green and shiny, and nobody will ever have stood on it before, and they will all say how nice it is, and then somebody will ask where the fish has gone."
ORIGIN = {
    "maker": "a bubble of very old air",
    "today": "which has waited a long time to be let out",
    "needs": "a great pale bubble with smaller ones in it, bands of blue and clear ice standing on end, a line of penguins walking over the top of it with their bags, a deckchair and an umbrella, a penguin with a spirit level, a seal in a lifebelt holding on to his hat, cracks, falling lumps, icicles that point sideways and the sea coming up",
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


def bubble(w):
    r = np.random.default_rng(5); w.part = "small bubble in the bubble"; [disc(w, x, y, ((R, 14, W.BLUE), (R * 0.45, 12, GOLD)) if R > 40 else ((R, 13, W.BLUE),), 512) for x, y, R in ((-0.30, 0.30, 92), (0.34, 0.12, 58), (0.05, -0.28, 74), (-0.50, -0.22, 40), (0.46, -0.40, 46), (0.22, 0.58, 40), (-0.16, -0.66, 38), (-0.66, 0.24, 28), (0.70, -0.08, 26), (0.02, 0.10, 30), (-0.28, -0.44, 24))]
    w.part = "shine on the bubble"; lay(w, [(-0.72, 0.40), (-0.62, 0.56), (-0.48, 0.68), (-0.32, 0.77)], 30, GOLD, 512); lay(w, [(0.60, -0.62), (0.70, -0.48)], 22, GOLD, 512); w.part = "bubble of old air"; shell(w, lambda d: JADE if abs(math.sin(3.2 * (d[0] * 0.7 + d[1] * 0.7) + 0.5 * math.sin(4 * d[0]))) > 0.30 else RUBY, 25, 482.0, 60)


def penguin(w, c, up, go_, k, t=RUBY):
    s = np.cross(up, go_); s = s if s[2] > 0 else -s
    for y, R, H in ((14, 25, 26), (40, 33, 26), (66, 33, 26), (91, 26, 24)): n_ = max(9, int(R * k / 5)); [w.plate(c + up * y * k + (go_ * math.cos(a) + s * math.sin(a)) * R * k, go_ * math.cos(a) + s * math.sin(a), up, (2 * math.pi * R * k / n_ * 0.92, 14, H * k * 0.93), W.BLUE if math.cos(a) > 0.35 else t) for a in 2 * math.pi * (np.arange(n_) + 0.5) / n_]
    orb(w, c + up * 122 * k, 21 * k, int(12 * k), t, 11); w.ring(c + (up * 126 + s * 25 + go_ * 5) * k, s, 6.5 * k, 9, 5 * k, 7, W.BLUE); [w.plate(c + (up * 119 + go_ * (31 + 15 * m)) * k, up, go_, ((13 - 5 * m) * k, 9 * k, 15 * k), GOLD) for m in (0, 1)]; w.plate(c + (up * 62 + s * 41 - go_ * 7) * k, s, W.unit(up + go_ * 0.35), (17 * k, 9, 50 * k), t); [w.plate(c + (up * (1 + 6 * (e > 0)) + s * e * 15 + go_ * (4 + 20 * e)) * k, up, go_, (15 * k, 9, 26 * k), GOLD) for e in (-1, 1)]


def march(w):
    R = 560.0; Zp = 235.0; w.part = "way over the top"; A = np.linspace(-0.42, math.pi + 0.42, 46)
    for q, a in enumerate(A): g = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-math.sin(a), math.cos(a), 0]); [w.plate(g * (R - 14 + 10 * math.sin(q * 1.9 + v)) + Z * (Zp + 58 * v), g, t, (54, 26, 50), GOLD if (q + v) % 4 == 0 else W.BLUE) for v in (-1, 0, 1)]
    for i, a in enumerate(np.linspace(-0.10, math.pi - 0.02, 7)):
        g = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-math.sin(a), math.cos(a), 0]); up = W.unit(g + 0.12 * t); c = g * (R + 8) + Z * Zp; k = 1.95 if i != 5 else 1.25; w.part = "penguin on the way"; penguin(w, c, up, W.unit(t * 0.92 + Z * 0.38), k, RUBY if i % 3 else JADE); s = Z
        if i in (2, 6): w.part = "bag of a penguin"; b = c + s * 84 + g * 52 + t * 10; [w.plate(b + t * 24 * v, s, g, (22, 26, 38), GOLD) for v in (-0.5, 0.5)]; w.plate(b + g * 28, g, t, (9, 8, 30), W.BLUE)
        if i == 0: w.part = "deckchair"; b = c - t * 40 + g * 90 + s * 84; [w.plate(b + W.unit(g + t * 0.5) * 24 * v, s, W.unit(g + t * 0.5), (52, 10, 21), RUBY if v % 2 else W.BLUE) for v in (-1, 0, 1)]; w.rod([b - g * 56 - t * 30, b + g * 60 + t * 34], 11, 11, 60, GOLD, normal=s)
        if i == 4: w.part = "umbrella"; b = c + g * 96 * k + t * 70; w.rod([b, b + g * 150], 9, 9, 50, GOLD, normal=s); [w.ring(b + g * (150 - 20 * m), g, 24 + 26 * m, 21, 9, 8 + 5 * m, GOLD if m % 2 else RUBY) for m in range(3)]


def two(w):
    h = np.array([356.0, -190.0, 660.0]); f = W.unit(np.array([-0.38, 0.10, 0.92])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); s = W.unit(s + u * 0.10); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the first penguin"; [(w.ring(h + f * 60 + s * 34 * e + u * 20, f, 25, 16, 17, 12, W.BLUE), w.plate(h + f * 70 + s * 32 * e + u * 20, f, u, (13, 13, 17), JADE), w.plate(h + f * 66 + s * 35 * e + u * 52, f, W.unit(s - u * 0.3 * e), (12, 13, 40), GOLD)) for e in (-1, 1)]; w.part = "beak of the first penguin"; [w.ring(h + f * (72 + 24 * m) - u * (10 + 4 * m), f, 26 - 5 * m, 23, 14, 9 - m, GOLD) for m in range(4)]; w.part = "first penguin"; orb(w, h, 62, 30, RUBY, 14)
    for m in range(8):
        R = (58, 84, 100, 110, 114, 112, 102, 82)[m]; n_ = int(R / 4.7); [w.plate(h - UP * (76 + 30 * m) - g0 * 6 * m + (s * math.cos(a) + g0 * math.sin(a)) * R, W.unit(s * math.cos(a) + g0 * math.sin(a)), UP, (2 * math.pi * R / n_ * 0.93, 22, 28), (GOLD if m == 0 else W.BLUE) if math.sin(a) > 0.45 else RUBY) for a in 2 * math.pi * np.arange(n_) / n_]
    w.part = "flipper of the first penguin"; [w.rod([h - UP * 118 + s * e * 100, h - UP * 160 + s * e * 124 + g0 * 60, h - UP * 152 + s * e * 70 + g0 * 142], 40, 14, 44, RUBY, normal=UP) for e in (-1, 1)]; w.part = "spirit level"; c = h - UP * 128 + g0 * 160; v = W.unit(s + UP * 0.30); [w.plate(c + v * 42 * i, g0, v, (40, 22, 39), GOLD if i else JADE) for i in range(-2, 3)]; w.ring(c + v * 14 + g0 * 14, g0, 9, 10, 9, 7, W.BLUE)
    h = np.array([-356.0, -210.0, 660.0]); f = W.unit(np.array([0.36, 0.34, 0.87])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the seal"; [(w.ring(h + f * 62 + s * 40 * e + u * 26, f, 27, 16, 27, 14, JADE), w.ring(h + f * 72 + s * 38 * e + u * 32, f, 8, 14, 10, 6, W.BLUE)) for e in (-1, 1)]; w.part = "nose of the seal"; [w.ring(h + f * 78 - u * 18 + s * 24 * e, f, 25, 26, 17, 11, W.BLUE) for e in (-1, 1)]; w.ring(h + f * 94 + u * 6, f, 13, 14, 13, 7, JADE); [w.plate(h + f * 80 - u * (12 + 14 * j) + s * e * 76, W.unit(f + s * e * 0.3), W.unit(s * e - u * 0.2 * (j - 1)), (7, 8, 52), GOLD) for e in (-1, 1) for j in range(3)]; w.ring(h + f * 78 - u * 54, f, 13, 15, 12, 8, JADE)
    w.part = "seal"; orb(w, h, 74, 36, RUBY, 15); [w.ring(h - UP * (84 + 31 * m) - g0 * 7 * m, UP, (78, 96, 108, 114, 114, 106)[m], 28, 23, (17, 20, 22, 23, 23, 21)[m], RUBY) for m in range(6)]; w.part = "lifebelt"; c = h - UP * 178 - g0 * 14; [[w.plate(c + W.unit(s * math.cos(a) + g0 * math.sin(a)) * (146 + 30 * math.cos(b)) + UP * 30 * math.sin(b), W.unit(W.unit(s * math.cos(a) + g0 * math.sin(a)) * math.cos(b) + UP * math.sin(b)), W.unit(-s * math.sin(a) + g0 * math.cos(a)), (36, 13, 43), GOLD if q % 5 < 2 else W.BLUE) for b in (-0.9, 0.0, 0.9)] for q, a in enumerate(2 * math.pi * np.arange(23) / 23)]
    w.part = "flipper of the seal"; a = h - UP * 118 + s * 96; w.rod([a, a + s * 54 + UP * 50, a + s * 20 + UP * 150, h + u * 98 + s * 40], 38, 15, 44, RUBY, normal=g0); w.part = "hat of the seal"; [w.ring(h + u * (62 + 20 * m) + s * 6 * m, W.unit(u + s * 0.2), (74, 44, 42)[m], 13 if not m else 21, 32 if not m else 17, (20, 14, 13)[m], GOLD if m == 1 else JADE) for m in range(3)]


def ice(w):
    r = np.random.default_rng(11); ax = W.unit(np.array([0.80, 0.56, -0.20])); e1 = W.unit(np.cross(ax, Z)); e2 = np.cross(ax, e1); w.part = "band of ice"
    for m in range(23):
        hh = -880 + 80 * m; Rr = math.sqrt(max(0, 930 ** 2 - hh * hh)); n_ = max(6, int(2 * math.pi * Rr / 120)); t = (W.BLUE, JADE, W.BLUE, JADE)[m % 4]
        for q in range(n_):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n_; g = e1 * math.cos(a) + e2 * math.sin(a); jag = 42 * math.sin(a * 5 + 0.3 * m) + r.uniform(-14, 14); c = ax * hh + g * Rr; c = c * ((930 + jag) / 930)
            if c[2] > 120 or c[1] < -430 or (abs(math.sin(a * 1.5 + 0.16 * m)) < 0.10): continue
            w.plate(c, W.unit(c + g * 90 * math.sin(a * 7)), W.unit(-e1 * math.sin(a) + e2 * math.cos(a)), (76, 26, 2 * math.pi * Rr / n_ * 0.93), GOLD if m in (7, 16) else t)
    w.part = "sideways icicle"; [[w.ring(np.array([e * (840 - 52 * j), y - 0.0 * j, z]) + UP * e * -16 * j, W.unit(X), 34 - 8 * j, 50, 15, 9 - j, W.BLUE if j % 2 else JADE) for j in range(4)] for e, y, z in ((-1, 250.0, 260.0), (-1, 60.0, 300.0), (-1, -110.0, 300.0), (1, 330.0, 220.0), (1, 150.0, 300.0), (1, -40.0, 320.0))]
    w.part = "falling lump"; [w.plate(np.array([r.uniform(-560, 560), r.uniform(-420, -330) if i % 2 else r.uniform(700, 800), r.uniform(300, 420)]), W.unit(r.normal(0, 1, 3)), W.unit(r.normal(0, 1, 3)), (r.uniform(24, 46), r.uniform(20, 34), r.uniform(30, 52)), (W.BLUE, JADE)[i % 2]) for i in range(12)]
    w.part = "sea coming up"
    for m in range(8): R = 505 + 62 * m; n_ = int(2 * math.pi * R / 96); [w.plate(np.array([R * math.cos(a), GROUND + 40 - 0.10 * R * math.cos(a) + 26 * math.sin(4 * a + 1.3 * m), R * math.sin(a)]), W.unit(UP + X * 0.10 + X * 0.35 * math.sin(4 * a + 1.3 * m)), np.array([-math.sin(a), 0, math.cos(a)]), (56, 13, 90), W.BLUE if math.sin(4 * a + 1.3 * m) > 0.55 else (JADE, JADE, RUBY, GOLD)[(m + q) % 4]) for q, a in enumerate(2 * math.pi * np.arange(n_) / n_)]


def build(w):
    bubble(w)
    march(w)
    two(w)
    ice(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "small bubble in the bubble", "shine on the bubble", "bubble of old air", "penguin on the way", "bag of a penguin", "deckchair", "umbrella", "way over the top", "eye of the first penguin", "beak of the first penguin", "spirit level", "first penguin", "flipper of the first penguin", "eye of the seal", "nose of the seal", "hat of the seal", "seal", "lifebelt", "flipper of the seal", "sideways icicle", "falling lump", "band of ice", "sea coming up")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Fangs", "cytoplasm": ("Hauledout", "clumps"), "sky": "Frost"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Penguin", "element": "Mass", "count": 3},
    {"species": "Osprey", "element": "Time", "count": 4},
    {"species": "Pelican", "element": "Charge", "count": 3},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
