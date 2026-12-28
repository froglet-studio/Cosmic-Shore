"""Sixty feet over the stage of the Theatre Royal, in the dark, during the quiet part."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "greenrope"
SEED = 5547
NAME = "Do Not Touch the Green Rope"
DESCRIPTION = "There are ninety one ropes up here, and Mr Bolt knows every one of them. The core is the moon. It is made of floor boards, and it has been painted on the front, and it is for the third act. There are four sorts of cloud. There is a sea that goes round when you turn a handle. There is a wood, and there is the inside of a palace, and they all hang here in rows and wait to be wanted. The rope with the white tag is for the snow. The one next to it is for the thunder. The green one does not go to anything that is on the plan. It was here when the theatre was built. It goes up into the roof, and it is a little bit warm, and now and then it is pulled from the other end. A long way down there are two very small people in a circle of light, and one of them has just said, but how will I know that it is you? Mr Bolt is eating a pear. He has seen the green rope move."
ORIGIN = {
    "maker": "Mr Bolt",
    "today": "who is eating a pear",
    "needs": "a round moon made of boards with a painted crescent, ropes and rods above it, flat clouds with curly edges that hang in rows on both sides, one behind another, two rows of painted waves, a gold sun with points, flat trees, a rail on each side with many ropes that are tied to pegs, sand bags, one green rope that is thicker than the rest, a man with a cap on a narrow bridge, and far below a small stage with two actors in a circle of light and a row of foot lights",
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
    w.part = "painted crescent"
    for m in range(16):
        y = -465.0 + 62 * m; R = math.sqrt(max(0, 498 ** 2 - y * y))
        if R < 40:
            continue
        x0 = -R * 0.98; x1 = -R * 0.32; n = max(1, int(round((x1 - x0) / 78)))
        for q in range(n):
            x = x0 + (x1 - x0) * (q + 0.5) / n; p = np.array([x, y, math.sqrt(max(400.0, 498 ** 2 - x * x - y * y))]); w.plate(p + W.unit(p) * 8, W.unit(p), UP, ((x1 - x0) / n * min(1.5, 498 / max(200.0, p[2])) - 5, 13, 55), GOLD)
    w.part = "board of the moon"
    for m in range(16):
        y = -465.0 + 62 * m; R = math.sqrt(max(0, 484 ** 2 - y * y)); n = max(4, int(2 * math.pi * R / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; p = np.array([math.cos(a) * R, y, math.sin(a) * R]); w.plate(p, W.unit(p), np.array([-math.sin(a), 0, math.cos(a)]), (56 / max(0.45, R / 484), 11, 2 * math.pi * R / n - 6), W.BLUE if m % 3 else JADE)
    w.part = "rod over the moon"; w.rod([np.array([x, 640.0, 40.0]) for x in (-520.0, -260.0, 0.0, 260.0, 520.0)], 26, 26, 90, W.BLUE, normal=UP); w.part = "rope of the moon"
    for x in (-300.0, 0.0, 300.0):
        w.rod([np.array([x, 660.0, 40.0]), np.array([x, 780.0, 40.0]), np.array([x, 900.0, 40.0])], 13, 13, 56, GOLD, normal=Z)
        w.rod([np.array([x, 624.0, 40.0]), np.array([x, 505.0 - 0.0006 * x * x * 2, 40.0])], 13, 13, 50, GOLD, normal=Z)


def cloud(w, c, k, t, e):
    """A flat cloud of round pieces with its back frame."""
    w.part = "flat cloud"
    for j, (a, b) in enumerate(((-196, 196), (-226, 214), (-166, 178), (-120, 58), (-84, 14))):
        n = max(2, int(round((b - a) / 88.0)))
        for q in range(n):
            w.plate(c + np.array([(a + (b - a) * (q + 0.5) / n) * k, (-52 + 46 * j) * k, 0]), Z, UP, (((b - a) / n - 4) * k, 13, 43 * k), t if j == 0 else W.BLUE)
    w.rod([c + np.array([x * k, -96 * k, -4]) for x in (-170.0, -56.0, 56.0, 170.0)], 24 * k, 16, 74 * k, W.BLUE, normal=Z); w.part = "rope of a cloud"
    for x in (-110.0, 110.0):
        P = [c + np.array([x * k, y, -6.0]) for y in (164.0 * k, 164 * k + 80, 164 * k + 170)]
        if np.linalg.norm(P[-1]) < 1060:
            w.rod(P, 9, 9, 48, GOLD, normal=Z)


def store(w):
    for q, (x, y, z, k, t) in enumerate(((620.0, 330.0, 560.0, 1.15, JADE), (-640.0, 250.0, 560.0, 1.15, RUBY), (690.0, 90.0, 330.0, 1.15, RUBY), (-700.0, 440.0, 300.0, 1.1, JADE), (740.0, 440.0, 80.0, 1.2, JADE), (-760.0, 120.0, 60.0, 1.2, RUBY), (800.0, 160.0, -200.0, 1.2, RUBY), (-800.0, 400.0, -200.0, 1.2, JADE))):
        cloud(w, np.array([x, y, z]), k, t, 1 if x > 0 else -1)
    w.part = "gold sun"; c = np.array([330.0, 610.0, 430.0]); w.ring(c, Z, 58, 46, 15, 13, GOLD); w.plate(c, Z, UP, (62, 13, 62), GOLD)
    for q in range(12):
        a = 2 * math.pi * q / 12; o = np.array([math.cos(a), math.sin(a), 0]); w.rod([c + o * 92, c + o * (150 if q % 2 else 128)], 24, 12, 40, GOLD if q % 2 else RUBY, normal=Z, taper=lambda t: 1.1 - 0.8 * t)
    w.part = "flat tree"
    for x, y, z in ((-360.0, 560.0, 440.0), (-250.0, 640.0, 330.0)):
        c = np.array([x, y, z])
        for m in range(4):
            w.plate(c + UP * (-70 + 52 * m), Z, X, (48, 13, 170 - 38 * m), JADE)
        w.rod([c - UP * 96, c - UP * 158], 26, 13, 58, RUBY, normal=Z)
    w.part = "painted wave"
    for j, (y, z) in enumerate(((-520.0, 330.0), (-590.0, 470.0))):
        for q in range(13):
            x = -640.0 + 106 * q + 50 * j; p = np.array([x, y, z])
            if np.linalg.norm(p) < 1040:
                w.ring(p + UP * 18, Z, 34, 26, 14, 9, W.BLUE); w.plate(p - UP * 36, Z, X, (56, 13, 101), JADE if j == 0 else RUBY)


def bridge(w):
    r = np.random.default_rng(8); w.part = "green rope"; x = -520.0; w.rod([np.array([x + 10 * math.sin(y * 0.012), y, 720.0]) for y in np.arange(-560.0, 580.0, 90.0)], 36, 36, 64, JADE, normal=Z)
    for y in (-300.0, 40.0, 300.0):
        w.ring(np.array([x + 10 * math.sin(y * 0.012), y, 720.0]), UP, 28, 22, 14, 8, GOLD)
    w.part = "rail with pegs"
    for e in (-1, 1):
        w.rod([np.array([860.0 * e, -190.0, 540.0 - 130 * q]) for q in range(8)], 46, 40, 122, RUBY, normal=UP); w.part = "rope on a peg"
        for q in range(15):
            z = 520.0 - 62 * q
            for y0, y1 in ((-150.0, 330.0), (330.0, 640.0)):
                P = [np.array([860.0 * e, y0 + (y1 - y0) * t, z]) for t in (0, 0.33, 0.66, 1.0)]; P = [p for p in P if np.linalg.norm(p) < 1055]
                if len(P) > 1:
                    w.rod(P, 11, 11, 86, GOLD if q % 5 else W.BLUE, normal=X)
            c = np.array([846.0 * e, -226.0, z])
            if np.linalg.norm(c) < 1040:
                w.ring(c, X, 24, 13, 13, 8, GOLD if q % 5 else W.BLUE)
        w.part = "sand bag"
        for q in range(4):
            c = np.array([800.0 * e, -330.0 - 40 * (q % 2), 470.0 - 210 * q])
            for m in range(4):
                w.ring(c - UP * 34 * m, UP, (20, 42, 52, 44)[m], 32, 16, 10, (RUBY, W.BLUE)[q % 2])
        w.part = "rail with pegs"
    w.part = "Mr Bolt"; h = np.array([560.0, -210.0, 640.0]); f = W.unit(np.array([-0.45, 0.05, 0.8])); s = W.unit(np.cross(UP, f))
    for e in (-1, 1):
        w.ring(h + f * 56 + s * 22 * e + UP * 8, f, 14, 11, 12, 9, W.BLUE); w.plate(h + f * 64 + s * 22 * e + UP * 8 - s * 5, f, UP, (12, 9, 12), RUBY)
    w.rod([h + f * 58 + s * x - UP * 26 for x in (-22.0, 22.0)], 14, 12, 40, RUBY, normal=f); orb(w, h, 56, 24, GOLD, 11); w.ring(h + UP * 40, UP, 56, 30, 18, 13, JADE); w.plate(h + UP * 34 + f * 70, W.unit(UP + f * 0.2), s, (40, 9, 70), JADE)
    for m in range(4):
        w.ring(h - UP * (76 + 38 * m), UP, 52 + 5 * m, 35, 16, 12, RUBY if m != 1 else W.BLUE)
    w.rod([h - UP * 78 + s * -58, h - UP * 96 + s * -78 + f * 60, h - UP * 40 + s * -56 + f * 96], 26, 24, 44, RUBY, normal=UP); w.part = "pear"; orb(w, h - UP * 14 + s * -56 + f * 104, np.array([20, 26, 20]), 9, JADE, 8); w.part = "narrow bridge"
    for q in range(9):
        p = np.array([560.0, -430.0, 760.0 - 78 * q]); w.plate(p, UP, X, (70, 16, 210), W.BLUE if q % 2 else GOLD)


def below(w):
    w.part = "actor"
    for x, t, d in ((-40.0, RUBY, 1), (70.0, JADE, -1)):
        h = np.array([x, -640.0, 560.0]); orb(w, h, 17, 8, GOLD, 7); w.rod([h - UP * 24, h - UP * 58, h - UP * 92], 34, 26, 30, t, normal=Z, taper=lambda u: 0.8 + 0.6 * u); w.rod([h - UP * 34, h + np.array([34.0 * d, -24, 0])], 10, 9, 26, t, normal=Z)
    w.part = "circle of light"; w.ring(np.array([15.0, -760.0, 540.0]), UP, 130, 22, 52, 18, W.BLUE); w.part = "foot light"
    for q in range(9):
        x = -300.0 + 75 * q; w.ring(np.array([x, -740.0, 700.0 - 0.0006 * x * x]), W.unit(np.array([0, 0.6, -1.0])), 22, 18, 16, 8, GOLD)
    w.part = "small stage"
    for i in range(-5, 6):
        for j in range(8):
            p = np.array([i * 92.0, -790.0, 680.0 - 92 * j])
            if np.linalg.norm(p) < 1075:
                w.plate(p, UP, Z, (86, 14, 88), RUBY if i % 2 else JADE)


def build(w):
    moon(w)
    bridge(w)
    store(w)
    below(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "painted crescent", "board of the moon", "rod over the moon", "rope of the moon", "flat cloud", "rope of a cloud", "gold sun", "flat tree", "painted wave", "green rope", "rail with pegs", "rope on a peg", "sand bag", "Mr Bolt", "pear", "narrow bridge", "actor", "circle of light", "foot light", "small stage")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Puppetshow", "membrane": "Hehasgotthebottom", "cytoplasm": ("Pirouette", "layers"), "sky": "Rightoverleft"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
