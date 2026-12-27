"""Candle Street, going down the hill from the Three Bells, at five minutes to midnight."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, seen, line

KEY = "goneonahead"
SEED = 5542
NAME = "It Has Gone On Ahead"
DESCRIPTION = "He said one more, and that was at nine o'clock. The core is the street lamp. It has watched them walk home on every night for thirty years, the two of them, one of them upright and one of them flat. Tonight there is only Mr Pugh. His shadow stood about outside the Three Bells for as long as it could. It is a good shadow, but it has its own feet to think of. It has gone home. It has gone down the hill, and over the road, and it has bent itself up against the door of number eleven, very quietly, and got out the shadow of the key. Mrs Pugh has seen it from the bedroom. She has said, and where is the rest of him? The cat has got its shadow. The post box has got its shadow. Mr Pugh is standing under the lamp, and he is looking all the way round his own feet. He is sure that he had it when he came out."
ORIGIN = {
    "maker": "the shadow",
    "today": "who has got its own key",
    "needs": "a big round street lamp with an iron cap, bars and a post, a street of stones that runs down a hill, two rows of thin houses with lit windows, steps, chimneys and doors, smaller lamps along both sides, a man in a bowler hat who looks down at his feet, a very long flat shadow with a hat that lies over the road and bends up on a door, a key, a lady with curlers at an upstairs window, a cat on the road and a post box, each with a shadow",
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
FLOOR = -520.0


def lamp(w):
    w.part = "flame"
    for q in range(5):
        x = -56.0 + 28 * q; w.rod([np.array([x, -110.0, 512.0]), np.array([x * 1.2, -10.0, 522.0]), np.array([x * 0.5, 130.0 - 20 * abs(q - 2), 512.0])], 30, 18, 50, W.BLUE, normal=Z, taper=lambda t: 1.15 - 0.8 * t)
    w.part = "bar of the lamp"
    for q in range(10):
        a = 2 * math.pi * (q + 0.5) / 10; w.rod([np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]) * 522 for b in (-1.0, -0.5, 0.0, 0.5, 0.95)], 30, 24, 70, RUBY, normal=np.array([math.cos(a), 0, math.sin(a)]))
    w.part = "cap of the lamp"
    for m in range(5):
        w.ring(UP * (452 + 44 * m), UP, 330 - 66 * m, 74, 30, max(8, 26 - 5 * m), RUBY if m % 2 == 0 else JADE)
    orb(w, UP * 690, 40, 18, GOLD, 11); w.part = "collar of the lamp"
    for m in range(3):
        w.ring(-UP * (468 + 40 * m), UP, 210 - 50 * m, 54, 34, 18 - 4 * m, JADE if m % 2 else RUBY)
    w.part = "post of the lamp"; w.rod([-UP * 600, -UP * 760, -UP * 930], 76, 76, 74, RUBY, normal=Z); w.part = "glass of the lamp"
    for m in range(13):
        b = -1.26 + 0.21 * m; R = 484 * math.cos(b); n = max(6, int(2 * math.pi * R / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 482, d, np.array([-math.sin(a), 0, math.cos(a)]), (94, 11, 2 * math.pi * R / n - 6), GOLD)


def shade(w, a, d, L, prof, t=RUBY, step=34.0, stop=None):
    """A flat shape on the road from A along D; prof(u) gives half its width at u = 0..1."""
    s = W.unit(np.cross(UP, d)); n = int(L / step)
    for i in range(n):
        u = (i + 0.5) / n; h = prof(u)
        if h > 4:
            m = max(1, int(round(2 * h / 74)))
            for q in range(m):
                w.plate(a + d * (L * u) + s * (-h + 2 * h * (q + 0.5) / m), UP, d, (2 * h / m - 3, 9, step * 0.93), t)


def shadow(w):
    a = np.array([330.0, FLOOR + 22, 560.0]); b = np.array([-610.0, FLOOR + 22, 520.0]); d = W.unit(b - a); L = np.linalg.norm(b - a); s = W.unit(np.cross(UP, d)); w.part = "long shadow"
    for e in (-1, 1):
        shade(w, a + s * 62 * e, d, L * 0.50, lambda u: 40.0 + 12 * u)
    shade(w, a + d * L * 0.53, d, L * 0.45, lambda u: 128.0 + 10 * math.sin(3 * u)); x = -680.0; c = np.array([x + 6.0, 0, 520.0]); w.part = "shadow on the door"
    for i in range(6):
        w.plate(np.array([c[0], FLOOR + 62 + 38 * i, c[2]]), X, UP, (236 - 8 * i, 14, 35), RUBY)
    for i in range(5):
        y = FLOOR + 316 + 30 * i; h = 62 * math.sqrt(max(0.12, 1 - ((i - 2.0) / 2.7) ** 2)); w.plate(np.array([c[0], y, c[2]]), X, UP, (2.2 * h, 14, 28), RUBY)
    w.plate(np.array([c[0], FLOOR + 446, c[2]]), X, UP, (240, 14, 22), RUBY)
    for i in range(3):
        w.plate(np.array([c[0], FLOOR + 476 + 32 * i, c[2]]), X, UP, (136 - 12 * i, 14, 30), RUBY)
    w.part = "arm of the shadow"; w.rod([np.array([c[0] + 6, FLOOR + 220, c[2] + 104]), np.array([c[0] + 6, FLOOR + 170, c[2] + 170]), np.array([c[0] + 6, FLOOR + 236, c[2] + 216])], 32, 11, 44, RUBY, normal=X); w.part = "key"; k = np.array([c[0] + 22, FLOOR + 264, c[2] + 232]); w.ring(k, X, 17, 12, 12, 9, GOLD); w.rod([k + UP * 24, k + UP * 84], 11, 11, 28, GOLD, normal=X); w.plate(k + np.array([0, 78.0, 14]), X, UP, (12, 11, 20), GOLD)


def pugh(w):
    h = np.array([300.0, -250.0, 700.0]); f = W.unit(np.array([-0.28, -0.05, 0.86])); s = X; w.part = "eye of Mr Pugh"
    for e in (-1, 1):
        p = h + f * 64 + s * 28 * e + UP * 8; w.ring(p, f, 19, 13, 14, 10, W.BLUE); w.plate(p + f * 8 - UP * 10, f, UP, (16, 11, 16), RUBY)
    w.part = "Mr Pugh"; w.rod([h + f * 72 + s * x - UP * (28 + 0.008 * x * x) for x in (-34.0, 0.0, 34.0)], 18, 13, 34, RUBY, normal=f); orb(w, h, 66, 28, GOLD, 12); w.part = "bowler hat"; u = W.unit(UP - f * 0.10); w.ring(h + u * 50, u, 76, 34, 14, 16, JADE)
    for m in range(3):
        w.ring(h + u * (70 + 26 * m), u, 54 - 9 * m, 28, 14, 11 - 2 * m, JADE if m else W.BLUE)
    w.part = "Mr Pugh"
    for m in range(4):
        w.ring(h - UP * (84 + 37 * m), UP, 46 + 5 * m, 34, 16, 12, JADE if m != 1 else W.BLUE)
    for e in (-1, 1):
        w.rod([h + s * 54 * e - UP * 66, h + s * 92 * e - UP * 112, h + s * 74 * e - UP * 168 + Z * 18], 25, 24, 40, JADE, normal=Z); w.rod([h + s * 24 * e - UP * 226, h + s * 26 * e - UP * 262], 26, 26, 42, W.BLUE, normal=Z)


def street(w):
    w.part = "shadow of a thing"; c = np.array([-190.0, FLOOR + 22, 700.0]); shade(w, c + np.array([30.0, 0, 10]), W.unit(np.array([0.9, 0, 0.35])), 150, lambda u: 24 + 14 * math.sin(5 * u)); shade(w, np.array([540.0, FLOOR + 22, 590.0]), W.unit(np.array([0.7, 0, 0.7])), 130, lambda u: 38.0); w.part = "cat on the road"; k = np.array([-210.0, FLOOR + 92, 700.0]); w.rod([k + np.array([-44.0, 0, 0]), k + np.array([44.0, 4, 0])], 42, 36, 42, W.BLUE, normal=Z); orb(w, k + np.array([68.0, 34, 10]), 26, 13, W.BLUE, 8)
    for e in (-1, 1):
        w.plate(k + np.array([68.0 + 14 * e, 62, 10]), Z, UP, (13, 8, 22), GOLD); w.plate(k + np.array([68.0 + 9 * e, 38, 37]), Z, UP, (9, 7, 11), JADE)
        for x in (-38.0, 34.0):
            w.rod([k + np.array([x, -24, 10.0 * e]), k + np.array([x, -58, 10.0 * e])], 11, 11, 24, W.BLUE, normal=Z)
    w.rod([k + np.array([-54.0, 14, 0]), k + np.array([-78.0, 70, 0]), k + np.array([-60.0, 124, 0])], 15, 13, 36, W.BLUE, normal=Z); w.part = "post box"; b = np.array([500.0, 0, 560.0])
    for m in range(6):
        w.ring(np.array([b[0], FLOOR + 50 + 42 * m, b[2]]), UP, 46 if m < 5 else 54, 39, 15, 11, RUBY if m not in (0, 5) else W.BLUE)
    w.plate(np.array([b[0], FLOOR + 226, b[2] + 56]), Z, X, (12, 9, 52), GOLD)
    for e in (-1, 1):
        for q in range(6):
            z = 520.0 - 212 * q; x0 = 700.0 * e; H = 900.0 + 90 * math.sin(q * 2.3 + e); t = (JADE, W.BLUE, RUBY, JADE, W.BLUE, JADE)[(q + (e > 0)) % 6]
            if np.hypot(x0, z) > 1000:
                continue
            w.part = "door"
            if not (e < 0 and q == 0):
                for m in range(3):
                    w.plate(np.array([x0 - 10 * e, FLOOR + 66 + 62 * m, z]), X, UP, (84, 14, 58), RUBY if t != RUBY else JADE)
            w.part = "step"; w.plate(np.array([x0 - 44 * e, FLOOR + 26, z]), UP, Z, (56, 24, 116), W.BLUE); w.part = "lady at the window"
            if e < 0 and q == 0:
                h = np.array([x0 + 44.0, FLOOR + 600, z - 20]); g = W.unit(np.array([0.7, -0.4, 0.6])); g2 = W.unit(np.cross(UP, g))
                for j in (-1, 1):
                    w.plate(h + g * 41 + g2 * 14 * j + UP * 6, g, UP, (12, 9, 12), RUBY)
                w.ring(h + g * 42 - UP * 16, g, 9, 8, 9, 7, RUBY); orb(w, h, 40, 20, GOLD, 9)
                for j in range(8):
                    o = 2 * math.pi * j / 8; w.ring(h + UP * 34 + (g2 * math.cos(o) - g * 0.25 + UP * 0.5 * abs(math.sin(o))) * 42, g2, 11, 11, 20, 7, W.BLUE)
            w.part = "lit window"
            for m in range(3):
                for j in (-1, 1):
                    y = FLOOR + 330 + 200 * m
                    if e < 0 and q == 0 and m == 1:
                        continue
                    w.plate(np.array([x0 - 12 * e, y, z + 44 * j]), X, UP, (46, 14, 100), GOLD)
            w.part = "house"
            for i in range(int(H / 92)):
                for j in (-1, 0, 1):
                    y = FLOOR + 46 + 92 * i; p = np.array([x0 + 26 * e, y, z + 62 * j])
                    if np.linalg.norm(p) < 1060 and np.linalg.norm(p) > 560:
                        w.plate(p, X, UP, (58, 26, 86), t)
            w.part = "chimney"; p = np.array([x0 + 60 * e, FLOOR + H + 40, z - 40])
            if np.linalg.norm(p) < 1020:
                w.ring(p, UP, 26, 74, 18, 7, RUBY if t != RUBY else JADE)
    w.part = "small lamp"
    for e in (-1, 1):
        for q in range(4):
            z = 410.0 - 212 * q; x = 540.0 * e
            if e > 0 and q == 0:
                continue
            w.rod([np.array([x, FLOOR + 30, z]), np.array([x, FLOOR + 170, z]), np.array([x, FLOOR + 310, z])], 17, 17, 66, W.BLUE, normal=Z); orb(w, np.array([x, FLOOR + 350, z]), 32, 14, GOLD, 9); w.ring(np.array([x, FLOOR + 390, z]), UP, 26, 22, 14, 8, W.BLUE)
    w.part = "stone of the street"
    for j in range(20):
        for i in range(-6, 7):
            p = np.array([i * 92.0 + 46 * (j % 2), FLOOR, 800.0 - 84 * j])
            if np.linalg.norm(p) < 1070 and np.linalg.norm(p) > 540:
                w.plate(p, UP, X, (74, 14, 82), W.BLUE if (i * 7 + j * 3) % 5 else JADE)


def build(w):
    lamp(w)
    shadow(w)
    pugh(w)
    street(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "flame", "bar of the lamp", "cap of the lamp", "collar of the lamp", "post of the lamp", "glass of the lamp", "long shadow", "shadow on the door", "arm of the shadow", "key", "eye of Mr Pugh", "Mr Pugh", "bowler hat", "shadow of a thing", "cat on the road", "post box", "door", "step", "lady at the window", "lit window", "house", "chimney", "small lamp", "stone of the street")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Hauntedhouse", "cytoplasm": ("Moth", "layers"), "sky": "Hamlet"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Hedgehog", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
