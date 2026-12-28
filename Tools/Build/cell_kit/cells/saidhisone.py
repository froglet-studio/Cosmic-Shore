"""The first morning of a course, at the round table, with everybody saying who they are."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "saidhisone"
SEED = 5808
NAME = "She Has Just Said His One"
DESCRIPTION = "The core is the ball. You say your name when you have got it, and you say one interesting thing about yourself, and then you throw it to the next one. It is coming round this way. Hello, I am Denise, and I have got a canoe. He has not heard a word of it. He is trying to think of one. There are forty four people at the table, and there is a cloud over each of them with the thing in it. There is a fish, and there is a star, and one lady has got a twin. He can not think that he has ever done anything. Once he went to Belgium. He could say that. He has got it all ready now, and he feels quite well. The lady before him stands up and takes the ball, and she says hello, she is Pauline. She says that you will never guess, but once she went to Belgium."
ORIGIN = {
    "maker": "the ball",
    "today": "that goes round the table",
    "needs": "a great round ball in coloured slices, a table that goes all the way round with people who sit at it, clouds over their heads with a boat and a fish and a star and other things in them, name cards, a man seen from behind with an empty cloud over his head, a lady who stands with a small ball, a flip chart",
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


def ball(w):
    w.part = "cap of the ball"; g = W.unit(np.array([0.16, 0.30, 0.94])); u = W.unit(np.cross(g, X)); v = np.cross(g, u); [w.plate((g * math.cos(e) + (math.cos(b) * u + math.sin(b) * v) * math.sin(e)) * 508, g * math.cos(e) + (math.cos(b) * u + math.sin(b) * v) * math.sin(e), -math.sin(b) * u + math.cos(b) * v, (50, 34, 2 * math.pi * 508 * math.sin(e) / c - 5), W.BLUE) for e, c in ((0.06, 4), (0.165, 9)) for b in 2 * math.pi * np.arange(c) / c]
    def slice(d): b = math.atan2(d @ v, d @ u) % (2 * math.pi); return (RUBY, W.BLUE, GOLD, W.BLUE, JADE, W.BLUE)[int(b / (2 * math.pi) * 6) % 6]
    w.part = "ball"; shell(w, slice, 27, 480.0, 58)


def cloud(w, c, g, k, kind, t):
    g = W.unit(g); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); at = lambda x, y, z=0: c + (s * x + u * y + g * z) * k; w.part = "cloud"
    for i in range(14): b = 2 * math.pi * i / 14; rr = 1 + 0.10 * (-1) ** i; w.plate(at(math.sin(b) * 88 * rr, math.cos(b) * 58 * rr), g, s * math.cos(b) * 88 - u * math.sin(b) * 58, (24 * k, 20 * k, 30 * k), W.BLUE)
    [w.plate(at(0, -86 - 26 * j), g, u, ((19 - 5 * j) * k,) * 3, W.BLUE) for j in range(2)]; w.part = "thing in a cloud"; bar = lambda x0, y0, x1, y1, wd: w.plate(at((x0 + x1) / 2, (y0 + y1) / 2), g, s * (x1 - x0) + u * (y1 - y0), (wd * k, 16 * k, (math.hypot(x1 - x0, y1 - y0) - 2) * k), t)
    if kind == 0: bar(-26, -20, 26, -20, 18); bar(-44, -4, -27, -20, 15); bar(27, -20, 44, -4, 15); bar(0, -9, 0, 34, 10)
    if kind == 1: bar(-32, 0, 14, 0, 32); bar(16, 0, 32, 0, 18); bar(34, 3, 48, 20, 13); bar(34, -3, 48, -20, 13)
    if kind == 2: [bar(math.sin(b) * 9, math.cos(b) * 9, math.sin(b) * 38, math.cos(b) * 38, 13) for b in 2 * math.pi * np.arange(5) / 5]
    if kind == 3: bar(-20, -30, -20, -2, 20); bar(20, -30, 20, -2, 20); bar(-20, 6, -20, 26, 17); bar(20, 6, 20, 26, 17)
    if kind == 4: bar(-30, -26, 30, -26, 16); bar(-26, -16, -26, 6, 14); bar(26, -16, 26, 6, 14); bar(-34, 10, 0, 34, 14); bar(0, 34, 34, 10, 14)
    if kind == 5: bar(-4, -36, -4, 18, 15); bar(-22, 22, 16, 22, 15); bar(4, -30, 26, -30, 13)


def table(w):
    n = 40
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n; d = (a + math.pi) % (2 * math.pi) - math.pi
        if abs(d) < 0.62: continue
        o = np.array([math.sin(a), 0, math.cos(a)]); w.part = "round table"; [w.plate(o * R + UP * (GROUND + 128), UP, o, (2 * math.pi * R / n - 5, 22, 88), GOLD) for R in (590, 682)]; w.part = "side of the table"; w.plate(o * 735 + UP * (GROUND + 70), o, UP, (2 * math.pi * 735 / n - 5, 20, 84), RUBY)
    q = 0
    for R, m, y, k in ((830.0, 17, 0, 1.0),):
        for i in range(m):
            a = 0.72 + (2 * math.pi - 1.44) * i / (m - 1); o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); q += 1; t = (JADE, RUBY, W.BLUE, GOLD)[i % 4]; walker(w, o * R + UP * (GROUND + 16), -o, 1.3, t, (GOLD, W.BLUE, RUBY, JADE)[i % 4], (RUBY, None, GOLD, None, JADE)[i % 5], ((120, 30), (60, 60), (30, 140))[i % 3], "one on the course"); cloud(w, o * (R + 20 - 26 * (i % 2)) + UP * (-40 + 250 * (i % 2)), -o + UP * (0.05 - 0.2 * (i % 2)), 1.42, i % 6, (RUBY, GOLD, JADE)[i % 3]); w.part = "name card"; w.plate(o * 668 + UP * (GROUND + 162), W.unit(-o + UP * 0.6), s, (34, 14, 74), W.BLUE)
    w.part = "wall of the room"; n = 34
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n; d = (a + math.pi) % (2 * math.pi) - math.pi
        if abs(d) > 0.62: o = np.array([math.sin(a), 0, math.cos(a)]); [w.plate(o * 1025 + UP * (-400 + 172 * m), o, UP, (2 * math.pi * 1025 / n - 7, 22, 164), RUBY if m == 0 else JADE if (i // 3) % 2 else W.BLUE) for m in range(3)]; w.part = "window of the room"; [w.plate(o * 996 + UP * (-228 + 172 * m), o, UP, (118, 16, 122), W.BLUE if (i // 3) % 2 else GOLD) for m in range(2) if i % 3 == 1]; w.plate(o * 1015 + UP * 62, UP, np.cross(UP, o), (54, 20, 2 * math.pi * 1015 / n - 6), GOLD)


def front(w):
    c = np.array([-345.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); walker(w, c, f, 1.5, JADE, RUBY, None, (165, 20), "man with nothing to say"); cloud(w, c + np.array([75.0, 505, -150]), np.array([0.25, 0.0, 0.96]), 1.15, 9, GOLD); k = np.array([290.0, GROUND + 16, 680.0]); g = W.unit(np.array([-0.4, 0, 0.92])); walker(w, k, g, 1.2, RUBY, GOLD, W.BLUE, (150, 20), "lady with the ball"); w.part = "small ball"; b = k + np.array([62.0, 320, 24]); [w.ring(b + UP * y, UP, r, 19, 20, m, t) for y, r, m, t in ((-24, 18, 6, JADE), (0, 30, 9, W.BLUE), (24, 18, 6, GOLD))]
    e = np.array([470.0, GROUND + 20, 590.0]); s = np.cross(UP, g); w.part = "flip chart"; [w.plate(e + s * 44 * x + UP * (150 + 78 * m), g, UP, (84, 16, 74), W.BLUE) for x in (-1, 1) for m in range(2)]; w.part = "leg of the flip chart"; [w.rod([e + s * 60 * v - g * 22, e + s * 72 * v - g * 22 + UP * 108], 20, 20, 50, GOLD, normal=g) for v in (-1, 1)]; w.part = "words on the flip chart"; [w.plate(e + s * x + UP * y + g * 22, g, s, (15, 14, ln), RUBY) for y, x, ln in ((226, 0, 120), (194, -20, 80), (162, 6, 104), (130, -26, 64))]
    w.part = "floor of the room"; ground(w, lambda m, q: JADE if (m + q) % 2 else W.BLUE if m % 2 else GOLD)


def build(w):
    ball(w)
    front(w)
    table(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cap of the ball", "ball", "thing in a cloud", "cloud", "small ball", "words on the flip chart", "flip chart", "leg of the flip chart", "head of a man with nothing to say", "man with nothing to say", "leg of a man with nothing to say", "arm of a man with nothing to say", "head of a lady with the ball", "hat of a lady with the ball", "lady with the ball", "leg of a lady with the ball", "arm of a lady with the ball", "name card", "head of a one on the course", "hat of a one on the course", "one on the course", "leg of a one on the course", "arm of a one on the course", "round table", "side of the table", "window of the room", "wall of the room", "floor of the room")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Balloons", "membrane": "Thatoneplease", "cytoplasm": ("Note", "streams"), "sky": "Window"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Otter", "element": "Space", "count": 3},
]
HIVES = []
