"""A cave with nine hundred clocks in it, at two in the morning, on the last Sunday in October."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "clocksback"
SEED = 6627
NAME = "You Do Get an Hour to Do It In"
DESCRIPTION = "The core is the last one. It is the night when they all go back, and there is only Mr Ollard. There are nine hundred of them. People say, however do you manage it. Well, he starts at two, and he goes up the ladder, and he does the big ones, and he does the ones with a bird in, and he runs. He does not stop for a biscuit. There is one that has to have a door shut on it first. He gets to this one, and he does that, and he is quite out of breath, and he sits down on the step and he has a look to see how long it took him. It is two o'clock. It has not taken him any time at all. He has never told anybody that. He just has his flask. It is the one in the spring that he does not like. He has got just as many to do, and that is the night when there is not an hour to do them in."
ORIGIN = {
    "maker": "a very large alarm clock with two bells",
    "today": "a cave with nine hundred clocks in it",
    "needs": "a very large alarm clock with two bells and a hammer and feet, long pendulums that swing from the roof all the way round like a wave, tall clocks with doors, clocks with a bird on a spring, clocks with a round face on the walls, toothed wheels, a man who runs with a ladder, a flask and a cup on a step, a very long rail with a ladder on wheels, weights on chains, the wall of a cave",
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


def alarm_clock(w):
    w.part = "hand of the clock"; [on(w, -0.052 * k * math.cos(math.pi / 2 - math.tau / 6), 0.052 * k * math.sin(math.pi / 2 - math.tau / 6), -(math.pi / 2 - math.tau / 6), (62 - 6 * k, 18, 36), GOLD, 526) for k in range(-1, 6)]; [on(w, 0, 0.062 * k, math.pi / 2, (48 - 4 * k, 18, 42), GOLD, 526) for k in range(-1, 8)]
    w.part = "mark of an hour"
    for h in range(12): b = math.pi / 2 - math.tau * h / 12; [on(w, r * math.cos(b), r * math.sin(b), b, (34 if h % 3 == 0 else 24, 17, 37), RUBY if h % 3 == 0 else JADE, 512) for r in ((0.44, 0.52) if h % 3 == 0 else (0.52,))]
    w.part = "rim of the clock"; [w.ring(Z * z, Z, r, 44, 42, n, T) for z, r, n, T in ((262, 462, 52, GOLD), (214, 506, 56, RUBY), (-30, 530, 60, GOLD))]
    w.part = "bell of the clock"
    for v in (-1, 1): u = W.unit(np.array([0.72 * v, 1.0, 0.0])); [w.ring(u * (668 + 38 * k), u, r, 36, 28, max(8, int(r / 8)), GOLD if k % 2 == 0 else RUBY) for k, r in enumerate((196, 186, 156, 110, 56))]
    w.part = "hammer of the clock"; w.rod([UP * (535 + 34 * k) for k in range(7)], 18, 18, 32, JADE); w.ring(UP * 780, X, 34, 76, 24, 11, JADE); w.part = "handle of the clock"; w.rod([np.array([330 * math.cos(b), 740 + 200 * math.sin(b), 0.0]) for b in np.linspace(0.55, math.pi - 0.55, 15)], 24, 24, 42, JADE)
    w.part = "foot of the clock"; [w.ring(W.unit(np.array([0.62 * v, -1.0, 0.1])) * (548 + 42 * k), W.unit(np.array([0.62 * v, -1.0, 0.1])), 62 - 12 * k, 40, 30, 12, GOLD if k % 2 else RUBY) for v in (-1, 1) for k in range(4)]
    w.part = "very large clock"; shell(w, lambda d: W.BLUE if d[2] > 0.52 else JADE, 37, 484.0, 46)


def dial(w, c, f, r, T, U, i):
    """A clock face, flat to f."""
    f = W.unit(f); s = np.cross(UP, f); u = np.cross(f, s); w.part = "small hand"; t = 0.7 * i; [w.plate(c + f * 11 + (s * math.sin(b) + u * math.cos(b)) * r * m * 0.5, f, s * math.sin(b) + u * math.cos(b), (r * 0.12, 8, r * m), RUBY if T != RUBY else GOLD) for b, m in ((t, 0.55), (t * 12, 0.78))]; w.part = "face of a clock"; w.ring(c, f, r * 0.30, r * 0.16, r * 0.58, 9, W.BLUE); w.part = "rim of a clock"; w.ring(c + f * 3, f, r, r * 0.30, r * 0.24, max(9, int(r / 5)), T); [w.plate(c + f * 5 + (s * math.sin(b) + u * math.cos(b)) * r * 0.76, f, s * math.sin(b) + u * math.cos(b), (r * 0.10, 8, r * 0.17), U) for b in np.arange(4) * math.tau / 4]


def tall_clock(w, c, f, high, T, U, i):
    s = np.cross(UP, f); w.part = "tall clock"; n = int((high - 130) / 46)
    for k in range(n): [w.plate(c + s * 46 * v + UP * (24 + 46 * k), s, UP, (58, 14, 43), T) for v in (-1, 1)]; [w.plate(c + s * 27 * v + UP * (24 + 46 * k) - f * 22, f, UP, (24, 12, 43), U if k % 2 else T) for v in (-1, 1)]
    y = 46 * n + 60; [w.plate(c + s * 58 * v + UP * y, s, UP, (66, 14, 112), T) for v in (-1, 1)]; [w.plate(c + s * 36 * v + UP * (y + 82), W.unit(UP + s * 0.7 * v), f, (88, 13, 78), U) for v in (-1, 1)]; dial(w, c + UP * y + f * 26, f, 46, U, GOLD if U != GOLD else JADE, i); w.part = "weight on a chain"; [w.ring(c + s * 13 * v + UP * (46 * n - 60 - 30 * ((i + v) % 3) - 26 * k) + f * 4, UP, 8, 23, 7, 7, GOLD if T != GOLD else RUBY) for v in (-1, 1) for k in range(2)]


def clocks(w):
    TT = (RUBY, JADE, GOLD)
    for i in range(14): a = 0.62 + 5.04 * i / 13; o = out(a); tall_clock(w, o * (690 + 70 * (i % 2)) - UP * (735 - 40 * (i % 2)), -o, 330 + 90 * ((i * 2) % 3), TT[i % 3], TT[(i + 1) % 3], i)
    q = 0
    for j, e in enumerate((-0.12, 0.16, 0.44, 0.72, 0.98)):
        n = int(22 * math.cos(e))
        for i in range(n):
            a = 0.50 + (math.tau - 1.0) * (i + 0.5 * (j % 2)) / n; d = out(a) * math.cos(e) + UP * math.sin(e); c = d * 1000; f = -out(a); T, U = TT[q % 3], TT[(q + 1) % 3]; s = np.cross(UP, f)
            if q % 4 == 1:
                w.part = "house of the bird"; [w.plate(c + s * 26 * v + UP * 22 * z, f, UP, (24, 30, 42), T) for v in (-1, 1) for z in (-1, 1)]; [w.plate(c + s * 27 * v + UP * 62, W.unit(UP + s * 0.8 * v), f, (72, 12, 56), U) for v in (-1, 1)]; w.part = "bird on a spring"; [w.ring(c + f * (34 + 13 * k), f, 11, 7, 6, 7, GOLD if T != GOLD else W.BLUE) for k in range(5)]; w.ring(c + f * 108, f, 16, 32, 12, 8, W.BLUE); w.plate(c + f * 132, UP, f, (12, 9, 20), GOLD)
            else: dial(w, c, f, 46 + 14 * ((q * 2) % 3), T, U, q)
            q += 1


def pendulums(w):
    """They swing one after another, like a wave."""
    n = 26
    for i in range(n):
        a = 0.56 + (math.tau - 1.12) * i / (n - 1); o = out(a); s = np.cross(UP, o); top = o * 700 + UP * 780; g = 0.42 * math.sin(math.tau * i / 8.67); long = 560 + 90 * math.sin(math.tau * i / 13); d = W.unit(-UP + s * g + o * 0.16); w.part = "bob of the pendulum"; b = top + d * long; w.ring(b, o, 46, 20, 24, 13, (GOLD, RUBY, JADE)[i % 3]); w.ring(b, o, 17, 24, 17, 7, W.BLUE); w.part = "rod of the pendulum"; [w.plate(top + d * (30 + 54 * k), o, d, (12, 11, 51), (GOLD, RUBY, JADE)[i % 3] if k % 2 else W.BLUE) for k in range(int((long - 70) / 54))]


def rail(w):
    w.part = "rail"; n = 120
    for i in range(n): a = 0.50 + (math.tau - 1.0) * i / n; [w.plate(out(a) * 585 + UP * y, UP, np.cross(UP, out(a)), (15, 15, (math.tau - 1.0) * 585 / n - 2), GOLD if i % 2 else JADE) for y in (-735.0, -300.0)]
    for a in (1.3, 2.9, 4.6): o = out(a); s = np.cross(UP, o); w.part = "ladder on wheels"; [w.plate(o * 606 + s * 27 * v + UP * (-700 + 47.0 * k), o, UP, (10, 10, 45), RUBY) for v in (-1, 1) for k in range(9)]; [w.plate(o * 606 + UP * (-700 + 47.0 * k), o, s, (8, 8, 42), W.BLUE) for k in range(9)]; [w.ring(o * 606 + s * 27 * v - UP * 732, o, 13, 13, 10, 8, JADE) for v in (-1, 1)]
    w.part = "toothed wheel"
    for i in range(9): a = 1.0 + 0.535 * i; c = out(a) * 560 + UP * (-520 + 50 * (i % 2)); f = W.unit(out(a) + UP * 0.8); s = np.cross(UP, out(a)); u = np.cross(f, s); T = (GOLD, JADE, RUBY)[i % 3]; w.ring(c, f, 44, 14, 20, 12, T); [w.plate(c + (s * math.cos(b) + u * math.sin(b)) * 64, f, s * math.cos(b) + u * math.sin(b), (15, 13, 18), T) for b in np.arange(10) * math.tau / 10]


def mr_ollard(w):
    w.part = "stone of the floor"; [w.plate(np.array([92.0 * i, -778.0, 575 - 92.0 * j]), UP, X, (87, 14, 87), RUBY if (i + j) % 2 else W.BLUE) for i in range(-4, 5) for j in range(10) if np.linalg.norm(np.array([92.0 * i, -778.0, 575 - 92.0 * j])) < 1080]
    p = np.array([-150.0, -768.0, 560.0]); f = W.unit(np.array([0.7, 0, 0.8])); person(w, p, f, 320, JADE, GOLD, "Mr Ollard", True); w.part = "ladder of Mr Ollard"; d = W.unit(np.array([0.95, 0.30, -0.1])); g = p + UP * 196 + np.array([0.0, 0, 74]); [w.plate(g + d * 46 * k + W.unit(np.cross(Z, d)) * 26 * v, Z, d, (11, 11, 44), GOLD) for v in (-1, 1) for k in range(-3, 6)]; [w.plate(g + d * 46 * k, Z, np.cross(Z, d), (9, 9, 40), W.BLUE) for k in range(-3, 6)]
    c = np.array([225.0, -768.0, 520.0]); w.part = "step to sit on"; [w.plate(c + np.array([48.0 * i, 22 + 40 * j, -30.0 * j]), UP, X, (110 - 40 * j, 37, 45), JADE if (i + j) % 2 else W.BLUE) for i in (-1, 0, 1) for j in range(2)]; w.part = "flask"; [w.ring(c + np.array([-46.0, 96 + 27.0 * k, -20]), UP, 18 if k < 3 else 12, 25, 12, 9, RUBY if k % 2 else GOLD) for k in range(4)]; w.part = "cup of the flask"; w.ring(c + np.array([20.0, 98, -20]), UP, 18, 28, 9, 9, GOLD)


def cave(w):
    for m in range(18):
        v = 0.12 + 0.135 * m; r = 1150 * math.sin(v); n = max(5, int(math.tau * r / 146)); w.part = "wall of the cave"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v)
            if (d[2] > 0.62 and m > 3) or d[1] < -0.72: continue
            h = 12 + 13 * ((5 * i + 3 * m) % 4); w.plate(d * (1158 - h / 2), d, np.cross(UP, d), (142, h, math.tau * r / n - 8), PATCH if (i + 2 * m) % 12 == 0 else ROCK)


def build(w):
    alarm_clock(w)
    mr_ollard(w)
    rail(w)
    clocks(w)
    pendulums(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hand of the clock", "mark of an hour", "rim of the clock", "bell of the clock", "hammer of the clock", "handle of the clock", "foot of the clock", "very large clock", "hat of Mr Ollard", "head of Mr Ollard", "arm of Mr Ollard", "coat of Mr Ollard", "leg of Mr Ollard", "ladder of Mr Ollard", "flask", "cup of the flask", "step to sit on", "small hand", "face of a clock", "rim of a clock", "bird on a spring", "house of the bird", "weight on a chain", "tall clock", "bob of the pendulum", "rod of the pendulum", "ladder on wheels", "rail", "toothed wheel", "stone of the floor", "wall of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Clocks", "membrane": "Pendulums", "cytoplasm": ("Cog", "whorl"), "sky": "Barometer"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
