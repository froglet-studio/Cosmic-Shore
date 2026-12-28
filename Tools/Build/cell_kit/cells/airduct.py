"""The inside of an air duct, over a museum, at half past two in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "airduct"
SEED = 5438
NAME = "They Never Have This Trouble in the Films"
DESCRIPTION = "In the films they just go along it. It is clean and you can stand up. The core is his face, and it has come as far as it is going to. He did have a pie. He had two, to be honest, because it was going to be a long night. He is stuck at the pockets. He can not go on to the diamond and he can not go back to the van, and there is a draught. He has got a lamp on his head that shows him the next forty feet. He can see the room, through the slats. There is the diamond on its cushion. There is the guard, with his feet up, eating his sandwiches, and he has just looked at the ceiling. He has said is that you, Brian. That is the mouse's name. The mouse lives here. He has got a whole system. He has stopped at the corner with a crumb, and looked, and gone off to get the others."
ORIGIN = {
    "maker": "Brian",
    "today": "who has gone to get the others",
    "needs": "a square metal pipe with ribs and screws that goes away in both directions, a big face wedged in it with cheeks pushed up and a lamp on a strap, two hands flat on the floor, a mask round his neck, a fan with five blades that goes round behind, slats in the sides with light in stripes, a diamond on a cushion under a glass, a guard with a sandwich, a mouse with a crumb and a small lamp of his own, a rope with a hook, a plan with a cross on it, a screwdriver, a pie, balls of dust, a cobweb, and a bag with a word on it",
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
def face_(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]); w.part = "lamp on his head"; d = f(0, 0.86); g = W.unit(np.array([0, 0.18, 1.0])); c = d * 540
    for m in range(4):
        w.ring(c + g * (26 * m), g, 58 + 12 * m, 25, 18, 14, W.BLUE if m < 3 else RUBY)
    w.ring(c + g * 86, g, 44, 14, 40, 12, JADE); w.plate(c + g * 90, g, UP, (34, 14, 34), W.BLUE); w.part = "strap of the lamp"
    for q in range(29):
        a = -1.75 + 0.125 * q; d = f(a, 0.66 + 0.10 * math.cos(a)); w.plate(d * 508, d, W.unit(np.cross(UP, d)), (44, 14, 48), RUBY)
    for e in (-1, 1):
        w.part = "his eye"; d = f(0.35 * e, 0.22); w.ring(d * 512, d, 86, 26, 32, 21, W.BLUE); w.ring(d * 516, d, 52, 26, 28, 14, JADE); w.plate(d * 518, d, UP, (52, 24, 52), RUBY); w.plate(d * 534 + np.array([13.0, 13, 0]), d, UP, (18, 9, 18), W.BLUE); w.part = "his brow"
        for q in range(6):
            g = f((0.17 + 0.085 * q) * e, 0.50 - 0.045 * q); w.plate(g * 514, g, W.unit(np.cross(UP, g) * e - UP * 0.5), (32, 24, 44), RUBY)
        w.part = "cheek pushed up"; d = f(0.60 * e, -0.20); s = W.unit(np.cross(UP, d)); u = np.cross(d, s)
        for i in range(34):
            r = math.sqrt((i + 0.5) / 34) * 1.1; a = 2.399963 * i; n = W.unit(d * math.cos(r) + (s * math.cos(a) + u * math.sin(a)) * math.sin(r)); w.plate(d * 462 + n * 112, n, W.unit(np.cross(n, u)), (36, 15, 36), RUBY if r < 0.55 else GOLD)
    w.part = "his nose"; orb(w, f(0, 0.0) * 528, np.array([56, 50, 52]), 34, GOLD, 15); w.part = "his mouth"
    for q in range(13):
        a = -0.30 + 0.05 * q; d = f(a, -0.44 + 0.035 * math.sin(26 * a)); w.plate(d * 510, d, X, (22, 24, 27), RUBY)
    w.part = "his chin"; 
    for q in range(26):
        r = np.random.default_rng(q); d = f(r.uniform(-0.5, 0.5), r.uniform(-0.95, -0.58)); w.plate(d * 502, d, W.unit(np.cross(d, X)), (8, 9, 24), JADE)
    w.part = "his face"; N = 520
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); cap = d[1] > 0.72 or d[2] < 0.02; w.plate(d * (494 if cap else 484), d, W.unit(np.cross(d, UP) + 0.01 * X), (54, 18 if cap else 15, 58), W.BLUE if cap else GOLD)
    w.part = "mask round his neck"
    for q in range(15):
        a = -1.05 + 0.15 * q; d = f(a, -1.02 + 0.25 * abs(a)); w.plate(d * 522, d, W.unit(np.cross(UP, d)), (66, 18, 74), RUBY if q % 2 else JADE)


def duct(w):
    for k in range(12):
        z = 720.0 - 120 * k
        for e, n, s in ((1, X, UP), (-1, X, UP), (1, UP, X), (-1, UP, X)):
            for q in range(9):
                t = -608 + 152.0 * q; p = n * 690 * e + s * t + Z * z
                if np.linalg.norm(p) > 1108 or (n is X and 2 <= k <= 4 and abs(t) < 180):
                    continue
                w.part = "metal of the duct"; w.plate(p, n * e, Z, (148, 24, 116), W.BLUE if (k + q) % 7 else RUBY if k % 2 else JADE)
        if k % 3 == 0:
            w.part = "rib of the duct"
            for e, n, s in ((1, X, UP), (-1, X, UP), (1, UP, X), (-1, UP, X)):
                for q in range(9):
                    t = -584 + 146.0 * q; p = n * 648 * e + s * t + Z * z
                    if np.linalg.norm(p) < 1090 and not (n is X and k == 3 and abs(t) < 180):
                        w.plate(p, n * e, s, (44, 50, 142), JADE if k % 2 else GOLD)
                        if q % 2:
                            w.part = "screw"; w.plate(p - n * e * 32, n * e, s, (24, 12, 24), RUBY); w.part = "rib of the duct"
    w.part = "slat"
    for e in (-1, 1):
        for q in range(6):
            w.plate(np.array([672.0 * e, -155.0 + 62 * q, 365.0]), W.unit(X * e + UP * 0.8), Z, (54, 12, 330), RUBY); w.part = "light in a stripe"; w.plate(np.array([590.0 * e, -190.0 + 62 * q, 365.0]), W.unit(X * e * 0.3 + UP), X, (260, 6, 60) if False else (8, 8, 90), W.BLUE); w.part = "slat"
    w.part = "fan"; c = np.array([0, 0, -560.0])
    for b in range(5):
        a = 2 * math.pi * b / 5 + 0.3
        for m in range(4):
            g = np.array([math.cos(a + 0.12 * m), math.sin(a + 0.12 * m), 0]); w.plate(c + g * (330 + 82 * m), W.unit(Z + np.cross(Z, g) * 0.6), g, (110 + 34 * m, 18, 80), RUBY)
    w.ring(c + Z * 20, Z, 640, 40, 34, 40, GOLD)


def hands(w):
    for e in (-1, 1):
        c = np.array([450.0 * e, -620.0, 470.0]); w.part = "hand flat on the floor"
        for x in range(3):
            for z in range(3):
                w.plate(c + np.array([44.0 * (x - 1), 0, 44.0 * (z - 1)]), UP, Z, (42, 34, 42), GOLD)
        for q in range(5):
            a = (-0.42, -0.16, 0.10, 0.36, 1.25)[q] * -e; g = np.array([math.sin(a), 0, math.cos(a)])
            for m in range(3 if q < 4 else 2):
                w.plate(c + g * (90 + 44 * m) - UP * 6, UP, g, (34, 28, 42), GOLD if m < 2 or q == 4 else W.BLUE)
        w.part = "sleeve with stripes"; w.rod([c - Z * 70 + UP * 10, c + np.array([-30.0 * e, 70, -190]), c + np.array([-60.0 * e, 200, -330])], 120, 96, 36, lambda k, n: RUBY if k % 2 else W.BLUE, normal=UP)


def rest(w):
    w.part = "diamond on a cushion"; c = np.array([840.0, 20.0, 380.0])
    for q in range(8):
        a = 2 * math.pi * q / 8; o = np.array([math.cos(a), 0, math.sin(a)]); w.plate(c + o * 50 + UP * 34, W.unit(o + UP), W.unit(np.array([-o[2], 0, o[0]])), (36, 9, 34), JADE); w.plate(c + o * 40 - UP * 14, W.unit(o - UP * 0.5), W.unit(np.array([-o[2], 0, o[0]])), (56, 9, 26), W.BLUE)
    w.plate(c - UP * 74, UP, X, (118, 40, 118), RUBY); w.plate(c - UP * 128, UP, X, (90, 58, 90), GOLD); w.part = "guard with a sandwich"; c = np.array([-850.0, -150.0, 330.0]); folk(w, c, W.unit(np.array([0.8, 0.2, 0.6])), JADE, 1.5, RUBY); w.plate(c + np.array([64.0, 112, 60]), Z, W.unit(X + UP), (34, 22, 60), GOLD)
    w.part = "Brian"; c = np.array([90.0, -606.0, 640.0]); orb(w, c, np.array([58, 50, 72]), 34, W.BLUE, 14); h = c + np.array([-34.0, 52, 52]); orb(w, h, 38, 22, W.BLUE, 12)
    for e in (-1, 1):
        w.ring(h + np.array([30.0 * e, 38, -8]), Z, 25, 10, 14, 10, GOLD); w.plate(h + np.array([14.0 * e, 8, 38]), Z, UP, (10, 9, 12), RUBY)
        for m in (-1, 0, 1):
            w.plate(h + np.array([44.0 * e, -10 + 9.0 * m, 34]), Z, W.unit(X * e + UP * 0.2 * m), (4, 4, 40), W.BLUE)
    w.plate(h + np.array([0, -8, 44.0]), Z, X, (12, 12, 14), RUBY); w.plate(h + np.array([-6.0, -40, 40]), Z, X, (26, 22, 34), GOLD); w.rod([c + np.array([44.0, 0, -20]), c + np.array([120.0, 20, -10]), c + np.array([170.0, 70, 0]), c + np.array([220.0, 60, 0])], 9, 9, 30, RUBY, normal=Z); w.part = "small lamp of his own"; w.ring(h + np.array([0, 40.0, 26]), W.unit(Z + UP * 0.3), 14, 14, 9, 7, JADE)
    w.part = "rope with a hook"; P = [np.array([-420.0 + 80 * math.cos(0.7 * q) - 6 * q, 560.0 + 34 * math.sin(0.7 * q) - 2 * q, 600.0]) for q in range(22)]; w.rod(P, 17, 17, 34, GOLD, normal=Z); p = P[-1]; w.rod([p, p + np.array([-60.0, -20, 10])], 14, 14, 30, W.BLUE, normal=Z)
    for q in range(3):
        a = 2.3 + 0.85 * q; g = np.array([math.cos(a), math.sin(a), 0]); w.rod([p + np.array([-70.0, -22, 10]), p + np.array([-70.0, -22, 10]) + g * 60, p + np.array([-70.0, -22, 10]) + g * 74 + X * 44], 13, 13, 30, W.BLUE, normal=Z)
    w.part = "plan with a cross on it"; c = np.array([380.0, 540.0, 640.0]); f = W.unit(np.array([-0.15, -0.35, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.plate(c, f, s, (170, 8, 250), W.BLUE); k = c + f * 10
    for a, b, l in ((0, 40, 190), (-30, -10, 120), (40, -40, 130)):
        w.plate(k + s * a + u * b, f, s, (8, 7, l), JADE)
    for a, b, l in ((-96, 0, 78), (20, 14, 44), (70, -64, 40)):
        w.plate(k + s * a + u * b, f, u, (8, 7, l), JADE)
    for m in (1, -1):
        w.plate(k + s * 78 - u * 4 + f * 9, f, W.unit(s + u * m), (12, 7, 58), RUBY)
    w.part = "pie"; c = np.array([-250.0, -620.0, 780.0]); w.ring(c, UP, 66, 44, 18, 18, GOLD); w.ring(c + UP * 26, UP, 34, 14, 58, 12, GOLD); w.plate(c + np.array([40.0, 36, 26]), UP, X, (46, 16, 46), RUBY); w.part = "screwdriver"; a = np.array([-560.0, -610.0, 720.0]); w.rod([a, a + np.array([90.0, 0, 40])], 30, 30, 44, RUBY, normal=UP); w.rod([a + np.array([92.0, 0, 41]), a + np.array([176.0, 0, 78])], 12, 12, 44, W.BLUE, normal=UP)
    w.part = "ball of dust"; r = np.random.default_rng(8)
    for c in ([300.0, -625.0, 690.0], [590.0, -620.0, 380.0], [-600.0, 590.0, 330.0]):
        for q in range(16):
            w.plate(np.array(c) + r.normal(size=3) * 26, W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (6, 6, 44), W.BLUE)
    w.part = "cobweb"; c = np.array([600.0, 600.0, 480.0])
    for q in range(6):
        a = math.pi + math.pi / 2 * q / 5; g = np.array([math.cos(a), math.sin(a), 0]); w.rod([c, c + g * 210], 6, 6, 52, W.BLUE, normal=Z)
        if q < 5:
            for m in range(4):
                R = 56 + 46 * m; b = a + math.pi / 10; h = np.array([math.cos(b), math.sin(b), 0]); w.plate(c + h * R * 0.93, Z, np.array([-h[1], h[0], 0]), (6, 6, 2 * R * math.sin(math.pi / 20) - 7), W.BLUE)


def build(w):
    face_(w)
    hands(w)
    rest(w)
    duct(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "lamp on his head", "strap of the lamp", "his eye", "his brow", "cheek pushed up", "his nose", "his mouth", "his chin", "his face", "mask round his neck", "hand flat on the floor", "sleeve with stripes", "metal of the duct", "rib of the duct", "screw", "slat", "light in a stripe", "fan", "diamond on a cushion", "guard with a sandwich", "Brian", "small lamp of his own", "rope with a hook", "plan with a cross on it", "pie", "screwdriver", "ball of dust", "cobweb")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Turbine", "membrane": "Drillrig", "cytoplasm": ("Ash", "streams"), "sky": "Coal"}
FLORA = [
    {"species": "Thistledown", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Radiolarian", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Lycosa", "element": "Space", "count": 3},
]
HIVES = []
