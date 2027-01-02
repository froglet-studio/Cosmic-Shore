"""The inside of the weather, on a wet Wednesday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "whoputthisin"
SEED = 5692
NAME = "Who Put This In"
DESCRIPTION = "The core is a cloud, and it has got a leak. It has been dripping since the weekend. It is very embarrassed, and it has gone pink. It said that it would sort itself out. The village underneath has rung up twice. So the plumber has come, up the ladder, with his bag. He has had a look. He has sucked his teeth. He has said, dear oh dear, who put this in. It was the sea who put it in, but the cloud does not like to say. He can do it by Thursday, but he will have to send away for the part. There is a frog in the bucket, and he has got a duck with him. He says that he is not in any hurry. He has asked if they could leave it on a bit longer, and whether there is a warm one."
ORIGIN = {
    "maker": "a cloud",
    "today": "with a tap in the middle of it",
    "needs": "a pink cheeked cloud with worried eyes and curly puffs all round and a dripping tap for a nose, a walrus plumber in a cap and overalls with a great spanner, a frog in a bath hat sitting in a bucket with a rubber duck, pipes with joints and wheels and gauges going up all round, a ladder, a tool bag, a small village on the ground a long way down, and rain",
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


def cloud(w):
    for e in (-1, 1): w.part = "eye of the cloud"; disc(w, 0.32 * e, 0.16, ((60, 26, JADE), (38, 24, JADE), (16, 24, W.BLUE)), 514); w.part = "brow of the cloud"; lay(w, [(0.14 * e, 0.50), (0.30 * e, 0.46), (0.46 * e, 0.36)], 30, JADE, 518); w.part = "blush"; disc(w, 0.56 * e, -0.14, ((76, 18, RUBY), (54, 18, RUBY), (32, 18, RUBY)), 512)
    w.part = "mouth of the cloud"; lay(w, [(-0.26, -0.50), (-0.15, -0.44), (-0.03, -0.49), (0.10, -0.43), (0.24, -0.49)], 26, JADE, 516); w.part = "tap"; d = F(0, -0.02); o = d * 505; [w.ring(o + Z * (10 + 27 * m), Z, 38 if m else 54, 25, 24, 13 if m else 16, GOLD) for m in range(4)]; w.rod([o + Z * 120 - UP * 4, o + Z * 160 - UP * 16, o + Z * 170 - UP * 60, o + Z * 170 - UP * 92], 44, 44, 26, GOLD, normal=X); w.ring(o + Z * 78 + UP * 58, UP, 16, 44, 16, 8, GOLD); [w.plate(o + Z * 78 + UP * 90 + X * 34 * e, Z, X, (28, 28, 60), RUBY) for e in (-1, 1)]
    w.part = "drip"; [w.ring(o + Z * 170 - UP * (122 + 74 * m), UP, 13, 30, 12, 7, JADE) for m in range(3)]; w.part = "cloud"; shell(w, lambda d: W.BLUE, 23, 482.0, 60); w.part = "puff"
    for q in range(17):
        a = 2 * math.pi * (q + 0.5) / 17; R = 92 + 24 * (q % 3); c = np.array([math.cos(a) * (520 + 0.42 * R), math.sin(a) * (500 + 0.40 * R), 20.0 - 40 * (q % 2)])
        if c[1] < -430: continue
        for m in range(3): L = R - 27 * m; [w.plate(c + Z * (24 * m) + np.array([math.cos(b), math.sin(b), 0]) * L, W.unit(np.array([math.cos(b) * 0.35, math.sin(b) * 0.35, 0.9])), np.array([-math.sin(b), math.cos(b), 0]), (29, 26, 2 * math.pi * L / max(8, int(L / 7)) - 3), W.BLUE if m else JADE) for b in 2 * math.pi * np.arange(max(8, int(L / 7))) / max(8, int(L / 7))]


def plumber(w):
    h = np.array([358.0, -175.0, 650.0]); f = W.unit(np.array([-0.40, 0.18, 0.90])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the plumber"; [(w.ring(h + f * 74 + s * 33 * e + u * 40, W.unit(f + s * e * 0.2), 24, 17, 17, 12, W.BLUE), w.plate(h + f * 86 + s * 32 * e + u * 40, f, u, (14, 14, 16), JADE)) for e in (-1, 1)]; w.part = "whisker cushion"; [[w.ring(h + W.unit(f + s * 0.42 * e - u * 0.45) * (72 + 16 * m), W.unit(f + s * 0.42 * e - u * 0.45), 34 - 10 * m, 20, 18, 14 - 3 * m, W.BLUE) for m in range(3)] for e in (-1, 1)]; w.part = "tusk of the plumber"; [w.rod([h + f * 84 - u * 62 + s * 30 * e, h + f * 98 - u * 120 + s * 34 * e, h + f * 92 - u * 168 + s * 36 * e], 21, 19, 27, W.BLUE, normal=f) for e in (-1, 1)]; w.part = "nose of the plumber"; w.ring(h + f * 98 - u * 2, f, 14, 20, 14, 8, RUBY)
    w.part = "cap of the plumber"; [w.ring(h + u * (74 + 23 * m), u, (72, 62, 42)[m], 21, 24, (19, 17, 12)[m], GOLD) for m in range(3)]; [w.plate(h + u * 72 + W.unit(f + s * 0.32 * v) * 94, u, W.unit(s - f * 0.32 * v), (44, 13, 33), GOLD) for v in (-1.5, -0.5, 0.5, 1.5)]; w.part = "plumber"; orb(w, h, 74, 34, RUBY, 15); w.part = "overalls"; [w.ring(h - UP * (92 + 32 * m) - g0 * 7 * m, UP, (92, 112, 122, 124, 118)[m], 30, 24, (20, 24, 26, 26, 25)[m], RUBY if m == 0 else JADE) for m in range(5)]
    hd = np.array([205.0, -290.0, 730.0]); w.part = "arm of the plumber"; w.rod([h - UP * 120 - X * 96 + g0 * 30, h - UP * 165 - X * 120 + g0 * 80, hd + X * 22], 34, 30, 34, RUBY, normal=UP); w.part = "spanner"; a = W.unit(np.array([-0.30, 0.95, 0.0])); [w.plate(hd + a * (44 * m - 66), Z, a, (32, 26, 42), GOLD) for m in range(5)]; b = hd + a * 160; q = np.cross(Z, a); [w.plate(b + (q * math.sin(z) - a * math.cos(z)) * 44, Z, q * math.cos(z) + a * math.sin(z), (32, 26, 32), GOLD) for z in np.linspace(-2.3, 2.3, 8)]


def bather(w):
    b = np.array([-345.0, GROUND + 40, 670.0]); w.part = "bucket"; [w.ring(b + UP * 46 * m, UP, 112 + 9 * m, 43, 17, 27, RUBY if m % 2 else GOLD) for m in range(5)]; w.part = "water in the bucket"; [w.ring(b + UP * 192, UP, R, 13, 26, int(R / 6), JADE) for R in (94, 124)][:1]; h = np.array([-352.0, -230.0, 670.0]); f = W.unit(np.array([0.38, 0.30, 0.88])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of the bather"; [(w.ring(h + f * 40 + s * 44 * e + u * 52, W.unit(f + s * 0.2 * e), 25, 22, 18, 13, W.BLUE), w.ring(h + f * 50 + s * 44 * e + u * 52, W.unit(f + s * 0.2 * e), 9, 18, 14, 7, RUBY)) for e in (-1, 1)]; w.part = "smile of the bather"; [w.plate(h + f * 4 + (f * math.sqrt(1 - (0.27 * v) ** 2) * 0.97 - u * (0.34 - 0.035 * v * v) + s * 0.27 * v) * 80, W.unit(f - u * 0.3 + s * 0.27 * v), W.unit(s + u * 0.12 * v), (13, 15, 24), RUBY) for v in range(-3, 4)]
    w.part = "bath hat"; [w.ring(h + u * (66 + 21 * m) - f * 14, u, (66, 56, 36)[m], 20, 24, (18, 15, 10)[m], RUBY if m % 2 else GOLD) for m in range(3)]; w.part = "bather"; orb(w, h, 73, 34, JADE, 15); [w.ring(h - UP * (92 + 28 * m), UP, 70 + 6 * m, 26, 20, 17 + m, JADE) for m in range(2)]; w.part = "rubber duck"; c = np.array([-228.0, -330.0, 752.0]); [w.ring(c + UP * 22 * m, UP, (28, 34, 25)[m], 20, 15, (9, 11, 8)[m], GOLD) for m in range(3)]; orb(w, c + UP * 74 + X * 8, 25, 13, GOLD, 12); [w.plate(c + UP * 72 + X * 40 + Z * 10, UP, X, (22, 13, 24), RUBY)]; w.ring(c + UP * 80 + X * 14 + Z * 26, Z, 6, 9, 9, 6, JADE)


def weather(w):
    w.part = "pipe"; r = np.random.default_rng(21)
    for i in range(12):
        e = 1 if i % 2 else -1; j = i // 2; a = e * (1.02 + 0.36 * j); R = 860.0 - 40 * (j % 2); p = np.array([math.sin(a) * R, 0, math.cos(a) * R]); t = (GOLD, RUBY, JADE)[(i + j) % 3]; b = e * (1.02 + 0.36 * j + 0.20); p2 = np.array([math.sin(b) * R, 0, math.cos(b) * R]); y = 60.0 + 110 * ((i * 5) % 4) - 200; n = -W.unit(p); w.part = "pipe"; w.rod([p - UP * 500, p + UP * y], 58, 58, 74, t, normal=n); w.rod([p + UP * (y + 40), (p + p2) / 2 * 1.01 + UP * (y + 50), p2 + UP * (y + 40)], 58, 58, 60, t, normal=n); w.rod([p2 + UP * (y + 84), p2 * 0.92 + UP * 400, p2 * 0.72 + UP * 610], 58, 58, 74, t, normal=n); w.part = "pipe joint"; [w.ring(o, UP if v != 1 else W.unit(p2 - p), 52, 30, 20, 13, W.BLUE) for v, o in enumerate((p + UP * (y - 60), (p + p2) / 2 * 1.01 + UP * (y + 50), p2 + UP * (y + 130)))]
        c = p + n * 60 + UP * (-280 + 130 * (j % 3)); s = np.cross(UP, n)
        if j % 2: w.part = "wheel on a pipe"; w.ring(c, n, 58, 17, 17, 16, RUBY if t != RUBY else GOLD); [w.plate(c + (s * math.cos(z) + UP * math.sin(z)) * 28, n, s * math.cos(z) + UP * math.sin(z), (13, 13, 40), W.BLUE) for z in (0.3, 0.3 + math.pi / 2, 0.3 + math.pi, 0.3 + math.pi * 1.5)]
        else: w.part = "gauge"; w.ring(c, n, 55, 23, 17, 16, W.BLUE); w.ring(c - n * 3, n, 24, 11, 40, 10, W.BLUE); z = 2.4; w.plate(c + n * 13 + (s * math.cos(z) + UP * math.sin(z)) * 16, n, s * math.cos(z) + UP * math.sin(z), (9, 9, 42), RUBY)
    w.part = "ladder"; a, b = np.array([600.0, GROUND + 10, 420.0]), np.array([560.0, 290.0, 180.0]); [w.rod([a + X * 48 * e, b + X * 48 * e], 18, 24, 60, W.BLUE, normal=Z) for e in (-1, 1)]; [w.plate(a + (b - a) * t, W.unit(np.cross(X, b - a)), X, (20, 14, 72), W.BLUE) for t in np.linspace(0.05, 0.95, 13)]; w.part = "tool bag"; c = np.array([20.0, GROUND + 40, 790.0]); [w.ring(c + UP * 28 * m, UP, 68 - 6 * m, 26, 17, 16, RUBY) for m in range(3)]; [w.plate(c + UP * (96 + 17 * math.cos(z)) + X * 42 * math.sin(z), Z, X * math.cos(z) - UP * 0.5 * math.sin(z), (13, 16, 22), GOLD) for z in np.linspace(-1.4, 1.4, 6)]
    w.part = "rain"
    for i, p in enumerate(W.fibonacci(260)):
        c = p * r.uniform(620, 980)
        if abs(c[0]) < 200 and c[2] > 300 or c[1] > 700 or c[1] < -480 or i % 2: continue
        w.plate(c, Z, W.unit(UP + X * 0.18), (9, 9, 58), JADE if i % 4 else W.BLUE)
    w.part = "field a long way down"; ground(w, lambda m, q: JADE if (q // 2 + m) % 3 else GOLD if q % 2 else RUBY)


def build(w):
    cloud(w)
    plumber(w)
    bather(w)
    weather(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the cloud", "brow of the cloud", "blush", "mouth of the cloud", "tap", "drip", "cloud", "puff", "eye of the plumber", "whisker cushion", "tusk of the plumber", "nose of the plumber", "cap of the plumber", "plumber", "overalls", "spanner", "arm of the plumber", "eye of the bather", "smile of the bather", "bath hat", "bather", "rubber duck", "bucket", "water in the bucket", "ladder", "wheel on a pipe", "gauge", "pipe joint", "pipe", "tool bag", "rain", "field a long way down")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Swimmingbaths", "cytoplasm": ("Northbyabit", "rays"), "sky": "Upwelling"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Dragonfly", "element": "Mass", "count": 4},
    {"species": "Goose", "element": "Time", "count": 4},
    {"species": "Pelican", "element": "Charge", "count": 3},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
