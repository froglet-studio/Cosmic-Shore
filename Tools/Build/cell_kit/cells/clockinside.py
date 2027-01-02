"""The inside of a pocket watch with the back off, on a cloth, under a lamp, in Whitby."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "clockinside"
SEED = 5408
NAME = "It Has Been Ten to Three since the Ferry"
DESCRIPTION = "It went into the sea with somebody's uncle in it, and the uncle came out, and he shook it, and he put it in a drawer. That was in 1931. Now his grand daughter has brought it in. The man has got the back off, and he has not breathed for quite some time. There is a grain of sand in it. That is all. It is sitting between two teeth of the third wheel, and it has been holding up the time for ninety years, all by itself, and it thinks that it is winning. The core is his eye, in the glass that he screws into it. It is very large and it is very kind. He has got the tweezers. He has got a hair from a badger on the end of a stick, for afterwards. There is a small shrimp in here too, and it has been very dry. When the sand comes out it is going to say tick, and everybody in the shop is going to put a hand on somebody else's arm."
ORIGIN = {
    "maker": "Mr Arkwright, and he signed it where nobody would see",
    "today": "eighteen thousand to the hour",
    "needs": "an eye in a watch mender's glass with rings round it, brass wheels with teeth, large and small and in each other, a grain of sand between two teeth, a spring like a snail shell, a balance wheel with small screws in its rim, red jewels in gold rings, blue screws, tweezers coming in from one side, a stick with a tuft of hair, a bridge of brass with a name on it, a winding crown, a chain, a small dry shrimp, a drop of sea water, a barnacle, the hands at ten to three seen from behind, numbers the wrong way round, a dust hair, and a lamp",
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
def eye_of(w):
    """An eye that fills the ball, in a black glass with a rim."""
    N = 460; w.part = "white of the eye"
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if d[2] > 0.80:
            continue
        w.plate(d * 488, d, W.unit(np.cross(d, UP) + 0.01 * X), (52, 14, 52), W.BLUE)
    w.part = "iris"
    for m in range(5):
        h = 0.27 + 0.085 * m; n = 34 + 5 * m
        for q in range(n):
            b = math.tau * (q + 0.5 * (m % 2)) / n; o = np.array([math.cos(b), math.sin(b), 0]); d = W.unit(o * math.sin(h) + Z * math.cos(h)); g = W.unit(o * math.cos(h) - Z * math.sin(h)); w.plate(d * 500, d, g, (500 * math.sin(h) * math.tau / n - 4, 16, 38), GOLD if (q * 3 + m) % 7 == 0 else JADE if m < 4 else RUBY)
    w.part = "pupil"
    for x in range(-3, 4):
        for y in range(-3, 4):
            if math.hypot(x, y) < 3.3:
                d = W.unit(np.array([0.066 * x, 0.066 * y, 1.0])); w.plate(d * 497, d, UP, (31, 13, 31), RUBY)
    w.part = "light in the eye"
    for x, y, a in ((-0.13, 0.16, 58), (0.12, -0.14, 28)):
        d = W.unit(np.array([x, y, 1.0])); w.plate(d * 520, d, UP, (a, 9, a), W.BLUE)
    w.part = "eye lid"
    for e in (-1, 1):
        for m in range(2):
            for q in range(17):
                t = q / 8 - 1; y = (0.66 - 0.30 * t * t + 0.13 * m) if e > 0 else -(0.74 - 0.30 * t * t + 0.13 * m); d = W.unit(np.array([0.82 * t, y, math.sqrt(max(0.05, 1.0 - 0.45 * t * t - 0.3 * y * y))])); w.plate(d * 512, d, W.unit(X - d * d[0]), (58, 18, 48), GOLD if m == 0 else W.BLUE)
    w.part = "glass of the watch mender"
    for m, (z, R, T) in enumerate(((60.0, 580, RUBY), (150.0, 566, RUBY), (240.0, 556, JADE), (330.0, 552, RUBY), (420.0, 560, GOLD))):
        n = 44
        for q in range(n):
            b = math.tau * q / n; o = np.array([math.cos(b), math.sin(b), 0]); w.plate(o * R + Z * z, o, Z, (math.tau * R / n - 6, 26, 82), T)


def cog(w, c, axis, R, teeth, T, spokes=5, wide=22, U=None):
    axis = W.unit(axis); s = W.unit(np.cross(UP, axis)); u = np.cross(axis, s); n = teeth
    for q in range(n):
        b = math.tau * q / n; o = s * math.cos(b) + u * math.sin(b); t = -s * math.sin(b) + u * math.cos(b); L = math.tau * R / n
        w.plate(c + o * (R - 13), axis, t, (28, wide, L * (R - 13) / R - 2.5), T); w.plate(c + o * (R + 13), axis, o, (L * 0.48, wide * 0.8, 23), T)
    k = max(1, int((R - 58) / 62))
    for q in range(spokes):
        b = math.tau * (q + 0.3) / spokes; o = s * math.cos(b) + u * math.sin(b); a = 30.0; L = (R - 30 - a) / k
        for m in range(k):
            w.plate(c + o * (a + L * (m + 0.5)), axis, o, (17, wide * 0.6, L - 4), T)
    w.ring(c, axis, 20, 17, wide + 8, 10, GOLD if T != GOLD else JADE); w.plate(c + axis * 7, axis, u, (17, wide + 10, 17), U if U else RUBY)


def wheels(w):
    w.part = "wheel"; f = lambda c: W.unit(np.array([-0.25 * c[0] / 800, -0.25 * c[1] / 800, 1.0]))
    for x, y, z, R, n, T in ((-760.0, 250.0, 330.0, 205, 34, GOLD), (-690.0, -170.0, 420.0, 165, 28, JADE), (760.0, -210.0, 330.0, 215, 36, GOLD), (700.0, 210.0, 430.0, 150, 26, RUBY), (330.0, 650.0, 430.0, 175, 30, GOLD), (-60.0, 720.0, 380.0, 150, 26, JADE), (-440.0, -640.0, 430.0, 175, 30, RUBY), (-90.0, -760.0, 370.0, 160, 28, GOLD), (610.0, 560.0, 120.0, 190, 32, JADE), (-560.0, 610.0, 130.0, 210, 34, GOLD), (640.0, -590.0, 60.0, 200, 32, JADE), (-760.0, -500.0, 60.0, 180, 30, GOLD)):
        c = np.array([x, y, z]); cog(w, c, f(c), R, n, T, 5 if R > 170 else 4)
    w.part = "small wheel"
    for x, y, z, R, n, T in ((-880.0, 30.0, 400.0, 62, 13, RUBY), (870.0, 30.0, 380.0, 66, 14, JADE), (160.0, 640.0, 560.0, 60, 12, RUBY), (-280.0, -640.0, 590.0, 58, 12, JADE), (480.0, -460.0, 470.0, 74, 15, RUBY), (-480.0, 440.0, 480.0, 70, 14, JADE)):
        c = np.array([x, y, z]); cog(w, c, f(c), R, n, T, 3, 30)
    w.part = "grain of sand"; c = np.array([-745.0, 30.0, 470.0]); orb(w, c, np.array([26, 32, 26]), 16, W.BLUE, 11)
    for q in range(8):
        b = math.tau * q / 8; o = np.array([math.cos(b), math.sin(b), 0]); w.plate(c + o * 58 + Z * 14, Z, o, (6, 6, 26), W.BLUE)


def fine(w):
    w.part = "balance wheel"; c = np.array([340.0, -700.0, 480.0]); f = W.unit(np.array([-0.1, 0.35, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.ring(c, f, 138, 18, 20, 34, RUBY)
    for q in range(14):
        b = math.tau * q / 14; o = s * math.cos(b) + u * math.sin(b); w.plate(c + o * 162, f, o, (17, 17, 24), GOLD)
    for e in (-1, 1):
        w.rod([c + s * 14 * e, c + s * 124 * e], 18, 16, 36, RUBY, normal=f)
    w.part = "spring like a snail shell"; c = np.array([20.0, 640.0, 660.0]); f = W.unit(np.array([0, -0.45, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); P = [c + (s * math.cos(0.33 * q) + u * math.sin(0.33 * q)) * (22 + 1.55 * q) for q in range(78)]; w.rod(P, 7, 22, 34, W.BLUE, normal=lambda p: W.unit(p - c + 0.01 * f)); w.part = "jewel"
    for x, y, z in ((-560.0, 60.0, 560.0), (575.0, 20.0, 560.0), (520.0, 400.0, 560.0), (-330.0, 600.0, 580.0), (170.0, -590.0, 640.0), (-620.0, -330.0, 560.0)):
        c = np.array([x, y, z]); w.ring(c, Z, 36, 13, 22, 14, GOLD); w.ring(c, Z, 17, 21, 20, 9, RUBY)
    w.part = "blue screw"
    for x, y, z in ((-500.0, 230.0, 620.0), (540.0, 190.0, 630.0), (-160.0, 560.0, 700.0), (420.0, -330.0, 700.0), (-440.0, -400.0, 680.0)):
        c = np.array([x, y, z]); w.ring(c, Z, 20, 20, 20, 11, JADE); w.plate(c + Z * 13, Z, W.unit(X + UP * math.sin(x)), (8, 7, 56), W.BLUE)
    w.part = "tweezers"; tip = np.array([-700.0, 20.0, 520.0])
    for e in (-1, 1):
        w.rod([tip + UP * 24 * e + X * 24, np.array([-560.0, -60.0 + 34 * e, 660.0]), np.array([-440.0, -170.0 + 44 * e, 800.0]), np.array([-330.0, -290.0 + 18 * e, 900.0])], 25, 14, 50, W.BLUE, normal=UP, taper=lambda t: 0.45 + 0.75 * t)
    w.part = "stick with a tuft"; w.rod([np.array([860.0, 420.0, 330.0]), np.array([600.0, 330.0, 640.0])], 19, 19, 60, GOLD, normal=UP); g = W.unit(np.array([-260.0, -90.0, 310.0]))
    for q in range(12):
        o = W.unit(g + 0.22 * np.array([math.cos(2.4 * q), math.sin(2.4 * q), 0])); w.plate(np.array([600.0, 330.0, 640.0]) + o * 50, W.unit(np.cross(o, X)), o, (7, 7, 76), RUBY)
    w.part = "chain"
    for q in range(26):
        t = q / 25; p = np.array([-880.0 + 330 * t, 560.0 + 180 * t - 240 * math.sin(math.pi * t) * 0.5, 300.0 + 200 * t])
        if np.linalg.norm(p) < 1110:
            w.plate(p, Z if q % 2 else UP, W.unit(np.array([330.0, 180.0 - 377 * math.cos(math.pi * t), 200.0])), (24, 13, 26), GOLD if q % 2 else JADE)


def salt(w):
    w.part = "small dry shrimp"; c = np.array([560.0, -560.0, 600.0])
    for q in range(9):
        b = 0.2 + 0.30 * q; p = c + np.array([math.cos(b) * 78, math.sin(b) * 78, 0]); w.plate(p, W.unit(Z + 0.3 * X), np.array([-math.sin(b), math.cos(b), 0]), (44 - 3.4 * q, 30 - 2 * q, 22), RUBY)
        w.plate(p - np.array([math.cos(b), math.sin(b), 0]) * 34, Z, np.array([math.cos(b), math.sin(b), 0]), (5, 5, 26), W.BLUE)
    for e in (-1, 1):
        w.rod([c + np.array([82.0, 0, 8 * e]), c + np.array([110.0, -60, 26 * e]), c + np.array([60.0, -130, 40 * e])], 6, 6, 32, RUBY, normal=Z)
    w.plate(c + np.array([84.0, 8, 20]), Z, UP, (11, 9, 11), W.BLUE); w.part = "barnacle"; c = np.array([-870.0, -330.0, 240.0]); f = W.unit(np.array([0.8, 0.1, 0.6]))
    for m in range(3):
        w.ring(c + f * 22 * m, f, 56 - 13 * m, 26, 15, 10, W.BLUE)
    w.part = "drop of sea water"; c = np.array([30.0, -580.0, 680.0]); orb(w, c, np.array([32, 40, 32]), 26, JADE, 9); w.plate(c + UP * 48, Z, UP, (13, 13, 26), JADE); w.part = "number the wrong way round"
    for q in range(12):
        b = math.pi / 2 - math.tau * q / 12; p = np.array([math.cos(b) * 800, math.sin(b) * 800, -230.0]); d = W.unit(p); o = np.array([math.cos(b), math.sin(b), 0]); w.plate(p, -Z, o, (24, 12, 130), RUBY)
        if q % 3 == 0:
            w.plate(p + np.cross(Z, o) * 40, Z, o, (24, 12, 130), RUBY)
    w.part = "face of the watch from behind"
    for m, R in enumerate((590.0, 690.0, 790.0, 890.0)):
        n = 36 + 6 * m
        for q in range(n):
            b = math.tau * (q + 0.5 * (m % 2)) / n; o = np.array([math.cos(b), math.sin(b), 0]); w.plate(o * R - Z * 260, Z, o, (math.tau * R / n - 6, 16, 94), W.BLUE)
    w.part = "case of the watch"
    for k in range(4):
        for q in range(50):
            b = math.tau * q / 50; o = np.array([math.cos(b), math.sin(b), 0]); z = -190.0 + 92 * k; w.plate(o * 1000 + Z * z, o, Z, (math.tau * 1000 / 50 - 6, 24, 86), GOLD if k in (0, 3) else JADE if q % 2 else W.BLUE)


def build(w):
    eye_of(w)
    wheels(w)
    fine(w)
    salt(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "white of the eye", "iris", "pupil", "light in the eye", "eye lid", "glass of the watch mender", "wheel", "small wheel", "grain of sand", "balance wheel", "spring like a snail shell", "jewel", "blue screw", "tweezers", "stick with a tuft", "chain", "small dry shrimp", "barnacle", "drop of sea water", "number the wrong way round", "face of the watch from behind", "case of the watch")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Cuckooclock", "membrane": "Threeturnsandstop", "cytoplasm": ("Cog", "rings"), "sky": "Tallclocks"}
FLORA = [
    {"species": "GooseBarnacle", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.49},
    {"species": "Coccolith", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.52},
    {"species": "Halimeda", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Pagurus", "element": "Mass", "count": 4},
    {"species": "Caddis", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
