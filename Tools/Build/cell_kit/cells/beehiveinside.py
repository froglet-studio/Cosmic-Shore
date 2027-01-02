"""The inside of a bee hive, between two frames of comb, on the second Sunday in July."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "beehiveinside"
SEED = 5404
NAME = "They Know Who It Is by the Hat"
DESCRIPTION = "There is a creak, and it gets very light, and forty thousand of them stop what they are doing. It is only him. He comes every other Sunday, and he puffs a bit of smoke in, and he says good morning, and he tells them the news. You have to tell them. When his daughter got married he came down in his good suit and told them that, and he left them some cake. They have put it somewhere. The core is his head in the hat with the net on. He is trying to find the queen. She has got a green dot on her back, and she is just behind you, and nobody is going to say. Three of them are doing the dance that means there is a lime tree by the church, left at the wall, and it is good. One of them is new, and she has got it wrong, and eleven bees have set off for the post office."
ORIGIN = {
    "maker": "forty thousand sisters",
    "today": "six sides",
    "needs": "a man in a wide hat with a net over his face, his moustache, a smoker with puffs of smoke coming out, a glove with a small brush in it, walls of comb with six sides to every cell, honey in some of them and lids on others, grubs, pollen in three colours, a queen with a dot on her back and everybody round her facing in, bees walking, bees flying, three bees dancing in a figure of eight, a drone asleep, a piece of wedding cake, honey running down in drips, wooden bars with nails in, the lid lifted off, a lime branch, a moth who should not be in here, and the sky",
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
def keeper(w):
    N = 480
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.part = "face of the bee keeper"
        if v < 0.56:
            w.plate(d * 482, d, W.unit(np.cross(d, UP) + 0.01 * X), (50, 12, 50), W.BLUE)
    for e in (-1, 1):
        d = W.unit(np.array([0.36 * e, 0.14, 0.92])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 502; w.part = "eye of the bee keeper"; w.ring(c + d * 8, d, 92, 24, 34, 22, RUBY); w.ring(c + d * 8, d, 60, 26, 22, 17, W.BLUE); w.plate(c + d * 14, d, u, (62, 17, 66), JADE); w.plate(c + d * 28, d, u, (30, 11, 34), RUBY); w.part = "eye brow"
        for q in range(5):
            t = q / 4; w.plate(c + s * (118 * t - 59) + u * (136 - 20 * abs(2 * t - 1)) + d * 12, d, W.unit(s + u * 0.6 * (0.5 - t)), (34, 20, 30), GOLD)
    w.part = "nose of the bee keeper"; orb(w, np.array([0, -58.0, 528.0]), np.array([64, 60, 56]), 36, RUBY, 14); w.part = "moustache"
    for e in (-1, 1):
        for q in range(8):
            t = q / 7; d = W.unit(np.array([(0.05 + 0.50 * t) * e, -0.28 - 0.10 * math.sin(2.6 * t), 0.90])); g = W.unit(np.array([e, -0.45 + 0.9 * t, 0])); w.plate(d * 528, d, W.unit(g - d * (g @ d)), (74 * (1 - 0.75 * t) + 8, 24, 40), GOLD)
    w.part = "smile of the bee keeper"
    for q in range(7):
        t = q / 3 - 1; d = W.unit(np.array([0.20 * t, -0.50 + 0.06 * t * t, 0.85])); w.plate(d * 516, d, W.unit(X + UP * 0.5 * t), (20, 14, 31), RUBY)
    w.part = "net of the hat"
    for q in range(18):
        b = math.tau * (q + 0.5) / 18
        if math.sin(b) < -0.2:
            continue
        for m in range(6):
            h = 0.50 - 0.235 * m; d = np.array([math.cos(b) * math.cos(h), math.sin(h), math.sin(b) * math.cos(h)]); w.plate(d * 582, d, W.unit(UP - d * d[1]), (5, 5, 122), JADE); g = np.array([-math.sin(b), 0, math.cos(b)]); b2 = b + math.pi / 18; d2 = np.array([math.cos(b2) * math.cos(h), math.sin(h), math.sin(b2) * math.cos(h)]); w.plate(d2 * 582 + UP * 62, d2, np.array([-math.sin(b2), 0, math.cos(b2)]), (5, 5, 582 * math.cos(h) * math.tau / 18 - 14), JADE)
    w.part = "hat"
    for k in range(4):
        r = 560 + 62 * k; n = 40 + 3 * k
        for q in range(n):
            b = math.tau * q / n; o = np.array([math.cos(b), 0, math.sin(b)]); p = o * r + UP * (345 - 16 * k)
            if np.linalg.norm(p) < 1110:
                w.plate(p, W.unit(UP + o * 0.25), np.cross(UP, o), (57, 17, math.tau * r / n - 5), GOLD)
    for k in range(5):
        r = (400, 392, 370, 310, 200)[k]; n = (30, 30, 28, 22, 14)[k]
        for q in range(n):
            b = math.tau * q / n; o = np.array([math.cos(b), 0, math.sin(b)]); y = 390.0 + (0, 62, 122, 172, 200)[k]; w.plate(o * r + UP * y, W.unit(o + UP * (0, 0.05, 0.3, 1.0, 3.0)[k]), np.cross(UP, o), ((60, 60, 60, 76, 108)[k], 18, math.tau * r / n - 5), RUBY if k == 0 else GOLD)


def bee(w, c, g, n, k=1.0, dot=None, L=1.0):
    """One bee: which way it is going, which way is out, how big; a queen is a long one with a dot."""
    g = W.unit(g - n * (g @ n)); s = np.cross(n, g)
    for q in range(4):
        w.plate(c - g * (8 + 15 * q * L) * k + n * 12 * k, n, s, (14 * k * L, (20 - 3 * q) * k, (32 - 5 * q) * k), GOLD if q % 2 else RUBY)
    w.plate(c + g * 13 * k + n * 13 * k, n, s, (19 * k, 24 * k, 27 * k), GOLD); w.plate(c + g * 32 * k + n * 12 * k, n, s, (14 * k, 16 * k, 22 * k), RUBY)
    for e in (-1, 1):
        w.plate(c - g * 16 * k + s * 25 * k * e + n * 27 * k, W.unit(n + s * 0.3 * e), W.unit(-g + s * 0.75 * e), (16 * k, 4, 48 * k), W.BLUE)
    if dot is not None:
        w.plate(c + g * 13 * k + n * 28 * k, n, g, (12 * k, 7, 12 * k), dot)


def comb(w):
    """Two walls of cells that run away from you on either side, a floor and nothing overhead."""
    r = np.random.default_rng(10); R = 54.0; busy = []
    for e in (-1, 1):
        n = W.unit(np.array([-1.0 * e, 0.0, 0.22])); g = W.unit(np.cross(UP, n)); g = g if g[2] > 0 else -g; o0 = np.array([815.0 * e, 0, 130.0])
        for i in range(-5, 7):
            for j in range(-6, 8):
                c = o0 + g * (R * 1.732 * (i + 0.5 * (j % 2))) + UP * (R * 1.5 * j - 60); far = np.linalg.norm(c)
                if not 640 < far < 1085 or c[2] < -330:
                    continue
                w.part = "comb"
                for q in range(6):
                    b = math.pi / 3 * q; d = g * math.cos(b) + UP * math.sin(b); w.plate(c + d * R * 0.80, d, np.cross(n, d), (40, 8, R * 0.88), GOLD)
                kind = r.random(); y = j + 0.6 * i
                if y > 5:
                    w.part = "lid of a cell"; w.plate(c + n * 14, n, UP, (58, 12, 58), W.BLUE)
                elif kind < 0.36:
                    w.part = "honey in a cell"; w.plate(c - n * 6, n, UP, (56, 12, 56), RUBY)
                elif kind < 0.50:
                    w.part = "pollen in a cell"; w.plate(c - n * 2, n, W.unit(UP + g), (40, 24, 40), (JADE, RUBY, JADE)[(i + j) % 3])
                elif kind < 0.60 and y < 1:
                    w.part = "grub"
                    for q in range(5):
                        b = 0.6 + 1.0 * q; w.plate(c + (g * math.cos(b) + UP * math.sin(b)) * 19, n, -g * math.sin(b) + UP * math.cos(b), (13, 15, 16), W.BLUE)
                elif kind > 0.86 and abs(c[1]) < 420:
                    busy.append((c + n * 34, n, r.normal(size=3)))
    w.part = "bee walking"
    for c, n, g in busy[:26]:
        bee(w, c, g, n, 1.25)
    w.part = "wooden bar"
    for e in (-1, 1):
        for y in (590.0, -650.0):
            for q in range(9):
                p = np.array([(800.0 - 10 * q * 0) * e, y, 520.0 - 92 * q])
                if np.linalg.norm(p) < 1105:
                    w.plate(p, UP, Z, (120, 44, 88), JADE)
                    if q % 3 == 0:
                        w.plate(p + UP * 26, UP, X, (15, 9, 15), RUBY)
    w.part = "floor of the hive"
    for x in range(-7, 8):
        for z in range(-4, 8):
            p = np.array([92.0 * x, -745.0, 92.0 * z])
            if np.linalg.norm(p) < 1095:
                w.plate(p, UP, Z, (86, 20, 86), RUBY if (x + 20) % 4 == 0 else W.BLUE)
    w.part = "honey running down"
    for x, y, z, L in ((640.0, 520.0, 380.0, 4), (-650.0, 520.0, 300.0, 6), (-630.0, 520.0, 470.0, 3), (650.0, 520.0, 180.0, 5)):
        for q in range(L):
            w.plate(np.array([x, y - 46 * q, z]), Z, UP, (20 - 1.5 * q, 18 - 1.5 * q, 43), RUBY)
        orb(w, np.array([x, y - 46 * L - 8, z]), np.array([18, 26, 18]), 12, RUBY, 9)


def court(w):
    w.part = "queen"; c = np.array([330.0, -715.0, 560.0]); n = UP; g = W.unit(np.array([-0.5, 0, 0.6])); bee(w, c, g, n, 2.6, JADE, 1.35); w.part = "bee round the queen"
    for q in range(11):
        b = math.tau * q / 11; o = np.array([math.cos(b), 0, math.sin(b)]); p = c - g * 30 + o * 158
        if np.linalg.norm(p) < 1090:
            bee(w, p, -o, n, 1.15)
    w.part = "bee dancing"
    for q in range(3):
        b = 0.7 + 2.1 * q; p = np.array([-400.0 + 118 * math.sin(b), -715.0, 560.0 + 70 * math.sin(2 * b)]); bee(w, p, np.array([math.cos(b), 0, 1.2 * math.cos(2 * b)]), UP, 1.5)
    w.part = "steps of the dance"
    for q in range(40):
        b = math.tau * q / 40; w.plate(np.array([-400.0 + 150 * math.sin(b), -731.0, 560.0 + 88 * math.sin(2 * b)]), UP, W.unit(np.array([150 * math.cos(b), 0, 176 * math.cos(2 * b)])), (7, 6, 14), RUBY)
    w.part = "bee flying"; r = np.random.default_rng(12)
    for q in range(26):
        a = 2.4 * q; h = r.uniform(620, 740); p = np.array([math.cos(a) * h * 0.95, math.sin(a) * h * 0.72, r.uniform(120, 560)])
        if 640 < np.linalg.norm(p) < 1060 and p[1] > -560:
            bee(w, p, r.normal(size=3) * np.array([1, 0.3, 1]), W.unit(UP + 0.5 * Z), 1.35)
    w.part = "piece of wedding cake"; c = np.array([20.0, -690.0, 700.0])
    for m in range(3):
        w.plate(c + UP * (20 * m - 10), UP, X, (74, 17, 104), W.BLUE if m != 1 else GOLD)
    for q in range(4):
        orb(w, c + np.array([26.0 * q - 39, 46, 0]), 11, 6, W.BLUE, 7)
    w.part = "smoker"; c = np.array([600.0, 40.0, 560.0])
    c = np.array([-560.0, 330.0, 520.0]); g = W.unit(np.array([0.5, -0.5, 0.2])); s, _ = W.tangent_pair(g)
    for q in range(5):
        w.ring(c + g * (34 * q - 90), g, 66, 32, 17, 14, JADE)
    for q in range(4):
        w.ring(c + g * (84 + 26 * q), g, 52 - 12 * q, 25, 14, 11, RUBY)
    w.plate(c + s * 100 - g * 30, s, g, (92, 40, 130), RUBY); w.part = "smoke"
    for q in range(7):
        p = c + g * (215 + 50 * q) + UP * 9 * q * q + X * 16 * q
        if 600 < np.linalg.norm(p) < 1080:
            orb(w, p, 20 + 5 * q, 12 + 2 * q, W.BLUE, 7)
    w.part = "glove with a brush"; c = np.array([560.0, 280.0, 590.0]); w.plate(c, Z, UP, (92, 46, 100), GOLD)
    for q in range(4):
        w.rod([c + np.array([-36.0 + 24 * q, -52, 0]), c + np.array([-40.0 + 24 * q, -96, 10]), c + np.array([-34.0 + 24 * q, -118, -16])], 21, 24, 30, GOLD, normal=Z)
    w.rod([c + np.array([120.0, -70, 24]), c + np.array([-110.0, -108, 40])], 17, 17, 46, JADE, normal=Z)
    for q in range(9):
        w.plate(c + np.array([-118.0 - 10 * q, -134.0 - 2 * q, 42]), Z, UP, (7, 14, 54), W.BLUE)
    w.part = "drone asleep"; bee(w, np.array([640.0, -722.0, 380.0]), np.array([1.0, 0, 0.3]), UP, 1.9, None, 0.9)


def build(w):
    keeper(w)
    court(w)
    comb(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face of the bee keeper", "eye of the bee keeper", "eye brow", "nose of the bee keeper", "moustache", "smile of the bee keeper", "net of the hat", "hat", "comb", "lid of a cell", "honey in a cell", "pollen in a cell", "grub", "bee walking", "wooden bar", "floor of the hive", "honey running down", "queen", "bee round the queen", "bee dancing", "steps of the dance", "bee flying", "piece of wedding cake", "smoker", "smoke", "glove with a brush", "drone asleep")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Hive", "membrane": "Itgoesonlikethat", "cytoplasm": ("Bee", "streams"), "sky": "Skeps"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Foxglove", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Sunflower", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Ladybird", "element": "Time", "count": 2},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
