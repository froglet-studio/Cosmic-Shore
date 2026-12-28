"""The second floor of the Grand, at Little Wickering, at a quarter past one at night."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "shoesout"
SEED = 5557
NAME = "They Have All Put Their Shoes Out"
DESCRIPTION = "You put them outside your door when you go to bed, and in the morning they are clean. The core is the light on the landing. It has never been known how it is done. It is done by Mr Lobb, who is sixty, with two brushes and a tin, between one and six. You can tell everything from a shoe. Number two has walked back from the station. Number four and number five have been dancing, and not with who they came with. Number seven is a policeman. Then he comes to number eight. They are out very neatly, side by side, with the laces tucked in. They are as long as a bath. There is mud on them from no field that he knows, and the toes have been cut off the ends, to let the claws through, and there is a note. It says, if it is not too much trouble, brown. He has gone down for a bigger tin."
ORIGIN = {
    "maker": "number eight",
    "today": "who has asked for brown, if it is not too much trouble",
    "needs": "a round lamp of cut glass with a brass cap, a long hotel corridor with doors on both sides that run away from you, a pair of shoes in front of each door, boots and slippers and dancing shoes, one pair as long as a bath with claws at the ends and a note, muddy footprints with three toes up the carpet, wall lights with shades, a trolley with brushes and tins, a carpet with diamonds and beams across the ceiling",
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
GROUND = -580.0


def lamp(w):
    w.part = "cut glass of the lamp"
    for m in range(13):
        v = -1.29 + 0.215 * m; R = 484 * math.cos(v); n = max(6, int(2 * math.pi * R / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)]); w.plate(d * 482, d, UP * math.cos(v) - np.array([math.cos(a), 0, math.sin(a)]) * math.sin(v) + np.array([-math.sin(a), 0, math.cos(a)]) * 0.9, (68, 16, 68), W.BLUE if (q + m) % 3 else JADE)
    w.part = "brass of the lamp"; w.ring(UP * 496, UP, 150, 40, 34, 22, GOLD); w.ring(UP * 540, UP, 90, 46, 30, 16, GOLD); w.rod([UP * y for y in (570, 660, 750, 840, 930)], 26, 26, 84, GOLD, normal=Z); w.ring(-UP * 498, UP, 90, 30, 30, 16, GOLD); w.plate(-UP * 532, UP, X, (60, 36, 60), GOLD)


def shoe(w, c, d, L, t, kind):
    s = W.unit(np.cross(UP, d)); k = L / 84.0; w.part = "shoe"; o = GOLD if t != GOLD else W.BLUE; w.plate(c + d * 4 * k + UP * 6 * k, UP, d, (34 * k, 9 * k, L), o); w.plate(c + d * 20 * k + UP * 22 * k, W.unit(UP + d * 0.25), d, (31 * k, 21 * k, 44 * k), t); w.plate(c - d * 22 * k + UP * 25 * k, UP, d, (30 * k, 27 * k, 36 * k), t)
    if kind == 1:
        w.plate(c - d * 22 * k + UP * 64 * k, d, UP, (30 * k, 34 * k, 46 * k), t); w.plate(c - d * 22 * k + UP * 92 * k, UP, d, (36 * k, 9 * k, 40 * k), o)
    elif kind == 2:
        w.plate(c + d * 26 * k + UP * 38 * k, UP, s, (14 * k, 10 * k, 30 * k), o)
    else:
        for v in (0, 1):
            w.plate(c + d * (6 + 14 * v) * k + UP * 37 * k, UP, s, (6 * k, 7 * k, 26 * k), o)


def great_boots(w):
    d = W.unit(np.array([0.62, 0.0, 0.62])); s = W.unit(np.cross(UP, d))
    for j in (-1, 1):
        c = np.array([-430.0, GROUND + 14, 600.0]) + s * 74 * j; w.part = "claw"
        for v in (-1, 0, 1):
            w.rod([c + d * 96 + s * 36 * v + UP * 34, c + d * 134 + s * 40 * v + UP * 36, c + d * 168 + s * 42 * v + UP * 10], 24, 22, 38, W.BLUE, normal=UP, taper=lambda t: 1 - 0.6 * t)
        w.part = "great boot"; w.plate(c + d * -10 + UP * 6, UP, d, (124, 22, 230), RUBY); w.plate(c + d * 44 + UP * 46, W.unit(UP + d * 0.2), d, (116, 52, 112), GOLD); w.plate(c - d * 66 + UP * 56, UP, d, (112, 72, 100), GOLD)
        for m in range(3):
            w.ring(c - d * 66 + UP * (118 + 46 * m), UP, 50 + 3 * m, 42, 17, 12, GOLD if m < 2 else RUBY)
        w.part = "lace of the great boot"
        for v in range(4):
            w.plate(c + d * (72 - 24 * v) + UP * (80 + 1 * v), UP, s, (9, 12, 74), W.BLUE)
    w.part = "note"; c = np.array([-430.0, GROUND + 14, 600.0]) + d * 40; w.plate(np.array([-405.0, GROUND + 262, 655.0]), W.unit(d + UP * 0.2), s, (56, 8, 76), W.BLUE)
    for m in range(3):
        w.plate(np.array([-405.0, GROUND + 262, 655.0]) + d * 10 + UP * (14 - 14 * m), W.unit(d + UP * 0.2), s, (5, 7, 54 - 12 * m), RUBY)


def corridor(w):
    kinds = ((1, RUBY), (2, JADE), (0, GOLD), (2, RUBY), (1, W.BLUE)); w.part = "muddy footprint"
    for q in range(7):
        p = np.array([(48.0 if q % 2 else -48.0) - 24 * max(0, q - 0) * (1 if q > 3 else 0.2), GROUND + 9, 860.0 - 0 * q]) if False else np.array([(62.0 if q % 2 else -62.0), GROUND + 9, -640.0 + 215 * q])
        if np.linalg.norm(p) < 590 or np.linalg.norm(p) > 1040:
            continue
        w.plate(p, UP, Z, (66, 8, 86), GOLD)
        for v in (-1, 0, 1):
            w.plate(p + np.array([30.0 * v, 0, 78 - 8 * abs(v)]), UP, Z + X * 0.3 * v, (20, 8, 44), GOLD)
    for e in (-1, 1):
        n = np.array([-1.0 * e, 0, 0])
        for q in range(5):
            z = 560.0 - 262 * q; x = 700.0
            if np.hypot(x, z) > 960:
                continue
            w.part = "handle of a door"; orb(w, np.array([(x - 26) * e, GROUND + 160, z - 46]), 13, 7, GOLD, 9); w.part = "door"; t = RUBY if (q + (e > 0)) % 2 else JADE
            for i in (-1, 1):
                for m, (y, h) in enumerate(((84, 130), (232, 150))):
                    w.plate(np.array([x * e, GROUND + y, z + 34 * i]), n, UP, (58, 20, h), t); w.plate(np.array([(x - 15) * e, GROUND + y, z + 34 * i]), n, UP, (34, 9, h - 34), W.BLUE)
            w.part = "door frame"
            for i in (-1, 1):
                w.plate(np.array([(x - 6) * e, GROUND + 160, z + 80 * i]), n, UP, (22, 34, 316), GOLD)
            w.plate(np.array([(x - 6) * e, GROUND + 332, z]), n, Z, (26, 38, 184), GOLD); w.part = "number of a door"; w.plate(np.array([(x - 16) * e, GROUND + 278 + 0, z]), n, Z, (26, 9, 40), GOLD)
            if not (e < 0 and q == 0):
                k, tt = kinds[(q * 2 + (e > 0)) % 5]; d = W.unit(np.array([-0.8 * e, 0, 0.6])); s = W.unit(np.cross(UP, d))
                for j in (-1, 1):
                    shoe(w, np.array([(x - 116) * e, GROUND + 14, z]) + s * 25 * j, d, 104.0, tt, k)
        for q in range(6):
            z = 691.0 - 262 * q; x = 700.0
            if np.hypot(x, z) > 990:
                continue
            w.part = "panel of the wall"
            for m in range(4):
                p = np.array([x * e, GROUND + 60 + 122 * m, z])
                if np.linalg.norm(p) < 1040:
                    w.plate(p, n, UP, (92, 18, 116), JADE if m == 0 else W.BLUE if m % 2 else RUBY)
            w.part = "wall light"; c = np.array([(x - 52) * e, GROUND + 290, z])
            if np.linalg.norm(c) < 1000:
                w.ring(c, UP, 30, 26, 14, 9, GOLD); w.ring(c + UP * 28, UP, 22, 24, 13, 8, GOLD); w.rod([c - UP * 20, c - UP * 54 - n * 14, c - UP * 60 - n * 36], 11, 11, 28, W.BLUE, normal=Z)
        w.part = "cornice"
        for q in range(12):
            p = np.array([690.0 * e, GROUND + 500 + 0, 640.0 - 118 * q])
            if np.linalg.norm(p) < 1040:
                w.plate(p, UP, Z, (74, 40, 112), GOLD)
    w.part = "beam of the ceiling"
    for q in range(6):
        z = 560.0 - 230 * q
        for i in range(-6, 7):
            p = np.array([108.0 * i, 470.0 + 0.00030 * (640 ** 2 - (108 * i) ** 2), z])
            if 545 < np.linalg.norm(p) < 1050:
                w.plate(p, W.unit(UP + X * 0.0006 * 108 * i), X, (46, 40, 106), JADE)
    w.part = "brush on the trolley"; c = np.array([290.0, -390.0, 700.0])
    for i in range(3):
        o = c + np.array([-62 + 56 * i, 24, 14 * (i % 2)]); w.plate(o, UP, Z, (34, 22, 84), GOLD); w.plate(o + UP * 20, UP, Z, (30, 13, 76), RUBY if i != 1 else W.BLUE)
    w.part = "tin on the trolley"
    for i in range(3):
        w.ring(c + np.array([-60 + 60 * i, -56, 10]), UP, 24, 28, 14, 9, JADE if i % 2 else RUBY); w.plate(c + np.array([-60 + 60 * i, -38, 10]), UP, X, (30, 8, 30), W.BLUE)
    w.part = "trolley"; w.plate(c, UP, X, (112, 14, 200), W.BLUE); w.plate(c - UP * 84, UP, X, (112, 14, 200), W.BLUE)
    for i in (-1, 1):
        for j in (-1, 1):
            w.plate(c + np.array([90 * i, -44, 46 * j]), Z, UP, (12, 12, 66), GOLD); w.plate(c + np.array([90 * i, -120, 46 * j]), Z, UP, (12, 12, 52), GOLD); w.ring(c + np.array([90 * i, -160, 46 * j]), X, 13, 10, 9, 8, RUBY)
    w.part = "diamond of the carpet"
    for i in range(-3, 4):
        for j in range(19):
            p = np.array([i * 104.0 + 52 * (j % 2), GROUND - 10, 800.0 - 90 * j])
            if 560 < np.linalg.norm(p) < 1050 and abs(p[0]) < 330:
                w.plate(p, UP, X + Z, (70, 13, 70), RUBY if j % 4 < 2 else W.BLUE)
    w.part = "floor board"
    for e in (-1, 1):
        for i in range(4):
            for j in range(12):
                p = np.array([(385.0 + 88 * i) * e, GROUND - 14, 740.0 - 122 * j])
                if 560 < np.linalg.norm(p) < 1050:
                    w.plate(p, UP, Z, (80, 13, 116), JADE)


def build(w):
    lamp(w)
    great_boots(w)
    corridor(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cut glass of the lamp", "brass of the lamp", "claw", "great boot", "lace of the great boot", "note", "muddy footprint", "handle of a door", "door", "door frame", "number of a door", "shoe", "panel of the wall", "wall light", "cornice", "beam of the ceiling", "brush on the trolley", "tin on the trolley", "trolley", "diamond of the carpet", "floor board")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Lasttoleave", "cytoplasm": ("Shaving", "layers"), "sky": "Lanterns"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
