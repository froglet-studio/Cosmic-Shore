"""The bottom of a wardrobe, behind the winter coats, five days before a birthday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "bottomofthewardrobe"
SEED = 6126
NAME = "She Has Not Looked Inside It"
DESCRIPTION = "The core is the big one. It is round, and it has got a bow. They were put in here on Friday and told to be good. There are nine of them, with the socks. They have all been wrapped, and it is very dark, and it is a bit exciting, and they have been guessing about one another. The flat one is a book. Everybody knows that he is a book. And this afternoon it was quiet, and then the door went. It was only an inch. There was a light, and there was an eye. It was a brown one. And nobody moved. The eye went along them, one at a time, and it got to the big one, and it got ever so round. And then a hand came in. It was a small hand with a plaster on it. It came right up to the bow. The big one did not know where to look. It held on. It could feel a finger, just on the end of the ribbon. And nothing happened for a very long time. Then the finger did the bow up again, a bit neater. The hand went out, and the door shut, and there were feet on the stairs, going down two at a time. And it was dark. And the book said, in a small voice, she is lovely. And they have all been practising looking like a surprise."
ORIGIN = {
    "maker": "a big round present",
    "today": "at the bottom of a wardrobe where the presents are hidden",
    "needs": "a very large round present with stripes and a ribbon and a big bow on the top, long winter coats that hang down and close in all round with buttons and sleeves and scarves, a rail with hangers at the top, a door that is open an inch with a light in it and an eye, presents of all shapes in paper with small feet, a small present seen from behind on tip toe, shoes in a row, moth balls, a tennis racket in paper",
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


def big(w):
    w.part = "ribbon on the big present"; [on(w, 0.0, y, math.pi / 2, (96, 34, 52), GOLD, 516) for y in np.linspace(-0.80, 0.80, 15)]; [on(w, x, 0.0, 0.0, (96, 34, 52), GOLD, 516) for v in (-1, 1) for x in 0.165 * v + 0.112 * v * np.arange(6)]
    w.part = "star on the paper"; [[on(w, x + 0.048 * math.cos(g), y + 0.048 * math.sin(g), g, (22, 30, 40), W.BLUE, 512) for g in np.arange(5) * 2 * math.pi / 5 + math.pi / 2] for x, y in ((-0.34, 0.32), (0.34, 0.32), (-0.34, -0.34), (0.34, -0.34), (-0.58, 0.60), (0.58, 0.60), (-0.64, 0.16), (0.64, 0.16))]
    w.part = "bow on the big present"
    for v in (-1, 1):
        for i in range(14): h = 2 * math.pi * i / 14; r = 130 * (1 + 0.25 * math.cos(h)); p = UP * 640 + X * v * (165 + r * math.cos(h) * 1.0) + UP * (r * 0.72 * math.sin(h) + 40); d = W.unit(-X * v * math.sin(h) + UP * 0.72 * math.cos(h)); w.plate(p, W.unit(np.cross(d, Z)), d, (110, 26, 60), GOLD)
    w.ring(UP * 640, Z, 40, 110, 44, 12, RUBY); w.part = "side of the big present"; shell(w, lambda d: RUBY, 27, 474.0, 56)


def coats(w):
    n = 17
    for i in range(n):
        a = 0.86 + (2 * math.pi - 1.72) * i / (n - 1); o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); R = 850; t = (W.BLUE, JADE, W.BLUE, RUBY, W.BLUE, GOLD)[i % 6]; u = GOLD if t != GOLD else RUBY
        if abs(a - 4.75) < 0.20: continue
        long = -330 - 70 * (i % 3)
        w.part = "button of a coat"; [w.plate(o * (R - 58) + UP * (330 - 118 * j), o, UP, (28, 16, 28), u) for j in range(6) if 330 - 118 * j > long + 40]
        w.part = "coat"
        for j in range(9):
            y = 420 - 98 * j; wd = 150 + 9 * j
            if y < long: break
            [w.plate(o * (R - 34 * math.cos(x * 1.5) ) + s * x * wd * 0.50 + UP * y, W.unit(o + 0.55 * x * s * -1), UP, (wd * 0.49, 32, 94), t) for x in (-0.5, 0.5)]; [w.plate(o * (R + 6) + s * (wd * 0.5 + 34) * v + UP * y, W.unit(o - 0.9 * v * s), UP, (50, 30, 94), t) for v in (-1, 1)] if j < 1 else None
        w.part = "collar of a coat"; [w.plate(o * (R - 66) + s * 44 * v + UP * 512, W.unit(o - 0.5 * v * s), W.unit(UP + 0.5 * v * s), (62, 24, 66), u) for v in (-1, 1)]
        w.part = "hanger"; [w.rod([o * R + UP * 560, o * R + UP * 520 + s * 108 * v], 13, 13, 50, W.BLUE if t != W.BLUE else GOLD) for v in (-1, 1)]; w.rod([o * R + UP * 562, o * R + UP * 634], 10, 10, 34, W.BLUE)
        w.part = "scarf"; i % 3 == 0 and [w.plate(o * (R - 78) + s * 74 + UP * (400 - 50 * j), o, UP, (40, 14, 48), (RUBY, GOLD)[j % 2] if t not in (RUBY, GOLD) else (W.BLUE, JADE)[j % 2]) for j in range(8)]
    w.part = "rail"; [w.plate(np.array([math.sin(a) * 800, 655, math.cos(a) * 800]), UP, np.array([math.cos(a), 0, -math.sin(a)]), (30, 30, 104), GOLD) for a in np.arange(48) * math.pi / 24 if math.cos(a) < 0.62]
    w.part = "back of the wardrobe"
    for k in range(11):
        y = GROUND + 80 + 122 * k; R = min(985, math.sqrt(1080 ** 2 - (abs(y) + 60) ** 2) - 20); n = 34 if R > 900 else 26
        for i in range(n):
            a = 2 * math.pi * i / n; o = np.array([math.sin(a), 0, math.cos(a)]); (o[2] < 0.66 and i % 2 == 0 and abs((a % (2 * math.pi)) - 4.75) > 0.16 and R > 700) and w.plate(o * R + UP * y, o, UP, (2 * math.pi * R / n * 0.95, 24, 116), W.BLUE)


def door(w):
    o = np.array([math.sin(4.75), 0, math.cos(4.75)]); s = np.cross(UP, o); w.part = "eye at the door"; c = o * 862 + UP * 20
    [w.plate(c + (s * math.cos(h) * 82 + UP * math.sin(h) * 82), o, -s * math.sin(h) + UP * math.cos(h), (40, 26, 52), W.BLUE) for h in np.arange(12) * math.pi / 6]; [w.plate(c + (s * math.cos(h) + UP * math.sin(h)) * 40, o, s * math.cos(h) + UP * math.sin(h), (36, 26, 36), RUBY) for h in np.arange(6) * math.pi / 3]; w.plate(c, o, s, (30, 30, 30), GOLD)
    w.part = "light at the door"; [w.plate(o * 890 + UP * (GROUND + 80 + 78 * j), o, UP, (76, 20, 74), GOLD) for j in range(14)]; w.part = "small hand"; w.rod([o * 850 + UP * -200, o * 740 + UP * -190], 34, 30, 50, JADE); [w.plate(o * 706 + s * 15 * v + UP * -188, UP, o, (11, 14, 36), JADE) for v in (-1, 0, 1)]


def gift(w, c, d, k, kind, t, u):
    s = np.cross(UP, d); L, H, D = ((70, 70, 70), (104, 96, 22), (50, 120, 50), (120, 44, 80))[kind]; L, H, D = L * k, H * k, D * k; y = c + UP * (22 * k + H / 2); w.part = "ribbon on a present"; w.plate(y, d, UP, (16 * k, D + 8, H + 8), u); w.part = "present"; [w.plate(y + s * (L / 4 + 4 * k) * v, d, UP, (L / 2 - 8 * k, D, H), t) for v in (-1, 1)]; w.part = "bow on a present"; [w.plate(y + UP * (H / 2 + 14 * k) + s * 17 * v * k, W.unit(UP - 0.8 * v * s), s, (22 * k, 9 * k, 30 * k), u) for v in (-1, 1)]; w.part = "foot of a present"; [w.plate(c + s * L * 0.26 * v + UP * 9 * k + d * 6 * k, UP, d, (15 * k, 17 * k, 28 * k), u) for v in (-1, 1)]


def rest(w):
    for i in range(15): a = 1.0 + (2 * math.pi - 2.0) * i / 14; o = np.array([math.sin(a), 0, math.cos(a)]); gift(w, o * (606 + 66 * (i % 2)) + UP * (GROUND + 22), W.unit(-o if i % 3 else o + np.cross(UP, o)), 1.15 + 0.25 * (i % 3 == 0), i % 4, (JADE, W.BLUE, GOLD, RUBY, W.BLUE)[i % 5], (GOLD, RUBY, JADE, W.BLUE, GOLD)[i % 5])
    w.part = "shoe in a row"
    for i in range(12): a = 1.05 + (2 * math.pi - 2.1) * i / 11; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); g = o * 790 + UP * (GROUND + 34); [(w.plate(g + s * 26 * v, UP, o, (38, 24, 98), (JADE, RUBY, W.BLUE)[i % 3]), w.plate(g + s * 26 * v + UP * 32 + o * 24, UP, o, (36, 38, 46), (JADE, RUBY, W.BLUE)[i % 3])) for v in (-1, 1)]


def front(w):
    c = np.array([-345.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "ribbon on the small present"; w.plate(c + UP * 146, f, UP, (38, 160, 214), GOLD); w.plate(c + UP * 146, f, s, (38, 162, 180), GOLD); w.part = "small present"; [w.plate(c + UP * (146 + 62 * v) + s * 56 * u, f, UP, (68, 150, 82), JADE) for u in (-1, 1) for v in (-1, 1)]; w.part = "bow on the small present"; [w.ring(c + UP * 280 + s * 42 * v, W.unit(f + 0.3 * s * v), 26, 30, 15, 10, GOLD) for v in (-1, 1)]; [w.plate(c + UP * 250 + s * 66 * v - f * 60, W.unit(UP - f), W.unit(s * v - 0.6 * UP), (24, 10, 60), GOLD) for v in (-1, 1)]; w.part = "leg of the small present"; [(w.rod([c + s * 44 * v + UP * 34, c + s * 44 * v + UP * 4], 20, 20, 26, W.BLUE), w.plate(c + s * 44 * v + f * 14 - UP * 0, UP, f, (30, 14, 56), W.BLUE)) for v in (-1, 1)]; w.part = "arm of the small present"; [w.rod([c + s * 96 * v + UP * 150, c + s * 140 * v + UP * 180 + f * 20, c + s * 150 * v + UP * 240 + f * 40], 18, 18, 42, W.BLUE) for v in (-1, 1)]
    k = np.array([385.0, GROUND + 24, 650.0]); w.part = "racket in paper"; q = W.unit(Z + 0.25 * UP); u = W.unit(np.cross(q, X)); u = u if u[1] > 0 else -u; w.rod([k, k + u * 120], 34, 34, 56, GOLD); C = k + u * 232; [w.plate(C + (X * math.cos(h) * 88 + u * math.sin(h) * 108), q, -X * math.sin(h) * 88 + u * math.cos(h) * 108 if False else W.unit(-X * math.sin(h) * 88 + u * math.cos(h) * 108), (32, 34, 56), RUBY) for h in np.arange(11) * 2 * math.pi / 11]; [w.plate(C + X * 38 * x + u * 40 * y, q, X, (34, 14, 32), W.BLUE if (x + y) % 2 else JADE) for x in (-1, 0, 1) for y in (-1, 0, 1)]
    b = np.array([75.0, GROUND + 24, 735.0]); w.part = "moth ball"; [w.ring(b + np.array(p) + UP * 16, UP, 11, 30, 15, 8, W.BLUE) for p in ((0, 0, 0), (56, 0, 16), (-50, 0, 24))]
    w.part = "floor of the wardrobe"; ground(w, lambda m, q: GOLD if (m * 2 + q) % 6 == 0 else W.BLUE)


def build(w):
    big(w)
    front(w)
    door(w)
    rest(w)
    coats(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ribbon on the big present", "star on the paper", "bow on the big present", "side of the big present", "ribbon on the small present", "small present", "bow on the small present", "leg of the small present", "arm of the small present", "racket in paper", "moth ball", "eye at the door", "small hand", "light at the door", "ribbon on a present", "present", "bow on a present", "foot of a present", "shoe in a row", "scarf", "button of a coat", "collar of a coat", "coat", "hanger", "rail", "back of the wardrobe", "floor of the wardrobe")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Balloons", "membrane": "Stitches", "cytoplasm": ("Star", "clumps"), "sky": "Hush"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
