"""Her front room in a cave, at five to eight in the morning, with the sofa open."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "sofabed"
SEED = 6625
NAME = "It Folds Out"
DESCRIPTION = "The core is the cushion. She said, it folds out, you will be ever so comfy. He was only stopping the one night. So he took the cushion off, and there was a loop, and he pulled it, and it was a bed. And there was another loop. Well, you do. That was a table for six, with the chairs. He has had a wardrobe out of it, and a flight of stairs, and a canoe. He did not like to leave it half way. It went out of the window at about two o'clock, and it has gone out over the High Street, and there is a bandstand on the end of it, and they are using that. He found the bit of paper in the end. It says, to put it back, do all of this again the other way. He can hear her on the stairs, the real ones. He has done very well. It is a sofa. She says, did you sleep all right. There is only the one bit over. It is a vicar."
ORIGIN = {
    "maker": "a very large round cushion with a button and a frill",
    "today": "a front room in a cave with everything in it that folds out of one sofa",
    "needs": "a very large round cushion with a button and a frill, long folding arms that cross and open out in every direction, a bed and a table and a wardrobe and stairs and a canoe and a bandstand and a chapel and a bridge and a bath on the ends of them, loops to pull, a man in pyjamas with a piece of paper, a vicar, springs, a sofa with its back up, a carpet, cushions, the wall of a cave",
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


def cushion(w):
    w.part = "button of the cushion"; [on(w, r * math.cos(b), r * math.sin(b), b + math.pi / 2, (34, 40 - 160 * r, 40), JADE, 524 - 60 * r) for r, m in ((0.0, 1), (0.066, 6), (0.13, 12)) for b in np.arange(m) * math.tau / m]
    w.part = "pleat of the cushion"; [on(w, r * math.cos(b + 0.12 * math.sin(7 * r)), r * math.sin(b + 0.12 * math.sin(7 * r)), b, (13 + 26 * r, 18, 44), GOLD if i % 2 else W.BLUE, 510) for i, b in enumerate(np.arange(20) * math.tau / 20) for r in (0.25, 0.345, 0.44, 0.535)]
    w.part = "frill of the cushion"
    for i in range(84): b = math.tau * i / 84; d = np.array([math.cos(b), math.sin(b), 0.0]); t = np.array([-d[1], d[0], 0.0]); [w.plate(d * (566 + 54 * k) + Z * 17 * (-1) ** i * (1 + k), W.unit(Z + t * 0.55 * (-1) ** i), d, (44 + 5 * k, 12, 51), JADE if k else GOLD) for k in range(2)]
    w.part = "edge of the cushion"; w.ring(np.zeros(3), Z, 520, 44, 40, 60, GOLD); w.part = "very large cushion"; shell(w, lambda d: RUBY, 37, 484.0, 46)


def arm(w, p, q, s, wide, n, T, U):
    """A folding arm with crossed bars from p to q."""
    d = (q - p) / n; f = W.unit(np.cross(d, s)); w.part = "folding arm"
    for k in range(n):
        for e in (-1, 1): a, b = p + d * k + s * wide * e, p + d * (k + 1) - s * wide * e; w.plate((a + b) / 2 + f * 7 * e, f, b - a, (22, 12, np.linalg.norm(b - a) - 4), T if e > 0 else U)
        w.part = "pin of the arm"; w.plate(p + d * (k + 0.5) + f * 20, f, d, (15, 11, 15), GOLD if T != GOLD else RUBY); w.part = "folding arm"


def bed(w, c, f, s, T, U): w.part = "bed that folds out"; [w.plate(c + s * 40 * i + f * 38 * j + UP * 28, UP, s, (72, 24, 37), W.BLUE if i == 2 else T) for i in range(-2, 3) for j in (-1, 1)]; [w.plate(c + s * 110 * v + UP * (36 + 24 * (v > 0)), s, UP, (146, 12, 70 + 40 * (v > 0)), U) for v in (-1, 1)]


def table(w, c, f, s, T, U): w.part = "table that folds out"; [w.plate(c + s * 44 * i + UP * 66, UP, s, (92, 13, 41), T if i % 2 else W.BLUE) for i in range(-2, 3)]; [w.plate(c + s * 80 * v + f * 32 * e + UP * 30, s, UP, (12, 12, 58), U) for v in (-1, 1) for e in (-1, 1)]; [w.plate(c + s * 58 * i + f * 82 * e + UP * (32 + 34 * k), f, UP, (36, 10, 32), U) for i in (-1, 0, 1) for e in (-1, 1) for k in range(2)]


def wardrobe(w, c, f, s, T, U): w.part = "wardrobe that folds out"; [w.plate(c + s * 34 * v + UP * (28 + 54 * j) + f * 30 * e, f, UP, (65, 13, 51), T if j % 2 else U) for v in (-1, 1) for j in range(4) for e in (-1, 1)]; [w.plate(c + s * 9 * v + UP * 110 + f * 42, f, UP, (7, 9, 24), GOLD) for v in (-1, 1)]


def stairs(w, c, f, s, T, U): w.part = "stairs that fold out"; [w.plate(c + s * (31 * k - 100) + UP * (12 + 27 * k), UP, f, (30, 13, 92), T if k % 2 else W.BLUE) for k in range(8)]; [w.plate(c + s * (31 * k - 100) + UP * (56 + 27 * k) + f * 46 * e, s, UP, (8, 8, 72), U) for k in range(8) for e in (-1, 1)]


def canoe(w, c, f, s, T, U): w.part = "canoe that folds out"; [w.plate(c + s * 32 * k + f * (36 - 0.9 * k * k) * e + UP * (20 + 1.6 * k * k), W.unit(f * e - UP * 0.5), s, (44, 12, 30), T if k % 2 else U) for k in range(-5, 6) for e in (-1, 1)]; w.plate(c + UP * 66 + s * 50, UP, W.unit(f + s * 0.4), (10, 10, 170), GOLD)


def bandstand(w, c, f, s, T, U):
    w.part = "bandstand that folds out"; [w.ring(c + UP * 8, UP, r, 16, 38, n, X1) for r, n, X1 in ((26, 6, W.BLUE), (68, 11, T), (108, 16, U))]; [w.plate(c + out(b) * 104 + UP * (42 + 46 * k), out(b), UP, (10, 10, 44), GOLD) for b in np.arange(8) * math.tau / 8 for k in range(3)]; [w.ring(c + UP * (166 + 27 * k), UP, 120 - 34 * k, 25, 36, 16 - 4 * k, U if k % 2 else T) for k in range(4)]
    for b in (0.5, 2.6, 4.6): g = c + out(b) * 58 + UP * 17; person(w, g, out(b), 105, RUBY, GOLD, "the band", False); w.part = "horn"; [w.ring(g + out(b) * (22 + 16 * k) + UP * 78, out(b), 6 + 6 * k, 15, 7, 7, GOLD) for k in range(3)]


def chapel(w, c, f, s, T, U):
    w.part = "chapel that folds out"; [w.plate(c + s * 46 * i + UP * (28 + 54 * j) + f * 46, f, UP, (43, 13, 51), W.BLUE if (i + j) % 2 else T) for i in (-1, 0, 1) for j in range(2) if i or j]; [w.plate(c + s * 68 * v + UP * (28 + 54 * j), s, UP, (92, 13, 51), T) for v in (-1, 1) for j in range(2)]; [w.plate(c + s * 38 * v + UP * 142, W.unit(UP + s * 0.8 * v), f, (100, 13, 104), U) for v in (-1, 1)]; [w.ring(c + UP * (196 + 28 * k), UP, 27 - 7 * k, 27, 13, 8, U if k % 2 else GOLD) for k in range(4)]


def bath(w, c, f, s, T, U): w.part = "bath that folds out"; [w.plate(c + s * (88 + 9 * k) * math.cos(b) + f * (48 + 8 * k) * math.sin(b) + UP * (24 + 32 * k), s * math.cos(b) + f * 1.6 * math.sin(b), UP, (36, 13, 30), W.BLUE if k == 1 else T) for k in range(2) for b in np.arange(14) * math.tau / 14]; [w.ring(c + s * 34 * k + UP * 76, UP, 17, 20, 11, 8, GOLD if k % 2 else JADE) for k in (-1, 0, 1)]


def bridge(w, c, f, s, T, U): w.part = "bridge that folds out"; [w.plate(c + s * 34 * k + UP * (64 - 2.6 * k * k), W.unit(UP + s * 0.15 * k), f, (32, 14, 88), T if k % 2 else W.BLUE) for k in range(-4, 5)]; [w.plate(c + s * 34 * k + UP * (100 - 2.6 * k * k) + f * 42 * e, f, UP, (9, 9, 54), U) for k in range(-4, 5) for e in (-1, 1)]


def everything(w):
    things = (bed, bandstand, stairs, canoe, wardrobe, chapel, table, bath, bridge); TT = (RUBY, JADE, GOLD)
    for i in range(29):
        a = 0.64 + 5.0 * i / 28; e = (-0.68, 0.52, -0.22, 0.14)[i % 4] + 0.06 * math.sin(2 * i); d = out(a) * math.cos(e) + UP * math.sin(e); o = out(a); s = np.cross(UP, o); r = 845; c = d * r; T, U = TT[i % 3], TT[(i + 1) % 3]; arm(w, d * 540, c - d * 30 - UP * 14, s, 58, 5, T, U); w.part = "board on the arm"; [w.plate(c + s * 48 * k - UP * 12, UP, s, (108, 13, 45), GOLD if k % 2 else W.BLUE) for k in range(-2, 3)]; things[i % 9](w, c, -o, s, T, U)
        w.part = "loop to pull"; w.ring(c - UP * 48 + s * 92, o, 22, 13, 9, 9, RUBY if i % 2 else GOLD)
    for i in range(3): d = W.unit(np.array([(i - 1) * 0.9, 1.1, 0.15 * (-1) ** i])); arm(w, d * 540, d * 1010, W.unit(np.cross(d, Z)), 50, 7, TT[i], TT[(i + 1) % 3])


def front_room(w):
    w.part = "carpet"; [w.ring(np.array([0.0, -776.0, 330.0]), UP, r, 13, 60, max(6, int(r / 11)), T) for r, T in ((40, GOLD), (104, JADE), (168, W.BLUE), (232, RUBY), (296, JADE))]
    c = np.array([110.0, -768.0, 480.0]); w.part = "sofa"; [w.plate(c + np.array([56.0 * i, 48, 0]), UP, X, (100, 38, 53), JADE) for i in range(-2, 3)]; [w.plate(c + np.array([56.0 * i, 104, -66]), W.unit(Z + UP * 0.2), UP, (53, 26, 128), JADE if i % 2 else GOLD) for i in range(-2, 3)]; [w.ring(c + np.array([168.0 * v, 74, -40 + 42.0 * k]), Z, 32, 40, 19, 10, GOLD if k % 2 else RUBY) for v in (-1, 1) for k in range(3)]; w.part = "spring"; [w.ring(c + np.array([-90.0 + 60 * i, 78 + 17.0 * k, 10]), UP, 15, 7, 6, 8, W.BLUE) for i in range(4) for k in range(4)]
    p = np.array([-170.0, -768.0, 560.0]); f = W.unit(np.array([0.35, 0, 1.0])); s = np.cross(UP, f); w.part = "stripe of the pyjamas"; [w.plate(p + f * 60 + s * 22 * k + UP * 165, f, UP, (8, 9, 116), RUBY) for k in range(-2, 3)]; person(w, p, f, 320, W.BLUE, GOLD, "the man in pyjamas", True); w.part = "bit of paper"; g = p + s * 120 + UP * 322; [w.plate(g + s * 28 * k + f * 9 * (k % 2), W.unit(f + s * 0.4 * (-1) ** k), UP, (27, 7, 74), GOLD if k % 2 else W.BLUE) for k in range(4)]
    person(w, c + np.array([20.0, 70, 6]), Z, 190, RUBY, W.BLUE, "the vicar", False); w.part = "collar of the vicar"; w.plate(c + np.array([20.0, 212, 44]), Z, X, (12, 9, 34), W.BLUE)


def cave(w):
    for m in range(18):
        v = 0.12 + 0.135 * m; r = 1150 * math.sin(v); n = max(5, int(math.tau * r / 146)); w.part = "wall of the cave"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v)
            if (d[2] > 0.62 and m > 3) or d[1] < -0.72: continue
            h = 12 + 13 * ((5 * i + 3 * m) % 4); w.plate(d * (1158 - h / 2), d, np.cross(UP, d), (142, h, math.tau * r / n - 8), PATCH if (i + 2 * m) % 12 == 0 else ROCK)


def build(w):
    cushion(w)
    front_room(w)
    everything(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "button of the cushion", "pleat of the cushion", "edge of the cushion", "frill of the cushion", "very large cushion", "stripe of the pyjamas", "hat of the man in pyjamas", "head of the man in pyjamas", "arm of the man in pyjamas", "coat of the man in pyjamas", "leg of the man in pyjamas", "hat of the vicar", "head of the vicar", "arm of the vicar", "coat of the vicar", "leg of the vicar", "hat of the band", "head of the band", "arm of the band", "coat of the band", "leg of the band", "collar of the vicar", "bit of paper", "spring", "sofa", "horn", "bed that folds out", "bandstand that folds out", "canoe that folds out", "wardrobe that folds out", "chapel that folds out", "table that folds out", "bath that folds out", "bridge that folds out", "stairs that fold out", "loop to pull", "board on the arm", "pin of the arm", "folding arm", "carpet", "wall of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Stitches", "cytoplasm": ("Feather", "rays"), "sky": "Window"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Goose", "element": "Space", "count": 4},
]
HIVES = []
