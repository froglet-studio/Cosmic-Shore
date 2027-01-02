"""A village in a cave, at a quarter past two, with nothing left in the kitchens."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "droppedneedle"
SEED = 6547
NAME = "He Had Only Dropped a Needle"
DESCRIPTION = "The core is the magnet. It is a very good one. Mr Tull had only dropped a needle. He switched it on at ten past two, and there was a bit of a hum, and then the pans went. The church bell came through the post office. The bed from number six is on there with Mrs Grice in it, and she says that it is no trouble, she was having a lie down. There is a man on it by his belt. They send his dinner up in a wooden bowl. They would turn it off, but the switch was iron, and it has gone round to the back. And now here comes the needle. It was in his sleeve."
ORIGIN = {
    "maker": "a very large round magnet",
    "today": "a village in a cave where all of the iron has flown to one magnet",
    "needs": "a very large round magnet in red with two white ends, pans, spoons, horseshoes, bicycles, keys, beds, wheels, a church bell and a tram that are stuck all over it, pans and spoons in the air on their way to it with lines behind them, a man who hangs by his belt, a lady in a bed, a very large needle with an eye, people who hold on to what they have got, houses, a church with no bell, the wall of a cave",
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


ROCK, PATCH = W.BLUE, GOLD
GROUND = -770.0


def house(w, p, f, k):
    """A small house with its front to f."""
    s = np.cross(UP, f); T, R = ((W.BLUE, RUBY), (GOLD, JADE), (RUBY, GOLD), (JADE, W.BLUE))[k % 4]; n = 2 + k % 2; w.part = "wall of a house"
    for j in range(n):
        [w.plate(p + UP * (22 + 44 * j) + f * 38 + s * 40 * q, f, s, (41, 13, 37), T) for q in (-1, 0, 1) if not (j == 0 and q == 0) and not (j == 1 and q)]; [w.plate(p + UP * (22 + 44 * j) + s * 60 * v - f * 4, s, f, (41, 13, 70), T) for v in (-1, 1)]
    w.part = "door of a house"; w.plate(p + UP * 20 + f * 35, f, UP, (30, 9, 37), R); w.part = "roof of a house"; [w.plate(p + UP * (44 * n + 14 + 25 * j) + s * v * (58 - 27 * j), W.unit(UP + s * v), f, (40, 12, 104), R) for j in range(3) for v in (-1, 1)]; w.part = "chimney"; w.plate(p + UP * (44 * n + 84) + s * 34, f, UP, (17, 17, 42), GOLD if R != GOLD else RUBY)


def iron(w, p, u, f, k, T, h=1.0):
    """One thing made of iron, at p, with u for its up."""
    s = np.cross(u, f); P = lambda x, y, z: p + (s * x + u * y + f * z) * h; U = GOLD if T != GOLD else JADE; g = k % 8
    if g == 0: w.part = "pan"; [w.ring(P(0, 14 + 24 * j, 0), u, 40 * h, 22 * h, 9 * h, 12, T) for j in range(2)]; w.plate(P(0, 4, 0), u, f, (54 * h, 7, 54 * h), T); w.rod([P(0, 36, 44), P(0, 44, 118)], 13 * h, 9 * h, 36 * h, U)
    elif g == 1: w.part = "spoon"; w.rod([P(0, 0, 0), P(0, 84, 0)], 11 * h, 8 * h, 42 * h, T); [w.plate(P(0, 98 + 18 * j, 0), f, u, ((30, 38, 28)[j] * h, 9 * h, 17 * h), T) for j in range(3)]
    elif g == 2: w.part = "horseshoe"; [w.plate(P(38 * math.sin(b), 46 + 40 * math.cos(b), 0), f, s * math.cos(b) - u * math.sin(b), (20 * h, 13 * h, 28 * h), T) for b in np.linspace(-2.4, 2.4, 8)]
    elif g == 3: w.part = "bicycle"; [w.ring(P(0, 34, 58 * e), s, 32 * h, 9 * h, 8 * h, 12, T) for e in (-1, 1)]; [w.rod([P(0, a_, b_), P(0, c_, d_)], 9 * h, 9 * h, 44 * h, U) for a_, b_, c_, d_ in ((36, -56, 78, -16), (78, -16, 80, 40), (80, 40, 36, 56), (78, -16, 36, 4), (36, 4, 80, 40))]
    elif g == 4: w.part = "key"; w.ring(P(0, 86, 0), f, 22 * h, 12 * h, 11 * h, 9, T); w.rod([P(0, 0, 0), P(0, 62, 0)], 12 * h, 11 * h, 30 * h, T); [w.plate(P(16, 8 + 20 * j, 0), f, s, (12 * h, 11 * h, 22 * h), T) for j in range(2)]
    elif g == 5: w.part = "wheel"; w.ring(P(0, 52, 0), s, 48 * h, 14 * h, 13 * h, 16, T); [w.plate(P(0, 52 + 26 * math.cos(b), 26 * math.sin(b)), s, u * math.cos(b) + f * math.sin(b), (9 * h, 9 * h, 36 * h), U) for b in np.arange(6) * math.tau / 6]
    elif g == 6: w.part = "poker"; w.rod([P(0, 0, 0), P(0, 130, 0)], 12 * h, 12 * h, 43 * h, T); w.ring(P(0, 146, 0), f, 14 * h, 9 * h, 9 * h, 7, U)
    else: w.part = "railing"; [w.plate(P(-60 + 30 * j, 50, 0), f, u, (9 * h, 9 * h, 92 * h), T) for j in range(5)]; [w.plate(P(0, y, 11), f, s, (9 * h, 9 * h, 150 * h), U) for y in (24, 78)]


def flat(w):
    """What has landed on the front, flat against it: a pan, a key, a spoon, a horseshoe and a saw."""
    loop = lambda x, y, R, n, t, L, T, b0=0.0, b1=math.tau: [on(w, x + R * math.cos(b), y + R * math.sin(b), b + math.pi / 2, (t, 17, L), T, 509) for b in np.linspace(b0, b1, n, endpoint=b1 != math.tau)]
    line = lambda x, y, q, n, t, L, T: [on(w, x + math.cos(q) * L * j / 500, y + math.sin(q) * L * j / 500, q, (t, 17, L - 4), T, 509) for j in range(n)]
    w.part = "pan"; loop(0.12, 0.36, 0.17, 16, 20, 30, GOLD); loop(0.12, 0.36, 0.10, 9, 20, 30, GOLD); line(-0.09, 0.44, 2.78, 5, 22, 36, W.BLUE)
    w.part = "key"; loop(0.42, -0.02, 0.085, 9, 20, 26, W.BLUE); line(0.40, -0.14, -1.72, 6, 20, 34, W.BLUE); line(0.33, -0.42, 2.99, 2, 17, 30, W.BLUE); line(0.345, -0.50, 2.99, 2, 17, 30, W.BLUE)
    w.part = "horseshoe"; loop(-0.12, -0.02, 0.15, 11, 30, 36, GOLD, -0.95, math.pi + 0.95)
    w.part = "spoon"; loop(-0.42, 0.20, 0.07, 8, 22, 26, W.BLUE); line(-0.42, 0.09, -1.62, 8, 18, 34, W.BLUE)
    w.part = "poker"; line(-0.22, -0.40, 0.18, 7, 22, 36, GOLD); [on(w, -0.19 + 0.07 * j, -0.455 + 0.0127 * j, 1.75, (15, 17, 24), GOLD, 509) for j in range(6)]


def magnet(w):
    k = 0; w.part = "line on the magnet"; [w.plate(W.unit(np.array([v * 0.44, math.sin(b) * 0.9, math.cos(b) * 0.9])) * 510, W.unit(np.array([v * 0.44, math.sin(b) * 0.9, math.cos(b) * 0.9])), W.unit(np.array([0.0, math.cos(b), -math.sin(b)])), (20, 16, 44), GOLD) for v in (-1, 1) for b in np.arange(62) * math.tau / 62]
    flat(w)
    for i in range(108):
        y = 1 - 2 * (i + 0.5) / 108; a = 2.39996 * i; d = W.unit(out(a) * math.sqrt(1 - y * y) + UP * y)
        if d[2] > 0.80: continue
        f = W.unit(np.cross(d, out(1.7 * i) + UP * 0.3)); iron(w, d * 520, d, f, i * 3 + i // 8, (W.BLUE, GOLD, W.BLUE, GOLD)[i % 4] if abs(d[0]) > 0.4 else (JADE, GOLD, W.BLUE, JADE)[i % 4], 0.92)
    w.part = "magnet"; shell(w, lambda d: JADE if abs(d[0]) > 0.44 else RUBY, 37, 484.0, 46)


def big(w):
    """The bell, the bed and the tram."""
    c = np.array([-520.0, 360.0, 390.0]); u = W.unit(np.array([-0.3, 0.8, 0.45])); w.part = "church bell"; [w.ring(c + u * (-70 + 34 * j), u, (92, 80, 70, 60, 44)[j], 32, 18, (17, 15, 13, 12, 9)[j], GOLD) for j in range(5)]; w.ring(c + u * 104, X, 22, 14, 12, 8, RUBY)
    d = W.unit(np.array([0.62, 0.52, 0.55])); f = W.unit(np.cross(d, UP)); s = np.cross(d, f); c = d * 610; w.part = "bed"; [w.plate(c + f * (-66 + 44 * j), d, s, (41, 20, 92), W.BLUE if j < 1 else RUBY) for j in range(4)]; [w.plate(c + f * 96 * v + d * 22 + s * (-36 + 24 * j), f, d, (10, 10, 72), JADE) for v in (-1, 1) for j in range(4)]; w.part = "Mrs Grice"; w.plate(c - f * 52 + d * 28, d, f, (34, 30, 34), GOLD); w.ring(c - f * 58 + d * 48, d, 20, 14, 12, 8, W.BLUE)
    d = W.unit(np.array([0.10, 1.0, 0.36])); f = W.unit(np.cross(d, Z)); s = np.cross(d, f); c = d * 545; w.part = "tram"
    for j in range(4): [w.plate(c + d * (24 + 38 * j) + s * 48 * v + f * (-90 + 60 * i), s, f, (35, 13, 56), (JADE if j != 1 and j != 3 else W.BLUE) if (i % 2 or j not in (1, 3)) else GOLD) for v in (-1, 1) for i in range(4)]; [w.plate(c + d * (24 + 38 * j) + f * 122 * v, f, s, (35, 13, 82), JADE if j not in (1, 3) else W.BLUE) for v in (-1, 1)]
    w.plate(c + d * 170, d, f, (104, 14, 256), RUBY)
    d = W.unit(np.array([-0.62, -0.30, 0.68])); p = d * 640; w.part = "belt"; w.ring(p, d, 26, 13, 10, 9, RUBY); person(w, p - UP * 74 + d * 26, d * np.array([1, 0, 1]), 158, GOLD, JADE, "the man on his belt", True)


def flying(w):
    for i in range(86):
        a = 0.30 + (math.tau - 0.6) * ((i * 0.618) % 1.0); y = -0.62 + 1.30 * ((i * 0.381) % 1.0); d = W.unit(out(a) * math.sqrt(1 - y * y) + UP * y); r = 760 + 210 * ((i * 0.271) % 1.0)
        if d[2] > 0.74: continue
        T = (GOLD, JADE, RUBY)[i % 3]; f = W.unit(np.cross(d, UP + 0.4 * out(i))); u = W.unit(-d + 0.35 * f * math.sin(2.3 * i)); g = W.unit(np.cross(u, np.cross(f, u))); iron(w, d * r, u, W.unit(np.cross(g, u)), i * 5 + 1, T, 0.80); w.part = "line behind it"; [w.plate(d * (r + 34 + 34 * j) + f * 24 * v, f, d, (7, 7, 27), W.BLUE) for j in range(2) for v in (-1, 1) if r + 34 + 34 * j < 1100]


def village(w):
    w.part = "ground"
    for j in range(8): r = 45 + 98.0 * j; n = max(6, int(math.tau * r / 110)); [w.plate(out(math.tau * (i + 0.5 * (j % 2)) / n) * r + UP * (GROUND - 12), UP, np.cross(UP, out(math.tau * (i + 0.5 * (j % 2)) / n)), (92, 16, math.tau * r / n - 6), JADE if (i + 2 * j) % 3 else W.BLUE) for i in range(n)]
    for i in range(17):
        a = 0.50 + (math.tau - 1.0) * i / 16; o = out(a); p = o * (815 if i % 2 else 730) + UP * GROUND
        if i == 8: w.part = "church"; [w.plate(p + UP * (28 + 54 * j) + d * 58, d, np.cross(UP, d), (51, 14, 104), GOLD) for j in range(5) for d in (X, -X, Z, -Z) if not (j == 4 and d[2] > 0)]; w.part = "spire"; [w.ring(p + UP * (296 + 42 * j), UP, 60 - 18 * j, 40, 15, 11 - 2 * j, RUBY) for j in range(3)]
        else: house(w, p, -o if o[2] < 0.3 else W.unit(-o + Z), i)
    for i in range(20):
        a = 0.36 + (math.tau - 0.72) * i / 19; o = out(a); p = o * (610 if i % 2 else 660) + UP * (GROUND + 4); person(w, p, W.unit(-o + 0.5 * Z), 134, (RUBY, GOLD, W.BLUE)[i % 3], (GOLD, W.BLUE, RUBY)[i % 3], "somebody who holds on", True)
        if i % 2: iron(w, p + UP * 208, W.unit(UP * 0.8 - o * 0.5), W.unit(np.cross(o, UP)), i, (JADE, GOLD)[i // 2 % 2], 0.7)
    p = np.array([-110.0, GROUND + 4, 720.0]); person(w, p, W.unit(-Z - X * 0.3), 196, W.BLUE, RUBY, "Mr Tull", True); w.part = "needle"; q, b = np.array([30.0, -540.0, 720.0]), np.array([225.0, -330.0, 640.0]); w.rod([q, b], 17, 17, 48, GOLD); e = W.unit(b - q); [w.plate(q - e * (20 + 30 * j) + W.unit(np.cross(e, Z)) * 13 * v, Z, e, (9, 13, 28), GOLD) for j in range(2) for v in (-1, 1)]; w.part = "thread"; w.rod([q - e * 52, q - e * 90 - X * 50, q - e * 70 - X * 120, q - e * 120 - X * 170], 8, 8, 32, RUBY)


def cave(w):
    for m in range(18):
        v = 0.12 + 0.135 * m; r = 1150 * math.sin(v); n = max(5, int(math.tau * r / 146)); w.part = "wall of the cave"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v)
            if (d[2] > 0.62 and m > 3) or d[1] < -0.72: continue
            h = 12 + 13 * ((5 * i + 3 * m) % 4); w.plate(d * (1158 - h / 2), d, np.cross(UP, d), (142, h, math.tau * r / n - 8), PATCH if (i + 2 * m) % 12 == 0 else ROCK)


def build(w):
    big(w)
    magnet(w)
    village(w)
    flying(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "line on the magnet", "magnet", "church bell", "bed", "Mrs Grice", "tram", "belt", "needle", "thread", "hat of the man on his belt", "head of the man on his belt", "arm of the man on his belt", "coat of the man on his belt", "leg of the man on his belt", "hat of Mr Tull", "head of Mr Tull", "arm of Mr Tull", "coat of Mr Tull", "leg of Mr Tull", "hat of somebody who holds on", "head of somebody who holds on", "arm of somebody who holds on", "coat of somebody who holds on", "leg of somebody who holds on", "pan", "spoon", "horseshoe", "bicycle", "key", "wheel", "poker", "railing", "line behind it", "spire", "church", "chimney", "roof of a house", "door of a house", "wall of a house", "ground", "wall of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Atom", "membrane": "Filings", "cytoplasm": ("Coin", "rays"), "sky": "Beacon"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Goose", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
