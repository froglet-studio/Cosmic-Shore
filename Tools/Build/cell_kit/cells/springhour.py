"""The vault where the hour is kept, from the end of March until they put the clocks back."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "springhour"
SEED = 5758
NAME = "Somebody Has Had Four Minutes Out of It"
DESCRIPTION = "The core is the hour. They take it out one Saturday night in the spring, at one in the morning, when nobody is using it. Everybody goes to bed and gets up and it is gone. It is not lost. It is in here. They have it on a stand in the middle, and all of the minutes are round the walls in tins, so that they do not get knocked. It has to go back in October in the same order. A lady wrote in to ask for hers early, as she had a train. There is a night watchman. He is very reliable. But it is a long summer, and he does like a boiled egg. In October they counted it, and they counted it again. Fifty six. He has said that he does not know anything about that. They have put it back as it is, and they have not told anybody, and that is why you were late."
ORIGIN = {
    "maker": "the hour",
    "today": "that they take out in the spring",
    "needs": "a great round clock face with one slice of it coloured in between the one and the two, tins of minutes on racks all the way round the walls with a tick on the lid of each, four of the tins open and empty, long clock hands that reach right across under the roof, people carrying a clock hand, a watchman seen from behind with an egg timer, an egg in a cup as big as he is",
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


def hour(w):
    g = Z; w.part = "middle of the clock"; [w.ring(Z * 556, Z, r, 30, 26, max(6, int(r / 4.4)), RUBY) for r in (14, 40)]; w.part = "hand of the clock"
    for h, L, t in ((1.0, 270, RUBY), (2.0, 270, RUBY)): b = math.pi / 2 - h * math.pi / 6; e = -X * math.cos(b) + UP * math.sin(b); pts = [W.unit(e * (56 + (L - 56) * q) + Z * math.sqrt(512 ** 2 - (56 + (L - 56) * q) ** 2)) * 556 for q in np.linspace(0.06, 1, 6)]; w.rod(pts, 34, 20, 44, t, normal=Z)
    w.part = "slice that is the hour"
    for i in range(3):
        for j in range(5): b = math.pi / 2 - (1.0 + (i + 1) / 4.0) * math.pi / 6; r = 130 + 46 * j; e = -X * math.cos(b) + UP * math.sin(b); d = W.unit(e * r + Z * math.sqrt(512 ** 2 - r * r)); q = r * math.pi / 24 - 7; w.plate(d * 526, d, W.unit(e - d * (d @ e)), (max(9, q), 20, 41), GOLD)
    w.part = "mark of an hour"
    for h in range(12): b = math.pi / 2 - h * math.pi / 6; e = -X * math.cos(b) + UP * math.sin(b); d = W.unit(e * 318 + Z * 401); w.plate(d * 526, d, W.unit(e - d * (d @ e)), (40 if h % 3 == 0 else 24, 24, 74 if h % 3 == 0 else 48), W.BLUE)
    w.part = "rim of the clock"; w.ring(Z * 200, Z, 520, 60, 40, 62, RUBY); w.part = "clock that is the hour"; shell(w, lambda d: JADE, 27, 480.0, 58); w.part = "stand of the hour"; [w.rod([np.array([v * 330.0, -430, 60]), np.array([v * 400.0, GROUND + 14, 120])], 50, 44, 46, W.BLUE, normal=Z) for v in (-1, 1)]


def tins(w):
    k = 0
    for j, (y, R, n) in enumerate(((-440.0, 965.0, 23), (-255.0, 1030.0, 25), (-70.0, 1060.0, 25), (115.0, 1050.0, 25), (300.0, 1000.0, 23), (485.0, 900.0, 21))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n; d = (a + math.pi) % (2 * math.pi) - math.pi
            if abs(d) < 0.62: continue
            k += 1; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); c = o * R + UP * y; q = 2 * math.pi * R / n; w.part = "rack of the vault"; w.plate(c - UP * 78 + o * 8, UP, s, (92, 15, q - 5), W.BLUE); gone = k % 27 == 9; w.part = "empty tin" if gone else "tin with a minute in it"; w.ring(c - o * 6, o, 58, 70, 15, 13, RUBY if gone else (RUBY, GOLD, JADE)[k % 3])
            if gone: continue
            w.part = "lid of a tin"; w.ring(c - o * 30, o, 27, 18, 32, 8, W.BLUE); w.part = "tick on a lid"; b = k * 0.55; e = s * math.cos(b) + UP * math.sin(b); w.rod([c - o * 48, c - o * 48 + e * 46], 13, 12, 23, GOLD if k % 3 != 1 else RUBY, normal=o)


def roof(w):
    for i in range(12):
        b = 2 * math.pi * (i + 0.5) / 12; o = np.array([math.sin(b), 0, math.cos(b)]); s = np.cross(UP, o); L = [o * r + UP * (780 - 0.00026 * r * r) for r in ((250, 330, 410, 490, 570, 650) if i % 2 else (250, 330, 410, 490))]; w.part = "clock hand under the roof"; w.rod(L, 46 if i % 2 == 0 else 30, 20, 76, GOLD if i % 2 else RUBY, normal=UP); w.part = "point of a hand"; e = W.unit(L[-1] - L[-2]); [w.plate(L[-1] + e * (22 + 26 * m), UP, e, (92 - 32 * m, 20, 24), GOLD if i % 2 else RUBY) for m in range(3)]
    w.part = "boss of the roof"; [w.ring(UP * 790, UP, r, 26, 40, int(r / 6), W.BLUE) for r in (60, 110, 160, 205)]


def watch(w):
    f = W.unit(np.array([0.42, 0, -0.9])); walker(w, np.array([-345.0, GROUND + 16, 725.0]), f, 1.5, W.BLUE, RUBY, JADE, (-20, 95), "watchman"); w.part = "egg timer"; c = np.array([-185.0, -300.0, 645.0]); [w.ring(c + UP * y, UP, r, 13, 12, int(r / 3) + 3, GOLD if abs(y) < 60 else RUBY) for y, r in ((-68, 40), (-50, 34), (-34, 26), (-17, 15), (0, 8), (17, 15), (34, 26), (50, 34), (68, 40))]
    c = np.array([375.0, GROUND + 20, 660.0]); w.part = "egg cup"; [w.ring(c + UP * y, UP, r, 25, 22, int(r / 4.4) + 1, RUBY) for y, r in ((0, 66), (27, 30), (54, 26), (81, 54), (108, 78))]; w.part = "egg"; [w.ring(c + UP * (134 + 27 * m), UP, r, 25, 24, int(r / 4.2) + 1, GOLD) for m, r in enumerate((66, 72, 70, 62, 46))]; w.part = "top of the egg that is off"; [w.ring(c + np.array([-150.0, 12.0 + 24 * m, 60.0]), UP, r, 22, 22, int(r / 4) + 1, GOLD) for m, r in enumerate((46, 38, 20))]; w.part = "spoon in the egg"; w.rod([c + UP * 240, c + UP * 300 + X * 40, c + UP * 380 + X * 90], 20, 17, 38, W.BLUE, normal=Z)
    for q, a in enumerate((1.0, -1.0, 2.2, -2.2)): o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); [walker(w, o * 745 + s * 105 * v + UP * (GROUND + 16), s, 0.95, (JADE, RUBY)[q % 2], W.BLUE, GOLD, (150, 150), "carrier") for v in (-1, 1)]; w.part = "hand that is carried"; c = o * 745 + UP * (GROUND + 268); w.rod([c - s * 170, c + s * 150], 34, 20, 52, GOLD, normal=UP); [w.plate(c + s * (164 + 24 * m), UP, s, (74 - 26 * m, 20, 22), GOLD) for m in range(3)]
    w.part = "floor of the vault"; ground(w, lambda m, q: W.BLUE if (m + q) % 2 else GOLD if m % 2 else RUBY)


def build(w):
    hour(w)
    watch(w)
    tins(w)
    roof(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "middle of the clock", "hand of the clock", "slice that is the hour", "mark of an hour", "rim of the clock", "clock that is the hour", "stand of the hour", "spoon in the egg", "egg", "egg cup", "top of the egg that is off", "egg timer", "head of a watchman", "hat of a watchman", "watchman", "leg of a watchman", "arm of a watchman", "hand that is carried", "head of a carrier", "hat of a carrier", "carrier", "leg of a carrier", "arm of a carrier", "tick on a lid", "lid of a tin", "empty tin", "tin with a minute in it", "rack of the vault", "point of a hand", "clock hand under the roof", "boss of the roof", "floor of the vault")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Clocks", "membrane": "Pendulums", "cytoplasm": ("Needles", "streams"), "sky": "Quarterpast"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
