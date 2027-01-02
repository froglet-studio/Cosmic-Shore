"""A road that goes down round a cave to the sea, on a warm afternoon, with nine rocking chairs on it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "asfarasthebakery"
SEED = 6631
NAME = "They Have Got As Far As the Bakery"
DESCRIPTION = "The core is Mrs Nunn. There are nine of them, and they sit out on the porch after dinner, and they knit, and they rock. It is a good floor, but it does go down a bit. So each time that they rock they go forward by about an inch. They went off the porch in June. They have been down the steps, and round by the chapel, and a policeman held up the bus. They have got as far as the bakery. None of them has looked up. They are on a hard bit. The wool goes all the way back up the road to the basket, and the cat has come along with it. People have asked if anybody ought to say. It is down hill from there, and then it is the sea. Mrs Nunn did say on Thursday that she thought it had got a bit fresher."
ORIGIN = {
    "maker": "a very round old lady in a rocking chair",
    "today": "a road that winds down round a cave to the sea",
    "needs": "a very round old lady with glasses and a bun and a shawl who knits in a very large rocking chair, eight more old ladies in rocking chairs, a road with a wall that goes down once round, a porch with posts and a basket of wool, one long line of wool, houses with doors and chimneys, a bakery with a very large loaf over the door, a chapel with a spire, a bus, a policeman with his arm up, a cat, waves, a small boat, the wall of a cave",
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


def mrs_nunn(w):
    w.part = "needle of Mrs Nunn"
    for v in (-1, 1): [on(w, v * (0.40 - 0.075 * k), 0.02 + 0.058 * k, math.pi - v * 0.66, (22, 30, 40), GOLD, 528) for k in range(-1, 8)]; [on(w, v * (0.46 + r * math.cos(b)), -0.05 + r * math.sin(b), b, (30, 30, 26), RUBY, 528) for r, m in ((0.0, 1), (0.05, 5)) for b in np.arange(m) * math.tau / m]
    w.part = "knitting of Mrs Nunn"; [on(w, 0.078 * (i + 0.5) + 0.019 * v, -0.02 - 0.075 * j, math.pi / 2 + 0.55 * v, (17, 22, 34), RUBY if j % 4 < 2 else JADE, 516) for i in range(-4, 4) for j in range(7) for v in (-1, 1)]
    w.part = "shawl of Mrs Nunn"; [on(w, x, y, 0.9 * (1 if x > 0 else -1), (34, 18, 40), JADE if q % 2 else W.BLUE, 508) for q in range(4) for t in np.linspace(0.08, 1, 8) for v in (-1, 1) for x, y in ((v * (0.62 * t), 0.36 + 0.09 * q - 0.42 * t * (1 - 0.3 * t) + 0.10 * t),) if x * x + y * y < 0.75]
    w.part = "head of Mrs Nunn"; c = UP * 640; [w.ring(c + UP * (38 * k - 95), UP, r, 36, 40, max(9, int(r / 8)), W.BLUE if k < 4 else GOLD) for k, r in enumerate((66, 100, 116, 116, 108, 80))]; w.part = "bun of Mrs Nunn"; [w.ring(c + UP * (132 + 30 * k), UP, r, 28, 30, 11, GOLD) for k, r in enumerate((44, 60, 44))]; w.part = "glasses of Mrs Nunn"; [w.plate(c + np.array([v * 46 + 32 * math.cos(b), 6 + 32 * math.sin(b), 142]), Z, np.array([-math.sin(b), math.cos(b), 0]), (11, 16, 19), RUBY) for v in (-1, 1) for b in np.arange(10) * math.tau / 10]; w.part = "smile of Mrs Nunn"; [w.plate(c + np.array([48 * math.sin(b), -26 - 34 * math.cos(b), 122]), Z, np.array([math.cos(b), math.sin(b), 0]), (11, 16, 17), RUBY) for b in np.linspace(-0.9, 0.9, 6)]
    w.part = "back of the chair"
    for i in range(-4, 5): x = 92.0 * i; h = 11 - abs(i) // 2; [w.plate(np.array([x * (1 + 0.012 * k), 60 + 62.0 * k, -545 - 12.0 * k]), Z, UP, (34, 26, 59), GOLD if i % 2 else RUBY) for k in range(h)]
    [w.ring(np.array([92.0 * i * 1.1, 60 + 62.0 * (11 - abs(i) // 2) + 14, -545 - 12.0 * (11 - abs(i) // 2)]), UP, 20, 44, 22, 8, GOLD) for i in range(-4, 5)]
    w.part = "arm of the chair"; [w.plate(np.array([v * 548.0, -30, 60.0 * k]), X, Z, (52, 40, 57), RUBY if k % 2 else GOLD) for v in (-1, 1) for k in range(-8, 5)]; [w.ring(np.array([v * 548.0, -86 - 56.0 * j, z]), UP, 22, 53, 20, 8, GOLD) for v in (-1, 1) for z in (-400.0, 200.0) for j in range(8)]
    w.part = "rocker of the chair"; [w.plate(np.array([v * 520.0, 420 - 1020 * math.cos(b), 1020 * math.sin(b) - 80]), np.array([0, math.cos(b), -math.sin(b)]), np.array([0, math.sin(b), math.cos(b)]), (52, 34, 57), RUBY if k % 2 else GOLD) for v in (-1, 1) for k, b in enumerate(np.linspace(-0.62, 0.60, 21))]
    w.part = "very round old lady"; shell(w, lambda d: JADE, 37, 484.0, 46)


def way(t):
    """The road, from the porch at 0 down to the sea at 1."""
    a = 0.50 + (math.tau - 1.0) * t; r = 860 + 40 * math.sin(3 * math.tau * t); y = 330 - 900 * t ** 1.15
    return out(a) * r + UP * y


def chair(w, c, f, T, U, i):
    """A small rocking chair with an old lady in it."""
    f = W.unit(f * np.array([1.0, 0, 1.0])); s = np.cross(UP, f); tip = 0.16 * (-1) ** i; u = W.unit(UP + f * tip); g = W.unit(np.cross(s, u)); w.part = "rocking chair"; [w.plate(c + s * 32 * v + u * (92 - 80 * math.cos(b)) + g * 80 * math.sin(b), u * math.cos(b) - g * math.sin(b), g * math.cos(b) + u * math.sin(b), (10, 10, 24), T) for v in (-1, 1) for b in np.linspace(-0.75, 0.75, 6)]; w.plate(c + u * 52, u, g, (66, 11, 60), T); [w.plate(c + s * 24 * k - g * 34 + u * (96 + 44 * j), g, u, (15, 10, 41), T) for k in (-1, 0, 1) for j in range(2)]; person(w, c + u * 60, -g, 118, U, W.BLUE, "the old ladies", False); w.part = "small knitting"; [w.plate(c + u * (112 - 14 * k) + g * (46 + 3 * k), g, s, (12, 7, 40), GOLD if k % 2 else RUBY) for k in range(4)]


def road(w):
    n = 78; T3 = (RUBY, JADE, GOLD)
    for i in range(n):
        t = (i + 0.5) / n; c, e = way(t), way(t + 0.005); f = W.unit(e - way(t - 0.005)); s = W.unit(np.cross(UP, f)); L = 5.75 * 860 / n; w.part = "stone of the road"; [w.plate(c + s * 44 * k, np.cross(f, s), f, (42, 14, L - 5), W.BLUE if (i + k) % 2 else GOLD) for k in range(-2, 3)]; w.part = "wall of the road"; inn = s if s @ c < 0 else -s; w.plate(c + inn * 122 + UP * 16, inn, f, (44, 14, L - 4), JADE if i % 2 else W.BLUE)
    w.part = "line of the wool"; w.rod([way(t) + W.unit(np.cross(UP, way(t + 0.005) - way(t - 0.005))) * 26 * math.sin(90 * t) + UP * 18 for t in np.linspace(0.07, 0.66, 150)], 11, 11, 27, RUBY)
    for i in range(8): t = 0.30 + 0.046 * i; f = way(t + 0.01) - way(t - 0.01); s = W.unit(np.cross(UP, f)); chair(w, way(t) + s * 52 * (-1) ** i + UP * 10, f, (GOLD, JADE)[i % 2], (JADE, RUBY)[i % 2], i)
    for i in range(17):
        t = 0.085 + 0.052 * i; p = way(t); a = math.atan2(p[0], p[2]); o = out(a); q = np.cross(UP, o); c = o * 1000 + UP * (p[1] - 6); T, U = T3[i % 3], T3[(i + 1) % 3]
        if i in (5, 10): continue
        w.part = "house on the road"; h = 2 + i % 2; [w.plate(c + q * 34 * v + UP * (30 + 58 * k), o, UP, (65, 46, 55), T) for v in (-1, 1) for k in range(h)]; w.part = "door of the house"; w.plate(c - o * 28 + UP * 36, o, UP, (30, 8, 66), U); w.part = "window of the house"; [w.plate(c - o * 28 + q * 34 * v + UP * (90 + 58 * k), o, UP, (24, 8, 24), GOLD if T != GOLD else JADE) for v in (-1, 1) for k in range(h - 1)]; w.part = "roof of the house"; [w.plate(c + q * 36 * v + UP * (58 * h + 28), W.unit(UP + q * 0.75 * v), o, (86, 13, 66), U) for v in (-1, 1)]
    p = way(0.645); o = out(math.atan2(p[0], p[2])); q = np.cross(UP, o); c = o * 1000 + UP * (p[1] - 6); w.part = "bakery"; [w.plate(c + q * 50 * v + UP * (34 + 62 * k), o, UP, (47, 50, 59), RUBY if (v + k) % 2 else W.BLUE) for v in (-1, 0, 1) for k in range(3) if v or k]; w.part = "very large loaf"; [w.ring(c - o * 36 + q * 24 * k + UP * 236, q, 46 - 3 * k * k, 22, 30, 10, GOLD) for k in range(-3, 4)]
    p = way(0.345); o = out(math.atan2(p[0], p[2])); q = np.cross(UP, o); c = o * 1000 + UP * (p[1] - 6); w.part = "chapel"; [w.plate(c + q * 36 * v + UP * (34 + 62 * k), o, UP, (69, 56, 59), W.BLUE if k % 2 else JADE) for v in (-1, 1) for k in range(3)]; [w.ring(c + UP * (216 + 34 * k), UP, 36 - 8 * k, 33, 16, 8, RUBY if k % 2 else GOLD) for k in range(4)]
    p, f = way(0.76), W.unit(way(0.75) - way(0.77)); w.part = "bus"; s = W.unit(np.cross(UP, f)); [w.plate(p + f * 42 * k + UP * (44 + 48 * j) + s * 34 * e, s, f, (45, 12, 39), W.BLUE if j == 1 and k % 2 else RUBY) for k in range(-2, 3) for j in range(3) for e in (-1, 1)]; [w.plate(p + f * 42 * k + UP * 172, UP, f, (78, 12, 39), GOLD) for k in range(-2, 3)]; person(w, way(0.70) + UP * 10, W.unit(way(0.72) - way(0.70)), 140, JADE, W.BLUE, "the policeman", True)


def porch(w):
    c = way(0.02); o = out(math.atan2(c[0], c[2])); q = np.cross(UP, o); w.part = "board of the porch"; [w.plate(c + q * 40 * k + o * 30 + UP * 14, UP, o, (37, 13, 250), W.BLUE if k % 2 else JADE) for k in range(-3, 3)]; w.part = "post of the porch"; [w.ring(c + q * (100 * v - 20) + o * (30 + 100 * e) + UP * (44 + 48 * k), UP, 13, 45, 12, 7, JADE) for v in (-1, 1) for e in (-1, 1) for k in range(4)]; w.part = "roof of the porch"; [w.plate(c - q * 20 + o * (30 + 62 * v) + UP * 256, W.unit(UP + o * 0.45 * v), q, (134, 14, 118), RUBY) for v in (-1, 1)]
    w.part = "basket of the wool"; b = way(0.07) + UP * 8; [w.ring(b + UP * (14 + 20 * k), UP, 34 + 4 * k, 19, 11, 12, GOLD if k % 2 else JADE) for k in range(3)]; [w.ring(b + UP * 78 + out(a) * 16, W.unit(out(a) + UP), 15, 22, 13, 7, T) for a, T in ((0.4, RUBY), (2.5, JADE), (4.6, GOLD))]


def sea(w):
    w.part = "wave of the sea"
    for j in range(11):
        z = 600 - 106.0 * j
        for i in range(-15, 16):
            x = 62.0 * i + 31 * (j % 2); y = -775 + 20 * math.sin(0.9 * i + 1.7 * j); c = np.array([x, y, z])
            if c @ c < 1090 ** 2: w.plate(c, UP - X * 0.30 * math.cos(0.9 * i + 1.7 * j), X + UP * 0.30 * math.cos(0.9 * i + 1.7 * j), (62, 12, 59), JADE if j % 3 else W.BLUE)
    c = np.array([-150.0, -735.0, 560.0]); w.part = "small boat"; [w.plate(c + np.array([30.0 * k, 24, e * (44 - 5.0 * k * k)]), W.unit(np.array([0, -0.4, float(e)])), X, (44, 12, 29), RUBY if k % 2 else GOLD) for k in range(-2, 3) for e in (-1, 1)]; [w.ring(c + UP * (60 + 40 * k), UP, 9, 38, 8, 6, GOLD) for k in range(5)]; w.part = "sail"; [w.plate(c + np.array([20.0 + 15 * k, 105 + 36.0 * (3 - k), 0]) + X * 12 * j, Z, UP, (13, 9, 34), W.BLUE) for k in range(4) for j in range(1, 4 - k)]
    w.part = "cat"; g = way(0.24) + UP * 10; f = W.unit(way(0.25) - way(0.23)); [w.ring(g + f * (18 * k - 18) + UP * 34, f, 16, 17, 13, 8, GOLD) for k in range(3)]; w.ring(g + f * 40 + UP * 54, f, 14, 20, 12, 8, GOLD); w.rod([g - f * (30 + 8 * k) + UP * (36 + 14 * k) for k in range(5)], 7, 7, 15, GOLD)


def cave(w):
    for m in range(18):
        v = 0.12 + 0.135 * m; r = 1150 * math.sin(v); n = max(5, int(math.tau * r / 146)); w.part = "wall of the cave"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v)
            if (d[2] > 0.62 and m > 3) or d[1] < -0.72: continue
            h = 12 + 13 * ((5 * i + 3 * m) % 4); w.plate(d * (1158 - h / 2), d, np.cross(UP, d), (142, h, math.tau * r / n - 8), PATCH if (i + 2 * m) % 12 == 0 else ROCK)


def build(w):
    mrs_nunn(w)
    road(w)
    porch(w)
    sea(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "needle of Mrs Nunn", "knitting of Mrs Nunn", "shawl of Mrs Nunn", "glasses of Mrs Nunn", "smile of Mrs Nunn", "head of Mrs Nunn", "bun of Mrs Nunn", "back of the chair", "arm of the chair", "rocker of the chair", "very round old lady", "hat of the old ladies", "head of the old ladies", "arm of the old ladies", "coat of the old ladies", "leg of the old ladies", "hat of the policeman", "head of the policeman", "arm of the policeman", "coat of the policeman", "leg of the policeman", "small knitting", "rocking chair", "cat", "line of the wool", "basket of the wool", "post of the porch", "roof of the porch", "board of the porch", "very large loaf", "bakery", "chapel", "bus", "door of the house", "window of the house", "roof of the house", "house on the road", "wall of the road", "stone of the road", "sail", "small boat", "wave of the sea", "wall of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Reels", "membrane": "Knitting", "cytoplasm": ("Button", "streams"), "sky": "Shallows"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Goose", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
