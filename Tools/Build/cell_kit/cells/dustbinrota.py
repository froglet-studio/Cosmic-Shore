"""The inside of a dust bin, in a side passage, with the lid on, on a night with snow in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "dustbinrota"
SEED = 6166
NAME = "Thursday Is the Fox"
DESCRIPTION = "The core is the cabbage. Neither of them wants the cabbage. There is a rota. It is scratched on the inside of the lid, and it was the cat who did it, she has got the hand writing. It is Monday and Thursday for the fox, and it is Tuesday and Friday for the cat, and on a Wednesday two men come and it is all gone, it is like Christmas the wrong way round. They have never met. You do not like to. But he will leave her the skin off the salmon, on a bit of clean paper. And she will leave him the bone. And there was a birthday, once, and there was half of a candle, and nobody has ever said whose it was. And then it snowed. It snowed so that you did not know what day it was. And the lid went up, and there was somebody in. They both said that they were so sorry. She said, I think that you will find it is Friday. He said that it was Thursday. They had the lid down to have a look at it, and they had to sit quite close to see. And there is a line at the bottom, under Saturday, she had forgotten that she had ever put it. It is in very small letters. It says, Sunday, both. They looked at that. You could not hear a thing. And he moved the cabbage over."
ORIGIN = {
    "maker": "a cabbage with folded leaves",
    "today": "inside a dust bin in the snow, that a cat and a fox take turns to use",
    "needs": "a very large round cabbage with leaves folded over each other and veins, fluted bin walls that close in all round with two hoops, a lid that leans across the top with scratches on it, a cat and a fox from behind side by side with their tails round, bones, half a candle on a cake, a tin with its lid up, a rota on a board, a bottle, news paper on the floor",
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


def cabbage(w):
    w.part = "vein of the cabbage"; [on(w, 0.0, -0.44 + 0.104 * i, 0.0, (52 - 3 * i, 16, 51), GOLD, 497) for i in range(9)]
    for v in (-1, 1):
        for k, y in enumerate((-0.30, -0.06, 0.18)): [on(w, v * (0.12 + 0.10 * j), y + 0.07 * j + 0.012 * j * j, v * (0.62 + 0.05 * j), (22, 16, 60), GOLD, 497) for j in range(3 - (k == 2))]
    w.part = "edge of a leaf"; [on(w, 0.68 * math.cos(h) + 0.03 * math.sin(9 * h), 0.68 * math.sin(h), h + 0.5 * math.cos(9 * h), (28, 16, 56), GOLD, 497) for h in np.arange(34) * math.pi / 17]
    w.part = "side of the cabbage"; shell(w, lambda d: JADE, 27, 474.0, 56)


def bin(w):
    N = 60
    for i in range(N):
        a = 2 * math.pi * (i + 0.5) / N; o = np.array([math.sin(a), 0, math.cos(a)])
        if o[2] > 0.67: continue
        for k in range(10):
            y = GROUND + 66 + 122 * k; R = min(975 + 26 * (1 if i % 4 < 2 else -1), math.sqrt(1088 ** 2 - (abs(y) + 62) ** 2) - 24)
            hoop = k in (2, 7); w.part = "hoop of the bin" if hoop else "flute of the bin"; w.plate(o * R + UP * y, o, UP, (2 * math.pi * R / N * 0.95, 30 if hoop else 20, 114), RUBY if hoop else GOLD if i % 4 == 0 and k % 2 else W.BLUE)
    n = W.unit(np.array([0.16, 1, -0.05])); a, b = W.unit(np.cross(n, Z)), None; b = np.cross(n, a); c0 = np.array([0.0, 735.0, -60]); w.part = "lid of the bin"
    for r, m in ((130, 8), (230, 14), (330, 20), (430, 26), (530, 32), (630, 38)):
        for i in range(m):
            h = 2 * math.pi * (i + 0.5) / m; u = a * math.cos(h) + b * math.sin(h); c = c0 + u * r + n * (44 - 0.0001 * r * r)
            if np.linalg.norm(c) < 1030 and c[2] < 420: w.plate(c, n, np.cross(n, u), (90, 22, 2 * math.pi * r / m * 0.94), GOLD if r == 630 else JADE if r == 330 else W.BLUE)
    w.part = "handle of the lid"; w.rod([c0 + n * 60 - a * 90, c0 + n * 130 - a * 60, c0 + n * 130 + a * 60, c0 + n * 60 + a * 90], 28, 28, 50, RUBY)


def rubbish(w):
    for i in range(20):
        a = 1.12 + (2 * math.pi - 2.24) * (i + 0.5) / 20; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); c = o * (690 + 50 * (i % 3)) + UP * (GROUND + 24); m = i % 5
        if m == 0: w.part = "bottle"; [w.ring(c + UP * (24 + 46 * j), UP, (34, 36, 32, 14)[j], 44, 18, (10, 10, 10, 7)[j], JADE) for j in range(4)]
        elif m == 1: w.part = "tin with its lid up"; [w.ring(c + UP * (16 + 31 * j), UP, 44, 29, 18, 12, W.BLUE if j != 1 else RUBY) for j in range(3)]; w.plate(c + UP * 142 + o * 40, W.unit(o + 0.2 * UP), UP, (74, 10, 74), GOLD)
        elif m == 2: w.part = "box in the bin"; w.plate(c + UP * 60, W.unit(o + 0.3 * s), W.unit(UP + 0.2 * s), (110, 60, 116), W.BLUE)
        elif m == 3: w.part = "bone"; w.rod([c + UP * 20 - s * 60, c + UP * 90 + s * 60], 22, 22, 44, W.BLUE); [w.plate(c + UP * (20 if v < 0 else 90) + s * 76 * v + UP * 14 * q, o, UP, (26, 26, 24), W.BLUE) for v in (-1, 1) for q in (-1, 1)]
        else: w.part = "egg box"; [w.ring(c + s * (-50 + 50 * q) + UP * 20, UP, 20, 30, 14, 8, GOLD) for q in range(3)]


def beast(w, c, f, k, t, t2, name, bushy):
    s = np.cross(UP, f); w.part = name; [w.ring(c + UP * (30 + 34 * j) * k + f * (6 * j - 12) * k, UP, (64, 70, 66, 56, 44, 34)[j] * k, 33 * k, 28 * k, (13, 14, 14, 12, 10, 9)[j], t) for j in range(6)]; h = c + UP * 262 * k + f * 34 * k; w.part = "head of the " + name; [w.ring(h + UP * (-26 + 28 * j) * k, UP, (38, 46, 34)[j] * k, 27 * k, 28 * k, (10, 12, 9)[j], t) for j in range(3)]
    w.part = "ear of the " + name; [w.plate(h + s * 42 * v * k + UP * (72 + 26 * q) * k, f, W.unit(UP + 0.15 * s * v), ((48 - 22 * q) * k, 18 * k, 26 * k), t if q else t2) for v in (-1, 1) for q in (0, 1)]; w.part = "nose of the " + name; w.plate(h + f * (72 if bushy else 58) * k - UP * 12 * k, UP, f, (30 * k, 26 * k, (64 if bushy else 26) * k), t2)
    w.part = "tail of the " + name; q = [c - f * 82 * k + UP * 20, c - f * 128 * k + s * 40 * k + UP * 22, c - f * 124 * k + s * 120 * k + UP * 24, c - f * 60 * k + s * 164 * k + UP * 26]; w.rod(q, (56 if bushy else 26) * k, (50 if bushy else 26) * k, 40 * k, lambda i, n: t2 if i >= n - 2 else t)


def front(w):
    f = W.unit(np.array([0.42, 0, -0.9])); beast(w, np.array([-250.0, GROUND + 24, 775.0]), f, 1.12, W.BLUE, RUBY, "cat", False); beast(w, np.array([-480.0, GROUND + 24, 610.0]), f, 1.38, RUBY, GOLD, "fox", True)
    p = np.array([385.0, GROUND + 24, 650.0]); d = W.unit(np.array([-0.35, 0, 0.94])); t = np.cross(UP, d); w.part = "rota"; [w.plate(p + UP * (60 + 46 * j), d, t, (44, 14, 256), W.BLUE if j < 7 else GOLD) for j in range(8)]; w.part = "day on the rota"
    for j in range(7): y = 338 - 46 * j; [w.plate(p + UP * y + d * 13 - t * (-70 + 0 * q), d, t, (12, 9, 80), JADE) for q in (0,)]; [w.plate(p + UP * y + d * 13 + t * x, d, UP, (28, 9, 28), T) for x, T in (((-30, RUBY),) if j in (0, 3) else ((-80, JADE),) if j in (1, 4) else ((-30, RUBY), (-80, JADE)) if j == 6 else ())]
    b = np.array([90.0, GROUND + 24, 745.0]); w.part = "cake with a candle"; w.ring(b + UP * 14, UP, 38, 27, 26, 12, GOLD); w.ring(b + UP * 40, UP, 34, 20, 26, 11, W.BLUE); w.rod([b + UP * 40, b + UP * 90], 13, 13, 24, RUBY); w.plate(b + UP * 106, Z, UP, (14, 12, 24), GOLD)
    w.part = "news paper"; ground(w, lambda m, q: W.BLUE if (m + q) % 4 else JADE)


def build(w):
    cabbage(w)
    front(w)
    rubbish(w)
    bin(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "vein of the cabbage", "edge of a leaf", "side of the cabbage", "nose of the cat", "ear of the cat", "head of the cat", "cat", "tail of the cat", "nose of the fox", "ear of the fox", "head of the fox", "fox", "tail of the fox", "day on the rota", "rota", "cake with a candle", "bone", "egg box", "tin with its lid up", "bottle", "box in the bin", "handle of the lid", "lid of the bin", "hoop of the bin", "flute of the bin", "news paper")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Allotment", "membrane": "Fishbones", "cytoplasm": ("Snowflake", "streams"), "sky": "Neighbour"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
