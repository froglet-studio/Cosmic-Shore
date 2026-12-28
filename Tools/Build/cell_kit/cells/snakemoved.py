"""A cave with a snake in it, on the day that number fourteen moved house."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, seen, line

KEY = "snakemoved"
SEED = 6480
NAME = "That Will Be for Us"
DESCRIPTION = "The core is most of number fourteen. They were moving. They had it all out on the pavement, very neatly, and they went back in for one minute to see if they had left the gas on. He is a tidy eater. He began with the lamp. You can see how he went. That is the step ladder, he is a bit stiff along there. That is the double bass. That is an umbrella, and it went up when it was half way down, and he does not want to talk about it. He can not do corners now, he has to be helped. And if he laughs you get some piano. They came after him with a torch. It was not hard, there was a tea towel and then there was a spoon. And they all came in, with their coats on, and there he was. And they said, have you seen any furniture. He thought about it. He looked them right in the eye, and he said no, he had not. And it was very quiet. You could hear the clock going, and it was not anybody's clock. And then the telephone rang."
ORIGIN = {
    "maker": "a very large lump in a snake",
    "today": "a cave where a snake has eaten all of the furniture from a house",
    "needs": "a very large snake with a round lump in the middle, a telephone that you can see the shape of, a piano, a step ladder, a double bass, an open umbrella, a chair and a standard lamp that you can see the shape of, a head with its eyes to one side, a family in coats with a torch and suitcases, an empty van with its doors open, a tea towel, spoons, a cave with stones that hang",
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


def lump(w):
    """The telephone is nearest to the front."""
    rows = ["..#########..", ".###########.", "####.....####", "###..###..###", "....#####....", "...##...##...", "..##.....##..", "..##.....##..", "..###...###..", ".###########.", ".###########."]
    w.part = "telephone"; pixels(w, rows, 0.062, 0.36, GOLD); w.part = "ringing"; [on(w, (0.5 + 0.09 * j) * math.cos(b) * v, 0.12 + (0.5 + 0.09 * j) * math.sin(b), v * (b + math.pi / 2), (17, 22, 36), W.BLUE, 514) for v in (-1, 1) for j in (0, 1) for b in (0.2, 0.42, 0.64)]
    w.part = "key of the piano"; [on(w, 0.058 * i, -0.52 - 0.008 * abs(i), 0, (74, 22, 26), W.BLUE, 512) for i in range(-6, 7)]; [on(w, 0.058 * i + 0.029, -0.47 - 0.008 * abs(i), 0, (42, 18, 15), GOLD, 532) for i in range(-6, 6) if i % 7 not in (2, 6)]
    w.part = "lump in the snake"; rows = 38
    for m in range(rows):
        v = math.pi * (m + 0.5) / rows; r = 487 * math.sin(v); n = 6 * max(1, int(round(math.tau * r / 44 / 6)))
        for q in range(n):
            a = math.tau * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(v), math.sin(v) * math.sin(a), math.sin(v) * math.cos(a)]); g = abs(((12 * q / n) % 2) - 1) * 5; T = RUBY if abs((m % 10) - 5) < g - 0.6 else JADE; w.plate(d * 487, d, W.unit(X - d * d[0]), (math.tau * r / n - 3, 13, math.pi * 487 / rows - 3), T)


def skin(t, j):
    return RUBY if j % 5 == 0 else GOLD if j % 15 == 8 else JADE


def along(w, pts, profile, colour, name, step=30.0):
    """As tube, but told how far along it is in units, and it comes back with a way to ask for a place."""
    p = np.array(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); line = []
    for i in range(1, len(p) - 2):
        for t in np.arange(0, 1, 0.05): line.append(0.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    line = np.array(line + [p[-2]]); far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]); at = lambda x: np.array([np.interp(x, far, line[:, i]) for i in range(3)]); n = int(far[-1] / step); w.part = name
    for j in range(n): x = far[-1] * (j + 0.5) / n; r = profile(x); f = W.unit(at(min(x + 14, far[-1])) - at(max(x - 14, 0))); w.ring(at(x), f, r, step - 3, 16, max(7, int(math.tau * r / 38)), colour(x, j))
    return at, far[-1]


def bump(x, c, wide):
    return math.exp(-((x - c) / wide) ** 2)


def tail_end(w):
    """From the end of his tail, round the back, to the lump. The lamp, the double bass and the umbrella are in here."""
    pts = [out(0.42) * 960 - UP * 500, out(0.8) * 930 - UP * 500, out(1.25) * 860 - UP * 478, out(1.75) * 830 - UP * 440, out(2.35) * 830 - UP * 400, out(2.95) * 830 - UP * 330, out(3.55) * 830 - UP * 220, out(4.1) * 800 - UP * 80, np.array([-660.0, 0.0, -60.0]), np.array([-505.0, 0.0, 0.0])]
    thing = lambda x: 78 * max(0.0, 1 - abs(x - 560) / 105) * (x < 560) + 78 * (560 <= x < 580) if x < 700 else 62 * bump(x, 1080, 74) + 40 * bump(x, 1230, 52) if x < 1500 else (104 * max(0.0, 1 - (x - 1890) / 150) if 1890 < x < 2040 else 0.0)
    at, far = along(w, pts, lambda x: min(1.0, 0.16 + x / 420) * 58 + thing(x) + 64 * bump(x, LUMP, 120), lambda x, j: GOLD if thing(x) > 9 else skin(x, j), "body of the snake"); f = lambda x: W.unit(at(x + 10) - at(x - 10))
    w.part = "string of the double bass"
    for e in (-1, 0, 1): d = W.unit(np.array([0, 1.0, 0]) + np.cross(UP, f(1150)) * 0.24 * e); w.rod([at(x) + d * (58 + thing(x) + 17) for x in np.arange(990, 1330, 34)], 7, 9, 36, RUBY)
    w.part = "spoke of the umbrella"; s = np.cross(UP, f(1895)); u = np.cross(f(1895), s); [w.plate(at(1888) + (s * math.cos(b) + u * math.sin(b)) * 172, f(1895), W.unit(s * math.cos(b) + u * math.sin(b)), (13, 15, 44), RUBY) for b in np.arange(10) * math.tau / 10]
    w.part = "end of his tail"; c = at(0); g = -f(20); [w.ring(c + g * (14 + 24 * j), g, 15 - 4 * j, 21, 9, 6, GOLD) for j in range(3)]


LUMP = 3350.0                                                # how far it is from the end of his tail to the lump


def front_end(w):
    """From the lump, over the top and down to his head. The step ladder and the chair are in here."""
    head = np.array([-500.0, -170.0, 800.0]); pts = [np.array([505.0, 0.0, 0.0]), np.array([650.0, 20.0, -20.0]), np.array([800.0, 190.0, -60.0]), np.array([730.0, 520.0, -60.0]), np.array([420.0, 790.0, -20.0]), np.array([0.0, 830.0, 40.0]), np.array([-420.0, 770.0, 120.0]), np.array([-740.0, 480.0, 230.0]), np.array([-850.0, 120.0, 360.0]), np.array([-740.0, -130.0, 610.0]), head]
    rung = lambda x: 24 if 1130 < x < 1730 and int((x - 1130) / 30) % 3 == 0 else 6 if 1130 < x < 1730 else 0; seat = lambda x: 46 if 2110 < x < 2190 else 22 if 2190 <= x < 2330 else 0
    at, far = along(w, pts, lambda x: 58 + 70 * bump(x, 0, 120) + rung(x) + seat(x), lambda x, j: GOLD if rung(x) > 9 or seat(x) else skin(x, j), "body of the snake"); g = lambda x: W.unit(at(x + 10) - at(x - 10))
    w.part = "rail of the step ladder"
    for v in (-1, 1): w.rod([at(x) + W.unit(np.cross(g(x), Z)) * 100 * v for x in np.arange(1130, 1740, 46)], 20, 20, 44, GOLD)
    w.part = "leg of the chair"; f = g(2150); s = W.unit(np.cross(f, UP)); u = np.cross(s, f); [w.rod([at(2150) + (s * a + u * b) * 74, at(2150) + (s * a + u * b) * 128], 19, 19, 27, GOLD) for a in (-1, 1) for b in (-1, 1)]
    f = W.unit(np.array([0.72, -0.1, 0.68])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of the snake"
    for v in (-1, 1): e = head + f * 62 + s * 60 * v + u * 72; w.plate(e, W.unit(u + s * 0.7 * v + f * 0.5), f, (54, 20, 58), W.BLUE); w.plate(e + W.unit(u + s * 0.7 * v + f * 0.5) * 16 - f * 13, W.unit(u + s * 0.7 * v + f * 0.5), f, (24, 13, 26), RUBY)
    w.part = "tongue of the snake"; w.rod([head + f * 205 - u * 16, head + f * 290 - u * 24], 17, 9, 40, RUBY); [w.rod([head + f * 292 - u * 24, head + f * 336 + s * 30 * v - u * 26], 12, 8, 44, RUBY) for v in (-1, 1)]
    w.part = "head of the snake"; [w.ring(head + f * (6 + 32 * j), f, (64, 82, 92, 90, 76, 52)[j], 29, 20, 13, GOLD if j == 5 else JADE) for j in range(6)]


def family(w):
    for k, (x, z, h, T, U) in enumerate(((60, 850, 176, RUBY, GOLD), (-80, 900, 160, GOLD, JADE), (190, 790, 122, JADE, RUBY), (-10, 760, 96, GOLD, RUBY), (300, 860, 146, JADE, GOLD))):
        p = np.array([float(x), GROUND + 6, float(z)]); f = W.unit(np.array([-500.0 - x, 0.0, 700.0 - z])); person(w, p, f, h, T, U, "one of number fourteen"); q = np.cross(UP, f)
        if k in (0, 4): w.part = "suitcase"; w.plate(p - q * 84 + UP * 36, q, f, (66, 26, 88), JADE if k == 0 else RUBY); w.plate(p - q * 84 + UP * 76, q, f, (12, 12, 30), GOLD)
        if k == 1: w.part = "torch"; e = p + UP * 96 + f * 74; w.rod([e, e + f * 62 + UP * 20], 20, 20, 30, RUBY); w.ring(e + f * 78 + UP * 25, W.unit(f + UP * 0.33), 22, 20, 9, 9, GOLD)
    c = np.array([480.0, GROUND + 8, 640.0]); f = W.unit(np.array([-0.35, 0.0, 1.0])); q = np.cross(UP, f); w.part = "wheel of the van"; [w.ring(c + q * 112 * v + UP * 34 + f * e, q, 34, 26, 15, 11, RUBY) for v in (-1, 1) for e in (60, -170)]; w.part = "door of the van"; [w.plate(c + q * 160 * v + UP * 140 + f * 116, W.unit(f + q * 0.35 * v), UP, (90, 13, 176), JADE) for v in (-1, 1)]
    w.part = "empty van"; [w.plate(c + q * 104 * v + UP * (74 + 62 * j) + f * (74 - 66 * i), q, f, (58, 13, 62), GOLD if j == 1 else W.BLUE) for v in (-1, 1) for j in range(3) for i in range(5)]; [w.plate(c + UP * y + f * (74 - 66 * i) + q * 48 * v, UP, f, (92, 13, 62), W.BLUE) for y in (52, 236) for i in range(5) for v in (-1, 1)]; [w.plate(c + UP * (74 + 62 * j) - f * 232 + q * 48 * v, f, UP, (92, 13, 58), W.BLUE) for j in range(3) for v in (-1, 1)]
    w.part = "tea towel"; [w.plate(np.array([-260.0 + 30 * i, GROUND + 7, 700.0]), UP, Z, (28, 9, 96), RUBY if i % 2 else W.BLUE) for i in range(4)]
    for i, (x, z) in enumerate(((160, 610), (330, 540), (-60, 620), (-420, 600), (60, 960))): w.part = "spoon"; c = np.array([float(x), GROUND + 7, float(z)]); q = out(1.3 * i); w.rod([c, c + q * 62], 9, 8, 30, GOLD); w.plate(c + q * 82, UP, q, (26, 10, 38), GOLD)


def rock(w):
    for m in range(17):
        v = 0.07 + 0.1305 * m; r = 1138 * math.sin(v); n = max(5, int(math.tau * r / 150)); w.part = "wall of the cave"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v)
            if (abs((a + math.pi) % math.tau - math.pi) < 0.95 and d[1] < 0.8) or d[1] < -0.52: continue
            h = 15 + 26 * ((5 * i + 3 * m) % 4); w.plate(d * (1142 - h / 2), d, np.cross(UP, d), (142, h, math.tau * r / n - 8), GOLD if (2 * i + 3 * m) % 11 == 0 else RUBY if (2 * i + 3 * m) % 11 == 5 else W.BLUE)
    w.part = "stone that hangs"
    for i, v in enumerate(np.linspace(0.42, 1.12, 34)):
        d = math.sin(v) * out(2.4 * i) + UP * math.cos(v); h = 80 + 40 * (i % 4)
        if d[2] < 0.6: [w.ring(d * 1096 - UP * h * (j + 0.5) / 4, UP, 42 * (1 - j / 4.4), h / 4 - 3, 14, 7, RUBY if j == 3 else W.BLUE) for j in range(4)]
    w.part = "stone that stands"
    for i in range(20): a = 1.0 + 0.215 * i; h = 90 + 50 * ((3 * i) % 4); p = out(a) * (995 if i % 2 else 610); [w.ring(np.array([p[0], GROUND + 6 + h * (j + 0.5) / 4, p[2]]), UP, 46 * (1 - j / 4.6), h / 4 - 3, 15, 8, JADE if j == 3 else W.BLUE) for j in range(4)]


def build(w):
    lump(w)
    front_end(w)
    tail_end(w)
    family(w)
    rock(w)
    w.part = "floor of the cave"; ground(w, lambda m, q: RUBY if (m + q) % 7 == 0 else GOLD if (m + q) % 7 == 4 else W.BLUE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "telephone", "ringing", "key of the piano", "eye of the snake", "tongue of the snake", "head of the snake", "string of the double bass", "spoke of the umbrella", "rail of the step ladder", "leg of the chair", "end of his tail", "hat of one of number fourteen", "head of one of number fourteen", "arm of one of number fourteen", "coat of one of number fourteen", "leg of one of number fourteen", "torch", "suitcase", "body of the snake", "lump in the snake", "wheel of the van", "door of the van", "empty van", "tea towel", "spoon", "stone that stands", "stone that hangs", "wall of the cave", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Keys", "cytoplasm": ("Spoon", "streams"), "sky": "Coal"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
