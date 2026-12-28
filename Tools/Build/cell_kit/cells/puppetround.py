"""A theatre in a cave where every puppet is worked by another puppet."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "puppetround"
SEED = 6487
NAME = "Which of You Is Doing This"
DESCRIPTION = "The core is Alfonso. He is on strings. He has got a very good bow, and a wink, and he can take off his own hat. And he works the small one with the drum. And the small one with the drum works the soldier, and the soldier works the cook, and you can follow it down, all the way round, it is as neat as anything, and at the bottom there is a very little one with a string that goes up over a wheel. And it comes down on Alfonso. It all goes very nicely. Only somebody has scratched their nose. So then the next one did, and then the next. It takes about a minute to get round, and then it comes round again. They have been at it since eleven o'clock. They have all said that it was not them. And a man came down from the council to see who was in charge. He had a clip board. He started with Alfonso, and he went along the strings with one finger, round and round, for most of the afternoon. And he got back to Alfonso. He stood there. And he scratched his nose. And then he had a look at his arm, and he had a look up."
ORIGIN = {
    "maker": "the head of a very large puppet",
    "today": "a theatre in a cave where each puppet works the strings of the next",
    "needs": "the head of a very large puppet in a cap with bells, a wooden cross with strings that holds him up, his two hands, a line of puppets that goes down and round, each with a cross in one hand and the other hand on its nose, wheels with a rope over them, a man with a clip board who has got a string on his arm, red curtains, footlights, a stage",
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


def alfonso(w):
    w.part = "eye of Alfonso"
    for v in (-1, 1): on(w, 0.3 * v, 0.16, 0, (116, 22, 104), W.BLUE, 512); on(w, 0.3 * v + 0.05, 0.13, 0, (52, 16, 52), JADE, 534); [on(w, 0.3 * v + 0.058 * i, 0.345 + 0.035 * i * v - 0.012 * i * i, 0.5 * v - 0.25 * i, (24, 24, 32), RUBY, 512) for i in (-2, -1, 0, 1, 2)]
    w.part = "cheek of Alfonso"; [on(w, 0.52 * v + r * math.cos(b), -0.17 + r * math.sin(b), b, (30, 20, 33), RUBY, 510) for v in (-1, 1) for r, n in ((0.035, 3), (0.1, 9)) for b in np.arange(n) * math.tau / n]
    w.part = "nose of Alfonso"; [w.ring(np.array([0.0, -20.0, 520 + 21.0 * j]), Z, (46, 40, 32)[j], 20, 18, 10, RUBY) for j in range(3)]; w.part = "mouth of Alfonso"; [on(w, 0.064 * i, -0.4 + 0.014 * i * i, 0.24 * i, (34, 24, 34), RUBY if abs(i) > 2 else W.BLUE, 512) for i in range(-4, 5)]
    w.part = "join of the jaw"; [on(w, 0.2 * v, -0.47 - 0.066 * j, 0, (32, 16, 11), JADE, 510) for v in (-1, 1) for j in range(6)]
    w.part = "cap of Alfonso"; n = 34; [w.plate(W.unit(out(math.tau * i / n) * 0.8 + UP * 0.6) * 512, W.unit(out(math.tau * i / n) * 0.8 + UP * 0.6), np.cross(UP, out(math.tau * i / n)), (66, 34, 73), GOLD if i % 2 else JADE) for i in range(n)]
    for k, (a, T) in enumerate(((1.57, JADE), (-1.57, RUBY), (3.14, GOLD))):
        o = out(a); pts = [UP * 440 + o * 150, UP * 640 + o * 250, UP * 690 + o * 440, UP * 560 + o * 590]; tube(w, pts, lambda t: 118 * (1 - t) + 22, 14, 34, 18, lambda t, j, T=T: W.BLUE if j % 5 == 4 else T, 36.0); w.part = "bell on the cap"; [w.ring(pts[-1] - UP * (30 + 20 * j), UP, (24, 34, 24)[j], 19, 12, 9, GOLD) for j in range(3)]; w.part = "cap of Alfonso"
    w.part = "face of Alfonso"; shell(w, lambda d: (RUBY if int(6 * math.atan2(d[0], d[2]) / math.pi + 12) % 2 else JADE) if d[1] > 0.6 or d[2] < -0.05 else GOLD, 35, 484.0, 44)
    w.part = "coat of Alfonso"; [w.ring(UP * (-520 - 38 * j), UP, 120 + 26 * j, 36, 24, 15 + 2 * j, (RUBY, JADE)[j % 2]) for j in range(5)]; w.part = "collar of Alfonso"; [w.plate(out(b) * 196 - UP * 500, W.unit(UP + out(b) * 0.7), out(b), (54, 13, 110), W.BLUE if i % 2 else GOLD) for i, b in enumerate(np.arange(18) * math.tau / 18)]


def cross(w, c, f, k, T):
    """What you hold a puppet up by. Returns the places that strings come from."""
    s = np.cross(UP, f); w.part = "wooden cross"; [w.plate(c + f * 34 * k * j, UP, f, (17 * k, 12 * k, 32 * k), T) for j in (-1, 0, 1)]; [w.plate(c + f * 20 * k + s * 40 * k * v, UP, s, (15 * k, 12 * k, 52 * k), T) for v in (-1, 1)]; return [c, c + f * 20 * k + s * 62 * k, c + f * 20 * k - s * 62 * k, c - f * 48 * k]


def string(w, a, b, T=W.BLUE):
    w.part = "string"; w.rod([a, b], 5, 5, 60, T)


def strung(w):
    """Alfonso's own cross, and the wheels that the rope to it goes over."""
    c = UP * 905.0; [w.plate(c + Z * 74 * j, UP, Z, (46, 32, 71), GOLD) for j in (-1, 0, 1)]; w.part = "large wooden cross"; [w.plate(c + X * 74 * j + Z * 60, UP, X, (44, 32, 71), GOLD) for j in (-3, -2, -1, 1, 2, 3)]
    for v in (-1, 1): string(w, c + X * 236 * v + Z * 60, np.array([470.0 * v, 320.0, 110.0]), JADE)
    for v, x in ((-1, -640.0), (1, 560.0)): p = np.array([x, 800.0, 230.0]); w.part = "wheel for the rope"; [w.plate(p + (X * math.cos(b) + UP * math.sin(b)) * 56, X * math.cos(b) + UP * math.sin(b), UP * math.cos(b) - X * math.sin(b), (28, 14, 33), RUBY) for b in np.arange(10) * math.tau / 10]; w.plate(p, Z, UP, (26, 34, 26), GOLD); w.rod([p + UP * 60, p + UP * 190], 13, 13, 40, W.BLUE)
    w.part = "rope to Alfonso"; w.rod([c + Z * 116 + UP * 20, np.array([500.0, 866.0, 230.0])], 9, 9, 44, GOLD)


LINE = 15


def spot_(i):
    """Down and round, from his right hand."""
    a = -1.02 - 0.405 * i; r = 830 - 40 * math.sin(0.4 * i); return out(a) * r + UP * (170 - 50.0 * i)


def puppet(w, i):
    p = spot_(i); f = W.unit(-p * np.array([1, 0, 1]) + Z * 520); s = np.cross(UP, f); h = 196.0 - 5 * i; T, U = ((JADE, RUBY), (RUBY, GOLD), (GOLD, JADE), (JADE, GOLD), (RUBY, JADE))[i % 5]; name = "one of the puppets"; at = lambda x, y, d=0.0: p + (s * x + UP * y + f * d) * h
    w.part = "eye of " + name; [w.plate(at(0.06 * v, 0.88, 0.13), f, UP, (9, 8, 13), W.BLUE) for v in (-1, 1)]; w.part = "nose of " + name; w.plate(at(0, 0.82, 0.17), f, UP, (11, 24, 11), RUBY if T != RUBY else JADE); w.part = "head of " + name; w.plate(at(0, 0.84), f, UP, (0.25 * h, 0.22 * h, 0.27 * h), GOLD if T != GOLD else W.BLUE)
    w.part = "hat of " + name; [w.ring(at(0, 1.02 + 0.09 * j), UP, h * (0.16 if i % 3 else 0.11 + 0.03 * j) * (1 - 0.34 * j * (i % 3 == 1)), 0.085 * h, 0.07 * h, 8, U if j != 1 else T) for j in range(3)]; w.part = "coat of " + name; w.plate(at(0, 0.55), f, UP, (0.33 * h, 0.22 * h, 0.26 * h), T); w.plate(at(0, 0.36), f, UP, (0.27 * h, 0.2 * h, 0.1 * h), U)
    w.part = "leg of " + name; [(w.plate(at(0.09 * v, 0.22, 0.03), f, W.unit(UP - f * 0.3 * v), (15, 15, 0.17 * h), U), w.plate(at(0.09 * v, 0.06, 0.04 + 0.03 * v), f, UP, (14, 14, 0.12 * h), T), w.plate(at(0.09 * v, -0.02, 0.08 + 0.03 * v), UP, f, (17, 10, 34), W.BLUE)) for v in (-1, 1)]
    up = 1 if i < LINE - 1 else 0; nxt = spot_(i + 1) if up else p + np.array([40.0, 0, 60.0]); c = nxt + UP * (196.0 - 5 * i + 62) if up else at(0.4, 1.35, 0.1); v = 1 if (c - p) @ s > 0 else -1; sh = at(0.2 * v, 0.64); w.part = "arm of " + name; hand = c - W.unit(c - sh) * 16
    [w.plate(sh + (hand - sh) * t, f, W.unit(hand - sh), (13, 13, np.linalg.norm(hand - sh) * 0.44), T) for t in (0.24, 0.74)]; e = at(-0.27 * v, 0.6, 0.12); w.rod([at(-0.2 * v, 0.64), e], 13, 13, 24, T); w.rod([e, at(-0.05 * v, 0.80, 0.25)], 13, 13, 40, T)
    if up:
        g = W.unit(-nxt * np.array([1, 0, 1]) + Z * 520); q = np.cross(UP, g); k = 196.0 - 5 * (i + 1); b = lambda x, y, d=0.0: nxt + (q * x + UP * y + g * d) * k; ends = cross(w, c, g, 0.8, GOLD if i % 2 else JADE); string(w, ends[1] - UP * 8, b(0.27, 0.66, 0.12)); string(w, ends[2] - UP * 8, b(-0.27, 0.66, 0.12)); string(w, ends[3] - UP * 8, b(0, 1.26, -0.06))
    else: w.part = "rope to Alfonso"; q = np.array([616.0, 800.0, 230.0]); w.rod([hand, (hand + q) / 2 + X * 60, q], 9, 9, 46, GOLD)


def hands(w):
    w.part = "arm of Alfonso"; tube(w, [np.array([-190.0, -590.0, 60.0]), np.array([-520.0, -520.0, 260.0]), np.array([-690.0, -180.0, 400.0]), np.array([-650.0, 210.0, 420.0])], lambda t: 50 - 10 * t, 10, 32, 16, lambda t, j: RUBY if (j // 3) % 2 else JADE, 34.0); tube(w, [np.array([190.0, -590.0, 60.0]), np.array([430.0, -560.0, 330.0]), np.array([420.0, -420.0, 560.0])], lambda t: 50 - 10 * t, 10, 32, 16, lambda t, j: JADE if (j // 3) % 2 else RUBY, 34.0)
    c = np.array([-648.0, 262.0, 424.0]); w.part = "hand of Alfonso"; w.plate(c, Z, UP, (74, 40, 60), W.BLUE); [w.plate(c + X * 21 * j + UP * 52, Z, UP, (16, 20, 48), W.BLUE) for j in (-1.5, -0.5, 0.5, 1.5)]; g = np.array([410.0, -375.0, 590.0]); w.plate(g, Z, UP, (70, 40, 60), W.BLUE); [w.plate(g + X * 21 * j + UP * 46, Z, UP, (16, 20, 36), W.BLUE) for j in (-1.5, -0.5, 0.5)]
    p = spot_(0); f = W.unit(-p * np.array([1, 0, 1]) + Z * 520); q = np.cross(UP, f); e = cross(w, p + UP * 270, f, 1.0, GOLD); string(w, e[1] - UP * 10, p + (q * 0.27 + UP * 0.66 + f * 0.12) * 196); string(w, e[2] - UP * 10, p + (-q * 0.27 + UP * 0.66 + f * 0.12) * 196); string(w, e[3] - UP * 10, p + UP * 250 - f * 12)


def council(w):
    c = np.array([40.0, GROUND + 8, 850.0]); f = W.unit(np.array([0.2, 0, 1.0])); s = np.cross(UP, f); person(w, c, f, 170, JADE, GOLD, "the man from the council"); w.part = "clip board"; w.plate(c + UP * 88 + f * 46 + s * 34, W.unit(f + UP * 0.4), UP, (46, 8, 60), W.BLUE); w.plate(c + UP * 116 + f * 38 + s * 34, W.unit(f + UP * 0.4), s, (10, 14, 22), GOLD); w.part = "string on his arm"; w.rod([c + UP * 104 - s * 46 + f * 18, c + UP * 700 - s * 46 - Z * 60], 6, 6, 48, RUBY)


def theatre(w):
    w.part = "curtain"
    for v in (-1, 1):
        for i in range(25):
            a = v * (0.98 + 0.052 * i); r = 1010 + 34 * (i % 2)
            for j in range(7):
                y = -470 + 146.0 * j; rr = min(r, math.sqrt(1096.0 ** 2 - y * y)); w.plate(out(a) * rr + UP * y, W.unit(-out(a) + np.cross(UP, out(a)) * (0.35 if i % 2 else -0.35)), UP, (56, 14, 142), RUBY if i % 5 else JADE)
            w.part = "fringe of the curtain"; w.plate(out(a) * min(r, 925) - UP * 562, -out(a), UP, (50, 16, 30), GOLD); w.part = "curtain"
    w.part = "swag over the stage"
    for k in range(9):
        a0 = -1.5 + 0.375 * k; [w.plate(out(a0 + 0.034 * (j - 4)) * 860 + UP * (668 - 80 * math.cos((j - 4) * 0.36) - 34 * m), W.unit(-out(a0)), W.unit(np.cross(UP, out(a0)) + UP * 0.3 * math.sin((j - 4) * 0.36)), (31, 14, 34), GOLD if m == 2 else RUBY) for j in range(9) for m in range(3) if abs(a0) > 0.3]
    w.part = "star on the back cloth"
    for i in range(26):
        a = 2.36 + 0.063 * i; y = -380 + 187.0 * ((i * 3) % 7); r = math.sqrt(1092.0 ** 2 - y * y); o = out(a); q = np.cross(UP, o); [w.plate(o * r + UP * y + (q * math.cos(b) + UP * math.sin(b)) * 17, -o, q * math.cos(b) + UP * math.sin(b), (13, 9, 32), GOLD if i % 3 else JADE) for b in np.arange(5) * math.tau / 5 + 0.3]
    w.part = "back cloth"
    for j in range(13):
        y = -520 + 122.0 * j; r = math.sqrt(1136.0 ** 2 - min(1100.0, abs(y)) ** 2); n = max(2, int(1.72 * r / 130)); [w.plate(out(2.28 + 1.72 * (i + 0.5) / n) * r + UP * y, W.unit(out(2.28 + 1.72 * (i + 0.5) / n) * r + UP * y), np.cross(UP, out(2.28 + 1.72 * (i + 0.5) / n)), (114, 14, 1.72 * r / n - 7), W.BLUE) for i in range(n)]
    w.part = "footlight"
    for i in range(17): a = -0.72 + 0.09 * i; c = out(a) * 925 + UP * (GROUND + 8); w.plate(c + UP * 18, W.unit(out(a) + UP * 0.3), UP, (52, 11, 40), JADE); w.ring(c + UP * 22 - out(a) * 24, UP, 15, 30, 8, 7, GOLD)


def build(w):
    alfonso(w)
    strung(w)
    hands(w)
    for i in range(LINE): puppet(w, i)
    council(w)
    theatre(w)
    roof(w, "roof of the cave", lambda m, q: JADE if (m + 2 * q) % 9 == 0 else W.BLUE)
    w.part = "stage"; ground(w, lambda m, q: GOLD if (m + q) % 3 == 0 else RUBY if (m + q) % 6 == 1 else W.BLUE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of Alfonso", "nose of Alfonso", "cheek of Alfonso", "mouth of Alfonso", "join of the jaw", "bell on the cap", "cap of Alfonso", "collar of Alfonso", "hand of Alfonso", "eye of one of the puppets", "nose of one of the puppets", "hat of one of the puppets", "head of one of the puppets", "arm of one of the puppets", "coat of one of the puppets", "leg of one of the puppets", "wooden cross", "string", "hat of the man from the council", "head of the man from the council", "arm of the man from the council", "coat of the man from the council", "leg of the man from the council", "clip board", "string on his arm", "large wooden cross", "wheel for the rope", "rope to Alfonso", "arm of Alfonso", "coat of Alfonso", "face of Alfonso", "star on the back cloth", "swag over the stage", "fringe of the curtain", "curtain", "footlight", "back cloth", "roof of the cave", "stage")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Masks", "membrane": "Hands", "cytoplasm": ("Bolt", "braid"), "sky": "Lanterns"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Gallus", "element": "Space", "count": 3},
]
HIVES = []
