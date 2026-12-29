"""A crossroads with nothing at it, in the hills of New York State, about 1935."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, picture, line

KEY = "mapmadeup"
SEED = 5325
NAME = "They Had Made the Town Up"
DESCRIPTION = "Two men drew a road map. It takes a very long time to draw a road map, and it takes no time at all to copy one. So they mixed up the letters of their own names until they had something that sounded like a town, and they put it on the map, at a place where two dirt roads crossed and there was nothing at all, only some trees and a cow. If it was ever on anybody else's map, they would know. A few years went by. Then it was on somebody else's map. They were delighted. They went straight round there with a lawyer. But the other company said that they had not copied it. They said that they had looked, and that there was a shop there, with the name of the town over the door. And there was. The man who built the shop had wanted to know what the place was called, so he had looked it up on a map. For a time it had a shop and two houses, and a petrol pump. The shop has shut now, and people still drive out to have their picture taken beside the sign. The core is the map, with a pin in it. The cow has lived there all along, and nobody asked her."
ORIGIN = {
    "maker": "a trap for people who copy",
    "today": "if there is nothing there then write a name on it and wait",
    "needs": "a great round map with thick and thin roads, rivers and a railway going all round it, towns made of rings, the folds still in it, a big pin stuck in the front with a name under it, a crossroads below with a shop with the same name over the door, a petrol pump, a signpost with four arms, a car with a map spread over the whole of it, two map makers shaking hands behind a tree, a lawyer with a long paper, a man from the other company pointing at the shop, the shopkeeper on the step, a cow, a family having their picture taken, two houses, hills, apple trees, a letter box and a moon",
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
GLYPH = {"A": "01110100011000111111100011000110001", "B": "11110100011000111110100011000111110", "C": "01110100011000010000100001000101110", "D": "11110100011000110001100011000111110", "F": "11111100001000011110100001000010000", "G": "01110100011000010111100011000101110", "H": "10001100011000111111100011000110001", "I": "01110001000010000100001000010001110", "K": "10001100101010011000101001001010001", "L": "10000100001000010000100001000011111", "M": "10001110111010110101100011000110001", "N": "10001110011010110011100011000110001", "P": "11110100011000111110100001000010000", "R": "11110100011000111110101001001010001", "S": "01111100001000001110000010000111110", "T": "11111001000010000100001000010000100", "V": "10001100011000110001100010101000100", "X": "10001100010101000100010101000110001", "Y": "10001100010101000100001000010000100", "Z": "11111000010001000100010001000011111", "0": "01110100011000110001100011000101110", "1": "00100011000010000100001000010001110", "2": "01110100010000100110010001000011111", "3": "11110000010000101110000010000111110", "4": "00010001100101010010111110001000010", "5": "11111100001111000001000011000101110", "6": "01110100001000011110100011000101110", "7": "11111000010001000100010000100001000", "8": "01110100011000101110100011000101110", "9": "01110100011000101111000010000101110", "E": "11111100001000011110100001000011111", "Q": "01110100011000110001101011001001101", "U": "10001100011000110001100011000101110", "J": "00111000100001000010000101001001100", "W": "10001100011000110101101011010101010", "O": "01110100011000110001100011000101110", "!": "00100001000010000100001000000000100"}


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

FL = -590.0


def folk(w, c, fwd, coat_, k=1.0, *a, **b):
    """Somebody of ordinary height, a hundred and thirty tall, beside the things of these scenes."""
    return man(w, c, fwd, coat_, 0.44 * k, *a, **b)
def on_map(lon, lat, r):
    """A place on the round map: lon goes to the reader's right, lat goes up, both in radians; the front is 0, 0."""
    return np.array([-math.sin(lon) * math.cos(lat), math.sin(lat), math.cos(lon) * math.cos(lat)]) * r


def road(w, stops, wide, r, T, dashed=False):
    P = [np.array(stops[0], float)]
    for a, b in zip(stops[:-1], stops[1:]):
        a, b = np.array(a, float), np.array(b, float); n = max(1, int(np.linalg.norm(b - a) * 9))
        P += [a + (b - a) * (q + 1) / n for q in range(n)]
    for q, (a, b) in enumerate(zip(P[:-1], P[1:])):
        p, e = on_map(*a, r), on_map(*b, r); m = (p + e) / 2; o = W.unit(m); w.plate(o * r, o, W.unit(e - p), (wide, 11, np.linalg.norm(e - p) * (0.55 if dashed else 0.97)), T)


def map_(w):
    w.part = "paper of the map"; n = 900
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); w.plate(d * 482, d, W.unit(np.cross(UP, d) + 0.001 * X), (34, 11, 46), W.BLUE)
    w.part = "fold in the map"
    for lat in (-0.72, 0.72):
        for q in range(48):
            t = math.tau * q / 48; d = on_map(t, lat, 1.0); w.plate(d * 496, d, W.unit(np.cross(UP, d)), (9, 13, 496 * math.cos(lat) * math.tau / 48 * 0.9), W.BLUE)
    w.part = "main road"; road(w, ((-math.pi, 0.25), (-2.2, 0.4), (-1.3, 0.18), (-0.75, 0.32), (0.0, 0.10), (0.7, 0.24), (1.5, 0.05), (2.3, 0.3), (math.pi, 0.25)), 30, 502, GOLD); road(w, ((-0.3, -1.35), (-0.62, -0.62), (-0.52, -0.05), (-0.42, 0.18)), 24, 502, GOLD); road(w, ((0.0, 0.18), (0.16, 0.7), (0.0, 1.3)), 24, 502, GOLD)
    w.part = "small road"; road(w, ((-0.75, 0.40), (-0.5, 0.75), (0.06, 0.92)), 13, 502, GOLD); road(w, ((-1.3, 0.1), (-1.0, -0.5), (-0.2, -0.95)), 13, 502, GOLD)
    w.part = "river"; road(w, ((-0.95, 1.1), (-0.86, 0.72), (-1.02, 0.42)), 50, 508, JADE); road(w, ((0.98, 0.10), (0.62, -0.42), (0.20, -0.72), (0.10, -1.1), (0.3, -1.4)), 50, 508, JADE); road(w, ((0.36, 1.1), (0.50, 0.72), (0.94, 0.52), (1.0, 0.24)), 46, 508, JADE); road(w, ((2.2, -0.9), (2.6, -0.2), (2.4, 0.2)), 50, 508, JADE)
    w.part = "railway"; road(w, ((-1.8, -0.62), (-1.15, -0.24)), 13, 507, RUBY, True); road(w, ((-0.98, -0.30), (-0.68, -0.62)), 13, 507, RUBY, True); road(w, ((-0.50, -0.62), (0.05, -0.55)), 15, 507, RUBY, True); road(w, ((0.55, -0.62), (1.0, -0.42), (1.9, -0.5)), 13, 507, RUBY, True)
    w.part = "town on the map"
    for lon, lat, k in ((-0.75, 0.34, 1.2), (0.70, 0.22, 1.4), (-0.60, -0.55, 1.0), (0.08, 0.92, 1.0), (1.5, 0.06, 1.3), (-1.32, 0.16, 1.3), (2.3, 0.3, 1.3), (-2.2, 0.4, 1.3)):
        d = on_map(lon, lat, 1.0); w.ring(d * 524, d, 32 * k, 14, 15 * k, 12, RUBY)
    w.part = "name of the town"; size = 14.6
    for q, ch in enumerate("AGLOE"):
        for row in range(7):
            for col in range(5):
                if GLYPH[ch][row * 5 + col] == "1":
                    x = (q * 6 + col - 14) * size; y = (3 - row) * size - 110; d = W.unit(np.array([-x, y, math.sqrt(518 ** 2 - x * x - y * y)])); w.plate(d * 520, d, W.unit(UP - d * d[1]), (13, 13, 13), GOLD)
    w.part = "pin"; d = on_map(0.0, 0.10, 1.0); g = W.unit(d + UP * 0.75 - X * 0.25); b = d * 512; w.rod([b, b + g * 150], 13, 13, 48, W.BLUE, normal=X)
    for i in range(56):
        y = 1 - 2 * (i + 0.5) / 56; q = math.sqrt(1 - y * y); t = 2.399963 * i; e = np.array([q * math.cos(t), y, q * math.sin(t)]); w.plate(b + g * 196 + e * 60, e, W.unit(np.cross(e, UP) + 0.01 * X), (30, 10, 30), RUBY)


def shop(w):
    c = np.array([-430.0, FL, 560.0]); f = W.unit(np.array([0.62, 0, 0.78])); s = np.cross(f, UP); w.part = "shop"
    for y in range(7):
        for q in range(9):
            x = -128 + 32 * q
            if (2 <= y <= 4 and q in (1, 2, 6, 7)) or (y <= 4 and q == 4):
                continue
            w.plate(c + s * x + UP * (16 + 28 * y), f, s, (25, 14, 29), W.BLUE)
    for e in (-1, 1):
        for y in range(7):
            for q in range(4):
                w.plate(c + s * 146 * e - f * (18 + 34 * q) + UP * (16 + 28 * y), s, f, (25, 12, 32), W.BLUE)
    for e in (-1, 1):
        w.part = "shop window"; w.plate(c + s * 81 * e - f * 4 + UP * 100, f, UP, (58, 6, 78), JADE); w.part = "goods in the window"
        for q in range(3):
            w.plate(c + s * (81 * e - 20 + 20 * q) + f * 7 + UP * 74, f, UP, (13, 11, 20 + 7 * (q % 2)), GOLD)
    w.part = "roof of the shop"
    for q in range(5):
        w.plate(c - f * (6 + 30 * q) + UP * (205 + 15 * q), W.unit(UP * 0.9 + f * 0.45), s, (31, 9, 318), RUBY)
    w.part = "shop sign"; b = c + f * 20 + UP * 232; w.plate(b, f, s, (62, 9, 250), GOLD); write_(w, "AGLOE", b + f * 10, f, UP, 7.2, 8, RUBY)
    w.part = "step of the shop"; w.plate(c + f * 32 + UP * 8, UP, s, (44, 15, 110), RUBY)
    for e in (-1, 1):
        w.plate(c + f * 62 + s * 132 * e + UP * 86, f, UP, (11, 11, 168), RUBY)
    w.plate(c + f * 44 + UP * 176, W.unit(UP + f * 0.35), s, (62, 8, 300), JADE)
    w.part = "petrol pump"; p = c + f * 150 + s * 60; w.plate(p + UP * 48, f, UP, (44, 34, 94), RUBY); w.plate(p + UP * 116, f, UP, (24, 24, 40), RUBY); w.ring(p + UP * 158, f, 20, 13, 9, 10, GOLD); w.plate(p + UP * 158, f, UP, (24, 9, 24), W.BLUE); w.plate(p + f * 20 + UP * 66, f, UP, (28, 5, 28), W.BLUE); w.rod([p - s * 26 + UP * 84, p - s * 48 + UP * 30, p - s * 34 + UP * 14], 7, 7, 30, JADE, normal=f)


def crossroads(w):
    r = np.random.default_rng(37)
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 80.0 * i, 80.0 * j
            if x * x + z * z > 900 ** 2:
                continue
            dirt = abs(z - 640) < 60 or abs(x - 80) < 60; w.part = "dirt road" if dirt else "grass"; w.plate(np.array([x, FL - 14, z]), W.unit(UP + (0.02 if dirt else 0.07) * r.normal(size=3)), X, (76, 13, 76), GOLD if dirt and (i + j) % 3 else W.BLUE if (3 * i + j) % 4 or dirt else JADE)
    w.part = "hill"; n = 58
    for i in range(n):
        a = math.tau * i / n
        if math.sin(a) > 0.74:
            continue
        h = 120 + 120 * math.sin(3 * a + 0.8) ** 2 + 60 * math.sin(2 * a) ** 2; R = 1010
        for j in range(int(h / 62) + 1):
            w.plate(on_(a, FL + 34 + 62 * j, R - 10 - 24 * j), on_(a, 0.35, 1), on_(a + 1.57, 0, 1), (56, 22, math.tau * R / n * 0.9), W.BLUE if (i + 3 * j) % 5 else JADE)
    w.part = "apple tree"
    for a, R in ((2.62, 800), (2.86, 880), (3.1, 780), (0.36, 860), (0.12, 780), (5.9, 840), (3.5, 840), (4.6, 830)):
        b = on_(a, FL, R); w.plate(b + UP * 44, Z, UP, (24, 24, 88), RUBY)
        for i in range(46):
            y = 1 - 2 * (i + 0.5) / 46; m = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([m * math.cos(t), y, m * math.sin(t)]); w.plate(b + UP * 146 + d * np.array([72, 62, 72]), d, W.unit(np.cross(d, UP) + 0.01 * X), (30, 11, 30) if i % 5 else (18, 22, 18), JADE if i % 5 else GOLD)
    w.part = "house"
    for a in (0.60, 2.40):
        c = on_(a, FL, 800); f = -on_(a, 0, 1); s = np.cross(f, UP)
        for y in range(4):
            for q in range(5):
                if (y, q) in ((2, 1), (2, 3), (0, 2), (1, 2)):
                    continue
                w.plate(c + s * (-72 + 36 * q) + UP * (17 + 33 * y), f, s, (30, 60, 33), W.BLUE)
        for e in (-1, 1):
            w.plate(c + s * 48 * e + UP * 168, W.unit(UP + s * 0.62 * e), f, (112, 10, 88), RUBY)
    w.part = "moon"; c = on_(0.75, 560, 790); o = W.unit(-c); s = W.unit(np.cross(UP, o)); u = np.cross(o, s)
    for i in range(40):
        t = math.sqrt((i + 0.5) / 40); b = 2.399963 * i; w.plate(c + (s * math.cos(b) + u * math.sin(b)) * 80 * t, o, u, (23, 10, 23), GOLD)


def everybody(w):
    w.part = "signpost"; c = np.array([-70.0, FL, 730.0]); w.plate(c + UP * 104, Z, UP, (15, 15, 208), RUBY)
    for q, a in enumerate((0.25, 1.75, 3.3, 4.9)):
        g = on_(a, 0, 1); w.plate(c + g * 54 + UP * (196 - 27 * q), W.unit(np.cross(g, UP)), g, (22, 9, 84), GOLD); w.plate(c + g * 103 + UP * (196 - 27 * q), W.unit(np.cross(g, UP)), W.unit(g + UP), (13, 9, 13), GOLD)
    w.part = "car"; c = np.array([330.0, FL, 640.0]); f = W.unit(np.array([-1.0, 0, 0.18])); s = np.cross(UP, f); w.plate(c + UP * 48, UP, f, (92, 40, 226), RUBY); w.plate(c + UP * 94 - f * 24, UP, f, (82, 48, 104), RUBY); w.plate(c + UP * 78 + f * 70, UP, f, (70, 18, 80), RUBY)
    for e in (-1, 1):
        for x in (-74, 74):
            w.ring(c + f * x + s * 54 * e + UP * 24, s, 21, 16, 11, 10, W.BLUE)
        w.ring(c + f * 120 + s * 32 * e + UP * 62, f, 9, 12, 7, 7, GOLD)
    w.part = "map spread over the car"
    for u in range(4):
        for v in range(3):
            w.plate(c + f * (30 + 40 * u) + s * (-44 + 44 * v) + UP * (110 - 7 * u + 7 * (u % 2)), W.unit(UP + f * (0.3 if u % 2 else -0.3)), f, (42, 5, 40), W.BLUE if (u + v) % 2 else JADE)
    w.part = "man lost behind the map"; folk(w, c + f * 176 + s * 6 + UP * 2, -f, JADE, 1.05, GOLD, ((0.8, 0.2), (0.8, 0.2)), W.BLUE); w.plate(c + f * 176 + UP * 156, UP, f, (46, 9, 46), RUBY)
    w.part = "map maker"; c = np.array([480.0, FL + 2, 800.0]); g = W.unit(np.array([1.0, 0, -0.5]))
    for e, T in ((-1, JADE), (1, RUBY)):
        folk(w, c + g * 48 * e, -g * e, T, 1.0, GOLD, ((0.8, 0.0), (0.3, 1.2)), W.BLUE); w.plate(c + g * 48 * e + UP * 148, UP, g, (44, 13, 44), T)
    w.part = "lawyer with a long paper"; c = np.array([-190.0, FL + 2, 800.0]); f = W.unit(np.array([-0.7, 0, -0.7])); s = np.cross(UP, f); folk(w, c, f, W.BLUE, 1.1, GOLD, ((0.9, 0.5), (0.3, -0.8)), W.BLUE); w.plate(c + UP * 158, UP, f, (34, 32, 34), RUBY); w.plate(c + UP * 144, UP, f, (56, 6, 56), RUBY)
    for q in range(6):
        w.plate(c + f * (66 + 3 * (q % 2)) + UP * (120 - 21 * q) + s * 14, W.unit(f + UP * 0.3 * (-1) ** q), UP, (38, 5, 19), JADE)
    w.part = "man pointing at the shop"; c = np.array([-300.0, FL + 2, 830.0]); f = W.unit(np.array([-0.35, 0, -1.0])); folk(w, c, f, RUBY, 1.0, GOLD, ((1.1, 0.4), (0.3, -0.8)), JADE); w.plate(c + UP * 148, UP, f, (46, 9, 46), RUBY)
    w.part = "shopkeeper"; f = W.unit(np.array([0.62, 0, 0.78])); c = np.array([-430.0, FL + 18, 560.0]) + f * 34; folk(w, c, f, JADE, 0.9, GOLD, ((0.3, -0.6), (0.6, 1.0)), W.BLUE); w.plate(c + f * 24 + UP * 48, f, UP, (32, 5, 52), W.BLUE)
    w.part = "cow"; c = np.array([170.0, FL + 2, 850.0]); f = W.unit(np.array([-1.0, 0, 0.3])); s = np.cross(UP, f); r = np.random.default_rng(3)
    for i in range(44):
        y = 1 - 2 * (i + 0.5) / 44; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), q * math.sin(t), y]); p = c + UP * 82 + f * 68 * d[2] + UP * 37 * d[1] + s * 34 * d[0]; w.plate(p, W.unit(f * d[2] / 2 + UP * d[1] + s * d[0]), f, (24, 10, 30), W.BLUE if r.random() < 0.6 else RUBY)
    for x in (-46, 46):
        for e in (-1, 1):
            w.plate(c + f * x + s * 19 * e + UP * 22, f, UP, (14, 14, 44), W.BLUE)
    h = c + f * 98 + UP * 110; w.plate(h, UP, f, (32, 34, 52), W.BLUE); w.plate(h + f * 32 - UP * 5, UP, f, (30, 24, 15), GOLD)
    for e in (-1, 1):
        w.plate(h + s * 30 * e + UP * 11, UP, s, (17, 6, 26), RUBY); w.plate(h + s * 13 * e + UP * 30, s, UP, (7, 7, 24), GOLD)
    w.rod([c - f * 72 + UP * 98, c - f * 86 + UP * 40], 7, 7, 52, RUBY, normal=s)
    w.part = "family having their picture taken"; g = W.unit(np.array([1.0, 0, 0.1])); c = np.array([-90.0, FL + 2, 880.0])
    for q, (k, T) in enumerate(((1.0, RUBY), (0.62, JADE), (0.94, JADE))):
        folk(w, c + X * (-58 + 58 * q), W.unit(X * 0.5 + Z), T, k, GOLD, ((0.4, 1.3 if q == 1 else -0.4), (0.4, -0.4)), W.BLUE)
    w.part = "letter box"; c = np.array([-560.0, FL, 700.0]); w.plate(c + UP * 42, Z, UP, (13, 13, 84), RUBY); w.plate(c + UP * 98, UP, Z, (32, 28, 56), W.BLUE); w.plate(c + UP * 120 - X * 18, X, UP, (13, 5, 32), RUBY)


def build(w):
    map_(w)
    shop(w)
    everybody(w)
    crossroads(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "paper of the map", "fold in the map", "main road", "small road", "river", "railway", "town on the map", "name of the town", "pin", "shop", "shop window", "goods in the window", "roof of the shop", "shop sign", "step of the shop", "petrol pump", "dirt road", "grass", "hill", "apple tree", "house", "moon", "signpost", "car", "map spread over the car", "man lost behind the map", "map maker", "lawyer with a long paper", "man pointing at the shop", "shopkeeper", "cow", "family having their picture taken", "letter box")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Village", "membrane": "Telegraph", "cytoplasm": ("Pencil", "streams"), "sky": "Letter"}
FLORA = [
    {"species": "Birch", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Teasel", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.55},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Fig", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Colinus", "element": "Mass", "count": 2},
    {"species": "Synthetoceras", "element": "Time", "count": 3},
    {"species": "Raccoon", "element": "Charge", "count": 4},
    {"species": "Panorpa", "element": "Space", "count": 3},
]
HIVES = []
