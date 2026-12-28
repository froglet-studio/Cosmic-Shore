"""A very haunted cave, on the Sunday that they count everybody."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "ghostcount"
SEED = 6348
NAME = "He Has Got a Hundred and Forty and a Half"
DESCRIPTION = "The core is how many there are, so far. It is the census. It is only every ten years, you have to put down whoever slept there on the Sunday. And nobody sleeps there, but Hector said that rules were rules, and he went round with his lamp and his clip board and a big bag of labels. You would not think it was hard. But they will not keep still. They go through the wall and they come out behind you and you have them twice. And they go through one another. There was one who was only the top. So he did it with string, he gave everybody a number, and it took him all night, and they were very good, they said that it was nice to be asked. And it came to a hundred and forty and a half. He did it again. It is always the half. They have all been round looking for the other half of it. And in the end there was an old lady, she is number seven, she is called Perpetua, and she said, dear, how long have you been doing this. And he said, since last night. He said, since the Sunday. And she asked him very gently which one. There was a label with nothing on it left in the bag. He has written it out himself. He has got ever such neat writing. She tied it on for him. And it has come out right."
ORIGIN = {
    "maker": "the number of ghosts in a cave",
    "today": "a haunted cave on the night of the census",
    "needs": "a very large round picture of the number one hundred and forty and a half, ghosts with labels all the way round a cave and some of them half in the wall, a man from behind in a bowler hat who has not got any feet, an old lady ghost in a bonnet, a bag of labels",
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


def tally(w):
    w.part = "number on the form"
    def line(pts, z=34, T=GOLD):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            L = math.hypot(x1 - x0, y1 - y0); m = max(1, round(L / 0.11)); h = math.atan2(y1 - y0, -(x1 - x0))
            for q in range(m): t = (q + 0.5) / m; on(w, -(x0 + (x1 - x0) * t), y0 + (y1 - y0) * t, h, (z, 30, 502 * L / m - 1.5), T, 508)
    line([(-0.47, -0.23), (-0.47, 0.23)]); line([(-0.51, 0.19), (-0.56, 0.13)], 26); line([(-0.19, 0.23), (-0.19, -0.23)]); line([(-0.235, 0.22), (-0.36, -0.03)], 30); line([(-0.37, -0.075), (-0.23, -0.075)], 30); line([(-0.155, -0.075), (-0.12, -0.075)], 30)
    E = [(0.115 + 0.105 * math.cos(b), 0.225 * math.sin(b)) for b in np.linspace(0, math.tau, 17)]; line(E, 32)
    w.part = "half on the form"; line([(0.44, 0.06), (0.44, 0.26)], 24, JADE); line([(0.335, 0.0), (0.545, 0.0)], 18, JADE); line([(0.37, -0.10), (0.42, -0.062), (0.485, -0.075), (0.505, -0.13), (0.46, -0.19), (0.385, -0.25)], 22, JADE); line([(0.415, -0.265), (0.53, -0.265)], 20, JADE)
    w.part = "line on the form"; [on(w, 0.06 * i, y, 0.0, (9, 20, 28), W.BLUE, 498) for y in (0.42, 0.52, -0.42, -0.52) for i in range(-6, 7) if math.hypot(0.06 * i, y) < 0.62]
    w.part = "page of the form"; shell(w, lambda d: RUBY, 27, 474.0, 56)


def ghost(w, d, k, R=1030.0):
    o = d; g0 = W.unit(np.cross(UP, d)); u0 = W.unit(np.cross(d, g0)); b = 0.22 * math.sin(k * 2.1); g = g0 * math.cos(b) + u0 * math.sin(b); u = u0 * math.cos(b) - g0 * math.sin(b); c = d * R; t, t2 = ((GOLD, RUBY), (JADE, GOLD), (RUBY, GOLD), (GOLD, JADE), (JADE, RUBY), (RUBY, JADE))[(k + k // 6) % 6]; half = k % 9 == 4
    if not half:
        w.part = "sheet of a ghost"; w.plate(c + u * 56, o, g, (17, 20, 32), t); w.plate(c + u * 36, o, g, (21, 24, 52), t); [w.plate(c + u * (12 - 22 * j), o, g, (21, 24, 58 + 6 * j), t) for j in range(2)]; [w.plate(c + g * 26 * (i - 1) - u * (34 + 5 * (i % 2)), o, u, (18, 20, 26), t) for i in range(3)]; w.part = "arm of a ghost"; [w.plate(c + g * 44 * v + u * (18 + 5 * v * (1 if k % 2 else -1)), o, W.unit(g + u * 0.5 * v * (1 if k % 2 else -1)), (15, 18, 27), t) for v in (-1, 1)]
        w.part = "eye of a ghost"; [w.plate(c + g * 12 * v + u * 36 - o * 15, o, u, (11, 7, 15), t2) for v in (-1, 1)]; w.part = "label on a ghost"; w.plate(c - u * 1 - o * 16, o, g, (23, 7, 34), W.BLUE); [w.plate(c - u * 1 + g * 7 * (i - 0.5 * (k % 3 - 1) - 0.5) - o * 21, o, u, (4, 4, 14), t2) for i in range(1 + k % 3)]
    else:
        w.part = "half of a ghost"; w.plate(c + g * 8 + u * 56, o, g, (17, 20, 16), t); w.plate(c + g * 13 + u * 36, o, g, (21, 24, 26), t); [w.plate(c + g * (14.5 + 1.5 * j) + u * (12 - 22 * j), o, g, (21, 24, 29 + 3 * j), t) for j in range(2)]; w.plate(c + g * 26 - u * 34, o, u, (18, 20, 26), t); w.plate(c + g * 7 - u * 37, o, u, (14, 20, 24), t); w.plate(c + g * 44 + u * 20, o, W.unit(g + u * 0.5), (15, 18, 27), t); w.part = "eye of a ghost"; w.plate(c + g * 12 + u * 36 - o * 15, o, u, (11, 7, 15), t2)


def cave(w):
    k = 0
    for q in range(8):
        th = -0.35 + 0.174 * q; n = int(math.tau * 1030 * math.cos(th) / 150)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n; k += 1; tt = th + 0.018 * math.sin(k * 1.9); d = np.array([math.sin(a) * math.cos(tt), math.sin(tt), math.cos(a) * math.cos(tt)])
            if d[2] < 0.50: ghost(w, d, i * 5 + q * 3 + k // 11)
    M, R = 27, 1074.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 6 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "rock of the haunted cave"; w.plate(d * r, W.unit(d + UP * 0.06 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), JADE if d[1] > 0.93 else W.BLUE)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "end of Hector"; [w.plate(c + (s * math.cos(b) + f * math.sin(b)) * 66 + UP * (44 - 15 * (i % 2)), W.unit(s * math.cos(b) + f * math.sin(b)), UP, (21, 13, 48), GOLD) for i, b in enumerate(np.arange(16) * math.tau / 16)]; w.part = "coat of Hector"; [w.ring(c + UP * (86 + 32 * j), UP, (60, 57, 56, 50)[j], 31, 29, (13, 12, 12, 11)[j], RUBY) for j in range(4)]; w.part = "button on the coat"; [w.plate(c - f * 82 + s * 13 * v + UP * 104, f, UP, (11, 8, 11), GOLD) for v in (-1, 1)]
    h = c + UP * 214; w.part = "head of Hector"; [w.ring(h + UP * 25 * j, UP, 32, 24, 24, 9, GOLD) for j in range(2)]; w.part = "bowler hat of Hector"; w.ring(h + UP * 45, UP, 50, 12, 32, 12, JADE); [w.ring(h + UP * (63 + 23 * j), UP, (32, 23)[j], 22, 26, (8, 7)[j], JADE) for j in range(2)]; w.part = "label of Hector"; w.plate(c - f * 88 + s * 18 + UP * 164, f, W.unit(UP + s * 0.7), (5, 6, 15), W.BLUE); w.plate(c - f * 92 + UP * 138, f, s, (34, 8, 54), W.BLUE); [w.plate(c - f * 99 + s * (12 * (i - 1)) + UP * 138, f, UP, (6, 6, 21), RUBY) for i in range(3)]
    w.part = "arm of Hector"; w.rod([c + s * 58 + UP * 184, c + s * 96 + UP * 150, c + s * 78 + UP * 164 + f * 56], 19, 19, 32, RUBY); w.rod([c - s * 58 + UP * 184, c - s * 104 + UP * 190, c - s * 116 + UP * 240 + f * 10], 19, 19, 32, RUBY); w.part = "clip board of Hector"; w.plate(c + s * 66 + UP * 196 + f * 82, W.unit(f - UP * 0.5), s, (74, 9, 56), GOLD); w.part = "lamp of Hector"; e = c - s * 118 + UP * 278 + f * 12; [w.ring(e + UP * 21 * (j - 1), UP, (17, 21, 13)[j], 19, 16, (7, 8, 6)[j], JADE if j != 1 else GOLD) for j in range(3)]
    p = np.array([395.0, GROUND + 24, 640.0]); w.part = "hem of Perpetua"; [w.plate(p + (X * math.cos(b) + Z * math.sin(b)) * 104 + UP * (30 - 12 * (i % 2)), W.unit(X * math.cos(b) + Z * math.sin(b)), UP, (26, 13, 40), JADE) for i, b in enumerate(np.arange(20) * math.tau / 20)]; w.part = "sheet of Perpetua"; [w.ring(p + UP * (70 + 34 * j), UP, (84, 76, 66, 56, 50)[j], 33, 30, (17, 15, 13, 11, 10)[j], JADE) for j in range(5)]; h = p + UP * 214; w.part = "face of Perpetua"; w.ring(h + UP * 25, UP, 48, 28, 30, 10, JADE); w.part = "eye of Perpetua"; [w.plate(h + Z * 70 + X * 21 * v + UP * 26, Z, UP, (15, 10, 21), RUBY) for v in (-1, 1)]; w.part = "smile of Perpetua"; [w.plate(h + Z * 68 + X * 13 * i + UP * (-1 + 4 * abs(i)), Z, W.unit(X + UP * 0.3 * i), (7, 9, 13), RUBY) for i in (-1, 0, 1)]
    w.part = "bonnet of Perpetua"; [w.plate(h - Z * 4 + (X * math.cos(b) + UP * math.sin(b)) * 78 + UP * 24, X * math.cos(b) + UP * math.sin(b), X * -math.sin(b) + UP * math.cos(b), (78, 15, 30), GOLD if i % 2 else RUBY) for i, b in enumerate(np.linspace(-0.35, math.pi + 0.35, 10))]; w.part = "arm of Perpetua"; w.rod([p - X * 66 + UP * 170, p - X * 112 + UP * 156 + Z * 20, p - X * 108 + UP * 186 + Z * 56], 22, 22, 33, JADE); w.rod([p + X * 66 + UP * 170, p + X * 106 + UP * 136 + Z * 30, p + X * 74 + UP * 128 + Z * 80], 22, 22, 33, JADE); w.part = "label of Perpetua"; w.plate(p + Z * 100 + UP * 128, Z, X, (40, 9, 58), W.BLUE); w.plate(p + Z * 107 + UP * 140 , Z, X, (7, 6, 26), RUBY); w.plate(p + Z * 107 + UP * 124 - X * 4, Z, W.unit(UP + X * 0.45), (7, 6, 25), RUBY)
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "bag of labels"; [w.ring(q + UP * (14 + 26 * j), UP, (38, 42, 34)[j], 25, 20, (11, 12, 10)[j], RUBY) for j in range(3)]; w.part = "label in the bag"; [w.plate(q + X * 15 * (i - 1.5) + Z * 8 * (-1) ** i + UP * (94 + 7 * (i % 2)), Z, W.unit(UP + X * 0.25 * (i - 1.5)), (13, 7, 36), W.BLUE if i % 2 else GOLD) for i in range(4)]
    w.part = "floor of the haunted cave"; ground(w, lambda m, q: JADE if (m * 3 + q) % 7 == 0 else RUBY if (m * 3 + q) % 7 == 3 else W.BLUE)


def build(w):
    tally(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "number on the form", "half on the form", "line on the form", "page of the form", "label of Hector", "clip board of Hector", "lamp of Hector", "bowler hat of Hector", "head of Hector", "arm of Hector", "button on the coat", "end of Hector", "coat of Hector", "label of Perpetua", "eye of Perpetua", "smile of Perpetua", "bonnet of Perpetua", "face of Perpetua", "arm of Perpetua", "hem of Perpetua", "sheet of Perpetua", "label in the bag", "bag of labels", "label on a ghost", "eye of a ghost", "arm of a ghost", "half of a ghost", "sheet of a ghost", "rock of the haunted cave", "floor of the haunted cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Swings", "membrane": "Tendrils", "cytoplasm": ("Envelope", "even"), "sky": "Gauze"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
