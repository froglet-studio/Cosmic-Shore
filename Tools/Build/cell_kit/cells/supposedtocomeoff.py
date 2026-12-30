"""Underneath a small old car, in the road outside number nine, on a Sunday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "supposedtocomeoff"
SEED = 5465
NAME = "That Was Not Supposed to Come Off"
DESCRIPTION = "She had a rattle. It was only a little rattle. He said that he would have a look. He went under at ten, and he had one spanner, and he said he would be out in time for lunch. The core is the bit that has come off. He does not know what it is. It is round, and it has got eleven bolts, and it is heavy, and there was a spring behind it, and the spring has gone over the wall. It is not in the book. He has turned the book round. The cat is up in the engine, where it is warm, and she knows exactly where the rattle is, because it is hers. It is a ball with a bell in it. The rain has started. His feet are outside. Somebody has put a cup of tea next to them, and gone in again, and shut the door."
ORIGIN = {
    "maker": "the cat",
    "today": "who knows exactly where the rattle is",
    "needs": "a big round casting with ribs, eleven bolts and a hole where a twelfth was, a car from underneath with a long frame and cross pieces, a shaft that goes away to the back with a joint at each end, an exhaust pipe with a silencer and a hole in it, springs in leaves, four wheels with tyres and treads, a floor of ribs, cables in clips, drips into a tray, a jack with a handle, two feet sticking out in odd socks, a hand with a spanner, a book open at the wrong page, a lamp on a hook, nuts and washers in a jam jar lid, a cat's face between the pipes, a ball with a bell in it, a cup of tea, and rain at the edge",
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
def bit(w):
    f = W.unit(np.array([-0.14, 0.10, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); D = lambda a, b: f * math.cos(b) + (s * math.cos(a) + u * math.sin(a)) * math.sin(b); w.part = "bolt"
    for q in range(12):
        a = 2 * math.pi * q / 12 + 0.26; d = D(a, 0.86); c = d * 566
        if q == 3:
            w.part = "hole where a bolt was"; w.ring(c - d * 14, d, 34, 14, 18, 11, W.BLUE); w.part = "bolt"; continue
        t = -s * math.sin(a) + u * math.cos(a)
        w.ring(c, d, 24, 40, 30, 6, W.BLUE); w.ring(c - d * 28, d, 38, 9, 26, 12, JADE)
    w.part = "boss in the middle"
    for m in range(4):
        w.ring(f * (590 - 26 * m), f, (56, 92, 128, 164)[m], 28, 34, (12, 18, 22, 28)[m], GOLD if m % 2 else RUBY)
    w.ring(f * 604, f, 20, 20, 24, 8, JADE); w.part = "rib of the casting"
    for q in range(12):
        a = 2 * math.pi * (q + 0.5) / 12 + 0.26
        for m in range(7):
            b = 0.40 + 0.13 * m
            if b < 0.70 or b > 1.0 or True:
                d = D(a, b); w.plate(d * (534 - 4 * m), W.unit(d), W.unit(D(a, b + 0.05) - D(a, b - 0.05)), (24, 46, 62), GOLD)
    w.part = "flange"; n = 40
    for m in range(2):
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * m) / n; d = D(a, 1.30 + 0.13 * m); w.plate(d * (580 - 10 * m), d, -s * math.sin(a) + u * math.cos(a), (62, 46, 2 * math.pi * 570 / n - 6), JADE if m else GOLD)
    w.part = "casting"
    for i in range(420):
        v = 1 - 2 * (i + 0.5) / 420; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(d * 478, d, W.unit(np.cross(d, UP) + 0.01 * X), (63, 17, 65), JADE if np.dot(d, f) > 0.72 else (RUBY if np.dot(d, f) > 0.1 else JADE))


def wheel(w, c, e, k):
    w.part = "tyre"
    for m in (-1, 0, 1):
        w.ring(c + X * 40 * m, X, 150 - 9 * abs(m), 37, 44, 24, RUBY if m else JADE)
    for q in range(24):
        a = 2 * math.pi * q / 24; o = np.array([0, math.cos(a), math.sin(a)]); w.plate(c + o * 179, o, W.unit(X + np.cross(X, o) * 0.6 * (-1) ** q), (14, 13, 92), W.BLUE)
    w.part = "wheel"; w.ring(c - X * 34 * e, X, 84, 20, 40, 15, W.BLUE); w.ring(c - X * 48 * e, X, 26, 30, 24, 8, GOLD)


def car(w):
    """The belly of it, over you, from the front axle to the back one."""
    w.part = "long frame"
    for e in (-1, 1):
        for k in range(13):
            p = np.array([470.0 * e, 620.0, 640.0 - 112 * k])
            if np.linalg.norm(p) < 1085:
                w.plate(p, UP, Z, (62, 74, 106), GOLD)
    w.part = "cross piece"
    for z in (560.0, 60.0, -420.0):
        for q in range(8):
            p = np.array([-385.0 + 110 * q, 690.0, z]); w.plate(p, UP, X, (74, 44, 104), GOLD)
    w.part = "rib of the floor"
    for k in range(11):
        for q in range(7):
            p = np.array([-690.0 + 230 * q, 780.0 - 30 * (q % 2), 560.0 - 112 * k])
            if np.linalg.norm(p) < 1090:
                w.plate(p, UP, X, (30 if k % 2 else 70, 14, 214), JADE if k % 2 else W.BLUE)
    w.part = "axle"
    for z in (330.0, -560.0):
        w.rod([np.array([-690.0, 440.0 if z > 0 else 400.0, z]), np.array([690.0, 440.0 if z > 0 else 400.0, z])], 46, 46, 72, W.BLUE, normal=Z)
        for e in (-1, 1):
            wheel(w, np.array([770.0 * e, 380.0, z]), e, 1) if np.linalg.norm([770, 380, z]) < 1000 else None
            w.part = "spring in leaves"
            for m in range(4):
                L = 300 - 60 * m
                for q in range(5):
                    t = -1 + 0.5 * q; w.plate(np.array([600.0 * e, 540.0 - 24 * m + 40 * t * t * (1 - 0.15 * m), z + t * L * 0.42]), W.unit(UP - Z * 0.3 * t), W.unit(Z + UP * 0.3 * t), (44, 17, L * 0.19), GOLD if m % 2 else RUBY)
            w.part = "axle"
    w.part = "shaft with a joint"
    for k in range(9):
        c = np.array([0, 640.0, 440.0 - 122 * k])
        if np.linalg.norm(c) > 640 and np.linalg.norm(c) < 1060:
            w.ring(c, Z, 34 if k not in (0, 8) else 56, 112, 18, 10, RUBY if k not in (0, 8) else JADE)
    w.part = "exhaust pipe"; w.rod([np.array([270.0, 560.0, 640.0]), np.array([290.0, 540.0, 300.0]), np.array([340.0, 560.0, -100.0]), np.array([330.0, 540.0, -780.0])], 48, 48, 66, W.BLUE, normal=UP); w.part = "silencer with a hole in it"
    for m in range(6):
        w.ring(np.array([310.0, 520.0, 160.0 - 54 * m]), Z, 78, 50, 16, 16, RUBY if m % 5 else GOLD)
    w.part = "cable in clips"; w.rod([np.array([-240.0, 640.0, 640.0]), np.array([-300.0, 590.0, 420.0]), np.array([-230.0, 630.0, 160.0]), np.array([-310.0, 590.0, -140.0]), np.array([-250.0, 640.0, -560.0])], 13, 13, 52, JADE, normal=UP); w.part = "lamp on a hook"; c = np.array([-420.0, 440.0, 690.0]); w.rod([c + UP * 60, c + UP * 130 + X * 20, c + UP * 150 - X * 20], 9, 9, 26, W.BLUE, normal=Z)
    for q in range(8):
        a = 2 * math.pi * q / 8; o = np.array([math.cos(a), 0, math.sin(a)]); w.plate(c + o * 38 - UP * 10, o, UP, (7, 7, 110), GOLD)
    orb(w, c - UP * 14, np.array([22, 32, 22]), 14, W.BLUE, 9); w.ring(c + UP * 52, UP, 38, 22, 11, 11, RUBY)


def road(w):
    r = np.random.default_rng(9); w.part = "foot in an odd sock"
    for e in (-1, 1):
        c = np.array([-560.0 + 76 * e, -400.0, 560.0]); T = JADE if e > 0 else RUBY; w.rod([c - Z * 330 - UP * 30, c - Z * 60 - UP * 20], 66, 60, 46, lambda k, n: T if k % 2 else W.BLUE, normal=UP); w.rod([c - UP * 40, c + UP * 110], 62, 44, 36, GOLD, normal=Z); w.plate(c + UP * 36 + Z * 28, Z, UP, (70, 12, 176), W.BLUE)
        for m in range(4):
            w.plate(c + UP * (-30 + 42 * m) + Z * 38, Z, W.unit(X + UP * 0.3 * (-1) ** m), (11, 9, 60), RUBY)
    w.part = "hand with a spanner"; c = np.array([560.0, -330.0, 690.0]); w.plate(c, Z, UP, (92, 36, 92), GOLD)
    for q in range(4):
        w.rod([c + np.array([-46.0, 34 - 23 * q, 24]), c + np.array([-20.0, 34 - 23 * q, 46]), c + np.array([22.0, 34 - 23 * q, 46])], 20, 20, 26, GOLD, normal=Z)
    w.rod([c + np.array([50.0, -30, -10]), c + np.array([190.0, -110, -80])], 76, 60, 44, JADE, normal=Z); w.rod([c + np.array([0, -90.0, 30]), c + np.array([0, 150.0, 30])], 27, 15, 40, W.BLUE, normal=Z)
    for e in (-1, 1):
        w.plate(c + np.array([24.0 * e, 186, 30]), Z, W.unit(UP + X * 0.25 * e), (23, 17, 62), W.BLUE)
    w.part = "book at the wrong page"; c = np.array([-170.0, -600.0, 730.0])
    for e in (-1, 1):
        f = W.unit(np.array([-0.3 * e, 0.8, 1.0])); g = W.unit(UP - f * f[1]); w.plate(c + X * 78 * e, f, g, (146, 12, 170), W.BLUE); w.ring(c + X * 78 * e + f * 10 + g * 30, f, 34, 7, 9, 13, RUBY)
        for m in range(4):
            w.plate(c + X * 78 * e + f * 10 - g * (24 + 15 * m), f, X, (6, 6, 104 - 30 * (m == 3)), JADE)
    w.part = "nuts in a jar lid"; c = np.array([230.0, -590.0, 730.0]); g = W.unit(UP + Z * 0.7); w.ring(c, g, 66, 22, 9, 18, JADE)
    for q in range(7):
        a = 2.4 * q; w.ring(c + W.unit(np.cross(g, X)) * 17 * math.sqrt(q) * math.sin(a) + X * 17 * math.sqrt(q) * math.cos(a), g, 11, 11, 9, 6, GOLD if q % 2 else W.BLUE)
    w.part = "tray for the drips"; c = np.array([430.0, -560.0, 560.0])
    for m in (-1, 1):
        w.plate(c + X * 96 * m, X, Z, (34, 12, 160), RUBY); w.plate(c + Z * 80 * m, Z, X, (34, 12, 180), RUBY)
    w.plate(c - UP * 14, UP, Z, (180, 9, 146), W.BLUE); w.part = "drip"
    for q in range(7):
        w.plate(np.array([430.0, 420.0 - 126 * q, 590.0]), Z, UP, (10, 10, 26), JADE); w.plate(np.array([-560.0, 330.0 - 90 * q, 640.0]), Z, UP, (8, 8, 20), JADE)
    w.part = "jack with a handle"; c = np.array([-700.0, -80.0, 420.0])
    for e in (-1, 1):
        w.rod([c + np.array([0, -120.0, 0]), c + np.array([80.0 * e, 0, 0]), c + np.array([0, 120.0, 0])], 26, 26, 44, RUBY, normal=Z)
    w.rod([c - X * 110, c + X * 170], 15, 15, 44, GOLD, normal=Z); w.plate(c - UP * 134, UP, X, (90, 18, 130), GOLD); w.plate(c + UP * 136, UP, X, (60, 18, 84), GOLD)
    w.part = "cat's face between the pipes"; c = np.array([90.0, 700.0, 640.0]); c = np.array([60.0, 560.0, 700.0])
    for e in (-1, 1):
        w.ring(c + np.array([25.0 * e, 8, 46]), Z, 9, 12, 13, 8, JADE); w.plate(c + np.array([38.0 * e, 58, 4]), Z, W.unit(UP + X * 0.35 * e), (36, 13, 46), GOLD)
        for q in range(3):
            w.plate(c + np.array([62.0 * e, -14 - 9 * q, 40]), Z, W.unit(X * e + UP * (0.2 - 0.2 * q)), (4, 4, 56), W.BLUE)
    w.plate(c + np.array([0, -13.0, 54]), Z, X, (11, 11, 15), RUBY); orb(w, c, np.array([58, 48, 42]), 34, GOLD, 12); w.part = "ball with a bell in it"; c = np.array([210.0, 500.0, 740.0])
    for m in range(3):
        w.ring(c, W.unit(np.array([math.cos(m * 1.05), math.sin(m * 1.05), 0.3])), 34, 9, 8, 15, RUBY)
    orb(w, c, 13, 8, GOLD, 8); w.part = "cup of tea"; c = np.array([-400.0, -330.0, 740.0]); w.ring(c - UP * 34, UP, 54, 8, 30, 15, W.BLUE)
    for m in range(3):
        w.ring(c + UP * (18 * m - 18), UP, 26 + 6 * m, 17, 9, 10, W.BLUE if m != 1 else JADE)
    w.part = "rain at the edge"
    for q in range(60):
        e = 1 if q % 2 else -1; p = np.array([r.uniform(880, 990) * e, r.uniform(-500, 330), r.uniform(-330, 330)])
        if np.linalg.norm(p) < 1080:
            w.plate(p, X, UP, (7, 7, 58), W.BLUE)


def build(w):
    bit(w)
    road(w)
    car(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bolt", "hole where a bolt was", "boss in the middle", "rib of the casting", "flange", "casting", "long frame", "cross piece", "rib of the floor", "axle", "tyre", "wheel", "spring in leaves", "shaft with a joint", "exhaust pipe", "silencer with a hole in it", "cable in clips", "lamp on a hook", "foot in an odd sock", "hand with a spanner", "book at the wrong page", "nuts in a jar lid", "tray for the drips", "drip", "jack with a handle", "cat's face between the pipes", "ball with a bell in it", "cup of tea", "rain at the edge")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rushhour", "membrane": "Trafficjam", "cytoplasm": ("Bolt", "streams"), "sky": "Smoke"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Thistledown", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Earwig", "element": "Charge", "count": 4},
    {"species": "Swallow", "element": "Space", "count": 4},
]
HIVES = []
