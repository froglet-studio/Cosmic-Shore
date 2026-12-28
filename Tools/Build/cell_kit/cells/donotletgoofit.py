"""The inside of a beach towel, on the front at Skegness, in a stiff breeze."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "donotletgoofit"
SEED = 5467
NAME = "Do Not Let Go of It"
DESCRIPTION = "There is a way to do this, and everybody's father knows it. You hold the towel with your teeth. The core is his hat. It is a straw one, and he has kept it on, so that he will feel dressed. He has got one leg out of the wet ones, and he has not got it into the dry ones yet, and there is sand on it. This is the part where you must not laugh. There is a gust coming. You can see it coming up the beach. It has had a windbreak and two newspapers. His wife is holding a corner, and she has just seen somebody that she knows. She is going to wave. There is a dog who has got the dry ones. There is a school trip having its lunch along the wall. They have all stopped chewing. They were told to look out for something to draw."
ORIGIN = {
    "maker": "the school trip",
    "today": "who have all stopped chewing",
    "needs": "a big straw hat with a band and a frayed brim, a towel all round it in wide stripes with a fringe at the top and folds that swing, a clothes peg on it, a gap where it has come open, a pair of knees with sand on them, trunks round one ankle with an anchor on, a row of children on a wall with sandwiches, a dog running off with a pair of trousers, a lady at a corner with one arm up, a gust in long curls with a newspaper in it, a crab next to a big toe, a sandcastle with a flag, a bucket, gulls, an ice cream upside down, and one flip flop",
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
def straw(w):
    r = np.random.default_rng(7); w.part = "band of the hat"; n = 46
    for m in range(3):
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * 510 + UP * (-70 + 38 * m), o, np.array([math.cos(a), 0, -math.sin(a)]), (34, 24, 2 * math.pi * 510 / n - 5), RUBY if m != 1 else W.BLUE)
    w.part = "crown of the hat"
    for m in range(10):
        b = 0.13 + 0.142 * m; n = max(6, int(2 * math.pi * 505 * math.cos(b) / 58))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]); t = W.unit(np.cross(UP, d) + 1e-6 * X); w.plate(d * 500 + UP * 14, d, W.unit(t + np.cross(d, t) * 0.55 * (-1) ** (m + q)), (24, 20, 66), GOLD)
    w.part = "brim of the hat"
    for m in range(5):
        R = 520 + 50 * m; n = int(2 * math.pi * R / 70)
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); t = np.array([math.cos(a), 0, -math.sin(a)]); y = -112 - 13 * m + 18 * math.sin(3 * a + 1); w.plate(o * R + UP * y, W.unit(UP + o * 0.24), W.unit(t + o * 0.5 * (-1) ** (m + q)), (24, 15, 74), GOLD if (m + q) % 4 else JADE)
    w.part = "frayed edge"
    for q in range(64):
        a = 2 * math.pi * q / 64 + r.uniform(-0.03, 0.03); o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * 768 + UP * (-178 + 18 * math.sin(3 * a + 1)), UP, W.unit(o + r.uniform(-0.5, 0.5, 3)), (6, 6, r.uniform(36, 76)), GOLD)
    w.part = "face in the towel"
    for i in range(260):
        v = 1 - 2 * (i + 0.5) / 260; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)])
        if v < -0.16:
            w.plate(d * 474, d, W.unit(np.cross(d, UP) + 0.01 * X), (78, 15, 78), JADE)
    for e in (-1, 1):
        d = W.unit(np.array([0.30 * e, -0.44, 0.86])); w.part = "worried eye"; w.ring(d * 528, d, 14, 14, 24, 8, RUBY); w.ring(d * 518, d, 48, 14, 34, 14, W.BLUE); w.part = "worried eyebrow"
        for q in range(5):
            t = -1 + 0.5 * q; d2 = W.unit(np.array([0.30 * e + 0.12 * t, -0.275 - 0.05 * t * e, 0.86])); w.plate(d2 * 524, d2, W.unit(X - UP * 0.42 * e), (15, 16, 32), RUBY)


def towel(w):
    """Wide stripes, hanging from a wavy top; there is a gap at the front where it has come open."""
    n = 40; K = 9
    for k in range(K):
        y = 600.0 - 142 * k
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; gap = abs(math.atan2(math.sin(a - math.pi / 2), math.cos(a - math.pi / 2)))
            if gap < 0.90 - 0.03 * k:
                continue
            R = 880 + 46 * math.sin(6 * a + 0.35 * k) + 5 * k; R1 = 880 + 46 * math.sin(6 * a + 0.35 * (k + 1)) + 5 * k; dr = 46 * 6 * math.cos(6 * a + 0.35 * k); o = np.array([math.cos(a), 0, math.sin(a)]); t = np.array([-math.sin(a), 0, math.cos(a)]); T = W.unit(t * R + o * dr); N = W.unit(np.cross(T, UP)); N = N if np.dot(N, o) > 0 else -N; p = o * R + UP * y
            if np.linalg.norm(p) < 1100:
                w.part = "stripe of the towel"; w.plate(p, N, UP, (2 * math.pi * 880 / n * 0.95, 15, 134), (RUBY, W.BLUE, JADE, W.BLUE)[k % 4])
            if k == 0:
                w.part = "fringe of the towel"
                for m in (-1, 1):
                    p2 = o * R + T * 34 * m + UP * (y + 100)
                    if np.linalg.norm(p2) < 1110:
                        w.plate(p2, N, W.unit(UP + T * 0.2 * m), (12, 9, 56), GOLD)
    w.part = "clothes peg"; c = np.array([-730.0, 470.0, 500.0])
    for e in (-1, 1):
        w.plate(c + X * 13 * e, Z, W.unit(UP + X * 0.12 * e), (17, 26, 124), GOLD)
    w.ring(c + UP * 14 + Z * 18, Z, 20, 10, 8, 8, RUBY)


def legs(w):
    w.part = "knee with sand on it"; r = np.random.default_rng(12)
    for e in (-1, 1):
        K0 = np.array([150.0 * e, -560.0, 470.0]); w.rod([np.array([150.0 * e, -500.0, 200.0]), K0], 116, 104, 56, GOLD, normal=UP); orb(w, K0 + Z * 26, 74, 30, GOLD, 15)
        for q in range(12):
            d = W.unit(r.normal(size=3)); d[2] = abs(d[2]); w.plate(K0 + Z * 26 + W.unit(d) * 86, W.unit(d), W.unit(np.cross(d, UP)), (9, 9, 9), W.BLUE)
    w.part = "trunks round one ankle"; c = np.array([-230.0, -640.0, 640.0])
    for m in range(3):
        w.ring(c + UP * 26 * m, W.unit(UP + X * 0.3), 82 - 5 * m, 25, 22, 16, RUBY)
    w.part = "anchor"; f = Z; p = c + np.array([10.0, 22, 112]); w.plate(p, Z, UP, (9, 8, 62), W.BLUE); w.ring(p + UP * 40, Z, 9, 7, 7, 7, W.BLUE)
    for e in (-1, 1):
        w.plate(p + np.array([15.0 * e, -26, 0]), Z, W.unit(X * e + UP * 0.6), (8, 8, 34), W.BLUE)
    w.part = "crab next to a big toe"; c = np.array([230.0, -600.0, 740.0]); orb(w, c, np.array([44, 24, 32]), 18, RUBY, 11)
    for e in (-1, 1):
        w.rod([c + np.array([40.0 * e, 6, 8]), c + np.array([76.0 * e, 34, 12]), c + np.array([60.0 * e, 72, 12])], 13, 12, 24, RUBY, normal=Z); w.plate(c + np.array([50.0 * e, 92, 12]), Z, W.unit(UP - X * 0.6 * e), (13, 10, 30), RUBY); w.plate(c + np.array([72.0 * e, 90, 12]), Z, W.unit(UP + X * 0.4 * e), (10, 10, 26), RUBY); w.plate(c + np.array([13.0 * e, 36, 14]), Z, UP, (6, 6, 22), W.BLUE)
        for m in range(3):
            w.rod([c + np.array([36.0 * e, -8, 16 - 16 * m]), c + np.array([66.0 * e, 6, 16 - 19 * m]), c + np.array([84.0 * e, -34, 16 - 20 * m])], 7, 7, 22, RUBY, normal=Z)


def beach(w):
    r = np.random.default_rng(22); w.part = "wall the children sit on"
    for q in range(6):
        w.plate(np.array([-690.0 + 88 * q, 470.0 + 16 * q, 660.0 - 6 * q]), UP, X, (70, 40, 84), GOLD)
    w.part = "child with a sandwich"
    for q in range(5):
        c = np.array([-650.0 + 100 * q, 486.0 + 18 * q, 660.0 - 6 * q]); T = (JADE, RUBY, GOLD, JADE, RUBY)[q]; folk(w, c, Z, T, 0.95, (RUBY, GOLD, JADE, W.BLUE, GOLD)[q]); w.plate(c + np.array([18.0, 66, 34]), Z, X, (17, 13, 30), W.BLUE)
    w.part = "dog with a pair of trousers"; c = np.array([560.0, -330.0, 690.0]); w.rod([c - X * 70, c + X * 60], 54, 48, 34, GOLD, normal=UP); orb(w, c + np.array([-104.0, 34, 0]), np.array([36, 30, 28]), 18, GOLD, 11); w.plate(c + np.array([-146.0, 24, 0]), Z, X, (22, 24, 34), GOLD); w.plate(c + np.array([-88.0, 50, 26]), Z, W.unit(UP - X * 0.4), (20, 8, 44), RUBY); w.rod([c + np.array([64.0, 14, 0]), c + np.array([96.0, 60, 0])], 13, 13, 26, GOLD, normal=Z)
    for x, dx in ((-56.0, -50.0), (-34.0, 30.0), (40.0, -20.0), (58.0, 60.0)):
        w.rod([c + np.array([x, -24.0, 10]), c + np.array([x + dx, -84.0, 10])], 16, 16, 30, GOLD, normal=Z)
    for e in (0, 1):
        w.rod([c + np.array([-150.0, 10, 14 + 22 * e]), c + np.array([-110.0 - 30 * e, -90, 20 + 22 * e]), c + np.array([-40.0 - 40 * e, -130 - 20 * e, 20 + 22 * e])], 44, 14, 40, JADE, normal=Z)
    w.part = "lady who is going to wave"; c = np.array([660.0, 90.0, 590.0]); folk(w, c - UP * 90, W.unit(np.array([-0.4, 0, 1.0])), RUBY, 1.6, W.BLUE); w.rod([c + np.array([-40.0, 30, 10]), c + np.array([-80.0, 100, 16]), c + np.array([-66.0, 170, 20])], 18, 18, 32, GOLD, normal=Z); w.part = "gust in a curl"
    for j, (x, y, z, S) in enumerate(((430.0, 560.0, 640.0, 1.0), (610.0, 420.0, 600.0, 0.8), (250.0, 690.0, 620.0, 0.7))):
        P = [np.array([x + S * (240 - 300 * t) + S * 70 * math.cos(6.0 * t) * (t > 0.45), y + S * 70 * math.sin(6.0 * t) * (0.3 + t), z]) for t in np.linspace(0, 1, 12)]; w.rod(P, 15, 11, 34, W.BLUE, normal=Z)
    w.part = "newspaper"; w.plate(np.array([330.0, 500.0, 700.0]), W.unit(np.array([0.3, 0.3, 1.0])), W.unit(np.array([1.0, 0.5, 0])), (90, 7, 120), W.BLUE)
    for q in range(4):
        w.plate(np.array([330.0, 500.0, 700.0]) + W.unit(np.array([0.3, 0.3, 1.0])) * 9 + W.unit(np.array([-0.5, 1.0, -0.1])) * (27 - 18 * q), W.unit(np.array([0.3, 0.3, 1.0])), W.unit(np.array([1.0, 0.5, 0])), (6, 6, 92), JADE)
    w.part = "sandcastle with a flag"; c = np.array([-470.0, -470.0, 690.0])
    for m in range(3):
        w.ring(c + UP * (36 * m - 40), UP, 74 - 9 * m, 34, 26, 16, GOLD)
    for q in range(6):
        a = 2 * math.pi * q / 6; w.plate(c + np.array([math.cos(a) * 54, 70, math.sin(a) * 54]), UP, X, (22, 24, 22), GOLD)
    w.plate(c + UP * 116, Z, UP, (6, 6, 70), W.BLUE); w.plate(c + np.array([20.0, 136, 0]), Z, X, (26, 6, 36), RUBY); w.part = "bucket"; c = np.array([400.0, -540.0, 720.0])
    for m in range(3):
        w.ring(c + UP * (24 * m - 24), UP, 34 + 6 * m, 22, 10, 12, JADE if m != 1 else W.BLUE)
    w.part = "gull"
    for x, y, z in ((-90.0, 760.0, 600.0), (-330.0, 780.0, 480.0), (90.0, 700.0, 660.0)):
        c = np.array([x, y, z]); orb(w, c, np.array([18, 14, 30]), 9, W.BLUE, 9)
        for e in (-1, 1):
            w.plate(c + np.array([40.0 * e, 15, 0]), W.unit(UP + Z), W.unit(X * e + UP * 0.4), (26, 7, 56), W.BLUE); w.plate(c + np.array([88.0 * e, 14, 0]), W.unit(UP + Z), W.unit(X * e - UP * 0.4), (19, 7, 50), JADE)
    w.part = "ice cream upside down"; c = np.array([60.0, -590.0, 760.0]); orb(w, c, np.array([36, 20, 32]), 16, W.BLUE, 11)
    for m in range(4):
        w.ring(c + UP * (26 + 22 * m), UP, 27 - 7 * m, 20, 8, 9, GOLD)
    w.part = "flip flop"; c = np.array([-70.0, -640.0, 760.0]); w.rod([c - X * 60, c + X * 60], 48, 12, 30, JADE, normal=W.unit(UP + Z))
    for e in (-1, 1):
        w.rod([c + np.array([36.0, 12, 8]), c + np.array([10.0, 32, 8 + 20 * e])], 8, 8, 20, RUBY, normal=UP)


def build(w):
    straw(w)
    legs(w)
    beach(w)
    towel(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "band of the hat", "crown of the hat", "brim of the hat", "frayed edge", "face in the towel", "worried eye", "worried eyebrow", "stripe of the towel", "fringe of the towel", "clothes peg", "knee with sand on it", "trunks round one ankle", "anchor", "crab next to a big toe", "wall the children sit on", "child with a sandwich", "dog with a pair of trousers", "lady who is going to wave", "gust in a curl", "newspaper", "sandcastle with a flag", "bucket", "gull", "ice cream upside down", "flip flop")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Icecreamvan", "membrane": "Kites", "cytoplasm": ("Scallop", "streams"), "sky": "Highwatermark"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "SeaHolly", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.49},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Pagurus", "element": "Mass", "count": 4},
    {"species": "Dachshund", "element": "Time", "count": 2},
    {"species": "Goose", "element": "Charge", "count": 4},
    {"species": "Swallow", "element": "Space", "count": 4},
]
HIVES = []
