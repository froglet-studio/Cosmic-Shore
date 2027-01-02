"""A concert hall in a cave, in the quick part, with one man in the orchestra."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, picture, line

KEY = "theresthavecolds"
SEED = 6603
NAME = "The Rest of Them Have All Got Colds"
DESCRIPTION = "The core is the tuba. He is not a tuba player. He is the man who puts the chairs out. There are eighty of them in the orchestra, and it started with the flutes, and by Thursday it was everybody. They rang him up. He said that he would see what he could do. He is quite all right as long as it is slow. He has a go on the violins, and then he runs, and he does the one note on the harp, and he gets to the drums, and he gets back before anybody has noticed that there are not any violins. The rest of them have come to watch. They are up in the boxes with their feet in a bowl, and they are ever so grateful. The conductor has been very nice. He has slowed down by the horns. It is the last page now. All of them play on the last page. He has had a look at it, and he has taken his shoes off."
ORIGIN = {
    "maker": "the very large open end of a tuba",
    "today": "a concert hall in a cave with eighty chairs and one man",
    "needs": "a very large open end of a tuba with rings and a tube that goes round and round, rows of chairs in a half circle with violins and big fiddles and horns and drums and a harp, stands with music, one man who carries a great many things, footprints, a conductor on a box with a stick, boxes in the walls with people in blankets with red noses and bowls of hot water, curtains, a chandelier, notes, the wall of a cave",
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




def ledges(w, thing, gap, rock, crown):
    """Rows of one thing all the way round on ledges, with the rock of the cave behind them."""
    for q, y in enumerate((-396, -264, -132, 0, 132, 264, 396, 528)):
        r = math.sqrt(1002.0 ** 2 - (y + 100 if y > 0 else y) ** 2); n = int(math.tau * r / gap)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n
            if math.cos(a) * r / 1002 < 0.51: thing(w, a, y, i + q * 3)
        m = int(math.tau * r / 92); w.part = "ledge"
        for i in range(m):
            a = math.tau * i / m
            if math.cos(a) * r / 1002 < 0.54: o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * (r - 4) + UP * (y - 7), UP, np.cross(UP, o), (50, 12, 86), W.BLUE)
    M, R = 27, 1078.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 8 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = rock; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), crown if d[1] > 0.93 else W.BLUE)


def picture(w, rows, teams, Q=0.084):
    """Filled squares on the core: one letter a square, a dot for none."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            x, y = (6 - i) * Q, (6 - j) * Q
            if ch == "." or math.hypot(x, y) > 0.77: continue
            t, w.part = teams[ch]; on(w, x, y, 0.0, (Q * 460, 36, Q * 460), t, 503)


def tube(w, pts, r, n, long, thick, colour, step=36.0):
    """Rings along a smooth line through pts; r and colour are asked at 0 to 1 along it."""
    p = np.array(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); line = []
    for i in range(1, len(p) - 2):
        for t in np.arange(0, 1, 0.05): line.append(0.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    line = np.array(line + [p[-2]]); far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]); k = int(far[-1] / step)
    for j in range(k):
        s = (j + 0.5) / k; a, c, b = [np.array([np.interp(x * far[-1], far, line[:, i]) for i in range(3)]) for x in (s - 0.3 / k, s, s + 0.3 / k)]; w.ring(c, W.unit(b - a), r(s), long, thick, n, colour(s, j))


def roof(w, name, colour):
    """Large stones laid over the top, with the sky between them."""
    w.part = name
    for m in range(7):
        v = 0.1 + 0.16 * m; n = max(5, int(math.tau * 1145 * math.sin(v) / 178))
        for q in range(n): a = math.tau * (q + 0.5 * (m % 2)) / n; d = np.array([math.sin(v) * math.cos(a), math.cos(v), math.sin(v) * math.sin(a)]); w.plate(d * 1146, d, np.cross(UP, d), (170, 16, 168), colour(m, q))


def person(w, p, f, h, T, U, name, up=False):
    f = W.unit(f); s = np.cross(UP, f); P = lambda x, y, d=0.0: p + (s * x + UP * y + f * d) * h; w.part = "leg of " + name; [w.plate(P(0.12 * v, 0.17, 0.1 * v), f, W.unit(UP - f * 0.35 * v), (0.14 * h, 0.14 * h, 0.33 * h), U) for v in (-1, 1)]; w.part = "coat of " + name; w.plate(P(0, 0.53), f, UP, (0.4 * h, 0.27 * h, 0.4 * h), T); w.part = "arm of " + name; [w.plate(P(0.27 * v, 0.76 if up else 0.55, 0.05 if up else 0.12), f, W.unit(UP + (s * 0.3 * v if up else -f * 0.9)), (0.12 * h, 0.12 * h, 0.36 * h), T) for v in (-1, 1)]; w.part = "head of " + name; w.plate(P(0, 0.87), f, UP, (0.26 * h, 0.24 * h, 0.27 * h), GOLD if T != GOLD else JADE); w.part = "hat of " + name; w.plate(P(0, 1.03), UP, s, (0.4 * h, 0.06 * h, 0.4 * h), U); w.plate(P(0, 1.1), UP, s, (0.26 * h, 0.09 * h, 0.26 * h), U)


def out(a):
    return np.array([math.sin(a), 0.0, math.cos(a)])


ROCK, PATCH = W.BLUE, W.BLUE


def tuba(w):
    w.part = "inside of the tuba"; [on(w, m * math.cos(b), m * math.sin(b), b + math.pi / 2, (40, 18, math.tau * m * 508 / n - 4), T, 512) for m, n, T in ((0.055, 5, RUBY), (0.15, 13, RUBY), (0.27, 22, JADE), (0.42, 33, RUBY)) for b in np.arange(n) * math.tau / n]
    w.part = "edge of the tuba"; [w.ring(Z * z, Z, r, 36, 34, 52, T) for z, r, T in ((292.0, 470.0, GOLD), (330.0, 520.0, W.BLUE), (330.0, 566.0, GOLD))]
    w.part = "tube of the tuba"
    pts = [np.array([620 * math.cos(b), 60 + 620 * math.sin(b), -80.0 - 46 * b]) for b in (0.6 + 0.16 * k for k in range(72))]
    [w.ring((p + q) / 2, q - p, 36, np.linalg.norm(q - p) - 4, 18, 9, GOLD if k % 6 else RUBY) for k, (p, q) in enumerate(zip(pts, pts[1:])) if np.linalg.norm(q) < 1060]
    w.part = "very large tuba"; shell(w, lambda d: GOLD if d[2] > 0.45 else (JADE, RUBY, GOLD)[int((d[2] + 1) * 6) % 3], 37, 484.0, 46)


def seat(w, a, r, y, i, j):
    """A chair with nobody on it, a music stand, and what somebody plays."""
    c = out(a) * r + UP * y; f = W.unit(Z * 1.4 - out(a) * 0.7); s = np.cross(UP, f); T = (JADE, RUBY)[(i + j) % 2]; w.part = "chair"; w.plate(c + UP * 34, UP, f, (40, 9, 38), T); w.plate(c + UP * 62 - f * 20, f, UP, (38, 8, 44), T); [w.plate(c + s * 14 * v + UP * 15 + f * 12 * e, f, UP, (7, 7, 28), W.BLUE) for v in (-1, 1) for e in (-1, 1)]; w.part = "music stand"; g = c + f * 62; w.plate(g + UP * 28, f, UP, (8, 8, 52), GOLD); w.plate(g + UP * 66, W.unit(UP * 0.7 - f), s, (30, 7, 44), W.BLUE); w.part = "thing to play"; q = c + UP * 42; k = j if j < 3 else 3
    if k == 0: d = W.unit(UP + s * 0.5); w.ring(q + UP * 18, f, 15, 11, 14, 8, GOLD); w.ring(q + UP * 18 + d * 26, f, 11, 11, 11, 7, GOLD); [w.plate(q + UP * 18 + d * (48 + 20 * m), f, d, (8, 9, 19), RUBY if T != RUBY else JADE) for m in range(2)]
    elif k == 1: d = W.unit(UP + s * 0.18); w.ring(q + UP * 10, f, 32, 20, 24, 12, RUBY if T != RUBY else GOLD); w.ring(q + UP * 10 + d * 52, f, 23, 20, 19, 10, RUBY if T != RUBY else GOLD); [w.plate(q + UP * 10 + d * (92 + 28 * m), f, d, (11, 12, 27), GOLD) for m in range(3)]
    elif k == 2: w.ring(q + UP * 26, s, 25, 10, 10, 11, GOLD); [w.ring(q + UP * (26 + 4 * m) + f * (30 + 17 * m), f, 9 + 8 * m, 15, 9, 8 + m, GOLD) for m in range(3)]
    else: [w.ring(q + UP * (4 + 26 * m), UP, 46, 24, 13, 13, W.BLUE if m == 1 else RUBY) for m in range(3)]; w.ring(q + UP * 74, UP, 22, 9, 40, 9, GOLD)


def orchestra(w):
    for j, (r, y, m) in enumerate(((560, -640, 12), (680, -560, 15), (790, -470, 17), (880, -370, 13))):
        w.part = "step of the stage"; n = int(5.2 * r / 92); [w.plate(out(b) * (r + 36 * e) + UP * (y - 9), UP, np.cross(UP, out(b)), (33, 15, 5.2 * r / n - 4), GOLD if (i + j) % 3 == 0 else W.BLUE) for i in range(n) for e in (-1, 0, 1) for b in (0.54 + 5.2 * (i + 0.5) / n,)]; w.part = "front of a step"; [w.plate(out(b) * (r - 56) + UP * (y - 42), out(b), UP, (5.2 * r / n - 6, 12, 48), JADE) for i in range(n) for b in (0.54 + 5.2 * (i + 0.5) / n,)]
        [seat(w, 0.62 + 5.04 * i / (m - 1), r + 6, y, i, j) for i in range(m)]
    c = out(-0.72) * 760 + UP * -330; f = W.unit(np.array([0.2, 0, 1.0])); s = np.cross(UP, f); w.part = "harp"; [w.plate(c + s * 84 + UP * (24 + 46 * k), f, UP, (22, 22, 43), GOLD) for k in range(7)]; [w.plate(c + s * (78 - 27 * k) + UP * (330 - 2 * k * k + 16 * math.sin(k)), f, W.unit(s * -1 + UP * 0.2 * math.cos(k)), (22, 20, 27), GOLD) for k in range(7)]; [w.plate(c + s * (76 - 25 * k) + UP * (14 + 38 * k), f, W.unit(UP * 1.5 - s), (24, 34, 42), RUBY) for k in range(7)]; w.part = "string of the harp"; [w.plate(c + s * (60 - 23 * k) + UP * (172 + 18 * k), f, UP, (5, 6, 250 - 38 * k), W.BLUE) for k in range(6)]


def him(w):
    p = np.array([40.0, -600.0, 610.0]); f = W.unit(np.array([0.45, 0, 1.0])); s = np.cross(UP, f); person(w, p, f, 370, JADE, RUBY, "him", False); w.part = "all that he has got"; d = W.unit(s + f * 0.5 + UP * 0.12); q = p + UP * 285 + s * 34 + f * 30; w.ring(q + d * 14, UP, 27, 15, 22, 11, GOLD); w.ring(q + d * 56, UP, 20, 15, 18, 10, GOLD); [w.plate(q + d * (88 + 28 * k), UP, d, (13, 11, 27), RUBY) for k in range(3)]; [w.plate(q + d * 50 + UP * 18 + W.unit(f - s) * (28 * k - 60), UP, W.unit(f - s), (7, 6, 27), W.BLUE) for k in range(6)]
    c = p + UP * 168 - f * 74; [w.ring(c - f * 24 * k, f, 74, 23, 14, 18, RUBY if k != 1 else W.BLUE) for k in range(3)]; [w.ring(p + s * 60 * v + UP * 78 + f * 20, s, 13, 8, 40, 11, GOLD) for v in (-1, 1)]; [w.ring(p + UP * 214 - s * (72 + 18 * k) + f * 40, s, 9 + 9 * k, 17, 10, 8 + k, GOLD) for k in range(3)]
    w.part = "footprint"
    for i in range(110): t = i / 110; a = 0.35 + 5.6 * (0.5 - 0.5 * math.cos(math.tau * 1.5 * t)); j = int(4 * abs(math.sin(5.1 * t))) % 4; r, y = ((622, -640), (738, -560), (836, -470), (924, -370))[j]; g = np.cross(UP, out(a)); np.linalg.norm(out(a) * r + UP * y) < 1080 and w.plate(out(a) * (r + 11 * (-1) ** i) + UP * (y + 5), UP, g, (13, 7, 27), RUBY)
    c = np.array([-250.0, -640.0, 590.0]); w.part = "box of the conductor"; [w.ring(c + UP * 24 * k, UP, 58 - 7 * k, 22, 30, 12, GOLD if k else JADE) for k in range(2)]; person(w, c + UP * 36, W.unit(np.array([0.3, 0, 1.0])), 260, RUBY, GOLD, "the conductor", True); w.part = "stick of the conductor"; [w.plate(c + np.array([66.0 + 9 * k, 300 + 24.0 * k, 24]), Z, W.unit(np.array([0.4, 1, 0])), (7, 7, 24), W.BLUE) for k in range(4)]


def boxes(w):
    for j in range(3):
        for i in range(13):
            a = 0.78 + 4.72 * i / 12; y = -70 + 190.0 * j; r = min(905.0, math.sqrt(1035.0 ** 2 - (abs(y) + 110) ** 2)); o = out(a); f = W.unit(-o + Z * 0.25); s = np.cross(UP, f); c = o * r + UP * y; T = (RUBY, JADE)[(i + j) % 2]; w.part = "front of a box"; [w.plate(c + s * 46 * k + f * (44 - 13 * abs(k)) + UP * 18, W.unit(f + s * 0.45 * k), UP, (44, 13, 50), GOLD if k == 0 else T) for k in (-1, 0, 1)]; w.part = "floor of a box"; w.plate(c - UP * 14, UP, s, (92, 13, 132), W.BLUE); w.part = "curtain of a box"; [w.plate(c + s * 66 * v - f * 10 + UP * (128 - 40 * k) + s * v * 7 * k, W.unit(f - s * 0.4 * v), UP, (32 - 7 * k, 14, 38), T) for v in (-1, 1) for k in range(3)]; [w.plate(c + s * 33 * k - f * 8 + UP * (158 - 6 * abs(k)), f, s, (24, 14, 32), T) for k in (-1, 0, 1)]
            for v in (-1, 1): q = c + s * 28 * v - f * 6; B = (JADE, GOLD)[(i + v) % 2] if T == RUBY else (RUBY, GOLD)[(i + v) % 2]; w.part = "somebody in a blanket"; w.ring(q + UP * 24, UP, 22, 56, 13, 8, B); w.ring(q + UP * 68, UP, 13, 28, 12, 7, W.BLUE); w.part = "red nose"; w.plate(q + UP * 68 + f * 23, f, UP, (11, 10, 11), RUBY)
    c = np.array([0.0, 700.0, 0.0]); w.part = "chandelier"; [w.ring(c + UP * 60 * k, UP, 260 - 80 * k, 17, 17, 34 - 9 * k, GOLD) for k in range(3)]; w.part = "candle"; [w.plate(c + UP * (60 * k + 30) + out(b) * (260 - 80 * k), out(b), UP, (12, 12, 36), RUBY if i % 2 else JADE) for k in range(3) for i in range(20 - 6 * k) for b in (math.tau * i / (20 - 6 * k),)]; w.part = "drop of the chandelier"; [w.plate(c + UP * (60 * k - 32 - 24 * m) + out(b) * (258 - 80 * k), out(b), UP, (13 - 4 * m, 8, 21), W.BLUE) for k in range(3) for i in range(30 - 8 * k) for b in (math.tau * i / (30 - 8 * k),) for m in (0, 1)]
    w.part = "note"
    for i in range(44): a = 0.62 * i; e = -0.42 + 0.95 * i / 44; d = out(a) * math.cos(e) + UP * math.sin(e); p = d * (660 + 40 * math.sin(1.7 * i)); f = W.unit(Z + out(a)); s = W.unit(np.cross(UP, f)); w.ring(p, f, 11, 12, 10, 7, JADE if i % 2 else RUBY); w.plate(p + s * 14 + UP * 30, f, UP, (8, 8, 52), GOLD); w.plate(p + s * 26 + UP * 52, f, W.unit(s - UP * 0.5), (12, 8, 26), GOLD)


def cave(w):
    for m in range(18):
        v = 0.12 + 0.135 * m; r = 1150 * math.sin(v); n = max(5, int(math.tau * r / 146)); w.part = "wall of the cave"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v)
            if (d[2] > 0.62 and m > 3) or d[1] < -0.72: continue
            h = 12 + 13 * ((5 * i + 3 * m) % 4); w.plate(d * (1158 - h / 2), d, np.cross(UP, d), (142, h, math.tau * r / n - 8), PATCH if (i + 2 * m) % 12 == 0 else ROCK)


def build(w):
    tuba(w)
    him(w)
    orchestra(w)
    boxes(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "inside of the tuba", "edge of the tuba", "very large tuba", "hat of him", "head of him", "arm of him", "coat of him", "leg of him", "hat of the conductor", "head of the conductor", "arm of the conductor", "coat of the conductor", "leg of the conductor", "all that he has got", "stick of the conductor", "box of the conductor", "tube of the tuba", "string of the harp", "harp", "thing to play", "music stand", "chair", "footprint", "red nose", "somebody in a blanket", "front of a box", "curtain of a box", "floor of a box", "note", "candle", "drop of the chandelier", "chandelier", "front of a step", "step of the stage", "wall of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Score", "cytoplasm": ("Note", "streams"), "sky": "Galleries"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
