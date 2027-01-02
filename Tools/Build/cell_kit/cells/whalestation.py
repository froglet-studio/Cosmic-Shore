"""A station under a mountain, on a river, where the trains are whales."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "whalestation"
SEED = 6481
NAME = "Mind the Tongue"
DESCRIPTION = "The core is the ten past eight, and she is nearly full. You get on at the front. She comes in, and she opens, and you say good morning, and you mind the tongue. There are eleven of them on this line, and they are very good. You can not have one at every station, because they only stop where there is room to breathe. That is what the noise is. It goes right up to the roof, and there is a man with an umbrella who has never got used to it. Then she shuts, and it goes dark, and somebody always says, ooh. Everybody has got a place. There is a lady who has had the same rib since she was at school. Nobody talks. If you hum, she hums, and then you are all late. That small one is the school service, and she is new, and she has got the hiccups. And there is a notice up, and it says, please do not eat on the whales. It took a long time to get the words right. On the first day it was the other way about. It was only a misunderstanding, and everybody got their hat back."
ORIGIN = {
    "maker": "a very large whale with her mouth open",
    "today": "a station in a cave where whales come in along an underground river",
    "needs": "a very large whale with her mouth open, people on her tongue with newspapers, a number over her eyes, a tail that comes up over her back, flippers, a spout, a small whale with children on it, two platforms with people in a row, benches, lamps, a clock, notices, a river, a tunnel lined with tiles",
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


RIVER = -430.0
PLATFORM = -270.0


def out(a):
    return np.array([math.sin(a), 0.0, math.cos(a)])


def whale(w):
    w.part = "tooth of the whale"
    for i in range(-6, 7): on(w, 0.088 * i, 0.12 - 0.0062 * i * i, 0.02 * i, (62, 38, 36), W.BLUE, 528)
    w.part = "lip of the whale"; [on(w, 0.66 * math.cos(b), -0.17 + 0.37 * math.sin(b), math.atan2(0.37 * math.cos(b), -0.66 * math.sin(b)), (36, 44, 48), JADE, 524) for b in np.arange(44) * math.tau / 44]
    w.part = "tongue of the whale"
    for j in range(5): [w.plate(np.array([54.0 * i, -196.0 - 5 * j - 5.2 * i * i, 486.0 + 46 * j]), UP, X, (43, 22, 51), GOLD if (i + j) % 4 else RUBY) for i in range(-3 + (j == 4), 4 - (j == 4))]
    for k, (x, z, T, U) in enumerate(((-118, 520, JADE, W.BLUE), (-40, 500, W.BLUE, JADE), (40, 515, JADE, RUBY), (118, 505, RUBY, JADE), (-70, 610, RUBY, W.BLUE), (82, 620, JADE, W.BLUE))): p = np.array([float(x), -186.0 - (z - 486) * 0.11, float(z)]); person(w, p, Z + X * 0.2 * math.sin(3 * k), 108, T, U, "somebody on the whale"); w.part = "newspaper"; k % 2 == 0 and [w.plate(p + UP * 62 + Z * 34 + X * 17 * v, W.unit(Z + X * 0.3 * v), UP, (32, 8, 42), W.BLUE) for v in (-1, 1)]
    w.part = "number of the whale"; [on(w, 0.05 * (2 - i), 0.62 - 0.042 * j, 0, (20, 20, 23), GOLD, 512) for j in range(7) for i in range(5) if GLYPH["8"][5 * j + i] == "1"]; w.part = "eye of the whale"
    for v in (-1, 1): on(w, 0.74 * v, 0.34, 0, (76, 24, 72), W.BLUE, 512); on(w, 0.735 * v, 0.33, 0, (38, 18, 38), RUBY, 534)
    inside = lambda d: d @ Z > 0.3 and (d[0] / 0.63) ** 2 + ((d[1] + 0.17) / 0.34) ** 2 < 1
    w.part = "whale"; shell(w, lambda d: RUBY if inside(d) else W.BLUE if d[1] < -0.42 and int(12 * d[0] + 20) % 2 else JADE, 37, 484.0, 42)


def rest_of_her(w):
    """She goes out behind, and her tail comes up over the top."""
    w.part = "tail of the whale"; tube(w, [np.array([0.0, 60.0, -470.0]), np.array([0.0, 190.0, -700.0]), np.array([0.0, 520.0, -800.0]), np.array([0.0, 790.0, -560.0]), np.array([0.0, 850.0, -200.0]), np.array([0.0, 800.0, 90.0])], lambda t: 285 * (1 - t) ** 1.25 + 46, 24, 38, 18, lambda t, j: W.BLUE if j % 7 == 0 else JADE, 41.0)
    w.part = "fluke of the whale"
    for v in (-1, 1):
        for j in range(8): t = (j + 0.5) / 8; c = np.array([v * 400 * t, 792 + 66 * math.sin(2.2 * t), 130 + 150 * t - 96 * t * t]); wide = 190 * (1 - t) ** 0.6 + 34; [w.plate(c + Z * wide * 0.27 * e, W.unit(UP + X * v * (-0.3 + 0.7 * t)), Z, (47, 24 - 2 * j, wide * 0.5), GOLD if j == 7 else JADE) for e in (-1, 1)]
    w.part = "flipper of the whale"
    for v in (-1, 1):
        for j in range(7): t = j / 6; c = np.array([v * (505 + 250 * t), -200.0 - 105 * t, 150.0 + 90 * t]); [w.plate(c + Z * 34 * e * (1 - 0.55 * t), W.unit(UP + X * v * 0.45), Z, (42, 26, 66 * (1 - 0.55 * t)), GOLD if j == 6 else JADE) for e in (-1, 1)]
    w.part = "breath of the whale"; dice = np.random.default_rng(3)
    for i in range(70): t = dice.random(); a = math.tau * dice.random(); r = 14 + 190 * t ** 2.2; w.plate(np.array([r * math.sin(a), 530 + 190 * t, 210 + r * math.cos(a)]), W.unit(UP + out(a)), out(a), (13, 13, 27), W.BLUE if i % 3 else GOLD)


def school(w):
    """The small one. She has got the hiccups."""
    c = np.array([-215.0, RIVER + 52, 830.0]); f = W.unit(np.array([0.35, 0.0, 1.0])); s = np.cross(UP, f); w.part = "eye of the small whale"; [w.plate(c + f * 62 + s * 74 * v + UP * 26, W.unit(s * v + f * 0.6), UP, (19, 13, 22), RUBY) for v in (-1, 1)]; w.part = "small whale"
    for j in range(8): t = j / 7; w.ring(c + f * (84 - 38 * j) + UP * 70 * max(0, t - 0.5) ** 2 * 3, f, (52, 78, 88, 86, 74, 56, 38, 22)[j], 35, 18, 12, W.BLUE if j == 3 else JADE)
    w.part = "fluke of the small whale"; [w.plate(c - f * 206 + UP * 62 + s * 40 * v, UP, W.unit(s * v - f * 0.4), (40, 13, 70), GOLD) for v in (-1, 1)]; [person(w, c + f * (50 - 44 * j) + UP * 90, f, 74, (RUBY, GOLD, RUBY)[j], W.BLUE, "one of the children", j == 1) for j in range(3)]; w.part = "hiccup"; [w.ring(c + f * 118 + UP * (70 + 30 * j) + s * 30 * j, Z, 12 + 5 * j, 11, 7, 8, GOLD) for j in range(3)]


def platforms(w):
    for v in (-1, 1):
        w.part = "edge of the platform"; [w.plate(np.array([v * 618.0, PLATFORM - 4, -640 + 80.0 * j]), UP, Z, (52, 40, 75), GOLD if j % 2 else RUBY) for j in range(17)]; w.part = "platform"
        for i in range(5):
            for j in range(16):
                x, z = v * (688 + 82 * i), -610 + 82.0 * j + 41 * (i % 2)
                if math.sqrt(x * x + z * z + PLATFORM ** 2) < 1110: w.plate(np.array([x, PLATFORM - 8, z]), UP, Z, (77, 16, 77), RUBY if (i + 2 * j) % 5 == 0 else W.BLUE)
        k = 0
        for j in range(17):
            z = 560 - 72.0 * j; x = v * (672 + 14 * (j % 3)); T, U = ((RUBY, GOLD), (GOLD, JADE), (JADE, GOLD), (RUBY, JADE))[(3 * j + (v > 0)) % 4]; person(w, np.array([x, PLATFORM + 2, z]), np.array([-v * 1.0, 0, 0.5]), 118 - 9 * (j % 4), T, U, "somebody who is waiting")
            if j % 2 == 0 and abs(z) < 420: person(w, np.array([v * 800.0, PLATFORM + 2, z + 30]), np.array([-v * 1.0, 0, -0.3]), 112, U, T, "somebody who is waiting")
            if j % 3 == 1: w.part = "bag"; w.plate(np.array([x + v * 52, PLATFORM + 20, z]), UP, Z, (24, 32, 44), U)
        for z in (-330.0, 60.0, 380.0): c = np.array([v * 860.0, PLATFORM + 2, z]); w.part = "bench"; w.plate(c + UP * 34, UP, Z, (52, 12, 150), GOLD); w.plate(c + UP * 70 + X * v * 28, X, UP, (150, 11, 50), GOLD); [w.plate(c + UP * 14 + Z * 60 * e, Z, UP, (44, 12, 26), JADE) for e in (-1, 1)]
        for z in (-500.0, -130.0, 220.0, 540.0): c = np.array([v * 770.0, PLATFORM + 2, z]); w.part = "lamp on the platform"; w.rod([c, c + UP * 208], 13, 13, 50, JADE); w.ring(c + UP * 226, UP, 32, 32, 12, 9, GOLD); w.ring(c + UP * 254, UP, 20, 20, 12, 7, GOLD)
    c = np.array([690.0, PLATFORM + 2, 640.0]); w.part = "umbrella on the platform"; w.rod([c + UP * 60, c + UP * 176], 9, 9, 38, W.BLUE); [w.ring(c + UP * (150 + 20 * j), UP, 78 - 25 * j, 19, 20, 12 - 2 * j, RUBY) for j in range(3)]; person(w, c - X * 4, np.array([-1.0, 0, 0.4]), 116, GOLD, JADE, "somebody who is waiting")


def tunnel(w):
    w.part = "notice on the wall"
    for v in (-1, 1):
        for k, z in enumerate((-420.0, -140.0, 140.0, 420.0)):
            r = math.sqrt(1096.0 ** 2 - z * z); b = 0.16; d = np.array([v * math.cos(b), math.sin(b), 0.0]); c = d * (r - 22) + Z * z; T = (RUBY, GOLD, JADE, GOLD)[k]; w.plate(c, d, UP, (170, 13, 210), T); [w.plate(c - d * 15 + UP * (66 - 34 * j), d, Z, (13, 10, 118 - 26 * (j % 2)), W.BLUE if T != W.BLUE else GOLD) for j in range(5)]
    w.part = "tile of the tunnel"
    for m in range(12):
        z = -660 + 104.0 * m; r = math.sqrt(1132.0 ** 2 - z * z); n = 25
        for i in range(n):
            b = -0.24 + (math.pi + 0.48) * (i + 0.5) / n; d = np.array([math.cos(b), math.sin(b), 0.0]); w.plate(d * r + Z * z, W.unit(d * r + Z * z), np.array([-math.sin(b), math.cos(b), 0.0]), (98, 26 if m % 4 == 0 else 14, r * (math.pi + 0.48) / n - 6), RUBY if m % 4 == 0 else GOLD if i in (3, 21) else JADE if (i + m) % 2 == 0 and i in (4, 20, 5, 19) else W.BLUE)
    w.part = "mouth of the tunnel"
    for j, r in enumerate((300, 400, 500)):
        n = int(math.tau * r / 82)
        for i in range(n):
            b = math.tau * i / n; p = np.array([r * math.cos(b), 60 + r * math.sin(b), 0.0])
            if p[1] > PLATFORM: w.plate(p - Z * math.sqrt(1125.0 ** 2 - p @ p), Z, np.array([-math.sin(b), math.cos(b), 0]), (88, 26 + 12 * (2 - j), 76), GOLD if j == 0 else RUBY if i % 2 else W.BLUE)
    c = np.array([420.0, 560.0, 470.0]); w.part = "clock of the station"; w.rod([c + UP * 80, c + UP * 320], 12, 12, 46, JADE); [w.plate(c + (X * math.cos(b) + UP * math.sin(b)) * 74, Z, UP * math.cos(b) - X * math.sin(b), (22, 30, 37), GOLD) for b in np.arange(12) * math.tau / 12]; w.plate(c, Z, UP, (106, 12, 106), W.BLUE); w.plate(c + Z * 12 + UP * 21, Z, UP, (12, 9, 50), RUBY); w.plate(c + Z * 12 - X * 15 + UP * -9, Z, W.unit(X + UP * 0.5), (12, 9, 36), RUBY)


def river(w):
    w.part = "river"
    for i in range(-6, 7):
        for j in range(-9, 11):
            x, z = 88.0 * i, 92.0 * j + 46 * (i % 2); p = np.array([x, RIVER - 14 + 13 * math.sin(0.9 * j + 1.1 * i), z])
            if np.linalg.norm(p) < 1090: w.plate(p, W.unit(UP + Z * 0.3 * math.cos(0.9 * j + 1.1 * i)), X, (86, 12, 80), JADE if (i + 2 * j) % 4 == 0 else W.BLUE)


def build(w):
    whale(w)
    rest_of_her(w)
    school(w)
    platforms(w)
    river(w)
    tunnel(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "number of the whale", "eye of the whale", "hat of somebody on the whale", "head of somebody on the whale", "arm of somebody on the whale", "coat of somebody on the whale", "leg of somebody on the whale", "newspaper", "tongue of the whale", "tooth of the whale", "lip of the whale", "fluke of the whale", "flipper of the whale", "breath of the whale", "tail of the whale", "whale", "eye of the small whale", "hiccup", "hat of one of the children", "head of one of the children", "arm of one of the children", "coat of one of the children", "leg of one of the children", "hat of somebody who is waiting", "head of somebody who is waiting", "arm of somebody who is waiting", "coat of somebody who is waiting", "leg of somebody who is waiting", "fluke of the small whale", "small whale", "bag", "bench", "lamp on the platform", "umbrella on the platform", "edge of the platform", "platform", "notice on the wall", "clock of the station", "river", "mouth of the tunnel", "tile of the tunnel")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Railway", "membrane": "Whales", "cytoplasm": ("Krill", "streams"), "sky": "Shafts"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Penguin", "element": "Mass", "count": 3},
    {"species": "Pelican", "element": "Time", "count": 3},
    {"species": "Osprey", "element": "Charge", "count": 4},
    {"species": "Pike", "element": "Space", "count": 4},
]
HIVES = []
