"""A front door at the top of nine steps, with somebody on them."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "lookfierce"
SEED = 5674
NAME = "He Has Been Told to Look Fierce"
DESCRIPTION = "The core is a door knocker in the shape of a lion. He has had a ring in his mouth for ninety years. He was told on the first day that he was to look fierce, and he has, and it has given him a headache. There is a great deal that he would like to say. He knows who comes to the house, and he knows who goes, and he knows where the spare key is. People take hold of the ring and look him in the eye, and bang him on the chin, and then they talk to the door. The postman always wipes his nose for him with a sleeve. There is a small girl today who cannot reach. She has asked him if he would mind doing it himself. No one has ever asked him before. He has thought about it, and he has put his head back."
ORIGIN = {
    "maker": "a brass door knocker in the shape of a lion",
    "today": "with a ring in his mouth",
    "needs": "a brass lion with a heavy mane, a frown and a ring in his teeth, a door with panels, a letter box and the number nine, a fanlight, a small girl on tiptoe with her arm up, a postman with a letter and a bag, two bay trees in tubs, a bell pull, a boot scraper, milk bottles, railings, the steps",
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


def knocker(w):
    w.part = "eye of the knocker"; [disc(w, 0.28 * e, 0.14, ((66, 26, W.BLUE), (40, 26, JADE), (16, 24, RUBY)), 514) for e in (-1, 1)]; w.part = "frown of the knocker"; [lay(w, [(0.07 * e, 0.22), (0.20 * e, 0.34), (0.36 * e, 0.40), (0.47 * e, 0.36)], t, c, 516 + z) for e in (-1, 1) for t, c, z in ((40, RUBY, 10),)]; [lay(w, [(0.05 * e, 0.40), (0.04 * e, 0.54)], 14, RUBY, 512) for e in (-1, 1)]
    d = F(0, -0.13); u = W.unit(np.cross(d, X)); u = u if u[1] > 0 else -u; w.part = "nose of the knocker"; [w.plate(d * (586 + 6 * j) + X * 34 * i + u * (30 - 26 * j), d, X, (24, 28, 31), RUBY) for j in range(3) for i in range(-2 + j, 3 - j)]; w.part = "muzzle of the knocker"; [[w.ring(d * (512 + 26 * m) + X * 84 * e - u * 62, W.unit(d + X * 0.12 * e), (92, 80, 58)[m], 26, 26, (24, 21, 16)[m], W.BLUE) for m in range(3)] for e in (-1, 1)]; w.part = "whisker"; [w.plate(d * 594 + X * (84 + 22 * i) * e - u * (48 + 20 * j), d, d, (9, 24, 9), RUBY) for e in (-1, 1) for i in (-1, 0, 1) for j in (0, 1)]
    w.part = "tooth of the knocker"; [w.plate(F(0.10 * e, -0.46) * 556, F(0.1 * e, -0.46), UP, (26, 20, 62), W.BLUE) for e in (-1, 1)]; w.part = "ring in his mouth"; c = np.array([0.0, -418.0, 612.0]); ax = W.unit(np.array([0, 0.30, 0.95])); w.ring(c, ax, 176, 44, 44, 26, JADE); w.ring(c, ax, 176, 60, 24, 13, GOLD); orb(w, c - np.cross(ax, X) * 0 + W.unit(UP - ax * ax[1]) * -178, 50, 26, JADE, 13)
    w.part = "mane of the knocker"
    for m, (R0, z, n_, L) in enumerate(((470, 170.0, 30, 150), (478, 80.0, 28, 200), (482, -20.0, 26, 230))):
        for q in range(n_):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n_; g = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-math.sin(a), math.cos(a), 0]); (None if g[1] < -0.82 else [w.plate(g * (R0 + L * (i + 0.5) / 3) + Z * (z - 12 * i) + t * 24 * math.sin(i * 1.3) * (1 if q % 2 else -1), W.unit(Z + g * 0.3), W.unit(g + t * 0.35 * math.cos(i * 1.3) * (1 if q % 2 else -1)), (76 - 18 * i, 28 - 4 * i, L / 3 - 4), (GOLD, RUBY, GOLD)[(m + i) % 3]) for i in range(3)])
    w.part = "knocker"; shell(w, lambda d: GOLD, 25, 482.0, 60)


def callers(w):
    k = 1.32; h = np.array([356.0, -250.0, 665.0]); f, s, u = look(w, h, (-0.34, 0.44, 0.83), k, GOLD, JADE, "o"); g0 = W.unit(np.array([f[0], 0, f[2]])); s0 = np.cross(UP, g0); w.part = "small girl's hat"; [w.ring(h + u * y * k - f * 14, u, R * k, H, T, N, RUBY if y != 52 else W.BLUE) for y, R, H, T, N in ((44, 84, 13, 36, 22), (52, 56, 22, 18, 17), (68, 50, 22, 18, 16), (82, 30, 13, 44, 11))]; w.part = "plait"; [[w.ring(h + s * e * (66 + 5 * m) * k - f * 10 - UP * (6 + 25 * m), UP, 19 - 1.5 * m, 23, 12, 8, RUBY if m != 3 else JADE) for m in range(5)] for e in (-1, 1)]
    w.part = "small girl"; coat(w, h, k, 6, JADE, (38, 56, 64, 76, 92, 108), W.BLUE); arm(w, h, s0, 1, g0, k, (112, -120, 26), (90, -170, 70), JADE); w.part = "arm that cannot reach"; a = h - UP * 122 - s0 * 84; P = [a, a - s0 * 50 + UP * 60 + g0 * 10, a - s0 * 64 + UP * 170, a - s0 * 62 + UP * 262]; w.rod(P, 38, 38, 40, JADE, normal=g0); orb(w, P[-1] + UP * 24, 25, 14, GOLD, 9); [w.plate(P[-1] + UP * 62 + s0 * 13 * v, g0, W.unit(UP + s0 * 0.3 * v), (10, 10, 30), GOLD) for v in (-1, 0, 1)]
    k = 1.42; h = np.array([-356.0, -186.0, 655.0]); f, s, u = look(w, h, (0.36, 0.20, 0.91), k, GOLD, JADE, "o"); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "moustache of the postman"; [w.plate(h + (f * 63 + s * e * (13 + 18 * m) - u * (30 - 3 * m)) * k, f, W.unit(s * e + u * 0.2 * m), (18 - 4 * m, 14, 23), RUBY) for e in (-1, 1) for m in range(2)]; w.part = "postman's cap"; [w.ring(h + u * (48 + 17 * m) * k, u, (58, 68, 40)[m] * k, 24, 20 if m < 2 else 58, (19, 22, 13)[m], (JADE, RUBY, RUBY)[m]) for m in range(3)]; w.plate(h + (u * 42 + f * 72) * k, W.unit(u + f * 0.4), s, (44, 12, 108), JADE); w.ring(h + (u * 56 + f * 62) * k, f, 12, 12, 12, 8, GOLD)
    w.part = "postman"; coat(w, h, k, 6, RUBY, (44, 64, 72, 76, 82, 88), W.BLUE); g1 = arm(w, h, s, 1, f, k, (112, -120, 26), (52, -128, 116), RUBY); g2 = arm(w, h, s, -1, f, k, (112, -120, 26), (88, -186, 74), RUBY); w.part = "letter for number nine"; c = g1 + g0 * 28 + UP * 14; [w.plate(c + s * 42 * i, W.unit(g0 + UP * 0.2), UP, (39, 10, 72), W.BLUE) for i in (-1, 0, 1)]; w.plate(c + s * 42 + UP * 20 + g0 * 10, W.unit(g0 + UP * 0.2), UP, (18, 8, 22), JADE); w.part = "bag of letters"; c = g2 - UP * 30 + g0 * 16; [w.plate(c + s * 40 * i - UP * 40 * j, g0, UP, (37, 24, 37), GOLD) for i in (-1, 0, 1) for j in (0, 1)]; [w.plate(c + s * 26 * i + UP * (34 + 6 * i), g0, W.unit(UP + s * 0.2 * i), (24, 8, 38), W.BLUE) for i in (-1, 0, 1)]


def door(w):
    D = -100.0; w.part = "number nine"; write_(w, "9", np.array([0.0, 735.0, 60.0]), Z, UP, 25, 18, GOLD); w.part = "panel of the door"
    for i in range(-11, 12):
        for j in range(-8, 13):
            p = np.array([72.0 * i, 72.0 * j, D]); R = np.linalg.norm(p)
            if R > 995 or abs(p[0]) < 440 and abs(p[1]) < 440 or R < 560: continue
            edge = abs(i) in (4, 11) or j in (-1, 6, -8, 11, 12); w.part = "panel of the door"; w.plate(p + Z * (12 if edge else 0), Z, UP, (67, 18, 67), JADE if edge else RUBY)
    for e in (-1, 1): b = np.array([e * 720.0, GROUND + 30, 260.0]); w.part = "bay tree"; [orb(w, b + UP * y, R, 30, JADE, 13) for y, R in ((300, 84), (452, 62), (566, 42))]; w.rod([b + UP * 120, b + UP * 215], 24, 24, 42, GOLD, normal=Z); w.part = "tub"; [w.ring(b + UP * (30 * m), UP, 62 + 6 * m, 28, 18, 17, W.BLUE if m != 2 else GOLD) for m in range(4)]
    w.part = "pillar of the porch"; [[w.ring(np.array([e * 868.0, GROUND + 60 + 74 * m, 30.0]), UP, 60 if m in (0, 13) else 46, 70, 20, 16 if m in (0, 13) else 13, GOLD if m in (0, 13) else W.BLUE) for m in range(14) if np.linalg.norm([868, GROUND + 60 + 74 * m, 30]) < 1010] for e in (-1, 1)]
    w.part = "bell pull"; c = np.array([-600.0, 60.0, 110.0]); w.rod([c + UP * 160, c], 9, 11, 40, W.BLUE, normal=Z); w.ring(c - UP * 22, Z, 24, 16, 14, 10, GOLD)
    w.part = "milk bottle"; [[w.ring(np.array([x, GROUND + 34 + 26 * m, z]), UP, (22, 22, 22, 15, 13)[m], 24, 10, (9, 9, 9, 7, 6)[m], W.BLUE if m < 4 else JADE) for m in range(5)] for x, z in ((-96.0, 780.0), (-40.0, 800.0), (16.0, 785.0))]; w.part = "note for the milkman"; w.plate(np.array([92.0, GROUND + 60, 800.0]), W.unit(Z + UP * 0.4), UP, (62, 9, 76), W.BLUE); [w.plate(np.array([92.0, GROUND + 78 - 17 * i, 812.0 + 7 * i]), W.unit(Z + UP * 0.4), X, (6, 7, 44), RUBY) for i in range(3)]
    w.part = "step"
    for m in range(7):
        z = 420.0 + 76 * m; [w.plate(np.array([84.0 * i, GROUND - 14 * m, z]), UP, X, (70, 22, 80), W.BLUE if (i + m) % 3 else JADE if (i - m) % 2 else RUBY) for i in range(-10, 11) if 520 < np.linalg.norm([84.0 * i, GROUND - 14 * m, z]) < 1040]


def build(w):
    knocker(w)
    callers(w)
    door(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the knocker", "frown of the knocker", "nose of the knocker", "tooth of the knocker", "ring in his mouth", "whisker", "muzzle of the knocker", "knocker", "arm that cannot reach", "plait", "small girl's hat", "small girl", "moustache of the postman", "postman's cap", "letter for number nine", "bag of letters", "postman", "mane of the knocker", "number nine", "bell pull", "bay tree", "tub", "pillar of the porch", "milk bottle", "note for the milkman", "step", "panel of the door")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Masks", "membrane": "Keys", "cytoplasm": ("Key", "rays"), "sky": "Mindyourheads"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
