"""All of the way round the world, twice, and a bit left over."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "backofthequeue"
SEED = 5511
NAME = "Excuse Me, Is This the End"
DESCRIPTION = "Nobody knows what it is for. It started outside a shop in Hull. There were four people, and they looked as if they knew something, so a man stood behind them. The core is the world. The queue went down to the sea, and it got on a boat. It went over the mountains, and it kept to the left. It has been going for eleven years, and last Thursday a lady at the front of it turned a corner and came up behind a man in a brown coat. She said, excuse me, is this the end. He said that he thought so. So it is all the way round now. There is no front, and there is no back, and everyone has moved up. It has never been so happy. There are two weddings a week. There is a man who sells chairs. There is a king, and he has got to wait like everybody else. There is one penguin, and he was only standing there. The shop in Hull has shut. It sold buttons."
ORIGIN = {
    "maker": "the penguin",
    "today": "who was only standing there",
    "needs": "a very big globe with land and sea and ice at the top, a long line of people who stand all round it and wind out into the sky on a path, people with hats, bags and umbrellas, a king with a crown, a penguin, a cow, a tent, a stack of chairs, a boat full of people with a funnel, a sign that says BACK, a small shop with an awning and buttons, a balloon with a basket, a moon with one person waiting on it, and mountains with snow",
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
def land(d):
    a, b = math.atan2(d[0], d[2]), math.asin(max(-1.0, min(1.0, d[1])))
    for x, y, p, q, t in ((0.15, 0.30, 0.42, 0.34, 0.4), (0.38, -0.30, 0.26, 0.48, 0.2), (-0.95, 0.42, 0.62, 0.36, -0.2), (-1.35, -0.42, 0.32, 0.22, 0.2), (1.75, 0.55, 0.50, 0.36, 0.3), (1.55, -0.35, 0.28, 0.52, -0.2), (-2.4, 0.50, 0.66, 0.30, 0.1), (-0.30, -0.05, 0.16, 0.22, 0.5), (3.0, -0.2, 0.22, 0.2, 0.0)):
        u, v = ((a - x + math.pi) % (2 * math.pi) - math.pi) * math.cos(b), b - y; u, v = u * math.cos(t) + v * math.sin(t), v * math.cos(t) - u * math.sin(t)
        if (u / p) ** 2 + (v / q) ** 2 < 1 + 0.35 * math.sin(7 * a + 5 * b):
            return True
    return False


def world(w):
    n = 640
    for i in range(n):
        v = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); L = land(d); ice = abs(v) > 0.90; w.part = "ice at the top" if ice else "land" if L else "sea"
        w.plate(d * (500 if L or ice else 482), d, W.unit(np.cross(UP, d) + 0.001 * X), (56, 26 if L else 14, 58), W.BLUE if ice else GOLD if L else JADE)
    w.part = "mountain with snow"
    for a, b in ((0.05, 0.42), (0.22, 0.36), (-0.9, 0.5), (-0.72, 0.42), (0.36, -0.2)):
        d = np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)])
        for m in range(3):
            w.ring(d * (524 + 20 * m), d, 25 - 9 * m, 19, 14, 7, W.BLUE if m == 2 else RUBY)


def way(t):
    """The path of the queue, t from 0 to 1: once and a half round the world, then out into the sky."""
    a = 1.75 + 2 * math.pi * 1.62 * t; R = 660 + 300 * t ** 1.3; y = 130 * math.sin(a + 0.6) * (1 - 0.3 * t) - 150 + 330 * t; r = math.sqrt(max(1.0, R * R - y * y)); return np.array([math.cos(a) * r, y, math.sin(a) * r])


def one(w, c, up, f, k, T):
    s = W.unit(np.cross(up, f)); h = c + up * 88; w.part = "eye of somebody who waits"
    for g in (-1, 1):
        w.plate(h + s * 9 * g + f * 27 + up * 4, f, up, (8, 8, 11), W.BLUE if T != W.BLUE else RUBY)
    w.part = "somebody who waits"; orb(w, h, 22, 10, GOLD if T != GOLD else JADE, 8); w.ring(c + up * 46, up, 20, 46, 13, 8, T); w.ring(c + up * 12, up, 13, 18, 12, 7, W.BLUE if T != W.BLUE else JADE); j = k % 6
    if j == 0:
        w.part = "hat"; w.ring(h + up * 18, up, 29, 8, 12, 9, T); w.ring(h + up * 34, up, 15, 22, 10, 7, T)
    elif j == 1:
        w.part = "bag"; w.plate(c + s * 40 + up * 18, f, up, (28, 16, 30), RUBY if T != RUBY else JADE)
    elif j == 2:
        w.part = "umbrella"; p = c + s * 30; w.rod([p + up * 50, p + up * 124], 6, 6, 36, GOLD, normal=f)
        for m in range(2):
            w.ring(p + up * (124 - 13 * m), up, 14 + 24 * m, 22, 8, 8 + 3 * m, RUBY if T != RUBY else W.BLUE)
    elif j == 3:
        w.part = "hat"; w.ring(h + up * 22, up, 17, 14, 12, 7, W.BLUE if T != W.BLUE else RUBY); orb(w, h + up * 42, 8, 5, GOLD, 7)


def queue(w):
    N, M = 62, 74
    for k in range(M):
        t = (k + 0.5) / M; c = way(t); g = W.unit(way(t + 0.003) - way(t - 0.003)); up = W.unit(UP - g * np.dot(UP, g))
        if np.linalg.norm(c + up * 125) < 1140:
            one(w, c + up * 14, up, g, k, (RUBY, JADE, W.BLUE)[k % 3])
    w.part = "path of the queue"
    for k in range(N):
        t = (k + 0.5) / N; c = way(t); g = W.unit(way(t + 0.003) - way(t - 0.003)); w.plate(c, W.unit(UP - g * np.dot(UP, g)), g, (84, 13, np.linalg.norm(way((k + 1) / N) - way(k / N)) - 7), W.BLUE if k % 2 else RUBY)


def special(w, c):
    w.part = "crown of the king"; k = c + np.array([-150.0, 0, 0]); h = k + UP * 96
    for q in range(7):
        a = 2 * math.pi * q / 7; w.plate(h + np.array([math.cos(a) * 27, 40, math.sin(a) * 27]), np.array([math.cos(a), 0, math.sin(a)]), UP, (15, 9, 34), GOLD)
    w.part = "king who waits"
    for e in (-1, 1):
        w.ring(h + np.array([12.0 * e, 4, 32]), Z, 5, 9, 9, 6, JADE)
    orb(w, h, 31, 14, W.BLUE, 9)
    for m in range(3):
        w.ring(k + UP * (52 - 26 * m), UP, 26 + 10 * m, 24, 14, 10, RUBY if m < 2 else W.BLUE)
    w.part = "penguin"; k = c + np.array([10.0, -6, 24]); h = k + UP * 74
    for e in (-1, 1):
        w.ring(h + np.array([11.0 * e, 4, 27]), Z, 4, 9, 8, 6, GOLD); w.plate(k + np.array([44.0 * e, 10, 0]), W.unit(X * e + Z * 0.2), W.unit(UP + X * 0.25 * -e), (28, 10, 72), JADE); w.plate(k + np.array([16.0 * e, -50, 18]), UP, Z, (22, 9, 34), GOLD)
    w.plate(h + np.array([0, -5.0, 38]), Z, UP, (12, 24, 9), GOLD); orb(w, h, 28, 13, JADE, 9); w.plate(k + np.array([0, 4.0, 40]), Z, UP, (42, 10, 74), W.BLUE); orb(w, k, np.array([38, 50, 34]), 20, JADE, 10); w.part = "cow who waits"; k = c + np.array([190.0, 0, 0]); h = k + np.array([-68.0, 66, 26])
    for e in (-1, 1):
        w.ring(h + np.array([12.0 * e, 8, 30]), Z, 5, 9, 9, 6, RUBY); w.plate(h + np.array([36.0 * e, 10, 0]), Z, X, (17, 10, 30), RUBY); w.rod([h + np.array([18.0 * e, 28, 0]), h + np.array([34.0 * e, 50, 0])], 10, 10, 18, GOLD, normal=Z)
    w.plate(h + np.array([0, -16.0, 36]), Z, X, (22, 20, 42), GOLD); orb(w, h, 31, 14, W.BLUE, 9); orb(w, k + UP * 24, np.array([72, 40, 34]), 26, W.BLUE, 10)
    for x in (-40.0, 44.0):
        w.plate(k + np.array([x, -38, 14]), Z, UP, (16, 16, 50), W.BLUE)


def rest(w):
    special(w, np.array([-20.0, -430.0, 740.0])); w.part = "letters on the sign"; c = np.array([-600.0, 380.0, 640.0]); g = W.unit(np.array([0.4, -0.2, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); write_(w, "BACK", c + g * 15, g, u, 8.5, 11, GOLD); w.part = "sign"; w.plate(c, g, s, (96, 10, 270), RUBY); w.rod([c - u * 54, c - u * 210], 17, 17, 50, JADE, normal=g); w.part = "button in the shop"; c = np.array([640.0, 380.0, 610.0]); g = W.unit(np.array([-0.4, -0.2, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s)
    for q, T in enumerate((RUBY, GOLD, RUBY)):
        w.ring(c + g * 17 + s * (52 * q - 52) - u * 14, g, 14, 9, 12, 9, T)
    w.part = "awning"
    for q in range(8):
        w.plate(c + s * (27 * q - 94.5) + u * 62 + g * 42, W.unit(g * 0.7 + u), W.unit(g - u * 0.7), (24, 10, 84), RUBY if q % 2 else W.BLUE)
    w.part = "small shop"; w.plate(c, g, s, (150, 14, 214), JADE); w.plate(c + u * 120 - g * 6, g, s, (52, 14, 214), GOLD); w.part = "boat full of people"; c = np.array([-540.0, -430.0, 640.0])
    for m in range(3):
        w.plate(c - UP * 28 * m, UP, X, (92 - 18 * m, 25, 270 - 46 * m), JADE if m % 2 else RUBY)
    w.ring(c + np.array([50.0, 62, 0]), UP, 25, 92, 12, 10, GOLD)
    for m in range(3):
        orb(w, c + np.array([64.0 + 30 * m, 134 + 28 * m, 0]), 17 + 6 * m, 8, W.BLUE, 9)
    for q in range(4):
        x = (-104.0, -62.0, -20.0, 104.0)[q]; w.ring(c + np.array([x, 34, 10]), UP, 15, 38, 11, 8, (JADE, W.BLUE, JADE, W.BLUE)[q]); orb(w, c + np.array([x, 74, 10]), 18, 9, GOLD, 8)
    w.part = "chair to sell"; c = np.array([560.0, -420.0, 660.0])
    for m in range(4):
        w.plate(c + UP * (52 * m - 60), UP, X, (74, 12, 78), GOLD); w.plate(c + np.array([38.0, 52.0 * m - 28, 0]), X, UP, (70, 10, 46), RUBY)
        for x in (-30.0, 24.0):
            w.plate(c + np.array([x, 52.0 * m - 87, 26]), Z, UP, (9, 9, 36), JADE)
    w.part = "balloon with a basket"; c = np.array([330.0, 620.0, 560.0]); orb(w, c, np.array([88, 98, 88]), 54, RUBY, 13); w.ring(c, UP, 98, 24, 12, 22, GOLD); w.ring(c - UP * 170, UP, 26, 38, 11, 10, JADE)
    for q in range(4):
        a = 0.8 + math.pi / 2 * q; o = np.array([math.cos(a), 0, math.sin(a)]); w.rod([c - UP * 90 + o * 46, c - UP * 150 + o * 27], 6, 6, 30, W.BLUE, normal=Z)
    w.part = "moon with one person on it"; c = np.array([-330.0, 640.0, 560.0]); orb(w, c, 84, 54, W.BLUE, 14); w.ring(c + np.array([20.0, 16, 86]), Z, 15, 12, 10, 9, JADE); w.ring(c + np.array([-34.0, -26, 76]), W.unit(Z - X * 0.4), 10, 12, 9, 8, JADE); one(w, c + UP * 98, UP, W.unit(Z + X * 0.3), 1, RUBY); w.part = "tent"; c = np.array([-780.0, -60.0, 520.0])
    for e in (-1, 1):
        for m in range(3):
            w.plate(c + np.array([(54.0) * e, 0, 60.0 * m - 60]), W.unit(X * e + UP * 0.75), W.unit(UP - X * 0.75 * e), (56, 10, 138), JADE if m % 2 else GOLD)


def build(w):
    world(w)
    rest(w)
    queue(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ice at the top", "land", "sea", "mountain with snow", "path of the queue", "eye of somebody who waits", "somebody who waits", "hat", "bag", "umbrella", "crown of the king", "king who waits", "penguin", "cow who waits", "letters on the sign", "sign", "button in the shop", "awning", "small shop", "boat full of people", "chair to sell", "balloon with a basket", "moon with one person on it", "tent")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Marchers", "membrane": "Brollies", "cytoplasm": ("Umbrella", "rings"), "sky": "Justcameinformilk"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Penguin", "element": "Time", "count": 3},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
