"""Bagshaw's, wet fish, in the High Street, at a quarter past ten."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "heeatsthestock"
SEED = 5608
NAME = "He Eats the Stock"
DESCRIPTION = "Mr Bagshaw has been ill since Monday and he has got somebody in. He came with a very good reference from an aquarium. The core is the ice, and it was covered at nine o'clock. There were forty herring and thirty mackerel and a turbot, all in rows with their heads the same way and a bit of parsley in between. There is a place there now where a row used to be. He is very smart. He has got the apron, and he has got the straw hat, and when a lady comes in he stands up straight and he looks at her with his head on one side. She says that she would like two nice herring. He turns round. There is a noise. He turns back, and there are not any herring, and there is a tail. The seal has come about the job as well. He has got a tie on. He says that he would only want paying in cod, and he has put a letter on the counter to say what he is like, and it is a bit damp."
ORIGIN = {
    "maker": "the penguin behind the counter",
    "today": "who has got a tail sticking out of his mouth",
    "needs": "a great round heap of ice with rows of fish on it, parsley, a place with no fish, a penguin with an apron and a straw hat, a fish tail in his beak, a lady with a hat and a basket, a seal with a tie, a counter with one sardine on a plate, a striped awning, lamps, hooks with fish, price cards, crabs in a tub, a cat and a floor of tiles",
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


def fish(w, c, d, o, k, t, belly, name):
    """A fish that lies on a surface: d is the way of its nose, o is out of the surface."""
    d = W.unit(d); o = W.unit(o - d * (o @ d)); s = np.cross(o, d); w.part = name
    for m in range(4):
        w.plate(c + d * (34 - 23 * m) * k, o, d, ((24, 36, 34, 20)[m] * k, 17 * k, 22 * k), t if m else belly)
    for e in (-1, 1):
        w.plate(c - d * 56 * k + s * 13 * e * k, o, W.unit(-d + s * 0.6 * e), (17 * k, 11, 30 * k), belly)
    w.plate(c + d * 34 * k + o * 11 * k + s * 4 * k, o, d, (8 * k, 7, 8 * k), W.BLUE if belly != W.BLUE else RUBY)


def ice(w):
    r = np.random.default_rng(5)
    for m in range(9):
        v = 1.02 - 0.235 * m; R = 506 * math.cos(v); n = max(4, int(2 * math.pi * R / 205)); y = 506 * math.sin(v)
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.sin(a) * math.cos(v), math.sin(v), math.cos(a) * math.cos(v)]); e = np.array([math.cos(a), 0, -math.sin(a)])
            if m in (4, 5) and abs(math.sin(a)) < 0.62 and math.cos(a) > 0:
                if q % 2 == 0:
                    w.part = "bones of a fish"
                    for j in range(5):
                        w.plate(d * 512 + e * (30 * j - 60), d, UP, (10, 9, 62 - 7 * abs(j - 1)), GOLD)
                    w.plate(d * 512, d, e, (10, 9, 140), GOLD)
                continue
            fish(w, d * 512, e, d, 1.62, (JADE, RUBY, GOLD)[m % 3], (GOLD, W.BLUE, RUBY)[m % 3], "fish on the ice"); w.part = "parsley"; a2 = a + math.pi / n; d2 = np.array([math.sin(a2) * math.cos(v - 0.115), math.sin(v - 0.115), math.cos(a2) * math.cos(v - 0.115)])
            for j in range(3):
                b = 2.094 * j; w.plate(d2 * 508 + (e * math.cos(b) + UP * math.sin(b)) * 13, W.unit(d2 + e * math.cos(b) * 0.5), e, (20, 10, 24), JADE)
    w.part = "ice"
    for q in range(330):
        y = 1 - 2 * (q + 0.5) / 330; a = q * 2.399963; h = math.sqrt(1 - y * y); d = np.array([math.cos(a) * h, y, math.sin(a) * h]); x = W.unit(np.cross(d, UP + 0.01 * X)); w.plate(d * 482, W.unit(d + x * r.uniform(-0.16, 0.16)), W.unit(x * math.cos(q) + np.cross(d, x) * math.sin(q)), (70, 14, 70), W.BLUE)
    w.part = "rim of the ice tub"
    for m in range(3):
        w.ring(UP * (-438 - 44 * m), UP, 470 - 60 * m + 90 * (m == 0), 40, 26, 40, RUBY if m % 2 else GOLD)


def shop(w):
    w.part = "face of the penguin"; h = np.array([330.0, -110.0, 640.0]); k = 1.35; f = W.unit(np.array([-0.40, 0.14, 0.90])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.ring(h + (s * 26 * e + u * 14 + f * 50) * k, W.unit(f + s * 0.35 * e), 15 * k, 15, 12 * k, 10, W.BLUE); w.plate(h + (s * 26 * e + u * 14 + f * 58) * k, W.unit(f + s * 0.35 * e), u, (12 * k, 10, 13 * k), JADE)
    w.part = "beak"; b = h + (f * 62 - u * 12) * k; w.ring(b, f, 17 * k, 24 * k, 12 * k, 8, GOLD); w.part = "tail of the last herring"
    for m in range(3):
        w.plate(b + f * (26 + 26 * m) * k + s * 8 * m, W.unit(s * 0.6 + f * 0.8), u, ((22, 14, 10)[m] * k, 13, 24 * k), JADE) if m < 1 else None
    w.plate(b + f * 38 * k + u * 4, f, u, (17 * k, 18, 24 * k), JADE)
    for e in (-1, 1):
        w.plate(b + f * 48 * k + s * 15 * e * k - u * 17 * k, f, W.unit(-u + s * 0.8 * e), (15 * k, 10, 32 * k), JADE)
    w.part = "head of the penguin"; orb(w, h, 54 * k, 30, RUBY, 13); w.part = "straw hat"; w.ring(h + u * 46 * k - f * 4, u, 66 * k, 12, 34 * k, 18, GOLD); w.ring(h + u * 66 * k - f * 4, u, 42 * k, 32 * k, 14, 13, GOLD); w.ring(h + u * 55 * k - f * 4, u, 48 * k, 14, 9, 13, W.BLUE); w.plate(h + u * 84 * k - f * 4, u, f, (66 * k, 12, 66 * k), GOLD); w.part = "apron of the penguin"; fl = W.unit(np.array([f[0], 0, f[2]]))
    for m in range(7):
        r = (60, 78, 88, 94, 98, 98, 94)[m] * k
        for i in range(-2, 3):
            a = 0.36 * i; o = fl * math.cos(a) + s * math.sin(a); w.plate(h - UP * (72 + 37 * m) * k + o * (r + 16), o, UP, (r * 0.35, 12, 35 * k), (JADE if i % 2 == 0 else W.BLUE) if m > 1 else W.BLUE)
    w.part = "body of the penguin"
    for m in range(7):
        w.ring(h - UP * (72 + 37 * m) * k, UP, (56, 76, 86, 92, 96, 96, 92)[m] * k, 35 * k, 16, 19, RUBY)
    w.part = "flipper of the penguin"
    for e in (-1, 1):
        P = [h + s * 84 * k * e - UP * 100 * k, h + s * 124 * k * e - UP * 150 * k + f * 10, h + s * (142 if e < 0 else 136) * k * e - UP * 216 * k + f * 30, h + s * 140 * k * e - UP * 270 * k + f * 40]
        for m in range(3):
            v = W.unit(P[m + 1] - P[m]); w.plate((P[m] + P[m + 1]) / 2, W.unit(np.cross(v, f)), v, ((62, 58, 42)[m] * k, 18, np.linalg.norm(P[m + 1] - P[m]) - 2), RUBY)
    w.part = "foot of the penguin"
    for e in (-1, 1):
        w.plate(np.array([h[0], GROUND + 22, h[2]]) + s * 50 * e + fl * 84, UP, fl, (64, 16, 80), GOLD)
    w.part = "lady with a basket"; h = np.array([-345.0, -170.0, 630.0]); f, s, u = look(w, h, (0.46, 0.16, 0.87), 1.12, GOLD, JADE, "o"); w.part = "hat of the lady"; brim(w, h, u, f, 1.12, W.BLUE, RUBY, 66, 10, 2); orb(w, h + u * 88 + s * 34 + f * 10, 22, 9, GOLD, 9); w.part = "lady with a basket"; coat(w, h, 1.12, 9, JADE, (46, 66, 74, 76, 78, 84, 90, 96, 100), GOLD); g = arm(w, h, s, 1, f, 1.12, (102, -130, 24), (72, -150, 104), JADE); arm(w, h, s, -1, f, 1.12, (102, -130, 24), (72, -160, 96), JADE); w.part = "basket"; p = h - UP * 232 + f * 124 + s * 20
    for m in range(2):
        w.ring(p + UP * 32 * m, UP, 56 + 8 * m, 30, 13, 14, RUBY if m else GOLD)
    w.rod(W.resample([p + s * 60 + UP * 40, p + s * 34 + UP * 104, p - s * 34 + UP * 104, p - s * 60 + UP * 40], 44), 11, 11, 42, GOLD, normal=f)
    w.part = "seal"; h = np.array([-700.0, -150.0, 400.0]); f = W.unit(np.array([0.58, 0.12, 0.80])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); k = 1.2
    for e in (-1, 1):
        w.part = "face of the seal"; w.plate(h + (s * 24 * e + u * 16 + f * 50) * k, W.unit(f + s * 0.4 * e), u, (19 * k, 14, 22 * k), RUBY); orb(w, h + (s * 14 * e - u * 16 + f * 52) * k, 18 * k, 7, GOLD, 9)
        for m in (-1, 0, 1):
            w.plate(h + (s * (46 + 6 * m) * e - u * (16 + 14 * m) + f * 58) * k, f, W.unit(s * e - u * 0.3 * m), (6, 6, 46), RUBY)
    w.plate(h + (f * 72 - u * 4) * k, f, s, (15 * k, 13, 20 * k), JADE); w.part = "seal"; orb(w, h, 50 * k, 24, W.BLUE, 13)
    for m in range(8):
        t = m / 7.0; w.ring(h - UP * (66 + 43 * m) * k - f * 26 * t * t, W.unit(UP + f * 0.15), (50, 66, 80, 90, 96, 96, 90, 78)[m] * k, 41 * k, 17, 16, W.BLUE)
    fl = W.unit(np.array([f[0], 0, f[2]])); w.part = "tie of the seal"; w.plate(h - UP * 84 * k + fl * 88, fl, UP, (28, 16, 28), GOLD)
    for m in range(4):
        w.plate(h - UP * (112 + 34 * m) * k + fl * (96 + 7 * m) * k, fl, UP, (26 + 6 * m, 12, 38), RUBY if m % 2 else GOLD)
    w.part = "seal"
    for e in (-1, 1):
        w.rod([h + (s * 84 * e - UP * 150) * k, h + (s * 124 * e - UP * 190 + f * 30) * k, h + (s * 96 * e - UP * 220 + f * 92) * k], 46, 20, 66, W.BLUE, normal=f)
    w.part = "counter"; c = np.array([0.0, -430.0, 740.0])
    for i in (-1, 0, 1):
        w.plate(c + X * 92 * i, UP, Z, (89, 20, 150), W.BLUE)
        for m in range(2):
            w.plate(c + X * 92 * i - UP * (44 + 62 * m) + Z * 60, Z, UP, (88, 14, 58), JADE if (i + m) % 2 else GOLD)
    w.part = "plate with one sardine"; w.ring(c + UP * 22, UP, 62, 11, 34, 16, GOLD); w.plate(c + UP * 20, UP, X, (70, 9, 70), GOLD); fish(w, c + UP * 38, W.unit(X + Z * 0.3), UP, 0.95, RUBY, JADE, "plate with one sardine"); w.part = "striped awning"
    for i in range(-9, 10):
        for j in range(3):
            p = np.array([92.0 * i, 720.0 - 34 * j, 170.0 + 92 * j]); 
            if np.linalg.norm(p) < 1035: w.plate(p, W.unit(UP + Z * 0.36), W.unit(Z - UP * 0.36), (89, 13, 95), RUBY if i % 2 else W.BLUE)
        p = np.array([92.0 * i, 606.0, 408.0])
        if np.linalg.norm(p) < 1035: w.plate(p, Z, UP, (84, 12, 58), RUBY if i % 2 else W.BLUE)
    for e in (-1, 1):
        for j in range(8):
            z = 330.0 - 128 * j; p = np.array([900.0 * e, 330.0, z])
            if np.linalg.norm(p) < 1010:
                w.part = "rail with hooks"; w.plate(p, UP, Z, (24, 24, 125), JADE); w.rod([p - UP * 14, p - UP * 52], 9, 9, 36, W.BLUE, normal=X); fish(w, p - UP * 136, UP, W.unit(np.array([-e, 0, 0.5])), 1.45, (GOLD, RUBY, W.BLUE)[j % 3], (RUBY, GOLD, JADE)[j % 3], "fish on a hook"); w.part = "price card"
                q = np.array([890.0 * e, 60.0, z]); w.plate(q, W.unit(np.array([-e, 0, 0.6])), UP, (76, 9, 56), W.BLUE); w.plate(q + W.unit(np.array([-e, 0, 0.6])) * 10, W.unit(np.array([-e, 0, 0.6])), UP, (12, 7, 34), RUBY)
        for j in range(5):
            w.part = "tub of crabs"; p = np.array([850.0 * e, -420.0, 170.0 - 200 * j])
            if np.linalg.norm(p) < 1000 and not (e < 0 and j == 0):
                for m in range(3):
                    w.ring(p + UP * (-126 + 46 * m), UP, 62 + 9 * m, 42, 15, 13, GOLD if m % 2 else JADE)
                w.part = "crab"; g = p + UP * 26; w.plate(g, UP, Z, (56, 24, 78), RUBY)
                for q in (-1, 1):
                    w.rod([g + Z * 40 * q, g + Z * 72 * q + UP * 26, g + Z * 46 * q + UP * 58], 14, 13, 38, RUBY, normal=X); w.plate(g + Z * 15 * q + UP * 26, UP, X, (10, 24, 10), W.BLUE)
    w.part = "cat"; h = np.array([150.0, -520.0, 850.0]); h = np.array([-150.0, -505.0, 820.0]); f = W.unit(np.array([0.4, 0.55, -0.2])); s = W.unit(np.cross(UP, f)); orb(w, h, 34, 14, GOLD, 10)
    for e in (-1, 1): w.plate(h + UP * 36 + s * 20 * e, Z, W.unit(UP + s * 0.35 * e), (20, 12, 27), GOLD)
    for m in range(2): w.ring(h - UP * (42 + 30 * m) + Z * 10, UP, 34 + 6 * m, 28, 14, 10, GOLD if m else RUBY)
    w.part = "floor of tiles"
    for i in range(-8, 9):
        for j in range(15):
            p = np.array([i * 112.0, GROUND - 8, 830.0 - 112 * j])
            if np.linalg.norm(p) < 1050:
                w.plate(p, UP, X, (107, 14, 107), (JADE if j < 9 else GOLD) if (i + j) % 2 else W.BLUE)


def build(w):
    ice(w)
    shop(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "fish on the ice", "bones of a fish", "parsley", "ice", "rim of the ice tub", "face of the penguin", "beak", "tail of the last herring", "head of the penguin", "straw hat", "apron of the penguin", "body of the penguin", "flipper of the penguin", "foot of the penguin", "lady with a basket", "hat of the lady", "basket", "seal", "face of the seal", "tie of the seal", "counter", "plate with one sardine", "striped awning", "rail with hooks", "fish on a hook", "price card", "tub of crabs", "crab", "cat", "floor of tiles")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Reels", "membrane": "Fishingvillage", "cytoplasm": ("Snowflake", "even"), "sky": "Frost"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Pelican", "element": "Mass", "count": 3},
    {"species": "Osprey", "element": "Time", "count": 4},
    {"species": "Otter", "element": "Charge", "count": 3},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
