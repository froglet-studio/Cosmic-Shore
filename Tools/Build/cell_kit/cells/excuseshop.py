"""The shop on the corner by the school, where they lend out excuses by the day."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "excuseshop"
SEED = 5747
NAME = "The Dog One Has Been Out Too Many Times"
DESCRIPTION = "The core is the best one that they have. It is under glass, and nobody has ever had it out, because it happens to be true. The rest are on the rails. The dog has eaten so much homework that you can see right through him. The bus is always out on a Monday. There is a very good flat tyre, and there is an alarm clock that did not go off, and there is a grandmother, and they have asked people to go easy on her, as she has been poorly on forty separate occasions. A small boy has come in. It is four minutes to nine. The lady has got her glasses on, and she has looked at him, and she has looked at the clock. She has said that she might have something in the back about a swan. He will have to bring it back by Thursday, and he must not add anything."
ORIGIN = {
    "maker": "the best excuse",
    "today": "that is under glass, because it is true",
    "needs": "a great round plain thing with a ticket on it, under a glass dome with ribs and a knob, two rails that go right round the shop with excuses hanging on hooks, a dog that is mostly holes, a bus, a flat tyre, an alarm clock, an umbrella blown inside out, tickets on all of them, a small boy seen from behind with a satchel, a lady behind a counter, a big clock at four minutes to nine",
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
    f = W.unit(np.array([f[0], 0, f[2]])); s = np.cross(UP, f); w.part = "leg of a " + name; [w.rod([c + s * 17 * v * k + f * 14 * v * k, c + s * 17 * v * k + UP * 62 * k], 22 * k, 24 * k, 30 * k, t2, normal=f) for v in (-1, 1)]; w.part = name; [w.ring(c + UP * (76 + 24 * m) * k, UP, (34, 37, 36, 28)[m] * k, 22 * k, 18 * k, 9, t) for m in range(4)]; w.part = "head of a " + name; [w.ring(c + UP * (182 + 21 * m) * k, UP, (22, 25)[m] * k, 19 * k, 18 * k, 7, W.BLUE) for m in range(2)]; w.part = "hat of a " + name; [w.ring(c + UP * (224 + 17 * m) * k, UP, (34, 21)[m] * k, 15 * k, (24, 18)[m] * k, 8, hat) for m in range(2)]
    w.part = "arm of a " + name; [w.rod([c + UP * 146 * k + s * 38 * v * k, c + UP * (146 + arms[i] * 0.5) * k + s * 50 * v * k + f * 24 * k, c + UP * (146 + arms[i]) * k + s * 34 * v * k + f * 62 * k], 17 * k, 17 * k, 28 * k, t, normal=s) for i, v in enumerate((-1, 1))]


def best(w):
    w.part = "ticket of the best one"; g = W.unit(np.array([0.12, -0.16, 0.98])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); c = g * 556; [w.plate(c + s * 60 * x + u * 60 * y, g, u, (57, 15, 57), GOLD) for x in (-1, 0, 1) for y in (-1, 0, 1)]; w.part = "word on the ticket"; [w.rod([c + g * 16 + s * a + u * b, c + g * 16 + s * d + u * e], 17, 13, 40, RUBY, normal=g) for a, b, d, e in ((46, 8, 16, -38), (16, -38, -52, 48))]
    w.part = "string of the ticket"; w.rod([g * 548 + u * 96, W.unit(g + u * 0.55) * 526, W.unit(g + u * 1.2) * 524], 11, 11, 36, RUBY, normal=g); w.part = "best excuse"; shell(w, lambda d: JADE, 27, 480.0, 58)
    w.part = "rib of the glass dome"
    for i in range(12):
        a = 2 * math.pi * (i + 0.5) / 12; o = np.array([math.sin(a), 0, math.cos(a)]); w.rod([o * 590 + UP * (GROUND + 60), o * 590 + UP * 40, *[o * 590 * math.cos(b) + UP * (40 + 600 * math.sin(b)) for b in np.linspace(0.2, 1.42, 7)]], 17, 17, 60, W.BLUE, normal=o)
    w.part = "foot of the glass dome"; [w.ring(UP * (GROUND + 34), UP, r, 48, 34, int(r / 8), RUBY) for r in (560, 612)]; w.part = "knob of the glass dome"; [w.ring(UP * (658 + 30 * m), UP, r, 28, 26, int(r / 4), RUBY) for m, r in enumerate((40, 52, 34))]


def thing(w, c, g, kind, k, t):
    s = W.unit(np.cross(UP, g)); P = lambda x, y, z=0: c + (s * x + UP * y + g * z) * k
    if kind == 0:
        w.part = "worn out dog"; [w.plate(P(x * 18, y * 18 - 20), g, UP, (15.5 * k, 13, 15.5 * k), GOLD) for y, row in enumerate((".#.#..#.#..", ".#.#..#.#..", ".####.###..", ".##.#####..", "#.###.####.", "#......####", "#......#.##", ".......###.", ".......#.#.")) for x, ch in enumerate(row) if ch == "#" for x in (x - 5,)]
    elif kind == 1:
        w.part = "bus that was late"; [w.plate(P(x * 40, y * 38), g, UP, (36 * k, 22, 38 * k), RUBY if y != 1 else W.BLUE) for x in range(-2, 3) for y in (0, 1, 2)]; [w.ring(P(x, -32, 6), g, 13 * k, 14 * k, 17, 7, W.BLUE) for x in (-54, 54)]
    elif kind == 2: w.part = "flat tyre"; [w.ring(P(0, 34), g, r * k, 24 * k, 26, int(r / 4.6), t2) for r, t2 in ((30, W.BLUE), (62, JADE))]; w.rod([P(-58, -36), P(58, -36)], 22 * k, 26, 38 * k, JADE, normal=g)
    elif kind == 3: w.part = "alarm clock"; [w.ring(P(0, 30), g, r * k, 22 * k, 20, int(r / 4.2), t2) for r, t2 in ((18, W.BLUE), (42, W.BLUE), (66, GOLD))]; [w.rod([P(0, 30, 16), P(a, b, 16)], 9 * k, 10, 22 * k, RUBY, normal=g) for a, b in ((0, 72), (28, 24))]; [w.ring(P(44 * v, 100), W.unit(UP + s * 0.6 * v), 12 * k, 20 * k, 18 * k, 7, RUBY) for v in (-1, 1)]
    elif kind == 4: w.part = "blown out umbrella"; w.rod([P(0, -30), P(0, 90)], 11 * k, 11, 36 * k, W.BLUE, normal=g); w.rod([P(0, -30), P(16, -48), P(32, -34)], 11 * k, 11, 22 * k, W.BLUE, normal=g); [w.rod([P(0, 84), P(b * 0.6, 104), P(b, 146 - abs(b) * 0.2)], 27 * k, 12, 40 * k, (RUBY, JADE)[i % 2], normal=g) for i, b in enumerate((-96, -48, 0, 48, 96))]
    else: w.part = "swan"; [w.ring(P(x, 0), s, r * k, 26 * k, 20, max(6, int(r / 5)), W.BLUE) for x, r in ((-52, 20), (-26, 36), (0, 42), (26, 32))]; w.rod([P(40, 16), P(66, 46), P(50, 86), P(62, 118), P(88, 112)], 22 * k, 22 * k, 26 * k, W.BLUE, normal=g); w.rod([P(94, 108), P(118, 98)], 14 * k, 14, 24 * k, GOLD, normal=g)


def rails(w):
    cam = np.array([0, 0, 1060.0]); q = 0
    for j, (y, R, n) in enumerate(((-90.0, 850.0, 13), (290.0, 860.0, 13), (640.0, 730.0, 9))):
        w.part = "rail"; m = int(2 * math.pi * R / 70); [w.plate(np.array([math.sin(a) * R, y, math.cos(a) * R]), UP, np.array([math.cos(a), 0, -math.sin(a)]), (24, 24, 66), GOLD if j != 1 else RUBY) for a in 2 * math.pi * (np.arange(m) + 0.5) / m if abs((a + math.pi) % (2 * math.pi) - math.pi) > 0.6]
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n; d = (a + math.pi) % (2 * math.pi) - math.pi; q += 1
            if abs(d) < 0.66: continue
            o = np.array([math.sin(a), 0, math.cos(a)]); g = W.unit(-o + W.unit(cam - o * R) * 0.8); g = W.unit(np.array([g[0], 0, g[2]])); c = o * (R - 6) + UP * (y - 250); w.part = "hanger"; w.rod([o * R + UP * (y - 18), o * R + UP * (y - 52)], 12, 12, 22, W.BLUE, normal=o); thing(w, c, g, 0 if j == 0 and abs(d) < 1.0 else (q * 5 + j) % 6, 1.5, GOLD); w.part = "ticket"; w.plate(c + np.cross(UP, g) * 128 + UP * 128 + g * 24, g, UP, (44, 11, 28), W.BLUE if q % 2 else GOLD)


def shop(w):
    walker(w, np.array([-330.0, GROUND + 14, 745.0]), np.array([0.42, 0, -0.9]), 1.2, RUBY, W.BLUE, GOLD, (-20, -20), "small boy"); w.part = "satchel"; f = W.unit(np.array([0.42, 0, -0.9])); c = np.array([-330.0, -445.0, 745.0]) - f * 62; [w.plate(c + UP * y, f, UP, (72, 34, 40), GOLD) for y in (-22, 22)]
    f = W.unit(np.array([-0.45, 0, 0.89])); s = np.cross(UP, f); c = np.array([350.0, GROUND + 16, 650.0]); w.part = "counter"; [w.plate(c + s * x + UP * y + f * 60, f, UP, (66, 26, 66), JADE if (i + j) % 2 else GOLD) for i, x in enumerate((-140, -70, 0, 70, 140)) for j, y in enumerate((36, 106))]; [w.plate(c + s * x + UP * 150 + f * 40, UP, s, (92, 17, 66), RUBY) for x in (-140, -70, 0, 70, 140)]; walker(w, c - f * 60, f, 1.45, JADE, RUBY, GOLD, (20, 60), "lady"); w.part = "glasses"; h = c - f * 60 + UP * 1.45 * 196; [w.ring(h + f * 44 + s * 17 * v, f, 11, 12, 12, 7, GOLD) for v in (-1, 1)]
    w.part = "big clock"; c = np.array([-560.0, 150.0, 420.0]); g = W.unit(np.array([0, 0, 1060.0]) - c); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); [w.ring(c, g, r, 32, 22, int(r / 5.4), t) for r, t in ((22, W.BLUE), (56, W.BLUE), (92, RUBY))]; w.part = "hand of the big clock"; [w.rod([c + g * 19, c + g * 19 + (-s * math.sin(b) + u * math.cos(b)) * L], 13, 13, 30, GOLD, normal=g) for b, L in ((math.radians(-24), 74), (math.radians(268), 48))]
    for j, y in enumerate(range(-520, 640, 124)):
        R = math.sqrt(1125 ** 2 - (abs(y) + 62) ** 2); n = 46
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n; d = (a + math.pi) % (2 * math.pi) - math.pi; o = np.array([math.sin(a), 0, math.cos(a)])
            if abs(d) > 0.60: w.part = "striped wallpaper"; w.plate(o * R + UP * y, o, UP, (2 * math.pi * R / n - 5, 18, 118), (W.BLUE, RUBY, W.BLUE, GOLD)[i % 4])
    w.part = "floor of the shop"; ground(w, lambda m, q: W.BLUE if (m + q) % 2 else RUBY if m % 2 else JADE)


def build(w):
    best(w)
    shop(w)
    rails(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "word on the ticket", "ticket of the best one", "string of the ticket", "best excuse", "rib of the glass dome", "foot of the glass dome", "knob of the glass dome", "satchel", "head of a small boy", "hat of a small boy", "small boy", "leg of a small boy", "arm of a small boy", "glasses", "head of a lady", "hat of a lady", "lady", "leg of a lady", "arm of a lady", "counter", "hand of the big clock", "big clock", "worn out dog", "bus that was late", "flat tyre", "alarm clock", "blown out umbrella", "swan", "hanger", "ticket", "rail", "striped wallpaper", "floor of the shop")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Zoetrope", "membrane": "Departmentstore", "cytoplasm": ("Envelope", "streams"), "sky": "Justcameinformilk"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Goose", "element": "Space", "count": 4},
]
HIVES = []
