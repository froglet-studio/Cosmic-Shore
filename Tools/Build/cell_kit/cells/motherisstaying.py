"""The great hall of Hrolf the Unreasonable, at tea time, on the second day."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "motherisstaying"
SEED = 5565
NAME = "His Mother Is Staying until Thursday"
DESCRIPTION = "They have wiped their feet. There were nine of them who said that they would rather be at sea. The core is the shield of Hrolf's father, which has been polished, and turned round, because there was a word on it. Hrolf has burned down eleven towns, and he has got a doily under his cup. She came on the Monday with one bag. She has not said anything. She only looked at the hooks, and at the bones on the floor, and at Bjorn, and she said, well, as long as you are happy. By the evening there were table cloths. Nobody has sung. They hold the cups by the handle, which is too small, and they put out one finger, and they pass things. Gunnar has asked if he might get down. She is knitting something for all of them, for the longship, with a hole for each horn. They are ever so frightened, and they have never slept so well."
ORIGIN = {
    "maker": "Hrolf's mother",
    "today": "who has not said anything",
    "needs": "a great round shield with a boss, rivets and painted parts, a long wooden hall with crossed beams that end in dragon heads, shields in a row along both walls, two long tables with white cloths, big men with horned helmets and plaited beards who hold very small cups, plates of small cakes on stands, a small old lady with a bun and glasses in a high chair with her knitting and a ball of wool, Hrolf with a napkin round his neck, and a floor of planks",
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


def great_shield(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); w.part = "boss of the shield"; w.ring(Z * 520, Z, 62, 60, 26, 16, GOLD); w.ring(Z * 556, Z, 34, 34, 24, 10, GOLD); w.plate(Z * 580, Z, UP, (28, 14, 28), RUBY); w.part = "rivet of the shield"
    for q in range(16):
        a = 2 * math.pi * (q + 0.5) / 16; p = f(math.cos(a) * 408, math.sin(a) * 408, 508); w.ring(p, W.unit(p), 13, 20, 13, 8, GOLD)
    w.part = "painted part of the shield"
    for R, n in ((128.0, 16), (206.0, 24), (284.0, 32), (356.0, 40)):
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; u = np.array([math.cos(a), math.sin(a), 0]); p = f(u[0] * R, u[1] * R, 485); b = a + 0.0022 * R; w.plate(p, W.unit(p), u, (2 * math.pi * R / n - 5, 14, 73), RUBY if int((b % (2 * math.pi)) / (math.pi / 4)) % 2 else W.BLUE)
    w.part = "rim of the shield"; w.ring(Z * 196, Z, 462, 70, 36, 40, GOLD); w.ring(Z * 110, Z, 500, 80, 26, 40, JADE); w.part = "back of the shield"
    for m in range(9):
        v = -1.2 + 0.3 * m; R = 474 * math.cos(v); n = max(6, int(2 * math.pi * R / 122))
        for q in range(n):
            a = 2 * math.pi * q / n; d = np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)])
            if d[2] < 0.1:
                w.plate(d * 474, d, np.array([-math.sin(a), 0, math.cos(a)]), (128, 14, 2 * math.pi * R / n - 6), JADE)


def viking(w, h, f, t, beard, k):
    s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "face of a Viking"
    for e in (-1, 1):
        w.plate(h + f * 52 * k + s * 19 * e * k + u * 6, f, u, (13 * k, 9, 14 * k), JADE if t != JADE else RUBY)
    w.plate(h + f * 58 * k - u * 10 * k, f, u, (17 * k, 18, 24 * k), GOLD if beard != GOLD else W.BLUE); w.part = "plaited beard"
    for q in (-1, 0, 1):
        o = h + f * (56 - 10 * abs(q)) * k + s * 27 * q * k - u * 34 * k; w.rod([o, o - UP * 34 * k + f * 6, o - UP * 72 * k + f * 6, o - UP * (104 - 16 * abs(q)) * k + f * 2], 27 * k, 22 * k, 32 * k, beard, normal=f, taper=lambda v: 1.1 - 0.6 * v)
    w.plate(h + f * 60 * k - u * 25 * k, f, s, (12 * k, 13, 72 * k), beard); w.part = "face of a Viking"; orb(w, h, 48 * k, 20, GOLD if beard != GOLD else W.BLUE, 10); w.part = "horned helmet"; w.ring(h + UP * 36 * k, UP, 52 * k, 20 * k, 16, 13, JADE); w.ring(h + UP * 57 * k, UP, 40 * k, 20 * k, 20, 11, JADE); w.plate(h + UP * 72 * k, UP, s, (40 * k, 13, 40 * k), JADE)
    for e in (-1, 1):
        w.rod([h + UP * 46 * k + s * 60 * e * k, h + UP * 58 * k + s * 94 * e * k, h + UP * 94 * k + s * 112 * e * k, h + UP * 134 * k + s * 104 * e * k], 27 * k, 25 * k, 38 * k, W.BLUE, normal=f, taper=lambda v: 1.15 - 0.8 * v)
    w.part = "Viking"
    for m in range(4):
        w.ring(h - UP * (72 + 42 * m) * k - f * 6, UP, (60, 76, 82, 82)[m] * k, 39 * k, 18, 13, t if m % 2 == 0 else GOLD if t != GOLD else RUBY)
    c = h - UP * 104 * k + f * 116 * k - s * 40 * k; w.rod([h - UP * 74 * k - s * 78 * k, h - UP * 126 * k - s * 92 * k + f * 50 * k, c - s * 18], 32 * k, 30 * k, 46 * k, t, normal=UP); w.part = "very small cup"; w.ring(c + UP * 10, UP, 12, 20, 8, 8, W.BLUE); w.ring(c - UP * 8, UP, 20, 7, 10, 9, RUBY)


def hall(w):
    T = (RUBY, JADE, GOLD, RUBY, JADE); B = (GOLD, RUBY, W.BLUE, GOLD, RUBY)
    for e in (-1, 1):
        f = W.unit(np.array([-0.62 * e, 0.0, 0.78]))
        for q in range(4):
            z = 420.0 - 235 * q; h = np.array([690.0 * e, -215.0, z])
            if np.linalg.norm(h) < 960:
                viking(w, h, f, T[(q + 2 * (e > 0)) % 5], B[(q * 2 + (e > 0)) % 5], 1.0)
        w.part = "small cake"
        for q in range(5):
            c = np.array([520.0 * e, -372.0, 470.0 - 235 * q])
            if 560 < np.linalg.norm(c) < 960:
                w.rod([c - UP * 8, c + UP * 40], 12, 12, 46, GOLD, normal=Z)
                for m, R in enumerate((44, 28)):
                    w.ring(c + UP * (2 + 44 * m), UP, R, 7, R * 0.9, 11, W.BLUE)
                    for v in range(6 - 2 * m):
                        a = 2 * math.pi * v / (6 - 2 * m); w.plate(c + UP * (16 + 44 * m) + np.array([math.cos(a), 0, math.sin(a)]) * R, UP, X, (17, 17, 17), RUBY if v % 2 else GOLD)
        w.part = "white table cloth"
        for q in range(11):
            z = 540.0 - 112 * q
            for x in (500.0, 588.0):
                p = np.array([x * e, -396.0, z])
                if 545 < np.linalg.norm(p) < 1030:
                    w.plate(p, UP, Z, (84, 14, 107), W.BLUE)
            p = np.array([452.0 * e, -440.0, z])
            if 545 < np.linalg.norm(p) < 1030:
                w.plate(p, X, Z, (74, 11, 107), W.BLUE); w.plate(p - UP * 50, X, Z + UP, (28, 10, 28), GOLD if q % 2 else RUBY)
        w.part = "shield on the wall"
        for q in range(6):
            c = np.array([800.0 * e, 80.0, 420.0 - 185 * q]); n = np.array([-1.0 * e, 0, 0])
            if np.linalg.norm(c) < 960:
                w.ring(c + n * 16, n, 21, 26, 18, 9, GOLD); t = T[(q + (e > 0)) % 3]
                for v in range(8):
                    a = 2 * math.pi * (v + 0.5) / 8; o = Z * math.cos(a) + UP * math.sin(a); w.plate(c + n * 8 + o * 50, n, o, (37, 12, 40), t if v % 2 else W.BLUE)
                w.ring(c + n * 6, n, 80, 18, 13, 16, GOLD if t != GOLD else JADE)
        w.part = "post of the hall"
        for q in range(5):
            z = 512.0 - 250 * q; x = 770.0 * e; H = min(250.0, math.sqrt(max(1, 1040 ** 2 - x * x - z * z)))
            if np.hypot(x, z) < 980:
                w.rod([np.array([x, y, z]) for y in np.linspace(max(GROUND, -H - 260), H, 9)], 44, 40, 92, GOLD if q % 2 else RUBY, normal=X)
        w.part = "plank of the wall"
        for q in range(10):
            for m in range(7):
                p = np.array([868.0 * e, -480.0 + 118 * m, 420.0 - 116 * q])
                if np.linalg.norm(p) < 1062:
                    w.plate(p, X, UP, (110, 15, 113), JADE if q % 2 else RUBY)
    w.part = "beam of the roof"
    for q in range(5):
        z = 480.0 - 230 * q
        for e in (-1, 1):
            P = [np.array([(770.0 - 850 * v) * e, 250.0 + 440 * v, z]) for v in np.linspace(0, 1.12, 11)]; P = [p for p in P if 560 < np.linalg.norm(p) < 1030]
            if len(P) > 2:
                w.rod(P, 46, 40, 84, GOLD if q % 2 else RUBY, normal=Z)
        if q == 0:
            w.part = "dragon head"
            for e in (-1, 1):
                b = np.array([-200.0 * e, 757.0, z]); w.rod([b, b + np.array([-50.0 * e, 40, 12]), b + np.array([-104.0 * e, 58, 36])], 44, 40, 48, JADE, normal=Z); w.plate(b + np.array([-146.0 * e, 50, 56]), UP, np.array([-0.9 * e, -0.2, 0.4]), (34, 28, 56), JADE); w.plate(b + np.array([-106.0 * e, 98, 40]), Z, UP, (12, 12, 32), GOLD)
            w.part = "beam of the roof"
    w.part = "old lady of the hall"; h = np.array([-300.0, -270.0, 650.0]); f = W.unit(np.array([0.3, 0.2, 0.9])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.ring(h + f * 43 + s * 17 * e + u * 3, f, 14, 9, 7, 10, W.BLUE); w.plate(h + f * 45 + s * 17 * e + u * 3, f, u, (8, 8, 9), RUBY)
    w.plate(h + f * 46 - u * 20, f, s, (8, 8, 18), RUBY); orb(w, h, 41, 17, GOLD, 10); w.part = "bun"; w.ring(h + UP * 38 - f * 6, UP, 37, 22, 18, 11, W.BLUE); orb(w, h + UP * 66 - f * 10, 21, 10, W.BLUE, 9); w.part = "old lady of the hall"
    for m in range(4):
        w.ring(h - UP * (58 + 36 * m), UP, (36, 48, 56, 66)[m], 33, 15, 12, RUBY if m % 2 == 0 else JADE)
    g = h - UP * 104 + f * 82; w.part = "knitting"
    for e in (-1, 1):
        w.rod([g + s * 62 * e + UP * 34, g, g - s * 34 * e - UP * 18], 8, 8, 44, GOLD, normal=f); w.rod([h - UP * 60 + s * 46 * e, h - UP * 100 + s * 66 * e + f * 34, g + s * 40 * e + UP * 8], 16, 15, 34, RUBY, normal=f)
    for i in range(4):
        for m in range(4):
            w.plate(g + s * (-36 + 24 * i) - UP * (18 + 24 * m) + f * 6, f, UP, (21, 9, 21), (JADE, W.BLUE)[(i + m) % 2])
    w.part = "ball of wool"; b = np.array([-120.0, GROUND + 66, 720.0])
    for ax in (UP, X, W.unit(np.array([1.0, 1, 0])), W.unit(np.array([1.0, -1, 0.6]))):
        w.ring(b, ax, 44, 26, 13, 12, JADE)
    w.rod([b + np.array([-40.0, 20, 0]), np.array([-190.0, -500, 710.0]), g - UP * 120 + s * 10], 7, 7, 44, JADE, normal=Z); w.part = "high chair"
    for e in (-1, 1):
        w.rod([h + s * 74 * e - f * 40 - UP * 300, h + s * 74 * e - f * 40 - UP * 150, h + s * 74 * e - f * 40, h + s * 74 * e - f * 40 + UP * 100], 22, 22, 90, GOLD, normal=f); orb(w, h + s * 74 * e - f * 40 + UP * 128, 18, 8, RUBY, 9)
    w.plate(h - UP * 210, UP, s, (120, 20, 170), GOLD); w.part = "napkin"; k = np.array([330.0, -225.0, 620.0]); q = W.unit(np.array([-0.3, 0.12, 0.9])); w.plate(k - UP * 118 + q * 98, q, UP + W.unit(np.cross(UP, q)), (78, 10, 78), W.BLUE); viking(w, k, q, RUBY, W.BLUE, 1.22); w.part = "plank of the floor"
    for i in range(-8, 9):
        for j in range(10):
            p = np.array([i * 92.0, GROUND - 6, 730.0 - 152 * j - 70 * (i % 2)])
            if np.linalg.norm(p) < 1052:
                w.plate(p, UP, Z, (86, 14, 146), W.BLUE if i % 3 else JADE)


def build(w):
    great_shield(w)
    hall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "boss of the shield", "rivet of the shield", "painted part of the shield", "rim of the shield", "back of the shield", "face of a Viking", "plaited beard", "horned helmet", "Viking", "very small cup", "small cake", "white table cloth", "shield on the wall", "post of the hall", "plank of the wall", "beam of the roof", "dragon head", "old lady of the hall", "bun", "knitting", "ball of wool", "high chair", "napkin", "plank of the floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Antlers", "membrane": "Hecametostay", "cytoplasm": ("Teacup", "rays"), "sky": "Eggtimers"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
