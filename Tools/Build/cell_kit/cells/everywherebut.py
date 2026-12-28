"""A small island in a cave with forty holes in it and one heap."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, turned, line

KEY = "everywherebut"
SEED = 6592
NAME = "It Is Not Under There, That Is Only Our Heap"
DESCRIPTION = "The core is the heap. They have got a map, and it says that there is a cross, and you dig under the cross. They have dug forty holes. The captain has been very fair about it, everybody has had a go, and they have been down as far as the wet bit. There is a lot of sand in a hole. Nobody tells you that. So they had to have somewhere to put it, and on the first day somebody found a good flat bit in the middle, with some old planks on it, where it would not be in the way. It has got quite big. You can still see the ends of the planks. The captain has turned the map round again. He says that he will know it when he sees it. The new boy put his hand up on Tuesday, and he said, sir, what is under the heap. They did laugh. They have let him off the washing up, he said it so nicely. Fly underneath and have a look."
ORIGIN = {
    "maker": "a very large heap of sand with a spade in it",
    "today": "a small island in a cave with forty holes in it, and the thing that they want is under the heap",
    "needs": "a very large heap with a spade stuck in it, the ends of a cross made of planks that come out from under it, a round island with holes in the sand, ladders, pirates who dig, sand that flies up, a captain with a beard and a big hat and a map, palm trees with nuts, a chest with coins and crowns under the island, a ship with sails and a flag, a parrot, waves, the wall of a cave",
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
SAND = -640.0
HOLES = [(0.31 + math.tau * i / 12, 735.0) for i in range(12)]


def heap(w):
    w.part = "handle of the spade"; [on(w, 0.20 - 0.105 * i, 0.10 + 0.150 * i, 2.18, (26, 20, 86), RUBY, 513) for i in range(3)]; on(w, -0.10, 0.53, 2.18 + math.pi / 2, (30, 22, 130), RUBY, 516)
    w.part = "blade of the spade"; [on(w, 0.27 + 0.075 * i, 0.0 - 0.107 * i, 2.18 + math.pi / 2, (62, 18, 170 - 14 * i * i), W.BLUE, 512) for i in range(4)]
    w.part = "stone in the heap"
    for i in range(34): a = 2.4 * i + 1.9; e = -0.7 + 1.5 * ((i * 0.618) % 1); d = out(a) * math.cos(e) + UP * math.sin(e); d[2] < 0.75 and w.plate(d * 509, d, W.unit(np.cross(d, UP) + UP * math.sin(i)), (30, 18, 44), RUBY if i % 3 else JADE)
    w.part = "very large heap"; shell(w, lambda d: W.BLUE if (d[1] * 9 + 1.3 * math.sin(4 * math.atan2(d[0], d[2]))) % 3 < 0.5 else GOLD, 37, 484.0, 46)
    w.part = "bottom of the heap"
    for y, r in ((-616, 590), (-566, 530), (-516, 468), (-466, 412), (-420, 372)): n = int(math.tau * r / 74); [w.plate(out(b) * r + UP * y, W.unit(out(b) + UP * 0.9), np.cross(UP, out(b)), (62, 22, math.tau * r / n - 4), GOLD if (i + y) % 3 else W.BLUE) for i in range(n) for b in (math.tau * i / n,)]


def cross(w):
    w.part = "cross made of planks"
    for i in range(4): a = math.pi * (0.25 + 0.5 * i); g = np.cross(UP, out(a)); [w.plate(out(a) * (640 + 74 * j) + g * 36 * e + UP * (SAND + 20), UP, out(a), (68, 26, 70), RUBY) for j in range(3) for e in (-1, 1)]


def island(w):
    pits = [out(a) * r for a, r in HOLES]; w.part = "edge of a hole"; [w.ring(p + UP * (SAND + 6), UP, 60, 24, 18, 14, W.BLUE) for p in pits]; w.part = "inside of a hole"; [w.ring(p + UP * (SAND - 40 - 48 * j), UP, 54, 45, 13, 12, JADE if j % 2 else GOLD) for i, p in enumerate(pits) for j in range(2 + i % 3) if np.linalg.norm(p + UP * (SAND - 70 - 48 * j)) < 1090]
    w.part = "sand of the island"
    for j in range(12):
        r = 60 + 66.0 * j; n = max(6, int(math.tau * r / 92))
        for i in range(n): p = out(math.tau * (i + 0.5 * (j % 2)) / n) * r; min(np.linalg.norm(p - q) for q in pits) > 96 and w.plate(p + UP * (SAND - 12 - (20 if j == 11 else 0)), UP, W.unit(p), (math.tau * r / n - 4, 18, 62), (GOLD, JADE, W.BLUE, GOLD, W.BLUE)[(i * 3 + j) % 5])
    for i, p in enumerate(pits):
        f = W.unit(p); s = np.cross(UP, f); T = (JADE, RUBY)[i % 2]; w.part = "pirate in a hole"; q = p + UP * SAND; w.ring(q + UP * 26, UP, 22, 66, 14, 10, T); w.ring(q + UP * 78, UP, 16, 32, 13, 8, W.BLUE); w.plate(q + UP * 104, UP, s, (48, 13, 58), RUBY if T == JADE else JADE); w.part = "spade of a pirate"; d = W.unit(UP * 0.8 + s); [w.plate(q + s * 34 + d * (22 + 30 * k) + f * 18, f, d, (10, 10, 28), GOLD) for k in range(4)]; w.plate(q + s * 34 + d * 150 + f * 18, f, d, (40, 10, 48), W.BLUE); w.part = "sand that flies up"; [w.plate(q + s * (160 + 26 * k) + UP * (150 + 74 * k - 8.5 * k * k) + f * 18 * math.sin(2 * k), W.unit(UP + s * math.sin(k)), W.unit(f + s), (20, 14, 24), GOLD) for k in range(7) if np.linalg.norm(q + s * (160 + 26 * k) + UP * (150 + 74 * k - 8.5 * k * k)) < 1080]
        w.part = "ladder in a hole"; [w.plate(p - f * 40 + UP * (SAND + 40 - 30 * k), f, s, (9, 9, 34), RUBY) for k in range(4)]


def captain(w):
    c = np.array([-560.0, -330.0, 470.0]); f = W.unit(np.array([0.30, 0.0, 1.0])); s = np.cross(UP, f); w.part = "coat of the captain"; [w.ring(c + UP * (-250 + 44 * j), UP, 132 - 8 * j, 41, 24, 20, RUBY) for j in range(7)]; w.part = "button of the captain"; [w.ring(c + f * (152 - 8 * j) + UP * (-228 + 44 * j), f, 10, 12, 9, 7, GOLD) for j in (1, 3, 5)]
    h = c + UP * 118; w.part = "face of the captain"; [w.ring(h + UP * 38 * j, UP, 66, 36, 24, 14, GOLD) for j in range(-1, 3)]; w.part = "beard of the captain"; [w.plate(h + f * (82 - 5 * abs(k)) + s * 21 * k + UP * (-26 - 19 * j), W.unit(f + s * 0.12 * k), UP, (19, 13, 17), JADE) for k in range(-3, 4) for j in range(5 - abs(k))]; w.part = "eye of the captain"; w.ring(h + f * 80 + s * 28 + UP * 44, f, 9, 13, 11, 8, W.BLUE); w.ring(h + f * 80 - s * 28 + UP * 44, f, 14, 13, 24, 8, JADE); w.part = "nose of the captain"; w.plate(h + f * 88 + UP * 16, f, UP, (20, 30, 40), RUBY)
    w.part = "hat of the captain"; [w.plate(h + s * 27 * k + UP * (112 + 40 * j + 10 * abs(k) * (j == 0)) + f * (62 - 6 * abs(k)), f, UP, (26, 20, 38), RUBY if j else GOLD) for j in range(4) for k in range(-4, 5) if abs(k) <= 4.6 - 1.2 * j]; w.part = "badge on the hat"; [w.plate(h + f * 80 + UP * 172, f, W.unit(s * v + UP), (11, 10, 52), W.BLUE) for v in (-1, 1)]
    m = c + f * 215 + s * 20 - UP * 40; w.part = "line on the map"; [w.plate(m + f * 12 + s * (-86 + 25 * k) + UP * (34 * math.sin(1.1 * k) - 10), f, W.unit(s + UP * 0.6 * math.cos(1.1 * k)), (9, 7, 16), JADE) for k in range(6)]; [w.plate(m + f * 12 + s * 82 + UP * 30, f, W.unit(s * v + UP), (12, 8, 50), RUBY) for v in (-1, 1)]; w.part = "map"; [w.plate(m + s * 52 * k + UP * 48 * j, W.unit(f + s * 0.12 * k), s, (45, 12, 49), W.BLUE) for k in range(-2, 3) for j in range(-1, 2)]
    w.part = "arm of the captain"; [w.rod([c + s * 128 * v + UP * 26, c + s * 170 * v + f * 110 - UP * 50, m + s * 148 * v], 42, 42, 46, RUBY) for v in (-1, 1)]; w.part = "hand of the captain"; [w.ring(m + s * 146 * v + f * 4, f, 13, 26, 13, 7, GOLD) for v in (-1, 1)]


def treasure(w):
    c = np.array([0.0, -880.0, 0.0]); w.part = "crown"; [w.ring(c + UP * 112 + X * 112 * v, UP, 42, 22, 11, 14, JADE) for v in (-1, 0, 1)]; [w.plate(c + UP * 140 + X * 112 * v + out(b) * 42, out(b), UP, (13, 9, 30), JADE) for v in (-1, 0, 1) for b in np.arange(7) * math.tau / 7]
    w.part = "coin"
    for i in range(90): a = 2.4 * i; r = 24 * math.sqrt(i); w.ring(c + np.array([math.sin(a) * r * 0.95, 66 + 22 * math.cos(i), math.cos(a) * r * 0.55]), W.unit(UP + out(a) * 0.5), 12, 10, 9, 6, GOLD)
    w.part = "chest"; [w.plate(c + np.array([x, y, 150.0 * v]), Z, X, (56, 22, 80), RUBY if (k + j) % 4 else GOLD) for v in (-1, 1) for k, x in enumerate(np.arange(-3, 4) * 84.0) for j, y in enumerate((-100.0, -40.0, 20.0))]; [w.plate(c + np.array([304.0 * v, y, z]), X, Z, (56, 22, 70), GOLD) for v in (-1, 1) for y in (-100.0, -40.0, 20.0) for z in (-110.0, -37.0, 37.0, 110.0)]; [w.plate(c + np.array([84.0 * k, -138, 72.0 * j]), UP, X, (68, 18, 80), RUBY) for k in range(-3, 4) for j in (-1.5, -0.5, 0.5, 1.5)]


def palms(w):
    for i, (a, high) in enumerate(((1.12, 560), (1.95, 700), (2.75, 760), (-2.6, 720), (-1.85, 680), (-1.15, 380))):
        p = out(a) * 690 + UP * SAND; lean = np.cross(UP, out(a)) * 70 * (-1) ** i; n = int(high / 40); w.part = "trunk of a palm"; [w.ring(p + UP * (20 + 40 * j) + lean * (j / n) ** 2, UP, 20 - 0.5 * j, 36, 14, 9, RUBY if j % 2 else GOLD) for j in range(n)]; t = p + UP * (high + 22) + lean; w.part = "nut"; [w.ring(t + out(b) * 34 - UP * 26, UP, 12, 26, 13, 7, RUBY) for b in (0.3, 2.4, 4.5)]; w.part = "leaf of a palm"
        for b in np.arange(9) * math.tau / 9:
            for k in range(6): q = t + out(b) * (22 + 31 * k) + UP * (16 * k - 6.5 * k * k); np.linalg.norm(q) < 1085 and w.plate(q, W.unit(UP + out(b) * 0.38 * (k - 1.2)), W.unit(out(b) - UP * 0.38 * (k - 1.2)), (40 - 5 * k, 9, 32), JADE)


def ship(w):
    c = np.array([560.0, 60.0, -700.0]); k = W.unit(np.array([0.8, 0, 0.6])); g = np.cross(UP, k); w.part = "side of the ship"
    for j in range(4): long = 160 + 24 * j; n = 7; [w.plate(c + k * long * (2 * (i + 0.5) / n - 1) + g * v * (36 + 9 * j) * math.sqrt(1 - (2 * (i + 0.5) / n - 1) ** 2) + UP * (30 * j - 30), W.unit(g * v + k * 0.6 * (2 * (i + 0.5) / n - 1)), k, (27, 14, 2 * long / n - 2), RUBY if j % 2 else GOLD) for i in range(n) for v in (-1, 1)]
    for x, high in ((-92, 250), (30, 300), (130, 210)): w.part = "mast"; [w.plate(c + k * x + UP * (84 + 50 * j), k, UP, (15, 15, 47), RUBY) for j in range(int(high / 50))]; w.part = "sail"; [w.plate(c + k * (x + 20 + 9 * math.cos(1.2 * e)) + g * 40 * e + UP * (128 + 62 * j), W.unit(k + g * 0.2 * e), UP, (38, 10, 56), W.BLUE if (e + j) % 2 else JADE) for j in range(int(high / 72)) for e in (-1, 0, 1)]
    w.part = "wave"
    for j in range(5):
        for i in range(34): a = 1.05 + 4.18 * i / 33; r = 880 + 22.0 * j; y = -420 + 70 * j + 26 * math.sin(1.5 * i + 1.2 * j); np.linalg.norm(out(a) * r + UP * y) < 1090 and w.plate(out(a) * r + UP * y, W.unit(UP - out(a) * 0.8), np.cross(UP, out(a)), (34, 13, math.tau * r * 0.0165), JADE if j % 2 else W.BLUE)
    w.part = "parrot"
    for i in range(16): a = 2.4 * i; e = 0.25 + 0.62 * ((i * 0.618) % 1); d = out(a) * math.cos(e) + UP * math.sin(e); p = d * (690 + 170 * ((i * 0.377) % 1)); g = np.cross(UP, out(a)); h = out(a + 1.2); w.ring(p, h, 12, 40, 11, 7, RUBY); [w.plate(p + g * (24 + 28 * k) * v + UP * (10 + 8 * k), W.unit(UP - g * 0.4 * v), g * v, (30 - 8 * k, 8, 27), JADE if k else GOLD) for v in (-1, 1) for k in (0, 1)]; w.plate(p - h * 44, UP, h, (17, 7, 44), JADE)


def cave(w):
    for m in range(18):
        v = 0.12 + 0.135 * m; r = 1150 * math.sin(v); n = max(5, int(math.tau * r / 146)); w.part = "wall of the cave"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v)
            if (d[2] > 0.62 and m > 3) or d[1] < -0.72: continue
            h = 12 + 13 * ((5 * i + 3 * m) % 4); w.plate(d * (1158 - h / 2), d, np.cross(UP, d), (142, h, math.tau * r / n - 8), PATCH if (i + 2 * m) % 12 == 0 else ROCK)


def build(w):
    heap(w)
    cross(w)
    captain(w)
    palms(w)
    island(w)
    treasure(w)
    ship(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "handle of the spade", "blade of the spade", "stone in the heap", "very large heap", "cross made of planks", "eye of the captain", "nose of the captain", "beard of the captain", "badge on the hat", "hat of the captain", "face of the captain", "button of the captain", "line on the map", "hand of the captain", "map", "arm of the captain", "coat of the captain", "crown", "coin", "chest", "pirate in a hole", "spade of a pirate", "sand that flies up", "ladder in a hole", "edge of a hole", "inside of a hole", "nut", "leaf of a palm", "trunk of a palm", "bottom of the heap", "sail", "mast", "side of the ship", "parrot", "sand of the island", "wave", "wall of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Koi", "membrane": "Kelp", "cytoplasm": ("Coin", "streams"), "sky": "Shallows"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Macaw", "element": "Mass", "count": 4},
    {"species": "Pelican", "element": "Time", "count": 3},
    {"species": "Otter", "element": "Charge", "count": 3},
    {"species": "Egret", "element": "Space", "count": 4},
]
HIVES = []
