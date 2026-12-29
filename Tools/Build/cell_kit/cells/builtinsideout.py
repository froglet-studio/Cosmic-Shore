"""The outside of Saint Osmund's, or the inside of it, on a wet Sunday, during the second hymn."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "builtinsideout"
SEED = 5541
NAME = "It Is the Right Way Round From in Here"
DESCRIPTION = "The plans were on very thin paper. That is all that anybody will say. The builder held them up to the window, to get a good look, and he looked at them from the back. It took ninety years. The core is the great rose window, and it is meant to be seen from in here, and here is where the rain is. The pews are out here, and the organ, and the pillars, and it is all very fine, and it has not got a roof. The whole of the congregation has brought an umbrella. Under the door you can see the inside. There is a lawn in there, and some drain pipes, and four gargoyles who have not been wet since they were made. They are very happy. They have asked if everybody would like to come in. The Bishop has said that it would not be right. He has said it every Sunday, and he has got a frog in his hat."
ORIGIN = {
    "maker": "the gargoyles",
    "today": "who have never been wet",
    "needs": "a great round window with twelve petals and a rim of small circles, a stone wall, a pointed door under it with four gargoyles looking out, a row of organ pipes on each side that stand in the open, two rows of pillars with pointed arches and no roof that run away from you, pews with people in them who are seen from behind, each under an umbrella, a bishop with a tall hat and a crook, and rain that falls at a slant",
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
def rose(w):
    f = lambda a, r, R: np.array([math.cos(a) * r, math.sin(a) * r, math.sqrt(max(60.0, R * R - r * r))]); w.part = "eye of the window"; w.ring(np.array([0, 0, 508.0]), Z, 62, 40, 26, 14, GOLD); w.part = "petal of the window"
    for q in range(12):
        a = 2 * math.pi * q / 12
        for e in (-1, 1):
            P = [f(a + e * s, r, 508) for s, r in ((0.05, 108.0), (0.13, 180.0), (0.19, 258.0), (0.15, 326.0), (0.02, 366.0))]
            for i in range(4):
                m = (P[i] + P[i + 1]) / 2; w.plate(m, W.unit(m), P[i + 1] - P[i], (20, 24, np.linalg.norm(P[i + 1] - P[i]) * 0.92), W.BLUE)
    w.part = "coloured glass"
    for q in range(12):
        a = 2 * math.pi * q / 12; t = (RUBY, JADE, GOLD)[q % 3]
        for r, s in ((146.0, 34), (196.0, 62), (246.0, 82), (296.0, 74), (338.0, 34)):
            m = f(a, r, 497); w.plate(m, W.unit(m), np.array([-math.sin(a), math.cos(a), 0]), (44, 11, s), t)
    w.part = "small round window"
    for q in range(24):
        a = 2 * math.pi * (q + 0.5) / 24; m = f(a, 412.0, 500); w.ring(m, W.unit(m), 33, 15, 17, 10, W.BLUE); w.plate(m, W.unit(m), UP, (34, 10, 34), (JADE, GOLD, RUBY)[q % 3])
    w.part = "rim of the window"
    for r, s in ((472.0, 46), (522.0, 40)):
        w.ring(np.array([0, 0, 215.0 if r < 500 else 160.0]), Z, r, s, 60, 44, GOLD if r < 500 else W.BLUE)
    w.part = "back of the window"
    for m in range(9):
        b = -1.35 + 0.16 * m; R = 486 * math.cos(b); n = max(6, int(2 * math.pi * R / 116))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)]); w.plate(d * 482, d, np.array([-math.sin(a), math.cos(a), 0]), (74, 12, 2 * math.pi * R / n - 6), JADE if m % 2 else W.BLUE)


def door(w):
    w.part = "gargoyle"
    for q, (x, y, k) in enumerate(((-104.0, -760.0, 1.0), (-34.0, -690.0, 0.9), (38.0, -775.0, 1.0), (106.0, -712.0, 0.9))):
        c = np.array([x, y, 330.0 + 14 * (q % 2)])
        for e in (-1, 1):
            w.ring(c + np.array([15.0 * e, 12, 36]) * k, Z, 9 * k, 9 * k, 9 * k, 7, GOLD); w.rod([c + np.array([22.0 * e, 26, 0]) * k, c + np.array([44.0 * e, 58, 4]) * k], 20 * k, 13 * k, 34 * k, JADE, normal=Z)
        w.rod([c + np.array([-20.0, -14, 38]) * k, c + np.array([0, -21.0, 41]) * k, c + np.array([20.0, -14, 38]) * k], 9 * k, 9 * k, 20 * k, RUBY, normal=Z); orb(w, c, 34 * k, 15, JADE, 9)
    w.part = "door"
    for r, t, z in ((172.0, GOLD, 344.0), (216.0, W.BLUE, 318.0), (260.0, RUBY, 292.0)):
        for e in (-1, 1):
            w.rod([np.array([r * e, -960.0, z]), np.array([r * e, -790.0, z]), np.array([r * 0.93 * e, -700.0, z]), np.array([r * 0.62 * e, -610.0 + (r - 172) * 0.6, z]), np.array([12.0 * e, -548.0 + (r - 172) * 0.62, z])], 38, 40, 58, t, normal=Z)


def umbrella(w, c, r, t, u=W.BLUE, lean=0.0):
    a = W.unit(UP + X * lean); w.part = "umbrella"
    for m in range(4):
        w.ring(c + a * (6 + 25 * m - 3 * m * m), W.unit(a), r * (1 - 0.25 * m), r * 0.30, 12, 12 - 2 * m, t if m % 2 == 0 else u)
    w.rod([c + a * 84, c + a * 118], 9, 9, 30, GOLD, normal=Z); w.rod([c + a * 4, c - a * 60, c - a * 130], 9, 9, 56, GOLD, normal=Z)


def service(w):
    for j in range(3):
        for e in (-1, 1):
            for i in range(3 if j else 2):
                x = (250.0 + 190 * i) * e; z = 690.0 - 190 * j; h = np.array([x, -424.0 + 16 * j, z])
                if np.linalg.norm(h) > 1010:
                    continue
                t = (RUBY, JADE, GOLD, W.BLUE)[(i + j + (e > 0)) % 4]; umbrella(w, h + UP * 70 + X * 20, 92, t, W.BLUE if t != W.BLUE else RUBY, 0.12 * math.sin(i * 2 + j)); w.part = "person in a pew"; orb(w, h, 32, 14, GOLD, 9); w.ring(h + UP * 12, UP, 35, 26, 14, 10, RUBY if t != RUBY else JADE)
                for m in range(2):
                    w.ring(h - UP * (54 + 34 * m), UP, 40 + 8 * m, 31, 14, 11, t if t != GOLD else JADE)
            w.part = "pew"; y = -545.0 + 16 * j; z = 740.0 - 190 * j
            for i in range(7):
                p = np.array([(180.0 + 88 * i) * e, y, z])
                if np.linalg.norm(p) < 1060:
                    w.plate(p, Z, UP, (104, 16, 84), RUBY if i % 2 else GOLD); w.plate(p + UP * 58 - Z * 4, UP, X, (30, 14, 84), W.BLUE)
    w.part = "bishop"; h = np.array([-420.0, -250.0, 430.0])
    for e in (-1, 1):
        w.plate(h + np.array([14.0 * e, 4, 37]), Z, UP, (13, 9, 12), RUBY)
    w.rod([h + np.array([-14.0, -16, 38]), h + np.array([14.0, -16, 38])], 9, 9, 26, RUBY, normal=Z); orb(w, h, 36, 18, GOLD, 9); w.part = "tall hat"
    for m in range(4):
        w.plate(h + np.array([0, 48.0 + 26 * m, 14]), Z, X, (24, 24, 66 - 17 * max(0, m - 1)), W.BLUE if m % 2 == 0 else GOLD)
    w.part = "bishop"
    for m in range(4):
        w.ring(h - UP * (58 + 38 * m), UP, 42 + 9 * m, 35, 15, 12, RUBY if m % 2 == 0 else W.BLUE)
    w.part = "crook"; g = h + np.array([-84.0, 0, 30]); w.rod([g - UP * 190, g, g + UP * 96, g + np.array([-26.0, 136, 0]), g + np.array([-62.0, 120, 0]), g + np.array([-54.0, 84, 0])], 13, 13, 36, GOLD, normal=Z)


def nave(w):
    w.part = "organ pipe"
    for e in (-1, 1):
        for q in range(7):
            x = (585.0 + 50 * q) * e; z = 250.0 - 26 * q; H = 300.0 + 330 * math.sin(math.pi * (q + 0.6) / 7.4)
            w.ring(np.array([x, -196.0, z]), UP, 20, 50, 10, 8, W.BLUE); w.rod([np.array([x, -160.0, z]), np.array([x, -160.0 + H * 0.5, z]), np.array([x, -160.0 + H, z])], 40, 40, 88, GOLD if q % 2 else JADE, normal=Z); w.plate(np.array([x, -124.0, z + 24]), Z, X, (22, 10, 26), RUBY)
    w.part = "pillar"; zs = [600.0 - 250 * q for q in range(6)]
    for e in (-1, 1):
        for q, z in enumerate(zs):
            x = 860.0 * e if z < 560 else 830.0 * e
            for y in range(6):
                p = np.array([x, -430.0 + 122 * y, z])
                if np.linalg.norm(p) < 1060:
                    w.ring(p, UP, 40 if y not in (0, 5) else 56, 112 if y not in (0, 5) else 60, 26, 8, RUBY if y not in (0, 5) else W.BLUE)
            if q < 5:
                w.part = "pointed arch"; z2 = zs[q + 1]
                for s, a, b in ((1, z, z2), (-1, z2, z)):
                    P = [np.array([x, 240.0, a + (b - a) * 0.10]), np.array([x, 350.0, a + (b - a) * 0.18]), np.array([x, 440.0, a + (b - a) * 0.34]), np.array([x, 500.0, a + (b - a) * 0.48])]
                    if max(np.linalg.norm(p) for p in P) < 1060:
                        w.rod(P, 34, 40, 56, W.BLUE, normal=X)
                w.part = "pillar"
    w.part = "rain"; r = np.random.default_rng(11); d = W.unit(np.array([0.24, -1.0, 0.0])); k = 0
    while k < 210:
        p = np.array([r.uniform(-1000, 1000), r.uniform(-420, 900), r.uniform(-300, 700)])
        if 640 < np.linalg.norm(p) < 1040 and np.hypot(p[0], p[1]) > 0.5 * (1120 - p[2]):
            w.plate(p, Z, d, (6, 6, 62), W.BLUE if k % 3 else JADE)
        k += 1


def build(w):
    rose(w)
    door(w)
    service(w)
    nave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the window", "petal of the window", "coloured glass", "small round window", "rim of the window", "back of the window", "gargoyle", "door", "umbrella", "person in a pew", "pew", "bishop", "tall hat", "crook", "organ pipe", "pillar", "pointed arch", "rain")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Reels", "membrane": "Threeturnsandstop", "cytoplasm": ("Umbrella", "streams"), "sky": "Whichwayisit"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Dragonfly", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
