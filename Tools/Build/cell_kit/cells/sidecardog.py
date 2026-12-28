"""A lane with a motorbike in it, coming at you round a bend, on a wet Sunday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "sidecardog"
SEED = 5397
NAME = "He Has Got His Own Goggles"
DESCRIPTION = "She has had the bike since 1951. For a long time there was nobody in the other part, only the shopping. Then she got him from a farm, and he would not go in the car, he was sick on the gear stick. So she lifted him into the sidecar with the engine running, to see what he would do. He sat up. He has not really sat down since. It took her a week to find goggles. A policeman stopped them once, and he looked at her, and he looked at him, and he asked which one was in charge. It is raining, and it is going in his mouth, and he does not care at all. He is smelling every single field. The core is him. That is the whole of his face, there is no wind going round it. He would like you to move over."
ORIGIN = {
    "maker": "a farm, and a lady with a motorbike",
    "today": "faster",
    "needs": "a dog in goggles with his ears going straight out and his tongue going sideways, a spotted scarf, a sidecar shaped like a boot with a lamp and a small wind shield, its wheel throwing up water, a motorbike with a round lamp and wide handlebars, a lady in a leather hat with her own goggles and long gloves, a basket on the back with leeks and a loaf in it, a lane with white marks down the middle, a hedge on each side, rain going past in long lines, a sign with three ways on it, a sheep looking over the hedge, a cow looking over the other one, a policeman with a notebook, a puddle, a frog getting out of the way, a map that has got away, a wet scarecrow, a church, and small hills with one house lit",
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
def dog(w):
    N = 520
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); blaze = abs(d[0]) < 0.15 + 0.25 * max(0, -v) and d[2] > 0; o = W.unit(d - Z * 0.95); w.part = "dog"; g = o - d * (o @ d); w.plate(d * 494, W.unit(d + W.unit(g) * -0.22), W.unit(g), (46, 15, 78), W.BLUE if blaze or v < -0.45 else GOLD)
    w.part = "goggles of the dog"
    for e in (-1, 1):
        d = W.unit(np.array([0.36 * e, 0.22, 0.90])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 532; w.ring(c, d, 140, 40, 56, 24, RUBY); w.ring(c + d * 8, d, 100, 13, 20, 20, W.BLUE); w.part = "eye of the dog"; w.ring(c - d * 8, d, 62, 14, 34, 13, JADE); w.plate(c + d * 12 - u * 8, d, u, (58, 22, 62), RUBY); w.plate(c + d * 26 + u * 16 - s * 14, d, u, (18, 11, 20), W.BLUE); w.part = "goggles of the dog"
    w.plate(np.array([0, 125.0, 545.0]), Z, X, (40, 34, 52), RUBY); w.part = "strap of the goggles"
    for e in (-1, 1):
        for q in range(9):
            b = 0.78 + 0.21 * q; p = np.array([math.sin(b) * e, 0.22, math.cos(b)]); p = W.unit(p); w.plate(p * 526, p, W.unit(np.cross(UP, p)), (58, 16, 102), RUBY)
    w.part = "muzzle"; c = np.array([0, -150.0, 520.0])
    for e in (-1, 1):
        orb(w, c + X * 72 * e, np.array([100, 84, 92]), 44, W.BLUE, 15)
    w.part = "nose of the dog"; orb(w, np.array([0, -78.0, 612.0]), np.array([58, 42, 36]), 24, RUBY, 13); w.part = "mouth of the dog"
    for q in range(9):
        t = q / 4 - 1; w.plate(np.array([170 * t, -262.0 + 62 * t * t, 566.0 - 52 * t * t]), W.unit(Z + X * 0.4 * t), W.unit(X + UP * 0.75 * t), (24, 40, 44), RUBY)
    w.part = "tongue going sideways"; P = [np.array([80.0, -262.0, 590.0]), np.array([200.0, -300.0, 640.0]), np.array([330.0, -225.0, 610.0]), np.array([470.0, -215.0, 540.0])]; w.rod(P, 92, 20, 44, JADE, normal=W.unit(UP * 0.35 + Z), taper=lambda t: 1.05 - 0.35 * t); w.part = "drop off his tongue"
    for x, y in ((560.0, -215.0), (625.0, -170.0), (640.0, -250.0)):
        w.plate(np.array([x, y, 540.0]), Z, W.unit(X + UP * 0.2), (15, 13, 40), JADE)
    w.part = "ear of the dog"
    for e in (-1, 1):
        for q in range(8):
            t = q / 7; c = np.array([(395 + 500 * t) * e, 330.0 + 120 * math.sin(2.6 * t + (0.5 if e > 0 else 0)), 190.0 - 190 * t]); g = W.unit(np.array([500.0 * e, 312 * math.cos(2.6 * t + (0.5 if e > 0 else 0)), -190.0])); s = W.unit(np.cross(Z, g)); wide = 74 + 88 * math.sin(math.pi * min(1, 0.18 + 0.72 * t))
            for m in (-1, 0, 1):
                w.plate(c + s * wide / 3 * 1.0 * m, np.cross(g, s), g, (wide / 3 - 3, 22, 70), JADE if m == 0 and 0 < q < 7 else GOLD)
    w.part = "spotted scarf"
    for q in range(30):
        b = math.tau * q / 30; o = np.array([math.cos(b), 0, math.sin(b)])
        for m in range(2):
            w.plate(o * (392 + 44 * m) - UP * (395 - 60 * m) * 1.0 + np.array([0, -40.0, 0]), W.unit(o - UP * 0.7), np.cross(UP, o), (62, 17, 84), RUBY if (q + 2 * m) % 4 else W.BLUE)
    for q in range(9):
        for m in (-1, 0, 1):
            w.plate(np.array([-420.0 - 62 * q, -330.0 + 46 * m + 40 * math.sin(0.8 * q), 150.0 - 60 * q]), W.unit(Z + X * 0.4 * math.cos(q)), W.unit(X - Z * 0.8 * -1), (43, 12, 74), RUBY if (q + 2 * m) % 4 else W.BLUE)


def sidecar(w):
    """A boot with a rim round the dog, a nose towards you and one wheel."""
    w.part = "sidecar"
    for k in range(9):
        t = k / 8; z = 150.0 + 72 * k; r = 330 * math.sqrt(max(0.05, 1 - (0.94 * t) ** 2)); y0 = -640.0
        for q in range(15):
            b = math.pi * (0.0 + (q + 0.5) / 15); p = np.array([math.cos(b) * r * 1.15, y0 + math.sin(b) * r * 0.62, z])
            if 560 < np.linalg.norm(p) < 1100:
                w.plate(p, W.unit(np.array([math.cos(b), 1.5 * math.sin(b), 0.75 * t])), Z, (r * 0.92 * math.pi / 15, 20, 68), RUBY if q in (6, 7, 8) else JADE)
    w.part = "wind shield"
    for q in range(11):
        b = math.pi * (0.12 + 0.76 * q / 10); p = np.array([math.cos(b) * 235, -470 + math.sin(b) * 118, 560.0 - 30 * abs(q - 5) / 5]); w.plate(p, Z, np.array([-math.sin(b), 0.5 * math.cos(b), 0]), (17, 18, 58), GOLD)
    w.part = "lamp of the sidecar"; c = np.array([0, -560.0, 800.0]); w.ring(c, Z, 58, 32, 17, 16, GOLD); w.ring(c + Z * 6, Z, 31, 14, 22, 9, W.BLUE); w.part = "wheel of the sidecar"; c = np.array([530.0, -610.0, 420.0]); w.ring(c, X, 158, 54, 34, 26, W.BLUE)
    for q in range(8):
        b = math.pi * q / 4; o = np.array([0, math.cos(b), math.sin(b)]); w.plate(c + o * 76, X, o, (8, 8, 108), GOLD)
    w.part = "mud guard"
    for q in range(8):
        b = math.pi * (0.08 + 0.84 * q / 7); o = np.array([0, math.sin(b), math.cos(b)]); w.plate(c + o * 205, o, np.cross(X, o), (92, 14, 84), RUBY)
    w.part = "water thrown up"
    for q in range(34):
        t = q / 34; b = 0.35 + 1.05 * (q % 7) / 6; r = 90 + 260 * ((q * 0.618) % 1); p = c + np.array([60 + math.cos(b) * r, -120 + math.sin(b) * r, -50 + 90 * ((q * 0.37) % 1)])
        if np.linalg.norm(p) < 1140:
            w.plate(p, Z, W.unit(np.array([math.cos(b), math.sin(b), 0])), (15, 12, 46), JADE)


def bike(w):
    c = np.array([-640.0, -600.0, 430.0]); w.part = "wheel of the motorbike"; w.ring(c, X, 172, 60, 36, 28, W.BLUE)
    for q in range(8):
        b = math.pi * q / 4; o = np.array([0, math.cos(b), math.sin(b)]); w.plate(c + o * 82, X, o, (8, 8, 118), GOLD)
    w.part = "motorbike"
    for q in range(6):
        b = math.pi * (0.1 + 0.8 * q / 5); o = np.array([0, math.sin(b), math.cos(b)]); w.plate(c + o * 218, o, np.cross(X, o), (86, 14, 118), RUBY)
    for e in (-1, 1):
        w.rod([c + X * 62 * e, c + X * 62 * e + np.array([0, 330.0, -120.0])], 24, 24, 90, GOLD, normal=X)
    c2 = c + np.array([0, 300.0, -40.0]); w.ring(c2, Z, 82, 44, 20, 20, GOLD); w.ring(c2 + Z * 8, Z, 46, 14, 34, 12, W.BLUE); orb(w, c + np.array([0, 270.0, -290.0]), np.array([86, 72, 150]), 50, RUBY, 14); w.part = "handlebar"; w.rod([c + np.array([230.0, 390, -150]), c + np.array([110.0, 420, -110]), c + np.array([-110.0, 420, -110]), c + np.array([-230.0, 390, -150])], 20, 20, 64, GOLD, normal=Z)
    w.part = "lady on the motorbike"; b = c + np.array([-10.0, 400.0, -330.0])
    for q in range(5):
        w.plate(b + UP * 58 * q, Z, X, (54, 110, 214 - 16 * q), JADE)
    for e in (-1, 1):
        w.rod([b + UP * 210 + X * 100 * e, b + UP * 80 + X * 200 * e + Z * 70, c + np.array([205.0 * e, 400, -130])], 48, 48, 60, JADE, normal=Z); w.part = "long glove"; w.rod([b + UP * 60 + X * 205 * e + Z * 100, c + np.array([200.0 * e, 408, -110])], 60, 58, 40, RUBY, normal=Z); w.part = "lady on the motorbike"
    h = b + np.array([0, 340.0, 20.0]); w.part = "face of the lady"; orb(w, h, 78, 44, W.BLUE, 13); w.part = "leather hat"
    for q in range(3):
        w.ring(h + UP * (30 + 32 * q), UP, 88 - 20 * q, 34, 15, 16, RUBY)
    for e in (-1, 1):
        w.plate(h + X * 88 * e - UP * 24, X, UP, (62, 15, 104), RUBY); w.part = "goggles of the lady"; w.ring(h + X * 34 * e + UP * 6 + Z * 84, Z, 31, 15, 13, 11, GOLD); w.part = "leather hat"
    w.part = "smile of the lady"
    for q in range(5):
        t = q / 2 - 1; w.plate(h + np.array([34 * t, -42 + 13 * t * t, 80 - 9 * t * t]), Z, W.unit(X + UP * 0.6 * t), (10, 13, 17), RUBY)
    w.part = "basket on the back"; k = c + np.array([-170.0, 330.0, -420.0]); w.ring(k, UP, 78, 80, 14, 16, GOLD); w.part = "leek"
    for q in range(3):
        w.plate(k + np.array([36.0 * (q - 1), 100, 0]), Z, W.unit(UP + X * 0.2 * (q - 1)), (21, 21, 150), W.BLUE)
        for m in (-1, 1):
            w.plate(k + np.array([36.0 * (q - 1) * 1.5 + 13 * m, 205, 0]), Z, W.unit(UP + X * (0.4 * m + 0.2 * (q - 1))), (20, 9, 90), JADE)


def lane(w):
    y = lambda z: -790.0 + 0.00016 * (z - 300) ** 2 * (1 if z < 300 else 0); w.part = "lane"
    for k in range(-9, 8):
        for i in range(-5, 6):
            z = 100.0 * k; p = np.array([98.0 * i, y(z) - 26, z])
            if 575 < np.linalg.norm(p) < 1120:
                w.plate(p, UP, Z, (93, 16, 95), GOLD if i == 0 and k % 3 == 0 else W.BLUE)
    w.part = "hedge"; r = np.random.default_rng(12)
    for e in (-1, 1):
        for k in range(9):
            z = 640.0 - 150 * k; c = np.array([(800 + 40 * math.sin(k)) * e, -470.0 + 16 * k + 22 * math.cos(2.0 * k), z])
            if np.linalg.norm(c) < 1010:
                leafy(w, c, 96, 34, JADE, 1.6, 9, GOLD if e > 0 else RUBY)
    w.part = "rain"
    for q in range(150):
        d = r.normal(size=3); p = W.unit(d) * r.uniform(640, 1120); g = W.unit(np.array([-0.35, -0.85, -0.6]))
        if p[2] > 560 and abs(p[0]) < 620 and abs(p[1]) < 480:
            continue
        w.plate(p, W.unit(np.cross(g, X)), g, (5, 5, 82), W.BLUE)


def folk_of_the_lane(w):
    w.part = "sign with three ways on it"; c = np.array([700.0, 60.0, 380.0]); w.plate(c - UP * 130, Z, UP, (23, 23, 640), W.BLUE)
    for q, (e, T) in enumerate(((1, GOLD), (-1, RUBY), (1, JADE))):
        p = c + UP * (170 - 76 * q); w.plate(p + X * 66 * e, W.unit(Z + X * 0.2 * e), X, (56, 14, 176), T); w.plate(p + X * 172 * e, W.unit(Z + X * 0.2 * e), UP, (30, 14, 30), T)
    w.part = "sheep looking over"; c = np.array([780.0, -270.0, 200.0]); orb(w, c, np.array([92, 78, 92]), 46, W.BLUE, 20); w.plate(c + np.array([-40.0, 18, 104]), Z, UP, (62, 60, 88), RUBY)
    for e in (-1, 1):
        w.plate(c + np.array([-40.0 + 54 * e, 42, 100]), Z, X, (22, 13, 46), RUBY); w.plate(c + np.array([-40.0 + 17 * e, 32, 138]), Z, UP, (12, 9, 15), W.BLUE)
    w.part = "cow looking over"; c = np.array([-840.0, -230.0, 60.0]); w.plate(c, W.unit(Z + X * 0.4), UP, (118, 90, 150), GOLD); w.plate(c - UP * 84 + Z * 36, W.unit(Z + X * 0.4), X, (66, 84, 128), W.BLUE)
    for e in (-1, 1):
        w.plate(c + np.array([104.0 * e, 44, 0]), Z, X, (38, 15, 80), GOLD); w.plate(c + np.array([52.0 * e, 108, 0]), Z, W.unit(UP + X * 0.6 * e), (17, 17, 66), W.BLUE); w.plate(c + np.array([33.0 * e + 18, 20, 52]), Z, UP, (18, 10, 24), RUBY)
    w.part = "policeman with a notebook"; h, *_ = (folk(w, np.array([400.0, -742.0, 610.0]), np.array([-0.4, 0, 1.0]), JADE, 1.0, RUBY),); w.part = "notebook"; w.plate(np.array([372.0, -648.0, 668.0]), W.unit(Z + UP * 0.5), X, (30, 8, 42), W.BLUE); w.part = "frog getting out of the way"; c = np.array([-190.0, -705.0, 740.0]); orb(w, c, np.array([44, 32, 38]), 24, JADE, 11)
    for e in (-1, 1):
        orb(w, c + np.array([24.0 * e, 36, 14]), 14, 10, GOLD, 8); w.rod([c + X * 34 * e - UP * 8, c + np.array([92.0 * e, 24, -10]), c + np.array([118.0 * e, -40, 0])], 14, 14, 40, JADE, normal=Z)
    w.part = "map that has got away"; c = np.array([-330.0, 480.0, 640.0]); g = W.unit(np.array([1.0, 0.3, 0.2]))
    for q in range(5):
        for m in range(2):
            w.plate(c + g * 52 * (q - 2) + UP * (66 * m - 33) + Z * 12 * (-1) ** q, W.unit(Z + g * 0.45 * (-1) ** q), UP, (50, 7, 63), W.BLUE if (q + m) % 2 else GOLD)
    for q in range(6):
        w.plate(c + g * (44 * q - 110) + UP * 22 * math.sin(1.9 * q) + Z * 26, Z, W.unit(g + UP * math.cos(1.9 * q)), (8, 6, 40), RUBY)
    w.part = "wet scarecrow"; c = np.array([420.0, 510.0, -640.0]); w.plate(c - UP * 40, Z, UP, (17, 17, 300), GOLD); w.plate(c + UP * 30, Z, X, (44, 17, 290), RUBY); orb(w, c + UP * 118, 42, 20, GOLD, 11); w.plate(c + UP * 160, UP, X, (110, 11, 110), RUBY); w.plate(c + UP * 190, UP, X, (58, 48, 58), RUBY); w.part = "church"; c = np.array([-520.0, 420.0, -680.0]); w.plate(c, Z, UP, (110, 110, 210), W.BLUE); w.ring(c + UP * 160, UP, 52, 100, 16, 8, JADE); w.ring(c + UP * 250, UP, 22, 80, 12, 6, JADE); w.plate(c + np.array([0, 30.0, 62]), Z, UP, (34, 9, 60), GOLD)


def build(w):
    dog(w)
    sidecar(w)
    bike(w)
    lane(w)
    folk_of_the_lane(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "dog", "goggles of the dog", "eye of the dog", "strap of the goggles", "muzzle", "nose of the dog", "mouth of the dog", "tongue going sideways", "drop off his tongue", "ear of the dog", "spotted scarf", "sidecar", "wind shield", "lamp of the sidecar", "wheel of the sidecar", "mud guard", "water thrown up", "wheel of the motorbike", "motorbike", "handlebar", "lady on the motorbike", "long glove", "face of the lady", "leather hat", "goggles of the lady", "smile of the lady", "basket on the back", "leek", "lane", "hedge", "rain", "sign with three ways on it", "sheep looking over", "cow looking over", "policeman with a notebook", "notebook", "frog getting out of the way", "map that has got away", "wet scarecrow", "church")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Traffic", "membrane": "Bicycles", "cytoplasm": ("Sundayclub", "streams"), "sky": "Robots"}
FLORA = [
    {"species": "Horsetail", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.55},
    {"species": "Hogweed", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Foxglove", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Dachshund", "element": "Mass", "count": 2},
    {"species": "Swallow", "element": "Time", "count": 4},
    {"species": "Colinus", "element": "Charge", "count": 2},
    {"species": "Badger", "element": "Space", "count": 4},
]
HIVES = []
