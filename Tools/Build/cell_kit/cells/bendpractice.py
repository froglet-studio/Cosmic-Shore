"""A cave where a young river practises, before it is let out."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "bendpractice"
SEED = 5735
NAME = "So Far It Can Do Left"
DESCRIPTION = "The core is the stone. It has to go round it. That is all that it has to do. It can do left. It can do left beautifully, and it has been right round the cave eleven times doing it. The trouble is the other one. There is a teacher in a small boat, who holds up a flag, and she is very patient, and she has been doing this since the Severn. The waterfall is for the big ones, and it is not supposed to have come in that way. They have given it until the spring. There is a town in the valley that has been told, and they have put up a bridge, and a man with a fishing rod. They have all gone and stood where it is going to be. It is only a stone. It has gone left again."
ORIGIN = {
    "maker": "the stone",
    "today": "that the river has to go round",
    "needs": "a great smooth round stone with moss on top and a line where the water came up to, a ribbon of river that comes down a waterfall at the back and winds round and round the walls in bends and then round the stone, small waves on it, striped poles with flags at the bends, stepping stones, a small bridge over nothing, a woman seen from behind in a boat with a flag, a man with a fishing rod and no water",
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


def stone(w):
    w.part = "moss"; r = np.random.default_rng(3)
    for i, p in enumerate(W.fibonacci(520)):
        if p[1] > 0.66 + 0.10 * math.sin(5 * math.atan2(p[0], p[2])): w.plate(p * 512, p, W.unit(np.cross(p, X)), (r.uniform(32, 48), 26, r.uniform(32, 48)), JADE)
    w.part = "water line"; [w.ring(UP * (y + 0), UP, math.sqrt(508 ** 2 - y * y), 42, 18, 64, W.BLUE) for y in (-150,)]
    w.part = "stone"; shell(w, lambda d: GOLD, 27, 480.0, 58)


def path(t):
    a = 2 * math.pi * 2.6 * t + math.pi; y = 520 - 1020 * t + 62 * math.sin(a * 5) * (1 - t); R = 860 - 60 * t + 70 * math.sin(a * 5 + 1.3) * (0.5 + 0.5 * t); return np.array([math.sin(a) * R, y, math.cos(a) * R]), a


def river(w):
    n = 330; r = np.random.default_rng(8)
    for i in range(n):
        t = i / (n - 1); c, a = path(t); f = W.unit(path(min(1, t + 0.001))[0] - path(max(0, t - 0.001))[0]); o = W.unit(np.array([c[0], 0, c[2]])); s = W.unit(np.cross(UP, f)); d = (a + math.pi) % (2 * math.pi) - math.pi; L = 15600 / n
        if abs(d) < 0.52 and c[1] > -330: continue
        w.part = "river"; [w.plate(c + s * 52 * v, np.cross(f, s), f, (48, 20, L - 5), JADE if (i // 2 + v) % 5 else W.BLUE) for v in (-1, 0, 1)]; w.part = "edge of the river"; [w.plate(c + s * 90 * v + UP * 14, s, f, (34, 16, L - 5), W.BLUE) for v in (-1, 1)]
        if i % 9 == 4: w.part = "wave"; q = c + UP * 26; [w.rod([q + s * (u - 24), q + s * u + UP * 16, q + s * (u + 24)], 13, 15, 26, W.BLUE, normal=f) for u in (-34, 34)]
        if i % 11 == 6: w.part = "pole"; b = c + s * 128 * (1 if i % 2 else -1); [w.ring(b + UP * (30 * m - 30), UP, 12, 28, 20, 5, (RUBY, W.BLUE)[m % 2]) for m in range(5)]; w.part = "flag"; [w.plate(b + UP * (104 - 0) + f * (34 + 30 * m), s, f, (44 - 14 * m, 11, 28), RUBY) for m in range(2)]
    w.part = "waterfall"; c = path(0)[0]
    for v in range(-3, 4): z = -math.sqrt(max(0, 940 ** 2 - (v * 46) ** 2)) ; w.rod([np.array([v * 40.0, 540, -855.0]), np.array([v * 41.0, 640, -800.0]), np.array([v * 42.0, 790, -640.0]), np.array([v * 43.0, 880, -500.0])], 36, 22, 52, (JADE, W.BLUE)[v % 2], normal=Z)
    w.part = "river round the stone"
    for i in range(64):
        a = 2 * math.pi * i / 64; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.array([math.cos(a), 0, -math.sin(a)]); [w.plate(o * (545 + 48 * m + 14 * math.sin(6 * a)) + UP * (-505 - 8 * m), UP, s, (44, 20, 2 * math.pi * (545 + 48 * m) / 64 - 6), JADE if (i + 2 * m) % 5 else W.BLUE) for m in range(3)]
    w.part = "arrow in the river"
    for a in (0.0, 1.57, 3.14, 4.71): o = np.array([math.sin(a), 0, math.cos(a)]); s = np.array([math.cos(a), 0, -math.sin(a)]); c = o * 592 + UP * -470; w.rod([c - s * 90, c + s * 76], 28, 16, 40, GOLD, normal=UP); [w.rod([c + s * 104, c + s * 50 + o * 52 * v], 26, 16, 36, GOLD, normal=UP) for v in (-1, 1)]


def lesson(w):
    c = np.array([-335.0, -478.0, 730.0]); f = W.unit(np.array([0.75, 0, -0.66])); s = np.cross(UP, f); w.part = "boat"
    for m in range(-3, 4): b = 62 * (1 - (m / 4.1) ** 2) + 8; [w.plate(c + f * 48 * m + s * b * v + UP * 6 + UP * 1.6 * m * m, W.unit(s * v - UP * 0.35), f, (64, 15, 46), RUBY) for v in (-1, 1)]; w.plate(c + f * 48 * m - UP * 26 + UP * 1.6 * m * m, UP, f, (max(16, 2 * b - 26), 14, 46), RUBY)
    walker(w, c - UP * 14, f, 1.35, GOLD, W.BLUE, RUBY, (-10, 150), "teacher"); w.part = "stick of the flag"; b = np.array([-245.0, -190.0, 690.0]); w.rod([b - UP * 70, b + UP * 130], 13, 13, 42, W.BLUE, normal=Z); w.part = "big flag"; [w.plate(b + UP * y + X * (28 + 46 * m), W.unit(np.array([0.15 * (-1) ** m, 0, 1])), UP, (44, 12, 46), (GOLD, RUBY)[(m + (y > 80)) % 2]) for m in range(3) for y in (58, 106)]
    c = np.array([400.0, GROUND + 20, 640.0]); f = W.unit(np.array([0.95, 0, 0.3])); s = np.cross(UP, f); w.part = "bridge over nothing"
    for i in range(15): q = math.pi * (i + 0.5) / 15; o = f * math.cos(q) + UP * math.sin(q); [w.plate(c + o * 104 + s * 27 * v, o, s, (20, 38, 50), W.BLUE if i % 2 else RUBY) for v in (-1, 1)]
    for m in range(-3, 4): [w.plate(c + f * 46 * m + UP * (156 - 5 * m * m) + s * 27 * v, W.unit(UP + f * 0.09 * m), f, (50, 16, 43), GOLD) for v in (-1, 1)]; [w.plate(c + f * 46 * m + UP * (184 - 5 * m * m) + s * 54 * v, s, f, (38, 13, 43), RUBY) for v in (-1, 1)]
    walker(w, c + UP * 160, W.unit(np.array([-0.5, 0, -0.8])), 0.75, JADE, W.BLUE, GOLD, (75, 60), "fisherman"); w.part = "fishing rod"; w.rod([c + np.array([-20, 262, -20]), c + np.array([-90, 330, -40]), c + np.array([-150, 340, -50])], 10, 10, 36, GOLD, normal=Z); w.rod([c + np.array([-152, 330, -50]), c + np.array([-152, 80, -50])], 7, 7, 40, W.BLUE, normal=Z)
    for a, t in ((1.15, RUBY), (1.9, GOLD), (-1.2, RUBY), (-1.95, GOLD), (2.8, RUBY)):
        o = np.array([math.sin(a), 0, math.cos(a)]); s = np.array([math.cos(a), 0, -math.sin(a)]); c = o * 770 + UP * (GROUND + 30); w.part = "stepping stone"; [w.ring(o * (690 + 0) + s * (70 * m) + UP * (GROUND + 24), UP, 15, 34, 26, 6, W.BLUE) for m in (-2, -1, 1, 2)]
    w.part = "bed of the river"; ground(w, lambda m, q: (GOLD, W.BLUE, RUBY)[(m * 2 + q) % 3])


def cave(w):
    r = np.random.default_rng(12); w.part = "stalactite"
    for i in range(40):
        a = 2 * math.pi * i / 40 + r.uniform(-0.05, 0.05); R = r.uniform(420, 880); y = math.sqrt(1080 ** 2 - R * R); L = r.uniform(110, 300); c = np.array([math.sin(a) * R, 0, math.cos(a) * R]); n = int(L / 38); [w.ring(c + UP * (y - 38 * m), UP, 52 * (1 - m / n) + 8, 36, 26, max(5, int((52 * (1 - m / n) + 8) / 5)), (RUBY, GOLD)[i % 2]) for m in range(n)]
    w.part = "rock of the cave"
    for j, y in enumerate(range(-470, 700, 78)):
        R0 = math.sqrt(1105 ** 2 - (abs(y) + 40) ** 2); n = int(2 * math.pi * R0 / 124)
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (j % 2)) / n; d = (a + math.pi) % (2 * math.pi) - math.pi
            if abs(d) < 0.60 or r.random() < 0.10: continue
            o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * (R0 - r.uniform(0, 42)) + UP * y, W.unit(o + r.normal(size=3) * 0.10), UP, (112, 34, 70), RUBY if (j // 2) % 3 == 0 else GOLD if (j // 2) % 3 == 1 else W.BLUE)


def build(w):
    lesson(w)
    stone(w)
    river(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "moss", "water line", "stone", "stick of the flag", "big flag", "head of a teacher", "hat of a teacher", "teacher", "leg of a teacher", "arm of a teacher", "boat", "fishing rod", "head of a fisherman", "hat of a fisherman", "fisherman", "leg of a fisherman", "arm of a fisherman", "bridge over nothing", "arrow in the river", "wave", "river round the stone", "river", "edge of the river", "waterfall", "flag", "pole", "stepping stone", "stalactite", "rock of the cave", "bed of the river")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Koi", "membrane": "Lilypads", "cytoplasm": ("Minnow", "streams"), "sky": "Itwilltakethetuba"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Otter", "element": "Mass", "count": 3},
    {"species": "Egret", "element": "Time", "count": 4},
    {"species": "Pike", "element": "Charge", "count": 4},
    {"species": "Dragonfly", "element": "Space", "count": 4},
]
HIVES = []
