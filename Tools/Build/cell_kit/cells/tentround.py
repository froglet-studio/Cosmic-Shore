"""The produce tent at Nether Slocombe, in Colonel Fanshawe's long meadow, at five to two."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "tentround"
SEED = 5562
NAME = "They Had to Put the Tent Up Round It"
DESCRIPTION = "The core is the onion. It is Mr Perrin's. It has not been moved since April, because it has not been possible to move it, and in June the committee gave in and moved the show. Everybody else has done their best. There are marrows, there are leeks as long as a man, and there is a pumpkin that came on a hand cart. Any other year they would have been talked about until Christmas. The judges have been round it once, which took them eleven minutes, and they have run out of tape. One of them has written big on the card. Mr Perrin is standing beside it in his good hat. People keep asking him what he feeds it on. He says that you just have to talk to them. He does not say what he has been telling it. It has got a red card, for first, and it has begun, very slowly, to lift the tent."
ORIGIN = {
    "maker": "Mr Perrin",
    "today": "who says that you just have to talk to them",
    "needs": "an onion as big as the room with a papery skin in strips, a tuft of roots and green shoots that go up through the roof, a striped tent with poles and flags, two long tables with white cloths, giant marrows, pumpkins, carrots, leeks and cauliflowers with prize cards and rosettes, two judges in round hats with a tape measure, Mr Perrin in his good hat and a floor of grass",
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


def onion(w):
    w.part = "shoot of the onion"
    for q in range(7):
        a = 2 * math.pi * q / 7; u = np.array([math.cos(a), 0, math.sin(a)]); L = 1.0 if q % 2 else 0.86; w.rod([UP * 560 + u * 36, UP * 660 + u * 60, UP * (780 * L) + u * 120, UP * (890 * L) + u * 230], 44, 15, 78, JADE, normal=u, taper=lambda t: 1.1 - 0.7 * t)
    w.part = "neck of the onion"
    for m in range(3):
        w.ring(UP * (500 + 26 * m), UP, 118 - 34 * m, 40, 26, 16 - 2 * m, GOLD if m % 2 else W.BLUE)
    w.part = "root of the onion"; r = np.random.default_rng(2)
    for q in range(18):
        a = 2 * math.pi * q / 18; u = np.array([math.cos(a), 0, math.sin(a)]); R = 60 + 50 * (q % 3); w.rod([-UP * 490 + u * R, -UP * 540 + u * (R + 30), -UP * 578 + u * (R + 80 + 40 * r.random())], 13, 13, 44, W.BLUE, normal=u)
    w.part = "strip of skin"
    for q in range(24):
        a = 2 * math.pi * q / 24; u = np.array([math.cos(a), 0, math.sin(a)]); w.rod([(u * math.cos(v) + UP * math.sin(v)) * (500 if q % 2 else 494) for v in np.linspace(-1.32, 1.34, 15)], 60 if q % 2 else 44, 11, 92, RUBY if q % 6 == 0 else GOLD if q % 2 else W.BLUE, normal=np.array([0.0, 1.0, 0.0]) if False else u, taper=lambda t: 0.25 + 0.95 * math.sin(math.pi * min(1, max(0, t * 0.9 + 0.05))))
    w.part = "onion"
    for m in range(11):
        v = -1.2 + 0.24 * m; R = 474 * math.cos(v); n = max(6, int(2 * math.pi * R / 118))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; d = np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)]); w.plate(d * 472, d, np.array([-math.sin(a), 0, math.cos(a)]), (106, 11, 2 * math.pi * R / n - 6), GOLD)


def card(w, p, f, t):
    s = W.unit(np.cross(UP, f)); w.part = "prize card"; w.plate(p, f, s, (40, 8, 56), t); w.plate(p + f * 8 + UP * 6, f, s, (6, 6, 36), W.BLUE if t != W.BLUE else RUBY); w.plate(p + f * 8 - UP * 7, f, s, (6, 6, 26), W.BLUE if t != W.BLUE else RUBY)


def vegetable(w, c, e, sort, k):
    if sort == "marrow":
        w.part = "marrow"; d = W.unit(np.array([-0.5 * e, 0.12, 0.8])); w.rod([c + UP * 52 * k + d * v * k for v in (-120, -70, -10, 50, 110)], 92 * k, 84 * k, 52 * k, JADE, normal=UP, taper=lambda t: 0.62 + 0.5 * math.sin(math.pi * t)); s = W.unit(np.cross(UP, d))
        for j in (-1, 0, 1):
            w.rod([c + UP * (104 - 12 * abs(j)) * k + s * 34 * j * k + d * v * k for v in (-90, -30, 30, 90)], 11, 9, 54 * k, GOLD, normal=UP)
    elif sort == "pumpkin":
        w.part = "pumpkin"
        for q in range(10):
            a = 2 * math.pi * q / 10; u = np.array([math.cos(a), 0, math.sin(a)]); w.rod([c + UP * (72 + 66 * math.sin(v)) * k + u * (24 + 66 * math.cos(v)) * k for v in np.linspace(-1.25, 1.3, 6)], 50 * k, 20, 36 * k, GOLD if q % 2 else RUBY, normal=u, taper=lambda t: 0.45 + 0.75 * math.sin(math.pi * t))
        w.rod([c + UP * 140 * k, c + UP * 176 * k + X * 16], 20, 20, 26, JADE, normal=Z)
    elif sort == "carrots":
        w.part = "carrot"
        for q in range(3):
            o = np.array([(-54 + 54 * q) * 1.0, 0, 0]); w.rod([c + o + UP * (18 + 48 * m) * k + X * (q - 1) * 7 * m for m in range(5)], 48 * k, 40 * k, 46 * k, GOLD, normal=Z, taper=lambda t: 0.25 + 0.85 * t)
            for j in (-1, 0, 1):
                w.rod([c + o + UP * 226 * k + X * (q - 1) * 30, c + o + UP * 268 * k + X * ((q - 1) * 34 + 16 * j), c + o + UP * 300 * k + X * ((q - 1) * 38 + 34 * j)], 14, 9, 36, JADE, normal=Z)
    elif sort == "leeks":
        w.part = "leek"
        for q in range(3):
            o = X * (-50 + 50 * q); w.rod([c + o + UP * (16 + 44 * m) * k for m in range(5)], 38 * k, 34 * k, 42 * k, W.BLUE, normal=Z)
            for j in (-1, 1):
                w.rod([c + o + UP * 216 * k, c + o + UP * 270 * k + X * 16 * j, c + o + UP * 320 * k + X * 44 * j], 26, 10, 50, JADE, normal=Z)
    else:
        w.part = "cauliflower"; r = np.random.default_rng(int(abs(c[2])))
        for q in range(14):
            a = 2.4 * q; R = 17 * math.sqrt(q) * k; orb(w, c + np.array([math.cos(a) * R, (104 - 0.010 * R * R) * k, math.sin(a) * R]), 19 * k, 5, W.BLUE, 9)
        for q in range(8):
            a = 2 * math.pi * q / 8; u = np.array([math.cos(a), 0, math.sin(a)]); w.rod([c + UP * 16 * k + u * 50 * k, c + UP * 66 * k + u * 88 * k, c + UP * 118 * k + u * 104 * k], 62 * k, 11, 50 * k, JADE, normal=u, taper=lambda t: 1.1 - 0.5 * t)


def man(w, h, f, t, hat, high):
    s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.plate(h + f * 48 + s * 18 * e + u * 5, f, u, (12, 9, 13), RUBY if t != RUBY else JADE)
    w.rod([h + f * 52 + s * k - u * (18 + 0.012 * k * k) for k in (-23.0, 0.0, 23.0)], 14, 12, 22, W.BLUE, normal=f); orb(w, h, 44, 18, GOLD, 10); w.ring(h + UP * 42, UP, 62, 9, 28, 14, hat); w.ring(h + UP * (58 + high / 2), UP, 38, 28 + high, 16, 11, hat); w.ring(h + UP * (78 + high), UP, 20, 12, 20, 9, hat)
    for m in range(6):
        w.ring(h - UP * (64 + 38 * m), UP, (46, 54, 56, 56, 52, 48)[m], 35, 16, 12, t)
    for m in range(3):
        w.plate(h - UP * (66 + 38 * m) + f * 62, f, UP, (11, 9, 11), GOLD if t != GOLD else W.BLUE)


def tent(w):
    f = W.unit(np.array([0.28, 0.12, 0.9])); w.part = "judge"; a = np.array([-325.0, -235.0, 610.0]); b = np.array([-150.0, -330.0, 730.0]); man(w, a, f, W.BLUE, JADE, 0); man(w, b, W.unit(np.array([0.2, 0.3, 0.85])), RUBY, W.BLUE, 0); w.part = "tape measure"; w.rod([b + np.array([66.0, -90, 30]), b + np.array([170.0, -140, 0]), np.array([20.0, -500, 690.0]), np.array([120.0, -520, 660.0]), np.array([250.0, -470, 600.0])], 17, 7, 40, GOLD, normal=Z); w.part = "Mr Perrin"; man(w, np.array([315.0, -230.0, 610.0]), W.unit(np.array([-0.25, 0.15, 0.9])), JADE, RUBY, 30); card(w, np.array([205.0, -290.0, 660.0]), W.unit(np.array([-0.15, 0.1, 0.95])), RUBY)
    sorts = ("pumpkin", "leeks", "marrow", "cauliflower", "carrots")
    for e in (-1, 1):
        for q in range(5):
            z = 455.0 - 250 * q; c = np.array([665.0 * e, -372.0, z])
            if np.linalg.norm(c) > 930:
                continue
            vegetable(w, c, e, sorts[(q + 2 * (e > 0)) % 5], 1.32); card(w, c + np.array([-104.0 * e, 26, 60]), W.unit(np.array([-0.6 * e, 0.3, 0.75])), (RUBY, W.BLUE, GOLD)[(q + (e > 0)) % 3])
        w.part = "table cloth"
        for q in range(11):
            z = 480.0 - 112 * q
            for x in (600.0, 712.0):
                p = np.array([(x + 24) * e, -386.0, z])
                if np.linalg.norm(p) < 1030:
                    w.plate(p, UP, Z, (108, 16, 106), W.BLUE)
            for m in (0, 1):
                p = np.array([(566.0 - 8 * m) * e, -434.0 - 74 * m, z])
                if np.linalg.norm(p) < 1030:
                    w.plate(p, X, Z, (70, 13, 106), W.BLUE if (q + m) % 2 else RUBY)
        w.part = "stripe of the tent"
        for q in range(12):
            z = 560.0 - 104 * q; t = RUBY if q % 2 else W.BLUE
            for m in range(8):
                v = m / 7; p = np.array([(870.0 - 640 * v) * e, 250.0 + 470 * v - 70 * math.sin(math.pi * v), z])
                if 575 < np.linalg.norm(p) < 1035 and not (np.hypot(p[0], z) < 250):
                    w.plate(p, W.unit(np.array([0.62 * e, 0.8, 0])), Z, (112, 13, 98), t)
            for m in range(6):
                p = np.array([890.0 * e, 190.0 - 118 * m, z])
                if np.linalg.norm(p) < 1050:
                    w.plate(p, X, UP, (98, 13, 112), t)
        for z in (470.0, 30.0, -410.0):
            c = np.array([500.0 * e, 0, z]); w.part = "tent pole"; H = min(470.0, math.sqrt(max(1, 1030 ** 2 - 500 ** 2 - z * z)))
            w.rod([np.array([c[0], y, z]) for y in np.linspace(GROUND + 20, H, 12)], 22, 22, 90, GOLD, normal=Z)
    w.part = "small flag"
    for z in (470.0, 30.0):
        for q in range(13):
            v = (q - 6) / 6; p = np.array([480 * v, 330 + 110 * v * v + (150 if z < 100 else 90), z])
            if np.linalg.norm(p) > 545:
                w.plate(p, Z, UP + X, (34, 8, 34), (RUBY, W.BLUE, JADE, GOLD)[q % 4])
    w.part = "grass"
    for i in range(-6, 7):
        for j in range(14):
            p = np.array([i * 112.0, GROUND - 8, 780.0 - 116 * j])
            if np.linalg.norm(p) < 1050:
                w.plate(p, UP, Z, (106, 14, 110), JADE)
                if (i * 5 + j * 3) % 4 == 0:
                    for k in (-1, 1):
                        w.plate(p + np.array([18.0 * k, 26, 10 * k]), W.unit(Z + X * 0.3 * k), UP + X * 0.3 * k, (12, 7, 36), JADE)


def build(w):
    onion(w)
    tent(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shoot of the onion", "neck of the onion", "root of the onion", "strip of skin", "onion", "judge", "tape measure", "Mr Perrin", "marrow", "pumpkin", "carrot", "leek", "cauliflower", "prize card", "table cloth", "stripe of the tent", "tent pole", "small flag", "grass")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Posy", "membrane": "PaperChains", "cytoplasm": ("Warren", "rings"), "sky": "Settled"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Bee", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
