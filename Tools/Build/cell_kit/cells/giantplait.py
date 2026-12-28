"""A cave where a village is doing a giantess's hair."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "giantplait"
SEED = 6485
NAME = "It Takes Them Until Thursday"
DESCRIPTION = "The core is Hildegard, and she has got to sit still. It is two plaits, and it takes the whole of the village. There is a street to every strand. Everybody in Mill Lane gets hold of theirs and they run over the top of Church Street, and Church Street goes under, and then it is the bakers. They start on a Monday. The one on the left is done, it has got a bow on it, and that is the sail off a boat. They were half way down the other one yesterday when somebody asked her if it was too tight, and she shook her head. It was very good of her to say. They found most of them in the reeds. And it got to be Thursday, and it was finished, and it was lovely. Everybody was lying on the floor. And they fetched the pond, it takes sixty of them to hold it up, and they stood it so that she could see. And she had a look at the one side. And she had a look at the other side. She took her time over it. And she said, do you know, I think that I liked it down."
ORIGIN = {
    "maker": "the head of a giantess",
    "today": "a cave where a village plaits a giantess's hair",
    "needs": "the head of a giantess with a fringe and freckles, a finished plait with a bow, a plait that is half done with its three strands apart, people who carry the strands, a scaffold, a pond held up like a mirror, a comb as long as a street, hair pins, houses on the ledges, stones that hang",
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


def hildegard(w):
    w.part = "eye of Hildegard"
    for v in (-1, 1): on(w, 0.29 * v, 0.06, 0, (92, 22, 104), W.BLUE, 512); on(w, 0.29 * v + 0.04, 0.09, 0, (46, 16, 48), JADE, 534); [on(w, 0.29 * v + 0.052 * i, 0.215 + 0.01 * (1 - i * i), 0, (22, 22, 24), RUBY, 512) for i in (-1.5, -0.5, 0.5, 1.5)]
    w.part = "nose of Hildegard"; [on(w, 0.03 * i, -0.14 - 0.04 * abs(i), 0, (30, 34, 30), RUBY, 518) for i in (-1, 0, 1)]; w.part = "mouth of Hildegard"; [on(w, 0.054 * i, -0.36 + 0.007 * i * i, 0.14 * i, (24, 24, 28), RUBY, 512) for i in range(-3, 4)]
    w.part = "freckle"; [on(w, (0.3 + 0.055 * i) * v, -0.12 - 0.06 * j + 0.02 * (i % 2), 0, (14, 16, 14), GOLD, 510) for v in (-1, 1) for i in range(-1, 4) for j in (0, 1)]; w.part = "ear of Hildegard"; [w.ring(np.array([506.0 * v, 0.0, 90.0]) + X * v * 12 * j, X, 62 - 20 * j, 22, 20, 11, JADE) for v in (-1, 1) for j in (0, 1)]
    w.part = "fringe"
    for i in range(-11, 12):
        for j in range(3): x = 0.067 * i; y = math.sqrt(max(0.0, 1 - x * x)) * (0.70 - 0.105 * j) - 0.03 * (i % 2); on(w, x, min(y, 0.72), 0.045 * i * (1 if j else 0.5) + math.pi / 2, (30, 26 + 6 * (i % 2), 50), RUBY if i % 4 == 0 else GOLD, 508)
    w.part = "head of Hildegard"
    for m in range(37):
        v = math.pi * (m + 0.5) / 37; r = 487 * math.sin(v); n = max(6, int(math.tau * r / 41))
        for q in range(n):
            a = math.tau * (q + 0.5) / n; d = np.array([math.sin(a) * math.sin(v), math.cos(v), math.cos(a) * math.sin(v)]); face = d[2] > 0.16 and d[1] < 0.72; w.plate(d * 487, d, UP, (math.tau * r / n - 3, 13, math.pi * 487 / 37 - 3), (JADE if d[1] > -0.7 else RUBY) if face else W.BLUE if abs(d[0]) < 0.05 and d[1] > 0 else RUBY if q % 5 == 0 else GOLD)


def smooth(pts):
    p = np.array(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); line = []
    for i in range(1, len(p) - 2):
        for t in np.arange(0, 1, 0.05): line.append(0.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    line = np.array(line + [p[-2]]); far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]); return (lambda x: np.array([np.interp(x, far, line[:, i]) for i in range(3)])), far[-1]


STRANDS = ((GOLD, RUBY), (GOLD, W.BLUE), (RUBY, GOLD))


def hair(w, pts, r, T, U, name="strand of hair"):
    at, far = smooth(pts); n = int(far / 34); w.part = name
    for j in range(n): x = far * (j + 0.5) / n; w.ring(at(x), W.unit(at(min(far, x + 9)) - at(max(0, x - 9))), r(x / far), 31, 15, 9, U if j % 4 == 0 else T)
    return at, far


def plait(w, pts, upto, turn=430.0):
    """Three strands, over and under. Returns where each of them is at the end."""
    at, far = smooth(pts); ends = []
    for k, (T, U) in enumerate(STRANDS):
        line = []
        for x in np.arange(0, far * upto + 1, 24.0): f = W.unit(at(min(far, x + 10)) - at(max(0, x - 10))); s = W.unit(np.cross(f, UP + 0.3 * Z)); u = np.cross(s, f); b = math.tau * (x / turn + k / 3); line.append(at(x) + s * 80 * math.sin(b) + u * 44 * math.sin(2 * b))
        hair(w, line, lambda t: 45.0, T, U); ends.append(line[-1])
    return ends


def carriers(w, at, far, lo, n, k, floor=None):
    """A street of people with a strand on their shoulders."""
    for i in range(n):
        x = lo + (far - lo - 30) * i / max(1, n - 1); p = at(x); f = W.unit((at(min(far, x + 12)) - at(max(0, x - 12))) * np.array([1, 0, 1])); s = np.cross(UP, f); T, U = ((JADE, GOLD), (RUBY, JADE), (JADE, RUBY))[k]; v = 1 if i % 2 else -1; person(w, np.array([p[0], floor, p[2]]) + s * 66 * v, f, 112 - 8 * (i % 3), T, U, "somebody with a strand", True)


def left(w):
    pts = [np.array([500.0, -70.0, -30.0]), np.array([650.0, -40.0, -20.0]), np.array([810.0, -170.0, 60.0]), np.array([860.0, -400.0, 210.0]), np.array([730.0, -520.0, 470.0]), np.array([480.0, -526.0, 700.0])]; plait(w, pts, 1.0)
    e = np.array([452.0, -520.0, 726.0]); f = W.unit(np.array([-0.75, 0.0, 0.66])); s = np.cross(UP, f); w.part = "bow on the plait"; w.ring(e + f * 6, f, 86, 40, 24, 13, JADE); w.ring(e + f * 6 + UP * 100, s, 30, 40, 20, 9, JADE)
    for v in (-1, 1):
        for j in range(5): t = j / 4; [w.plate(e + f * 6 + UP * (112 + 62 * t * h + 26 * t) + s * v * (36 + 40 * j), W.unit(f + UP * 0.2 * h), W.unit(s * v + UP * (0.6 * h if j < 3 else -0.5 * h)), (44, 13, 48), JADE if j % 2 == 0 else W.BLUE) for h in (-1, 1)]
    w.part = "end of the plait"; [w.plate(e + f * (62 + 34 * j) + (s * math.cos(b) + UP * math.sin(b)) * (44 + 9 * j), W.unit(s * math.cos(b) + UP * math.sin(b)), f, (24, 14, 34), RUBY if i % 3 == 0 else GOLD) for i, b in enumerate(np.arange(11) * math.tau / 11) for j in range(4)]


def right(w):
    pts = [np.array([-500.0, -70.0, -30.0]), np.array([-650.0, -40.0, -20.0]), np.array([-790.0, -150.0, 40.0]), np.array([-800.0, -290.0, 170.0]), np.array([-740.0, -360.0, 330.0])]; ends = plait(w, pts, 1.0); floor = GROUND + 6
    ways = ([np.array([-680.0, -440.0, 480.0]), np.array([-520.0, -478.0, 650.0]), np.array([-300.0, -478.0, 780.0]), np.array([-60.0, -478.0, 860.0]), np.array([160.0, -478.0, 880.0])], [np.array([-820.0, -330.0, 440.0]), np.array([-860.0, -330.0, 560.0]), np.array([-700.0, -330.0, 740.0]), np.array([-500.0, -330.0, 880.0])], [np.array([-820.0, -190.0, 380.0]), np.array([-890.0, 0.0, 330.0]), np.array([-930.0, 110.0, 180.0]), np.array([-960.0, 110.0, -40.0]), np.array([-900.0, 110.0, -280.0])])
    for k, way in enumerate(ways):
        at, far = hair(w, [ends[k]] + way, lambda t: 44 - 14 * t, *STRANDS[k]); carriers(w, at, far, 260 if k == 0 else 210 if k == 1 else 330, (15, 9, 9)[k], k, (floor, -430.0, 14.0)[k]); d = W.unit(at(far) - at(far - 12)); w.part = "end of a strand"; [w.plate(at(far) + d * (20 + 26 * j) + W.unit(np.cross(d, UP)) * 16 * e, UP, W.unit(d + W.unit(np.cross(d, UP)) * 0.3 * e), (15, 12, 28), GOLD) for j in range(2) for e in (-1, 0, 1)]
        if k == 0: continue
        w.part = "scaffold"; y = -430.0 if k == 1 else 14.0; n = int((far - 200) / 84)
        for i in range(n):
            x = 190 + (far - 180) * i / n; p = at(x); f = W.unit((at(min(far, x + 12)) - at(max(0, x - 12))) * np.array([1, 0, 1])); s = np.cross(UP, f)
            [w.plate(np.array([p[0], y - 10, p[2]]) + s * 62 * v, UP, f, (104, 13, 80), GOLD if (i + (v > 0)) % 3 == 0 else W.BLUE) for v in (-1, 1)]
            if i % 2 == 0: [w.rod([np.array([p[0], GROUND + 6, p[2]]) + s * 96 * v, np.array([p[0], y - 22, p[2]]) + s * 96 * v], 14, 14, 62, JADE) for v in (-1, 1)]


def pond(w):
    """It takes sixty of them."""
    c = np.array([560.0, 440.0, 620.0]); n = W.unit(-c + np.array([0, 60.0, 260.0])); s = W.unit(np.cross(UP, n)); u = np.cross(n, s); w.part = "pond"
    for m, r in enumerate((28, 78, 128)): k = (4, 9, 15)[m]; [w.plate(c + (s * math.cos(b) + u * math.sin(b)) * r, n, -s * math.sin(b) + u * math.cos(b), (48, 13, math.tau * r / k - 4), JADE if (i + m) % 3 else W.BLUE) for i, b in enumerate(np.arange(k) * math.tau / k)]
    w.part = "edge of the pond"; [w.plate(c + (s * math.cos(b) + u * math.sin(b)) * 170 + n * 6, n, -s * math.sin(b) + u * math.cos(b), (30, 26, 50), GOLD if i % 2 else RUBY) for i, b in enumerate(np.arange(20) * math.tau / 20)]; w.part = "reed"; [w.plate(c + (s * math.cos(b) + u * math.sin(b)) * 196 + n * 20, s, W.unit(u + n * 0.3), (9, 9, 58), JADE) for b in np.linspace(0.3, 2.8, 9)]
    for v in (-1, 1): a = c - u * 170 + s * 120 * v; w.part = "ladder to the pond"; b = np.array([a[0] * 1.06, GROUND + 6, a[2] * 1.06 - 20]); [w.rod([b + X * 20 * e, a + X * 20 * e], 11, 11, 62, GOLD) for e in (-1, 1)]; [w.plate(b + (a - b) * t, Z, X, (9, 9, 36), RUBY) for t in np.linspace(0.04, 0.96, 17)]; [person(w, b + (a - b) * t + Z * 26, -Z, 96, (RUBY, JADE)[i % 2], GOLD, "somebody with the pond", True) for i, t in enumerate((0.16, 0.4, 0.64, 0.86))]


def village(w):
    w.part = "comb"; c = np.array([330.0, GROUND + 24, 430.0]); q = W.unit(np.array([0.8, 0.0, -0.6])); p = np.cross(UP, q); [w.plate(c + q * 62 * i, UP, q, (52, 24, 59), RUBY) for i in range(-3, 4)]; [w.plate(c + q * 27 * i + p * 74, UP, p, (14, 18, 94), GOLD) for i in range(-7, 8)]
    for i, (x, z) in enumerate(((-150, 600), (-330, 470), (120, 560))): w.part = "hair pin"; c = np.array([float(x), GROUND + 12, float(z)]); q = out(1.2 * i + 0.4); [w.rod([c + np.cross(UP, q) * 15 * v, c + np.cross(UP, q) * 15 * v + q * 130], 9, 9, 44, JADE) for v in (-1, 1)]; w.plate(c, q, np.cross(UP, q), (9, 9, 38), JADE)
    for i in range(24):
        a = 1.9 + 0.105 * i; y = (-250, 20, 300)[i % 3]; r = (1010, 1040, 990)[i % 3]; o = -out(a); q = np.cross(UP, o); c = out(a) * (r - 46) + UP * y; T = (GOLD, JADE, RUBY)[(i // 3) % 3]; U = (RUBY, GOLD, JADE)[(i // 3) % 3]; h = 84 + 20 * (i % 2); w.part = "window of a house"; [w.plate(c + o * 39 + UP * 50 + q * 22 * v, o, UP, (18, 10, 24), W.BLUE) for v in (-1, 1)]; w.part = "house"; w.plate(c + UP * h / 2, UP, q, (66, h, 92), T); w.part = "roof of a house"; [w.plate(c + UP * (h + 19) + q * 27 * v, W.unit(UP + q * v * 0.8), W.unit(q * v - UP * 0.8), (76, 10, 70), U) for v in (-1, 1)]; w.part = "ledge of the village"; [w.plate(c - UP * 16 + q * 46 * v, UP, q, (128, 24, 88), W.BLUE) for v in (-1, 1)]


def rock(w):
    for m in range(18):
        v = 0.07 + 0.1305 * m; r = 1138 * math.sin(v); n = max(5, int(math.tau * r / 150)); w.part = "wall of the cave"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v)
            if abs((a + math.pi) % math.tau - math.pi) < 1.0 and d[1] < 0.78: continue
            h = 15 + 24 * ((5 * i + 3 * m) % 4); w.plate(d * (1142 - h / 2), d, np.cross(UP, d), (142, h, math.tau * r / n - 8), JADE if m % 6 == 1 else RUBY if (2 * i + 3 * m) % 13 == 6 else W.BLUE)
    w.part = "stone that hangs"
    for i, v in enumerate(np.linspace(0.12, 0.9, 30)):
        d = math.sin(v) * out(2.4 * i) + UP * math.cos(v); h = 90 + 46 * (i % 4); [w.ring(d * 1096 - UP * h * (j + 0.5) / 4, UP, 44 * (1 - j / 4.4), h / 4 - 3, 14, 7, JADE if j == 3 else W.BLUE) for j in range(4)]


def build(w):
    hildegard(w)
    left(w)
    right(w)
    pond(w)
    village(w)
    rock(w)
    w.part = "floor of the cave"; ground(w, lambda m, q: JADE if (m + q) % 7 == 0 else RUBY if (m + q) % 7 == 4 else W.BLUE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of Hildegard", "nose of Hildegard", "mouth of Hildegard", "freckle", "ear of Hildegard", "fringe", "head of Hildegard", "bow on the plait", "end of the plait", "strand of hair", "end of a strand", "hat of somebody with a strand", "head of somebody with a strand", "arm of somebody with a strand", "coat of somebody with a strand", "leg of somebody with a strand", "hat of somebody with the pond", "head of somebody with the pond", "arm of somebody with the pond", "coat of somebody with the pond", "leg of somebody with the pond", "edge of the pond", "pond", "reed", "ladder to the pond", "scaffold", "comb", "hair pin", "window of a house", "house", "roof of a house", "ledge of the village", "stone that hangs", "wall of the cave", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windings", "membrane": "Knitting", "cytoplasm": ("Shaving", "braid"), "sky": "Dawn"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Gallus", "element": "Space", "count": 3},
]
HIVES = []
