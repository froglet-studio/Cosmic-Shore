"""A small place under a hill where they mend wings, on a Thursday in the spring."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "wingcloak"
SEED = 6360
NAME = "It Is Only Until Hers Are Ready"
DESCRIPTION = "The core is hers. They are gold, with a green spot, they were her grandmother's. There was only a bit of a rattle. She thought that it might be the damp. And Mr Paddock put them up on the hook, and he is a toad, he has never flown in his life, and he sucked the air in through his teeth. He said, who did these for you. And he said that he could get the part, but it would have to come from Belgium. He has got a hundred and forty pairs in, as it is. It is the time of year. And Columbine said, but I have got to be at a christening. So he went round the back, and he was gone for a bit, and he came out with these. It is so that you can still get about. They come with it, there is nothing to pay. They are off a bat. They are black, they are a good plain leather, and there is a scratch on one that he has made her sign for. And she said some things that you do not hear from a fairy, and she put them on. They do not flutter. They go. She has been round the church twice, and one of those was upside down. And that was a month ago. He has rung up three times to say that hers are done, and there is only ever somebody singing, a long way off, and the wind."
ORIGIN = {
    "maker": "a pair of fairy's wings on a hook",
    "today": "a place where wings are mended, and a fairy who has been lent a bat's",
    "needs": "a very large round picture of a pair of wings with a spot on each of them, pairs of wings on hooks in rows all the way round a cave, a fairy from behind in a pair of bat's wings, a toad in a cap with a bill, a pair of dancing shoes",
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


def wings(w):
    Q = 0.059; rows = (".WWWW.......", "WWWWWWW.....", "WWWWWWWWW...", "WWSSSWWWWW..", "WWSSSWWWWWW.", "WWSSSWWWWWWW", ".WWWWWWWWWWW", "..WWWWWWWWWW", "....WWWWWWWW", "...WWWWWWWWW", "..WWWWWWWWW.", "..WWSSWWWW..", "..WWSSWWW...", "..WWWWWW....", "...WWWW.....", "....WW......")
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == ".": continue
            edge = any(not (0 <= j + a < len(rows) and 0 <= i + b < 12 and rows[j + a][i + b] != ".") for a, b in ((0, -1), (1, 0), (-1, 0)))
            for v in (-1, 1): w.part = "spot on her wing" if ch == "S" else "edge of her wing" if edge else "her wing"; on(w, v * (12.1 - i) * Q, 0.45 - j * 0.0605, 0.0, (28.5, 34 if ch == "S" else 28 if edge else 22, 28), JADE if ch == "S" else GOLD, 507 if ch == "S" else 503)
    w.part = "strap of her wings"; [on(w, 0, 0.33 - 0.07 * j, 0.0, (34, 38, 32), JADE, 510) for j in range(9)]; w.part = "hook for her wings"; [on(w, 0.075 * math.cos(b), 0.50 + 0.075 * math.sin(b), b + math.pi / 2, (17, 36, 26), W.BLUE, 508) for b in np.linspace(-0.5, 3.9, 9)]
    w.part = "dark behind the wings"; shell(w, lambda d: RUBY, 27, 474.0, 56)


def pair(w, a, y, k):
    r = math.sqrt(1002.0 ** 2 - (y + 20) ** 2); o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o); t, t2 = ((RUBY, GOLD), (JADE, GOLD), (RUBY, JADE), (GOLD, RUBY), (JADE, RUBY), (RUBY, GOLD), (GOLD, JADE))[k % 7]; c = o * r + UP * y; m = (k + k // 7) % 5
    w.part = "hook for a pair"; w.plate(c + UP * 41 + o * 6, o, UP, (7, 22, 18), W.BLUE); w.part = "strap of a pair"; w.plate(c + UP * 4, o, UP, (9, 20, 52), t2)
    for v in (-1, 1):
        w.part = "wing on a hook"
        if m == 0: [w.plate(c + g * x * v + UP * z, o, W.unit(UP + g * h * v), (wd, 11, L), t) for x, z, h, wd, L in ((16, 14, 0.5, 18, 42), (33, 24, 0.9, 20, 34), (15, -20, -0.6, 17, 30), (28, -30, -0.8, 15, 24))]
        elif m == 1: [w.plate(c + g * (9 + 12 * i) * v + UP * (18 - 6 * i), o, W.unit(UP + g * (0.10 + 0.12 * i) * v), (11, 10, 58 - 9 * i), t) for i in range(4)]
        elif m == 2: [w.plate(c + g * x * v + UP * z, o, W.unit(g * v + UP * h), (13, 10, L), t) for x, z, h, L in ((30, 22, 0.35, 50), (29, 4, 0.05, 46), (25, -14, -0.3, 40), (20, -31, -0.6, 32))]
        elif m == 3: [w.plate(c + g * (18 + 13 * math.cos(b)) * v + UP * (s0 + 13 * math.sin(b)), o, W.unit(-g * math.sin(b) * v + UP * math.cos(b)), (15, 11, 17), t) for s0 in (16, -20) for b in np.arange(5) * math.tau / 5]
        else: [w.plate(c + g * x * v + UP * z, o, W.unit(UP + g * h * v), (15, 11, L), t) for x, z, h, L in ((14, 8, 0.25, 56), (30, 14, 0.4, 44), (44, 17, 0.6, 30))]
        w.part = "spot on a wing"; w.plate(c + g * (24 if m != 1 else 21) * v + UP * 19 - o * 10, o, UP, (11, 6, 11), t2)
    w.part = "ticket on a pair"; w.plate(c - UP * 34 - o * 5, o, W.unit(UP + g * 0.2 * math.sin(2.7 * k)), (13, 6, 18), W.BLUE)


def cave(w):
    k = 0
    for q, th in enumerate(np.arange(-0.36, 0.86, 0.148)):
        y = 1002.0 * math.sin(th); r = math.sqrt(1002.0 ** 2 - (y + 20) ** 2); n = int(math.tau * r / 124)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n; k += 1
            if math.cos(a) * r / 1002 < 0.51: pair(w, a, y, i * 5 + q * 3 + k // 11)
        m = int(math.tau * r / 92); w.part = "rail for the hooks"
        for i in range(m):
            a = math.tau * i / m
            if math.cos(a) * r / 1002 < 0.54: o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * (r + 14) + UP * (y + 56), o, np.cross(UP, o), (15, 16, 88), W.BLUE)
    M, R = 27, 1072.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 8 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "earth of the hill"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), JADE if d[1] > 0.93 else W.BLUE)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "foot of Columbine"; [w.plate(c + s * 18 * v + UP * 8, UP, f, (20, 14, 42), GOLD) for v in (-1, 1)]; w.part = "leg of Columbine"; [w.plate(c + s * 18 * v + UP * (32 + 28 * j), f, UP, (17, 17, 27), GOLD) for v in (-1, 1) for j in range(2)]; w.part = "petal of her skirt"; [w.plate(c + (s * math.cos(b) + f * math.sin(b)) * (58 + 4 * (i % 2)) + UP * (92 - 5 * (i % 2)), W.unit(s * math.cos(b) + f * math.sin(b) + UP * 0.5), W.unit(-UP + (s * math.cos(b) + f * math.sin(b)) * 0.7), (27, 11, 60), RUBY if i % 2 else GOLD) for i, b in enumerate(np.arange(12) * math.tau / 12)]; w.part = "bodice of Columbine"; [w.ring(c + UP * (124 + 27 * j), UP, (28, 34)[j], 26, 22, (7, 8)[j], RUBY) for j in range(2)]
    h = c + UP * 192; w.part = "head of Columbine"; [w.ring(h + UP * 25 * j, UP, (27, 27)[j], 24, 24, 8, GOLD) for j in range(2)]; w.part = "hair of Columbine"; w.ring(h + UP * 42, UP, 26, 17, 28, 8, RUBY); w.ring(h + UP * 66, UP, 15, 26, 20, 6, RUBY); w.part = "arm of Columbine"; w.rod([c + s * 42 + UP * 158, c + s * 74 + UP * 184, c + s * 96 + UP * 232], 14, 14, 29, GOLD); w.rod([c - s * 42 + UP * 158, c - s * 74 + UP * 128, c - s * 62 + UP * 102], 14, 14, 29, GOLD); w.part = "wand of Columbine"; w.rod([c + s * 98 + UP * 240, c + s * 110 + UP * 288], 8, 8, 25, W.BLUE); [w.plate(c + s * 114 + UP * 304 + (s * math.cos(b) + UP * math.sin(b)) * 14, f, s * math.cos(b) + UP * math.sin(b), (9, 10, 20), JADE) for b in np.arange(5) * math.tau / 5 + math.pi / 2]
    w.part = "bone of a bat's wing"; e = c - f * 46 + UP * 156; [w.rod([e + s * 14 * v, e + s * 74 * v + UP * 62, e + s * 158 * v + UP * 34], 13, 14, 31, JADE) for v in (-1, 1)]; [w.rod([e + s * 74 * v + UP * 56 - f * 3, e + s * (74 + x) * v - UP * z], 8, 11, 30, JADE) for v in (-1, 1) for x, z in ((-28, 62), (12, 72), (52, 56))]; w.part = "skin of a bat's wing"; [w.plate(e + s * x * v + UP * z + f * 8, f, W.unit(UP - s * h * v), (wd, 7, L), RUBY) for v in (-1, 1) for x, z, h, wd, L in ((36, 8, -0.3, 22, 66), (66, -10, 0.1, 24, 96), (100, -8, 0.4, 24, 88), (130, 4, 0.6, 18, 60))]
    p = np.array([395.0, GROUND + 24, 640.0]); w.part = "counter of the shop"; [w.plate(p + Z * 84 + X * 44 * i + UP * (27 + 53 * j), Z, X, (51, 20, 42), W.BLUE if (i + j) % 2 else GOLD) for i in range(-2, 3) for j in range(2)]; w.plate(p + Z * 76 - X * 57 + UP * 116, UP, X, (58, 14, 110), GOLD); w.plate(p + Z * 76 + X * 57 + UP * 116, UP, X, (58, 14, 110), GOLD); w.part = "coat of Mr Paddock"; [w.ring(p - Z * 22 + UP * (34 + 34 * j), UP, (60, 64, 66, 60)[j], 33, 30, (13, 14, 14, 13)[j], RUBY) for j in range(4)]
    h = p - Z * 14 + UP * 172; w.part = "head of Mr Paddock"; [w.ring(h + UP * 27 * j, UP, (66, 56)[j], 26, 32, (14, 12)[j], JADE) for j in range(2)]; w.part = "mouth of Mr Paddock"; [w.plate(h + Z * 87 * math.cos(b) + X * 87 * math.sin(b) + UP * 2, X * math.sin(b) + Z * math.cos(b), X * math.cos(b) - Z * math.sin(b), (7, 8, 27), RUBY) for b in (-0.64, -0.32, 0, 0.32, 0.64)]; w.part = "eye of Mr Paddock"; [w.ring(h + X * 38 * v + Z * 44 + UP * 54, Z, 14, 18, 14, 7, JADE) for v in (-1, 1)]; [w.plate(h + X * 38 * v + Z * 48 + UP * 54, Z, UP, (20, 20, 20), GOLD) for v in (-1, 1)]; w.part = "cap of Mr Paddock"; w.ring(h + UP * 62 - Z * 12, UP, 28, 24, 26, 9, RUBY); w.ring(h + UP * 79 - Z * 12, UP, 30, 9, 28, 9, GOLD)
    w.part = "arm of Mr Paddock"; [w.rod([p + X * 78 * v + UP * 140, p + X * 100 * v + UP * 150 + Z * 48, p + X * 66 * v + UP * (152 if v > 0 else 176) + Z * 100], 20, 20, 31, JADE) for v in (-1, 1)]; w.part = "bill"; w.plate(p - X * 64 + UP * 208 + Z * 106, Z, UP, (40, 9, 50), GOLD); [w.plate(p - X * 64 + UP * z + Z * 114, Z, X, (6, 6, 27), RUBY) for z in (196, 209, 222)]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "dancing shoe"; [w.plate(q + X * (28 * v + 4) + UP * 7 - Z * (6 * v), UP, W.unit(Z + X * 0.25 * v), (27, 13, 66), RUBY) for v in (-1, 1)]; [w.ring(q + X * (28 * v + 4) + UP * 20 - Z * (6 * v + 14), UP, 13, 14, 12, 7, RUBY) for v in (-1, 1)]; w.part = "bow of a shoe"; [w.plate(q + X * (28 * v + 4 + 10 * u) + UP * 22 + Z * (18 - 6 * v), W.unit(UP + Z * 0.3), W.unit(X + Z * 0.5 * u), (13, 9, 16), GOLD) for v in (-1, 1) for u in (-1, 1)]
    w.part = "floor of the hill"; ground(w, lambda m, q: JADE if (m * 3 + q) % 7 == 0 else GOLD if (m * 3 + q) % 7 == 3 else W.BLUE)


def build(w):
    wings(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hook for her wings", "strap of her wings", "spot on her wing", "edge of her wing", "her wing", "dark behind the wings", "wand of Columbine", "bone of a bat's wing", "skin of a bat's wing", "hair of Columbine", "head of Columbine", "arm of Columbine", "bodice of Columbine", "petal of her skirt", "foot of Columbine", "leg of Columbine", "bill", "eye of Mr Paddock", "mouth of Mr Paddock", "cap of Mr Paddock", "head of Mr Paddock", "arm of Mr Paddock", "coat of Mr Paddock", "counter of the shop", "bow of a shoe", "dancing shoe", "spot on a wing", "ticket on a pair", "strap of a pair", "wing on a hook", "hook for a pair", "rail for the hooks", "earth of the hill", "floor of the hill")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Moths", "membrane": "Butterflies", "cytoplasm": ("Bat", "clumps"), "sky": "Lanterns"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Dragonfly", "element": "Time", "count": 4},
    {"species": "Cicada", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
