"""The big hen house at Pottle Farm, on Thursday, with the interviews running a little late."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "aboutthenightjob"
SEED = 5525
NAME = "He Is Here About the Night Job"
DESCRIPTION = "Do sit down, Mr Reynard. The core is the fox. He has come about the night job. He has got a bow tie on, and he has combed his whiskers, and he has brought a letter from his last place, which was also a hen house. It is a very short letter. It has a hole in it. There are seven hens on the panel. The one in the middle has the glasses. She has asked him what he would say was his greatest weakness, and there has been a long pause. He is looking at the ceiling. He has said that sometimes he cares too much. The hen on the end has written that down. He is good with locks. He does not mind the hours. He would not need a lunch break as such. They have all agreed that he was much the best of the ones they have seen today, and the weasel did not even bring a pen. They have just the one more question. It is about the feather. It is on his tie."
ORIGIN = {
    "maker": "the chick",
    "today": "who can see under the table",
    "needs": "a fox's face with a long thin nose, two big ears, white cheeks, narrow eyes that look up at the ceiling, combed whiskers and a smile with a tooth, a bow tie with one feather on it, a bushy tail that comes round, a long table with a cloth, seven hens in a row seen from behind with combs, tails and beaks, papers, two walls of nest boxes that run away from you with straw, eggs and sleeping hens, a lamp on a hook, beams overhead and a door with a very good lock",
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
def fox(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); w.part = "narrow eye"
    for e in (-1, 1):
        p = f(162.0 * e, 96.0, 536); g = W.unit(p + Z * 340); w.plate(p + g * 18 + UP * 14, g, UP, (30, 16, 34), RUBY); w.plate(p + g * 6, g, X, (54, 16, 66), W.BLUE)
        for k in (-1, 1):
            w.plate(p + g * 5 + X * 54 * k, g, X, (34, 14, 34), W.BLUE)
        w.rod([p + g * 8 + np.array([x * e, 46 + 0.18 * x - 0.0024 * x * x, 0]) for x in (-88.0, -30.0, 30.0, 88.0)], 20, 20, 54, RUBY, normal=g); w.rod([p + g * 8 + np.array([x * e, -42 + 0.0024 * x * x + 0.16 * x, 0]) for x in (-76.0, 0.0, 76.0)], 16, 18, 50, RUBY, normal=g)
    w.part = "tip of the nose"; orb(w, np.array([0, -46.0, 824.0]), np.array([32, 25, 24]), 14, RUBY, 11); w.part = "long thin nose"
    for m in range(7):
        w.ring(np.array([0, -124.0 + 12 * m, 510.0 + 44 * m]), W.unit(np.array([0, 0.27, 1.0])), 142 - 18 * m, 46, 16, 17 - m, GOLD)
    w.part = "smile with a tooth"
    for e in (-1, 1):
        w.rod([f(30.0 * e, -236.0, 548), f(120.0 * e, -218.0, 540), f(210.0 * e, -160.0, 530)], 22, 20, 60, RUBY, normal=Z)
    w.plate(f(-100.0, -252.0, 548), Z, UP, (42, 14, 20), W.BLUE); w.part = "white cheek"
    for e in (-1, 1):
        for i in range(4):
            for j in range(3):
                x = (222.0 + 58 * j - 10 * i) * e; y = -20.0 - 66 * i - 14 * j; p = f(x, y, 512 + 6 * j); w.plate(p, W.unit(p + UP * 60), W.unit(np.array([0.7 * e, -1.0, 0])), (54, 14, 84), W.BLUE)
        for q in range(4):
            d = W.unit(np.array([1.0 * e, 0.05 - 0.34 * q, 0.15])); w.rod([d * 500 + Z * 60, d * 570 + Z * 60, d * (650 - 14 * q) - UP * 20 + Z * 40], 72, 16, 50, W.BLUE if q % 2 else GOLD, normal=Z, taper=lambda t: 1 - 0.75 * t)
    w.part = "combed whisker"
    for e in (-1, 1):
        for q in range(3):
            w.rod([np.array([92.0 * e, -96.0 - 16 * q, 700.0]), np.array([210.0 * e, -86.0 - 34 * q, 730.0]), np.array([320.0 * e, -110.0 - 52 * q, 700.0])], 7, 7, 52, JADE, normal=Z)
    w.part = "big ear"
    for e in (-1, 1):
        r = np.array([250.0 * e, 400.0, 230.0]); t = np.array([390.0 * e, 800.0, 200.0]); u = W.unit(t - r); s = W.unit(np.cross(u, Z))
        for m in range(8):
            h = 1 - m / 8.0; c = r + (t - r) * (m + 0.5) / 8
            for k in (-1, 1):
                w.plate(c + s * 100 * h * k, W.unit(Z + s * 0.4 * k), u, (54, 24, 52), GOLD if m < 5 else RUBY)
            if m < 6:
                w.plate(c - Z * 26, Z, s, (50, 14, 150 * h), W.BLUE)
    w.part = "bow tie"; c = np.array([0, -430.0, 440.0]); w.plate(c + Z * 14, Z, UP, (62, 34, 50), W.BLUE)
    for e in (-1, 1):
        for m in range(4):
            w.plate(c + X * (48 + 38 * m) * e, W.unit(Z + X * 0.2 * e), UP, (35, 24, 62 + 30 * m), JADE if m % 2 else RUBY)
    w.part = "feather on the tie"; a = c + np.array([-92.0, -30, 44])
    for q in range(6):
        for e in (-1, 1):
            w.plate(a + UP * 21 * q + X * 15 * e, Z, W.unit(X * e + UP * 0.7), (17, 7, 36 - 3 * abs(q - 2)), W.BLUE)
    w.part = "bushy tail"; P = [np.array([-420.0, -440.0, 40.0]), np.array([-620.0, -430.0, 180.0]), np.array([-700.0, -260.0, 330.0]), np.array([-650.0, -40.0, 420.0]), np.array([-560.0, 120.0, 440.0])]; Q = [P[i] + (P[i + 1] - P[i]) * s for i in range(4) for s in (0, 0.33, 0.66)] + [P[4]]
    for q, p in enumerate(Q):
        u = W.unit(Q[min(q + 1, 12)] - Q[max(q - 1, 0)]); R = 52 + 62 * math.sin(math.pi * min(1, (q + 1) / 13.5)) - (28 if q > 10 else 0); w.ring(p, u, R, 74, 22, max(8, int(R * 0.15) + 2), W.BLUE if q > 9 else GOLD if q % 2 else RUBY)
    w.part = "face of the fox"
    for m in range(14):
        b = -1.35 + 0.186 * m; R = 490 * math.cos(b); n = max(6, int(2 * math.pi * R / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 484, d, np.array([-math.sin(a), 0, math.cos(a)]), (86, 11, 2 * math.pi * R / n - 6), GOLD)


def hen(w, c, k, t, away):
    """A sitting hen; AWAY is 1 when we see her back."""
    g = Z * -away; h = c + UP * 78 * k + g * 14 * k; w.part = "comb"
    for q in range(3):
        w.plate(h + UP * (42 + 8 * (q == 1)) * k + g * (20 - 20 * q) * k, X, UP, (18 * k, 14 * k, 30 * k), RUBY if t != RUBY else GOLD)
    w.part = "tail of a hen"
    for q in range(5):
        a = -0.8 + 0.4 * q; o = W.unit(np.array([math.sin(a), math.cos(a), 0]) * 1.0 - g * 0.35); w.plate(c - g * 66 * k + UP * 6 * k + o * 50 * k, W.unit(-g + UP * 0.2), o, (19 * k, 9 * k, 72 * k), W.BLUE if t != W.BLUE else JADE)
    w.part = "hen on the panel"; orb(w, c, np.array([50, 44, 50]) * k, 26, t, 10); orb(w, h, 26 * k, 14, t, 9)
    w.part = "beak"; w.plate(h + g * 34 * k, UP, g, (13 * k, 9 * k, 24 * k), GOLD)


def panel(w):
    for q in range(7):
        x = -432.0 + 144 * q; hen(w, np.array([x, -400.0 - 0.0002 * x * x, 790.0 - 0.00062 * x * x]), 0.98, (JADE, RUBY, W.BLUE)[q % 3], 1)
    w.part = "paper on the table"
    for q in range(7):
        x = -420.0 + 140 * q; z = 640.0 - 0.0005 * x * x; w.plate(np.array([x, -334.0, z]), W.unit(UP + Z * 0.5), W.unit(Z - UP * 0.5 + X * 0.1 * (q % 3 - 1)), (52, 7, 66), W.BLUE)
    w.part = "cloth of the table"
    for q in range(12):
        x = -506.0 + 92 * q; z = 640.0 - 0.0005 * x * x
        for m in range(2):
            w.plate(np.array([x, -362.0, z + 45 - 90 * m]), UP, X, (86, 13, 88), RUBY if (q + m) % 2 else JADE)
        w.plate(np.array([x, -420.0, z - 96]), Z, X, (84, 11, 88), W.BLUE if q % 2 else RUBY)


def house(w):
    r = np.random.default_rng(21)
    for e in (-1, 1):
        for i in range(4):
            for j in range(7):
                c = np.array([830.0 * e, 360.0 - 190 * i, 520.0 - 176 * j])
                if np.linalg.norm(c) > 1010:
                    continue
                k = (i * 2 + j * 3 + (e > 0)) % 5; n = -X * e; w.part = "egg" if k in (1, 3) else "sleeping hen"
                if k in (1, 3):
                    for o in (-1, 1):
                        orb(w, c + np.array([-14.0 * e, -44, 26.0 * o]), np.array([19, 25, 19]), 10, W.BLUE, 8)
                elif k != 4:
                    t = (JADE, RUBY, GOLD)[(i + j) % 3]; orb(w, c + np.array([-16.0 * e, -26, 0]), np.array([42, 38, 50]), 18, t, 10); orb(w, c + np.array([-34.0 * e, 28, 30]), 20, 9, t, 8); w.plate(c + np.array([-34.0 * e, 54, 30]), X, UP, (18, 9, 22), RUBY if t != RUBY else GOLD)
                w.part = "straw of the nest"
                for q in range(7):
                    z = -66.0 + 22 * q; w.rod([c + np.array([-20.0 * e, -72, z]), c + np.array([(-52.0 - 10 * (q % 3)) * e, -84 - 10 * (q % 2), z + r.uniform(-12, 12)])], 9, 8, 32, GOLD, normal=UP)
                w.part = "nest box"; w.plate(c - UP * 94, UP, Z, (120, 14, 170), JADE if i % 2 else GOLD)
                if j < 7:
                    w.plate(c + Z * 88, Z, UP, (110, 13, 168), JADE)
    w.part = "lamp on a hook"; c = np.array([240.0, 560.0, 600.0]); orb(w, c, 26, 11, GOLD, 10)
    for q in range(6):
        a = math.pi * q / 3; w.plate(c + np.array([math.cos(a) * 44, 0, math.sin(a) * 44]), W.unit(np.array([math.cos(a), 0, math.sin(a)])), UP, (9, 9, 86), JADE)
    w.ring(c + UP * 54, UP, 28, 18, 38, 10, JADE); w.ring(c - UP * 52, UP, 28, 18, 38, 10, JADE); w.rod([c + UP * 68, c + UP * 190], 9, 9, 40, W.BLUE, normal=Z); w.part = "beam overhead"
    for q in range(5):
        z = 400.0 - 210 * q
        for m in range(11):
            x = -550.0 + 110 * m; p = np.array([x, 830.0 - 0.00075 * x * x, z])
            if np.linalg.norm(p) < 1080:
                w.plate(p, UP, X, (58, 46, 106), JADE if q % 2 else W.BLUE)
    w.part = "very good lock"; c = np.array([0, 0.0, -800.0]); w.plate(c + np.array([230.0, 0, 40]), Z, UP, (90, 30, 110), RUBY); w.ring(c + np.array([230.0, 80, 40]), Z, 34, 24, 14, 12, W.BLUE); w.part = "door"
    for q in range(6):
        for m in range(4):
            w.plate(c + np.array([-275.0 + 110 * q, -300.0 + 200 * m, 0]), Z, UP, (104, 16, 194), GOLD if (q + m) % 2 else W.BLUE)


def build(w):
    fox(w)
    panel(w)
    house(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "narrow eye", "tip of the nose", "long thin nose", "smile with a tooth", "white cheek", "combed whisker", "big ear", "bow tie", "feather on the tie", "bushy tail", "face of the fox", "hen on the panel", "comb", "beak", "tail of a hen", "paper on the table", "cloth of the table", "egg", "sleeping hen", "straw of the nest", "nest box", "lamp on a hook", "beam overhead", "very good lock", "door")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Thelastcleanone", "cytoplasm": ("Afterdark", "streams"), "sky": "Tallclocks"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Gallus", "element": "Mass", "count": 3},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
