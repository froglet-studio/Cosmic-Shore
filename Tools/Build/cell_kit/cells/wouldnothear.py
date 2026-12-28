"""The bridge at the top of the pass, since about the end of March."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "wouldnothear"
SEED = 5600
NAME = "I Would Not Hear of It"
DESCRIPTION = "It is only wide enough for one. They came to it at the same time, from the two sides, and each of them stopped, and said after you. The core is the sun, which has gone down between the cliffs every evening since then, right behind them. No, said the other one, please. They have both got very nice manners and they were both brought up by the same sort of aunt. By the second week there were eleven waiting on the left, and a bear with a piano. The ones on the right have put up an awning. Somebody is doing soup. There has been a wedding, between a badger and a badger from the other side, and they threw the ring across. Letters go over by crow. The two goats have not moved except to bow. In June the first one did lift a foot, and so did the other one, at the very same moment, and they both begged pardon, and took it back. You go, they say. No, honestly. I am not in any hurry at all."
ORIGIN = {
    "maker": "the two goats",
    "today": "who are not in any hurry",
    "needs": "a sun with rays between two cliffs, a narrow bridge of planks and ropes, two goats with beards, horns and hats in their hands who bow, a bear with a piano, a queue of animals with cases on each side, an awning, a crow with a letter, ledges, pines on the cliffs and a river a long way down",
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


DECK = -330.0


def sun(w):
    w.part = "ray of the sun"
    for q in range(24):
        a = 2 * math.pi * (q + 0.5) / 24; d = np.array([math.cos(a), math.sin(a), 0]); L = 170 if q % 2 else 96
        for m in range(3 if q % 2 else 2):
            w.plate(d * (540 + 56 * m) - Z * 40, Z, d, (62 - 17 * m, 16, 52), GOLD if q % 2 else RUBY)
    w.part = "sun"
    for m in range(1, 17):
        v = m * math.pi / 17; r = 482 * math.sin(v); n = max(6, int(2 * math.pi * r / 90))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.sin(v), math.sin(a) * math.sin(v), math.cos(v)]); w.plate(d * 482, d, np.array([-math.sin(a), math.cos(a), 0]), (86, 13, 2 * math.pi * r / n - 5), RUBY if m in (3, 6) else GOLD)


def goat(w, c, side, coat_t, band):
    """A goat on its back legs that bows towards the other one; side +1 stands on the left of the screen."""
    d = X * -side; s = Z; h = c + UP * 318 + d * 64 + Z * 6; f = W.unit(d * 0.72 - UP * 0.10 + Z * 0.68); v = W.unit(np.cross(UP, f)); u = np.cross(f, v); w.part = "goat"
    for e in (-1, 1):
        w.ring(h + f * 34 + v * 26 * e + u * 20, W.unit(f + v * 0.7 * e), 14, 11, 10, 10, W.BLUE); w.plate(h + f * 38 + v * 29 * e + u * 20, W.unit(f + v * 0.7 * e), v, (8, 11, 20), RUBY); w.part = "horn"; w.rod(W.resample([h + u * 44 + v * 20 * e, h + u * 96 + v * 34 * e - f * 20, h + u * 122 + v * 52 * e - f * 76, h + u * 96 + v * 66 * e - f * 120], 26), 24, 22, 28, RUBY, normal=v, taper=lambda t: 1.0 - 0.6 * t); w.part = "ear of a goat"
        for m in range(2):
            w.plate(h + v * (58 + 30 * m) * e + u * (14 - 12 * m) - f * 8, f, v, (30 - 9 * m, 12, 32), coat_t)
    w.part = "goat"
    for m in range(4):
        w.ring(h + f * (52 + 24 * m) - u * (6 + 7 * m), f, (36, 31, 27, 21)[m], 23, 13, 10, coat_t if m < 3 else GOLD if coat_t != GOLD else RUBY)
    w.part = "beard"
    for m in range(4):
        w.plate(h + f * (104 - 4 * m) - u * (62 + 26 * m), f, u, (40 - 9 * m, 14, 25), W.BLUE if coat_t != W.BLUE else GOLD)
    w.part = "goat"; orb(w, h, 48, 18, coat_t, 11); w.ring(h - UP * 66 - d * 26, W.unit(UP + d * 0.5), 42, 34, 16, 12, W.BLUE if coat_t != W.BLUE else JADE); w.part = "waistcoat"
    for m in range(5):
        t = m / 4.0; w.ring(c + UP * (214 - 33 * m) + d * (22 - 22 * t), W.unit(UP + d * 0.4 * (1 - t)), (56, 64, 68, 68, 62)[m], 32, 17, 14, band)
    w.part = "goat"
    for e in (-1, 1):
        w.rod([c + UP * 74 + s * 30 * e, c + UP * 40 + s * 32 * e - d * 14, c + UP * 14 + s * 32 * e], 32, 28, 36, coat_t, normal=d); w.plate(c + UP * 8 + s * 32 * e + d * 8, UP, d, (30, 14, 42), RUBY if coat_t != RUBY else W.BLUE)
    g = c + UP * 116 + d * 140 + Z * 40; w.rod([c + UP * 206 + s * 60 + d * 18, c + UP * 140 + s * 92 + d * 60, g], 27, 25, 52, band, normal=UP); g2 = c + UP * 150 - d * 40 + Z * 104; w.rod([c + UP * 206 - s * 60 + d * 18, c + UP * 150 - s * 86 + d * 60, c + UP * 130 - s * 40 + d * 112], 27, 25, 52, band, normal=UP); w.part = "hat in the hand"; k = W.unit(UP * 0.5 + d * 0.8); w.ring(g + d * 24 - UP * 12, k, 46, 11, 24, 13, JADE if band != JADE else GOLD); w.ring(g + d * 40 - UP * 2, k, 26, 32, 13, 9, JADE if band != JADE else GOLD)


def beast(w, c, f, k, t, ears, muzzle, cloth, case=None):
    """Somebody in the queue: a head with ears and a muzzle, a coat, and a case beside the feet."""
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); h = c + UP * 290 * k; w.part = "somebody in the queue"
    for e in (-1, 1):
        w.ring(h + (f * 42 + s * 20 * e + u * 12) * k, W.unit(f + s * 0.3 * e), 12 * k, 10, 9, 9, GOLD if t != GOLD else JADE); w.plate(h + (f * 44 + s * 20 * e + u * 12) * k, W.unit(f + s * 0.3 * e), u, (9, 10, 9), RUBY if t != RUBY else W.BLUE)
        if ears == "long":
            w.rod([h + (u * 42 + s * 20 * e) * k, h + (u * 90 + s * 26 * e) * k, h + (u * 138 + s * 34 * e) * k], 24 * k, 14, 46 * k, t, normal=f)
        elif ears == "round":
            w.ring(h + (u * 46 + s * 36 * e) * k, f, 16 * k, 14, 12, 9, t)
        else:
            w.plate(h + (u * 52 + s * 26 * e) * k, f, u, (28 * k, 13, 34 * k), t)
    for m in range(muzzle):
        w.ring(h + (f * (50 + 22 * m) - u * 12) * k, f, (24 - 4 * m) * k, 21 * k, 12, 9, W.BLUE if t != W.BLUE else GOLD)
    w.plate(h + (f * (56 + 22 * muzzle) - u * 6) * k, f, u, (16, 12, 16), RUBY if t != RUBY else JADE); orb(w, h, 44 * k, 17, t, 10)
    for m in range(6):
        w.ring(h - UP * (64 + 36 * m) * k, UP, (46, 60, 64, 66, 68, 70)[m] * k, 33 * k, 16, 13, cloth if m else t)
    if case is not None:
        w.part = "suit case"; p = c + s * 104 * k + UP * 52
        for i in (-1, 1):
            for j in (-1, 1):
                w.plate(p + s * 34 * i + UP * 28 * j, f, UP, (64, 44, 52), case)
        w.ring(p + UP * 68, f, 17, 10, 9, 8, W.BLUE)


def cliff_side(w):
    goat(w, np.array([172.0, DECK + 14, 610.0]), 1, W.BLUE, RUBY); goat(w, np.array([-172.0, DECK + 14, 610.0]), -1, GOLD, JADE); w.part = "plank of the bridge"
    for q in range(-9, 10):
        x = 46.0 * q; w.plate(np.array([x, DECK - 26 * (1 - (x / 420) ** 2) + 10, 610.0]), W.unit(np.array([-52 * x / 420 ** 2, 1, 0])), Z, (39, 14, 170), GOLD if q % 3 else RUBY)
    w.part = "rope of the bridge"
    for z in (520.0, 700.0):
        for q in range(12):
            x = -418 + 76.0 * q; w.plate(np.array([x, DECK + 88 - 34 * (1 - (x / 430) ** 2), z]), Z, X, (12, 12, 72), W.BLUE)
            w.plate(np.array([x, DECK + 40 - 30 * (1 - (x / 430) ** 2), z]), Z, UP, (8, 8, 84), W.BLUE)
    w.part = "ledge"
    for e in (-1, 1):
        for i in range(5):
            for j in range(9):
                p = np.array([(496.0 + 104 * i) * e, DECK - 4 + 7 * ((i + j) % 2), 690.0 - 116 * j])
                if 520 < np.linalg.norm(p) < 1050 and np.linalg.norm(p[[0, 2]]) > 480:
                    w.plate(p, W.unit(np.array([0.05 * (i % 2), 1, 0.05 * (j % 2)])), Z, (100, 22, 111), JADE if (i + j) % 3 else W.BLUE)
        for m in range(3):
            for j in range(9):
                p = np.array([(452.0 + 26 * m + 12 * (j % 2)) * e, DECK - 74 - 88.0 * m, 690.0 - 116 * j])
                if 520 < np.linalg.norm(p) < 1050:
                    w.plate(p, W.unit(np.array([-e, 0.25, 0.12 * (-1) ** j])), Z, (84, 20, 111), W.BLUE if (j + m) % 3 else RUBY)
        for m in range(9):
            for j in range(9):
                p = np.array([(930.0 - 16 * (m % 3) + 14 * (j % 2)) * e, DECK + 60 + 92.0 * m, 420.0 - 118 * j])
                if np.linalg.norm(p) < 1058:
                    w.plate(p, W.unit(np.array([-e, 0.16 * (-1) ** m, 0.2 * (-1) ** j])), UP, (112, 20, 88), W.BLUE if (j * 2 + m) % 5 else (RUBY, JADE)[m % 2])
    Q = ((0.35, -650.0, 430.0, 1.0, RUBY, "round", 2, JADE, GOLD), (0.45, -780.0, 230.0, 1.05, W.BLUE, "long", 0, RUBY, JADE), (0.45, -800.0, 20.0, 1.05, GOLD, "sharp", 2, W.BLUE, RUBY), (0.45, -760.0, -200.0, 1.05, JADE, "long", 1, GOLD, None), (0.4, -680.0, -400.0, 1.1, RUBY, "round", 1, W.BLUE, None), (-0.45, 800.0, 40.0, 1.05, W.BLUE, "sharp", 1, RUBY, GOLD), (-0.45, 780.0, -180.0, 1.05, RUBY, "long", 1, JADE, None), (-0.4, 690.0, -400.0, 1.1, GOLD, "round", 2, RUBY, None))
    for fx, x, z, k, t, ears, mz, cl, cs in Q:
        beast(w, np.array([x, DECK + 14, z]), (fx, 0.06, 0.88), k, t, ears, mz, cl, cs)
    beast(w, np.array([590.0, DECK + 14, 440.0]), (-0.42, 0.12, 0.90), 1.3, GOLD, "round", 2, GOLD); w.part = "piano"; p = np.array([800.0, DECK + 130, 285.0]); n = W.unit(np.array([-0.62, 0, 0.78])); s = W.unit(np.cross(UP, n))
    for i in range(-1, 2):
        for m in range(3):
            w.plate(p + s * 84 * i + UP * (84 * m - 74), n, UP, (81, 60, 81), RUBY)
        w.plate(p + s * 84 * i + n * 60 + UP * 14, UP, s, (56, 16, 81), GOLD)
    for i in range(-6, 7):
        w.plate(p + s * 19 * i + n * 62 + UP * 28, UP, n, (16, 11, 48), W.BLUE if i % 3 else JADE)
    w.part = "crow with a letter"; c = np.array([390.0, 330.0, 420.0]); d = W.unit(np.array([-0.9, 0.1, 0.35])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s)
    for m in range(4):
        w.ring(c + d * (40 - 30 * m), d, (20, 28, 27, 17)[m], 27, 12, 9, RUBY)
    orb(w, c + d * 74 + u * 12, 23, 9, RUBY, 8); w.plate(c + d * 106 + u * 8, u, d, (15, 13, 38), GOLD)
    for e in (-1, 1):
        for m in range(4):
            w.plate(c + s * (44 + 36 * m) * e + u * (16 + 18 * m) - d * 8 * m, W.unit(u - s * 0.4 * e), d, (34, 10, 84 - 14 * m), RUBY)
    w.plate(c + d * 122 - u * 28, W.unit(Z + UP * 0.2), X, (52, 9, 74), W.BLUE); w.plate(c + d * 122 - u * 28 + Z * 11, W.unit(Z + UP * 0.2), X, (15, 8, 15), GOLD); w.part = "awning"
    for i in range(-2, 3):
        for m in range(2):
            w.plate(np.array([(700.0 + 70 * m), DECK + 400 - 36 * m, -640.0 + 0 * i]) + np.array([-520.0 + 0, 0, 0]) * 0 + X * 0 + Z * 78 * i, W.unit(np.array([0.45, 1, 0])), Z, (76, 12, 74), RUBY if i % 2 else W.BLUE)
    w.part = "pine on the cliff"
    for x, z, y in ((-700.0, -560.0, 200.0), (690.0, -590.0, 260.0), (-860.0, 250.0, 470.0), (850.0, 230.0, 480.0), (-830.0, -260.0, 500.0), (830.0, -280.0, 500.0)):
        w.rod([np.array([x, y - 60, z]), np.array([x, y, z])], 22, 22, 56, GOLD, normal=Z)
        for m in range(5):
            p = np.array([x, y + 26 + 42 * m, z])
            if np.linalg.norm(p) < 1040:
                w.ring(p, UP, 74 - 14 * m, 38, 24, 12 - 2 * m, JADE)
    w.part = "river a long way down"
    for q in range(16):
        z = 640.0 - 92 * q
        for i in range(-2, 3):
            p = np.array([82.0 * i + 90 * math.sin(q * 0.55), -690.0 - 14 * ((q + i) % 2), z])
            if 560 < np.linalg.norm(p) < 1050:
                w.plate(p, W.unit(np.array([0.08 * (-1) ** i, 1, 0.12 * (-1) ** q])), Z, (77, 12, 88), W.BLUE if (q + i) % 3 == 0 else JADE)


def build(w):
    sun(w)
    cliff_side(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ray of the sun", "sun", "goat", "horn", "ear of a goat", "beard", "waistcoat", "hat in the hand", "plank of the bridge", "rope of the bridge", "ledge", "somebody in the queue", "suit case", "piano", "crow with a letter", "awning", "pine on the cliff", "river a long way down")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Antlers", "membrane": "Pines", "cytoplasm": ("Feather", "streams"), "sky": "Heardaboutyou"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Osprey", "element": "Mass", "count": 4},
    {"species": "Goose", "element": "Time", "count": 4},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
