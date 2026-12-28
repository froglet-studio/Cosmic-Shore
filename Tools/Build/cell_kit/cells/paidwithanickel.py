"""A flight of stairs in a block of flats in Brooklyn, on a Monday evening in June 1953."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, line

KEY = "paidwithanickel"
SEED = 5234
NAME = "It Was Lighter Than the Others"
DESCRIPTION = "The boy was called James and he was collecting the money for the papers. A lady on the sixth floor did not have any change, so she went next door, and between the two of them they found it. He went down the stairs with the coins in his hand. One of them sounded wrong. He put it on the end of his finger next to another one, and it was lighter. Then he dropped them. They all went down the stairs, and one of them came open. It was only half a coin, on each side, like a very small tin. Inside there was a photograph, the size of a fingernail, and it was not of anybody. It was ten rows of numbers. He told a girl whose father was a policeman. She told her father. By the time that anybody important asked about it her father had to go and look for it, because somebody had spent it on something and then thought better of it. Then for four years the cleverest people in the country looked at the numbers, and nobody could read them. In the end somebody came in and told them, because he did not want to go home. It said hello. It said that his parcel had been given to his wife, and that everything was all right with the family. The core is what was inside."
ORIGIN = {
    "maker": "somebody who paid with the wrong one",
    "today": "if it sounds wrong when you drop it then have a look",
    "needs": "a stair well as tall as a house with the stairs going round and round it and down, iron banisters, front doors with numbers on them, two halves of an enormous coin that have come apart, one behind the ball and one leaning on the wall with a man's head on it, a ball between them that is covered in rows of tiny numbers, coins jumping down the stairs one step at a time, one coin still going round on its edge, a boy with a bag of papers, a lady at her door with an empty purse, a neighbour looking out, a bulb on a wire, a letter box, a bicycle, and a man who is at the bottom in a hat",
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


def disc(w, c, n, up, R, t, t2, deep, sign):
    """half of a hollow coin: a floor made of rings, a rim that stands up on the side of n, notches on the edge"""
    n = W.unit(n); s = W.unit(np.cross(up, n)); up = np.cross(n, s)
    for q in range(1, 9):
        r = R * (q - 0.5) / 8; m = max(5, int(math.tau * r / 100))
        for k in range(m):
            g = math.tau * (k + 0.5 * (q % 2)) / m; o = s * math.cos(g) + up * math.sin(g); w.plate(c + o * r, n, o, (math.tau * r / m * 0.95, 20, R / 8 * 0.95), t2 if q == 8 else t)
    m = int(math.tau * R / 46)
    for k in range(m):
        g = math.tau * k / m; o = s * math.cos(g) + up * math.sin(g); w.plate(c + o * (R + 14) + n * deep * 0.5 * sign, o, n, (math.tau * R / m * 0.70, 24, deep), t2)


def numbers(w):
    w.part = "photograph that is a ball"
    coat(w, lambda x, y, d: RUBY, 1500, 480)
    w.part = "tiny numbers"; r = np.random.default_rng(1953)
    for row in range(-3, 4):
        th = 0.285 * row; R = 512
        for q in range(-5, 6):
            a = math.pi / 2 + 0.262 * q / max(0.5, math.cos(th))
            if abs(a - math.pi / 2) > 1.35:
                continue
            d = np.array([math.cos(a) * math.cos(th), math.sin(th), math.sin(a) * math.cos(th)])
            if row == 0 and q % 3 == 0:
                w.plate(d * R, d, W.unit(np.cross(UP, d)), (13, 9, 58), JADE); continue
            write_(w, str(int(r.integers(0, 10))), d * R, d, UP, 15.5, 12, GOLD)


def halves(w):
    w.part = "tail half of the coin"
    disc(w, np.array([0.0, 30.0, -640.0]), Z, UP, 640, JADE, RUBY, 110, 1)
    w.part = "head half of the coin"
    c = np.array([-430.0, -415.0, 565.0]); n = W.unit(np.array([0.25, 0.55, 0.78])); disc(w, c, n, UP, 250, JADE, RUBY, 80, -1)
    s = W.unit(np.cross(UP, n)); u = np.cross(n, s); w.part = "man's head on the coin"
    for (x, y, a, b) in ((0, 96, 150, 52), (14, 50, 190, 46), (24, 6, 176, 46), (10, -40, 170, 46), (-8, -84, 128, 46), (-30, -128, 118, 44), (-20, -176, 190, 50), (104, 0, 40, 40), (-92, -30, 60, 150), (-104, -130, 44, 60), (-40, 136, 110, 34)):
        w.plate(c + n * 34 + s * x * 0.86 + u * y * 0.86, n, s, (b * 0.81, 26, a * 0.86), GOLD)
    w.plate(c + n * 54 + s * 56 + u * 48, n, s, (12, 14, 34), RUBY); w.plate(c + n * 54 + s * 76 - u * 46, n, s, (9, 14, 40), RUBY)


def stairs(w):
    n = 46; turns = 1.72
    for i in range(int(n * turns)):
        a = 2.45 + math.tau * i / n; y = 560 - 15.6 * i; y0 = y
        if math.sin(a) > 0.66 or y < FL + 20:
            continue
        o = on_(a, 0, 1); s = np.cross(UP, o); w.part = "stair"; w.plate(on_(a, y, 830), UP, o, (math.tau * 830 / n * 0.95, 14, 150), W.BLUE); w.plate(on_(a, y - 22, 758), o, UP, (math.tau * 760 / n * 0.9, 12, 34), JADE if i % 2 else W.BLUE)
        w.part = "banister"
        w.plate(on_(a, y + 58, 748), o, UP, (9, 9, 104), RUBY); p, q = on_(a, y + 116, 748), on_(a + math.tau / n, y + 116 - 15.6, 748); w.plate((p + q) / 2, UP, W.unit(q - p), (24, 16, float(np.linalg.norm(q - p)) * 0.96), GOLD)
    w.part = "wall of the stair well"
    for k in range(28):
        a = math.tau * (k + 0.5) / 28
        if math.sin(a) > 0.74:
            continue
        for j in range(11):
            y = FL + 60 + 122 * j; R = min(935, math.sqrt(1130 ** 2 - (abs(y) + 60) ** 2)); w.plate(on_(a, y, R), on_(a, 0, 1), UP, (math.tau * R / 28 * 0.96, 16, 117), W.BLUE)
    w.part = "floor tile"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 96.0 * i, 96.0 * j
            if math.hypot(x, z) < 830:
                w.plate(np.array([x, FL - 14, z]), UP, X, (90, 18, 90), JADE if (i + j) % 2 else W.BLUE)
    w.part = "front door with a number"
    for q, (a, y) in enumerate(((2.86, 380.0), (-2.45, 200.0), (-1.05, 250.0), (0.02, -290.0), (-0.55, 460.0))):
        o = -on_(a, 0, 1); s = np.cross(UP, o); c = on_(a, y, 900)
        for e in (-1, 1):
            w.plate(c + s * 78 * e, o, UP, (18, 24, 236), GOLD)
            for j in (-1, 1):
                w.plate(c + s * 34 * e + UP * 56 * j, o, UP, (58, 14, 96), RUBY)
        w.plate(c + UP * 126, o, s, (18, 24, 172), GOLD); w.plate(c + o * 14 + s * 52, o, UP, (15, 15, 22), GOLD); write_(w, str(q + 2), c + o * 18 + UP * 56, o, UP, 8.0, 8, GOLD)


def money(w):
    w.part = "coin going down the stairs"
    for q in range(11):
        a = 3.0 + 0.36 * q; y = 560 - 15.6 * 46 * (a - 2.45) / math.tau + 70 + 60 * abs(math.sin(2.2 * q)); a2 = a
        if math.sin(a) > 0.6 or y < FL + 50:
            continue
        c = on_(a, y, 800); n = W.unit(on_(a + 0.6 * q, 0.5 * math.sin(3 * q), 1)); w.ring(c, n, 32, 17, 24, 11, GOLD); w.plate(c, n, UP if abs(n[1]) < 0.8 else X, (42, 11, 42), JADE)
    w.part = "coin going round on its edge"
    c = np.array([330.0, FL + 78, 640.0]); n = W.unit(np.array([0.5, 0.25, 0.8])); w.ring(c, n, 70, 24, 24, 20, GOLD); w.plate(c, n, UP - n * n[1], (92, 14, 92), JADE)
    for k in range(3):
        w.ring(np.array([330.0, FL + 6, 640.0]), UP, 104 + 34 * k, 13, 6, 18 + 5 * k, RUBY)


def tenants(w):
    w.part = "boy with a bag of papers"
    p, f, u, s = man(w, np.array([90.0, FL, 760.0]), W.unit(np.array([0.7, 0, -0.4])), JADE, 0.72, GOLD, ((0.9, 0.3), (0.9, -0.1)), RUBY); w.plate(p(-10, 128, 74), s, f, (96, 44, 110), RUBY)
    for i in range(4):
        w.plate(p(-44 + 24 * i, 196, 74), f, u, (40, 13, 62), W.BLUE)
    w.plate(p(6, 330, 0), u, f, (74, 16, 92), RUBY)
    w.part = "lady with an empty purse"
    a = -2.30; y = 560 - 15.6 * 46 * ((a + math.tau) - 2.45) / math.tau + 12; p, f, u, s = man(w, on_(a, y, 830), W.unit(on_(a + 0.6, 0, -1)), RUBY, 0.62, GOLD, ((0.6, 0.6), (0.6, 0.6)), JADE); w.ring(p(0, 56, 0), u, 62, 96, 13, 12, RUBY); w.plate(p(96, 176, 0), W.unit(f + u), s, (44, 20, 70), JADE)
    w.part = "neighbour looking out"
    a = -1.22; y = 235.0; c = on_(a, y, 868); o = -on_(a, 0, 1); ball(w, c + UP * 60, 32, UP, GOLD, 18, 11); w.plate(c + UP * 4, o, UP, (74, 34, 66), JADE)
    w.part = "bulb on a wire"
    w.rod([np.array([0.0, 1060, 60]), np.array([0.0, 760, 60])], 10, 10, 60, JADE, normal=Z); ball(w, np.array([0.0, 712, 60]), 50, UP, GOLD, 25, 12)
    w.part = "letter box"
    a = -0.12; o = -on_(a, 0, 1); s = np.cross(UP, o); b = on_(a, 0, 890)
    for i in range(4):
        for j in range(3):
            c = np.array([b[0], -540 + 66 * j, b[2]]) + s * (-105 + 70 * i); w.plate(c, o, s, (58, 30, 62), GOLD); w.plate(c + o * 20 + UP * 10, o, s, (9, 9, 38), RUBY)
    w.part = "bicycle"
    c = np.array([-560.0, FL + 74, -120.0]); n = W.unit(np.array([0.9, 0.1, 0.3])); f = W.unit(np.cross(UP, n)); u = np.cross(n, f)
    for e in (-1, 1):
        w.ring(c + f * 100 * e, n, 66, 12, 13, 18, JADE)
        for k in range(5):
            g = math.tau * k / 5; w.plate(c + f * 100 * e + (f * math.cos(g) + u * math.sin(g)) * 34, n, f * math.cos(g) + u * math.sin(g), (6, 6, 50), GOLD)
    for A, B in (((-100, 0), (-30, 92)), ((-30, 92), (66, 92)), ((66, 92), (100, 0)), ((-30, 92), (4, 0)), ((4, 0), (66, 92)), ((-100, 0), (4, 0)), ((66, 92), (58, 128))):
        w.rod([c + f * A[0] + u * A[1] + n * 12, c + f * B[0] + u * B[1] + n * 12], 12, 12, 44, RUBY, normal=n)
    w.plate(c - f * 34 + u * 112, u, f, (24, 14, 54), GOLD); w.plate(c + f * 58 + u * 134, u, n, (13, 13, 92), GOLD)
    w.part = "man at the bottom in a hat"
    p, f, u, s = man(w, np.array([-640.0, FL, 250.0]), W.unit(np.array([0.7, 0, 0.6])), RUBY, 0.92, GOLD, ((0.1, 0.0), (0.1, 0.0)), JADE); w.ring(p(0, 306, 0), u, 44, 12, 40, 12, JADE); w.plate(p(0, 330, 0), u, f, (62, 40, 70), JADE)


def build(w):
    numbers(w)
    halves(w)
    money(w)
    tenants(w)
    stairs(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "photograph that is a ball", "tiny numbers", "tail half of the coin", "head half of the coin", "man\'s head on the coin", "coin going down the stairs", "coin going round on its edge", "boy with a bag of papers", "lady with an empty purse", "neighbour looking out", "bulb on a wire", "letter box", "bicycle", "man at the bottom in a hat", "stair", "banister", "wall of the stair well", "floor tile", "front door with a number")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windings", "membrane": "Ranuptheclock", "cytoplasm": ("Topofthestairs", "layers"), "sky": "Downtown"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "LanternCap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.9},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "PixieCup", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [
    {"species": "Tardigrade", "element": "Mass", "count": 4},
    {"species": "Mote", "element": "Time", "count": 4},
    {"species": "Cinder", "element": "Charge", "count": 3},
    {"species": "Glasscud", "element": "Space", "count": 4},
]
HIVES = []
