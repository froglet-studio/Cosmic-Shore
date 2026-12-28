"""The lower third, up the old oak in Hangman's Wood, at a quarter past two at night."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "owlschool"
SEED = 5551
NAME = "Who Did That"
DESCRIPTION = "The core is Professor Tawny, who has been hit on the hat by an ink pellet. The Professor turned round, and it was very quiet, and the Professor said, who did that. And the whole class said who. That was at nine o'clock. It is now a quarter past two. Nobody is being rude. It is the only thing that any of them can say, and it is the only thing that the Professor can say, and it is what is written on the blackboard as well. They have done very well so far. They have got all the way through the lesson with it. But owls can do one other thing, which is to turn their heads right round to the back, and just now, one after another, without getting up, they all did. They are looking at the desk by the door. There is a new pupil sitting there, who has got ink on both hands, and who is not an owl. It is you."
ORIGIN = {
    "maker": "Professor Tawny",
    "today": "who would still like to know",
    "needs": "an owl as big as the room with two round eyes, a beak, ear tufts, rows of feathers and a flat square hat with a tassel, a blackboard with the word WHO on it, seventeen small owls at desks with lids and ink wells who have turned their heads round to look at you, the inside of a hollow tree with bark, holes and shelf mushrooms, two lamps and a floor of year rings",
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
GROUND = -640.0


def professor(w):
    f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))])
    for e in (-1, 1):
        h = f(168.0 * e, 96.0, 500); n = W.unit(h * 0.75 + Z * 120); u = W.unit(UP - n * (UP @ n)); w.part = "eye of the professor"; w.plate(h + n * 34, n, u, (58, 16, 58), W.BLUE); w.plate(h + n * 30, n, W.unit(u + np.cross(n, u)), (96, 14, 96), RUBY); w.ring(h + n * 22, n, 98, 46, 18, 20, GOLD); w.part = "ring of face feathers"; w.ring(h + n * 10, n, 146, 40, 16, 26, W.BLUE); w.ring(h, n, 186, 30, 16, 32, JADE)
        w.part = "ear tuft"; b = f(210.0 * e, 330.0, 496); w.rod([b, b + np.array([44.0 * e, 80, 0]), b + np.array([70.0 * e, 170, -10])], 84, 26, 60, RUBY, normal=Z, taper=lambda t: 1.0 - 0.75 * t)
    w.part = "beak"; b = f(0.0, 30.0, 496); w.rod([b + UP * 40 + Z * 8, b + Z * 40, b - UP * 64 + Z * 44, b - UP * 120 + Z * 18], 62, 40, 44, GOLD, normal=Z, taper=lambda t: 1.0 - 0.7 * t); w.part = "square hat"; w.ring(UP * 492, UP, 230, 60, 20, 26, RUBY)
    for i in range(-3, 4):
        for j in range(-3, 4):
            w.plate(UP * 548 + X * 92 * i + Z * 92 * j, UP, X, (88, 24, 88), RUBY if (i, j) != (0, 0) else GOLD)
    w.part = "tassel"; w.rod([np.array([-40.0, 572, 60]), np.array([-190.0, 572, 250]), np.array([-300.0, 560, 336]), np.array([-306.0, 460, 350]), np.array([-306.0, 370, 350])], 18, 16, 56, GOLD, normal=Z); w.plate(np.array([-306.0, 326, 350]), Z, UP, (44, 30, 60), GOLD); w.part = "ink pellet"; orb(w, np.array([150.0, 590.0, 230.0]), 28, 12, W.BLUE, 10); w.part = "feather of the professor"
    for m in range(12):
        b = -1.32 + 0.215 * m; R = 482 * math.cos(b); n = max(6, int(2 * math.pi * R / 96))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); s = np.array([-math.sin(a), 0, math.cos(a)]); w.plate(d * 476, W.unit(d + UP * 0.10), s, (90, 11, 2 * math.pi * R / n - 12), JADE if m % 3 else GOLD if m < 6 else RUBY)


def pupil(w, x, y, z, k, t):
    h = np.array([x, y + 116 * k, z]); f = W.unit(np.array([0.0, 160.0, 1060.0]) - h); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of a pupil"
    for e in (-1, 1):
        w.plate(h + f * 60 * k + s * 26 * e * k + u * 8, f, u, (15 * k, 10, 15 * k), RUBY); w.ring(h + f * 50 * k + s * 26 * e * k + u * 8, f, 22 * k, 17 * k, 11, 10, W.BLUE); w.part = "ear of a pupil"; w.plate(h + s * 36 * e * k + UP * 58 * k, f, UP + s * 0.4 * e, (20 * k, 15, 46 * k), t); w.part = "eye of a pupil"
    w.part = "beak of a pupil"; w.plate(h + f * 58 * k - u * 16 * k, f, u, (12 * k, 14, 24 * k), GOLD if t != GOLD else RUBY); w.part = "head of a pupil"; orb(w, h, 50 * k, 18, t, 11); w.part = "pupil"
    for m in range(4):
        w.ring(h - UP * (62 + 34 * m) * k, UP, (46, 56, 58, 48)[m] * k, 31 * k, 14, 12, t if m % 2 else W.BLUE)
    w.part = "desk"; b = np.array([x, y - 20 * k, z - 104 * k]); w.plate(b, W.unit(UP + Z * 0.25), X, (100 * k, 18, 172 * k), GOLD if t != GOLD else JADE)
    for e in (-1, 1):
        w.plate(b - UP * 62 * k + X * 72 * e * k, X, UP, (76 * k, 14, 104 * k), GOLD if t != GOLD else JADE)
    w.part = "ink well"; w.ring(b + UP * 26 + X * 60 * k, UP, 13, 22, 9, 7, RUBY)


def tree(w):
    w.part = "word on the blackboard"; c = np.array([735.0, 150.0, 130.0]); n = W.unit(np.array([-0.62, 0, 0.78])); a = W.unit(np.cross(UP, n)); write_(w, "WHO", c + n * 24, n, UP, 17, 12, GOLD); w.part = "blackboard"
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            w.plate(c + a * 120 * i + UP * 88 * j, n, a, (84, 14, 116), JADE)
    for e in (-1, 1):
        w.plate(c + UP * 144 * e, n, a, (26, 28, 390), RUBY); w.plate(c + a * 192 * e, n, UP, (26, 28, 262), RUBY)
    for e in (-1, 1):
        w.part = "lamp"; p = np.array([470.0 * e, 420.0, 520.0]); orb(w, p, 44, 16, GOLD, 12); w.ring(p + UP * 48, UP, 50, 14, 20, 12, RUBY); w.rod([p + UP * 60, p + UP * 170, p + UP * 270], 12, 12, 80, W.BLUE, normal=Z)
    r = np.random.default_rng(3)
    for q in range(30):
        a = 2 * math.pi * (q + 0.5) / 30
        for m in range(11):
            y = GROUND + 50 + 118 * m; R = min(1000 + 24 * math.sin(3 * a + 0.4 * m), math.sqrt(max(1, 1062 ** 2 - y * y))); p = np.array([math.cos(a) * R, y, math.sin(a) * R])
            if p[2] > 640 or R < 620:
                continue
            hole = any(abs((a - g + math.pi) % (2 * math.pi) - math.pi) < 0.24 and abs(y - v) < 130 for g, v in ((0.05, 260.0), (3.6, 330.0), (4.4, -60.0), (5.5, 420.0)))
            if hole:
                continue
            w.part = "bark"; o = 14 * r.random(); w.plate(p * np.array([1 - o / 900, 1, 1 - o / 900]), np.array([math.cos(a), 0, math.sin(a)]), UP, (R * 0.205, 34, 112), RUBY if (q + m // 3) % 3 == 0 else GOLD if (q * 2 + m) % 5 == 0 else JADE)
    for g, v in ((0.35, -120.0), (2.7, 30.0), (2.95, 430.0), (0.3, 470.0), (3.3, -200.0)):
        w.part = "shelf mushroom"; p = np.array([math.cos(g) * 900, v, math.sin(g) * 900])
        for k in range(3):
            q = p * (1 + 0.03 * k) + UP * 50 * k * (1 if v < 200 else -1); w.ring(q, UP, 70 - 14 * k, 18, 50, 11, GOLD if k % 2 else W.BLUE)
    w.part = "year ring"
    for m in range(13):
        R = 60 + 66 * m
        if R < 850:
            n = max(6, int(2 * math.pi * R / 118))
            for q in range(n):
                a = 2 * math.pi * (q + 0.37 * m) / n; p = np.array([math.cos(a) * R, GROUND - 10, math.sin(a) * R])
                if np.linalg.norm(p) < 1062:
                    w.plate(p, UP, np.array([-math.sin(a), 0, math.cos(a)]), (56, 18, 2 * math.pi * R / n - 6), (RUBY, W.BLUE, JADE, W.BLUE)[m % 4])


def build(w):
    professor(w)
    T = (RUBY, GOLD, JADE, W.BLUE)
    for i, (z, y, xs, k) in enumerate(((720.0, -420.0, (-440.0, -170.0, 170.0, 440.0), 1.0), (460.0, -470.0, (-620.0, -340.0, 0.0, 340.0, 620.0), 1.0), (200.0, -440.0, (-700.0, -440.0, 440.0, 700.0), 0.95))):
        for q, x in enumerate(xs):
            pupil(w, x, y, z, k, T[(q + 2 * i) % 4])
    for q, (x, z) in enumerate(((-760.0, -60.0), (760.0, -60.0), (-560.0, -140.0), (560.0, -140.0))):
        pupil(w, x, -430.0, z, 0.9, T[(q + 1) % 4])
    tree(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the professor", "ring of face feathers", "ear tuft", "beak", "square hat", "tassel", "ink pellet", "feather of the professor", "eye of a pupil", "ear of a pupil", "beak of a pupil", "head of a pupil", "pupil", "desk", "ink well", "word on the blackboard", "blackboard", "lamp", "bark", "shelf mushroom", "year ring")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Oldmanofthewood", "cytoplasm": ("Nightwatch", "layers"), "sky": "Twittwoisfour"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
