"""A cave outside a town, in January, with the fair put away in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "fairasleep"
SEED = 6466
NAME = "They Were All Facing the Other Way"
DESCRIPTION = "The core is the horses, under a sheet. It all goes in here in November, when the wet comes, and it comes out again at Easter, and Mr Fitch sits with it. He has a chair, and a stove, and a flask. He used to do the tickets. And it is a very quiet job. It is only that at three in the morning there is a sort of a creak, and the big wheel goes round. It just goes the once, ever so slowly, and it stops. The first year, he ran. He put it down in the book as wind. And then he had a think about it. It had been standing still since November, with its arms up, you would want to turn over. So now he goes round at five to three and he sees that there is nothing in the way. And this winter there was one of the horses had got its head out. It was out at the front, under the edge of the sheet, and it was looking at him. It is a green one with a gold nose. He looked at it, and it looked at him. He had been with that fair for thirty one years, and nobody had ever asked him if he wanted a go. And it lifted up. It was only the corner of the sheet, and it was only about as high as a step. He has not put that in the book at all. And when they came for it at Easter they had the sheet off, and there was a young man who said, well, that is a funny thing. They were all facing the other way. Mr Fitch was folding up his chair. He said that he had wanted to see where it had been."
ORIGIN = {
    "maker": "a very large roundabout with a sheet over it",
    "today": "a cave with a whole fair asleep in it for the winter",
    "needs": "a very large roundabout under a sheet with the hooves of the horses showing and one horse with its head out, a big wheel that goes all the way round it with its seats wrapped up, a slide round a tower, a striped tent, swing boats, small cars in rows with sheets on, strings of lamps that are not lit, a man on a chair with a stove and a flask, hanging stones",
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


def horses(w):
    """The sheet hangs in folds from a point, and there are feet under it."""
    w.part = "patch on the sheet"; [on(w, x, y, a, (52, 24, 52), T, 522) for x, y, a, T in ((-0.45, 0.35, 0.2, GOLD), (0.5, 0.1, -0.3, JADE), (0.16, 0.6, 0.1, GOLD), (-0.62, -0.04, 0.4, JADE))]
    w.part = "rope round the sheet"; [w.ring(UP * y, UP, r, 13, 13, 44, GOLD) for y, r in ((205, 493), (330, 424))]
    w.part = "sheet over the horses"
    for m in range(19):
        v = 0.1 + 0.1093 * m; drop = max(0, v - 1.571) * 488; v = min(v, 1.571); r = 488 * math.sin(v); n = 12 * max(1, round(math.tau * r / 12 / 46))
        for q in range(n):
            a = math.tau * (q + 0.5) / n; f = math.sin(12 * a); d = np.array([math.sin(v) * math.sin(a), math.cos(v), math.sin(v) * math.cos(a)])
            if m > 17 and f < 0: continue
            w.plate(d * (490 + 15 * f * min(1, v)) - UP * drop, d, np.cross(UP, d), (50, 14, math.tau * r / n - 3), GOLD if m == 17 else W.BLUE if m % 6 == 3 else RUBY)
    w.part = "ball on the top"; [w.ring(UP * (524 + 30 * j), UP, (32, 24, 40, 24)[j], 28, 15, 9, GOLD) for j in range(4)]
    names = {"M": ("mane of the horse", GOLD), "X": ("head of the horse", JADE), "E": ("eye of the horse", RUBY), "N": ("nose of the horse", GOLD)}
    for j, row in enumerate(("....X.X....", "...MXXX....", "..MXXXXX...", ".MMXXEXXX..", ".MXXXXXXXX.", "MMXXXXXXNNN", "MXXXXXXNNNN", "MXXXX..NNN.", "MXXXX......", "MXXXXX.....", "XXXXXX.....")):
        for i, x in enumerate(row):
            if x != ".": w.part, T = names[x]; w.plate(np.array([-130.0 + 27 * i, 40.0 - 27 * j, 542.0 + 6 * math.sin(math.pi * (j + 0.5) / 11)]), Z, X, (26, 52 if x == "X" else 60, 26), T)
    w.part = "hoof of a horse"; L = [(np.array([math.sin(a), 0, math.cos(a)]) * 455, i) for i, a in enumerate(np.arange(26) * math.tau / 26)]; [w.plate(p + UP * -372, UP, W.unit(np.cross(UP, p)), (34, 24, 42), GOLD) for p, i in L]; w.part = "leg of a horse"; [w.plate(p * 0.985 + UP * -316, W.unit(p), W.unit(UP + W.unit(np.cross(UP, p)) * 0.25 * (-1) ** i), (24, 24, 84), JADE) for p, i in L]
    w.part = "floor of the roundabout"; [w.ring(UP * -398, UP, r, 24, 58, n, JADE) for r, n in ((520, 50), (455, 44), (390, 38))]; w.part = "lamp of the roundabout"; w.ring(UP * -436, UP, 488, 24, 24, 40, GOLD)


def wheel(w):
    R = 850.0; at = lambda a, r, z: np.array([r * math.sin(a), r * math.cos(a), z])
    for z in (-58, 58):
        w.part = "rim of the big wheel"; w.ring(Z * z, Z, R, 26, 34, 84, JADE); w.ring(Z * z, Z, 640, 20, 22, 64, RUBY); w.part = "spoke of the big wheel"; [w.rod([at(a, 562, z), at(a, R - 30, z)], 19, 19, 54, GOLD) for a in np.arange(16) * math.tau / 16]
        [w.rod([at(a + 0.03, 655, z), at(a + math.tau / 16 - 0.03, R - 24, z)], 9, 9, 54, W.BLUE) for a in np.arange(16) * math.tau / 16]
    w.part = "axle of a seat"; [w.plate(at(a, R, 0), at(a, 1, 0), Z, (14, 14, 88), GOLD) for a in np.arange(16) * math.tau / 16]
    for i, a in enumerate(np.arange(16) * math.tau / 16): c = at(a, R + 46, 0) - UP * 14 if math.cos(a) < -0.4 else at(a, R + 50, 0); T = RUBY if i % 2 else JADE; w.part = "sheet on a seat"; [w.ring(c - UP * (-44 + 27 * j), UP, (24, 48, 60, 64)[j], 24, 12, (8, 12, 15, 16)[j], GOLD if j == 2 else T) for j in range(4)]


def round_about(w):
    p = np.array([-610.0, GROUND + 6, -430.0]); w.part = "tower of the slide"
    for j in range(13): w.ring(p + UP * (26 + 50 * j), UP, 92 - 3.4 * j, 46, 16, 16, RUBY if j % 2 else W.BLUE)
    [w.ring(p + UP * (690 + 34 * j), UP, (84, 60, 32)[j], 32, 18, (14, 11, 7)[j], GOLD) for j in range(3)]; w.part = "slide"
    for i in range(96): b = 0.27 * i; o = np.array([math.cos(b), 0, math.sin(b)]); s = np.array([-math.sin(b), 0, math.cos(b)]); r = 142 - 0.44 * i; c = p + o * r + UP * (22 + 6.2 * i); w.plate(c, UP, s, (46, 9, 34), GOLD); w.plate(c + o * 27 + UP * 13, o, s, (28, 7, 36), JADE)
    p = np.array([600.0, GROUND + 6, -430.0]); w.part = "tent"
    for i in range(24):
        b = math.tau * i / 24; o = np.array([math.cos(b), 0, math.sin(b)]); s = np.array([-math.sin(b), 0, math.cos(b)]); T = RUBY if i % 2 else GOLD; [w.plate(p + o * 208 + UP * (40 + 74 * j), o, UP, (52, 13, 71), T) for j in range(2)]; d = W.unit(UP * 1.1 - o); n = W.unit(o * 1.1 + UP); [w.plate(p + UP * 163 + o * 214 + d * (34 + 66 * j), n, d, ((49, 36, 22, 9)[j], 13, 63), T) for j in range(4)]
    w.part = "flag of the tent"; w.rod([p + UP * 385, p + UP * 470], 9, 9, 40, JADE); w.plate(p + UP * 452 + X * 34, Z, X, (30, 6, 58), JADE)
    for k, (x, z) in enumerate(((-820, -20), (820, -20), (-330, -860), (330, -860))):
        p = np.array([float(x), GROUND + 6, float(z)]); o = W.unit(p * np.array([1, 0, 1])); s = np.cross(UP, o); w.part = "frame of the swing boats"; [w.rod([p + s * 100 * v + o * 44 * e, p + s * 100 * v + UP * 226], 13, 13, 46, GOLD) for v in (-1, 1) for e in (-1, 1)]; w.plate(p + UP * 238, UP, s, (17, 17, 236), GOLD); w.part = "swing boat"; q = p + UP * 74; [w.plate(q + o * 38 * i + UP * 12 * i * i, W.unit(UP - o * 0.62 * i), o, (72, 13, 40), RUBY if k % 2 else JADE) for i in (-1, 0, 1)]; w.part = "rope of a swing boat"; [w.rod([q + o * 52 * e + UP * 36, p + UP * 224 + o * 5 * e], 7, 7, 40, W.BLUE) for e in (-1, 1)]
    for i in range(15):
        a = 0.62 + (i % 5) * 0.17; v = 1 if i % 2 else -1; r = 640 + 118 * (i // 5); p = np.array([v * r * math.sin(a), GROUND + 6, r * math.cos(a)]); o = W.unit(p * np.array([1, 0, 1])); s = np.cross(UP, o); T = (RUBY, JADE, GOLD)[i % 3]; w.part = "small car under a sheet"; w.plate(p + UP * 44, UP, o, (62, 16, 84), T); [w.plate(p + UP * 24 + s * 38 * e, s, o, (36, 10, 84), T) for e in (-1, 1)]; [w.plate(p + UP * 24 + o * 48 * e, o, s, (36, 10, 62), T) for e in (-1, 1)]; w.plate(p + UP * 62 - o * 12, UP, o, (44, 14, 44), T); w.part = "pole of a small car"; w.rod([p + UP * 72 - o * 14, p + UP * 150 - o * 22], 7, 7, 38, GOLD if T != GOLD else JADE)


def lamps(w):
    for i in range(18):
        a = math.tau * (i + 0.5) / 18; q = np.array([math.cos(a), 0, math.sin(a)]); p0 = UP * 690 + q * 60; p1 = q * 930 + UP * 330; at = lambda t: p0 + (p1 - p0) * t + UP * (190 * math.sin(math.pi * t))
        if abs(math.sin(a)) < 0.12: continue
        w.part = "string of lamps"; w.rod([at(t) for t in np.linspace(0, 1, 12)], 6, 6, 62, W.BLUE); w.part = "lamp on a string"; [w.plate(at(t) - UP * 19, Z, UP, (15, 15, 21), (GOLD, RUBY, JADE)[j % 3]) for j, t in enumerate(np.linspace(0.06, 0.96, 15))]


def front(w):
    p = np.array([-120.0, GROUND + 6, 790.0]); w.part = "chair of Mr Fitch"; w.plate(p + UP * 40, UP, X, (48, 9, 50), GOLD); w.plate(p + UP * 78 + X * -28 + Z * 6, X, UP, (48, 8, 66), GOLD); [w.plate(p + X * 20 * v + Z * 18 * e + UP * 18, Z, UP, (8, 8, 34), GOLD) for v in (-1, 1) for e in (-1, 1)]; person(w, p + UP * 46 + X * 6, W.unit(X * 0.7 - Z * 0.8), 108, JADE, RUBY, "Mr Fitch")
    q = np.array([60.0, GROUND + 6, 810.0]); w.part = "stove"; w.ring(q + UP * 40, UP, 27, 62, 12, 9, RUBY); w.part = "fire in the stove"; [w.plate(q + X * 10 * i + UP * (84 + 6 * (i == 0)), Z, UP, (12, 12, 24), GOLD) for i in (-1, 0, 1)]; w.part = "flask"; w.ring(p + X * 78 + UP * 24, UP, 13, 42, 9, 7, JADE)
    w.part = "stone that hangs from the roof"
    for i in range(70):
        a = 2.39996 * i; r = 330 + 640 * math.sqrt((i + 0.5) / 70); top = math.sqrt(1118.0 ** 2 - r * r); c = np.array([r * math.cos(a), top, r * math.sin(a)]); n = 2 + (i * 7) % 3
        [w.ring(c - UP * (26 + 40 * j), UP, max(7, (n - j) * 9), 38, 12, 7, JADE if j == n - 1 else W.BLUE) for j in range(n)]
    w.part = "wall of the cave"
    for m in range(6):
        y = -470 + 118 * m; r = math.sqrt(1118.0 ** 2 - (abs(y) + 58) ** 2) - 14; n = int(math.tau * r / 150)
        for q in range(n):
            a = 0.95 + (math.tau - 1.9) * (q + 0.5 * (m % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * r + UP * y, o, UP, (math.tau * r / n * 0.68, 16 + 16 * ((q * 5 + m) % 3), 108), JADE if (3 * q + m) % 12 == 0 else GOLD if (3 * q + m) % 12 == 6 else W.BLUE)
    roof(w, "roof of the cave", lambda m, q: W.BLUE); w.part = "floor of the cave"; ground(w, lambda m, q: GOLD if (m + 2 * q) % 11 == 0 else JADE if (m + 2 * q) % 11 == 5 else W.BLUE)


def build(w):
    horses(w)
    front(w)
    wheel(w)
    round_about(w)
    lamps(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the horse", "nose of the horse", "mane of the horse", "head of the horse", "patch on the sheet", "rope round the sheet", "sheet over the horses", "ball on the top", "hoof of a horse", "leg of a horse", "floor of the roundabout", "lamp of the roundabout", "head of Mr Fitch", "hat of Mr Fitch", "arm of Mr Fitch", "coat of Mr Fitch", "leg of Mr Fitch", "chair of Mr Fitch", "fire in the stove", "stove", "flask", "rim of the big wheel", "spoke of the big wheel", "axle of a seat", "sheet on a seat", "tower of the slide", "slide", "flag of the tent", "tent", "swing boat", "frame of the swing boats", "rope of a swing boat", "small car under a sheet", "pole of a small car", "lamp on a string", "string of lamps", "stone that hangs from the roof", "roof of the cave", "wall of the cave", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Carousel", "membrane": "Lampions", "cytoplasm": ("Star", "rings"), "sky": "Hush"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
