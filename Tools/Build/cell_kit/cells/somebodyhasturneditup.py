"""The fountain in the middle of a town in a cave, on a hot day."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, picture, turned, line

KEY = "somebodyhasturneditup"
SEED = 6765
NAME = "Somebody Has Turned It Up"
DESCRIPTION = "The core is the stone pineapple that goes on the top. It is a nice fountain, it does about four foot. And there is a man who comes to do the tap, and it was hot, and he thought that he would turn it up a bit. He turned it the wrong way and it came off in his hand. The number nine was going past at the time. It is up there now, going round, and they are all still sat down. There is a man on a bench who had only got to page six. The two ladies outside the cafe have not spilled any. The waiter goes up every hour with the bill. They have asked if they want it turned off, and somebody on the bus shouted down, not yet."
ORIGIN = {
    "maker": "a very large round stone pineapple",
    "today": "a town square in a cave with a fountain that has gone up to the roof, and a bus on the top of it",
    "needs": "a very large round stone pineapple with leaves on the top, eight great spouts of water, a bus on top of one of them, a man reading on a bench on the next, a table with two ladies and an umbrella, a piano, a red post box, a policeman, a rowing boat, a dog, splashes at the top of each spout, a round bowl with water in it and stone steps, drops in the air, people looking up with umbrellas, the houses of the square, the wall of a cave",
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
TT = (RUBY, JADE, GOLD)
V = np.array


def pineapple(w):
    w.part = "knob of the pineapple"; n = 210
    for k in range(n):
        y = 0.80 - 1.62 * (k + 0.5) / n; b = 2.399963 * k; q = math.sqrt(1 - y * y); d = V([q * math.sin(b), y, q * math.cos(b)]); t = W.unit(np.cross(UP, d)); s = np.cross(d, t); w.plate(d * 523, d, t + s, (34, 26, 34), GOLD if k % 3 else RUBY)
    w.part = "leaf of the pineapple"; [w.plate(V([math.sin(b), 0, math.cos(b)]) * (r + 26 * q * q) + UP * (500 + 56 * q - 9 * q * q), V([math.sin(b), 0.7 * q - 0.2, math.cos(b)]), UP + V([math.sin(b), 0, math.cos(b)]) * 0.45 * q, (58 - 14 * q, 14, 62), JADE) for r, m in ((60, 5), (150, 9)) for j in range(m) for b in (math.tau * j / m,) for q in range(3)]
    w.part = "very large stone pineapple"; shell(w, lambda d: GOLD if int((d[1] + 1) * 8) % 2 else W.BLUE, 37, 484.0, 46)


N = 8
def jet(i): a = 0.60 + (math.tau - 1.20) * i / (N - 1); return a, (40.0, 470, 120, 420, 250, 520, 300, -20)[i]


def spouts(w):
    for i in range(N):
        a, h = jet(i); o = out(a); c = o * 800; m = int((h + 560) / 62); w.part = "spout of water"
        for k in range(m): u = k / m; r = 34 + 46 * abs(u - 0.35) ** 1.4 + 30 * u ** 4; w.ring(c + UP * (-556 + 62 * k), UP, r, 58, 20, max(9, int(r / 5)), W.BLUE if k % 3 == 1 else JADE)
        w.part = "splash at the top"; [w.plate(c + V([math.sin(b), 0, math.cos(b)]) * (96 + 34 * q) + UP * (h - 4 - 26 * q * q + 14 * q), UP * (1 - 0.5 * q) + V([math.sin(b), 0, math.cos(b)]) * 0.5 * q, V([math.sin(b), 0, math.cos(b)]), (32, 13, 46), W.BLUE if (g + q) % 2 else JADE) for g in range(12) for b in (math.tau * g / 12,) for q in range(3) if np.linalg.norm(c + V([math.sin(b), 0, math.cos(b)]) * (96 + 34 * q) + UP * h) < 1110]
    w.part = "drop in the air"; [w.plate(p, V([math.sin(i), 1, math.cos(i)]), V([math.cos(i), 0.2, -math.sin(i)]), (15, 13, 26), W.BLUE if i % 2 else JADE) for i in range(110) for a in (0.5 + (math.tau - 1.0) * ((i * 0.618) % 1),) for p in (out(a) * (700 + 260 * ((i * 0.381) % 1)) + UP * (-420 + 900 * ((i * 0.755) % 1)),) if np.linalg.norm(p) < 1080]


def riders(w):
    a, h = jet(0); f = np.cross(UP, out(a)); o = out(a); c = o * 800 + UP * (h + 44); w.part = "wheel of the bus"; [w.ring(c + f * 76 * u + o * 56 * v, o, 25, 16, 18, 11, W.BLUE) for u in (-1, 1) for v in (-1, 1)]; w.part = "bus"; [w.plate(c + f * 58 * x + o * 50 * v + UP * (44 + 48 * k), o, f, (45, 14, 56), W.BLUE if k in (1, 3) and x else RUBY) for x in (-2, -1, 0, 1, 2) for v in (-1, 1) for k in range(5)]; [w.plate(c + f * 148 * v + UP * (44 + 48 * k), f, o, (45, 14, 100), RUBY if k % 2 == 0 else GOLD) for v in (-1, 1) for k in range(5)]; [w.plate(c + f * 58 * x + UP * 276, UP, f, (108, 14, 56), RUBY) for x in (-2, -1, 0, 1, 2)]
    a, h = jet(1); o = out(a); t = np.cross(UP, o); c = o * 800 + UP * (h + 20); w.part = "bench"; [w.plate(c + UP * 42 + o * 18 * k, UP, t, (15, 11, 190), GOLD) for k in (-1, 0, 1)]; [w.plate(c + UP * (66 + 26 * k) + o * 34, o, t, (22, 11, 190), GOLD) for k in (0, 1, 2)]; [w.plate(c + t * 72 * v + UP * 18, t, UP, (50, 12, 40), RUBY) for v in (-1, 1)]; person(w, c + UP * 6, -o, 190, JADE, RUBY, "the man on the bench"); w.part = "newspaper"; [w.plate(c - o * 48 + t * 26 * v + UP * 118, o + t * 0.4 * v, UP, (48, 9, 66), W.BLUE) for v in (-1, 1)]
    a, h = jet(7); o = out(a); t = np.cross(UP, o); c = o * 800 + UP * (h + 20); w.part = "table of the ladies"; w.ring(c + UP * 74, UP, 36, 12, 66, 13, W.BLUE); w.ring(c + UP * 30, UP, 9, 70, 12, 7, GOLD); [person(w, c + t * 104 * v, -t * v, 176, RUBY if v > 0 else GOLD, JADE, "the ladies") for v in (-1, 1)]; w.part = "umbrella over the table"; [w.ring(c + UP * (246 - 0.10 * r), UP, r, 26 + 0.1 * r, 40, m, T) for r, m, T in ((26, 8, RUBY), (66, 15, W.BLUE), (106, 22, RUBY))]; [w.plate(c + UP * (110 + 44 * k), Z, UP, (10, 10, 42), GOLD) for k in range(3)]
    a, h = jet(2); o = out(a); t = np.cross(UP, o); c = o * 800 + UP * (h + 24); w.part = "piano"; [w.plate(c + t * 46 * x + UP * (28 + 50 * k), o, UP, (44, 54, 47), RUBY) for x in (-1.5, -0.5, 0.5, 1.5) for k in range(3)]; [w.plate(c + t * 20 * x + UP * 86 - o * 56, UP, o, (17, 12, 50), RUBY if x % 3 == 0 else W.BLUE) for x in range(-4, 5)]
    a, h = jet(3); o = out(a); c = o * 800 + UP * (h + 20); w.part = "post box"; [w.ring(c + UP * (26 + 48 * k), UP, 40, 46, 20, 12, RUBY) for k in range(4)]; w.ring(c + UP * 212, UP, 40, 22, 42, 13, GOLD); w.plate(c - o * 56 + UP * 160, o, np.cross(UP, o), (12, 10, 50), W.BLUE)
    a, h = jet(4); person(w, out(a) * 800 + UP * (h + 14), -out(a), 226, W.BLUE, GOLD, "the policeman", up=True)
    a, h = jet(5); o = out(a); f = np.cross(UP, o); c = o * 800 + UP * (h + 36); w.part = "rowing boat"; [w.plate(c + f * 46 * x + o * (50 - 7 * x * x) * v + UP * (10 + 3 * x * x), o * v - UP * 0.4, f, (52, 12, 47), GOLD) for x in range(-2, 3) for v in (-1, 1)]; [w.plate(c + f * 46 * x - UP * 14, UP, f, (72 - 14 * abs(x), 12, 45), RUBY) for x in range(-2, 3)]; [w.plate(c + o * 90 * v + UP * 20, UP, o + UP * 0.3 * v, (12, 10, 110), W.BLUE) for v in (-1, 1)]; person(w, c - UP * 6, f, 148, RUBY, W.BLUE, "the man in the boat")
    a, h = jet(6); f = np.cross(UP, out(a)); c = out(a) * 800 + UP * (h + 74); w.part = "wet dog"; [w.ring(c + f * 28 * k, f, 24, 26, 18, 10, GOLD if k else W.BLUE) for k in (-2, -1, 0, 1)]; w.ring(c + f * 62 + UP * 34, f, 20, 34, 18, 10, GOLD); w.plate(c + f * 94 + UP * 28, UP, f, (22, 20, 34), W.BLUE); [w.plate(c + f * 44 * u + out(a) * 20 * v - UP * 48, f, UP, (15, 15, 46), GOLD) for u in (-1, 1) for v in (-1, 1)]


def square(w):
    w.part = "bowl of the fountain"; [w.ring(-UP * (596 - 20 * k), UP, r, 38, 26, int(r / 13), T) for k, r, T in ((0, 648.0, W.BLUE), (0, 930.0, W.BLUE), (1, 930.0, GOLD))]; w.part = "water in the bowl"
    for g, r in enumerate((250.0, 314, 378, 442, 506, 570, 634, 698, 762, 826, 888)): m = int(math.tau * r / 94); w.part = "stone of the square" if g < 6 else "water in the bowl"; [w.plate(out(b) * r - UP * (616 - 9 * math.sin(3 * b + g) * (g > 6)), UP, np.cross(UP, out(b)), (60, 16, math.tau * r / m - 4), (GOLD if (j + g) % 2 else RUBY) if g < 6 else JADE if (j + g) % 3 else W.BLUE) for j in range(m) for b in (math.tau * j / m,)]
    for i in range(12): a = 0.30 + 0.517 * i; person(w, out(a) * (590 + 26 * (i % 2)) - UP * 606, out(a), 150 + 10 * (i % 3), TT[i % 3], TT[(i + 2) % 3], "the people looking up"); w.part = "small umbrella"; p = out(a) * (590 + 26 * (i % 2)) - UP * (426 - 10 * (i % 3)); i % 2 == 0 and [w.ring(p + UP * 12 * k, UP, 56 - 32 * k, 20, 32, 12 - 4 * k, TT[(i // 2) % 3]) for k in (0, 1)]
    for i in range(23):
        a = 0.68 + (math.tau - 1.36) * i / 22; o = out(a); t = np.cross(UP, o); c = o * 985; H = 3 + (i * 5) % 4; T = TT[i % 3]; w.part = "house of the square"; [w.plate(c + t * 58 * x + UP * (-560 + 62 * k), o, UP, (55, 18, 59), T if x or k % 2 == 0 else W.BLUE if T != W.BLUE else GOLD) for x in (-1, 0, 1) for k in range(H)]; w.part = "roof of the square"; [w.plate(c + t * 44 * v + UP * (-560 + 62 * H + 8), UP + t * v * 0.9, o, (118, 16, 70), RUBY if T != RUBY else JADE) for v in (-1, 1)]


def cave(w):
    for m in range(18):
        v = 0.12 + 0.135 * m; r = 1150 * math.sin(v); n = max(5, int(math.tau * r / 146)); w.part = "wall of the cave"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v)
            if (d[2] > 0.62 and m > 3) or d[1] < -0.72: continue
            h = 12 + 13 * ((5 * i + 3 * m) % 4); w.plate(d * (1158 - h / 2), d, np.cross(UP, d), (142, h, math.tau * r / n - 8), PATCH if (i + 2 * m) % 12 == 0 else ROCK)


def build(w):
    pineapple(w)
    riders(w)
    spouts(w)
    square(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "leaf of the pineapple", "knob of the pineapple", "very large stone pineapple", "newspaper", "hat of the man on the bench", "head of the man on the bench", "arm of the man on the bench", "coat of the man on the bench", "leg of the man on the bench", "hat of the ladies", "head of the ladies", "arm of the ladies", "coat of the ladies", "leg of the ladies", "hat of the policeman", "head of the policeman", "arm of the policeman", "coat of the policeman", "leg of the policeman", "hat of the man in the boat", "head of the man in the boat", "arm of the man in the boat", "coat of the man in the boat", "leg of the man in the boat", "bench", "table of the ladies", "umbrella over the table", "wheel of the bus", "bus", "piano", "post box", "rowing boat", "wet dog", "splash at the top", "spout of water", "small umbrella", "hat of the people looking up", "head of the people looking up", "arm of the people looking up", "coat of the people looking up", "leg of the people looking up", "bowl of the fountain", "drop in the air", "roof of the square", "house of the square", "water in the bowl", "stone of the square", "wall of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Splash", "membrane": "Drizzle", "cytoplasm": ("Bubbles", "streams"), "sky": "Upwelling"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Dragonfly", "element": "Time", "count": 4},
    {"species": "Egret", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
