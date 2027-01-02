"""The all night cafe at a railway junction, at ten past three."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "askedforpepper"
SEED = 5650
NAME = "Nobody Has Ever Asked Him for Pepper"
DESCRIPTION = "The core is his head. He does the grill. He is a dragon, and he does it by eye, and there is no toast like it on the line. He leans down, and he thinks of something that has annoyed him a little, and that is brown on one side. For a crumpet it has to be something from years ago. They all know him. They know not to bring in flowers, and there is a card on the counter about feathers. A new porter came once, and he had a cold. It was nobody's fault. They have got a very nice new roof. The night mail stops here for four minutes, and it does not need to, and they all get down in their caps and stand with their hands round a mug, and nobody says a word."
ORIGIN = {
    "maker": "his head",
    "today": "which is very careful how it breathes",
    "needs": "a dragon with a paper hat, small horns, frilled ears and curls of smoke from his nose, a rack of toast, a railway guard in a cap with a mug, a porter with a red nose and a big handkerchief, a tea urn with a tap, a board that says TOAST, round stools, a long counter with cakes under glass, lamps on wires, the carriages of the night mail outside and a floor of black and white tiles",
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


def dragon(w):
    w.part = "eye of the dragon"
    for e in (-1, 1): disc(w, 0.33 * e, 0.22, ((68, 27, GOLD), (41, 26, GOLD)), 512); [w.plate(F(0.33 * e - 0.02, 0.22) * 526 + UP * 24 * i, F(0.33 * e, 0.22), UP, (17 if i else 22, 15, 22), RUBY) for i in (-1, 0, 1)]
    w.part = "eyelid of the dragon"; [w.plate(F(0.33 * e + 0.066 * i, 0.395 - 0.007 * i * i + 0.012 * i * e) * 528, F(0.33 * e, 0.40), W.unit(X - UP * 0.10 * i), (24, 27, 32), RUBY) for i in range(-3, 4) for e in (-1, 1)]
    w.part = "snout of the dragon"; d = F(0, -0.20); [w.ring(d * (510 + 24 * m), d, (188, 176, 152, 112)[m], 26, 34, (42, 40, 34, 26)[m], JADE if m % 2 == 0 else W.BLUE) for m in range(4)]; w.ring(d * 586, d, 64, 14, 44, 14, JADE); w.part = "nostril of the dragon"; [w.ring(F(0.115 * e, -0.12) * 612, F(0.115 * e, -0.10), 23, 20, 17, 10, RUBY) for e in (-1, 1)]
    w.part = "smile of the dragon"; [w.plate(F(0.064 * q, -0.60 + 0.0050 * q * q) * 522, F(0.064 * q, -0.60), W.unit(X + UP * 0.14 * q), (18, 17, 31), RUBY) for q in range(-6, 7)]; w.part = "tooth of the dragon"; [w.plate(F(0.27 * e, -0.525) * 532, F(0.27 * e, -0.52), UP, (17, 13, 36), W.BLUE) for e in (-1, 1)]
    w.part = "smoke"
    for e in (-1, 1):
        for i in range(17): t = i / 16; a = 1.4 * math.pi * 2 * t; c = np.array([e * (70 + 330 * t + 0), 0, 0]) + np.array([e * 34 * math.sin(a), -90 + 470 * t * t + 30 * math.cos(a), 610 - 330 * t]); w.ring(c, W.unit(np.array([e * 0.5, 0.5, -0.4])), 9 + 24 * t, 17, 9, 5 + int(6 * t), W.BLUE)
    w.part = "horn of the dragon"; [w.ring(F(0.62 * e, 0.62) * 505 + W.unit(X * e * (0.75 - 0.10 * m) + UP * 0.6) * (16 + 33 * m) + UP * 3.2 * m * m, W.unit(X * e * (0.75 - 0.10 * m) + UP * (0.6 + 0.1 * m)), 38 - 7 * m, 29, 18, 13 - 2 * m, GOLD if m % 2 else W.BLUE) for m in range(5) for e in (-1, 1)]
    w.part = "frilled ear of the dragon"
    for e in (-1, 1): o = np.array([e * 500.0, 10.0, 150.0]); [[w.plate(o + d * (24 + 41 * i), Z, d, (16 + 8.5 * i, 11, 38), (RUBY, GOLD)[j % 2]) for i in range(5)] for j in range(6) for d in (W.unit(np.array([e * math.cos(-0.62 + 0.30 * j), math.sin(-0.62 + 0.30 * j), 0])),)]
    w.part = "paper hat"
    for m in range(6): r = 430 - 26 * m - 5 * m * m; n = 44 - 4 * m; [w.plate(np.array([r * 1.0 * math.cos(a), 330 + 56 * m, r * math.sin(a) * 0.92 + 14]), W.unit(np.array([math.cos(a), 0.16 + 0.09 * m, math.sin(a)])), UP, (2 * math.pi * r / n - 4, 15, 52), RUBY if m in (0,) else W.BLUE) for a in 2 * math.pi * np.arange(n) / n]
    [w.plate(np.array([x, 640.0, 0]), UP, X, (62, 17, 60), W.BLUE) for x in (-124, -62, 0, 62, 124)]; w.part = "dragon"; shell(w, lambda d: None if d[1] > 0.74 else GOLD if d[2] > 0.3 and abs(d[0]) < 0.32 and d[1] < -0.52 else JADE, 25, 482.0, 58)


def people(w):
    k = 1.42; h = np.array([-358.0, -190.0, 655.0]); f, s, u = look(w, h, (0.38, 0.18, 0.90), k, GOLD, JADE, "o"); w.part = "moustache of the guard"; [w.plate(h + (f * 64 + s * e * (15 + 21 * m) - u * (30 + 5 * m)) * k, f, W.unit(s * e - u * 0.28), (22 - 4 * m, 14, 25), W.BLUE) for e in (-1, 1) for m in range(3)]; w.part = "cap of the guard"; [w.ring(h + u * (48 + 20 * m) * k, u, (56, 64, 48)[m] * k, 27, 20 if m < 2 else 42, (18, 19, 14)[m], (RUBY, JADE, JADE)[m]) for m in range(3)]; [w.plate(h + (u * 45 + f * 78 + s * 26 * q) * k, W.unit(u + f * 0.35), f, (32, 12, 42), RUBY) for q in (-1, 0, 1)]; w.plate(h + (u * 66 + f * 66) * k, f, UP, (22, 13, 22), GOLD)
    w.part = "guard"; coat(w, h, k, 6, JADE, (44, 64, 72, 76, 82, 88), W.BLUE); c = h - UP * 172 + W.unit(np.array([f[0], 0, f[2]])) * 152; w.part = "mug"; [w.ring(c + UP * (-22 + 25 * m), UP, 31, 23, 11, 11, W.BLUE if m != 1 else RUBY) for m in range(3)]; w.ring(c + s * 44, W.unit(np.cross(s, UP)), 16, 11, 9, 7, W.BLUE); arm(w, h, s, 1, f, k, (112, -124, 24), (38, -128, 118), JADE); arm(w, h, s, -1, f, k, (112, -124, 24), (38, -128, 118), JADE)
    h = np.array([356.0, -205.0, 655.0]); f, s, u = look(w, h, (-0.36, 0.22, 0.90), k, GOLD, W.BLUE, "shut"); w.part = "red nose of the porter"; [w.ring(h + f * (70 + 13 * m) * k - u * 14 * k, f, 21 - 8 * m, 17, 17, 10 - 3 * m, RUBY) for m in range(2)]; w.part = "cap of the porter"; [w.ring(h + u * (48 + 20 * m) * k, u, (56, 60, 42)[m] * k, 27, 20 if m < 2 else 40, (18, 18, 13)[m], (GOLD, RUBY, RUBY)[m]) for m in range(3)]; [w.plate(h + (u * 45 + f * 78 + s * 26 * q) * k, W.unit(u + f * 0.35), f, (32, 12, 42), GOLD) for q in (-1, 0, 1)]
    w.part = "porter"; coat(w, h, k, 6, RUBY, (44, 64, 72, 76, 82, 88), GOLD); arm(w, h, s, 1, f, k, (112, -120, 24), (90, -168, 96), RUBY); g = arm(w, h, s, -1, f, k, (116, -76, 40), (74, -52, 104), RUBY); w.part = "big handkerchief"; [w.plate(g + f * 22 + s * 25 * i - UP * (6 + 25 * j), W.unit(f + s * 0.25 * math.sin(i * 1.5 + j)), UP, (23, 8, 23), W.BLUE if (i + j) % 2 else JADE) for i in (-2, -1, 0, 1) for j in range(5)]


def cafe(w):
    c = np.array([0.0, -510.0, 700.0]); w.part = "rack of toast"; [w.plate(c + X * 47 * i + UP * 26 * j, W.unit(X + UP * 0.05), UP, (90, 14, 25), GOLD if j < 3 else RUBY) for i in (-2, -1, 0, 1, 2) for j in range(4)]; [w.rod([c + X * (47 * i + 23) - UP * 26 + Z * 52 * e, c + X * (47 * i + 23) + UP * 96 + Z * 30 * e], 7, 7, 40, W.BLUE, normal=Z) for i in range(-3, 3) for e in (-1, 1)]; [w.plate(c + X * 47 * i - UP * 34, UP, X, (112, 11, 45), W.BLUE) for i in range(-3, 4)]
    c = np.array([720.0, -250.0, 250.0]); w.part = "tea urn"; [w.ring(c + UP * (-120 + 42 * m), UP, (92, 98, 98, 98, 92, 70, 34)[m], 40, 17, (22, 23, 23, 23, 22, 17, 10)[m], W.BLUE if m % 3 else GOLD) for m in range(7)]; n = W.unit(np.array([-0.55, 0, 0.84])); w.part = "tap of the urn"; w.rod([c - UP * 84 + n * 104, c - UP * 84 + n * 160, c - UP * 118 + n * 162], 19, 19, 28, GOLD, normal=X); w.plate(c - UP * 58 + n * 146, n, X, (12, 12, 52), RUBY)
    for sgn in (-1, 1):
        for i in range(8):
            a = math.pi / 2 - sgn * (0.62 + 0.125 * i); p = np.array([745 * math.cos(a), -398.0, 745 * math.sin(a)]); n = W.unit(np.array([-p[0], 0, -p[2]])); w.part = "counter"; w.plate(p, UP, np.cross(UP, n), (110, 19, 90), RUBY); [w.plate(p + n * 40 - UP * (44 + 64 * j), n, UP, (86, 14, 60), (GOLD, W.BLUE)[(i + j) % 2]) for j in range(3)]
            if sgn < 0 and i % 2 == 1 or sgn > 0 and i > 4:
                w.part = "cake under glass"; [w.ring(p + UP * (18 + 17 * m), UP, 23 - 5 * m, 15, 21, 9 - m, (GOLD, RUBY, W.BLUE)[(m + i) % 3]) for m in range(3)]; [w.ring(p + UP * (36 + 22 * m), UP, (48, 44, 26)[m], 8, 7, (12, 11, 7)[m], JADE) for m in range(3)]
            if i % 2 == 0: w.part = "stool"; o = p * 0.80 * np.array([1, 0, 1]) + UP * -478; w.ring(o, UP, 34, 19, 32, 12, RUBY); w.ring(o - UP * 18, UP, 37, 9, 14, 12, W.BLUE); w.rod([o - UP * 24, o - UP * 96], 17, 17, 36, W.BLUE, normal=Z)
    for q, p, n in back(905.0, 21, 0.90, 2.10):
        s = np.cross(UP, n); w.part = "tile on the wall"; [w.plate(p + UP * (-520 + 66 * j) + s * 32 * i, n, s, (61, 14, 59), JADE if (j == 4 or (i + j) % 4 == 0) else W.BLUE) for j in range(5) for i in (-1, 1)]; w.part = "carriage of the night mail"
        [w.plate(p * 1.0 + UP * (-178 + 60 * j), n, s, (56, 18, 125), RUBY) for j in (0, 3)]; [w.plate(p + UP * (-88 + 0 * j) + s * 38 * i, n, UP, (13, 18, 118), RUBY) for i in (-1, 1) for j in (0,)]; w.plate(p + UP * -88 + n * 4, n, UP, (58, 9, 106), GOLD); [w.plate(p + UP * 50 + s * 42 * i, W.unit(UP + n * 0.4), s, (44, 14, 40), JADE) for i in (-1, 0, 1)]
    w.part = "lamp on a wire"
    for x, z in ((-470, 420), (480, 430), (-720, 120), (730, 60), (-600, -350), (600, -370)): o = np.array([float(x), 330.0, float(z)]); w.rod([o + UP * 60, o + UP * 330], 7, 7, 56, W.BLUE, normal=Z); [w.ring(o + UP * (44 - 22 * m), UP, 20 + 23 * m, 10, 32, 9 + 4 * m, JADE) for m in range(3)]; w.ring(o - UP * 16, UP, 17, 25, 15, 8, GOLD)
    w.part = "letter on the board"; b = np.array([-815.0, 225.0, 215.0]); n = W.unit(np.array([0.55, 0.0, 0.84])); s = np.cross(UP, n); write_(w, "TOAST", b + n * 16, n, UP, 11, 9, W.BLUE); w.part = "board"; [w.plate(b + s * 58 * i + UP * 54 * j, n, UP, (54, 12, 51), RUBY) for i in range(-3, 4) for j in (-1, 0, 1)]
    w.part = "floor of tiles"
    for i in range(-11, 12):
        for j in range(-11, 12): p = np.array([80.0 * i, GROUND, 80.0 * j]); (w.plate(p, UP, X, (75, 14, 75), W.BLUE if (i + j) % 2 else RUBY if (i - j) % 4 else GOLD) if np.linalg.norm(p) < 1010 else None)


def build(w):
    dragon(w)
    people(w)
    cafe(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the dragon", "eyelid of the dragon", "nostril of the dragon", "snout of the dragon", "smile of the dragon", "tooth of the dragon", "smoke", "horn of the dragon", "frilled ear of the dragon", "paper hat", "dragon", "moustache of the guard", "cap of the guard", "mug", "guard", "red nose of the porter", "cap of the porter", "big handkerchief", "porter", "rack of toast", "letter on the board", "board", "tea urn", "tap of the urn", "cake under glass", "counter", "stool", "lamp on a wire", "carriage of the night mail", "tile on the wall", "floor of tiles")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Turbine", "membrane": "Cutlery", "cytoplasm": ("Ash", "streams"), "sky": "Hadathought"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
