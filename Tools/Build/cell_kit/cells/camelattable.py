"""The water table at mile nineteen of the Great Sand Marathon, just before the first runner gets there."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "camelattable"
SEED = 5537
NAME = "He Has Not Had a Drink Since Tuesday"
DESCRIPTION = "There were nine hundred cups on this table. There was a man to look after them, and he went to look for the ice. He was gone for four minutes. The core is Humphrey. He is a camel, and he does not work here, he was only walking past. He is full up to the third rib. If he turns round you can hear it. He has put every one of the cups back where he found it, but upside down, because he was brought up properly, and he has eaten the lemon. Now there is some dust on the road, and it has got people in it. They have run nineteen miles in the sun, and all that they have thought about since mile eleven is this table. The first one is holding out a hand. Humphrey has seen that there is a sponge left in the bucket. He is thinking about the sponge."
ORIGIN = {
    "maker": "the man",
    "today": "who went to look for the ice",
    "needs": "a camel from the side, with a round belly full of water that has a wave on top of it, two humps, a long neck, a long face with heavy eyes and a pleased mouth, four thin legs with knees, a tail, a long table with a cloth and rows of cups that stand upside down, one bucket with a sponge, a sign that says WATER, a line of runners with numbers on their chests who hold out their hands, a road with posts and dunes",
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
class Bigger:
    """Draws the same things K times as large, standing at OFF."""

    def __init__(self, w, k, off):
        self.__dict__.update(w=w, k=k, off=off)

    def __setattr__(self, name, value):
        setattr(self.w, name, value)

    def plate(self, c, n, a, size, t):
        self.w.plate(c * self.k + self.off, n, a, tuple(q * self.k for q in size), t)

    def ring(self, c, n, r, a, b, count, t):
        self.w.ring(c * self.k + self.off, n, r * self.k, a * self.k, b * self.k, count, t)

    def rod(self, p, a, b, step, t, **kw):
        self.w.rod([q * self.k + self.off for q in p], a * self.k, b * self.k, step * self.k, t, **kw)


def camel(w0):
    h = np.array([620.0, 330.0, 300.0]); w = Bigger(w0, 1.45, h * (1 - 1.45)); w.part = "heavy eye"; p = h + np.array([-24.0, 40.0, 86.0]); w.ring(p, Z, 30, 18, 24, 12, W.BLUE); w.plate(p + Z * 8 + X * 8, Z, UP, (26, 16, 26), RUBY); w.rod([p + np.array([-48.0, 20, 12]), p + np.array([0, 34.0, 14]), p + np.array([48.0, 14, 12])], 24, 22, 46, RUBY, normal=Z)
    w.part = "pleased mouth"; w.rod([h + np.array([x, -44.0 + 0.0040 * (x - 130) ** 2 * (0.4 if x > 130 else 1.0) - 20, 70.0]) for x in (60.0, 100.0, 140.0, 180.0, 214.0)], 17, 18, 38, RUBY, normal=Z); w.part = "nostril"; w.ring(h + np.array([196.0, 26, 60]), Z, 13, 10, 11, 9, RUBY)
    w.part = "ear"; w.rod([h + np.array([-70.0, 66, 20]), h + np.array([-120.0, 130, 24])], 40, 20, 38, W.BLUE, normal=Z); w.part = "tuft"
    for q in range(5):
        w.rod([h + np.array([-50.0 + 22 * q, 78, 10]), h + np.array([-66.0 + 30 * q, 140 - 8 * abs(q - 2), 16])], 16, 14, 32, RUBY, normal=Z)
    w.part = "head of the camel"; orb(w, h, np.array([104, 84, 84]), 46, GOLD, 13); orb(w, h + np.array([140.0, -22, 0]), np.array([92, 62, 62]), 34, GOLD, 12); w = w0; w.part = "long neck"
    pts = [np.array([450.0, -90.0, 170.0]), np.array([590.0, -200.0, 225.0]), np.array([690.0, -130.0, 265.0]), np.array([690.0, 40.0, 290.0]), np.array([640.0, 200.0, 300.0])]; P = W.resample(np.array(pts), 44)
    for q in range(1, len(P) - 1):
        w.ring(P[q], W.unit(P[q + 1] - P[q - 1]), 92 - 1.6 * q, 40, 16, 13, GOLD if q % 4 else RUBY)
    w.part = "hump"
    for x in (-190.0, 170.0):
        for m in range(6):
            r = 158 * math.sqrt(1 - (m / 6.4) ** 2); w.ring(np.array([x * (1 + 0.02 * m), 445.0 + 46 * m, 60.0]), UP, r, 42, 18, max(7, int(2 * math.pi * r / 72)), GOLD if m < 4 else RUBY)
    w.part = "leg of the camel"
    for x, z in ((-330.0, 230.0), (-250.0, -160.0), (330.0, 230.0), (250.0, -160.0)):
        w.rod([np.array([x, -420.0, z]), np.array([x * 1.03, -560.0, z])], 78, 70, 46, GOLD, normal=Z); w.ring(np.array([x * 1.03, -604.0, z]), UP, 46, 44, 26, 10, RUBY); w.rod([np.array([x * 1.03, -640.0, z]), np.array([x * 1.03, -790.0, z])], 58, 52, 48, GOLD, normal=Z); w.ring(np.array([x * 1.03, -826.0, z]), UP, 52, 30, 30, 11, W.BLUE)
    w.part = "tail"; w.rod([np.array([-470.0, 130.0, 160.0]), np.array([-590.0, 90.0, 190.0]), np.array([-640.0, -40.0, 200.0]), np.array([-620.0, -150.0, 205.0])], 24, 22, 44, GOLD, normal=Z); orb(w, np.array([-615.0, -196.0, 206.0]), np.array([32, 48, 32]), 14, RUBY, 9)
    w.part = "wave of the water"
    for q in range(34):
        a = 2 * math.pi * q / 34; y = 60.0 + 34 * math.sin(5 * a); R = math.sqrt(506 ** 2 - y * y); d = np.array([math.cos(a), 0, math.sin(a)]); w.plate(d * R + UP * y, d, W.unit(np.array([-math.sin(a), 0.34 * math.cos(5 * a), math.cos(a)])), (30, 20, 84), W.BLUE)
    w.part = "belly"
    for m in range(14):
        b = -1.35 + 0.207 * m; R = 490 * math.cos(b); n = max(6, int(2 * math.pi * R / 100))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 482, d, np.array([-math.sin(a), 0, math.cos(a)]), (92, 11, 2 * math.pi * R / n - 6), JADE if 490 * math.sin(b) < 60 + 34 * math.sin(5 * a) else GOLD)


def runner(w, h, f, k, t, q):
    s = W.unit(np.cross(UP, f)); w.part = "runner"
    for e in (-1, 1):
        w.plate(h + f * 35 * k + s * 13 * e * k + UP * 5 * k, f, UP, (13 * k, 9, 12 * k), RUBY if t != RUBY else JADE)
    w.ring(h + f * 34 * k - UP * 14 * k, f, 9 * k, 8 * k, 8 * k, 7, RUBY if t != RUBY else JADE); orb(w, h, 34 * k, 17, GOLD, 9); w.ring(h + UP * 20 * k, UP, 35 * k, 13 * k, 13 * k, 10, W.BLUE); w.part = "number of a runner"; c = h - UP * 92 * k; w.plate(c + f * 46 * k, f, UP, (48 * k, 8, 52 * k), W.BLUE); w.part = "runner"
    for m in range(3):
        w.ring(h - UP * (56 + 34 * m) * k, UP, (31 + 2 * m) * k, 31 * k, 14 * k, 10, t)
    for e in (-1, 1):
        w.rod([h - UP * 58 * k + s * 42 * e * k, h - UP * 66 * k + s * 52 * e * k + f * 50 * k, h - UP * 40 * k + s * 44 * e * k + f * 112 * k], 14 * k, 14 * k, 30 * k, GOLD, normal=UP)
        g = f * (60 if (q % 2) == (e > 0) else -30) * k; w.rod([h - UP * 146 * k + s * 17 * e * k, h - UP * 196 * k + s * 18 * e * k + g, h - UP * 254 * k + s * 18 * e * k + g * (0.6 if g @ f > 0 else 3.0)], 19 * k, 18 * k, 34 * k, t if e < 0 else W.BLUE, normal=s)


def desert(w):
    w.part = "letter"; c = np.array([-560.0, 330.0, 560.0]); write_(w, "WATER", c + Z * 18, Z, UP, 15, 16, GOLD); w.part = "sign"
    for i in range(6):
        for j in range(2):
            w.plate(c + np.array([-200.0 + 80 * i, -44.0 + 88 * j, -4]), Z, UP, (84, 13, 76), W.BLUE)
    for x in (-190.0, 190.0):
        w.rod([c + np.array([x, -96, -14]), c + np.array([x, -420, -14])], 24, 22, 54, RUBY, normal=Z)
    w.part = "sponge"; b = np.array([430.0, -300.0, 720.0]); w.plate(b + UP * 66, UP, X, (40, 30, 58), GOLD); w.part = "bucket"
    for m in range(4):
        w.ring(b + UP * (-52 + 32 * m), UP, 44 + 7 * m, 29, 13, 12, JADE if m != 3 else W.BLUE)
    w.part = "cup upside down"
    for j in range(3):
        for i in range(17 if j != 2 else 13):
            p = np.array([-700.0 + 74 * i + 26 * (j % 2), -350.0, 740.0 - 74 * j])
            if np.linalg.norm(p) > 1060 or (abs(p[0] - 430) < 95):
                continue
            t = (W.BLUE, JADE, RUBY)[(i + j) % 3]; w.ring(p, UP, 27, 26, 9, 8, t); w.ring(p + UP * 27, UP, 21, 25, 9, 7, t); w.plate(p + UP * 45, UP, X, (30, 7, 30), t)
    w.part = "table with a cloth"
    for i in range(15):
        x = -700.0 + 94 * i
        for j in range(3):
            p = np.array([x, -388.0, 745.0 - 78 * j])
            if np.linalg.norm(p) < 1085:
                w.plate(p, UP, X, (74, 18, 90), RUBY if (i + j) % 2 else W.BLUE)
        p = np.array([x, -438.0, 790.0])
        if np.linalg.norm(p) < 1075:
            w.plate(p, Z, UP, (90, 12, 74), RUBY if i % 2 else W.BLUE)
    for q in range(5):
        z = 480.0 - 230 * q; x = -640.0 - 70 * math.sin(q * 1.0); h = np.array([x - 60 * (q % 2), -120.0 - 10 * q, z])
        if np.linalg.norm(h) < 980:
            runner(w, h, W.unit(np.array([0.30, 0, 1.0])), 1.25, (JADE, RUBY, W.BLUE)[q % 3], q)
    w.part = "dune"
    for k, (x0, z0, wd, ht) in enumerate(((560.0, -640.0, 520.0, 260.0), (-480.0, -760.0, 440.0, 220.0), (60.0, -880.0, 420.0, 300.0))):
        for i in range(12):
            t = (i + 0.5) / 12; x = x0 - wd + 2 * wd * t; y = ht * math.sin(math.pi * t ** 1.5)
            for j in range(5):
                p = np.array([x, -560.0 + y - 74 * j, z0 + 26 * j])
                if np.linalg.norm(p) < 1075 and y - 74 * j > -80:
                    w.plate(p, W.unit(Z + UP * 0.4), X, (70, 13, 2 * wd / 12 - 6), GOLD if j else W.BLUE)
    w.part = "post of the road"
    for q in range(8):
        for e in (-1, 1):
            p = np.array([-640.0 + 220 * e, -540.0, 420.0 - 170 * q])
            if np.linalg.norm(p) < 1040:
                w.rod([p - UP * 40, p + UP * 40], 22, 22, 38, RUBY if q % 2 else W.BLUE, normal=Z)


def build(w):
    camel(w)
    desert(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "heavy eye", "pleased mouth", "nostril", "ear", "tuft", "head of the camel", "long neck", "hump", "leg of the camel", "tail", "wave of the water", "belly", "letter", "sign", "sponge", "bucket", "cup upside down", "table with a cloth", "runner", "number of a runner", "dune", "post of the road")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Sphinx", "membrane": "Withastraw", "cytoplasm": ("Fourlegsatdawn", "rings"), "sky": "Beingreasonable"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Osprey", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Dragonfly", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
