"""A very large staircase in a cave, with a cat on it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "stairscat"
SEED = 6532
NAME = "She Is on the One That You Need"
DESCRIPTION = "The core is the cat. She could have had any of them. There are eleven, and she is on the one that you need. You can not step over her. It has been tried. So they go round by the banister, on a rope, and nobody talks, and there is a hut halfway up where you can have some soup. He has got a breakfast on that tray. It is the cat's. It is getting cold. She will want to know why nobody came. There is a mouse on the landing who has been waiting since Sunday to come down, and he has got a suitcase. Everybody says he has been very good about it. One of her ears has just gone round."
ORIGIN = {
    "maker": "a cat as large as a house, asleep",
    "today": "a staircase in a cave with a cat on the middle step",
    "needs": "a very large sleeping cat with stripes, shut eyes, whiskers, ears, paws and a tail that goes round it, eleven broad steps with a carpet up the middle, banisters with a rail on both sides, people on a rope outside the banisters, a hut on the banister with smoke, people with trays at the bottom, a mouse with a suitcase, a landing with a tall clock, pictures in frames on the walls, the wall of a cave",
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


ROCK, PATCH = W.BLUE, JADE
RISE, RUN = 112.0, 164.0


def step_at(i):
    """How high a step is, and how far back."""
    return -806.0 + RISE * i, 900.0 - RUN * i


def cat(w):
    w.part = "eye of the cat"
    for v in (-1, 1): [on(w, v * (0.30 + 0.052 * j), 0.10 - 0.075 * math.cos(0.42 * j) + 0.02, -0.42 * j * v, (17, 17, 27), W.BLUE, 512) for j in range(-3, 4)]
    w.part = "nose of the cat"; [on(w, 0.044 * j, -0.05 - 0.036 * m, 0.0, (17, 20, 20), RUBY, 514) for m in range(3) for j in range(-2 + m, 3 - m)]; w.part = "mouth of the cat"; [on(w, v * (0.05 + 0.050 * j), -0.20 - 0.050 * math.sin(0.62 * j + 0.4), 0.0, (15, 17, 25), W.BLUE, 512) for j in range(5) for v in (-1, 1)]
    w.part = "whisker"
    for v in (-1, 1):
        for j in range(3): p = np.array([v * 215.0, -70.0 - 34 * j, 462.0]); w.rod([p, p + np.array([v * 150.0, 26.0 - 26 * j, 40.0]), p + np.array([v * 300.0, 28.0 - 56 * j, 20.0])], 9, 9, 52, W.BLUE)
    w.part = "ear of the cat"
    for v in (-1, 1):
        d = W.unit(np.array([0.50 * v, 0.80, 0.26])); s = W.unit(np.cross(d, Z)); f = np.cross(s, d)
        for j in range(6): n = 5 - j if j else 4; wide = 230.0 * (1 - j / 6.3); [w.plate(d * (522 + 38 * j) + s * (wide / n) * (q - (n - 1) / 2), f, d, (wide / n - 3, 30, 35), RUBY if j < 4 and 0 < q < n - 1 else GOLD) for q in range(n)]
    w.part = "paw"
    for v in (-1, 1): [w.ring(np.array([120.0 * v, -392.0, 404.0 + 36 * j]), Z, 54 - 9 * j, 34, 26, 10 - j, GOLD if j else RUBY) for j in range(4)]
    w.part = "tail of the cat"; L = [out(a) * (548 + 26 * math.sin(2 * a)) + UP * (-300 - 34 * math.cos(a)) for a in np.linspace(3.6, 6.9, 34)]; tube(w, L, lambda t: 46 * min(1.0, 5 * (1 - t) + 0.35), 9, 46, 20, lambda t, j: RUBY if int(17 * t) % 3 == 0 else GOLD, 48)
    w.part = "cat"; shell(w, lambda d: RUBY if (abs(d[0]) > 0.52 or d[1] > 0.55) and math.sin(17 * (d[2] if abs(d[0]) > 0.52 else d[0]) + 2.2 * d[1]) > 0.42 else GOLD, 37, 484.0, 46)


def steps(w):
    for i in range(12):
        y, z = step_at(i)
        for j in range(-8, 9):
            x = 118.0 * j; near = math.sqrt(x * x + y * y + z * z)
            if near > 1084 or near < 566: continue
            C = abs(j) < 3; w.part = "carpet" if C else "step"; T = (JADE if abs(j) == 2 else RUBY) if C else (W.BLUE if (i + j) % 2 else JADE); w.plate(np.array([x, y - 12, z - 6]), UP, X, (RUN - 20, 22, 114), T)
            if near > 600: w.part = "front of a step"; w.plate(np.array([x, y - 68, z + RUN / 2 - 18]), Z, X, (84, 16, 114), RUBY if C else W.BLUE)
        w.part = "carpet rod"; near = math.sqrt(y * y + z * z)
        if near > 640 and 0 < i < 5: w.rod([np.array([-300.0, y - 97, z + RUN / 2 + 1]), np.array([300.0, y - 97, z + RUN / 2 + 1])], 11, 11, 74, GOLD)


def banisters(w):
    for v in (-1, 1):
        L = []
        for i in range(12):
            y, z = step_at(i)
            if z > 760 or abs(z) > 780: continue
            x = v * min(842.0, math.sqrt(max(1.0, 1080.0 ** 2 - z * z - (y + 170) ** 2)) - 20); p = np.array([x, y, z])
            if np.linalg.norm(p) > 1070: continue
            w.part = "post of the banister"; [w.ring(p + UP * (12 + 30 * j), UP, (22, 15, 20, 12, 18)[j], 27, 11, 8, GOLD if j % 2 else JADE) for j in range(5)]; L.append(p + UP * 172)
        w.part = "rail of the banister"; w.rod(L, 44, 24, 58, RUBY)
        w.part = "rope"; R = [p + X * 104 * v + UP * (-34 - 10 * (i % 2)) for i, p in enumerate(L)]; R = [p for p in R if np.linalg.norm(p) < 1130]; w.rod(R, 9, 9, 56, GOLD)
        for i, (p, q) in enumerate(zip(R, R[1:])):
            for t in (0.25, 0.75): person(w, p + (q - p) * t - UP * 96 - X * 34 * v, W.unit(-Z + X * -0.5 * v), 118, (RUBY, W.BLUE, JADE)[i % 3], (GOLD, RUBY, GOLD)[i % 3], "somebody on the rope", True)


def hut(w):
    p = np.array([-700.0, -90.0, 250.0]); w.part = "hut"
    for j in range(4): [w.plate(p + UP * (30 * j) + d * 74, d, np.cross(UP, d), (27, 14, 142), GOLD if j % 2 else RUBY) for d in (X, -X, -Z)]
    [w.plate(p + UP * 48 + Z * 74 + X * 52 * v, Z, UP, (36, 14, 118), RUBY) for v in (-1, 1)]; w.part = "roof of the hut"; [w.plate(p + UP * (134 + 24 * j) + X * v * (74 - 27 * j), W.unit(UP + X * 0.9 * v), Z, (40, 12, 186), JADE) for j in range(3) for v in (-1, 1)]; w.part = "smoke of the hut"; [w.ring(p + UP * (224 + 44 * j) + X * (18 * math.sin(j) - 40) - Z * 40, UP, 14 + 5 * j, 22, 10, 7 + j, W.BLUE) for j in range(4)]; w.part = "floor of the hut"; [w.plate(p - UP * 24 + X * (72 * q), UP, Z, (68, 16, 260), JADE) for q in (-1, 0, 1)]
    person(w, p + Z * 104 - UP * 14, Z, 104, W.BLUE, RUBY, "the man in the hut", True)


def trays(w):
    for k, (x, i) in enumerate(((-470, 1), (-250, 1), (0, 1), (250, 1), (470, 1), (-560, 2), (560, 2), (-150, 2), (150, 2), (-690, 3), (690, 3))):
        y, z = step_at(i); p = np.array([float(x), y + 4, z]); T, U = ((JADE, RUBY), (W.BLUE, GOLD), (RUBY, W.BLUE))[k % 3]; person(w, p, -Z, 172, T, U, "somebody with a tray", True); w.part = "tray"; q = p + UP * 262; w.plate(q, UP, X, (62, 8, 96), GOLD); w.part = "cup"; w.ring(q + UP * 20 + X * 26, UP, 13, 28, 8, 7, W.BLUE if T != W.BLUE else JADE); w.part = "toast"; [w.plate(q + UP * 22 - X * (10 + 15 * j), X, UP, (30, 8, 34), RUBY) for j in range(3)]


def landing(w):
    w.part = "landing"; [w.plate(np.array([124.0 * j, 470.0, -640.0 - 110 * m]), UP, X, (106, 20, 120), RUBY if (j + m) % 2 else GOLD) for m in range(3) for j in range(-5, 6) if math.hypot(124.0 * j, 640.0 + 110 * m) < 960]
    p = np.array([-330.0, 484.0, -640.0]); w.part = "tall clock"; [w.plate(p + UP * (40 + 66 * j), Z, UP, (84 if j != 2 else 62, 50, 62), JADE) for j in range(4)]; w.ring(p + UP * 326, Z, 58, 30, 26, 12, GOLD); w.plate(p + UP * 326 + Z * 20, Z, W.unit(UP + X * 0.4), (10, 8, 66), RUBY)
    p = np.array([270.0, 484.0, -610.0]); w.part = "mouse"; w.plate(p + UP * 52, UP, UP * 0.2 + Z, (58, 90, 54), W.BLUE); w.plate(p + UP * 122 + Z * 12, Z, UP, (54, 66, 46), W.BLUE); w.plate(p + UP * 114 + Z * 52, Z, UP, (18, 16, 18), RUBY); [w.ring(p + UP * 164 + X * 36 * v, Z, 24, 15, 14, 9, RUBY) for v in (-1, 1)]; w.part = "suitcase"; w.plate(p + X * 92 + UP * 36, Z, X, (62, 28, 82), GOLD); w.ring(p + X * 92 + UP * 76, Z, 14, 9, 8, 7, RUBY)


def pictures(w):
    for m, y in enumerate((60.0, 330.0, 590.0)):
        r = math.sqrt(1118.0 ** 2 - y * y); n = (17, 15, 11)[m]
        for i in range(n):
            a = 0.78 + (math.tau - 1.56) * i / (n - 1); o = out(a); s = np.cross(UP, o); u = W.unit(np.cross(o + UP * y / r, s)); u = u if u[1] > 0 else -u; f = np.cross(s, u); c = o * (r - 26) + UP * (y + 14 * ((3 * i) % 3 - 1)); k, q = 60 + 14 * (i % 2), 80 - 12 * (i % 2); w.part = "frame of a picture"
            for v in (-1, 1): w.plate(c + s * k * v, f, u, (17, 24, 2 * q + 17), GOLD); w.plate(c + u * q * v, f, s, (17, 24, 2 * k - 19), GOLD)
            w.part = "picture"; T, U = ((JADE, RUBY), (RUBY, W.BLUE), (W.BLUE, JADE))[(i + m) % 3]; w.plate(c + o * 6, f, u, (2 * k - 22, 9, 2 * q - 20), T); g = c - f * 9 * (1 if f @ o > 0 else -1); w.plate(g + u * 14, f, u, (44, 13, 46), U); [w.plate(g + u * 44 + s * 16 * v, f, W.unit(u + s * 0.35 * v), (12, 12, 26), U) for v in (-1, 1)]; w.plate(g - u * 34, f, s, (30, 13, 74), U)


def cave(w):
    for m in range(18):
        v = 0.12 + 0.135 * m; r = 1150 * math.sin(v); n = max(5, int(math.tau * r / 146)); w.part = "wall of the cave"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v)
            if (d[2] > 0.62 and m > 3) or d[1] < -0.72: continue
            h = 12 + 13 * ((5 * i + 3 * m) % 4); w.plate(d * (1158 - h / 2), d, np.cross(UP, d), (142, h, math.tau * r / n - 8), PATCH if (i + 2 * m) % 12 == 0 else ROCK)


def build(w):
    cat(w)
    hut(w)
    banisters(w)
    trays(w)
    landing(w)
    steps(w)
    pictures(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "nose of the cat", "mouth of the cat", "eye of the cat", "whisker", "ear of the cat", "paw", "tail of the cat", "cat", "smoke of the hut", "roof of the hut", "hut", "floor of the hut", "mouse", "suitcase", "tall clock", "hat of the man in the hut", "head of the man in the hut", "arm of the man in the hut", "coat of the man in the hut", "leg of the man in the hut", "hat of somebody on the rope", "head of somebody on the rope", "arm of somebody on the rope", "coat of somebody on the rope", "leg of somebody on the rope", "hat of somebody with a tray", "head of somebody with a tray", "arm of somebody with a tray", "coat of somebody with a tray", "leg of somebody with a tray", "toast", "cup", "tray", "rope", "rail of the banister", "post of the banister", "carpet rod", "carpet", "step", "front of a step", "landing", "picture", "frame of a picture", "wall of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Swings", "membrane": "Pawprints", "cytoplasm": ("Samara", "rays"), "sky": "Hearth"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
