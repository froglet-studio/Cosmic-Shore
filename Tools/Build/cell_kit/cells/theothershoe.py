"""A tall thin house with the front off, at ten past eleven at night."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "theothershoe"
SEED = 5501
NAME = "They Are All Waiting for the Other One"
DESCRIPTION = "Mr Tanaka lives at the top, and he has been on his feet all day. He sat down on the bed and he took off a shoe, and he let it drop. The core is the other one. It is hanging from his toe. He has gone to sleep. Underneath him there are eleven people and a dog, and they were all nearly off, and they all heard the first one. They are lying there with their eyes open, looking at the ceiling. The dentist has got his fingers in his ears. The lady with the harp has put down the harp. Somebody is counting. It is only a shoe. Any minute now it is going to go, and there will be a bump, and they can all turn over. A quarter of an hour ago the baby said it. She has never said a word before. She sat up in the cot, and she pointed at the ceiling, and she said it very clearly, and nobody has told him yet."
ORIGIN = {
    "maker": "the clothes moth",
    "today": "who has gone up to give it a push",
    "needs": "a very big lace-up shoe hanging by its heel from a toe in a sock, a thick sole with stitches, floors of a tall house in rows that go away from you on both sides with beds and people lying in them with their eyes open, a lamp by every bed, a sleeping man's foot and leg, the first shoe on its side on the floor, a baby in a cot who points up, a dog with its ears up, a harp, a clock at ten past eleven, a moon, letters Z going up, and a moth who pushes",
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
def shoe(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]); w.part = "shoe lace"
    for m in range(5):
        y = 330.0 - 104 * m; z = 548 + 6 * m - 0.0004 * y * y
        w.rod([np.array([-150.0, y, z - 26]), np.array([0, y - 30, z + 20]), np.array([150.0, y - 60, z - 26])], 26, 24, 50, W.BLUE, normal=Z); w.rod([np.array([150.0, y, z - 6]), np.array([36.0, y - 24, z + 46])], 26, 24, 50, W.BLUE, normal=Z)
    w.part = "bow of the lace"; c = np.array([0, 380.0, 580.0])
    for e in (-1, 1):
        w.rod([c, c + np.array([96.0 * e, 80, 30]), c + np.array([190.0 * e, 54, 30]), c + np.array([150.0 * e, -26, 24]), c + np.array([20.0 * e, -8, 20])], 27, 24, 40, W.BLUE, normal=Z); w.rod([c + np.array([10.0 * e, -20, 30]), c + np.array([84.0 * e, -120, 50]), c + np.array([120.0 * e, -220, 40])], 24, 21, 42, W.BLUE, normal=Z)
    w.part = "eyelet"
    for m in range(5):
        for e in (-1, 1):
            y = 340.0 - 112 * m; p = np.array([196.0 * e, y, 0]); p[2] = math.sqrt(max(100.0, 512 ** 2 - p[0] ** 2 - y * y * 0.9)); w.ring(p, W.unit(p), 24, 24, 15, 9, GOLD)
    w.part = "stitch of the sole"
    for q in range(38):
        a = 2 * math.pi * q / 38; w.plate(np.array([math.cos(a) * 500 - 210 * (math.cos(a) < 0) * abs(math.cos(a)), -312.0, math.sin(a) * 476]), W.unit(np.array([math.cos(a), 0.4, math.sin(a)])), W.unit(np.array([-math.sin(a), 0, math.cos(a)])), (18, 17, 46), GOLD)
    w.part = "sole of the shoe"
    for m in range(2):
        for q in range(34):
            a = 2 * math.pi * (q + 0.5 * m) / 34; w.plate(np.array([math.cos(a) * 486 - 210 * (math.cos(a) < 0) * abs(math.cos(a)), -352.0 - 44 * m, math.sin(a) * 462]), W.unit(np.array([math.cos(a), 0, math.sin(a)])), W.unit(np.array([-math.sin(a) * 1.1, 0, math.cos(a)])), (42, 52, 96), W.BLUE if m else JADE)
    w.part = "heel of the shoe"
    for m in range(3):
        for q in range(7):
            a = -1.3 + 2.6 * q / 6; w.plate(np.array([240 + math.cos(a) * 240, -442.0 - 44 * m, math.sin(a) * 350]), W.unit(np.array([math.cos(a), 0, math.sin(a)])), W.unit(np.array([-math.sin(a), 0, math.cos(a)])), (41, 46, 124), RUBY if m % 2 else JADE)
    w.part = "toe of the shoe"; c = np.array([-390.0, -170.0, 60.0]); R = np.array([330.0, 200.0, 390.0])
    for i in range(170):
        v = 1 - 2 * (i + 0.5) / 170; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); p = c + d * R
        if d[0] < 0.35 and d[1] > -0.62 and np.linalg.norm(p) > 500:
            w.plate(p, W.unit(d / R), W.unit(np.cross(d, UP) + 0.01 * X), (70, 20, 72), RUBY)
    w.part = "leather of the shoe"
    for m in range(14):
        b = -0.90 + 0.155 * m; R1 = 488 * math.cos(b); n = max(7, int(2 * math.pi * R1 / 96))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = f(a, b); lace = d[2] > 0 and abs(d[0]) < 0.30 and d[1] > -0.35; w.plate(d * 484, d, np.array([math.cos(a), 0, -math.sin(a)]), (76, 18, 2 * math.pi * R1 / n - 5), GOLD if lace else RUBY)


def foot(w):
    w.part = "toe in a sock"; b = np.array([330.0, 640.0, 60.0])
    for m in range(6):
        w.ring(b + np.array([44.0 * m, 24 * m, 0]), W.unit(np.array([1.0, 0.5, 0])), 86 + 5 * m, 46, 24, 14, W.BLUE if m % 2 else JADE)
    orb(w, np.array([270.0, 606.0, 70.0]), 56, 24, GOLD, 12); w.part = "leg of a sleeping man"; w.rod([np.array([600.0, 780.0, 60.0]), np.array([760.0, 620.0, 40.0])], 120, 100, 60, JADE, normal=Z); w.part = "sleeping man"; c = np.array([-540.0, 520.0, 560.0]); f = W.unit(np.array([0.3, -0.2, 1.0])); s = W.unit(np.array([0.5, 0.85, 0.0])); s = W.unit(s - f * np.dot(s, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.rod([c + (s * (0.40 * e + 0.18 * t) + u * (0.10 - 0.10 * (1 - t * t)) + f * 1.02) * 92 for t in (-1.0, 0.0, 1.0)], 12, 12, 20, RUBY, normal=f)
    w.ring(c + (f * 1.0 - u * 0.50) * 92, f, 13, 12, 13, 9, RUBY); orb(w, c, np.array([86, 86, 82]), 44, GOLD, 13); w.part = "pillow"
    for q in range(5):
        for m in range(3):
            w.plate(c - f * (60 + 26 * (1 - (q - 2) ** 2 / 4.0)) * 1.0 + s * (62 * q - 124) + u * (66 * m - 66), f, s, (62, 24, 58), W.BLUE)
    w.part = "letter Z going up"
    for q, k in enumerate((13.0, 16.0, 20.0)):
        write_(w, "Z", c + np.array([120.0 + 74 * q, 70 + 46 * q, 40]), Z, UP, k * 0.8, 12, GOLD)


def sleeper(w, c, e, k, T):
    f = W.unit(np.array([-0.8 * e, 0.1, 0.9])); s = W.unit(np.cross(UP, f)); w.part = "bed"
    w.plate(c - UP * 30, UP, Z, (118, 17, 176), GOLD); w.plate(c - UP * 6 - Z * 24, UP, Z, (110, 24, 118), T); w.plate(c + np.array([0, 14.0, -92]), Z, X, (76, 11, 120), GOLD); h = c + np.array([-10.0 * e, 46, 54]); w.part = "wide open eye"
    for g in (-1, 1):
        p = h + (s * 0.42 * g + f * 0.98 + UP * 0.24) * 40; w.ring(p + f * 6, f, 5, 8, 9, 6, JADE if T != JADE else RUBY); w.ring(p, f, 14, 8, 9, 8, W.BLUE)
    w.part = "neighbour in bed"; orb(w, h, np.array([38, 38, 38]) * 1.0, 17, GOLD, 10); w.ring(h - Z * 24, Z, 40, 18, 11, 9, (RUBY, W.BLUE, JADE)[k % 3]); w.part = "lamp by the bed"; p = c + np.array([-44.0 * e, 26, -74]); w.ring(p + UP * 40, UP, 21, 28, 8, 8, W.BLUE if k % 2 else GOLD); w.rod([p - UP * 20, p + UP * 24], 8, 8, 24, RUBY, normal=X)


def house(w):
    k = 0
    for lv, y in enumerate((-640.0, -350.0, -60.0, 230.0)):
        for e in (-1, 1):
            for q in range(5):
                z = 470.0 - 236 * q; p = np.array([850.0 * e, y, z])
                if 670 < np.linalg.norm(p) < 1060:
                    w.part = "floor of the house"; w.plate(p - UP * 46, UP, Z, (250, 17, 230), JADE if (q + lv) % 2 else W.BLUE); w.part = "wall between two rooms"; w.plate(p + np.array([40.0 * e, 80, -114]), Z, UP, (170, 12, 220), RUBY if q % 2 else JADE)
                    if np.linalg.norm(p + UP * 90) < 1040 and np.linalg.norm(p + np.array([-60.0 * e, 0, 90])) > 640:
                        sleeper(w, p + np.array([-20.0 * e, 14, 0]), e, k, (RUBY, W.BLUE, JADE)[k % 3]); k += 1


def night(w):
    w.part = "first shoe"; c = np.array([-300.0, -590.0, 610.0]); orb(w, c, np.array([92, 44, 48]), 34, RUBY, 12); orb(w, c + np.array([-90.0, -10, 6]), np.array([56, 32, 44]), 18, RUBY, 11); w.plate(c + np.array([-20.0, 6, 56]), W.unit(Z + UP * 0.3), X, (84, 15, 250), W.BLUE); w.part = "baby who points up"; c = np.array([330.0, -560.0, 620.0]); h = c + UP * 60
    for e in (-1, 1):
        w.ring(h + np.array([20.0 * e, 10, 48]), Z, 7, 10, 13, 8, JADE); w.ring(h + np.array([20.0 * e, 10, 44]), Z, 20, 9, 9, 10, W.BLUE)
    w.ring(h + np.array([0, -22.0, 48]), Z, 9, 11, 9, 8, RUBY); orb(w, h, np.array([54, 50, 48]), 28, GOLD, 11); w.rod([h + np.array([0, 48.0, 10]), h + np.array([12.0, 74, 10]), h + np.array([-8.0, 88, 10])], 10, 10, 20, RUBY, normal=Z); orb(w, c - UP * 26, np.array([50, 46, 42]), 22, W.BLUE, 11); w.rod([c + np.array([-44.0, 0, 20]), c + np.array([-90.0, 60, 30]), c + np.array([-96.0, 130, 30])], 21, 21, 30, GOLD, normal=Z); w.rod([c + np.array([-96.0, 132, 30]), c + np.array([-98.0, 172, 30])], 11, 11, 20, GOLD, normal=Z); w.part = "bar of the cot"
    for q in range(9):
        w.plate(c + np.array([26.0 * q - 104, -50, 66]), Z, UP, (9, 9, 120), JADE)
    w.plate(c + np.array([0, 18.0, 66]), Z, X, (13, 13, 236), GOLD); w.part = "dog with its ears up"; c = np.array([20.0, -580.0, 640.0]); h = c + np.array([0, 62.0, 16])
    for e in (-1, 1):
        w.ring(h + np.array([17.0 * e, 8, 42]), Z, 6, 9, 11, 7, W.BLUE); w.plate(h + np.array([30.0 * e, 60, 0]), Z, W.unit(UP + X * 0.2 * e), (24, 13, 56), RUBY)
    w.plate(h + np.array([0, -14.0, 54]), Z, X, (20, 26, 34), W.BLUE); w.plate(h + np.array([0, -4.0, 72]), Z, X, (12, 11, 18), RUBY); orb(w, h, np.array([44, 42, 40]), 22, GOLD, 10); orb(w, c, np.array([48, 54, 42]), 24, GOLD, 11); w.part = "clock at ten past eleven"; c = np.array([560.0, 540.0, 600.0]); g = W.unit(np.array([-0.35, -0.2, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); hr = lambda a: u * math.cos(a) - s * math.sin(a) * np.sign(s[0]); w.ring(c, g, 100, 24, 20, 22, GOLD); w.part = "hand of the clock"
    for a, L in ((2 * math.pi * 11.17 / 12, 48), (2 * math.pi * 10 / 60, 76)):
        w.plate(c + g * 13 + hr(a) * L / 2, g, hr(a), (14, 8, L), RUBY)
    w.part = "face of the clock"
    for q in range(12):
        a = 2 * math.pi * q / 12; w.plate(c + g * 11 + hr(a) * 82, g, hr(a), (9 if q % 3 else 14, 8, 17), JADE)
    w.ring(c, g, 44, 10, 84, 15, W.BLUE); w.part = "moon"; orb(w, np.array([40.0, 960.0, 260.0]), 66, 34, W.BLUE, 13); w.part = "harp"; c = np.array([-690.0, -430.0, 590.0]); w.rod([c + np.array([-70.0, -110, 0]), c + np.array([-80.0, 120, 0]), c + np.array([-20.0, 150, 0]), c + np.array([40.0, 100, 0]), c + np.array([90.0, 130, 0])], 21, 21, 40, GOLD, normal=Z); w.rod([c + np.array([-70.0, -116, 0]), c + np.array([90.0, 124, 0])], 27, 25, 46, GOLD, normal=Z)
    for q in range(6):
        t = 0.12 + 0.13 * q; a = c + np.array([-70.0 + 160 * t, -116 + 240 * t + 20, 6]); w.rod([a, np.array([a[0] - 0, c[1] + 122 - 20 * math.sin(t * 5), a[2]])], 5, 5, 60, W.BLUE, normal=Z)
    w.part = "moth who pushes"; c = np.array([-330.0, 420.0, 600.0]); w.rod([c - UP * 40, c + UP * 34], 21, 21, 27, JADE, normal=Z)
    for e in (-1, 1):
        for y, L, a in ((18.0, 96, 0.4), (-14.0, 66, -0.5)):
            for m in range(3):
                w.plate(c + np.array([e * (22 + L * 0.5 * math.cos(a)), y + L * 0.5 * math.sin(a) + 20 * (m - 1), 4]), W.unit(Z + X * 0.4 * e), W.unit(np.array([e * math.cos(a), math.sin(a), 0])), (18, 8, L - 14 * abs(m - 1)), W.BLUE if m != 1 else GOLD)


def build(w):
    shoe(w)
    foot(w)
    night(w)
    house(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shoe lace", "bow of the lace", "eyelet", "stitch of the sole", "sole of the shoe", "heel of the shoe", "toe of the shoe", "leather of the shoe", "toe in a sock", "leg of a sleeping man", "sleeping man", "pillow", "letter Z going up", "bed", "wide open eye", "neighbour in bed", "lamp by the bed", "floor of the house", "wall between two rooms", "first shoe", "baby who points up", "bar of the cot", "dog with its ears up", "clock at ten past eleven", "hand of the clock", "face of the clock", "moon", "harp", "moth who pushes")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Countingsheep", "membrane": "Mindthepiano", "cytoplasm": ("Sock", "streams"), "sky": "Goingover"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
