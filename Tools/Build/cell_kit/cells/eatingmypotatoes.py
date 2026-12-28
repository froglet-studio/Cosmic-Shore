"""A vegetable patch on San Juan Island, between Britain and America, in the summer of 1859."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "eatingmypotatoes"
SEED = 5530
NAME = "It Was Eating My Potatoes"
DESCRIPTION = "This is all true. The core is the potato. The pig was British and the potatoes were American, and nobody could say whose island it was, because the map had a line on it that went through the middle of the channel, and there are two channels. The pig got into the patch and ate some, and it had been told, and the man who had dug the patch was cross. He offered ten dollars. The other man said a hundred. He said, it was eating my potatoes, and the answer to that was, it is up to you to keep your potatoes out of my pig. So the Americans sent sixty-six soldiers. The British sent three warships. By August there were four hundred and sixty-one men with fourteen cannons, facing five ships with seventy guns and more than two thousand men. The admiral was told to land and push them off. He said that he would not start a war over a squabble about a pig. Then they waited to hear what to do. It took twelve years. They went to each other's birthdays, and they had races."
ORIGIN = {
    "maker": "the pig",
    "today": "in happier times",
    "needs": "one enormous potato with eyes, shoots and a bite out of it, a very round pig with a curly tail, a snout and floppy ears who looks at it, rows of potato plants with flowers on ridges, two lines of soldiers face to face, some in tall hats and some in flat ones, cannons on wheels, two tall ships with masts and square sails, two flag poles with flags, stripes of soil and grass and a table with a cake and candles on it",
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
def lump(d):
    """How far out the skin of the potato is, in direction D."""
    return 1.0 + 0.055 * math.sin(3.1 * d[0] + 1.0) * math.cos(2.3 * d[1]) + 0.035 * math.sin(4.7 * d[2] + 2.0 * d[1])


BITE = W.unit(np.array([-0.52, 0.46, 0.72]))


def potato(w):
    r = np.random.default_rng(2); w.part = "eye of the potato"
    for x, y in ((0.10, 0.10), (0.52, 0.32), (0.44, -0.38), (-0.28, -0.42), (0.02, 0.62), (-0.60, -0.10), (0.75, -0.05)):
        d = np.array([x, y, math.sqrt(max(0.02, 1 - x * x - y * y))]); p = d * 506 * lump(d); w.ring(p, d, 30, 20, 16, 11, RUBY); w.plate(p, d, UP, (22, 14, 22), JADE)
    w.part = "shoot"
    for x, y, l in ((0.52, 0.32, 1.0), (0.02, 0.62, 1.2), (0.44, -0.38, 0.8), (-0.60, -0.10, 0.9)):
        d = np.array([x, y, math.sqrt(1 - x * x - y * y)]); p = d * 520 * lump(d); w.rod([p, p + d * 70 * l + UP * 40, p + d * 90 * l + UP * 130 * l, p + d * 70 * l + UP * 190 * l], 26, 24, 38, W.BLUE, normal=Z, taper=lambda t: 1 - 0.5 * t)
        for e in (-1, 1):
            w.plate(p + d * 70 * l + UP * 200 * l + X * 24 * e, Z, W.unit(X * e + UP * 0.6), (26, 9, 46), JADE)
    w.part = "bite out of it"; c = BITE * 470; s = W.unit(np.cross(UP, BITE)); u = np.cross(BITE, s)
    for m in range(4):
        n = (5, 11, 17, 22)[m]; R = 26 + 50 * m
        for q in range(n):
            a = 2 * math.pi * q / n; o = s * math.cos(a) + u * math.sin(a); p = BITE * (446 + 6 * m * m * 0.6) + o * R; w.plate(p, W.unit(BITE - o * 0.12 * m), np.cross(BITE, o), (47, 12, 2 * math.pi * R / n - 4), W.BLUE)
    w.part = "skin of the potato"
    for m in range(20):
        b = -1.47 + 0.155 * m; n = max(6, int(2 * math.pi * 500 * math.cos(b) / 84))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)])
            if d @ BITE > 0.925:
                continue
            k = lump(d); R = 494 * k * math.cos(b); w.plate(d * 494 * k, d, np.array([-math.sin(a), 0, math.cos(a)]), (74, 8, 2 * math.pi * R / n - 5), GOLD)


def pig(w):
    c = np.array([-270.0, -345.0, 640.0]); g = W.unit(np.array([0.92, 0.0, 0.38])); s = W.unit(np.cross(UP, g)); w.part = "curly tail"; b = c - g * 112
    w.rod([b + UP * 10 - g * (10 + 5 * q) + s * 22 * math.cos(1.1 * q) + UP * 22 * math.sin(1.1 * q) for q in range(9)], 11, 11, 17, RUBY, normal=s); h = c + g * 112 + UP * 46; w.part = "snout"; k = W.unit(g + UP * 0.35); w.ring(h + k * 58, k, 17, 30, 17, 10, W.BLUE)
    for e in (-1, 1):
        w.plate(h + k * 78 + s * 9 * e, k, UP, (13, 8, 7), RUBY); w.part = "floppy ear"; w.plate(h + s * 34 * e + UP * 36, W.unit(g + s * 0.4 * e), W.unit(UP * -0.4 + s * e + g * 0.4), (40, 10, 52), W.BLUE); w.part = "eye of the pig"; w.plate(h + s * 26 * e + UP * 16 + g * 36, W.unit(g + s * 0.6 * e), UP, (16, 12, 14), W.BLUE); w.part = "snout"
    w.part = "very round pig"; orb(w, h, 50, 26, RUBY, 10)
    for m in range(9):
        t = (m - 4) / 4.5; R = 96 * math.sqrt(1 - t * t) + 4; w.ring(c + g * 24 * (m - 4), g, R, 23, 17, max(8, int(R / 6)), RUBY)
    for i in (-1, 1):
        for e in (-1, 1):
            p = c + g * 56 * i + s * 42 * e; w.rod([p - UP * 78, p - UP * 138], 30, 30, 30, RUBY, normal=s); w.plate(p - UP * 150, UP, g, (30, 14, 32), RUBY)


def soldier(w, c, f, k, t, tall):
    s = W.unit(np.cross(UP, f)); w.part = "soldier"; orb(w, c + UP * 58 * k, 17 * k, 8, GOLD, 7)
    for m in range(3):
        w.ring(c + UP * (28 - 24 * m) * k, UP, (15 + 3 * m) * k, 22 * k, 11 * k, 8, t)
    for e in (-1, 1):
        w.plate(c + s * 9 * e * k - UP * 62 * k, f, UP, (13 * k, 12 * k, 48 * k), W.BLUE)
    if tall:
        w.ring(c + UP * 88 * k, UP, 13 * k, 38 * k, 11 * k, 8, JADE)
    else:
        w.ring(c + UP * 78 * k, UP, 13 * k, 13 * k, 14 * k, 8, W.BLUE); w.plate(c + UP * 74 * k + f * 24 * k, UP, s, (17 * k, 6 * k, 26 * k), JADE)
    w.part = "musket"; w.rod([c + s * 26 * k - UP * 30 * k + f * 14 * k, c + s * 26 * k + UP * 92 * k + f * 14 * k], 7 * k, 7 * k, 58 * k, GOLD, normal=f)


def island(w):
    w.part = "table with a cake"; c = np.array([150.0, -460.0, 730.0]); w.plate(c, UP, X, (92, 12, 190), W.BLUE)
    for x in (-80.0, 80.0):
        w.rod([c + np.array([x, -10, 0]), c + np.array([x, -84, 0])], 14, 14, 36, GOLD, normal=Z)
    for m in range(3):
        w.ring(c + UP * (20 + 26 * m), UP, 50 - 13 * m, 24, 20, 13 - 2 * m, RUBY if m % 2 == 0 else JADE)
    for q in range(5):
        a = 2 * math.pi * q / 5; p = c + np.array([15 * math.cos(a), 104, 15 * math.sin(a)]); w.plate(p, Z, UP, (6, 6, 24), W.BLUE); w.plate(p + UP * 20, Z, UP, (8, 8, 13), GOLD)
    for e in (-1, 1):
        for q in range(7):
            z = 560.0 - 165 * q; x = (640.0 + 24 * (q % 2)) * e; c = np.array([x, -330.0, z]); f = W.unit(np.array([-e, 0, 0.55]))
            if not 660 < np.linalg.norm(c) < 960:
                continue
            soldier(w, c, f, 1.8, RUBY if e > 0 else JADE, e > 0)
            if q % 2 == 0:
                p = c + np.array([170.0 * e, -30, 50]); g = W.unit(np.array([-e, 0.25, 0.2]))
                if np.linalg.norm(p) < 1000:
                    w.part = "cannon"
                    for m in range(4):
                        w.ring(p + g * (36 * m - 50), g, 27 - 3 * m, 34, 15, 10, W.BLUE)
                    for k in (-1, 1):
                        w.ring(p + Z * 42 * k - UP * 24, Z, 36, 12, 14, 12, GOLD)
            w.part = "ridge of the patch"
            w.ring(np.array([x * 0.62, -560.0, z]), UP, 30, 26, 24, 9, GOLD); w.part = "potato plant"
            for k in range(6):
                a = math.pi * k / 3 + q; o = np.array([math.cos(a), 0, math.sin(a)]); b = np.array([x * 0.62, -540.0, z]); w.rod([b, b + o * 34 + UP * 46, b + o * 74 + UP * 40], 26, 9, 32, JADE, normal=UP, taper=lambda t: 1.2 - 0.6 * t)
            orb(w, np.array([x * 0.62, -480.0, z]), 13, 6, W.BLUE, 8)
        w.part = "flag"; b = np.array([(520.0) * e, 60.0, 620.0]); w.rod([b - UP * 280, b + UP * 60, b + UP * 400], 11, 9, 66, GOLD, normal=Z)
        for i in range(6):
            for j in range(4):
                p = b + np.array([(28.0 + 38 * i) * e, 376 - 34 * j, 13 * math.sin(i * 1.1)])
                if e > 0:
                    t = W.BLUE if (j in (1, 2) and i in (2, 3)) or j == 1 or i == 2 else RUBY if (i + j) % 2 else JADE
                else:
                    t = JADE if i < 2 and j < 2 else RUBY if j % 2 == 0 else W.BLUE
                w.plate(p, W.unit(Z + X * 0.3 * math.cos(i * 1.1)), UP, (36, 8, 32), t)
    for k, (x, z) in enumerate(((-800.0, -150.0), (800.0, -150.0))):
        c = np.array([x, 180.0, z]); w.part = "square sail"
        for m in range(-1, 2):
            for i in range(3 if x else 2):
                p = c + np.array([92.0 * m, 130 + 104 * i, 26.0])
                for j in (-1, 1):
                    q = p + np.array([20.0 * j * (1.7 - 0.3 * i), 0, 0])
                    if np.linalg.norm(q) < 1050:
                        w.plate(q, W.unit(Z + X * 0.2 * j), UP, (38 * (1.7 - 0.3 * i) * 0.5 + 18, 9, 90), W.BLUE)
        w.part = "mast"
        for m in range(-1, 2):
            P = [c + np.array([92.0 * m, 0, 0]), c + np.array([92.0 * m, 200, 0]), c + np.array([92.0 * m, 400.0, 0])]
            if max(np.linalg.norm(p) for p in P) < 1080:
                w.rod(P, 15, 15, 66, GOLD, normal=Z)
        w.part = "warship"
        for i in range(3):
            for j in range(-2, 3):
                w.plate(c + np.array([(74.0 - 6 * i) * j, -20.0 - 40 * i, 26.0]), Z, X, (36, 40, 70 - 6 * i), (RUBY if x > 0 else JADE) if i != 1 else GOLD if j % 2 else W.BLUE)
    w.part = "soil and grass"
    for i in range(13):
        for j in range(16):
            p = np.array([-600.0 + 100 * i, -600.0 + 8 * math.cos(math.pi * i), 700.0 - 100 * j])
            if 620 < np.linalg.norm(p) < 1060:
                w.plate(p, W.unit(UP + X * 0.25 * (-1) ** i), Z, (88, 8, 94), JADE if abs(i - 6) > 4 or (abs(i - 6) in (1, 3)) else GOLD)


def build(w):
    potato(w)
    pig(w)
    island(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the potato", "shoot", "bite out of it", "skin of the potato", "curly tail", "snout", "floppy ear", "eye of the pig", "very round pig", "table with a cake", "soldier", "musket", "cannon", "ridge of the patch", "potato plant", "flag", "square sail", "mast", "warship", "soil and grass")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Posy", "membrane": "Skyislands", "cytoplasm": ("Barrowload", "streams"), "sky": "Andthenthemouse"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Hedgehog", "element": "Mass", "count": 4},
    {"species": "Goose", "element": "Time", "count": 4},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
