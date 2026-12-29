"""A village in a cave with one hole in the roof."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "lastofthesun"
SEED = 6497
NAME = "It Comes Round to Him at Ten to Five"
DESCRIPTION = "The core is the big stone, and it is in the way. There is one hole, up there by the bats, and the sun comes in at ten to ten, and it makes a spot on the floor about as big as a carpet. So they all sit in it. They have got deck chairs. It moves, you can not see it do it, but if you have your eyes shut then your feet get cold. And then somebody says, up, and they all pick up their chairs and go along a bit. The washing goes as well, and the tomatoes, and the cat does not have to be told. From one o'clock until ten past it goes behind the stone. They stand there. Nobody says anything. And there is an old man over by the far wall. He has not moved all day. He sat down there after breakfast, in the dark, with his hat over his face, and they have been past him with the chairs, and they thought that he was asleep. He is. And when it has gone along the floor and it has gone up a bit, just at the end, when it is all orange, it stops there. It is the last of it. He has it all to himself."
ORIGIN = {
    "maker": "a large round stone that is in the way of the sun",
    "today": "a village in a cave that follows one spot of sun",
    "needs": "a large round stone, a beam of sun from a hole in the roof to the floor, a crowd with deck chairs in a round spot of light, a line of washing on wheels, tomatoes in pots, a cat, chalk rings on the floor with the hours in them, a queue of people in scarves with folded chairs, houses in the wall with doors, icicles, an old man with a hat over his face",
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


HOLE, SPOT = np.array([500.0, 720.0, 640.0]), np.array([-330.0, GROUND + 10, 830.0])


def stone(w):
    w.part = "side of the stone in the sun"; d = W.unit(np.array([0.32, 0.2, 0.92])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); [w.plate(W.unit(d + (s * math.cos(b) + u * math.sin(b)) * 0.115 * j) * 508, W.unit(d + (s * math.cos(b) + u * math.sin(b)) * 0.115 * j), u * math.cos(b) - s * math.sin(b), (44, 14, 47), GOLD) for j in range(1, 5) for b in np.arange(7 * j) * math.tau / (7 * j)]
    w.part = "frost on the stone"
    for i in range(16): e = W.unit(out(2.1 + 0.27 * i) + UP * (0.5 * math.sin(2.7 * i))); s = W.unit(np.cross(UP, e)); u = np.cross(e, s); [w.plate(e * 508 + (s * math.cos(b) + u * math.sin(b)) * 27 * (1 + v), e, s * math.cos(b) + u * math.sin(b), (9, 12, 34), W.BLUE) for b in np.arange(3) * math.pi / 3 + 0.2 for v in (0, -2)]
    w.part = "big stone in the way"; shell(w, lambda d: JADE if (d[1] * 8 + math.sin(4 * math.atan2(d[0], d[2]))) % 3 < 1.3 else RUBY, 33, 484.0, 50)


def beam(w):
    d = W.unit(SPOT - HOLE); s = W.unit(np.cross(d, UP)); u = np.cross(s, d); L = np.linalg.norm(SPOT - HOLE); w.part = "beam of sun"; m = 15
    for i, b in enumerate(np.arange(12) * math.tau / 12):
        for j in range(m):
            if (i * 5 + j) % 4 == 3: continue
            t = (j + 0.5) / m; r = 52 + 110 * t; o = s * math.cos(b) + u * math.sin(b); w.plate(HOLE + d * L * t + o * r, o, W.unit(d * L + o * 110), (13, 8, L / m - 8), GOLD)
    w.part = "edge of the hole"; e = W.unit(HOLE); s = W.unit(np.cross(UP, e)); u = np.cross(e, s); [w.plate(HOLE + e * 14 + (s * math.cos(b) + u * math.sin(b)) * 92, W.unit(s * math.cos(b) + u * math.sin(b)), u * math.cos(b) - s * math.sin(b), (30, 44, 44), JADE) for b in np.arange(13) * math.tau / 13]
    w.part = "spot of sun"; c = SPOT - UP * 4; [w.plate(c + out(b) * r, UP, np.cross(UP, out(b)), (42, 9, math.tau * r / n - 4), GOLD) for r, n in ((46, 6), (92, 12), (138, 18), (184, 24)) for b in np.arange(n) * math.tau / n]


def chair(w, c, f, T, U, up=True):
    s = np.cross(UP, f)
    if up: w.part = "deck chair"; lie = W.unit(UP * 0.62 - f); [w.plate(c + UP * 42 + lie * 24 * j, W.unit(np.cross(lie, s)), s, (22, 7, 50), T if j % 2 else U) for j in (-1, 0, 1, 2)]; [w.rod([c + s * 31 * v + f * 40, c + s * 31 * v + UP * 42 - f * 2, c + s * 31 * v + UP * 86 - f * 62], 7, 7, 40, W.BLUE) for v in (-1, 1)]; w.plate(c + UP * 20 - f * 28, f, s, (8, 8, 58), W.BLUE)
    else: w.part = "folded chair"; [w.plate(c + UP * (30 + 27 * j), s, UP, (40, 9, 25), T if j % 2 else U) for j in range(4)]


def sitter(w, c, f, T, U, h=104.0, n="somebody in the sun"):
    s = np.cross(UP, f); at_ = lambda x, y, d: c + (s * x + UP * y + f * d) * h; w.part = "head of " + n; w.plate(at_(0, 0.98, -0.34), W.unit(f + UP * 0.5), UP, (0.25 * h, 0.23 * h, 0.26 * h), GOLD if T != GOLD else JADE); w.part = "hat of " + n; w.plate(at_(0, 1.13, -0.42), W.unit(UP - f * 0.4), f, (0.42 * h, 0.07 * h, 0.42 * h), U); w.part = "coat of " + n; w.plate(at_(0, 0.70, -0.1), W.unit(f + UP), W.unit(UP - f), (0.33 * h, 0.2 * h, 0.4 * h), T); w.part = "leg of " + n; [(w.plate(at_(0.09 * v, 0.55, 0.3), UP, f, (16, 16, 0.4 * h), U), w.plate(at_(0.09 * v, 0.27, 0.52), f, UP, (15, 15, 0.44 * h), U)) for v in (-1, 1)]


def crowd(w):
    look = W.unit(np.array([0.55, 0.0, 0.5]))
    for k, (x, z) in enumerate(((-118, -96), (-10, -120), (98, -84), (-150, 14), (-38, -8), (76, 22), (-88, 118), (28, 122), (150, 66))): c = SPOT + np.array([x, 4.0, z]); f = W.unit(look + 0.25 * out(1.7 * k)); T, U = ((RUBY, JADE), (JADE, W.BLUE), (W.BLUE, RUBY))[k % 3]; chair(w, c, f, T, U); sitter(w, c, f, U, T)
    w.part = "cat"; c = SPOT + np.array([20.0, 6.0, 60.0]); w.plate(c + UP * 14, UP, X, (30, 24, 58), RUBY); w.plate(c + UP * 24 + X * 38, Z, UP, (26, 22, 24), RUBY); [w.plate(c + UP * 41 + X * (38 + 8 * v), Z, UP, (7, 8, 11), JADE) for v in (-1, 1)]; w.rod([c - X * 30 + UP * 10, c - X * 58 + UP * 8 + Z * 20], 8, 8, 24, RUBY)
    w.part = "tomatoes in a pot"
    for k in range(7): c = SPOT + out(1.0 + 0.36 * k) * 232 + UP * 2; w.ring(c + UP * 14, UP, 17, 27, 10, 8, JADE); w.rod([c + UP * 26, c + UP * 112], 6, 6, 40, W.BLUE); [w.plate(c + UP * (52 + 24 * j) + out(2.1 * j + k) * 15, UP, X, (15, 15, 15), RUBY) for j in range(3)]
    w.part = "washing on wheels"; a, b = SPOT + np.array([-210.0, 0, -190.0]), SPOT + np.array([170.0, 0, -215.0])
    for p in (a, b): w.rod([p + UP * 20, p + UP * 178], 10, 10, 50, W.BLUE); [w.ring(p + UP * 13 + X * 22 * v, Z, 12, 9, 7, 7, JADE) for v in (-1, 1)]
    w.rod([a + UP * 172, (a + b) / 2 + UP * 158, b + UP * 172], 5, 5, 40, W.BLUE); [w.plate(a + (b - a) * (0.1 + 0.115 * j) + UP * 128, Z, UP, (34, 7, 58 - 14 * (j % 2)), (RUBY, JADE, GOLD)[j % 3]) for j in range(8)]


def hours(w):
    """Where the spot has been, and where it will go."""
    for k, (a, y, r, t) in enumerate(((1.05, 0, 800, "10"), (0.56, 0, 860, "11"), (0.08, 0, 890, "12"), (-0.95, 0, 860, "2"), (-1.5, 0, 830, "3"), (-2.05, 0, 820, "4"))):
        c = out(a) * r + UP * (GROUND + 12); w.part = "ring of chalk"; [w.plate(c + out(b) * 120, UP, np.cross(UP, out(b)), (9, 7, 38), W.BLUE) for b in np.arange(16) * math.tau / 16]; w.part = "hour in chalk"; f = out(a); s = np.cross(UP, f)
        for q, ch in enumerate(t): [w.plate(c + s * ((i - 2) * 15 + (q - (len(t) - 1) / 2) * 92) * -1 + f * (3 - j) * -17, UP, f, (12, 9, 14), JADE) for j in range(7) for i in range(5) if GLYPH[ch][5 * j + i] == "1"]


def old(w):
    a = -2.62; c = out(a) * 830 + UP * (GROUND + 10); f = W.unit(np.array([0.3, 0, 1.0])); s = np.cross(UP, f); chair(w, c, f, RUBY, GOLD); n = "the old man"; sitter(w, c, f, JADE, RUBY, 128.0, n); w.part = "hat over his face"; w.plate(c + UP * 132 - f * 26, W.unit(f + UP * 0.8), s, (62, 9, 62), GOLD); w.plate(c + UP * 142 - f * 15, W.unit(f + UP * 0.8), s, (36, 22, 36), GOLD); w.part = "last of the sun"; [w.plate(c + out(b) * r - UP * 5, UP, np.cross(UP, out(b)), (30, 7, math.tau * r / n - 5), GOLD if r < 150 else RUBY) for r, n in ((118, 14), (156, 18)) for b in np.arange(n) * math.tau / n]


def queue(w):
    for k in range(17):
        a = 0.95 + 0.155 * k; c = out(a) * (900 - 40 * (k % 2)) + UP * (GROUND + 10); f = -np.cross(UP, out(a)); person(w, c, f, 142, (W.BLUE, RUBY, JADE)[k % 3], (RUBY, JADE, GOLD)[k % 3], "somebody in the queue"); w.part = "scarf"; w.plate(c + UP * 101 + f * 31, f, UP, (46, 10, 14), GOLD); w.plate(c + UP * 72 + f * 33 + out(a) * 12, f, UP, (13, 8, 42), GOLD); chair(w, c - out(a) * 50, f, (RUBY, JADE, GOLD)[k % 3], W.BLUE, False)


def homes(w):
    for k in range(19):
        a = 1.0 + 4.28 * k / 18; y = -330 + 210 * (k % 4); r = math.sqrt(1062.0 ** 2 - (abs(y) + 50) ** 2); o = out(a); s = np.cross(UP, o); c = o * r + UP * y; w.part = "door in the rock"; [w.plate(c + UP * (22 + 36 * j) + s * 20 * v, o, UP, (37, 14, 34), (RUBY, JADE, GOLD)[k % 3]) for j in range(3) for v in (-1, 1)]; w.part = "arch of a door"; [w.plate(c + s * 48 * v + UP * (22 + 36 * j), o, UP, (16, 28, 33), W.BLUE) for j in range(3) for v in (-1, 1)]; [w.plate(c + UP * (122 + 14 * math.cos(1.1 * v)) + s * 24 * v, o, s, (17, 28, 24), W.BLUE) for v in (-1.5, -0.5, 0.5, 1.5)]; w.part = "window in the rock"; [w.plate(c + s * (98 + 24 * v) + UP * (66 + 24 * u), o, UP, (21, 12, 21), GOLD) for v in (-0.5, 0.5) for u in (-0.5, 0.5)]; w.part = "ledge by a door"; [w.plate(c - o * 34 + s * (30 + 66 * i) - UP * 6, UP, s, (64, 16, 63), JADE if i else W.BLUE) for i in (-1, 0, 1)]


def rock(w):
    for m in range(18):
        v = 0.07 + 0.1305 * m; r = 1140 * math.sin(v); n = max(5, int(math.tau * r / 150)); w.part = "wall of the cave"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v)
            if abs((a + math.pi) % math.tau - math.pi) < 0.86 and d[1] < 0.74 or np.linalg.norm(d * 1130 - HOLE * 1.06) < 130: continue
            h = 14 + 14 * ((5 * i + 3 * m) % 4); w.plate(d * (1144 - h / 2), d, np.cross(UP, d), (142, h, math.tau * r / n - 8), GOLD if (2 * i + m) % 9 == 0 else RUBY if (2 * i + m) % 17 == 4 else JADE if m % 6 == 3 and i % 4 else W.BLUE)
    w.part = "icicle"
    for i, v in enumerate(np.linspace(0.1, 0.66, 30)):
        d = math.sin(v) * out(2.4 * i) + UP * math.cos(v); h = 80 + 46 * (i % 4)
        if np.linalg.norm(d * 1090 - HOLE) > 190: [w.ring(d * 1096 - UP * h * (j + 0.5) / 4, UP, 30 * (1 - j / 4.4), h / 4 - 3, 11, 7, W.BLUE if j < 3 else JADE) for j in range(4)]


def build(w):
    stone(w)
    beam(w)
    crowd(w)
    old(w)
    hours(w)
    queue(w)
    homes(w)
    rock(w)
    w.part = "floor of the cave"; ground(w, lambda m, q: GOLD if (m + q) % 4 == 0 else W.BLUE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "side of the stone in the sun", "frost on the stone", "big stone in the way", "hat over his face", "hat of the old man", "head of the old man", "arm of the old man", "coat of the old man", "leg of the old man", "hat of somebody in the sun", "head of somebody in the sun", "arm of somebody in the sun", "coat of somebody in the sun", "leg of somebody in the sun", "hat of somebody in the queue", "head of somebody in the queue", "arm of somebody in the queue", "coat of somebody in the queue", "leg of somebody in the queue", "cat", "deck chair", "folded chair", "scarf", "tomatoes in a pot", "washing on wheels", "beam of sun", "edge of the hole", "spot of sun", "last of the sun", "hour in chalk", "ring of chalk", "door in the rock", "arch of a door", "window in the rock", "ledge by a door", "icicle", "wall of the cave", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Clocks", "membrane": "Watchers", "cytoplasm": ("Pip", "streams"), "sky": "Shafts"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Bee", "element": "Time", "count": 4},
    {"species": "Goose", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
