"""Bath time at Number Eleven, when it has gone a bit cold."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "islandinthebath"
SEED = 5665
NAME = "They Both Say That They Saw It First"
DESCRIPTION = "The core is his stomach. It came up out of the sea at ten past six, and nobody had it on the map. The duck's navy landed on the one side and the sponge's navy landed on the other. They have both put up a flag. The two admirals are not speaking, and they are doing it by letter. There is a hole in the very middle of the island, and somebody has been down it on a rope, and there was some fluff. It is good land. It is warm, and it goes up and down a little, and there was only the one earthquake, and that was when somebody told it a joke. He has got to be out in five minutes. His hands have gone like prunes. He is keeping as still as he can, because they have only just begun to build the church."
ORIGIN = {
    "maker": "a small boy's stomach",
    "today": "which is the only dry land for miles",
    "needs": "a round pale island with a hole in the middle, two flags, tents, small sailors, a rope and half a church, a plastic duck in an admiral's hat with braid, a sponge in an admiral's hat with a telescope, two fleets of little boats, two knees like mountains, a hot tap and a cold tap, islands of foam, a bar of soap, a bath with a rolled edge, tiles and the water",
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


def hatted(w, h, f, s, u, k, t):
    w.part = "admiral's hat"
    for i in range(-5, 6): H = 96 - 2.9 * i * i; n_ = max(1, int(H / 30)); [w.plate(h + (s * 25 * i + u * (6 + H * (j + 0.5) / n_ + 0.5 * i * i) + f * 10) * k, f, u, (23 * k, 40 * k, (H / n_ - 3) * k), t) for j in range(n_)]
    w.part = "braid on the hat"; [w.plate(h + (s * 25 * i + u * (12 + 96 - 2.9 * i * i + 0.5 * i * i) + f * 10) * k, u, s, (46 * k, 11, 25 * k), GOLD) for i in range(-5, 6)]; w.ring(h + (u * 52 + f * 36) * k, f, 17 * k, 13, 17 * k, 9, GOLD)


def island(w):
    w.part = "hole in the island"; d = F(0, -0.05); [w.ring(d * (512 + 5 * m), d, 34 + 27 * m, 20, 24, 10 + 7 * m, (RUBY, GOLD)[m]) for m in range(2)]; w.part = "rope down the hole"; w.rod([F(-0.05, -0.02) * 540, F(-0.14, 0.05) * 535, F(-0.25, 0.06) * 530, F(-0.34, 0.10) * 535], 9, 9, 34, W.BLUE, normal=Z)
    w.part = "land mark"; [lay(w, P, 9, GOLD if q % 2 else RUBY, 505) for q, P in enumerate(([(-0.62, -0.10), (-0.50, -0.02), (-0.44, 0.08)], [(0.44, 0.02), (0.54, 0.12), (0.66, 0.12)], [(-0.30, 0.42), (-0.16, 0.46), (-0.02, 0.44)], [(0.20, -0.42), (0.34, -0.38), (0.46, -0.30)], [(-0.44, -0.40), (-0.32, -0.44), (-0.20, -0.42)]))]
    def on(x, y): d = F(x, y); return d, W.unit(UP * 0.8 + d * 0.6)
    for x, y, t in ((0.42, 0.52, JADE), (-0.42, 0.52, RUBY)):
        d, g = on(x, y); o = d * 508; w.part = "flag on the island"; w.rod([o, o + g * 215], 13, 13, 52, W.BLUE, normal=Z); s = W.unit(np.cross(g, Z)) * (1 if x > 0 else -1); s = s if s[0] * x > 0 else -s; [w.plate(o + g * (188 - 34 * j) + s * (30 + 42 * i) + Z * 8 * math.sin(i * 1.5), Z, s, (32, 9, 40), t if (i + j) % 2 else W.BLUE) for i in range(3) for j in range(3)]
        w.part = "tent on the island"; [[w.plate((F(x * 1.12 + 0.20 * v, y - 0.20 - 0.10 * abs(v))) * 522 + X * 17 * e, W.unit(F(x, y) + X * e * 0.8), g, (26, 10, 58), t if e > 0 else W.BLUE) for e in (-1, 1)] for v in (-0.6, 0.6)]
    w.part = "small sailor"
    for q, (x, y) in enumerate(((0.26, 0.20), (0.36, 0.14), (0.52, 0.02), (0.24, 0.42), (-0.24, 0.28), (-0.40, 0.18), (-0.50, 0.28), (-0.62, 0.06), (0.62, -0.12), (-0.56, -0.22))): d, g = on(x, y); o = d * 505; t = JADE if x > 0 else RUBY; [w.ring(o + g * (13 + 20 * m), g, (13, 11)[m], 19, 9, 6, t if m == 0 else GOLD) for m in range(2)]; w.ring(o + g * 50, g, 15, 8, 11, 7, W.BLUE)
    w.part = "half a church"; d, g = on(0.03, 0.66); o = d * 500; [w.ring(o + g * (16 + 30 * m) - X * 30, g, 25, 28, 12, 7, W.BLUE) for m in range(4)]; [w.ring(o + g * (138 + 24 * m) - X * 30, g, 25 - 10 * m, 23, 13, 7 - m, RUBY) for m in range(2)]; [w.plate(o + g * (16 + 28 * j) + X * (22 + 26 * i), Z, X, (26, 40, 24), W.BLUE if (i + j) % 2 else JADE) for i in range(3) for j in range(3 - i)]
    w.part = "island"; shell(w, lambda d: GOLD if d[1] < -0.62 else W.BLUE, 25, 482.0, 60)


def admirals(w):
    k = 1.0; h = np.array([356.0, -185.0, 655.0]); f = W.unit(np.array([-0.36, 0.16, 0.92])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the duck"; [(w.ring(h + f * 78 + s * 38 * e + u * 20, f, 23, 16, 17, 12, W.BLUE), w.plate(h + f * 88 + s * 37 * e + u * 20, f, u, (14, 13, 18), RUBY)) for e in (-1, 1)]; w.part = "beak of the duck"; [w.plate(h + f * (92 + 23 * m) - u * (18 + 2 * m), W.unit(u + f * 0.2), s, (21, 17, 66 + 13 * m), RUBY) for m in range(3)]; [w.plate(h + f * (90 + 20 * m) - u * (42 + 5 * m), u, s, (18, 12, 56 + 8 * m), RUBY) for m in range(2)]
    hatted(w, h + u * 56, f, s, u, 1.12, JADE); w.part = "duck"; orb(w, h, 78, 40, GOLD, 15); [w.ring(h - UP * (86 + 29 * m) - g0 * (4 + 15 * m), UP, (72, 104, 132, 148, 146, 122)[m], 27, 22, (16, 21, 26, 29, 29, 24)[m], GOLD) for m in range(6)]; w.part = "medal of the duck"; [w.ring(h - UP * (128 + 20 * (i % 2)) + g0 * (156 + 9 * (i % 2)) + s * (24 * i - 30), g0, 9, 10, 10, 6, (JADE, W.BLUE)[i % 2]) for i in range(4)]; w.part = "wing of the duck"; [[w.rod([h + s * e * 146 - UP * (164 + 33 * i) + g0 * 30, h + s * e * 168 - UP * (158 + 32 * i) - g0 * 70, h + s * e * 146 - UP * (128 + 26 * i) - g0 * 168], 28, 14, 48, JADE if i == 1 else GOLD, normal=s) for i in range(3)] for e in (-1, 1)]
    h = np.array([-356.0, -215.0, 655.0]); f = W.unit(np.array([0.36, 0.14, 0.92])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of the sponge"; [(w.ring(h + f * 100 + s * 40 * e + u * 26, f, 23, 16, 17, 12, W.BLUE), w.plate(h + f * 110 + s * (40 * e + 6) + u * 24, f, u, (14, 13, 18), RUBY)) for e in (-1, 1)]; [w.plate(h + f * 106 + s * 40 * e + u * 58, f, W.unit(s * e + u * 0.35), (12, 14, 42), RUBY) for e in (-1, 1)]; w.part = "mouth of the sponge"; [w.plate(h + f * 104 - u * (28 + 1.3 * q * q) + s * 13 * q, f, W.unit(s - u * 0.2 * q), (11, 13, 15), RUBY) for q in range(-4, 5)]
    hatted(w, h + u * 86, f, s, u, 1.12, RUBY); w.part = "hole in the sponge"; r = np.random.default_rng(4); [w.ring(h + f * 98 + s * x - u * y, f, R, 11, 9, 7, RUBY) for x, y, R in ((-70, 74, 15), (-20, 96, 19), (44, 78, 14), (82, 120, 18), (6, 150, 14), (-74, 142, 19), (60, 180, 16), (-30, 206, 18), (84, 30, 11), (-86, 10, 12))]; w.part = "sponge"
    for i in range(-3, 4):
        for j in range(-8, 3):
            for v in (-1, 0, 1): (w.plate(h + s * 34 * i + u * 34 * j + f * (52 * v + 20 + 5 * math.sin(i * 2.1 + j * 1.7)), f, u, (32, 46, 32), W.BLUE if v == 1 or (i + j) % 2 else GOLD) if v == 1 or abs(i) == 3 or j in (-8, 2) else None)
    w.part = "telescope"; a = h - s * 118 - u * 96 + f * 60; d = W.unit(f * 0.8 + u * 0.5 - s * 0.2); [w.ring(a + d * (32 * m), d, 13 + 4.5 * m, 30, 10, 8, GOLD if m % 2 else JADE) for m in range(5)]


def boat(w, c, d, k, t):
    d = W.unit(d); s = np.cross(UP, d); w.part = "little boat"; [w.plate(c + (d * 21 * i + s * 15 * e * (1 - 0.13 * i * i * 0.8) + UP * 6) * k, W.unit(s * e - UP * 0.4), d, (24 * k, 9, 20 * k), t) for i in range(-2, 3) for e in (-1, 1)]; w.rod([c + UP * 8 * k, c + UP * 108 * k], 8, 8, 40, GOLD, normal=Z); w.part = "sail"; [w.plate(c + (UP * (30 + 25 * j) + d * (4 + (38 - 11 * j) * 0.5)) * k, s, d, (23 * k, 7, (42 - 11 * j) * k), W.BLUE if j % 2 else t) for j in range(3)]


def bath(w):
    WATER = -400.0
    for q in range(22): e = 1 if q % 2 else -1; i = q // 2; a = 0.16 + 0.155 * (i % 6); R = 640 + 120 * (i // 6) + 34 * (i % 2); v = math.pi / 2 - e * (0.62 + a * 1.5); boat(w, np.array([R * math.cos(v), WATER + 22, R * math.sin(v)]), np.array([-e, 0, 0.5]), 1.05, JADE if e > 0 else RUBY)
    w.part = "knee"
    for e in (-1, 1): c = np.array([e * 735.0, WATER + 10, -170.0]); [w.ring(c + UP * (24 + 48 * m), W.unit(UP + Z * 0.05 * m), (142, 140, 134, 124, 108, 82, 42)[m], 47, 20, (28, 28, 27, 25, 22, 17, 9)[m], GOLD if m != 5 else RUBY) for m in range(7)]
    for e, t in ((1, RUBY), (-1, JADE)):
        c = np.array([e * 700.0, 330.0, 90.0]); w.part = "tap"; w.rod([c + UP * 90 - Z * 60, c + UP * 90 + Z * 20, c + UP * 60 + Z * 84, c - UP * 20 + Z * 100], 48, 48, 40, W.BLUE, normal=X); [w.ring(c + UP * (128 + 25 * m), UP, 21, 24, 13, 8, GOLD) for m in range(2)]; [w.rod([c + UP * 184 + v * 14, c + UP * 184 + v * 72], 21, 21, 28, t, normal=UP) for v in (X, -X, Z, -Z)]; w.part = "drip"; [w.ring(c + UP * (-62 - 66 * m) + Z * 100, UP, 11, 26, 11, 6, JADE) for m in range(4)]
    r = np.random.default_rng(6); w.part = "foam"
    for x, z in ((-150, 760), (160, 770), (0, 690), (-620, 330), (630, 330), (-560, -480), (570, -480)):
        for i in range(9): R = r.uniform(18, 38); c = np.array([x + r.uniform(-85, 85), WATER + 10 + R * 0.7 + r.uniform(0, 26), z + r.uniform(-60, 60)]); w.ring(c, W.unit(np.array([r.uniform(-0.4, 0.4), 0.7, 0.8])), R, 9, 9, int(R / 3.2), W.BLUE if i % 3 else JADE)
    w.part = "bar of soap"; c = np.array([0.0, WATER + 24, 840.0]); [w.plate(c + X * 36 * i, UP, Z, (34, 34, 66), RUBY) for i in (-1, 0, 1)]
    w.part = "rolled edge of the bath"
    for q in range(74): a = 2 * math.pi * q / 74; d = np.array([math.cos(a), 0, math.sin(a)]); t = np.array([-math.sin(a), 0, math.cos(a)]); front = d[2] > 0.35; y = -345.0 if front else -120.0; ([w.plate(d * 915 + UP * y + d * 26 * v[0] + UP * 26 * v[1], W.unit(d * v[0] + UP * v[1]), t, (32, 14, 74), W.BLUE) for v in ((0, 1), (1, 0), (-1, 0))], [w.plate(d * 905 + UP * (y - 62 - 66 * j), d, t, (62, 13, 74), W.BLUE if j % 2 else JADE) for j in range(1 if front else 4)])
    w.part = "tile on the wall"; [[w.plate(p + UP * (30 + 88 * j) + np.cross(UP, n) * 0, n, UP, (84, 11, 82), W.BLUE if (q + j) % 2 else (RUBY if j in (1, 3) else JADE)) for j in range(5) if np.linalg.norm(p + UP * (30 + 88 * j)) < 1015] for q, p, n in back(925.0, 34, 0.94, 2.06)]
    w.part = "water"
    for m in range(6): R = 505 + 76 * m; n_ = int(2 * math.pi * R / 100); [w.plate(np.array([R * math.cos(a), WATER - 14 + 7 * math.sin(5 * a + m), R * math.sin(a)]), W.unit(UP + X * 0.05 * math.cos(5 * a)), np.array([-math.sin(a), 0, math.cos(a)]), (70, 12, 94), JADE if (q + m) % 9 % 2 == 0 else W.BLUE) for q, a in enumerate(2 * math.pi * (np.arange(n_) + 0.5 * (m % 2)) / n_)]


def build(w):
    island(w)
    admirals(w)
    bath(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hole in the island", "rope down the hole", "flag on the island", "tent on the island", "small sailor", "half a church", "land mark", "island", "eye of the duck", "beak of the duck", "eye of the sponge", "mouth of the sponge", "braid on the hat", "admiral's hat", "medal of the duck", "duck", "wing of the duck", "hole in the sponge", "telescope", "sponge", "little boat", "sail", "knee", "tap", "drip", "foam", "bar of soap", "rolled edge of the bath", "tile on the wall", "water")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Dinghies", "cytoplasm": ("Duckling", "clumps"), "sky": "Currents"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Otter", "element": "Time", "count": 3},
    {"species": "Pike", "element": "Charge", "count": 4},
    {"species": "Dragonfly", "element": "Space", "count": 4},
]
HIVES = []
