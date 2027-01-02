"""The swimming baths in a cave, just after somebody pulled the chain to see what it was for."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "fortylengths"
SEED = 6516
NAME = "She Has Done Forty Lengths and Not Moved Her Arms"
DESCRIPTION = "The core is the ball. It is the big one, with the stripes, and it is stuck down the hole. There is a chain at the deep end, and there is a notice about the chain. And Peter can not read yet, but he can pull. So it all began to go round. It was very slow at first, and people thought that they had got better at it. Mrs Lamb has done forty lengths since ten o'clock and she has not moved her arms. She has read most of her book. Then the ball went down and it all stopped going down. But it did not stop going round. The man with the whistle has blown it at every one of them. They wave when they come past. There is a queue now to get in."
ORIGIN = {
    "maker": "a striped beach ball that is stuck in a plughole",
    "today": "a swimming baths in a cave with all of the water going round",
    "needs": "a very large striped ball in a hole, water that slopes down to it from all sides in long turning bands, a hundred people in rubber hats who go round in it, some with rubber rings and one with a book, a plug as large as a cart on a long chain, a boy who holds the end of the chain, a high diving board with people who wait on it, two rows of changing rooms with curtains, towels, a man with a whistle, an iron and glass roof",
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


def stander(w, p, u, f, h, k, q, arm=False):
    """Somebody whose up is u."""
    f = W.unit(f - u * (f @ u)); s = np.cross(u, f); T, U = ((JADE, GOLD), (GOLD, RUBY), (RUBY, JADE), (GOLD, JADE), (RUBY, GOLD))[k % 5]; P = lambda x, y, d=0.0: p + (s * x + u * y + f * d) * h; w.part = "leg of " + q; [w.plate(P(0.12 * v, 0.18, 0.05 * v), f, u, (0.15 * h, 0.15 * h, 0.32 * h), U) for v in (-1, 1)]
    w.part = "coat of " + q; w.plate(P(0, 0.54), f, u, (0.42 * h, 0.27 * h, 0.4 * h), T); w.part = "arm of " + q; [w.plate(P(0.29 * v, 0.84 if arm else 0.52), f, W.unit(u + s * 0.35 * v) if arm else u, (0.12 * h, 0.13 * h, 0.38 * h), T) for v in (-1, 1)]; w.part = "head of " + q; w.plate(P(0, 0.88), f, u, (0.27 * h, 0.25 * h, 0.26 * h), U)
    if k % 3 == 0: w.part = "hat of " + q; w.plate(P(0, 1.05), u, s, (0.42 * h, 0.07 * h, 0.42 * h), T)


def out(a):
    return np.array([math.sin(a), 0.0, math.cos(a)])


def along(a):
    """The way that the water goes round."""
    return np.array([math.cos(a), 0.0, -math.sin(a)])


def deep(r):
    """How high the water is, r from the middle. It goes down to the hole."""
    return -130.0 - 310.0 * (max(0.0, 1080.0 - r) / 640.0) ** 1.6


def up(r, a):
    return W.unit(UP - out(a) * (deep(r + 5) - deep(r - 5)) / 10)


def ball(w):
    q = W.unit(np.array([-0.22, 0.42, 0.88])); s = W.unit(np.cross(UP, q)); t = np.cross(q, s)

    def colour(d):
        if d @ q > 0.955 or d @ q < -0.955: return GOLD
        return (RUBY, W.BLUE, GOLD, W.BLUE, JADE, W.BLUE)[int((math.atan2(d @ t, d @ s) / math.tau + 1) * 6) % 6]
    w.part = "button of the ball"; [w.ring(q * (512 + 9 * j), q, 70 - 34 * j, 17, 24, 15 - 6 * j, RUBY) for j in range(2)]
    w.part = "ball"; shell(w, colour, 37, 484.0, 44)


def water(w):
    w.part = "water"
    for j in range(10):
        r = 462 + 66.0 * j; n = int(math.tau * r / 92)
        for i in range(n):
            a = math.tau * (i + 0.37 * j) / n; turn = a / math.tau * 5 + j * 0.42; u = up(r, a); T = JADE if turn % 1 < 0.42 else RUBY if 0.62 < turn % 1 < 0.70 else W.BLUE; w.plate(out(a) * r + UP * (deep(r) - 9), u, along(a), (58, 13, math.tau * r / n - 7), T)
    w.part = "ring of the hole"; w.ring(UP * -492, UP, 400, 26, 34, 40, GOLD); w.part = "drain"; [w.ring(UP * (-560 - 58 * j), UP, 330 - 34 * j, 50, 22, 32 - 3 * j, RUBY if j % 2 else W.BLUE) for j in range(7)]
    w.part = "foam"
    for i in range(90): a = 2.39996 * i; r = 470 + 590 * ((i * 0.618) % 1); w.plate(out(a) * r + up(r, a) * 13 + UP * deep(r), up(r, a), along(a), (9, 8, 54), W.BLUE)


def swimmer(w, r, a, k):
    """Somebody who goes round. k says how they lie in it."""
    p = out(a) * r + UP * (deep(r) + 4); u = up(r, a); f = along(a); s = np.cross(u, f); q = "somebody in the water"; T, U = ((GOLD, RUBY), (RUBY, W.BLUE), (JADE, GOLD), (W.BLUE, RUBY))[k % 4]
    w.part = "hat of " + q; [w.ring(p + u * (43 + 11 * j), u, 15 - 6 * j, 11, 8, 9 - 3 * j, T) for j in range(2)]; w.part = "head of " + q; w.ring(p + u * 27, u, 11, 20, 9, 8, U)
    if k % 5 == 0:
        w.part = "rubber ring"; w.ring(p + u * 8, u, 34, 15, 15, 12, T if T != W.BLUE else GOLD); w.part = "foot of " + q; [w.plate(p + f * 62 + s * 12 * v + u * 16, f, u, (12, 9, 25), U) for v in (-1, 1)]
    elif k % 5 in (1, 3):
        w.part = "body of " + q; w.plate(p - f * 38 + u * 11, u, f, (32, 15, 50), T); w.part = "foot of " + q; [w.plate(p - f * 78 + s * 12 * v + u * 14, u, f, (11, 11, 26), U) for v in (-1, 1)]; w.part = "arm of " + q; [w.plate(p + s * 38 * v + u * 12, u, s, (12, 10, 36), U) for v in (-1, 1)]
    else: w.part = "arm of " + q; v = 1 if k % 2 else -1; w.rod([p + s * v * 16 + u * 8, p + s * v * 30 + u * 34, p + s * v * 34 + u * 72], 10, 10, 34, U); w.plate(p - s * v * 34 + u * 10, u, s, (12, 10, 34), U)


def bathers(w):
    k = 0
    for j, (r, n) in enumerate(((560, 13), (672, 17), (784, 21), (896, 25), (1000, 26))):
        for i in range(n):
            a = math.tau * (i + 0.31 * j) / n
            if j == 2 and i == 0:
                a = 0.17; p = out(a) * r + UP * (deep(r) + 8); u = up(r, a); s = along(a); f = out(a); w.part = "arm chair of Mrs Lamb"; [w.plate(p + s * (-52 + 26 * m) + u * 8, u, f, (23, 18, 98), GOLD if m % 2 else RUBY) for m in range(5)]; w.plate(p - f * 50 + u * 44, f, s, (56, 14, 122), GOLD); q = p + u * 20 - f * 14; w.part = "coat of Mrs Lamb"; w.plate(q + u * 28, u, s, (30, 52, 50), JADE); w.part = "head of Mrs Lamb"; w.ring(q + u * 72, u, 15, 28, 10, 8, W.BLUE); w.part = "hat of Mrs Lamb"; [w.ring(q + u * (95 + 13 * m), u, 23 - 9 * m, 12, 12, 10 - 3 * m, RUBY) for m in range(2)]
                w.part = "book"; [w.plate(q + f * 46 + u * 44 + s * 21 * v, W.unit(u + f * 0.6 - s * 0.35 * v), W.unit(np.cross(s, W.unit(u + f * 0.6))), (38, 7, 50), W.BLUE) for v in (-1, 1)]; continue
            swimmer(w, r + 14 * ((i * 5) % 3 - 1), a, k); k += 1


def side(w):
    w.part = "edge of the bath"
    for i in range(72):
        a = math.tau * (i + 0.5) / 72
        if out(a)[2] > 0.93: continue
        w.plate(out(a) * 1098 - UP * 92, UP, along(a), (62, 24, 89), GOLD if i % 2 else W.BLUE); w.plate(out(a) * 1074 - UP * 128, out(a), along(a), (44, 12, 88), JADE)
    for m in range(2):
        for i in range(27):
            a = 0.86 + (math.tau - 1.72) * i / 26; o = out(a); s = along(a); y = -76 + 236 * m; r = 1086 - 34 * m; w.part = "changing room"; w.plate(o * r - s * r * (math.tau - 1.72) / 56 + UP * (y + 104), s, UP, (52, 13, 196), W.BLUE); w.plate(o * r + UP * (y + 214), UP, s, (60, 15, r * 0.175 - 8), RUBY if (i + m) % 2 else GOLD)
            T = (RUBY, JADE, GOLD)[(i + 2 * m) % 3]; open_ = (3 * i + 5 * m) % 4 == 0; w.part = "curtain"
            [w.plate(o * (r - 6) + s * (-52 + 25 * q) + UP * (y + 112 + 5 * (q % 2)), o, UP, (21, 9, 158), T) for q in range(5) if not (open_ and q > 1)]
            if open_: person(w, o * (r - 12) + s * 34 + UP * (y + 8), -o, 142, (GOLD, RUBY, JADE)[i % 3], W.BLUE, "somebody who waits", i % 8 == 0)
    w.part = "towel"
    for i in range(22): a = 0.92 + (math.tau - 1.84) * i / 21; w.plate(out(a) * 1004 + UP * 408, out(a), UP, (74, 8, 100), (JADE, GOLD, RUBY, W.BLUE)[i % 4]); w.plate(out(a) * 1004 + UP * 344, out(a), along(a), (12, 9, 74), GOLD if i % 4 != 1 else RUBY)
    w.part = "rail of the towels"; [w.plate(out(0.9 + (math.tau - 1.8) * (i + 0.5) / 44) * 1004 + UP * 468, UP, along(0.9 + (math.tau - 1.8) * (i + 0.5) / 44), (12, 12, 98), GOLD) for i in range(44)]


def tower(w):
    """The diving boards. It is on the right as you come in."""
    c = np.array([-800.0, 0.0, 330.0]); f = W.unit(np.array([0.92, 0.0, -0.12])); s = np.cross(UP, f); w.part = "tower"
    for v in (-1, 1): w.rod([c + s * 56 * v + UP * -120, c + s * 56 * v + UP * 540], 15, 15, 64, GOLD)
    [w.plate(c + UP * (-84 + 52 * j), UP, s, (13, 11, 96), W.BLUE) for j in range(12)]
    for m, y in enumerate((150.0, 350.0, 560.0)):
        w.part = "diving board"; [w.plate(c + f * (22 + 50 * i) + UP * y, UP, f, (92 - 6 * i, 15, 46), RUBY if i % 2 else W.BLUE) for i in range(2 + m)]
        person(w, c + f * (20 + 48 * (1 + m)) + UP * (y + 9), f, 150, (JADE, GOLD, RUBY)[m], (GOLD, W.BLUE, GOLD)[m], "somebody on the diving board", True); person(w, c + f * 12 + UP * (y + 9), f, 138, (RUBY, JADE, GOLD)[m], W.BLUE, "somebody on the diving board")


def plug(w):
    """The plug and its chain, on the left, and Peter, who is four."""
    c = np.array([830.0, 60.0, 340.0]); d = W.unit(np.array([-0.55, 0.45, 0.70])); w.part = "plug"; [w.ring(c + d * (30 * j - 40), d, 112 + 7 * j, 27, 26, 20, RUBY if j != 1 else GOLD) for j in range(3)]; [w.ring(c + d * 34, d, 26 + 33 * j, 16, 28, 9 + 8 * j, W.BLUE) for j in range(3)]; w.ring(c + d * 62, np.cross(d, UP), 26, 13, 12, 10, GOLD)
    a = c + d * 92; b = np.array([420.0, -60.0, 900.0]); L = [a + (b - a) * t - UP * 150 * 4 * t * (1 - t) * 0.6 for t in np.linspace(0, 1, 15)]; w.part = "chain"
    for i in range(14): p, q = L[i], L[i + 1]; g = W.unit(q - p); h = W.unit(np.cross(g, UP)); h = h if i % 2 else np.cross(g, h); [w.plate((p + q) / 2 + h * 13 * v, np.cross(g, h), g, (9, 9, np.linalg.norm(q - p) - 4), GOLD) for v in (-1, 1)]
    w.part = "step for a boy"; w.ring(b - UP * 62, UP, 50, 26, 28, 13, W.BLUE); person(w, b - UP * 48, W.unit(X * 0.4 - Z), 104, RUBY, JADE, "Peter", True)
    c = np.array([-590.0, -96.0, 830.0]); w.part = "high chair"; [w.rod([c + np.array([34.0 * u, -20.0, 34.0 * v]), c + np.array([22.0 * u, 96.0, 22.0 * v])], 10, 10, 40, GOLD) for u in (-1, 1) for v in (-1, 1)]; w.plate(c + UP * 104, UP, X, (64, 13, 64), GOLD); person(w, c + UP * 112, -Z, 122, RUBY, W.BLUE, "the man with the whistle"); w.part = "whistle"; w.plate(c + UP * 212 - Z * 38, UP, Z, (12, 14, 24), JADE)


def roof_(w):
    for i in range(20):
        a = math.tau * i / 20; o = out(a); s = along(a); L = [o * 1140 * math.cos(t) + UP * 1140 * math.sin(t) for t in np.linspace(0.46, 1.42, 14)]
        if o[2] > 0.90: continue
        w.part = "iron of the roof"; w.rod(L, 20, 26, 80, GOLD)
        for j in range(6):
            t = 0.52 + 0.145 * j; d = out(a + math.tau / 40) * math.cos(t) + UP * math.sin(t); wide = 1140 * math.cos(t) * math.tau / 20 - 34; w.part = "glass of the roof"; w.plate(d * 1146, d, along(a + math.tau / 40), (142, 10, wide), JADE if (i + j) % 4 == 0 else RUBY if j == 5 else W.BLUE) if wide > 30 else None


def cave(w):
    w.part = "rock"
    for m in range(6):
        v = 1.80 + 0.13 * m; r = 1150 * math.sin(v); n = int(math.tau * r / 150)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v); h = 12 + 12 * ((5 * i + 3 * m) % 4); w.plate(d * (1156 - h / 2), d, np.cross(UP, d), (142, h, math.tau * r / n - 8), RUBY if m % 3 == 1 else W.BLUE) if d[2] < 0.55 else None


def build(w):
    ball(w)
    plug(w)
    tower(w)
    bathers(w)
    side(w)
    water(w)
    roof_(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "button of the ball", "ball", "book", "hat of Mrs Lamb", "head of Mrs Lamb", "coat of Mrs Lamb", "arm chair of Mrs Lamb", "hat of Peter", "head of Peter", "arm of Peter", "coat of Peter", "leg of Peter", "hat of the man with the whistle", "head of the man with the whistle", "arm of the man with the whistle", "coat of the man with the whistle", "leg of the man with the whistle", "hat of somebody on the diving board", "head of somebody on the diving board", "arm of somebody on the diving board", "coat of somebody on the diving board", "leg of somebody on the diving board", "plug", "chain", "whistle", "high chair", "step for a boy", "diving board", "tower", "hat of somebody in the water", "head of somebody in the water", "body of somebody in the water", "arm of somebody in the water", "foot of somebody in the water", "rubber ring", "hat of somebody who waits", "head of somebody who waits", "arm of somebody who waits", "coat of somebody who waits", "leg of somebody who waits", "towel", "rail of the towels", "changing room", "curtain", "edge of the bath", "ring of the hole", "water", "foam", "drain", "iron of the roof", "glass of the roof", "rock")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Splash", "membrane": "Bunting", "cytoplasm": ("Umbrella", "rings"), "sky": "Stillwater"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Otter", "element": "Mass", "count": 3},
    {"species": "Penguin", "element": "Time", "count": 3},
    {"species": "Pelican", "element": "Charge", "count": 3},
    {"species": "Pike", "element": "Space", "count": 4},
]
HIVES = []
