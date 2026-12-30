"""The back seat of a small old car on a wet road in Wales, at ten past nine in the evening."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, turned, line

KEY = "nothalfwayyet"
SEED = 5535
NAME = "We Are Not Even Half Way Yet"
DESCRIPTION = "It has been following them since Shrewsbury. The core is the moon. It has kept up with them all of the way, past the lorries and round every bend, and it never overtakes. Dad is driving. He can see you in the mirror and he has got the eyes on. Mum has got the map. She has turned it round, and then she has turned all of it round again, and she has said, well, there was a river. There was a sandwich at six. The dog has had it. He has got his whole head out of the window with his ears inside out, and he has never been as happy in his life. The wipers are saying something, over and over, and once you have heard what it is then you can not stop hearing it. Nobody is allowed to ask. It was asked eleven times before Oswestry. So you sit there with your chin on your knees and it is warm, and the seat hums, and the moon is just there, going along. You do hope that it is not half way yet."
ORIGIN = {
    "maker": "the moth",
    "today": "in the head lamps",
    "needs": "the moon in a wind screen with the drops running off it, two wipers half way across, the backs of two heads over two front seats, one with a cap and one with curls, a mirror in the middle with a pair of eyes in it, a big round steering wheel, a map with lines that is much too large, dials with needles, a dog with his ears out behind him at the side window, a tree that swings on a string, a wet road that runs away with a white line, dark hills on both sides, one lit window, two knees and a bag of sweets",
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
def moon(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); r = np.random.default_rng(5); w.part = "wiper"
    for x in (330.0, -120.0):
        a = np.array([x, -330.0, 575.0]); b = a + np.array([-250.0, 330.0, 0]); w.rod([a, (a + b) / 2, b], 15, 14, 60, JADE, normal=Z); u = W.unit(np.array([-0.45, 1.0, 0])); w.rod([b - u * 190 + Z * 14, b + Z * 14, b + u * 190 + Z * 14], 24, 12, 62, JADE, normal=Z)
    w.part = "drop on the glass"
    for q in range(46):
        x, y = r.uniform(-560, 560), r.uniform(-250, 420); c = np.array([x, y, 590.0 + 6 * (q % 3)]); k = r.uniform(9, 17); w.ring(c, Z, k, 9, k * 1.1, 7, W.BLUE); w.plate(c + UP * k * 2.6, Z, UP, (k * 0.7, 8, k * 2.4), W.BLUE)
    w.part = "crater"
    for x, y, k in ((-150.0, 120.0, 74.0), (130.0, -60.0, 92.0), (60.0, 250.0, 52.0), (-210.0, -160.0, 46.0), (270.0, 160.0, 38.0), (-40.0, -290.0, 56.0)):
        p = f(x, y, 500); g = W.unit(p); w.ring(p, g, k, 17, 17, max(9, int(k / 5)), GOLD); w.ring(p - g * 6, g, k * 0.52, 9, k * 0.5, 9, W.BLUE)
    w.part = "moon"
    for m in range(16):
        b = -1.42 + 0.189 * m; R = 490 * math.cos(b); n = max(6, int(2 * math.pi * abs(R) / 92))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 482, d, np.array([-math.sin(a), 0, math.cos(a)]), (88, 11, 2 * math.pi * abs(R) / n - 5), GOLD)


def front(w):
    w.part = "pair of eyes in the mirror"; c = np.array([0, 330.0, 800.0])
    for e in (-1, 1):
        w.ring(c + np.array([44.0 * e, 0, 22]), Z, 16, 12, 16, 10, W.BLUE); w.plate(c + np.array([44.0 * e, 0, 26]), Z, UP, (12, 14, 12), RUBY); w.rod([c + np.array([18.0 * e, 24, 24]), c + np.array([44.0 * e, 34, 24]), c + np.array([72.0 * e, 32, 24])], 10, 9, 28, RUBY, normal=Z)
    w.part = "mirror"
    for i in range(6):
        w.plate(c + np.array([-90.0 + 36 * i, 0, 0]), Z, X, (74, 11, 34), GOLD)
    for y in (-46.0, 46.0):
        w.plate(c + UP * y + Z * 4, Z, X, (15, 24, 236), JADE)
    for e in (-1, 1):
        w.plate(c + X * 117 * e + Z * 4, Z, UP, (15, 24, 76), JADE)
    w.rod([c + UP * 58, c + UP * 130 - Z * 40], 15, 15, 40, JADE, normal=X); w.part = "tree on a string"; w.rod([c - UP * 58 + X * 30, c - UP * 120 + X * 36], 4, 5, 30, W.BLUE, normal=Z)
    for m in range(4):
        w.plate(c + np.array([38.0 + 2 * m, -136.0 - 17 * m, 0]), Z, X, (15, 8, 20 + 14 * m), JADE)
    for e, t in ((-1, JADE), (1, RUBY)):
        h = np.array([330.0 * e, -120.0, 740.0])
        if e < 0:
            w.part = "cap"; w.ring(h + UP * 44, UP, 82, 34, 18, 20, RUBY); w.ring(h + UP * 74, UP, 50, 24, 48, 15, RUBY); w.ring(h + UP * 92, UP, 14, 16, 26, 8, RUBY); w.part = "back of a head"; orb(w, h, 74, 44, GOLD, 12)
        else:
            w.part = "curl"
            for q in range(26):
                d = W.unit(np.array([math.cos(q * 2.4) * math.sqrt(1 - ((q + 0.5) / 26 * 1.3 - 0.4) ** 2), (q + 0.5) / 26 * 1.3 - 0.4, math.sin(q * 2.4) * math.sqrt(1 - ((q + 0.5) / 26 * 1.3 - 0.4) ** 2)])); w.ring(h + d * 84, d, 18, 14, 18, 8, W.BLUE)
            w.part = "back of a head"; orb(w, h, 68, 38, GOLD, 12)
        for k in (-1, 1):
            w.ring(h + X * 78 * k - UP * 8, X, 14, 14, 13, 8, GOLD)
        w.part = "front seat"
        for i in range(5):
            for j in range(4):
                p = h + np.array([-104.0 + 52 * i, -130.0 - 62 * j, 40.0]); w.plate(p + Z * 14 * (i % 2), Z, UP, (49, 26, 58), t if i % 2 else (RUBY if t == JADE else JADE))
        w.rod([h + np.array([-128.0, -104, 40]), h + np.array([0, -88.0, 40]), h + np.array([128.0, -104, 40])], 26, 34, 58, W.BLUE, normal=Z)
    w.part = "steering wheel"; c = np.array([-330.0, -190.0, 545.0]); g = W.unit(np.array([0, 0.25, 1.0])); w.ring(c, g, 178, 24, 22, 36, W.BLUE)
    for a in (0.5, 2.64, 4.71):
        d = np.array([math.cos(a), math.sin(a), -0.25 * math.sin(a)]); w.rod([c + d * 24, c + d * 164], 22, 14, 44, JADE, normal=g)
    w.part = "map"; c = np.array([330.0, -190.0, 560.0])
    for i in range(7):
        for j in range(4):
            g = W.unit(np.array([0.35 * (-1) ** i, 0.1, 1.0])); w.plate(c + np.array([-190.0 + 63 * i, 96.0 - 64 * j, 0]), g, UP, (60, 8, 60), W.BLUE)
            if (i * 3 + j) % 4 != 1:
                w.part = "line on the map"; a = 0.6 * i + 1.1 * j; w.plate(c + np.array([-190.0 + 63 * i, 96.0 - 64 * j, 0]) - g * 11, g, np.array([math.cos(a), math.sin(a), 0]), (8, 8, 52), RUBY if j % 2 else JADE); w.plate(c + np.array([-190.0 + 63 * i, 96.0 - 64 * j, 0]) + g * 11, g, W.unit(np.array([math.cos(a), math.sin(a), -0.35 * (-1) ** i * math.cos(a)])), (8, 8, 52), RUBY if j % 2 else GOLD); w.part = "map"


def car(w):
    w.part = "frame of the wind screen"; P = [np.array([x, y, 610.0]) for x, y in ((-690.0, -330.0), (-700.0, -100.0), (-670.0, 180.0), (-600.0, 400.0), (-420.0, 500.0), (-140.0, 530.0), (140.0, 530.0), (420.0, 500.0), (600.0, 400.0), (670.0, 180.0), (700.0, -100.0), (690.0, -330.0))]; Q = [P[i] + (P[i + 1] - P[i]) * s for i in range(11) for s in (0, 0.34, 0.67)] + [P[-1]]; w.rod(Q, 72, 50, 74, RUBY, normal=Z); w.part = "dial"
    for x in (-430.0, -240.0, 0.0):
        c = np.array([x, -400.0, 560.0]); w.ring(c, Z, 52, 24, 15, 16, GOLD); w.plate(c + np.array([12.0, 12, 8]), Z, W.unit(np.array([1.0, 1.0, 0])), (9, 9, 44), RUBY)
    w.part = "dash board"
    for i in range(13):
        w.plate(np.array([-630.0 + 105 * i, -350.0, 520.0]), UP, X, (110, 24, 99), JADE if i % 2 else RUBY)
    w.part = "dog at the window"; c = np.array([-800.0, 60.0, 520.0]); orb(w, c, np.array([78, 66, 70]), 38, GOLD, 12); w.rod([c + np.array([30.0, -10, -50]), c + np.array([40.0, -16, -110]), c + np.array([44.0, -24, -160])], 60, 54, 44, GOLD, normal=UP); orb(w, c + np.array([46.0, -8, -186]), 20, 9, RUBY, 8)
    for k, y in enumerate((44.0, 4.0)):
        w.rod([c + np.array([20.0 + 30 * k, y + 20, 40]), c + np.array([44.0 + 30 * k, y + 60, 100]), c + np.array([40.0 + 30 * k, y + 74, 170])], 50, 14, 48, RUBY, normal=X)
    w.ring(c + np.array([72.0, 16, -26]), X, 14, 13, 13, 9, W.BLUE); w.part = "knee"
    for e in (-1, 1):
        orb(w, np.array([84.0 * e, -440.0, 760.0]), np.array([70, 56, 62]), 30, JADE if e > 0 else RUBY, 11)
    w.part = "bag of sweets"; c = np.array([0, -350.0, 790.0]); w.ring(c - UP * 22, UP, 30, 40, 10, 11, W.BLUE); w.ring(c + UP * 20, UP, 36, 36, 9, 12, RUBY)
    for q in range(6):
        orb(w, c + np.array([18 * math.cos(q), 38 + 7 * (q % 2), 18 * math.sin(q)]), 11, 5, (GOLD, JADE, RUBY)[q % 3], 7)
    w.part = "white line"
    for q in range(9):
        p = np.array([0, -590.0, 330.0 - 145 * q])
        if 600 < np.linalg.norm(p) < 1060:
            w.plate(p, UP, Z, (30, 12, 84), W.BLUE)
    w.part = "dark hill"
    for e in (-1, 1):
        for q in range(4):
            x = (760.0 + 40 * (q % 2)) * e; z = 180.0 - 210 * q; h = 250 + 100 * math.sin(q * 1.7 + e)
            for m in range(6):
                y = -330.0 + m * h / 5; wd = 250 * (1 - m / 6.5); p = np.array([x, y, z])
                if np.linalg.norm(p) < 1000:
                    w.plate(p, W.unit(np.array([-0.6 * e, 0.5, 0.6])), Z, (h / 5 * 1.0, 16, wd), JADE if m < 4 else W.BLUE)
    w.part = "lit window"; w.plate(np.array([640.0, -230.0, 260.0]), Z, UP, (34, 14, 40), GOLD)


def build(w):
    moon(w)
    front(w)
    car(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "wiper", "drop on the glass", "crater", "moon", "pair of eyes in the mirror", "mirror", "tree on a string", "cap", "curl", "back of a head", "front seat", "steering wheel", "map", "line on the map", "frame of the wind screen", "dial", "dash board", "dog at the window", "knee", "bag of sweets", "white line", "dark hill", "lit window")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Splash", "membrane": "Brollies", "cytoplasm": ("Bubbles", "streams"), "sky": "Everythingtheyown"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Egret", "element": "Space", "count": 4},
]
HIVES = []
