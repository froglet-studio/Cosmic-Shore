"""A beach in a cave, at ten past two, with a wave that came in to break at two."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "wavehold"
SEED = 6520
NAME = "It Does Not Like to Wake Him"
DESCRIPTION = "The core is his tummy. It goes up and down. The wave has come all of the way from Portugal. It has been getting ready for nine days, and it stood right up, and it went over at the top and it was going to be a very good one. And then it looked down. He has got his newspaper on his face. He has got odd shoes by him, very neat, with a sock in each. So it has stopped. It is holding itself up. It has got a boat on it, and the man in the boat has got his finger on his lips. The gulls are walking. A little bit came off the end and landed on his foot, and he said, not now, Maureen, and they all kept very still. There is another wave behind it that wants to know what is going on."
ORIGIN = {
    "maker": "the tummy of a man who is asleep",
    "today": "a beach under a wave that has stopped just before it breaks",
    "needs": "a large round tummy in striped swimming trunks with a bow, two legs with the soles of the feet towards you, a head under a newspaper, a wave that stands up behind him and all the way round him and curls over at the top, foam that hangs from the edge of it, fish in the water of it, a boat with a man in it, a surfer who stands still, gulls, a towel, a sand castle, a bucket, two shoes, a crab, sand in ripples",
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


SAND = -640.0
WAIST = W.unit(Z * 0.80 - UP * 0.60)


def tummy(w):
    n = WAIST; s = X; t = np.cross(n, s); w.part = "navel"; d = W.unit(np.array([0.0, 0.70, 0.71])); [w.ring(d * (512 + 7 * (j % 2)), d, 17 + 22 * j, 15, 20, 7 + 5 * j, RUBY) for j in range(2)]
    w.part = "waist band"; e = 0.40; q = math.sqrt(1 - e * e)
    for i in range(48): b = math.tau * i / 48; d = W.unit((s * math.cos(b) + t * math.sin(b)) * q + n * e); w.plate(d * 511, d, t * math.cos(b) - s * math.sin(b), (46, 16, 56), RUBY)
    w.part = "bow"; f = W.unit(n * e + W.unit(UP - n * (UP @ n)) * q); u = W.unit(np.cross(X, f)); [w.plate(f * 530 + X * v * (30 + 26 * j) + u * (10 - 24 * j), f, W.unit(X * v + u * (0.5 - j)), (15, 15, 50), W.BLUE) for v in (-1, 1) for j in (0, 1)]; w.plate(f * 532, f, X, (20, 20, 22), GOLD)
    w.part = "tummy"; shell(w, lambda d: (JADE if int((math.atan2(d @ t, d @ s) / math.tau + 1) * 26) % 2 else W.BLUE) if d @ n > 0.42 else GOLD, 35, 484.0, 48)


def man(w):
    for v in (-1, 1):
        q = "the man who is asleep"; w.part = "leg of " + q; tube(w, [np.array([255.0 * v, -350.0, 500.0]), np.array([285.0 * v, -420.0, 580.0]), np.array([312.0 * v, -480.0, 660.0])], lambda t: 104 - 40 * t, 13, 58, 18, lambda t, j: GOLD, 60)
        c = np.array([318.0 * v, -400.0, 712.0]); n = W.unit(Z + UP * 0.12); g = W.unit(UP + X * v * 0.28 - n * 0.12); s = np.cross(n, g); w.part = "sole of the foot"
        for j, wide in enumerate((62, 74, 70, 84, 98)): [w.plate(c + g * (-84 + 40 * j) + s * wide * 0.26 * e, n, s, (37, 22, wide * 0.49), GOLD if j != 2 else RUBY) for e in (-1, 1)]
        w.part = "toe"; [w.ring(c + g * (118 - 5 * i) + s * v * (-42 + 21 * i), n, 11 - 1.2 * i, 26, 9, 7, GOLD) for i in range(5)]
        w.part = "arm of " + q; tube(w, [np.array([470.0 * v, -330.0, -360.0]), np.array([660.0 * v, -440.0, -170.0]), np.array([690.0 * v, -570.0, 90.0])], lambda t: 72 - 26 * t, 11, 54, 17, lambda t, j: GOLD, 56); w.part = "finger"; h = np.array([695.0 * v, -590.0, 130.0]); [w.rod([h + X * (-36 + 18 * i), h + X * (-44 + 22 * i) + Z * (62 - 5 * abs(i - 2))], 13, 13, 30, GOLD) for i in range(5)]
    c = np.array([0.0, -330.0, -800.0]); w.part = "head"; [w.ring(c + Z * (-90 + 36 * j), Z, (70, 108, 122, 118, 96, 64)[j], 33, 17, 16, GOLD) for j in range(6)]; w.part = "newspaper"
    for v in (-1, 1): n = W.unit(UP + X * 0.6 * v); f = W.unit(X * v - UP * 0.6); [w.plate(c + UP * 165 + f * (30 + 56 * i) + Z * (-90 + 60 * j), n, Z, (52, 9, 56), W.BLUE if (i + j) % 3 else JADE) for i in range(3) for j in range(4)]
    w.part = "shoe"
    for v, T in ((-1, RUBY), (1, JADE)): p = np.array([-560.0 + 40 * v, SAND + 26, 610.0]); w.plate(p, UP, Z, (52, 30, 124), T); w.plate(p + UP * 32 - Z * 26, UP, Z, (46, 28, 66), T); w.part = "sock"; w.ring(p + UP * 58 - Z * 28, UP, 17, 30, 8, 8, W.BLUE); w.part = "shoe"


def lip(a):
    """How far up the wave has got, a round from behind him."""
    return 1.16 - 0.62 * (abs(a) / 2.1) ** 2.2 + 0.035 * math.sin(9 * a)


def around(a, t, r):
    """A place in the wave. a goes round from behind him and t goes up."""
    return (np.array([math.sin(a), 0.0, -math.cos(a)]) * math.cos(t) + UP * math.sin(t)) * r


def crest(a, q):
    """The curl along the top edge, that leans in over him. q goes from 0 to 1 round it."""
    t = lip(a); d = around(a, t, 1.0); f = around(a, t + math.pi / 2, 1.0); R = 175 - 40 * abs(a) / 2.1; g = 3.6 * q; return d * 1128 - d * R + (d * math.cos(g) + f * math.sin(g)) * R * (1 - 0.3 * q)


def wave(w):
    N = 46; low = -0.58
    for i in range(N):
        a0, a1 = -2.1 + 4.2 * i / N, -2.1 + 4.2 * (i + 1) / N; a = (a0 + a1) / 2; rows = max(5, int((lip(a) - low) * 1130 / 128)); w.part = "water of the wave"
        for j in range(rows):
            t0, t1 = low + (lip(a) - low) * j / rows, low + (lip(a) - low) * (j + 1) / rows; t = (t0 + t1) / 2; d = around(a, t, 1.0); w.plate(d * (1138 + 5 * ((i * 7 + j) % 3)), d, around(a, t + math.pi / 2, 1.0), (1138 * math.cos(t) * 4.2 / N - 7, 13, 1138 * (t1 - t0) - 6), JADE if (2 * i + j) % 6 < 2 else RUBY if (5 * i + 3 * j) % 29 == 0 else W.BLUE)
        w.part = "curl of the wave"
        for j in range(6):
            p, q = crest(a, j / 6), crest(a, (j + 1) / 6); f = W.unit(q - p); s = W.unit(crest(a1, (j + 0.5) / 6) - crest(a0, (j + 0.5) / 6)); wide = np.linalg.norm(crest(a1, (j + 1) / 6) - crest(a0, (j + 1) / 6)); w.plate((p + q) / 2, W.unit(np.cross(s, f)), f, (max(14, wide - 6), 14, np.linalg.norm(q - p) - 4), W.BLUE if j > 3 else JADE if (i + j) % 2 else W.BLUE)
    w.part = "foam"
    for i in range(46):
        a = -2.05 + 4.1 * i / 45; p = crest(a, 1.0); L = 2 + (i * 5) % 4; n = W.unit(np.array([p[0], 0.0, p[2]]))
        for j in range(L): w.ring(p - UP * (14 + 33 * j), n, (19, 16, 12, 8, 6)[j], 22, 13, (9, 8, 7, 6, 6)[j], W.BLUE if j < L - 1 else GOLD)
    w.part = "drop"; [w.plate(np.array([-318.0 + 4 * i, -96.0 - 60 * i, 716.0]), Z, UP, (15, 15, 30), JADE) for i in range(3)]


def company(w):
    w.part = "fish"
    for i in range(24):
        p = around(-1.95 + 3.9 * i / 23, -0.22 + 0.21 * ((i * 3) % 5), 1092); n = -W.unit(p); f = W.unit(X * (1 if i % 2 else -1) + UP * 0.2); f = W.unit(f - n * (f @ n)); s = np.cross(n, f); T = (GOLD, RUBY)[i % 2]; w.plate(p, n, f, (34, 13, 62), T); w.plate(p + f * 40, n, f, (20, 12, 20), T); [w.plate(p - f * 44 + s * 13 * v, n, W.unit(-f + s * v), (12, 11, 32), T) for v in (-1, 1)]
    w.part = "boat"; c = np.array([560.0, 560.0, 330.0]); f = W.unit(Z - X * 0.5); s = np.cross(UP, f); [w.plate(c + s * (34 + 10 * j) * v + UP * 26 * j + f * 50 * (i - 1.5), W.unit(s * v - UP * 0.3), f, (24, 13, 47), GOLD if j else RUBY) for v in (-1, 1) for j in range(2) for i in range(4)]; w.plate(c - UP * 14, UP, f, (64, 14, 200), RUBY); [w.plate(c + f * 122 * v + UP * 20, f, UP, (40, 14, 62), RUBY) for v in (-1, 1)]; person(w, c - f * 20 - UP * 4, W.unit(Z - X), 156, JADE, GOLD, "the man in the boat", True); person(w, c + f * 66 - UP * 4, W.unit(Z - X), 128, RUBY, W.BLUE, "the man in the boat")
    w.part = "swell under the boat"; [w.ring(c - UP * (46 + 34 * j), UP, 118 + 26 * j - 9 * j * j, 24, 36, 16, JADE if j % 2 else W.BLUE) for j in range(4)]
    c = np.array([-640.0, 330.0, 420.0]); f = W.unit(np.array([0.5, -0.35, 0.6])); u = W.unit(UP - f * (UP @ f)); w.part = "surf board"; [w.plate(c + f * (-120 + 48 * i), u, f, ((22, 46, 56, 56, 46, 22)[i], 13, 45), RUBY if i % 2 else GOLD) for i in range(6)]; person(w, c + u * 9, W.unit(Z + X * 0.4), 176, JADE, RUBY, "the surfer", True)
    w.part = "swell under the surfer"; [w.ring(c - u * (34 + 32 * j), u, 104 + 22 * j - 8 * j * j, 24, 36, 15, JADE if j % 2 else W.BLUE) for j in range(4)]
    for i in range(9):
        a = (0.52, -0.62, 1.15, -1.2, 1.7, -1.75, 2.3, -2.35, 2.9)[i]; p = out(a) * (820 if i > 1 else 760) + UP * (SAND + 6); f = np.cross(UP, out(a)) * (1 if i % 2 else -1); w.part = "gull"; [w.plate(p + UP * 9 + f * 8 * v, UP, X, (7, 18, 7), GOLD) for v in (-1, 1)]; [w.plate(p + UP * (42 + 5 * j) + f * (-26 + 26 * j), UP, f, (34 - 6 * abs(j - 1), 36 - 8 * abs(j - 1), 25), W.BLUE if j else JADE) for j in range(3)]; w.plate(p + UP * 78 + f * 34, UP, f, (22, 30, 24), W.BLUE); w.plate(p + UP * 76 + f * 55, UP, f, (9, 9, 18), GOLD)


def beach(w):
    w.part = "towel"
    for i in range(9):
        for j in range(3): w.plate(np.array([-160.0 + 160 * j, SAND + 5.0, -600 + 150.0 * i]), UP, Z, (154, 11, 144), RUBY if i % 2 else JADE) 
    c = np.array([600.0, SAND + 4, 560.0]); w.part = "sand castle"
    for u, v in ((-1, -1), (1, -1), (-1, 1), (1, 1)): q = c + X * 76 * u + Z * 62 * v; [w.ring(q + UP * (18 + 34 * j), UP, 34 - 4 * j, 31, 13, 9, GOLD) for j in range(3)]; w.ring(q + UP * 118, UP, 14, 24, 9, 7, RUBY)
    [w.plate(c + UP * 30 + X * 76 * v, X, Z, (52, 16, 84), GOLD) for v in (-1, 1)]; w.plate(c + UP * 30 + Z * 62, Z, X, (52, 16, 84), GOLD)
    q = np.array([-400.0, SAND + 4, 640.0]); w.part = "bucket"; [w.ring(q + UP * (18 + 28 * j), UP, 26 + 5 * j, 25, 9, 11, JADE if j != 1 else W.BLUE) for j in range(3)]
    q = np.array([150.0, SAND + 24, 740.0]); w.part = "crab"; w.plate(q, UP, X, (44, 22, 66), RUBY); [w.rod([q + X * 34 * v + Z * (-16 + 16 * i), q + X * 62 * v + Z * (-24 + 24 * i) + UP * 12, q + X * 80 * v + Z * (-30 + 30 * i) - UP * 14], 8, 8, 24, RUBY) for v in (-1, 1) for i in range(3)]; [w.plate(q + X * 40 * v + Z * 48 + UP * 12, UP, Z, (22, 16, 32), GOLD) for v in (-1, 1)]
    w.part = "sand"
    for j in range(9):
        r = 54 + 106.0 * j; n = max(6, int(math.tau * r / 112)); [w.plate(out(math.tau * (i + 0.5 * (j % 2)) / n) * r + UP * (SAND - 12 + 5 * ((i + j) % 2)), UP, np.cross(UP, out(math.tau * (i + 0.5 * (j % 2)) / n)), (100, 14, math.tau * r / n - 6), GOLD if (i + j) % 3 == 0 else W.BLUE) for i in range(n)]


def build(w):
    tummy(w)
    man(w)
    company(w)
    wave(w)
    beach(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "navel", "bow", "waist band", "tummy", "toe", "sole of the foot", "leg of the man who is asleep", "finger", "arm of the man who is asleep", "newspaper", "head", "shoe", "sock", "hat of the man in the boat", "head of the man in the boat", "arm of the man in the boat", "coat of the man in the boat", "leg of the man in the boat", "hat of the surfer", "head of the surfer", "arm of the surfer", "coat of the surfer", "leg of the surfer", "boat", "swell under the boat", "surf board", "swell under the surfer", "fish", "drop", "foam", "curl of the wave", "water of the wave", "gull", "crab", "bucket", "sand castle", "towel", "sand")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Sails", "membrane": "Dinghies", "cytoplasm": ("Gull", "streams"), "sky": "Shallows"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Pelican", "element": "Mass", "count": 3},
    {"species": "Osprey", "element": "Time", "count": 4},
    {"species": "Otter", "element": "Charge", "count": 3},
    {"species": "Pike", "element": "Space", "count": 4},
]
HIVES = []
