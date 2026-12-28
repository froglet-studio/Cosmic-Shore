"""A picture house in a cave, in the middle of December, with a very long film on."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, picture, seen, line

KEY = "cavecinema"
SEED = 6076
NAME = "He Only Snores in the Quiet Parts"
DESCRIPTION = "The core is the reel. It is the third one out of five. It is a sad film, and there is hardly any talking in it, and it is lovely and warm in here, and it is dark. He came in about ten minutes after the beginning. He said excuse me, very nicely, all the way along the back row, and he sat down in the middle, and he had a look at the first bit. And then his head went. He is a bear. It is not that he doesn't like it. It is that it is December. He is not going to be awake until about Easter. He is quite good through the music. But whenever she looks out of the window, and it all goes quiet, and everybody has got a handkerchief, you can hear him in the car park. Nobody has liked to say anything. The girl with the ice creams has put a blanket on him. She has written it on a card for the ones who do the mornings. They have had to have the same film on ever since, because it is the only one that he doesn't wake up in. People have started to cry at the snoring."
ORIGIN = {
    "maker": "a big reel of film",
    "today": "in the cave where a bear has gone to sleep",
    "needs": "a very large round reel of film with holes in it, rows of seats all the way round the cave with people in them, some with handkerchiefs, a long strip of film that winds round over their heads, a very big bear seen from behind asleep in a seat with a blanket on him, a girl with a tray of ice creams, a box of popcorn on the floor, stones that hang",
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


def bands(w, teams, gap=170, start=130):
    for k in range(7):
        y0 = GROUND + start + gap * k; n = 36
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); y = y0 + 34 * math.sin(a * 2 + k * 0.6); R = math.sqrt(max(1, 1105 ** 2 - (abs(y) + 60) ** 2)) - 36
            if R < 560 or (o[2] > 0.66 and y < 540): continue
            w.part = "band of rock"; w.plate(o * R + UP * y, o, W.unit(np.cross(UP, o) + UP * 0.07 * math.cos(a * 2 + k * 0.6)), (92 - 14 * (i % 3), 36, 2 * math.pi * R / n * 0.90), teams[(k + i // 7) % len(teams)])


def reel(w):
    w.part = "middle of the reel"; [on(w, 0.095 * math.cos(h), 0.095 * math.sin(h), h, (46, 34, 48), W.BLUE, 520) for h in np.arange(6) * math.pi / 3]; on(w, 0, 0, 0, (42, 40, 42), RUBY, 522)
    w.part = "hole in the reel"
    for k in range(5):
        a = math.pi / 2 + 2 * math.pi * k / 5; x, y = 0.47 * math.cos(a), 0.47 * math.sin(a)
        for r, n in ((0.0, 1), (0.085, 6), (0.155, 11)): [on(w, x + r * math.cos(h), y + r * math.sin(h), h, (42, 26, 42) if r == 0 else (2 * math.pi * r * 508 / n * 0.93, 26, 34), RUBY, 510) for h in 2 * math.pi * np.arange(n) / n]
    w.part = "edge of the reel"; r = 0.92; n = 46
    for i, h in enumerate(2 * math.pi * np.arange(n) / n): d = np.array([math.cos(h) * r, math.sin(h) * r, 0.392]); w.plate(d * 526, d, np.array([-math.sin(h), math.cos(h), 0]), (50, 60, 2 * math.pi * r * 526 / n * 0.90), W.BLUE if i % 6 else RUBY)
    w.part = "side of the reel"; shell(w, lambda d: GOLD if abs(d[2]) > 0.25 else JADE, 27, 474.0, 56)


def house(w):
    for k, (y, R, n) in enumerate(((GROUND + 40, 740, 28), (GROUND + 150, 830, 30), (GROUND + 260, 900, 32), (GROUND + 370, 950, 34))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o)
            if o[2] > (0.62 if k < 3 else 0.55): continue
            c = o * R + UP * y; L = 2 * math.pi * R / n * 0.86; w.part = "step of the rows"; w.plate(c - UP * 20, UP, s, (96, 22, L * 1.02), W.BLUE); w.part = "seat"; w.plate(c + UP * 34 - o * 4, UP, s, (62, 22, L * 0.8), RUBY); w.plate(c + UP * 74 + o * 38, o, s, (98, 18, L * 0.8), RUBY); m = i * 5 + k * 3
            if m % 4 == 0: continue
            t = (JADE, W.BLUE, GOLD)[m % 3]; w.part = "person in the dark"; [w.ring(c + UP * (62 + 33 * j), UP, 19 - 3 * j, 32, 16, 8, t) for j in range(2)]; w.part = "head of a person"; w.ring(c + UP * 128, UP, 12, 28, 14, 7, GOLD if t != GOLD else W.BLUE)
            if m % 4 == 1: w.part = "handkerchief"; w.plate(c + UP * 114 - o * 34, o, s, (26, 9, 26), W.BLUE if t != GOLD else JADE)
    n = 170; turns = 1.9; w.part = "strip of film"
    for i in range(n):
        u = i / n; a = 0.85 + turns * 2 * math.pi * u; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); y = -20 + 560 * u + 30 * math.sin(a * 3); R = min(900, math.sqrt(1080 ** 2 - (abs(y) + 80) ** 2) - 40); q = 2 * math.pi * R * turns / n
        if o[2] > 0.66 and y < 520: continue
        w.part = "strip of film"; w.plate(o * R + UP * y, o, s, (112, 15, q * 0.97), JADE); w.part = "picture on the film"; i % 2 and w.plate(o * (R - 16) + UP * y, o, s, (62, 11, q * 1.2), GOLD if i % 4 == 1 else W.BLUE); w.part = "hole in the film"; [w.plate(o * (R - 16) + UP * (y + 45 * v), o, s, (13, 11, 14), RUBY) for v in (-1, 1)]


def front(w):
    c = np.array([-350.0, GROUND + 24, 700.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "back of the bear's seat"; [w.plate(c - f * 92 + UP * (34 + 50 * j) + s * 0, f, s, (48, 24, 190), RUBY) for j in range(3)]; w.part = "blanket on the bear"; [w.ring(c + UP * (150 + 32 * j), UP, 88 - 14 * j, 31, 19, 18 - 2 * j, (JADE, GOLD)[j % 2]) for j in range(2)]
    w.part = "bear"; [w.ring(c + UP * (30 + 48 * j), UP, 72 + 4 * j, 47, 26, 17, W.BLUE) for j in range(3)]; [w.ring(c + UP * (212 + 36 * j) + s * 6 * j, UP, 58 - 10 * j, 35, 30, 14, W.BLUE) for j in range(1)]; h = c + UP * 270 + s * 34; w.part = "head of the bear"; [w.ring(h + W.unit(UP + 0.4 * s) * (30 * j), W.unit(UP + 0.4 * s), (30, 42, 32)[j + 1], 29, 30, (9, 11, 9)[j + 1], W.BLUE) for j in (-1, 0, 1)]; w.part = "ear of the bear"; [w.ring(h + UP * 50 + s * (16 + 42 * v), f, 12, 20, 14, 7, W.BLUE) for v in (-1, 1)]
    k = np.array([385.0, GROUND + 24, 650.0]); w.part = "girl"; [w.ring(k + UP * (24 + 42 * j), UP, 42 - 7 * j, 41, 22, 11, JADE) for j in range(4)]; w.part = "head of the girl"; w.ring(k + UP * 196, UP, 19, 40, 19, 9, GOLD); w.part = "cap of the girl"; w.ring(k + UP * 228, UP, 14, 18, 20, 8, RUBY); w.part = "tray of ice creams"; w.plate(k + UP * 112 + Z * 78, UP, X, (70, 15, 170), RUBY); [w.rod([k + X * 78 * v + UP * 124 + Z * 60, k + X * 34 * v + UP * 170 + Z * 20], 10, 10, 40, GOLD) for v in (-1, 1)]; w.part = "ice cream"; [(w.plate(k + X * (-60 + 40 * i) + UP * 138 + Z * 82, UP, X, (22, 30, 22), GOLD), w.ring(k + X * (-60 + 40 * i) + UP * 164 + Z * 82, UP, 11, 18, 12, 6, (RUBY, W.BLUE)[i % 2])) for i in range(4)]
    b = np.array([75.0, GROUND + 24, 735.0]); w.part = "box of popcorn"; [w.plate(b + (X if j % 2 else Z) * 32 * (1 if j < 2 else -1) + UP * 48, X if j % 2 else Z, UP, (52, 13, 90), RUBY if j % 2 else W.BLUE) for j in range(4)]; w.part = "popcorn"; [w.plate(b + UP * (100 + 14 * (i % 3)) + 20 * (X * math.cos(i * 2.4) + Z * math.sin(i * 2.4)), W.unit(UP + X * math.sin(i)), Z, (14, 14, 14), GOLD) for i in range(9)]; [w.plate(b + X * (70 + 30 * i) + UP * 9 + Z * (18 * math.sin(i * 2)), UP, W.unit(X + 0.5 * Z), (14, 14, 14), GOLD) for i in range(4)]
    w.part = "floor of the cave"; ground(w, lambda m, q: JADE if (m * 2 + q) % 6 == 0 else W.BLUE)


def build(w):
    reel(w)
    front(w)
    house(w)
    hanging(w, low=0.86)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "middle of the reel", "hole in the reel", "edge of the reel", "side of the reel", "ear of the bear", "head of the bear", "blanket on the bear", "bear", "back of the bear's seat", "ice cream", "tray of ice creams", "cap of the girl", "head of the girl", "girl", "popcorn", "box of popcorn", "hole in the film", "picture on the film", "strip of film", "handkerchief", "head of a person", "person in the dark", "seat", "step of the rows", "stone that hangs", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Reels", "membrane": "Onetallgentleman", "cytoplasm": ("Star", "streams"), "sky": "Hehastakenhisshoesoff"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
