"""The inside of a long telescope, on a roof, a little after one in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "telescopeinside"
SEED = 5430
NAME = "He Has Discovered It, and He Has Named It after His Wife"
DESCRIPTION = "It is the greatest night of his life. It is on Mars, it has got eight legs, and it is as big as Belgium. He has watched it for an hour and it has moved twice. The core is his eye. It has got very wide, and it has a little bit of cocoa skin on the lashes. He has written to the Royal Society, and he has written to the Pope, and he has got his best hat out for the photograph. He has named it Doreen. The spider lives on the big glass at this end. She came in for the winter. She has got a web up across the corner, and one moth, and eleven eggs, and she had only been going to get the moth. She has noticed the eye. It is the biggest one that she has ever seen, and it does not blink. She has been telling the eggs about it. She has named it as well."
ORIGIN = {
    "maker": "him",
    "today": "who has not blinked",
    "needs": "the inside of a brass telescope that goes away in rings to an enormous eye at the end, with lashes and a brow, a spider with stripes on her legs on the big glass, a web across the corner, a moth done up in silk, eleven eggs, a red planet with two white ends and lines on it, two small moons, stars, a lens half way down that gives you the planet again upside down, screws, dust, a thumb print, and a drawing that he has made with the legs numbered",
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
def eye_(w):
    f = lambda a, t: np.array([math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)])
    w.part = "light in his eye"
    for x, y, k in ((-60.0, 80.0, 62), (62.0, -70.0, 30)):
        d = W.unit(np.array([x, y, 500.0])); w.plate(d * 530, d, W.unit(UP - d * d[1]), (k, 16, k), W.BLUE)
    w.part = "black of his eye"
    for t, n in ((0.0, 1), (0.13, 6), (0.26, 12)):
        for q in range(n):
            a = 2 * math.pi * q / n; d = f(a, t); w.plate(d * 506, d, W.unit(np.cross(d, np.array([-math.sin(a), math.cos(a), 0]))), (66 if n > 1 else 60, 18, 62), RUBY)
    w.part = "colour of his eye"
    for m in range(4):
        t = 0.375 + 0.088 * m; n = 22 + 5 * m
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = f(a, t); w.plate(d * (500 - 2 * (q % 2)), d, W.unit(d[2] * np.array([math.cos(a), math.sin(a), 0]) - math.sin(t) * Z), (2 * math.pi * 500 * math.sin(t) / n - 5, 18 + 8 * (q % 2), 40), JADE if (q + m) % 4 else W.BLUE)
    w.part = "white of his eye"
    for m in range(13):
        t = 0.76 + 0.178 * m; n = max(5, int(2 * math.pi * 488 * math.sin(t) / 86))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = f(a, t); w.plate(d * 486, d, W.unit(np.cross(d, np.array([-math.sin(a), math.cos(a), 0]))), (2 * math.pi * 488 * math.sin(t) / n - 4, 15, 84), W.BLUE)
    w.part = "vein in his eye"
    for q in range(9):
        a = 2 * math.pi * q / 9 + 0.2
        for m in range(3):
            d = f(a + 0.10 * (-1) ** m, 0.86 + 0.15 * m); w.plate(d * 512, d, W.unit(np.array([math.cos(a), math.sin(a), 0]) + 0.3 * (-1) ** m * np.array([-math.sin(a), math.cos(a), 0])), (12, 12, 66), RUBY)
    w.part = "lash"
    for q in range(17):
        a = 0.42 + (math.pi - 0.84) * q / 16; o = np.array([math.cos(a), math.sin(a), 0]); w.rod([o * 552 + Z * 150, o * 622 + Z * 238 + UP * 12, o * 668 + Z * 330 + UP * 52], 24, 18, 44, GOLD, normal=Z, taper=lambda t: 1 - 0.62 * t)
    for q in range(11):
        a = -0.7 - (math.pi - 1.4) * q / 10; o = np.array([math.cos(a), math.sin(a), 0]); w.rod([o * 552 + Z * 150, o * 618 + Z * 226, o * 640 + Z * 290], 17, 14, 44, GOLD, normal=Z, taper=lambda t: 1 - 0.5 * t)
    w.part = "skin of the cocoa"; w.plate(np.array([330.0, 520.0, 250.0]), W.unit(Z + UP * 0.4), X, (52, 12, 74), RUBY)


def tube(w):
    w.part = "brass of the tube"
    for k in range(10):
        z = 700.0 - 118 * k; n = 28; R = 850.0
        for q in range(n):
            b = 2 * math.pi * (q + 0.5 * (k % 2)) / n; o = np.array([math.cos(b), math.sin(b), 0]); p = o * R + Z * z
            if np.linalg.norm(p) < 1108:
                w.plate(p, o, Z, (2 * math.pi * R / n - 5, 22, 113), JADE if k % 3 == 0 else W.BLUE if (3 * q + k) % 8 else RUBY)
        if k % 3 == 0:
            w.part = "ring in the tube"; w.ring(np.array([0, 0, z]), Z, 808, 64, 40, 44, GOLD if k % 6 else RUBY); w.part = "screw"
            for q in range(8):
                b = 2 * math.pi * q / 8 + 0.2; o = np.array([math.cos(b), math.sin(b), 0]); w.plate(o * 778 + Z * z, o, Z, (28, 14, 28), W.BLUE)
            w.part = "brass of the tube"


def spider(w):
    c = np.array([-440.0, 270.0, 700.0]); w.part = "eye of Doreen"
    for x, y, k in ((-26.0, 14.0, 19), (26.0, 14.0, 19), (-50.0, 38.0, 11), (50.0, 38.0, 11)):
        w.ring(c + np.array([x, y - 66, 66]), Z, k, 12, k, 9, W.BLUE); w.plate(c + np.array([x, y - 66, 74]), Z, UP, (k * 0.8, 10, k * 0.8), RUBY)
    w.part = "leg of Doreen"
    for e in (-1, 1):
        for m in range(4):
            a = 0.85 - 0.56 * m; d = np.array([math.cos(a) * e, math.sin(a), 0]); P = [c + d * 46 - UP * 26, c + d * 150 + Z * 48 + UP * 20, c + d * 218 + Z * 24 - UP * (4 + 12 * m), c + d * 262 - UP * (30 + 16 * m)]; w.rod(P, 22, 20, 30, lambda k, n: RUBY if (k // 2) % 2 else GOLD, normal=Z, taper=lambda t: 1 - 0.5 * t)
    w.part = "Doreen"; orb(w, c + UP * 52, np.array([92, 100, 62]), 66, RUBY, 17); orb(w, c - UP * 58, np.array([60, 52, 50]), 32, GOLD, 14)
    w.part = "stripe on Doreen"
    for m in range(3):
        for e in (-1, 1):
            w.plate(c + np.array([28.0 * e, 84 - 30.0 * m, 70 - 5 * abs(m - 1)]), Z, W.unit(X * e + UP * 0.7), (12, 10, 54), W.BLUE)
    w.part = "web across the corner"; h = np.array([520.0, 480.0, 640.0]); A = [2 * math.pi * q / 12 + 0.1 for q in range(12)]
    for a in A:
        w.rod([h, h + np.array([math.cos(a) * 248, math.sin(a) * 248, 0])], 7, 7, 60, W.BLUE, normal=Z)
    for m in range(5):
        R = 54 + 44 * m
        for q in range(12):
            p, g = (h + np.array([math.cos(A[(q + s) % 12]), math.sin(A[(q + s) % 12]), 0]) * R for s in (0, 1)); mid = (p + g) / 2 + (h - (p + g) / 2) * 0.10
            for s, e in ((p, mid), (mid, g)):
                w.plate((s + e) / 2, Z, e - s, (6, 6, np.linalg.norm(e - s)), W.BLUE)
    w.part = "moth done up in silk"; c = np.array([600.0, 390.0, 670.0])
    for m in range(7):
        w.ring(c + UP * (18 * (m - 3)), W.unit(UP + X * 0.25 * (-1) ** m), 32 - 2.4 * (m - 3) ** 2 * 0.6, 14, 11, 9, W.BLUE if m % 3 else GOLD)
    w.part = "egg of Doreen"
    for q in range(11):
        w.part = "egg of Doreen"; p = np.array([420.0 + 50 * (q % 4) + 24 * (q // 4 % 2), 300.0 - 44 * (q // 4), 720.0]); orb(w, p, 20, 9, GOLD, 8)


def mars(w):
    c = np.array([-560.0, -400.0, 620.0]); w.part = "white end of Mars"
    for e in (-1, 1):
        for m, n in ((0.12, 4), (0.34, 9)):
            for q in range(n):
                a = 2 * math.pi * q / n; d = np.array([math.sin(m) * math.cos(a), math.cos(m) * e, math.sin(m) * math.sin(a)]); w.plate(c + d * 152, d, W.unit(np.cross(d, Z + 0.1 * X)), (38, 12, 38), W.BLUE)
    w.part = "line on Mars"
    for q in range(7):
        a = -1.0 + 0.33 * q; P = [c + 156 * np.array([math.sin(a) * math.cos(t), math.sin(t + 0.12 * (-1) ** q), math.cos(a) * math.cos(t)]) for t in np.linspace(-0.85, 0.85, 6)]; w.rod(P, 11, 8, 46, RUBY, normal=Z)
    w.part = "Mars"; orb(w, c, 142, 130, GOLD, 14); w.part = "moon of Mars"; orb(w, c + np.array([230.0, 90.0, 60.0]), 24, 16, W.BLUE, 9); orb(w, c + np.array([-90.0, 236.0, 60.0]), 17, 12, W.BLUE, 8)
    w.part = "Mars upside down"; c2 = np.array([640.0, -130.0, 260.0]); f = W.unit(np.array([-0.5, 0.1, 1.0])); w.ring(c2, f, 118, 22, 22, 26, GOLD); w.ring(c2 + f * 4, f, 74, 16, 44, 18, RUBY); w.ring(c2 + f * 4, f, 34, 16, 34, 9, GOLD)
    w.part = "drawing with the legs numbered"; c = np.array([440.0, -390.0, 600.0]); f = W.unit(np.array([-0.15, 0.35, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in range(4):
        w.plate(c + (s if q < 2 else u) * (150 if q % 2 else -150), f, u if q < 2 else s, (12, 10, 312), GOLD)
    for e in (-1, 1):
        for m in range(4):
            a = 0.85 - 0.56 * m; d = s * math.cos(a) * e + u * math.sin(a); w.rod([c + d * 24, c + d * 70 + u * 12, c + d * 98 - u * 14], 9, 9, 36, RUBY, normal=f); write_(w, str(m + 1 + (4 if e > 0 else 0)), c + d * 122 + f * 4, f, u, 4.6, 6, W.BLUE)
    w.ring(c, f, 22, 10, 22, 10, RUBY); w.part = "star"; r = np.random.default_rng(1877)
    for q in range(30):
        a = r.uniform(0, 2 * math.pi); R = r.uniform(300, 760); p = np.array([R * math.cos(a), R * math.sin(a), r.uniform(560, 760)]); k = r.uniform(12, 24)
        if np.linalg.norm(p) < 1080:
            w.plate(p, Z, UP, (6, 6, k * 2), JADE); w.plate(p + X * (k * 0.5 + 5), Z, X, (6, 6, k), JADE); w.plate(p - X * (k * 0.5 + 5), Z, X, (6, 6, k), JADE)
    w.part = "thumb print"; c = np.array([20.0, -560.0, 800.0])
    for m in range(5):
        n = 8 + 5 * m
        for q in range(n):
            a = math.pi * 2 * q / n; p = c + np.array([math.cos(a) * (14 + 17 * m), math.sin(a) * (18 + 22 * m), 0])
            if (q + 2 * m) % 7:
                w.plate(p, Z, np.array([-math.sin(a) * (14 + 17 * m), math.cos(a) * (18 + 22 * m), 0]), (8, 6, 20), JADE)


def build(w):
    eye_(w)
    spider(w)
    mars(w)
    tube(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "light in his eye", "black of his eye", "colour of his eye", "white of his eye", "vein in his eye", "lash", "skin of the cocoa", "brass of the tube", "ring in the tube", "screw", "eye of Doreen", "leg of Doreen", "Doreen", "stripe on Doreen", "web across the corner", "moth done up in silk", "egg of Doreen", "white end of Mars", "line on Mars", "Mars", "moon of Mars", "Mars upside down", "drawing with the legs numbered", "star", "thumb print")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Satellites", "membrane": "Attic", "cytoplasm": ("Stargazing", "layers"), "sky": "Starfield"}
FLORA = [
    {"species": "Thistledown", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Rose", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Lycosa", "element": "Mass", "count": 3},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
