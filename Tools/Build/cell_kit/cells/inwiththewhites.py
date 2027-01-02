"""The inside of a laundry basket, on the landing, ten minutes before the washing goes on."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "inwiththewhites"
SEED = 5450
NAME = "It Has Gone In With the Whites"
DESCRIPTION = "The core is a red sock. It is brand new. It is rolled up in a ball, right at the bottom of the basket, in with the whites, and nobody has seen it. There are six white shirts in here, and the christening robe, and a vest. They have seen it. They are all up against the sides. The robe has been in the family for a hundred and forty years. A sleeve has got hold of the edge, and it has nearly got out. The cat is asleep on the lot of them and he is no help at all. There is a hand on the lid now. It is Uncle Desmond, and he is doing the washing for once, to be nice. By four o'clock it will all be pink. The rugby club will be very good about it."
ORIGIN = {
    "maker": "the vest",
    "today": "who is up against the side",
    "needs": "a red sock rolled up in a ball with ribs round the top, a heel and a toe in another colour and a label still on it, a basket of wicker woven over and under that runs away to the bottom, white shirts flat against the sides with collars, cuffs and buttons, a sleeve with its hand over the edge, a very small old lace robe, a vest, a pair of enormous pants, a cat asleep in a ring, clothes pegs, a sock on its own with no partner, a tennis ball, a hand coming down for the lid, the handles of the basket, and a moth",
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
def sock(w):
    """Rolled up: the cuff is folded over the lot, and you see its mouth, with the toe looking out of it."""
    f = W.unit(np.array([0.22, 0.16, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "toe looking out"
    for i in range(60):
        v = (i + 0.5) / 60; a = 2.399963 * i; q = math.sin(0.40 * math.sqrt(v)); d = f * math.sqrt(1 - q * q) + (s * math.cos(a) + u * math.sin(a)) * q; w.plate(d * (520 - 30 * v), d, W.unit(np.cross(d, u) + 0.01 * s), (42, 18, 44), GOLD)
    w.part = "mouth of the sock"
    for m in range(3):
        b = 0.50 + 0.10 * m; n = 34 + 5 * m
        for q in range(n):
            a = 2 * math.pi * q / n; o = s * math.cos(a) + u * math.sin(a); d = f * math.cos(b) + o * math.sin(b); w.plate(d * (532 + 10 * (q % 2) - 8 * m), W.unit(d + o * 0.4 * (1 - m)), W.unit(o - d * np.dot(o, d)), (24, 24, 50), RUBY if q % 2 else W.BLUE)
    w.part = "rib of the sock"
    for q in range(44):
        a = 2 * math.pi * q / 44; o = s * math.cos(a) + u * math.sin(a)
        for m in range(9):
            b = 0.86 + 0.128 * m; d = f * math.cos(b) + o * math.sin(b)
            if q % 2 and b < 1.0:
                pass
            w.plate(d * (500 + 14 * (q % 2)), d, W.unit(o - d * np.dot(o, d)), (2 * math.pi * 500 * math.sin(b) / 44 - 9, 20, 58), RUBY)
    w.part = "heel of the sock"
    for m in range(6):
        b = 2.06 + 0.17 * m; n = max(6, int(2 * math.pi * 490 * math.sin(b) / 80))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; o = s * math.cos(a) + u * math.sin(a); d = f * math.cos(b) + o * math.sin(b); w.plate(d * 492, d, W.unit(np.cross(d, f)), (74, 18, 72), GOLD if m > 2 else RUBY)
    w.part = "label still on it"; d = W.unit(f * 0.55 - s * 0.75 + u * 0.42); c = d * 590; g = W.unit(UP - d * d[1]); w.plate(c, d, g, (96, 10, 128), W.BLUE); w.ring(c + d * 9 + g * 40, d, 8, 6, 7, 7, GOLD)
    for m in range(3):
        w.plate(c + d * 9 - g * (2 + 22 * m), d, np.cross(d, g), (8, 6, 60 - 14 * m), RUBY)


def basket(w):
    """Canes along, and one that goes over and under them, ring after ring."""
    n = 26; w.part = "woven cane"
    for k in range(1, 15):
        z = 668.0 - 84 * k; R = 850 - 9 * k
        if math.hypot(R, z) > 1100:
            continue
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; o = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-o[1], o[0], 0]); e = 1 if (q + k) % 2 else -1
            if k % 5 == 3 and q % 2:
                continue
            w.plate(o * (R + 17 * e) + Z * z, W.unit(o), t, (46, 17, 2 * math.pi * R / n - 8), GOLD if k % 5 else JADE)
    w.part = "upright cane"
    for q in range(n):
        a = 2 * math.pi * q / n; o = np.array([math.cos(a), math.sin(a), 0])
        for k in range(12):
            z = 610.0 - 104 * k; R = 850 - 9 * (668 - z) / 84
            if math.hypot(R, z) < 1100:
                w.plate(o * R + Z * z, o, Z, (17, 13, 92), JADE)
    w.part = "rim of the basket"; m = 40
    for q in range(m):
        a = 2 * math.pi * q / m; o = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-o[1], o[0], 0]); w.plate(o * 858 + Z * 712 * 0.955, W.unit(o + Z * 0.5), W.unit(t + Z * 0.45), (40, 40, 104), GOLD if q % 2 else JADE)


def shirt(w, a, z, k=1.0, tilt=0.0, T=3):
    """Flat against the wall, its collar toward you."""
    o = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-o[1], o[0], 0]); g = W.unit(Z + t * tilt); s = np.cross(g, o); N = -o; c = o * 770 + Z * z; w.part = "button of a shirt"
    for m in range(4):
        w.ring(c + N * 16 + g * (70 - 50 * m) * k, N, 9, 7, 9, 7, RUBY)
    w.part = "collar"
    for e in (-1, 1):
        w.plate(c + N * 12 + g * 122 * k + s * 30 * k * e, N, W.unit(s * e - g * 0.6), (26 * k, 14, 62 * k), JADE)
    w.part = "white shirt"
    for e in (-1, 1):
        for m in range(4):
            w.plate(c + g * (84 - 58 * m) * k + s * 48 * k * e, W.unit(N + s * 0.12 * e), g, (88 * k, 14, 54 * k), W.BLUE)
        w.rod([c + g * 92 * k + s * 100 * k * e, c + g * 60 * k + s * 170 * k * e + N * 14, c - g * 20 * k + s * 210 * k * e + N * 26], 52 * k, 20, 38, W.BLUE, normal=N); w.part = "cuff"; w.plate(c - g * 46 * k + s * 220 * k * e + N * 28, N, W.unit(g - s * 0.35 * e), (62 * k, 24, 22), JADE); w.part = "white shirt"


def wash(w):
    shirt(w, 0.25, 420.0, 1.05, 0.2); shirt(w, 2.55, 440.0, 1.05, -0.3); shirt(w, 1.35, 330.0, 1.0, 0.1); shirt(w, 3.65, 260.0, 1.0, 0.2); shirt(w, 5.9, 180.0, 0.95, -0.2)
    w.part = "sleeve that has nearly got out"; w.rod([np.array([620.0, 420.0, 470.0]), np.array([680.0, 460.0, 610.0]), np.array([745.0, 500.0, 680.0]), np.array([800.0, 545.0, 640.0])], 76, 34, 40, W.BLUE, normal=Z)
    w.part = "very old lace robe"; c = np.array([-640.0, -120.0, 560.0]); f = W.unit(np.array([0.75, 0.1, 1.0])); s = np.cross(UP, f); s = s / np.linalg.norm(s); u = np.cross(f, s)
    for m in range(7):
        h = 34 + 15 * m; n = 3 + m
        for q in range(n):
            x = -h + 2 * h * (q + 0.5) / n; w.plate(c + u * (110 - 38 * m) + s * x, f, u, (2 * h / n - 5, 9, 30), W.BLUE)
            if m % 2:
                w.ring(c + u * (110 - 38 * m) + s * x + f * 10, f, 8, 5, 6, 6, JADE)
    for e in (-1, 1):
        w.rod([c + u * 100 + s * 40 * e, c + u * 60 + s * 96 * e], 34, 11, 30, W.BLUE, normal=f)
    w.part = "enormous pants"; c = np.array([560.0, -420.0, 600.0]); f = W.unit(np.array([-0.5, 0.45, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.plate(c + u * 96, f, s, (26, 16, 290), JADE)
    for m in range(4):
        h = 144 - 26 * max(0, m - 1)
        for e in (-1, 1):
            w.plate(c + u * (58 - 42 * m) + s * h / 2 * e, f, s, (38, 13, h - 4), W.BLUE)
    w.part = "vest"; c = np.array([-560.0, 470.0, 560.0]); f = W.unit(np.array([0.5, -0.45, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for m in range(4):
        w.plate(c + u * (20 - 44 * m), f, s, (40, 12, 150), W.BLUE)
    for e in (-1, 1):
        w.plate(c + u * 84 + s * 50 * e, f, u, (28, 12, 84), W.BLUE)
    w.part = "cat asleep"; r = 128; c = np.array([-120.0, -560.0, 700.0]); g = W.unit(UP + Z * 0.75); s = X; u = np.cross(g, s); n = 15
    for q in range(n):
        a = -0.3 + 5.3 * q / (n - 1); o = s * math.cos(a) + u * math.sin(a); t = -s * math.sin(a) + u * math.cos(a); h = 46 * math.sin(math.pi * (q + 2.2) / (n + 3)) ** 0.6; w.ring(c + o * 86, t, h, 34, 16, 9, RUBY if q % 3 else GOLD)
    h = c + (s * math.cos(-0.75) + u * math.sin(-0.75)) * 92 + g * 34; orb(w, h, 46, 24, RUBY, 12)
    for e in (-1, 1):
        w.plate(h + g * 48 + s * 24 * e, u, W.unit(g + s * 0.3 * e), (26, 10, 32), GOLD); w.plate(h + W.unit(Z + g * 0.4) * 50 + s * 18 * e, W.unit(Z + g * 0.4), s, (6, 8, 22), W.BLUE)


def odds(w):
    w.part = "clothes peg"
    for x, y, z, a in ((330.0, 640.0, 560.0, 0.4), (-300.0, 660.0, 540.0, -0.6), (700.0, 60.0, 580.0, 1.2), (330.0, -640.0, 640.0, 2.0)):
        c = np.array([x, y, z]); g = np.array([math.sin(a), math.cos(a), 0]); s = np.array([g[1], -g[0], 0])
        for e in (-1, 1):
            w.plate(c + s * 13 * e, Z, W.unit(g + s * 0.12 * e), (16, 26, 112), JADE)
        w.ring(c + g * 14 + Z * 18, Z, 20, 10, 8, 8, RUBY)
    w.part = "sock with no partner"; w.rod([np.array([-330.0, -330.0, 620.0]), np.array([-400.0, -430.0, 640.0]), np.array([-480.0, -470.0, 630.0])], 62, 34, 32, lambda k, n: W.BLUE if k % 2 else JADE, normal=Z); w.part = "tennis ball"; orb(w, np.array([420.0, -210.0, 640.0]), 48, 30, JADE, 12)
    w.part = "hand coming for the lid"; c = np.array([240.0, 780.0, 560.0]); d = W.unit(np.array([-0.35, -1.0, 0.25])); s = W.unit(np.cross(d, Z)); w.plate(c, W.unit(np.cross(s, d)), d, (130, 46, 110), GOLD)
    for q in range(4):
        b = c + d * 60 + s * (32 * q - 48); w.rod([b, b + d * 62, b + d * 104 - Z * 30], 26, 26, 32, GOLD, normal=Z)
    w.rod([c + s * 66, c + s * 104 + d * 44], 27, 27, 30, GOLD, normal=Z); w.rod([c - d * 62, c - d * 170], 100, 70, 44, JADE, normal=Z); w.part = "handle of the basket"
    for e in (-1, 1):
        w.rod([np.array([905.0 * e, 150.0, 420.0]), np.array([985.0 * e, 90.0, 360.0]), np.array([1000.0 * e, 0, 340.0]), np.array([985.0 * e, -90.0, 360.0]), np.array([905.0 * e, -150.0, 420.0])], 34, 34, 44, GOLD, normal=Z)
    w.part = "moth"; c = np.array([80.0, 610.0, 640.0]); w.ring(c, UP, 9, 60, 9, 7, GOLD)
    for e in (-1, 1):
        w.plate(c + np.array([38.0 * e, 16, 0]), W.unit(Z + X * 0.4 * e), W.unit(X * e + UP * 0.5), (46, 7, 62), W.BLUE); w.plate(c + np.array([30.0 * e, -26, 0]), W.unit(Z + X * 0.4 * e), W.unit(X * e - UP * 0.7), (34, 7, 44), JADE)


def build(w):
    sock(w)
    wash(w)
    odds(w)
    basket(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "toe looking out", "mouth of the sock", "rib of the sock", "heel of the sock", "label still on it", "woven cane", "upright cane", "rim of the basket", "button of a shirt", "collar", "white shirt", "cuff", "sleeve that has nearly got out", "very old lace robe", "enormous pants", "vest", "cat asleep", "clothes peg", "sock with no partner", "tennis ball", "hand coming for the lid", "handle of the basket", "moth")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Washingline", "membrane": "Thelastcleanone", "cytoplasm": ("Washday", "streams"), "sky": "Tallclocks"}
FLORA = [
    {"species": "Cotton", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
