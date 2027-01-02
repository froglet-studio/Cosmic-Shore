"""A lake in a cave, two miles long, on the last Saturday of the holidays."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, turned, line

KEY = "ohlookacastle"
SEED = 6253
NAME = "Oh, Look, a Castle"
DESCRIPTION = "The core is Clive. He was won at a fair. He was two inches long and he was in a bag, and he was five goes for a pound. And there was not room for a bowl, not with the twins. So Dominic took him up to the cave, on the bus, on his knee, and he let him go in the lake. He was eight. He said, I will come back. And you know what they say about a gold fish. They say that it will only get as big as what you put it in. Well, it is two miles. And Dominic has got a boy of his own now, and he told him about it in the car, and he said, he will not be there. They do not live that long. And they stood on the edge with a torch. It was all black. And it went gold. It went gold from one side to the other, and it came up, and it looked at him, and it was as big as a church. He said, hello, Clive. He did not know what to say. He had brought him a castle. It is a small one, it is plastic, it is what you have in a bowl. He had felt a bit silly about it. He put it in anyway, over by the wall. And Clive went off to have a look at it. He went all round it. He was ever so pleased. And he went down to the far end, that is two miles, and he turned round and he came back. And he stopped. You could see his face. He had never seen such a thing in his life. It was a castle."
ORIGIN = {
    "maker": "a gold fish as big as a church",
    "today": "a lake in a cave, where a boy once let a gold fish go",
    "needs": "a very large round gold fish with rows of scales and an eye and a gill, a wide tail like a fan at one side and a tall fin along his back, walls of stone with a net of light on them from the water, stones that hang down, bubbles, water weed, a man from behind with his trousers rolled up and a torch, a small boy, a small plastic castle with towers and a flag",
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


def clive(w):
    w.part = "scale of Clive"
    for j in range(7):
        for i in range(7):
            x, y = -0.05 - 0.20 * i - 0.10 * (j % 2), 0.72 - 0.225 * j
            if x * x + y * y > 0.70: continue
            [on(w, x - 0.10 * math.cos(h), y + 0.105 * math.sin(h), math.atan2(0.105 * math.cos(h), 0.10 * math.sin(h)), (13, 16, 42), RUBY, 497) for h in np.linspace(-1.1, 1.1, 4)]
    w.part = "gill of Clive"; [on(w, 0.17 - 0.13 * math.cos(h), 0.02 + 0.44 * math.sin(h), math.atan2(0.44 * math.cos(h), 0.13 * math.sin(h)), (28, 16, 52), W.BLUE, 497) for h in np.linspace(-1.2, 1.2, 9)]
    w.part = "look of Clive"; [on(w, 0.47 + r * math.cos(h), 0.28 + r * math.sin(h), h + math.pi / 2, (36, 16, max(36, 2 * math.pi * r * 500 / m * 0.95)), t, 498) for r, m, t in ((0.165, 10, W.BLUE), (0.085, 5, JADE), (0.0, 1, JADE)) for h in np.arange(m) * 2 * math.pi / m]
    w.part = "mouth of Clive"; [on(w, 0.76 + 0.06 * math.cos(h), -0.20 + 0.085 * math.sin(h), h + math.pi / 2, (22, 16, 34), RUBY, 499) for h in np.arange(7) * 2 * math.pi / 7]
    w.part = "side of Clive"; shell(w, lambda d: GOLD, 27, 474.0, 56)
    w.part = "tail of Clive"
    for q in range(-7, 8):
        e = q / 7.0; ph = 0.88 * e; m = int(9.6 - 3.4 * (1 - abs(e)))
        for j in range(m):
            sP = lambda z: np.array([-470.0 - (45 + 47 * z) * math.cos(ph), (45 + 47 * z) * math.sin(ph) * 1.15, 40 * math.sin(2.6 * e + 0.55 * z)]); a, b = sP(j), sP(j + 1); c = (a + b) / 2
            np.linalg.norm(c) < 1060 and np.linalg.norm(c) > 520 and w.plate(c, W.unit(Z + X * 0.3 * math.cos(2.6 * e + 0.55 * j)), W.unit(b - a), ((45 + 47 * (j + 0.5)) * 0.128, 15, np.linalg.norm(b - a) * 0.94), JADE if q % 7 == 0 else RUBY)
    w.part = "fin on Clive's back"
    for i in range(17):
        h = 0.98 + 1.30 * i / 16; o = np.array([math.cos(h), math.sin(h), 0]); L = 4.4 * math.sin(math.pi * min(1, (i + 1.5) / 13.0) * 0.62) + 0.6
        for j in range(int(L)): w.plate(o * (520 + 44 * j) - X * 16 * j + Z * 10 * math.sin(j + 0.7 * i), Z, W.unit(o - X * 0.36), (34, 13, 41), W.BLUE if i % 4 == 0 else RUBY)
    w.part = "side fin of Clive"; [w.plate(W.unit(np.array([0.16 - 0.05 * j, -0.30 - 0.055 * q * j * 0.5 - 0.05 * q, 0.92])) * (516 + 26 * j) - X * 24 * j, W.unit(Z + X * 0.7), W.unit(-X - UP * 0.28 * q + Z * 0.7), (26, 11, 36), RUBY) for q in range(-1, 4) for j in range(4)]


def lake(w):
    M, R = 27, 995.0; bump = lambda a, th: 28 * math.sin(4 * a + 2 * math.sin(3 * th)) + 20 * math.sin(8 * th + 3 * a)
    def net(a, th): x, y = 5.5 * a, 7.0 * th; return min(abs(math.sin(x + 0.9 * math.sin(1.3 * y))), abs(math.sin(y + 0.9 * math.sin(0.9 * x + 1))), abs(math.sin(0.7 * (x + y) + 0.6 * math.sin(x))) + 0.12)
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 90))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + bump(a, th)
            if d[2] > 0.61 or d[1] * r < GROUND + 24 or th > 1.42: continue
            t = np.cross(UP, o); up = np.cross(d, t); e = 0.02; gu = (bump(a + e, th) - bump(a - e, th)) / (2 * e) / (R * max(0.3, cr)); gv = (bump(a, th + e) - bump(a, th - e)) / (2 * e) / R; lit = net(a, th) < 0.155; w.part = "light from the water" if lit else "stone over the lake"; w.plate(d * (r - 8 * lit), W.unit(d - t * np.clip(gu, -0.5, 0.5) - up * np.clip(gv, -0.5, 0.5)), t, (math.pi * R / M * 0.92, 20, 2 * math.pi * R * cr / n * 0.92), JADE if lit else W.BLUE)
    w.part = "stone that hangs over the lake"
    for i, d in enumerate([d for d in W.fibonacci(200) if d[1] > 0.45 and d[2] < 0.48]):
        p = d * 940; m = 0
        while m < 3 + (i * 5) % 5 and np.linalg.norm(p - UP * (m * 36 + 34)) > 745: m += 1
        [w.ring(p - UP * 36 * j, UP, 7 + 25 * (1 - j / m), 34, 15, 4 + int(5 * (1 - j / m)), W.BLUE if j < m - 1 else RUBY) for j in range(m)]
    w.part = "water weed"
    for i in range(24):
        a = 1.05 + 4.18 * i / 23; r = (850, 740, 890)[i % 3]; b = np.array([math.sin(a) * r, GROUND + 34, math.cos(a) * r]); m = 4 + (i * 5) % 5; t = np.array([math.cos(a), 0, -math.sin(a)]); P = [b + UP * 46 * j + t * 24 * math.sin(0.9 * j + i) for j in range(m + 1)]; b[0] < -480 and abs(b[2]) < 160 or [w.plate((p + q) / 2, W.unit(np.array([math.sin(a), 0, math.cos(a)])), W.unit(q - p), (30 - 3 * j, 12, 46), JADE) for j, (p, q) in enumerate(zip(P, P[1:]))]
    w.part = "bubble"
    for i in range(24): a = 0.9 + 0.9 * ((i * 0.618) % 1); r = 640 + 190 * ((i * 0.27) % 1); c = np.array([math.sin(a) * r, -330 + 34.0 * i, math.cos(a) * r]); np.linalg.norm(c) < 1000 and np.linalg.norm(c - np.array([560, 0, 480])) > 170 and w.ring(c, W.unit(c), 12 + 8 * (i % 3), 13, 10, 7, W.BLUE)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "leg of Dominic"; [w.ring(c + s * 26 * v + UP * (18 + 34 * j), UP, (15, 20)[j], 32, (15, 22)[j], (6, 7)[j], GOLD if j == 0 else JADE) for v in (-1, 1) for j in range(2)]; w.part = "jumper of Dominic"; [w.ring(c + UP * (88 + 33 * j), UP, (50, 48, 50, 54, 46)[j], 32, 28, (12, 11, 12, 12, 11)[j], RUBY if j % 2 == 0 else W.BLUE) for j in range(5)]; w.part = "head of Dominic"; [w.ring(c + UP * (252 + 28 * j), UP, (31, 33)[j], 27, 27, 8, GOLD) for j in range(2)]; w.part = "hair of Dominic"; w.ring(c + UP * 306, UP, 32, 24, 27, 9, JADE)
    w.part = "arm of Dominic"; w.rod([c + s * 60 + UP * 212, c + s * 102 + UP * 222, c + s * 116 + UP * 256 + f * 40], 19, 19, 38, RUBY); w.rod([c - s * 60 + UP * 212, c - s * 100 + UP * 174, c - s * 98 + UP * 138], 19, 19, 38, RUBY); w.part = "torch of Dominic"; g = c + s * 118 + UP * 268 + f * 66; [w.ring(g + f * 26 * j, f, (13, 20)[j], 25, 16, (6, 7)[j], (JADE, GOLD)[j]) for j in range(2)]; w.part = "small boy"; b = c - s * 136 + f * 6; [w.ring(b + UP * (18 + 30 * j), UP, (22, 26, 24)[j], 29, 24, (7, 8, 7)[j], (JADE, W.BLUE, W.BLUE)[j]) for j in range(3)]; [w.ring(b + UP * (106 + 26 * j), UP, 22, 25, 24, 7, (GOLD, RUBY)[j]) for j in range(2)]
    p = np.array([385.0, GROUND + 24, 650.0]); q = p + X * 24; w.part = "plastic castle"
    for v in (-1, 1): [w.ring(q + X * 84 * v + UP * (24 + 42 * j), UP, 36, 41, 22, 9, RUBY) for j in range(4)]; w.part = "roof of a tower"; [w.ring(q + X * 84 * v + UP * (188 + 26 * j), UP, (40, 26, 11)[j], 25, 22, (10, 7, 4)[j], JADE) for j in range(3)]; w.part = "plastic castle"
    [w.plate(q + X * 38 * (i - 0.5) * 1.0 + UP * (92 + 40 * j) + Z * 14, Z, X, (37, 24, 36), RUBY if j else GOLD) for i in range(2) for j in range(2)]; [w.plate(q + X * 26 * (i - 1) + UP * 166 + Z * 14, Z, X, (22, 24, 16), RUBY) for i in range(3)]; w.part = "door of the castle"; [w.plate(q + X * 34 * v + UP * (36 + 0 * v) + Z * 14, Z, UP, (13, 22, 68), W.BLUE) for v in (-1, 1)]; w.part = "flag on the castle"; w.rod([q + X * 84 + UP * 256, q + X * 84 + UP * 314], 10, 10, 30, GOLD); w.plate(q + X * 58 + UP * 300, Z, X, (28, 10, 40), JADE)
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "shoes of Dominic"; [w.plate(q + X * 24 * v + Z * (-16 + 32 * j) + UP * (10 + 6 * (1 - j)), UP, Z, (32, 18 + 12 * (1 - j), 30), JADE) for v in (-1, 1) for j in (0, 1)]
    w.part = "water of the lake"; ground(w, lambda m, q: JADE if (m + 2 * q) % 9 == 0 else RUBY if (m * 3 + q) % 7 == 0 else W.BLUE)


def build(w):
    clive(w)
    front(w)
    lake(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "look of Clive", "mouth of Clive", "gill of Clive", "scale of Clive", "side of Clive", "tail of Clive", "fin on Clive's back", "side fin of Clive", "head of Dominic", "hair of Dominic", "jumper of Dominic", "arm of Dominic", "leg of Dominic", "torch of Dominic", "small boy", "flag on the castle", "door of the castle", "roof of a tower", "plastic castle", "shoes of Dominic", "bubble", "water weed", "stone that hangs over the lake", "light from the water", "stone over the lake", "water of the lake")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Koi", "membrane": "Ripples", "cytoplasm": ("Bubbles", "streams"), "sky": "Stillwater"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Otter", "element": "Mass", "count": 3},
    {"species": "Dragonfly", "element": "Time", "count": 4},
    {"species": "Pike", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
