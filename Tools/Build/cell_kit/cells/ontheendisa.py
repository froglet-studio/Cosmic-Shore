"""Under the lamp in Acacia Road, at twenty to twelve at night."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "ontheendisa"
SEED = 5599
NAME = "The One on the End Is a Walrus"
DESCRIPTION = "There were always four of them. There was Percy and the two Georges, and there was Alf, who sang the low part, and Alf has moved to Hull. They put a card in the window of the paper shop. It said must have own jacket and moustache. The core is the moon, which has got its eyes shut to listen. He was the only one who came. He has got a better moustache than any of them, and he goes down so far that the milk bottles walk along the step. Nobody has said anything. They have noticed, but he was never late once, and he brought a sponge cake. They are under the window of a Miss Violet Prentice, because Percy asked them to. She has come out in a shawl and she is looking down over the rail. She has got a rose. She has got her hand on her heart. It is very hard to say it to Percy, but it is not Percy she is looking at."
ORIGIN = {
    "maker": "the one with the best moustache",
    "today": "who sings the low part",
    "needs": "a moon with shut eyes and a smile, a street lamp, a quartet in striped jackets and straw hats, a walrus on the end with tusks, a lady at a balcony with a rose, a row of houses with lit windows and doors, milk bottles on a step, a cat on a wall, dust bins, a sheet of music, stars on strings and a street of stones",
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


def moon(w):
    def put(x, y, r=505.0):
        return np.array([x, y, math.sqrt(max(1.0, r * r - x * x - y * y))])
    w.part = "shut eye of the moon"
    for e in (-1, 1):
        for q in range(9):
            a = (q - 4) * 0.30; x, y = 165 * e + 92 * math.sin(a), 105 - 62 * math.cos(a); p = put(x, y, 512); w.plate(p, p, np.array([math.cos(a), math.sin(a), 0]), (27, 20, 31), RUBY)
        for q in range(4):
            a = (q - 1.5) * 0.55; p = put(165 * e + 124 * math.sin(a), 105 - 92 * math.cos(a), 510); w.plate(p, p, np.array([math.sin(a), -math.cos(a), 0]), (11, 16, 34), RUBY)
    w.part = "smile of the moon"
    for q in range(13):
        a = (q - 6) * 0.17; p = put(235 * math.sin(a), -5 - 215 * math.cos(a), 510); w.plate(p, p, np.array([math.cos(a), math.sin(a), 0]), (30, 18, 37), RUBY)
    w.part = "cheek of the moon"
    for e in (-1, 1):
        p = put(265 * e, -75, 502)
        for m in range(2):
            w.ring(p, p / np.linalg.norm(p), 24 + 30 * m, 14, 26, 7 + 7 * m, GOLD)
    w.part = "moon"
    for m in range(1, 17):
        v = m * math.pi / 17; r = 482 * math.sin(v); n = max(6, int(2 * math.pi * r / 88))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.sin(v), math.cos(v), math.sin(a) * math.sin(v)]); w.plate(d * 482, d, np.array([-math.sin(a), 0, math.cos(a)]), (84, 13, 2 * math.pi * r / n - 5), GOLD if (m * 5 + q * 3) % 17 == 0 else W.BLUE)


def jacket(w, c, k, f, t, wide=1.0):
    """A striped jacket and pale trousers, c under the head."""
    fl = W.unit(np.array([f[0], 0, f[2]])); s = np.cross(UP, fl); n = 16
    for m, r in enumerate((58, 68, 72, 72, 70, 70)):
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; d = fl * math.cos(a) + s * math.sin(a); w.plate(c + (d * r * wide - UP * (76 + 36 * m)) * k, d, UP, (2 * math.pi * r * wide / n * k - 3, 15, 34 * k), t if q % 2 else W.BLUE)
    for m in range(4):
        w.plate(c + (fl * (r * wide + 16) - UP * (112 + 40 * m)) * k, fl, UP, (13, 10, 13), GOLD if t != GOLD else RUBY)
    for e in (-1, 1):
        for m in range(3):
            w.ring(c + (s * 34 * wide * e - UP * (292 + 36 * m)) * k, UP, 32 * k, 34 * k, 15, 10, W.BLUE)
        w.plate(c + (s * 34 * wide * e + fl * 22 - UP * 392) * k, UP, fl, (36 * k, 20, 74 * k), RUBY)


def street(w):
    Q = ((-245.0, 645.0, 0.98, RUBY, (0.12, 0.24, 0.92)), (-455.0, 545.0, 1.0, JADE, (0.24, 0.20, 0.92)), (-645.0, 395.0, 1.04, GOLD, (0.34, 0.16, 0.90)))
    for q, (x, z, k, t, f) in enumerate(Q):
        h = np.array([x, -172.0 + 10 * q, z]); w.part = "singer"; f, s, u = look(w, h, f, 1.05 * k, GOLD, JADE, "o"); w.part = "moustache"
        for e in (-1, 1):
            w.plate(h + (f * 64 + s * 17 * e - u * 14) * k, f, W.unit(s * e - u * 0.12), (12, 12, 32), RUBY)
        w.part = "straw hat"; brim(w, h, u, f, 1.05 * k, W.BLUE, t, 66, 8, 1); w.part = "striped jacket"; jacket(w, h, k, f, t); w.part = "singer"; g = [arm(w, h, s, e, f, k, (100, -118 + 40 * (q == 0 and e < 0), 26), ((40, -84, 92) if q != 0 or e > 0 else (150, -20, 60)), t) for e in (-1, 1)]
        if q == 1:
            w.part = "sheet of music"; p = (g[0] + g[1]) / 2 + UP * 24 + f * 20; n = W.unit(-f * 0.5 + UP * 0.8 + Z * 0.5); w.plate(p, n, s, (74, 10, 104), W.BLUE)
            for m in range(3):
                w.plate(p + n * 12 + np.cross(n, s) * (20 * m - 20), n, s, (6, 7, 84), RUBY)
    k = 1.15; h = np.array([330.0, -190.0, 620.0]); f = W.unit(np.array([-0.30, 0.22, 0.92])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "walrus"
    for e in (-1, 1):
        w.ring(h + (f * 58 + s * 28 * e + u * 26) * k, W.unit(f + s * 0.3 * e), 15 * k, 11, 10, 11, W.BLUE); w.plate(h + (f * 62 + s * 29 * e + u * 26) * k, W.unit(f + s * 0.3 * e), u, (12, 12, 12), GOLD); w.part = "tusk of the walrus"; w.rod([h + (f * 82 + s * 26 * e - u * 32) * k, h + (f * 88 + s * 30 * e - u * 74) * k, h + (f * 80 + s * 32 * e - u * 118) * k], 21, 19, 48, W.BLUE, normal=f, taper=lambda t: 1.0 - 0.5 * t); w.part = "whisker"
        for q in range(4):
            a = 0.45 - 0.32 * q; w.rod([h + (f * 98 + s * 40 * e - u * (4 + 7 * q)) * k, h + (f * 100 + s * 92 * e + u * (-6 + 60 * math.sin(a))) * k], 9, 9, 58, W.BLUE, normal=f)
        w.part = "walrus"; orb(w, h + (f * 66 + s * 25 * e - u * 12) * k, 34 * k, 13, GOLD, 10)
    w.plate(h + (f * 100 + u * 14) * k, f, s, (20, 16, 34), JADE)
    for m in range(6):
        v = -1.15 + 0.46 * m; w.ring(h + u * 66 * math.sin(v) * k, u, 66 * math.cos(v) * k, 30 * k, 15, max(7, int(15 * math.cos(v))), RUBY)
    w.part = "straw hat"; brim(w, h, u, f, k * 1.15, W.BLUE, JADE, 62, 6, 1); w.part = "striped jacket"; jacket(w, h - UP * 6, 1.02, f, JADE, 1.55); w.part = "walrus"
    for e in (-1, 1):
        P = [h + (s * 104 * e - UP * 92) , h + s * 166 * e - UP * 160 + f * 26, h + s * 92 * e - UP * 172 + f * 124]; w.rod(P, 38, 34, 60, JADE, normal=f); w.plate(P[-1] - s * 30 * e, W.unit(UP * 0.3 + f), s, (54, 16, 60), RUBY)
    w.part = "street lamp"; c = np.array([20.0, 0, 640.0]); c = np.array([-40.0, 0, 655.0]); c = np.array([595.0, 0.0, 480.0]); w.rod([np.array([c[0], y, c[2]]) for y in np.linspace(GROUND + 30, 200, 11)], 21, 21, 76, JADE, normal=Z); w.ring(np.array([c[0], GROUND + 40, c[2]]), UP, 46, 40, 20, 12, JADE)
    for m in range(5):
        w.ring(np.array([c[0], 224.0 + 36 * m, c[2]]), UP, (30, 46, 54, 50, 30)[m], 32, 13, 12, JADE if m in (0, 4) else GOLD)
    w.rod([np.array([c[0] - 70, 176.0, c[2]]), np.array([c[0] + 70, 176.0, c[2]])], 12, 12, 68, JADE, normal=Z); w.part = "balcony"; B = np.array([-760.0, 120.0, 110.0]); n = W.unit(np.array([0.80, 0, 0.60])); s = W.unit(np.cross(UP, n))
    for i in range(-1, 2):
        for j in range(2):
            w.plate(B + s * 92 * i + n * (76 * j + 30), UP, s, (74, 18, 89), GOLD)
    for i in range(-3, 4):
        w.rod([B + s * 44 * i + n * 142 + UP * 16, B + s * 44 * i + n * 142 + UP * 78], 11, 11, 60, JADE, normal=n)
    for i in range(-1, 2):
        w.plate(B + s * 92 * i + n * 142 + UP * 92, n, s, (17, 20, 89), JADE)
    w.part = "lady at the balcony"; h = B + n * 78 + UP * 232; f, s1, u = look(w, h, (0.82, -0.18, 0.55), 1.05, GOLD, JADE); w.part = "hair of the lady"; w.ring(h + u * 28 - f * 14, u, 52, 30, 17, 15, RUBY); orb(w, h + u * 60 - f * 26, 26, 10, RUBY, 9); w.part = "shawl"
    for m in range(5):
        w.ring(h - UP * (58 + 33 * m), UP, (44, 62, 68, 66, 66)[m], 31, 17, 14, RUBY if m % 2 else W.BLUE)
    w.part = "lady at the balcony"; g = arm(w, h, s1, 1, f, 1.05, (98, -104, 24), (118, -60, 84), RUBY); arm(w, h, s1, -1, f, 1.05, (88, -124, 24), (20, -100, 86), RUBY); w.part = "rose"; w.rod([g - UP * 30, g + UP * 40], 7, 7, 34, JADE, normal=f)
    for m in range(2):
        w.ring(g + UP * (52 + 13 * m), UP, 12 + 9 * m, 17, 9, 6 + 3 * m, RUBY)
    w.part = "row of houses"
    for e in (-1, 1):
        for j in range(7):
            for m in range(10):
                p = np.array([(905.0) * e, -528 + 104.0 * m, 420.0 - 176 * j])
                for i in (-1, 1):
                    q0 = p + Z * 44 * i
                    if np.linalg.norm(q0) > 1056:
                        continue
                    win = m in (3, 6) and j % 2 == 0; door = m in (0, 1) and j % 2 == 1; w.part = "lit window" if win else "door" if door else "row of houses"; w.plate(q0, X, UP, (85, 13, 100), (GOLD if (j + m + (e > 0)) % 4 else JADE) if win else (RUBY if (j // 2) % 2 else JADE) if door else W.BLUE)
            if j % 2 == 0:
                w.part = "sill of a window"
                for m in (3, 6):
                    p = np.array([884.0 * e, -588 + 104.0 * m, 420.0 - 176 * j])
                    if np.linalg.norm(p) < 1050:
                        w.plate(p, X, Z, (17, 30, 186), RUBY)
    w.part = "milk bottle"
    for q, (x, z) in enumerate(((700.0, 330.0), (745.0, 290.0), (690.0, 260.0), (-120.0, 760.0), (-60.0, 775.0))):
        c = np.array([x, GROUND + 30, z])
        for m, r in enumerate((19, 19, 12)):
            w.ring(c + UP * 27 * m, UP, r, 25, 8, 9, W.BLUE)
        w.plate(c + UP * 72, UP, X, (20, 9, 20), GOLD if q % 2 else RUBY)
    w.part = "dust bin"; c = np.array([110.0, GROUND + 40, 740.0])
    for m in range(3):
        w.ring(c + UP * 34 * m, UP, 50 + 3 * m, 31, 13, 14, JADE)
    w.ring(c + UP * 104, UP, 58, 14, 26, 14, GOLD); w.part = "cat"; h = c + UP * 220; f = W.unit(np.array([-0.35, 0.35, 0.87])); s = W.unit(np.cross(UP, f))
    for e in (-1, 1):
        w.plate(h + UP * 38 + s * 21 * e, f, UP, (20, 13, 28), RUBY); w.ring(h + f * 34 + s * 16 * e + UP * 6, W.unit(f + s * 0.3 * e), 11, 9, 8, 9, GOLD); w.rod([c + UP * 112 + s * 18 * e + f * 34, c + UP * 160 + s * 18 * e + f * 28], 14, 14, 44, RUBY, normal=f)
    w.ring(h + f * 36 - UP * 16, f, 10, 9, 8, 7, W.BLUE); orb(w, h, 32, 12, RUBY, 8)
    for m in range(3):
        w.ring(c + UP * (184 - 30 * m) - f * 8, UP, (26, 34, 38)[m], 28, 12, 10, RUBY)
    w.part = "star on a string"; r = np.random.default_rng(31)
    for q in range(16):
        x, z = r.uniform(-640, 640), r.uniform(-420, 420); y = r.uniform(600, 720)
        if 560 < math.sqrt(x * x + y * y + z * z) < 1000:
            c = np.array([x, y, z]); w.rod([c + UP * 40, c + UP * 100], 5, 5, 58, W.BLUE, normal=Z)
            for m in range(5):
                a = 1.2566 * m; d = np.array([math.sin(a), math.cos(a), 0]); w.plate(c + d * 24, Z, d, (17, 12, 32), GOLD if q % 3 else JADE)
    w.part = "street of stones"
    for i in range(-10, 11):
        for j in range(18):
            p = np.array([90.0 * i + (45 if j % 2 else 0), GROUND, 800.0 - 90 * j])
            if np.linalg.norm(p) < 1050:
                w.plate(p, UP, X, (84, 14, 84), W.BLUE if (i * 3 + j * 5) % 7 else (RUBY, JADE, GOLD)[(i + j) % 3])


def build(w):
    moon(w)
    street(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shut eye of the moon", "smile of the moon", "cheek of the moon", "moon", "singer", "moustache", "straw hat", "striped jacket", "sheet of music", "walrus", "tusk of the walrus", "whisker", "street lamp", "balcony", "lady at the balcony", "hair of the lady", "shawl", "rose", "row of houses", "lit window", "door", "sill of a window", "milk bottle", "dust bin", "cat", "star on a string", "street of stones")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Chimneytops", "cytoplasm": ("Homework", "streams"), "sky": "Lamplighters"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
