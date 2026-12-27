"""A radio telescope in a field in Ohio, that is as big as three football pitches, on a warm night in August 1977."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "rangwhilewewereout"
SEED = 5235
NAME = "Somebody Rang and We Were Out"
DESCRIPTION = "There was nobody there. There did not need to be. It was the sort of telescope that listens by itself, and writes down what it hears on a long piece of paper, and somebody comes in on a bicycle now and then to change the paper. What it hears is mostly nothing. It writes down nothing as a one, or as a space. It had been hearing nothing for about four years. Then at sixteen minutes past eleven it heard something, and it was thirty times as loud as nothing, and it went on for seventy two seconds, and it stopped. Three days later a man called Jerry was sitting in his kitchen with a pile of paper, going down the rows with a pen. He got to it. He put a ring round it, and he wrote one word next to it, and it was not a scientific word. They pointed the telescope back at the same place the next night. They have done it more than a hundred times now, and so have a lot of other people, and nobody has ever rung back. It came from somewhere to the left of the Archer. It may have been a comet. It was probably not a comet. The core is the bit of paper."
ORIGIN = {
    "maker": "something that did not leave a message",
    "today": "if you hear it again then ring us",
    "needs": "a flat field with a telescope that is made of two great fences, a tall one that is flat and tips to look at the sky, and a wide one opposite that is bent like a saucer, with a floor of shining metal in between them and two horns in a little hut, long lines coming down out of the sky and bouncing from one to the other and into the horns, a ball in the middle with a strip of printed paper wound round it, all ones and small numbers, and six big letters and numbers one on top of the other with a ring round them, and a word next to it, a man at a kitchen table with a pen and a cup, a pile of paper that has folded itself up, a computer as big as a wardrobe, a telephone that is off, cows, and stars",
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



FL = -690.0
GLYPH = {"0": "01110100011000110001100011000101110", "1": "00100011000010000100001000010001110", "2": "01110100010000100110010001000011111", "3": "11110000010000101110000010000111110", "4": "00010001100101010010111110001000010", "5": "11111100001111000001000011000101110", "6": "01110100001000011110100011000101110", "7": "11111000010001000100010000100001000", "8": "01110100011000101110100011000101110", "9": "01110100011000101111000010000101110", "E": "11111100001000011110100001000011111", "Q": "01110100011000110001101011001001101", "U": "10001100011000110001100011000101110", "J": "00111000100001000010000101001001100", "W": "10001100011000110101101011010101010", "O": "01110100011000110001100011000101110", "!": "00100001000010000100001000000000100"}


def write_(w, text, c, n, up, size, thick, t):
    """a line of letters made of upright and level strokes; c is its middle, size is one dot"""
    n = W.unit(n); s = W.unit(np.cross(n, up)); up = np.cross(s, n); wide = 6 * len(text) - 1
    for q, ch in enumerate(text):
        g = GLYPH[ch]
        for row in range(7):
            col = 0
            while col < 5:
                if g[row * 5 + col] == "0":
                    col += 1; continue
                e = col
                while e < 5 and g[row * 5 + e] == "1":
                    e += 1
                w.plate(c + s * size * (q * 6 + (col + e - 1) / 2 - (wide - 1) / 2) + up * size * (3 - row), n, s, (size * 0.86, thick, size * (e - col) * 0.95), t); col = e


def paper(w):
    w.part = "strip of printed paper"
    coat(w, lambda x, y, d: W.BLUE, 1500, 478)
    w.part = "ones and small numbers"; r = np.random.default_rng(77); hot = "6EQUJ5"
    for row in range(-5, 6):
        th = 0.165 * row; R = 504
        for q in range(-6, 7):
            a = math.pi / 2 - 0.20 * q / max(0.6, math.cos(th))
            if q in (-1, 0, 1, 2, 3, 4) and -3 <= row <= 3:
                continue
            if abs(a - math.pi / 2) > 1.4 or r.random() < 0.18:
                continue
            d = np.array([math.cos(a) * math.cos(th), math.sin(th), math.sin(a) * math.cos(th)]); write_(w, "1" if r.random() < 0.72 else str(int(r.integers(2, 4))), d * R, d, UP, 8.5, 9, JADE)
    w.part = "six that were not ones"
    for i, ch in enumerate(hot):
        th = 0.46 - 0.184 * i; a = math.pi / 2 + 0.16; d = np.array([math.cos(a) * math.cos(th), math.sin(th), math.sin(a) * math.cos(th)]); write_(w, ch, d * 506, d, UP, 12.4, 12, GOLD)
    w.part = "ring that he drew round it"
    P = []
    for k in range(37):
        g = math.tau * k / 34; x, y = -0.16 + (0.20 + 0.012 * k / 34) * math.cos(g), 0.64 * math.sin(g) * (1 + 0.02 * math.sin(2 * g)); P.append(W.unit(np.array([x, y, math.sqrt(max(0.05, 1 - x * x - y * y))])) * 522)
    for a, b in zip(P, P[1:]):
        c = (a + b) / 2; w.plate(c, W.unit(c), W.unit(b - a), (26, 16, float(np.linalg.norm(b - a)) * 0.97), RUBY)
    w.part = "word next to it"
    for i, ch in enumerate("WOW!"):
        a = math.pi / 2 - (0.25 + 0.225 * (3 - i)); th = 0.05 + 0.035 * i; d = np.array([math.cos(a) * math.cos(th), math.sin(th), math.sin(a) * math.cos(th)]); write_(w, ch, d * 512, d, UP, 19.0, 16, GOLD)


def fence(w, pts, top, tilt, t, t2, name):
    w.part = name
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]; s = b - a; L = float(np.linalg.norm(s)); s = s / L; o = W.unit(np.cross(s, UP)); o = o if float(o @ (a + b)) < 0 else -o; c = (a + b) / 2; u = W.unit(UP + o * tilt)
        for j in range(int(top / 86)):
            p = c + u * (43 + 86 * j)
            if float(np.linalg.norm(p)) > 1120:
                break
            w.plate(p, np.cross(s, u), s, (76, 9, L * 0.92), t if (i + j) % 2 else t2)
        for j in range(int(top / 200)):
            p = a + u * (100 + 200 * j) - o * 26
            if float(np.linalg.norm(p)) < 1100:
                w.plate(p, o, u, (20, 20, 190), t2)


def telescope(w):
    fence(w, [np.array([-800.0 + 100 * i, FL, -560.0]) for i in range(17)], 1130, -0.16, JADE, JADE, "flat fence that tips")
    arc = [np.array([870 * math.sin(g), FL, 0.0 + 640 * math.cos(g) + 0.0]) for g in np.linspace(0.92, 1.95, 9)]
    fence(w, arc, 560, 0.10, JADE, W.BLUE, "fence that is bent like a saucer"); fence(w, [p * np.array([-1, 1, 1]) for p in arc], 560, 0.10, JADE, W.BLUE, "fence that is bent like a saucer")
    w.part = "floor of shining metal"
    for i in range(-9, 10):
        for j in range(-6, 8):
            x, z = 92.0 * i, 92.0 * j
            if math.hypot(x, z) < 850:
                w.plate(np.array([x, FL - 14, z]), UP, X, (87, 14, 87), W.BLUE)
    w.part = "horn that listens"
    for e in (-1, 1):
        c = np.array([120.0 * e, FL + 100, 430.0])
        for k in range(4):
            h = 26 + 17 * k
            for n, s in ((X, UP), (-X, UP), (UP, X), (-UP, X)):
                w.plate(c - Z * 42 * k + n * h, W.unit(n - Z * 0.0 + Z * 0.38), W.unit(np.cross(n, Z)), (42, 9, 2 * h * 0.94), GOLD)
        w.rod([c + Z * 20, c + Z * 60 - UP * 90], 22, 22, 44, RUBY, normal=X)
    w.part = "line that came down out of the sky"
    for i in range(9):
        x = -640 + 160.0 * i; hit = np.array([x, 130.0, -610.0]); src = np.array([x * 0.9 + 60, 1010 - 0.30 * abs(x), -40.0])
        for A, B in ((src, hit),):
            d = B - A; L = float(np.linalg.norm(d)); m = int(L / 62)
            for k in range(m):
                p = A + d * (k + 0.5) / m
                if 575 < float(np.linalg.norm(p)) < 1130:
                    w.plate(p, X, d / L, (15, 15, L / m * 0.66), GOLD)
    w.part = "star"
    for k in range(34):
        g = 2.39996 * k; th = 0.72 + 0.5 * ((k * 7) % 34) / 34; d = np.array([math.cos(g) * math.cos(th), math.sin(th), math.sin(g) * math.cos(th)]); c = d * 1110
        for e in (X, W.unit(np.cross(d, X))):
            e = W.unit(e - d * float(e @ d)); w.plate(c, d, e, (11, 11, 62), GOLD if k % 3 else RUBY)


def kitchen(w):
    w.part = "kitchen table"
    c = np.array([390.0, FL, 660.0])
    for i in range(4):
        w.plate(c + UP * 128 + Z * (-69 + 46 * i), UP, X, (42, 16, 270), GOLD)
    for a in (-1, 1):
        for b in (-1, 1):
            w.plate(c + np.array([116.0 * a, 60, 70.0 * b]), X, UP, (20, 20, 116), GOLD)
    w.part = "cup"; w.ring(c + np.array([-92.0, 158, 40]), UP, 22, 38, 9, 9, RUBY)
    w.part = "man called Jerry"
    p, f, u, s = man(w, np.array([400.0, FL, 520.0]), W.unit(np.array([-0.1, 0, 1])), RUBY, 0.86, GOLD, ((1.0, 0.5), (1.0, 0.5)), JADE); w.plate(p(112, 214, -40), s, W.unit(f - u), (12, 12, 62), JADE)
    w.part = "paper that folded itself up"
    for q, (x, z, h) in enumerate(((-360.0, 700.0, 17), (400.0, 690.0, 0), (-190.0, 770.0, 9))):
        for i in range(h):
            w.plate(np.array([x, FL + 14 + 17 * i, z]), W.unit(UP + X * 0.07 * (-1) ** i), Z, (150, 9, 112), W.BLUE if i % 3 else JADE)
    for i in range(8):
        w.plate(c + np.array([-30.0 + 0, 146 - 34 * max(0, i - 2), 20 + 44.0 * min(i, 2) + 6 * (i % 2)]), UP if i < 3 else Z, X, (40, 8, 110), W.BLUE)
    w.part = "computer as big as a wardrobe"
    b = np.array([-520.0, FL, 420.0]); f = W.unit(np.array([0.7, 0, 0.7])); s = np.cross(UP, f)
    for i in range(3):
        for j in range(4):
            w.plate(b + s * (-104 + 104 * i) + UP * (50 + 96 * j), f, UP, (98, 86, 90), RUBY)
        for e in (0,):
            w.ring(b + s * (-104 + 104 * i) + UP * 300 + f * 52, f, 30, 14, 12, 10, GOLD)
        for j in range(5):
            w.plate(b + s * (-136 + 104 * i + 16 * j) + UP * 210 + f * 50, f, UP, (9, 12, 20), GOLD if (i + j) % 2 else JADE)
    w.part = "telephone that is off"
    c2 = c + np.array([92.0, 154, 34]); w.plate(c2, UP, X, (54, 34, 62), RUBY); w.plate(c2 + UP * 4 + X * -10 + Z * 66, UP, X, (17, 15, 82), RUBY); w.ring(c2 + UP * 24, UP, 18, 8, 9, 9, GOLD)
    w.part = "cow"
    for q, (x, z, g) in enumerate(((680.0, 330.0, 2.2), (-720.0, 160.0, 0.4), (700.0, -60.0, 4.0))):
        c = np.array([x, FL + 76, z]); f = on_(g, 0, 1); s = np.cross(UP, f)
        for i in range(3):
            w.plate(c + f * (-46 + 46 * i), UP, f, (66, 64, 43), GOLD if (i + q) % 2 else RUBY)
        w.plate(c + f * 100 + UP * 24, UP, f, (40, 36, 58), GOLD); w.plate(c + f * 122 + UP * 16, UP, s, (24, 20, 30), RUBY)
        for a in (-1, 1):
            w.plate(c + f * 86 + UP * 46 + s * 32 * a, UP, s, (14, 9, 32), RUBY)
            for b in (-1, 1):
                w.plate(c + f * 50 * a + s * 22 * b - UP * 52, s, UP, (15, 15, 44), GOLD)


def build(w):
    paper(w)
    telescope(w)
    kitchen(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "strip of printed paper", "ones and small numbers", "six that were not ones", "ring that he drew round it", "word next to it", "flat fence that tips", "fence that is bent like a saucer", "floor of shining metal", "horn that listens", "line that came down out of the sky", "star", "kitchen table", "cup", "man called Jerry", "paper that folded itself up", "computer as big as a wardrobe", "telephone that is off", "cow")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Stargazers", "membrane": "Moonshot", "cytoplasm": ("Spaceflight", "even"), "sky": "Phonographs"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Starling", "element": "Mass", "count": 4},
    {"species": "Midge", "element": "Time", "count": 2},
    {"species": "Fennec", "element": "Charge", "count": 2},
    {"species": "Comet", "element": "Space", "count": 4},
]
HIVES = []
