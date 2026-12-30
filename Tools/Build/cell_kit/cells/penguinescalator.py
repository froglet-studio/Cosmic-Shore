"""A big shop in an ice cave, at five to six, with everybody on their way home."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "penguinescalator"
SEED = 6351
NAME = "It Has Stopped, and So Have They"
DESCRIPTION = "The core is the sign at the bottom. It was going up very nicely. There were a hundred and twenty of them on it, one to a step, all standing on the right. And then it gave a sort of a sigh, and it stopped. That was on the Tuesday. And they were very good about it. Nobody pushed. Somebody said, well, this is nice, and somebody else said, it will be the wrong sort of ice. They have rung the bell. They have sent for a man. There is one near the top who can see the door from where he is, it is six steps, he can feel the draught. He has told the others what it is like. And they have had to make a life of it. There is a school, on the third bend. There have been two weddings, and one of them had to be shouted. Montague came on the Friday. He is the man. He looked at it for a good long time, he sucked his teeth, he has not got any teeth, and he said that he would have to come up and have a look at the top. So he got on. He is just behind the lady with the bags. He has got his flask. And there is a very small one who was let go of for a second, and he has gone up all of it, one step at a time, right to the top, and he has come back down again and told them. They said, not now, dear."
ORIGIN = {
    "maker": "the stop sign on a moving staircase",
    "today": "a moving staircase which has stopped, with penguins on it",
    "needs": "a very large round picture of a stop sign, a moving staircase that winds all the way round a cave with a penguin on every other step, a penguin from behind with a tool bag, a penguin with two shopping bags, a very small penguin",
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


def stop(w):
    w.part = "edge of the sign"; V = [(0.60 * math.cos(math.pi / 8 + math.pi * i / 4), 0.60 * math.sin(math.pi / 8 + math.pi * i / 4)) for i in range(9)]
    for (x0, y0), (x1, y1) in zip(V, V[1:]):
        for q in range(7): t = (q + 0.5) / 7; on(w, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, math.atan2(y1 - y0, x1 - x0), (38, 30, 500 * math.hypot(x1 - x0, y1 - y0) / 7 - 1.5), GOLD, 508)
    F = {"S": ((17, 15.5, 1, 15.5), (0, 13, 0, 2), (1, 0, 16, 0), (17, -2, 17, -13), (16, -15.5, 0, -15.5)), "T": ((0, 15.5, 17, 15.5), (8.5, 12.5, 8.5, -17)), "O": ((0, -17, 0, 17), (17, -17, 17, 17), (3, 15.5, 14, 15.5), (3, -15.5, 14, -15.5)), "P": ((0, -17, 0, 17), (3, 15.5, 14, 15.5), (17, 17, 17, 0), (3, 1, 14, 1))}; w.part = "word on the sign"
    for n, ch in enumerate("STOP"):
        for x0, y0, x1, y1 in F[ch]:
            u, v = -(x1 - x0) / 104, (y1 - y0) / 100; L = math.hypot(u, v); m = max(1, round(L / 0.12)); h = math.atan2(v, u)
            for q in range(m): z = (q + 0.5) / m; on(w, (0.475, 0.255, 0.030, -0.262)[n] - x0 / 104 + u * z, y0 / 100 + v * z, h, (24, 30, 500 * L / m - 1.5), GOLD, 508)
    w.part = "fish on the sign"
    for y, e in ((0.33, 1), (-0.33, -1)): [on(w, e * x, y, 0.0, (z, 24, 25), JADE, 504) for x, z in ((0.10, 14), (0.05, 28), (0.0, 34), (-0.05, 26), (-0.10, 12), (-0.145, 30))]
    w.part = "back of the sign"; shell(w, lambda d: RUBY, 27, 474.0, 56)


def bird(w, c, o, g, k):
    t = (JADE, RUBY, JADE, GOLD, RUBY)[k % 5]; w.part = "penguin on the stairs"; w.plate(c + UP * 30, o, UP, (36, 32, 44), t); w.plate(c + UP * 65, o, g, (24, 26, 28), t); w.plate(c + UP * 81, o, g, (6, 20, 20), t); w.part = "front of a penguin"; w.plate(c + UP * 27 - o * 20, o, UP, (22, 6, 34), W.BLUE); w.part = "beak of a penguin"; w.plate(c + UP * 63 + g * 20, o, g, (8, 11, 14), GOLD if t != GOLD else RUBY); w.part = "foot of a penguin"; [w.plate(c + g * 10 * v + UP * 4 - o * 9, UP, o, (15, 7, 28), GOLD if t != GOLD else RUBY) for v in (-1, 1)]; w.part = "flipper of a penguin"; [w.plate(c + g * 23 * v + UP * 34, o, W.unit(UP - g * 0.25 * v), (8, 17, 32), t) for v in (-1, 1)]
    if k % 6 == 2: w.part = "hat of a penguin"; w.plate(c + UP * 88, o, g, (6, 26, 34), GOLD if t != GOLD else JADE); w.plate(c + UP * 100, o, g, (17, 20, 20), GOLD if t != GOLD else JADE)


def cave(w):
    k = 0; a = 0.95; y = -486.0; i = 0
    while y < 655 and i < 1500:
        r = math.sqrt(1000.0 ** 2 - (y + 40) ** 2); o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o); i += 1
        if math.cos(a) * r / 1000 < 0.52:
            c = o * r + UP * y; w.part = "step of the stairs"; w.plate(c, UP, g, (74, 16, 43), (GOLD, W.BLUE)[i % 2]); w.part = "side of the stairs"; w.plate(c - o * 42 - UP * 12, o, W.unit(g + UP * 0.13), (24, 8, 45), RUBY if (i // 8) % 2 else JADE); w.part = "rail of the stairs"; w.plate(c + o * 22 + UP * 58, o, W.unit(g + UP * 0.13), (9, 14, 45), W.BLUE)
            if i % 3 == 0: k += 1; bird(w, c + UP * 8 - o * 8, o, g, k)
        a += 45.0 / r; y += 45.0 * 185 / (math.tau * r)
    M, R = 27, 1072.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 8 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "ice of the shop"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), JADE if d[1] > 0.93 else W.BLUE)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "foot of Montague"; [w.plate(c + s * 36 * v + UP * 9 + f * 14, UP, f, (38, 16, 58), GOLD) for v in (-1, 1)]; w.part = "back of Montague"; [w.ring(c + UP * (34 + 33 * j), UP, (68, 78, 78, 68, 54)[j], 32, 32, (13, 15, 15, 13, 11)[j], JADE) for j in range(5)]; w.part = "tail of Montague"; w.plate(c - f * 96 + UP * 24, W.unit(f + UP * 0.8), s, (30, 14, 44), JADE); h = c + UP * 200; w.part = "head of Montague"; [w.ring(h + UP * 28 * j, UP, (38, 36)[j], 27, 27, 9, JADE) for j in range(2)]
    w.part = "cap of Montague"; w.ring(h + UP * 53, UP, 38, 20, 32, 10, RUBY); w.plate(h + UP * 70, UP, f, (62, 13, 62), RUBY); w.plate(h + UP * 50 + f * 74, UP, s, (32, 9, 50), RUBY); w.part = "belt of Montague"; [w.plate(c - f * 100 + s * 30 * i + UP * 82, f, s, (18, 9, 28), RUBY if i else GOLD) for i in (-1, 0, 1)]; w.part = "flipper of Montague"; w.rod([c + s * 80 + UP * 158, c + s * 112 + UP * 116, c + s * 120 + UP * 74], 15, 32, 34, JADE); w.rod([c - s * 80 + UP * 158, c - s * 118 + UP * 186, c - s * 126 + UP * 236], 15, 32, 34, JADE)
    w.part = "bag of Montague"; b = c + s * 126 + UP * 32; w.plate(b, s, f, (44, 36, 74), GOLD); w.plate(b + UP * 28, s, f, (8, 14, 36), RUBY); w.part = "spanner of Montague"; e = c - s * 128 + UP * 264; w.rod([e - UP * 8, e + UP * 56], 13, 11, 30, GOLD); [w.plate(e + UP * 72 + s * 15 * v, f, W.unit(UP + s * 0.2 * v), (12, 13, 30), GOLD) for v in (-1, 1)]
    p = np.array([395.0, GROUND + 24, 640.0]); w.part = "foot of the lady"; [w.plate(p + X * 34 * v + Z * 56 + UP * 9, UP, Z, (36, 16, 60), GOLD) for v in (-1, 1)]; w.part = "side of the lady"
    for j in range(5):
        r, n = (68, 78, 78, 68, 54)[j], (13, 15, 15, 13, 11)[j]
        for i in range(n): b = math.pi / 2 + math.tau * i / n; dr = X * math.cos(b) + Z * math.sin(b); w.plate(p + dr * r + UP * (34 + 33 * j), dr, UP, (32, 30, 32), W.BLUE if dr[2] > 0.72 and j < 4 else RUBY)
    h = p + UP * 200; w.part = "head of the lady"; [w.ring(h + UP * 28 * j, UP, (38, 36)[j], 27, 27, 9, RUBY) for j in range(2)]; w.part = "beak of the lady"; [w.ring(h + Z * (64 + 19 * j) + UP * 8, Z, (9, 5)[j], 18, 13, (6, 4)[j], GOLD) for j in range(2)]; w.part = "eye of the lady"; [w.plate(h + Z * 54 + X * 19 * v + UP * 31, Z, UP, (13, 10, 15), GOLD) for v in (-1, 1)]; w.part = "hat of the lady"; w.ring(h + UP * 48, UP, 42, 11, 38, 11, JADE); w.ring(h + UP * 65, UP, 26, 21, 26, 7, JADE); w.plate(h + UP * 90 + X * 24, Z, W.unit(UP + X * 0.5), (12, 11, 40), GOLD)
    w.part = "flipper of the lady"; [w.rod([p + X * 80 * v + UP * 158, p + X * 116 * v + UP * 126 + Z * 12, p + X * 122 * v + UP * 92 + Z * 24], 15, 30, 33, RUBY) for v in (-1, 1)]; w.part = "shopping of the lady"
    for v in (-1, 1): e = p + X * 126 * v + Z * 30; [w.plate(e + UP * (16 + 24 * j), Z, X, (23, 38, 56), JADE if (j + v) % 2 else GOLD) for j in range(2)]; w.plate(e + X * 10 + UP * 62, Z, W.unit(UP + X * 0.3), (13, 14, 26), W.BLUE)
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "very small penguin"; [w.ring(q + UP * (18 + 24 * j), UP, (24, 26)[j], 23, 22, 7, W.BLUE) for j in range(2)]; w.ring(q + UP * 64, UP, 19, 21, 20, 7, JADE); w.plate(q + UP * 80, UP, X, (28, 9, 28), JADE); w.part = "face of the small one"; w.plate(q + UP * 62 + Z * 36, Z, X, (7, 14, 11), GOLD); [w.plate(q + UP * 70 + X * 9 * v + Z * 33, Z, UP, (7, 7, 8), RUBY) for v in (-1, 1)]; w.part = "flipper of the small one"; [w.plate(q + X * 46 * v + UP * 50, Z, W.unit(X + UP * 0.9 * v), (9, 17, 28), JADE) for v in (-1, 1)]
    w.part = "floor of the shop"; ground(w, lambda m, q: JADE if (m * 3 + q) % 7 == 0 else RUBY if (m * 3 + q) % 7 == 3 else W.BLUE)


def build(w):
    stop(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "word on the sign", "edge of the sign", "fish on the sign", "back of the sign", "spanner of Montague", "bag of Montague", "cap of Montague", "belt of Montague", "head of Montague", "tail of Montague", "foot of Montague", "flipper of Montague", "back of Montague", "beak of the lady", "eye of the lady", "hat of the lady", "shopping of the lady", "head of the lady", "foot of the lady", "flipper of the lady", "side of the lady", "face of the small one", "flipper of the small one", "very small penguin", "beak of a penguin", "hat of a penguin", "front of a penguin", "foot of a penguin", "flipper of a penguin", "penguin on the stairs", "step of the stairs", "side of the stairs", "rail of the stairs", "ice of the shop", "floor of the shop")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Icebloom", "membrane": "PaperChains", "cytoplasm": ("Snowflake", "rings"), "sky": "Frost"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Penguin", "element": "Mass", "count": 3},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
