"""The ballroom of a castle where the electricity was cut off in nineteen fifty eight."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "theycomeonwhen"
SEED = 5621
NAME = "They Come On When You Clap"
DESCRIPTION = "The core is the great chandelier. It has got a place for a candle on every arm, and there is a bat hanging from every one of them, each with a very small lamp, and they come on when the count claps. He pays them in cherries. Eleven of them are trainees. When there is a draught they all sway the same way, and the light goes round the walls like water, and the guests say that you do not get that with the modern sort. Nobody has told them. He dances every night with his wife, who has been a portrait since the summer, because of something that a painter did, and he carries her round very carefully, frame and all, and she tells him when he is going to hit the piano. The bats turn themselves down a little for the slow ones. Nobody taught them that."
ORIGIN = {
    "maker": "the count",
    "today": "who dances with a portrait",
    "needs": "a chandelier with three rings of curling arms and strings of glass drops, forty bats who hang from it with a lamp each, a count in a cloak with a high collar, his wife in a gold picture frame, a bowl of cherries, tall windows with a night outside, pillars, curtains and a polished floor in squares",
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


def bat(w, c, k, t, out):
    """A bat that hangs head down from c, with a lamp."""
    out = W.unit(np.array([out[0], 0, out[2]])); s = np.cross(UP, out); w.part = "lamp of a bat"; o = c - UP * 118 * k; w.ring(o, UP, 17 * k, 24 * k, 9, 8, GOLD); w.ring(o + UP * 18 * k, UP, 9 * k, 10 * k, 8, 6, W.BLUE); w.part = "bat"
    w.ring(c - UP * 78 * k, UP, 17 * k, 24 * k, 13, 8, t)
    for e in (-1, 1): w.plate(c - UP * 96 * k + s * 12 * e * k, out, W.unit(-UP + s * 0.4 * e), (11 * k, 9, 21 * k), t)
    w.ring(c - UP * 44 * k, UP, 18 * k, 38 * k, 13, 8, t); w.part = "wing of a bat"
    for e in (-1, 1):
        for m in range(3): w.plate(c - UP * (28 + 15 * m) * k + s * e * (32 + 17 * m) * k, W.unit(out + s * 0.3 * e), W.unit(-UP + s * e * 0.25), (17 * k, 9, (62 - 9 * m) * k), RUBY if t != RUBY else JADE)


def chandelier(w):
    w.part = "arm of the chandelier"; H = []
    for k, (R, y, n) in enumerate(((610, -330, 18), (720, 0, 16), (560, 380, 10))):
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; d = np.array([math.sin(a), 0, math.cos(a)])
            if d[2] > 0.80 and k < 2: continue
            r0 = 520 * math.sqrt(max(0.05, 1 - ((y + 60) / 520) ** 2)); P = [d * (r0 + (R - r0) * t) + UP * (y + 40 - 95 * math.sin(math.pi * t) + 38 * t * t) for t in np.linspace(0, 1, 8)]
            w.rod(P, 19, 15, 34, GOLD, normal=np.cross(UP, d)); c = P[-1]; w.ring(c + UP * 12, UP, 30, 13, 17, 11, GOLD); w.ring(c + UP * 34, UP, 12, 32, 9, 7, W.BLUE); H.append((c, d, k))
    for q, (c, d, k) in enumerate(H): bat(w, c - UP * 14, 1.12, (JADE, JADE, RUBY)[q % 3], d)
    w.part = "string of glass drops"
    for q in range(24):
        a = 2 * math.pi * q / 24; d = np.array([math.sin(a), 0, math.cos(a)])
        for v in np.linspace(0.30, 2.62, 19):
            c = (d * math.sin(v) + UP * math.cos(v)) * 506; n = W.unit(c); t = W.unit(d * math.cos(v) - UP * math.sin(v)); w.plate(c, n, W.unit(t + np.cross(n, t) * 0.9), (25, 13, 25), W.BLUE if q % 2 else JADE)
    w.part = "hoop of the chandelier"
    for v in (0.28, 0.95, 1.62, 2.28): w.ring(UP * 520 * math.cos(v), UP, 520 * math.sin(v) + 6, 24, 16, max(14, int(520 * math.sin(v) / 9)), GOLD)
    w.part = "stem of the chandelier"
    for m, r in enumerate((66, 44, 58, 34, 34, 34, 34)): w.ring(UP * (545 + 62 * m), UP, r, 56, 18, 11, GOLD)
    w.ring(-UP * 540, UP, 60, 36, 22, 13, GOLD); w.ring(-UP * 572, UP, 26, 26, 18, 8, RUBY)


def dancers(w):
    h = np.array([345.0, -165.0, 650.0]); f, s, u = look(w, h, (-0.36, 0.12, 0.93), 1.35, W.BLUE, JADE, "smile"); w.part = "hair of the count"
    for e in (-1, 0, 1): w.plate(h + (u * (44 - 6 * abs(e)) + f * (16 - 0 * e) + s * 24 * e) * 1.35, W.unit(u + f * 0.7), s, (34, 16, 34), RUBY)
    w.ring(h + u * 46 - f * 18, u, 50, 26, 18, 13, RUBY); w.part = "tooth of the count"
    for e in (-1, 1): w.plate(h + (f * 53 + s * 11 * e - u * 36) * 1.35, f, u, (7, 9, 17), GOLD)
    w.part = "collar of the cloak"
    for q in range(-5, 6):
        if abs(q) < 2: continue
        a = math.pi * 0.5 * q / 3.2 ; d = -f * math.cos(math.pi - a) * 1.0; b = math.pi * (1 - (5 - abs(q)) * 0.17) ; d = f * math.cos(b) + s * math.sin(b) * (1 if q > 0 else -1)
        for m in range(3): w.plate(h - UP * (92 - 50 * m) + d * (84 + 11 * m), W.unit(d - UP * 0.2), UP, (44, 13, 52), RUBY)
    w.part = "count"; coat(w, h, 1.35, 8, JADE, (40, 60, 72, 80, 86, 92, 98, 102), W.BLUE); g = arm(w, h, s, -1, f, 1.35, (104, -104, 24), (128, -96, 40), JADE)
    c = np.array([-330.0, -215.0, 690.0]); n = W.unit(np.array([0.30, 0.10, 0.95])); g = W.unit(UP + X * 0.16); g = W.unit(g - n * (g @ n)); s = np.cross(g, n); w.part = "frame of the portrait"
    for e in (-1, 1):
        for m in range(-3, 4): w.plate(c + s * 132 * e + g * 54 * m + n * 6, n, g, (36, 30, 52), GOLD)
        for m in range(-2, 3): w.plate(c + g * 190 * e + s * 58 * m + n * 6, n, s, (36, 30, 56), GOLD)
        for i in (-1, 1): w.ring(c + s * 134 * e + g * 190 * i + n * 18, n, 24, 24, 20, 10, GOLD)
    h = c + g * 40 + n * 24; f, s2, u = look(w, h, n + UP * 0.05, 1.15, GOLD, JADE, "smile"); w.part = "hair of the countess"
    for m in range(9): a = math.pi * (0.02 + 0.96 * m / 8); w.ring(h + (s * math.cos(a) * 56 + g * math.sin(a) * 60) - n * 10, n, 17, 20, 17, 8, RUBY)
    w.part = "countess in the portrait"
    for m in range(3):
        for q in range(-2 - (m > 0), 3 + (m > 0)): w.plate(c - g * (52 + 44 * m) + s * 32 * q + n * 10, n, g, (30, 14, 42), RUBY if m else W.BLUE)
    w.part = "back of the portrait"
    for m in range(-3, 4):
        for q in range(-2, 3): w.plate(c + g * 52 * m + s * 46 * q - n * 12, n, g, (44, 10, 50), JADE)
    w.part = "bowl of cherries"; o = np.array([0.0, GROUND + 40, 760.0]); w.ring(o - UP * 12, UP, 42, 26, 16, 12, GOLD); w.ring(o + UP * 16, UP, 74, 28, 17, 17, GOLD)
    for q in range(11): a = 2.4 * q; r2 = 15 * math.sqrt(q); w.ring(o + UP * (44 - 0.12 * r2 * 1.6) + X * r2 * math.cos(a) + Z * r2 * math.sin(a), UP, 9, 19, 12, 7, RUBY)


def ballroom(w):
    for q, p, n in back(950.0, 9, 0.96, 2.04):
        s = np.cross(UP, n); w.part = "tall window"
        for e in (-1, 1): w.plate(p - UP * 40 + s * 98 * e + n * 16, n, UP, (24, 34, 760), GOLD) if False else [w.plate(p + UP * (-400 + 100 * m) + s * 98 * e + n * 16, n, UP, (24, 34, 97), GOLD) for m in range(8)]
        for m in range(9): a = math.pi * m / 8; w.plate(p + UP * (355 + 96 * math.sin(a)) + s * 98 * math.cos(a) + n * 16, n, W.unit(-s * math.sin(a) + UP * math.cos(a)), (24, 34, 36), GOLD)
        for m in range(7): w.plate(p + UP * (-400 + 122 * m) + n * 8, n, s, (11, 12, 170), W.BLUE)
        w.part = "night outside"
        for m in range(7):
            for e in (-1, 1): w.plate(p + UP * (-339 + 122 * m) + s * 42 * e, n, UP, (76, 9, 104), JADE if (m + q) % 5 else W.BLUE)
    w.part = "pillar of the ballroom"
    for q, p, n in back(905.0, 10, 0.902, 2.098):
        for m in range(9):
            if np.linalg.norm(p + UP * (-520 + 110 * m)) < 1010: w.ring(p + UP * (-520 + 110 * m), UP, 40 if m not in (0, 8) else 56, 104, 17, 11, W.BLUE if m % 8 else GOLD)
    w.part = "polished floor"
    for i in range(-9, 10):
        for j in range(-9, 10):
            c = np.array([(i + j) * 78.0, GROUND - 8, (i - j) * 78.0])
            if np.linalg.norm(c) < 1040: w.plate(c, UP, W.unit(X + Z), (105, 13, 105), RUBY if i % 2 else W.BLUE if j % 2 else JADE)


def build(w):
    chandelier(w)
    dancers(w)
    ballroom(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hoop of the chandelier", "string of glass drops", "arm of the chandelier", "stem of the chandelier", "lamp of a bat", "bat", "wing of a bat", "hair of the count", "tooth of the count", "count", "collar of the cloak", "frame of the portrait", "hair of the countess", "countess in the portrait", "back of the portrait", "bowl of cherries", "tall window", "night outside", "pillar of the ballroom", "polished floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Balconyscene", "membrane": "Hydrodam", "cytoplasm": ("Cherries", "rings"), "sky": "Vigil"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Dragonfly", "element": "Space", "count": 4},
]
HIVES = []
