"""The lane between the beach huts at Wetherby on Sea, on the first warm day."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "numbernine"
SEED = 5556
NAME = "Number Nine Has Been Let to a Walrus"
DESCRIPTION = "It is the same people every year. The core is the beach ball that belongs to number four. At eleven o'clock they all take the padlock off, and open the doors, and get the chair out, and put the kettle on, and sit there in the doorway looking at the people opposite. Nobody goes down to the sea. You can hear it from here, and that is near enough. Then in March the Hendersons gave up number nine. It was let to somebody by post. He signed with a sort of smudge. He came up the steps this morning, wet, with a bucket, and he sat down in the doorway and it creaked, and there was a silence all along the row. Then he took the lid off the bucket, and got out a cup and a saucer, and crooked one flipper, and looked at the people opposite. They have asked him to be on the committee."
ORIGIN = {
    "maker": "number nine",
    "today": "who has been asked to be on the committee",
    "needs": "a beach ball with wide stripes, two rows of beach huts with pointed roofs, striped boards, open doors, steps and numbers, a person in a hat with a cup in each doorway, a walrus with tusks and whiskers in the nearest one with a cup and saucer and a bucket of fish, deck chairs, a string of flags, a sand castle with a flag, gulls, a lane of planks with sand on both sides and three rows of waves at the end",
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


def beach_ball(w):
    A = W.unit(np.array([0.35, 0.8, 0.48])); a0 = W.unit(np.cross(A, X)); b0 = np.cross(A, a0); w.part = "end of the beach ball"
    for e in (-1, 1):
        w.ring(A * 484 * e, A, 44, 16, 54, 12, RUBY)
    w.part = "beach ball"; T = (RUBY, W.BLUE, GOLD, W.BLUE, JADE, W.BLUE)
    for m in range(13):
        v = -1.29 + 0.215 * m; R = 484 * math.cos(v); n = max(6, 6 * round(2 * math.pi * R / 6 / 100))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; u = a0 * math.cos(a) + b0 * math.sin(a); d = u * math.cos(v) + A * math.sin(v); w.plate(d * 480, d, np.cross(A, u), (98, 14, 2 * math.pi * R / n - 5), T[int(q * 6 / n)])


def person(w, h, f, t, hat):
    s = W.unit(np.cross(UP, f)); w.part = "neighbour"
    for e in (-1, 1):
        w.plate(h + f * 42 + s * 15 * e, f, UP, (11, 9, 12), RUBY if t != RUBY else JADE)
    w.plate(h + f * 42 - UP * 18, f, s, (9, 9, 22), RUBY if t != RUBY else JADE); orb(w, h, 37, 15, GOLD if t != GOLD else W.BLUE, 10); w.part = "sun hat"; w.ring(h + UP * 30, UP, 56, 10, 26, 12, hat); w.ring(h + UP * 50, UP, 26, 28, 14, 9, hat); w.part = "neighbour"
    for m in range(4):
        w.ring(h - UP * (54 + 32 * m), UP, (34, 44, 50, 54)[m], 29, 14, 11, t)
    c = h - UP * 76 + f * 74 + s * 20; w.rod([h - UP * 58 + s * 42, h - UP * 92 + s * 56 + f * 36, c], 15, 14, 34, GOLD if t != GOLD else W.BLUE, normal=UP); w.part = "cup"; w.ring(c + UP * 12, UP, 14, 22, 8, 8, W.BLUE if t != W.BLUE else GOLD)


def walrus(w, h, f):
    s = W.unit(np.cross(UP, f)); w.part = "tusk"
    for e in (-1, 1):
        w.rod([h + f * 74 + s * 26 * e - UP * 38, h + f * 82 + s * 30 * e - UP * 90, h + f * 72 + s * 26 * e - UP * 136], 21, 19, 48, W.BLUE, normal=f, taper=lambda t: 1 - 0.5 * t)
    w.part = "whiskered lip of the walrus"
    for e in (-1, 1):
        orb(w, h + f * 62 + s * 30 * e - UP * 18, 32, 12, GOLD, 10)
        for q in range(3):
            w.plate(h + f * 92 + s * (62 + 6 * q) * e - UP * (4 + 17 * q), f, s + UP * 0.15 * (1 - q) * e, (6, 6, 42), W.BLUE)
    w.plate(h + f * 82 + UP * 14, f, s, (18, 14, 26), RUBY); w.part = "eye of the walrus"
    for e in (-1, 1):
        w.ring(h + f * 62 + s * 32 * e + UP * 34, f, 13, 10, 9, 8, W.BLUE); w.plate(h + f * 68 + s * 32 * e + UP * 34, f, UP, (11, 9, 11), RUBY)
    w.part = "walrus"; orb(w, h, 68, 28, JADE, 12)
    for m in range(5):
        w.ring(h - UP * (92 + 38 * m), UP, (74, 90, 100, 104, 100)[m], 35, 17, 14, JADE)
    w.part = "flipper"; c = h - UP * 120 + f * 134 - s * 40; w.rod([h - UP * 104 - s * 86, h - UP * 140 - s * 116 + f * 50, c - s * 12], 34, 16, 48, JADE, normal=UP); w.rod([h - UP * 104 + s * 86, h - UP * 170 + s * 118 + f * 34, h - UP * 236 + s * 106 + f * 74], 36, 16, 50, JADE, normal=f); w.part = "cup and saucer"; w.ring(c + UP * 6, UP, 32, 8, 14, 11, GOLD); w.ring(c + UP * 26, UP, 17, 28, 9, 9, W.BLUE); w.part = "bathing cap"; w.ring(h + UP * 70, UP, 50, 18, 18, 13, RUBY); w.ring(h + UP * 89, UP, 34, 17, 18, 10, RUBY); w.plate(h + UP * 106, UP, s, (26, 14, 26), GOLD)


def hut(w, e, z, t, no):
    n = np.array([-1.0 * e, 0, 0]); x = 640.0; F = GROUND + 60; w.part = "number of the hut"; write_(w, str(no), np.array([(x - 22) * e, F + 332, z]), n, UP, 11, 9, GOLD if t != GOLD else RUBY); w.part = "roof of the hut"
    for j in (-1, 1):
        for i in range(3):
            for m in range(2):
                p = np.array([(x + 6 + 96 * m) * e, F + 392 - 50 * i, z + (28 + 42 * i) * j]); w.plate(p, W.unit(UP + Z * 1.2 * j), X, (62, 16, 92), RUBY if t != RUBY else GOLD) if np.linalg.norm(p) < 1060 else None
    w.part = "board of the hut"
    for i in range(6):
        o = -100 + 40 * i; H = 340 - abs(o) * 0.95; c = t if i % 2 else W.BLUE
        for lo, hi in ((0, 86), (90, 176), (180, 262), (264, H)) if abs(o) > 61 else ((264, H),):
            if hi - lo > 12:
                w.plate(np.array([x * e, F + (lo + hi) / 2, z + o]), n, UP, (37, 16, hi - lo - 4), c if c != W.BLUE or t != W.BLUE else JADE)
    for j in (-1, 1):
        for i in range(3):
            for m in range(3):
                p = np.array([(x + 34 + 52 * i) * e, F + 43 + 88 * m, z + 118 * j]); w.plate(p, Z, UP, (48, 14, 84), t if (i + m) % 2 else W.BLUE) if np.linalg.norm(p) < 1060 else None
        w.part = "open door"; w.plate(np.array([(x - 36) * e, F + 66, z + 72 * j]), Z, X, (118, 12, 58), t); w.plate(np.array([(x - 36) * e, F + 190, z + 72 * j]), Z, X, (118, 12, 58), t); w.part = "board of the hut"
    w.part = "step of the hut"; w.plate(np.array([(x - 58) * e, F - 20, z]), UP, Z, (72, 18, 130), W.BLUE); w.plate(np.array([(x - 122) * e, F - 42, z]), UP, Z, (46, 18, 130), GOLD); w.part = "floor of the hut"; w.plate(np.array([(x + 60) * e, F - 14, z]), UP, Z, (130, 16, 200), GOLD)


def lane(w):
    T = (RUBY, GOLD, JADE, RUBY, GOLD); f0 = lambda e: W.unit(np.array([-0.8 * e, 0.0, 0.6])); walrus(w, np.array([-575.0, -250.0, 520.0]), W.unit(np.array([0.62, 0.05, 0.78])))
    for e in (-1, 1):
        for q in range(5):
            z = 520.0 - 262 * q
            if np.hypot(640, z) > 900:
                continue
            if not (e < 0 and q == 0):
                person(w, np.array([600.0 * e, GROUND + 60 + 212, z]), f0(e), T[(q + 1 + (e > 0)) % 5], T[(q + 3) % 5]); w.part = "deck chair"; w.plate(np.array([612.0 * e, GROUND + 74, z]), UP, X, (110, 20, 90), W.BLUE)
            hut(w, e, z, T[(q + 2 * (e > 0)) % 5], 9 - 2 * q if e < 0 else 8 - 2 * q)
    w.part = "bucket"; c = np.array([-330.0, GROUND + 60, 660.0]); w.ring(c, UP, 40, 66, 12, 12, RUBY); w.part = "fish in the bucket"
    for q in range(3):
        w.rod([c + np.array([-16 + 16 * q, 20, 0]), c + np.array([-26 + 26 * q, 90, 8])], 22, 13, 38, W.BLUE, normal=Z); w.plate(c + np.array([-30 + 30 * q, 118, 8]), Z, X, (18, 10, 36), GOLD)
    w.part = "sand castle"; c = np.array([330.0, GROUND + 34, 690.0])
    for i in (-1, 1):
        for j in (-1, 1):
            w.ring(c + np.array([58 * i, 20, 44 * j]), UP, 26, 84, 14, 9, GOLD)
            for k in range(4):
                a = math.pi / 2 * k; w.plate(c + np.array([58 * i + 26 * math.cos(a), 72, 44 * j + 26 * math.sin(a)]), UP, X, (13, 16, 13), GOLD)
    w.plate(c, Z, X, (54, 70, 84), GOLD); w.part = "flag of the sand castle"; w.rod([c + UP * 40, c + UP * 160], 7, 7, 56, W.BLUE, normal=Z); w.plate(c + np.array([26, 146, 0]), Z, X, (32, 7, 44), RUBY); w.part = "gull"; g = np.array([210.0, GROUND + 74, 740.0]); orb(w, g, 32, 13, W.BLUE, 10); orb(w, g + np.array([-22.0, 44, 20]), 20, 10, W.BLUE, 8); w.plate(g + np.array([-34.0, 42, 48]), UP, np.array([-0.4, 0, 1.0]), (10, 10, 30), GOLD); w.plate(g + np.array([40.0, 8, -10]), UP, X, (34, 9, 50), JADE)
    for v in (-1, 1):
        w.rod([g + np.array([11 * v, -30, 0]), g + np.array([11 * v, -66, 0])], 6, 6, 30, GOLD, normal=Z)
    w.part = "gull in the air"
    for x, y, z, k in ((-420.0, 420.0, 470.0, 1.0), (300.0, 520.0, 380.0, 0.8), (520.0, 330.0, 330.0, 0.9), (-640.0, 540.0, 100.0, 1.0), (60.0, 700.0, 300.0, 0.7)):
        g = np.array([x, y, z]); d = W.unit(np.array([0.7, 0.1, 0.55])); s = W.unit(np.cross(UP, d) + UP * 0.35); w.rod([g - d * 56 * k, g, g + d * 56 * k], 32 * k, 26 * k, 54 * k, W.BLUE, normal=UP); w.plate(g + d * 96 * k, UP, d, (12, 11, 26), GOLD)
        for e in (-1, 1):
            w.rod([g + s * 26 * e * k, g + s * 90 * e * k + UP * 50 * k, g + s * 170 * e * k + UP * 34 * k, g + s * 230 * e * k + UP * 4 * k], 44 * k, 10, 60 * k, W.BLUE if x < 0 else JADE, normal=UP, taper=lambda t: 1 - 0.55 * t)
    w.part = "small flag"
    for z in (330.0, -330.0):
        for q in range(15):
            u = (q - 7) / 7; p = np.array([590 * u, 480 + 60 * u * u, z + (0 if abs(u) > 0.2 else 0)])
            if np.linalg.norm(p) > 560:
                w.plate(p, Z, UP + X * 1.0, (38, 9, 38), (RUBY, W.BLUE, JADE, GOLD)[q % 4]); w.plate(p + UP * 32, UP, X, (7, 7, 78), W.BLUE)
    w.part = "plank of the lane"
    for j in range(24):
        z = 840.0 - 62 * j
        for i in (-1, 1):
            p = np.array([98.0 * i, GROUND, z])
            if np.linalg.norm(p) < 1050:
                w.plate(p, UP, X, (52, 18, 188), W.BLUE if j % 2 else JADE)
    w.part = "sand"
    for e in (-1, 1):
        for i in range(4):
            for j in range(12):
                p = np.array([(248.0 + 104 * i) * e, GROUND - 6 + 7 * math.sin(i * 2 + j), 740.0 - 116 * j])
                if np.linalg.norm(p) < 1050:
                    w.plate(p, W.unit(UP + X * 0.05 * math.sin(j + i)), Z, (98, 15, 110), GOLD if (i + j) % 3 else W.BLUE)
    w.part = "wave of the sea"
    for m in range(3):
        for q in range(13):
            p = np.array([-600.0 + 100 * q, GROUND + 90 + 74 * m + 16 * math.sin(q * 1.4 + m), -690.0 - 70 * m])
            if np.linalg.norm(p) < 1050:
                w.plate(p, Z, X, (62, 26, 94), JADE if (q + m) % 2 else W.BLUE)


def build(w):
    beach_ball(w)
    lane(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "end of the beach ball", "beach ball", "neighbour", "sun hat", "cup", "tusk", "whiskered lip of the walrus", "eye of the walrus", "walrus", "flipper", "cup and saucer", "bathing cap", "number of the hut", "roof of the hut", "board of the hut", "open door", "step of the hut", "floor of the hut", "deck chair", "bucket", "fish in the bucket", "sand castle", "flag of the sand castle", "gull", "gull in the air", "small flag", "plank of the lane", "sand", "wave of the sea")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Sandcastle", "membrane": "Ripples", "cytoplasm": ("Teacup", "streams"), "sky": "Witheverything"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Osprey", "element": "Mass", "count": 4},
    {"species": "Pelican", "element": "Time", "count": 3},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Egret", "element": "Space", "count": 4},
]
HIVES = []
