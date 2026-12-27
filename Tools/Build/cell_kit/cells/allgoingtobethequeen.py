"""The inside of the dressing up box, on a wet afternoon, just as the lid comes up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "allgoingtobethequeen"
SEED = 5476
NAME = "They Are All Going to Be the Queen"
DESCRIPTION = "There are three of them, and there is one of it. The core is the crown. It is cardboard, and gold paint, and wine gums. Two of the wine gums have been eaten and there are places where they were. They are looking at it. Nobody has moved yet. In a minute somebody is going to say that it was hers last time, and somebody is going to say that it is his house. The pirate's hat knows that nobody will want it. The left wing has come off the fairy. The bear is only the outside of a bear. He is lying at the bottom with nobody in him, and he does not mind who it is, so long as they get his arms the right way round. He has been hoping since Christmas. It has been grandfather twice, and grandfather is too big, and he sat down in the custard."
ORIGIN = {
    "maker": "the bear",
    "today": "who has been hoping since Christmas",
    "needs": "a great cardboard crown with points and balls and wine gums on its band and two gaps, a box with sides of painted paper that go away from you, a lid coming up with light under it, three faces looking over the edge, a bear's suit with nobody in it, a pirate's hat with a skull on, a cardboard sword bent in the middle, a pair of wings and one of them off, a wand with a star, a long wig in curls, a mask on a stick, a string of beads, a feather boa, a witch's hat, a cloak with moons on it, a pair of big shoes with bows, a false nose with glasses and a moustache, a tin drum, and a tail that has come off something",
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
def crown(w):
    n = 12; r = np.random.default_rng(3); w.part = "wine gum"
    for q in range(n):
        a = 2 * math.pi * q / n; o = np.array([math.sin(a), 0, math.cos(a)]); t = np.array([math.cos(a), 0, -math.sin(a)]); c = o * 566 - UP * 170
        if q in (1, 10):
            w.part = "place where a wine gum was"; w.ring(c - o * 6, o, 46, 13, 10, 12, W.BLUE); w.part = "wine gum"; continue
        T = (RUBY, JADE)[q % 2]
        for m in range(3):
            w.ring(c + o * (8 + 13 * m), o, 46 - 13 * m, 20, 14, 13 - 2 * m, T)
        w.plate(c + o * 50, o, t, (17, 8, 17), T)
    w.part = "band of the crown"; k = 48
    for m in range(4):
        for q in range(k):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / k; o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * 526 + UP * (-280 + 62 * m), o, np.array([math.cos(a), 0, -math.sin(a)]), (56, 26, 2 * math.pi * 526 / k - 5), W.BLUE if m in (0, 3) else GOLD)
    w.part = "point of the crown"
    for q in range(n):
        a = 2 * math.pi * q / n; o = np.array([math.sin(a), 0, math.cos(a)]); t = np.array([math.cos(a), 0, -math.sin(a)])
        for m in range(8):
            L = 250 * (1 - m / 8.4); g = W.unit(o + UP * 0.12); w.plate(o * (524 + 11 * m) + UP * (-32 + 54 * m), W.unit(o - UP * 0.2), t, (50, 22, L), GOLD)
    w.part = "ball on a point"
    for q in range(n):
        a = 2 * math.pi * q / n; o = np.array([math.sin(a), 0, math.cos(a)]); orb(w, o * 622 + UP * 432, 40, 24, RUBY if q % 2 else W.BLUE, 11)
    w.part = "lining of the crown"
    for i in range(420):
        v = 1 - 2 * (i + 0.5) / 420; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(d * 476, d, W.unit(np.cross(d, UP) + 0.01 * X), (64, 16, 66), RUBY if v > -0.1 else JADE)


def box_(w):
    for k in range(9):
        z = 540.0 - 126 * k
        for e in (-1, 1):
            for q in range(5):
                p = np.array([905.0 * e, -560.0 + 236 * q, z])
                if 640 < np.linalg.norm(p) < 1092:
                    w.part = "painted paper"; w.plate(p, X, UP, (110, 13, 222), JADE)
                    if (k + q) % 2 == 0 and np.linalg.norm(p) < 1040:
                        w.part = "star on the paper"
                        for j in range(5):
                            a = math.pi / 2 + 1.2566 * j; o = np.array([0, math.sin(a), math.cos(a)]); w.plate(p - X * 16 * e + o * 21, X, o, (15, 8, 34), W.BLUE)
        for q in range(6):
            p = np.array([-720.0 + 288 * q, -740.0, z - 20])
            if 640 < np.linalg.norm(p) < 1090:
                w.part = "floor of the box"; w.plate(p, UP, X, (108, 14, 270), W.BLUE if k % 2 else JADE)
    w.part = "lid coming up"
    for q in range(7):
        for m in range(4):
            p = np.array([-660.0 + 220 * q, 640.0 + 86 * m, -480.0 - 40 * m])
            if np.linalg.norm(p) < 1100:
                w.plate(p, W.unit(Z + UP * 0.4), X, (80, 24, 210), GOLD if m % 2 else RUBY)
    w.part = "light under the lid"
    for q in range(22):
        a = 0.25 + 2.64 * q / 21; o = np.array([math.cos(a), math.sin(a), 0])
        for m in range(2):
            p = o * (690 + 120 * m) + Z * -200
            if np.linalg.norm(p) < 1060:
                w.plate(p, Z, o, (8, 8, 90), W.BLUE)


def child(w, c, H, T, name, long):
    f = W.unit(np.array([-c[0] * 0.0011, -0.35, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); k = 1.0; w.part = "eye of " + name
    for e in (-1, 1):
        p = c + (s * 0.40 * e + u * 0.08 + f) * 100; w.ring(p + f * 9, f, 11, 12, 19, 8, JADE); w.ring(p, f, 27, 11, 17, 12, W.BLUE)
    w.part = "mouth of " + name; w.ring(c + (f * 1.02 - u * 0.48) * 100, f, 15, 13, 14, 9, RUBY); w.part = "hair of " + name; n = 16
    for q in range(n):
        a = (-0.9 if long else 0.1) + (math.pi + (1.8 if long else -0.2)) * q / (n - 1); o = s * math.cos(a) + u * math.sin(a); w.plate(c + o * 128 - f * 10, W.unit(o), np.cross(f, o), (66, 26, 30 if long else 20), H)
    if long:
        for e in (-1, 1):
            w.rod([c + s * 122 * e - u * 74, c + s * 140 * e - u * 180], 30, 26, 30, H, normal=f)
    w.part = "head of " + name; orb(w, c, np.array([100, 104, 94]), 50, T, 14); w.part = "finger of " + name
    for e in (-1, 1):
        for q in range(3):
            w.rod([c + s * (150 + 28 * q) * e - u * 60 + f * 20, c + s * (150 + 28 * q) * e - u * 116 + f * 32], 23, 22, 28, T, normal=f)


def clothes(w):
    child(w, np.array([-430.0, 610.0, 470.0]), RUBY, GOLD, "the first", True); child(w, np.array([0, 720.0, 400.0]), JADE, GOLD, "the second", False); child(w, np.array([430.0, 610.0, 470.0]), W.BLUE, GOLD, "the third", True); w.part = "bear with nobody in him"; c = np.array([0, -610.0, 690.0]); f = W.unit(np.array([0, 0.75, 1.0])); u = W.unit(UP - f * f[1])
    for e in (-1, 1):
        w.ring(c + X * 62 * e + u * 62, f, 20, 22, 16, 11, RUBY); w.plate(c + X * 30 * e + u * 16 + f * 70, f, X, (22, 12, 22), W.BLUE); w.rod([c + X * 80 * e - u * 20, c + X * 180 * e + u * 20, c + X * 280 * e - u * 10], 62, 32, 44, RUBY, normal=f); w.plate(c + X * 316 * e - u * 14, f, X, (66, 36, 34), GOLD)
    w.plate(c - u * 14 + f * 84, f, X, (26, 18, 34), W.BLUE); orb(w, c, np.array([82, 74, 62]), 40, RUBY, 13); w.part = "pirate's hat"; c = np.array([-640.0, 200.0, 640.0]); f = W.unit(np.array([0.45, 0, 1.0])); s = W.unit(np.cross(UP, f))
    for q in range(9):
        t = -1 + q / 4.0; h = 150 * (1 - 0.72 * t * t); w.plate(c + s * 118 * t + UP * (h / 2 - 46 + 34 * t * t), f, UP, (27, 26, h), JADE); w.plate(c + s * 118 * t + UP * (h - 42 + 34 * t * t), f, W.unit(s - UP * 1.4 * t), (11, 30, 36), W.BLUE)
    w.part = "skull on the hat"; k = c + UP * 24 + f * 30; orb(w, k, np.array([30, 27, 14]), 14, W.BLUE, 9)
    for e in (-1, 1):
        w.plate(k + s * 11 * e + f * 20, f, UP, (11, 8, 13), RUBY); w.plate(k - UP * 40 + f * 4, f, W.unit(s + UP * 0.4 * e), (9, 9, 84), W.BLUE)
    w.part = "sword bent in the middle"; c = np.array([640.0, 60.0, 660.0]); P = [c + np.array([20.0, -150, 0]), c + np.array([0, 30.0, 0]), c + np.array([-60.0, 170, 20])]; w.rod(P, 34, 11, 46, W.BLUE, normal=Z, taper=lambda t: 1 - 0.4 * t); w.plate(P[0] - UP * 10, Z, X, (20, 20, 116), GOLD); w.rod([P[0] - UP * 24, P[0] - UP * 86], 22, 20, 30, RUBY, normal=Z); w.part = "wing"
    for e, c in ((-1, np.array([740.0, 330.0, 500.0])), (1, np.array([-720.0, -120.0, 580.0]))):
        for m, (R, y) in enumerate(((92, 60), (62, -60))):
            for v in (0, 1):
                q = c + np.array([0, y, 0]); w.ring(q, W.unit(np.array([-c[0] * 0.0008, 0, 1.0])), R - 26 * v, 9 if v else 17, 8, 17, (W.BLUE, JADE)[v])
        w.rod([c + np.array([40.0 * e, 120, 0]), c + np.array([60.0 * e, -100, 0])], 11, 11, 40, GOLD, normal=Z)
    w.part = "wand with a star"; c = np.array([500.0, -330.0, 740.0]); g = W.unit(np.array([0.5, 1.0, 0])); w.rod([c - g * 130, c + g * 40], 12, 12, 42, W.BLUE, normal=Z)
    for q in range(5):
        a = math.pi / 2 + 1.2566 * q; o = np.array([math.cos(a), math.sin(a), 0]); w.plate(c + g * 86 + o * 34, Z, o, (28, 14, 48), GOLD); w.plate(c + g * 86 + o * 64, Z, o, (12, 14, 24), GOLD)


def oddments(w):
    r = np.random.default_rng(12); w.part = "wig in curls"; c = np.array([-560.0, -380.0, 690.0])
    for e in (-1, 0, 1):
        for q in range(6):
            w.ring(c + np.array([52.0 * e, 70 - 34 * q + 24 * (e == 0), 6 * math.sin(q)]), W.unit(UP + X * 0.3 * e), 22, 24, 13, 11, W.BLUE if q % 2 else GOLD)
    w.part = "mask on a stick"; c = np.array([690.0, -190.0, 660.0]); f = W.unit(np.array([-0.4, 0, 1.0])); s = W.unit(np.cross(UP, f))
    for e in (-1, 1):
        w.ring(c + s * 40 * e, f, 34, 24, 12, 13, RUBY); w.plate(c + s * 84 * e + UP * 34, f, W.unit(s * e + UP), (22, 11, 46), RUBY)
    w.rod([c + s * 76, c + s * 96 - UP * 170], 11, 11, 40, GOLD, normal=f); w.part = "string of beads"
    for q in range(30):
        a = 2 * math.pi * q / 30; orb(w, np.array([330.0 + 92 * math.cos(a), -520.0 + 52 * math.sin(a) + 14 * math.sin(3 * a), 760.0 + 10 * math.cos(2 * a)]), 9.5, 6, (W.BLUE, RUBY, GOLD)[q % 3], 7)
    w.part = "feather boa"; P = W.resample(np.array([[-300.0, -480.0, 770.0], [-410.0, -330.0, 760.0], [-470.0, -180.0, 740.0], [-600.0, -60.0, 700.0], [-540.0, 50.0, 720.0]]), 17.0)
    for i, p in enumerate(P[1:-1]):
        g = W.unit(P[i + 2] - P[i])
        for q in range(3):
            d = W.unit(np.cross(g, r.normal(size=3))); w.plate(p + d * 22, W.unit(np.cross(g, d)), W.unit(d + g * 0.3), (14, 5, 40), RUBY)
    w.part = "witch's hat"; c = np.array([560.0, 540.0, 560.0]); c = np.array([780.0, 480.0, 380.0]); g = W.unit(np.array([0.25, 1.0, 0.1])); w.ring(c, g, 74, 9, 36, 18, JADE)
    for m in range(6):
        w.ring(c + g * (16 + 25 * m) + X * 1.3 * m * m, g, 46 - 7.4 * m, 24, 11, max(6, 13 - m), RUBY if m == 0 else JADE)
    w.part = "cloak with moons on it"; c = np.array([-800.0, 330.0, 330.0])
    for i in range(5):
        for j in range(6):
            p = c + np.array([20.0 * math.sin(j * 1.6), 60 - 62 * i, 60 * j - 170]); 
            if 640 < np.linalg.norm(p) < 1060:
                w.plate(p, W.unit(X + Z * 0.5 * math.cos(j * 1.6)), UP, (55, 9, 57), RUBY)
    w.part = "moon on the cloak"
    for i, j in ((0, 1), (2, 3), (1, 4), (3, 1)):
        p = c + np.array([44.0, 60 - 62 * i, 60 * j - 170])
        for q in range(6):
            a = 1.0 + 0.65 * q; w.plate(p + np.array([0, math.sin(a), math.cos(a)]) * 18, X, np.array([0, math.cos(a), -math.sin(a)]), (9 - abs(q - 2.5) * 1.6, 7, 13), W.BLUE)
    w.part = "big shoe with a bow"
    for e in (-1, 1):
        c = np.array([110.0 * e - 40, -470.0, 800.0]); w.plate(c, UP, Z, (56, 30, 130), GOLD); w.plate(c + np.array([0, 20.0, -34]), UP, Z, (48, 30, 56), GOLD); w.plate(c + np.array([20.0, 26, 34]), UP, W.unit(X + Z * 0.5), (24, 13, 36), JADE); w.plate(c + np.array([-20.0, 26, 34]), UP, W.unit(X - Z * 0.5), (24, 13, 36), JADE)
    w.part = "false nose and glasses"; c = np.array([-330.0, 330.0, 760.0])
    for e in (-1, 1):
        w.ring(c + X * 40 * e, Z, 30, 11, 11, 13, W.BLUE); w.plate(c + np.array([26.0 * e, -52, 8]), Z, W.unit(X - UP * 0.35 * e), (19, 12, 46), RUBY)
    orb(w, c + np.array([0, -20.0, 20]), np.array([17, 24, 22]), 11, GOLD, 10); w.part = "tin drum"; c = np.array([700.0, -440.0, 560.0]); g = W.unit(np.array([-0.3, 0.6, 1.0]))
    for m in range(3):
        w.ring(c + g * (30 * m - 30), g, 76, 27, 12, 16, RUBY if m == 1 else GOLD)
    w.ring(c + g * 44, g, 36, 8, 66, 12, W.BLUE); w.part = "tail that has come off something"; w.rod([np.array([120.0, -690.0, 690.0]) + np.array([40.0 * q, 24 * math.sin(q * 1.1), 0]) for q in range(6)], 17, 17, 26, lambda q, n: GOLD if q % 2 else RUBY, normal=Z)


def build(w):
    crown(w)
    clothes(w)
    oddments(w)
    box_(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "wine gum", "place where a wine gum was", "band of the crown", "point of the crown", "ball on a point", "lining of the crown", "painted paper", "star on the paper", "floor of the box", "lid coming up", "light under the lid", "eye of the first", "head of the first", "eye of the second", "head of the second", "eye of the third", "head of the third", "bear with nobody in him", "pirate's hat", "skull on the hat", "sword bent in the middle", "wing", "wand with a star", "wig in curls", "mask on a stick", "string of beads", "feather boa", "witch's hat", "cloak with moons on it", "big shoe with a bow", "false nose and glasses", "tin drum", "tail that has come off something")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Jackinthebox", "membrane": "Bunting", "cytoplasm": ("Confetti", "streams"), "sky": "Lanterns"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Dahlia", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.59},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Ladybird", "element": "Space", "count": 2},
]
HIVES = []
