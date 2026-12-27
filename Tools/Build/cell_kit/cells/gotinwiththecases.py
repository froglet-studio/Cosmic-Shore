"""The boot of a wedding car, at thirty miles an hour, with the lid not shut."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "gotinwiththecases"
SEED = 5497
NAME = "She Got In With the Cases"
DESCRIPTION = "They have only been married for ten minutes. Everybody threw things, and somebody tied eleven tins to the back, and they drove away, and nobody looked in the boot. The core is the spare wheel. There is a kitten on it. She belongs to the vicar. She got in because there was a hat box, and there was string, and it was warm. Now the whole world is going away backwards as fast as it can. There goes the church. There go all the aunts, getting smaller, and still waving. She has never been waved at by so many people. She has decided that it is because of her. The tins are the best thing that has ever happened. She has nearly had the third one twice. In an hour they will stop for petrol, and there will be a noise, and the bride will say that she thought it was only going to be the two of them, and it will never be only the two of them again. The snail on the number plate knew."
ORIGIN = {
    "maker": "the snail",
    "today": "who knew",
    "needs": "a very big spare wheel with a thick tread and spokes and a hub, a kitten on top of it with her paw out, a road that goes away with a white line down the middle and hedges on both sides, eleven tins on strings bouncing, an old boot, a church with a spire far away, small aunts in hats who wave, the lid of the boot over your head, a case with a sleeve sticking out, a hat box, a rug with squares, a sign that says JUST MARRIED with a heart, confetti in the wind, a horseshoe, a bunch of flowers in the air, and a snail",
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
def wheel(w):
    at_ = lambda a, r, z: np.array([math.cos(a) * r, math.sin(a) * r, z]); w.part = "hub of the wheel"; orb(w, Z * 520, np.array([70, 70, 46]), 24, GOLD, 12); w.part = "nut of the wheel"
    for q in range(5):
        w.ring(at_(2 * math.pi * q / 5 + 0.3, 104, 526), Z, 11, 34, 14, 6, RUBY)
    w.part = "spoke"
    for q in range(20):
        a = 2 * math.pi * q / 20; b = a + 0.22 * (-1) ** q; w.rod([at_(a, 140, 506), at_(b, 326, 506)], 17, 17, 62, W.BLUE, normal=Z)
    w.part = "rim of the wheel"; w.ring(Z * 488, Z, 340, 82, 30, 34, GOLD); w.ring(Z * 520, Z, 366, 22, 24, 36, W.BLUE); w.part = "tyre"
    for m, (b, T) in enumerate(((0.95, JADE), (0.55, JADE), (0.15, JADE), (-0.25, JADE), (-0.65, JADE), (-1.05, JADE))):
        for q in range(34):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / 34; o = at_(a, 1.0, 0.0); n = W.unit(o * math.cos(b) + Z * math.sin(b)); w.plate(o * (400 + 88 * math.cos(b)) + Z * (330 + 190 * math.sin(b)), n, np.cross(Z, o), (76, 24, 2 * math.pi * (400 + 88 * math.cos(b)) / 34 - 6), T)
    w.part = "tread of the tyre"
    for q in range(34):
        a = 2 * math.pi * (q + 0.5) / 34; o = at_(a, 1.0, 0.0)
        for e in (-1, 1):
            w.plate(o * 516 + Z * (330 + 52 * e), o, W.unit(np.cross(Z, o) + Z * 0.7 * e), (25, 24, 76), RUBY)
    w.part = "back of the wheel"
    for m in range(6):
        b = -1.3 + 0.22 * m; w.ring(Z * (math.sin(b) * 484), Z, math.cos(b) * 484, 102, 18, max(8, int(30 * math.cos(b))), RUBY if m % 2 else JADE)


def kitten(w):
    c = np.array([110.0, 604.0, 420.0]); h = c + np.array([-84.0, 62, 40]); w.part = "eye of the kitten"
    for e in (-1, 1):
        p = h + np.array([25.0 * e, 6, 52]); w.ring(p + Z * 9, Z, 8, 11, 14, 8, RUBY); w.ring(p, Z, 21, 10, 13, 11, W.BLUE)
    w.plate(h + np.array([0, -16.0, 60]), Z, X, (12, 15, 18), RUBY); w.part = "whisker of the kitten"
    for e in (-1, 1):
        for q in range(3):
            w.plate(h + np.array([76.0 * e, -14 - 11 * q, 46]), Z, W.unit(np.array([e, 0.25 - 0.25 * q, 0])), (4, 5, 62), W.BLUE)
    w.part = "kitten"; orb(w, h, np.array([62, 54, 52]), 32, GOLD, 12)
    for e in (-1, 1):
        for m in range(3):
            w.plate(h + np.array([38.0 * e, 58 + 17 * m, 4]), Z, X, (16, 16, 40 - 13 * m), GOLD)
    orb(w, c, np.array([92, 60, 52]), 38, GOLD, 12); w.rod([c + np.array([-60.0, 10, 40]), c + np.array([-150.0, -6, 100]), c + np.array([-216.0, 34, 140])], 34, 32, 36, GOLD, normal=Z); orb(w, c + np.array([-232.0, 44, 146]), 26, 11, W.BLUE, 10); w.rod([c + np.array([86.0, 6, 0]), c + np.array([150.0, 30, 0]), c + np.array([166.0, 120, 0]), c + np.array([120.0, 170, 0])], 27, 26, 34, GOLD, normal=Z)
    for x in (30.0, 70.0):
        w.rod([c + np.array([x, -36, 30]), c + np.array([x + 6, -66, 50])], 24, 22, 24, GOLD, normal=Z)


def road(w):
    for k in range(9):
        z = 560.0 - 130 * k; y = -640.0 + 34 * k
        for q in range(4):
            p = np.array([-450.0 + 300 * q, y, z])
            if 650 < np.linalg.norm(p) < 1090:
                w.part = "road"; w.plate(p, W.unit(UP + Z * 0.26), X, (124, 14, 290), RUBY if (q + k) % 2 else JADE)
        w.part = "white line"; p = np.array([0, y + 16, z]); w.plate(p, W.unit(UP + Z * 0.26), Z, (32, 8, 86), W.BLUE)
        for e in (-1, 1):
            w.part = "hedge"
            for m in range(3):
                p = np.array([(740.0 + 30 * m) * e, y + 70 + 78 * m, z]); 
                if 660 < np.linalg.norm(p) < 1080:
                    orb(w, p, np.array([62, 52, 60]), 15, JADE if (k + m) % 3 else GOLD, 17)
    w.part = "church"; c = np.array([-300.0, 380.0, -780.0])
    for m in range(5):
        w.ring(c + UP * (60 * m - 150), UP, 62, 56, 20, 9, W.BLUE if m % 2 else GOLD)
    for m in range(6):
        w.ring(c + UP * (170 + 42 * m), UP, 62 - 10 * m, 40, 13, max(4, 9 - m), RUBY)
    for q in range(5):
        w.plate(c + np.array([110.0 + 56 * q, -110.0, 0]), Z, UP, (52, 24, 130), W.BLUE if q % 2 else GOLD); w.plate(c + np.array([110.0 + 56 * q, -16.0, 0]), W.unit(Z + UP), X, (62, 14, 53), RUBY)
    w.part = "aunt who waves"
    for q in range(8):
        e = -1 if q % 2 else 1; c = np.array([(560.0 - 24 * q) * e, -330.0 + 26 * q, 250.0 - 120 * q]); n = np.linalg.norm(c)
        if n < 600:
            c = c * 610 / n
        T = (RUBY, JADE, GOLD, W.BLUE)[q % 4]
        for m in range(3):
            w.ring(c + UP * (24 * m), UP, 34 - 7 * m, 22, 10, 9 - m, T)
        h = c + UP * 86; orb(w, h, 21, 11, GOLD, 9); w.ring(h + UP * 18, UP, 31, 8, 20, 10, (JADE, RUBY, W.BLUE, RUBY)[q % 4]); w.rod([c + UP * 46 + X * 18 * e, c + UP * 90 + X * 46 * e, c + UP * 140 + X * 44 * e], 11, 11, 32, GOLD, normal=Z)


def tins(w):
    r = np.random.default_rng(11)
    for q in range(11):
        t = q / 10; e = -1 if q % 2 else 1; c = np.array([(120.0 + 400 * abs(math.sin(q * 1.3))) * e, -540.0 + 130 * abs(math.sin(q * 2.1)), 700.0 - 26 * q]); L = np.linalg.norm(c); c = c * min(max(L, 740), 1000) / L; g = W.unit(np.array([math.sin(q * 1.7), math.cos(q * 1.7) * 0.7, 0.35])); w.part = "tin on a string"
        w.ring(c, g, 38, 66, 9, 11, W.BLUE); w.ring(c, g, 42, 26, 6, 11, (RUBY, GOLD, JADE)[q % 3]); w.ring(c + g * 34, g, 20, 7, 34, 8, W.BLUE); w.part = "string"; a = np.array([c[0] * 0.6, -330.0, 880.0]); P = [c + g * 40, (c + a) / 2 + np.array([14.0 * math.sin(q), -24.0, 0]), a]
        if all(640 < np.linalg.norm(p) < 1080 for p in P):
            w.rod(P, 5, 5, 46, W.BLUE, normal=Z)
    w.part = "old boot"; c = np.array([-560.0, -430.0, 700.0]); g = W.unit(np.array([0.5, 1.0, 0.1]))
    for m in range(4):
        w.ring(c + g * 33 * m, g, 36 + 2 * m, 30, 13, 10, RUBY)
    s = W.unit(np.cross(g, Z)); w.rod([c - g * 24, c - g * 30 + s * 90], 58, 42, 34, RUBY, normal=g); w.plate(c - g * 58 + s * 44, g, s, (60, 12, 146), GOLD)


def boot(w):
    w.part = "lid of the boot"
    for q in range(7):
        for m in range(3):
            x = -600.0 + 200 * q; p = np.array([x, 800.0 + 46 * m - 0.00018 * x * x, 560.0 - 170 * m])
            if 650 < np.linalg.norm(p) < 1090:
                w.plate(p, W.unit(UP + Z * 0.25), X, (164, 15, 194), RUBY if (q + m) % 2 else W.BLUE)
    w.part = "case with a sleeve sticking out"; c = np.array([660.0, -400.0, 640.0]); g = W.unit(np.array([-0.45, 0.2, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.plate(c + g * 60, g, s, (190, 16, 270), GOLD); w.plate(c + u * 104, u, s, (110, 16, 276), RUBY)
    for e in (-1, 1):
        w.plate(c + g * 76 + s * 78 * e, g, u, (24, 11, 194), RUBY)
    w.ring(c + u * 128, g, 34, 14, 13, 10, W.BLUE); w.rod([c + u * 96 + s * -60 + g * 66, c + u * 40 + s * -80 + g * 110, c - u * 60 + s * -60 + g * 124], 54, 12, 46, W.BLUE, normal=g); w.part = "hat box"; c = np.array([-740.0, -330.0, 520.0])
    for m in range(4):
        w.ring(c + UP * (38 * m - 60), UP, 98, 35, 14, 18, JADE if m % 2 else W.BLUE)
    w.ring(c + UP * 88, UP, 106, 22, 14, 19, RUBY); w.ring(c + UP * 98, UP, 48, 11, 94, 12, RUBY); w.part = "rug with squares"
    for q in range(5):
        for m in range(3):
            w.plate(np.array([-760.0 + 82 * q * 0.5, -120.0 - 82 * m, 480.0 + 46 * q]), W.unit(np.array([0.7, 0.1, 0.9])), UP, (57, 13, 78), (RUBY, JADE, GOLD)[(q + m) % 3])
    w.part = "sign with a heart"; c = np.array([-60.0, 810.0, 640.0]); c = np.array([-560.0, 470.0, 600.0]); g = W.unit(np.array([0.3, -0.25, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s)
    for q, T_ in enumerate(("JUST", "MARRIED")):
        write_(w, T_, c + g * 15 + u * (84 - 74 * q), g, u, 8.0 if q else 9.6, 12, GOLD)
    for m in range(4):
        w.plate(c + u * (52 * m - 78), g, s, (49, 10, 370), W.BLUE)
    w.part = "heart"
    for q in range(18):
        t = 2 * math.pi * q / 18; f = lambda t: s * 3.6 * 16 * math.sin(t) ** 3 + u * 3.6 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)); p = f(t); d = f(t + 0.1) - p; k = c - u * 176 + g * 10; w.plate(k + p, g, W.unit(d), (15, 15, 22), RUBY)
    w.part = "flowers in the air"; c = np.array([420.0, 660.0, 600.0])
    for q in range(13):
        a = 2.4 * q; orb(w, c + np.array([math.cos(a) * 17 * math.sqrt(q), math.sin(a) * 17 * math.sqrt(q), 10 * (q % 2)]), 21, 8, (RUBY, W.BLUE, GOLD)[q % 3], 10)
    for q in range(5):
        w.rod([c - UP * 60 + X * (12 * q - 24), c - UP * 150 + X * (9 * q - 60)], 9, 9, 44, JADE, normal=Z)
    w.part = "horseshoe"; c = np.array([740.0, 390.0, 500.0]); g = W.unit(np.array([-0.5, 0, 1.0])); s = W.unit(np.cross(UP, g))
    for q in range(11):
        a = -0.8 + (math.pi + 1.6) * q / 10 + math.pi; o = s * math.cos(a) * 54 + UP * math.sin(a) * 66; w.plate(c + o, g, W.unit(-s * math.sin(a) + UP * math.cos(a)), (25, 15, 32), W.BLUE)
    w.part = "confetti in the wind"; r = np.random.default_rng(8)
    for q in range(120):
        d = W.unit(r.normal(size=3)); p = d * r.uniform(660, 1000); w.plate(p, W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (16, 6, 22), (RUBY, JADE, GOLD, W.BLUE)[q % 4])
    w.part = "snail who knew"; c = np.array([240.0, -640.0, 760.0]); g = W.unit(np.array([0, 0.4, 1.0]))
    for m in range(3):
        w.ring(c + UP * 40 + g * 7 * m, g, 46 - 15 * m, 26, 15, 13 - 3 * m, RUBY if m % 2 else GOLD)
    w.rod([c + np.array([76.0, -8, 0]), c + np.array([0, -14.0, 0]), c + np.array([-70.0, -8, 0]), c + np.array([-90.0, 24, 0])], 24, 23, 30, W.BLUE, normal=Z)
    for e in (-1, 1):
        w.rod([c + np.array([-92.0, 36, 0]), c + np.array([-102.0 + 20 * e, 78, 0])], 6, 6, 22, W.BLUE, normal=Z)


def build(w):
    wheel(w)
    kitten(w)
    boot(w)
    tins(w)
    road(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hub of the wheel", "nut of the wheel", "spoke", "rim of the wheel", "tyre", "tread of the tyre", "back of the wheel", "eye of the kitten", "whisker of the kitten", "kitten", "road", "white line", "hedge", "church", "aunt who waves", "tin on a string", "string", "old boot", "lid of the boot", "case with a sleeve sticking out", "hat box", "rug with squares", "sign with a heart", "heart", "flowers in the air", "horseshoe", "confetti in the wind", "snail who knew")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Anchors", "membrane": "Cuckooclock", "cytoplasm": ("Confetti", "streams"), "sky": "Horizon"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Foxglove", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Rose", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Goose", "element": "Space", "count": 4},
]
HIVES = []
