"""The front parlour, where they are sure to be with him in a minute."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "waitbythefire"
SEED = 5591
NAME = "He Has Been Asked to Wait by the Fire"
DESCRIPTION = "He has come about the position. He was told ten o'clock, and he was here at a quarter to, and the maid said would he like to come in out of the cold. It is a very good fire. The core is the fire, in a round grate, and somebody has just put on another log. He is sitting right on the edge of the chair with his hat on his knees. She has brought him a cup of hot tea. He has said thank you to everything, because he does want it, and because it is not a thing that he likes to bring up. He put it in his letter, but it was near the bottom. His nose has slipped a little. One of his buttons has gone down the side of the cushion. There is a puddle, and the dog has found it. He has been looking at the picture over the sideboard, which is of a mountain, for quite a long time now. He can hear them coming. He hopes that they will not want to shake hands."
ORIGIN = {
    "maker": "the snowman with his hat on his knees",
    "today": "who does not like to bring it up",
    "needs": "a large round grate with a fire, logs and flames, a snowman in an arm chair with a carrot for a nose, coal buttons, twig arms and a scarf, a hat, a cup of tea with steam, a maid with a tray, a puddle, a dog, a picture of a mountain, a clock, fire irons, a coal scuttle, a rug and a floor of boards",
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
GROUND = -590.0


def grate(w):
    w.part = "flame"
    for m in range(9):
        v = -0.62 + 0.24 * m; n = max(5, int(2 * math.pi * math.cos(v) * 5.2))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)]); up = W.unit(UP - d * d[1] + 1e-6 * X); s = np.cross(d, up); lean = 0.32 * math.sin(3.1 * a + m); g = W.unit(up + s * lean); L = 108 - 5 * m
            for j, (ww, t) in enumerate(((50, RUBY if m > 4 else GOLD), (32, RUBY if m > 3 else GOLD), (15, RUBY))):
                w.plate(d * (486 + 5 * (m % 2)) + g * (L * 0.36 * j - L * 0.3), d, g, (ww * (1 if m < 7 else 0.7), 13, L * 0.36 - 3), t)
    w.part = "log on the fire"
    for a0, y, L in ((0.2, -372.0, 500.0), (1.3, -330.0, 470.0), (2.4, -372.0, 500.0)):
        d = np.array([math.cos(a0), 0, math.sin(a0)]); s = np.cross(UP, d)
        for e in (-1, 1):
            for m in range(3):
                w.ring(d * e * (400 + 48 * m) + UP * y, d, 42, 45, 14, 10, GOLD if m < 2 else W.BLUE)
    w.part = "round grate"
    for m, (y, r) in enumerate(((-250.0, 540), (-330.0, 520), (-410.0, 470))):
        w.ring(UP * y, UP, r, 22, 22, 40 - 4 * m, JADE)
    for q in range(22):
        a = 2 * math.pi * (q + 0.5) / 22; d = np.array([math.cos(a), 0, math.sin(a)]); w.rod([d * 552 + UP * -232, d * 536 + UP * -300, d * 512 + UP * -372, d * 440 + UP * -440], 17, 17, 66, JADE, normal=np.cross(UP, d)); orb(w, d * 556 + UP * -196, 17, 7, W.BLUE, 8)
    for q in range(4):
        a = 0.785 + 1.571 * q; d = np.array([math.cos(a), 0, math.sin(a)]); w.rod([d * 440 + UP * -455, d * 470 + UP * -510, d * 500 + UP * -562], 30, 30, 58, JADE, normal=np.cross(UP, d))


def parlour(w):
    w.part = "snowman"; h = np.array([400.0, -140.0, 630.0]); f = W.unit(np.array([-0.40, 0.26, 0.87])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); fl = W.unit(np.array([f[0], 0, f[2]])); w.part = "carrot for a nose"; w.rod([h + f * 76 - u * 6, h + f * 116 - u * 18, h + f * 160 - u * 38], 32, 32, 44, GOLD, normal=u, taper=lambda t: 1.0 - 0.65 * t); w.part = "coal eye and mouth"
    for e in (-1, 1):
        w.plate(h + f * 82 + s * 30 * e + u * 26, W.unit(f + s * 0.35 * e), u, (28, 18, 28), RUBY); w.plate(h + f * 76 + s * 34 * e + u * 56, W.unit(f + u * 0.5), W.unit(s - u * 0.55 * e), (12, 14, 34), RUBY)
    for q in range(5):
        a = (q - 2) * 0.33; w.plate(h + f * 76 + s * 62 * math.sin(a) + u * (-36 - 16 * math.cos(a)), W.unit(f - u * 0.4), u, (16, 15, 16), RUBY)
    w.part = "snowman"
    for m in range(6):
        v = -1.15 + 0.46 * m; w.ring(h + u * 78 * math.sin(v), u, 78 * math.cos(v), 35, 15, max(7, int(17 * math.cos(v))), W.BLUE)
    b = h - UP * 188 - fl * 14; w.part = "button"
    for m in range(2):
        v = 0.42 - 0.5 * m; w.plate(b + W.unit(fl * math.cos(v) + UP * math.sin(v)) * 118, W.unit(fl * math.cos(v) + UP * math.sin(v)), UP, (22, 15, 22), RUBY)
    w.part = "snowman"
    for m in range(7):
        v = -1.05 + 0.36 * m; w.ring(b + UP * 104 * math.sin(v), UP, 104 * math.cos(v), 36, 17, int(20 * math.cos(v)) + 2, W.BLUE)
    w.part = "scarf"; w.ring(h - UP * 84, UP, 66, 26, 22, 15, JADE)
    for m in range(3):
        w.plate(h - UP * (116 + 34 * m) + fl * (92 + 14 * m) + s * 48, W.unit(fl + UP * 0.35), UP, (36, 12, 32), RUBY if m % 2 else JADE)
    w.part = "twig arm"
    for e in (-1, 1):
        a = b + s * 94 * e + UP * 50; c2 = b + s * 130 * e + fl * 60 + UP * 2; g = b + s * 62 * e + fl * 150 - UP * 14; w.rod([a, c2, g], 14, 14, 46, GOLD, normal=UP)
        for q in (-1, 1):
            w.rod([g, g + (fl * 0.5 - s * e * 0.6 + UP * 0.5 * q) * 34], 9, 9, 32, GOLD, normal=UP)
    w.part = "hat on his knees"; k = b + fl * 168 - UP * 8; w.ring(k, UP, 58, 11, 32, 14, RUBY)
    for m in range(2):
        w.ring(k + UP * (22 + 34 * m), UP, 40, 32, 13, 12, JADE if m == 0 else RUBY)
    w.plate(k + UP * 72, UP, X, (58, 11, 58), RUBY); w.part = "arm chair"; q0 = b - UP * 100
    for i in (-1, 0, 1):
        for j in range(3):
            w.plate(q0 + s * 78 * i + fl * (74 * j - 60), UP, s, (70, 26, 74), JADE)
        for m in range(5):
            w.plate(q0 + s * 78 * i - fl * (132 + 6 * m) + UP * (36 + 76 * m), W.unit(fl + UP * 0.08), UP, (74, 26, 72 if m < 4 or i == 0 else 40), JADE)
    for e in (-1, 1):
        for j in range(3):
            w.plate(q0 + s * 134 * e + fl * (74 * j - 70) + UP * 42, UP, s, (70, 32, 40), GOLD); w.plate(q0 + s * 140 * e + fl * (74 * j - 70) - UP * 6, s, UP, (70, 15, 60), JADE)
        for j in (-1, 1):
            w.rod([q0 + s * 110 * e + fl * 90 * j - UP * 26, q0 + s * 112 * e + fl * 92 * j - UP * 88], 24, 24, 60, GOLD, normal=X)
    w.part = "cup of tea"; t0 = np.array([120.0, -430.0, 720.0]); w.ring(t0, UP, 74, 13, 40, 16, GOLD); w.rod([t0 - UP * 14, t0 - UP * 76, t0 - UP * 142], 22, 22, 62, GOLD, normal=X); w.ring(t0 + UP * 14, UP, 36, 9, 18, 13, JADE)
    for m, r in enumerate((21, 28, 31)):
        w.ring(t0 + UP * (30 + 20 * m), UP, r, 19, 9, 12, W.BLUE)
    w.ring(t0 + UP * 48 - X * 48, Z, 14, 10, 8, 8, W.BLUE); w.part = "steam of the tea"
    for e in (-1, 1):
        w.rod(W.resample([t0 + UP * 96 + X * 14 * e, t0 + UP * 134 + X * 30 * e, t0 + UP * 172 + X * 8 * e, t0 + UP * 212 + X * 28 * e], 26), 9, 9, 26, W.BLUE, normal=Z)
    w.part = "maid with a tray"; h = np.array([-440.0, -170.0, 580.0]); f = W.unit(np.array([0.60, 0.14, 0.78])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.ring(h + f * 45 + s * 18 * e + u * 6, f, 15, 9, 9, 11, JADE); w.plate(h + f * 45 + s * 18 * e + u * 6, f, u, (12, 8, 12), W.BLUE)
    w.plate(h + f * 46 - u * 24, f, s, (9, 8, 24), RUBY); orb(w, h, 41, 18, GOLD, 10); w.part = "cap of the maid"; w.ring(h + u * 38 - f * 6, u, 42, 28, 13, 13, W.BLUE); w.plate(h + u * 56 - f * 6, u, s, (52, 12, 52), W.BLUE); w.part = "maid with a tray"
    for m in range(8):
        r = (42, 58, 56, 50, 62, 74, 84, 92)[m]; w.ring(h - UP * (62 + 38 * m), UP, r, 35, 16, 13 + m // 3, W.BLUE if m == 0 else RUBY)
        if m in (2, 3, 4, 5):
            w.plate(h - UP * (62 + 38 * m) + W.unit(np.array([f[0], 0, f[2]])) * (r + 18), W.unit(np.array([f[0], 0, f[2]])), UP, (62, 11, 35), W.BLUE)
    p = h - UP * 150 + f * 128
    for e in (-1, 1):
        w.rod([h - UP * 84 + s * 60 * e, h - UP * 136 + s * 78 * e + f * 30, p + s * 62 * e], 23, 22, 50, RUBY, normal=f)
    w.part = "tray"
    for i in (-1, 0, 1):
        for j in (0, 1):
            w.plate(p + s * 48 * i + f * (48 * j - 6) + UP * 14, UP, s, (46, 11, 46), JADE)
    w.part = "tea pot"; c = p + UP * 52 + f * 18
    for m, r in enumerate((26, 34, 34, 22)):
        w.ring(c + UP * (18 * m - 24), UP, r, 17, 10, 10, GOLD)
    orb(w, c + UP * 56, 10, 5, RUBY, 6); w.rod([c + s * 40, c + s * 62 + UP * 12, c + s * 78 + UP * 32], 12, 12, 26, GOLD, normal=f); w.ring(c - s * 52, f, 17, 10, 8, 8, GOLD); w.part = "puddle"; r = np.random.default_rng(12); C = np.array([250.0, GROUND + 26, 790.0]); C = np.array([330.0, GROUND + 26, 770.0])
    for i in range(-4, 5):
        for j in range(-2, 2):
            if (i / 4.3) ** 2 + ((j + 0.5) / 2.2) ** 2 < 1:
                w.plate(C + np.array([44.0 * i, 0, 44.0 * j]), UP, X, (42, 11, 42), W.BLUE)
    w.part = "dog at the puddle"; c = np.array([20.0, -500.0, 760.0]); c = np.array([-120.0, -500.0, 750.0]); f = W.unit(np.array([1.0, 0, 0.12])); s = W.unit(np.cross(UP, f)); h = c + f * 142 + UP * 30
    for e in (-1, 1):
        w.ring(h + f * 26 + s * 18 * e + UP * 22, W.unit(f * 0.5 + UP * 0.6 + s * 0.7 * e), 10, 9, 8, 8, W.BLUE); w.plate(h + s * 42 * e - UP * 8 - f * 6, s, UP, (34, 11, 58), RUBY)
        for i in (-1, 1):
            w.rod([c + f * 58 * i + s * 26 * e - UP * 30, c + f * 58 * i + s * 26 * e - UP * 72], 19, 19, 40, JADE, normal=f)
    w.ring(h + f * 50 - UP * 12, f, 21, 34, 10, 8, W.BLUE); w.plate(h + f * 74 - UP * 6, f, UP, (17, 13, 17), RUBY); w.plate(h + f * 72 - UP * 34, W.unit(f - UP * 0.2), UP, (15, 9, 32), RUBY); orb(w, h, 36, 13, JADE, 9)
    for m in range(5):
        w.ring(c + f * (84 - 38 * m), f, (36, 42, 43, 42, 36)[m], 35, 13, 11, W.BLUE if m == 1 else JADE)
    w.rod([c - f * 86 + UP * 20, c - f * 116 + UP * 66, c - f * 112 + UP * 112], 14, 14, 46, JADE, normal=s); w.part = "picture of a mountain"; c = np.array([-850.0, 130.0, 110.0]); n = W.unit(np.array([0.90, 0, 0.44])); s = W.unit(np.cross(UP, n))
    for i in range(-3, 4):
        for j in range(-2, 3):
            pk = abs(i + 0.4) * 0.95 + (j + 2) * 0.9; w.plate(c + s * 58 * i + UP * 58 * j, n, UP, (55, 11, 55), (W.BLUE if j >= 0 else JADE) if pk < 3.2 else RUBY)
        for e in (-1, 1):
            w.plate(c + s * 58 * i + UP * 164 * e + n * 8, n, s, (30, 24, 55), GOLD)
    for j in range(-3, 4):
        for e in (-1, 1):
            w.plate(c + s * 222 * e + UP * 54 * j + n * 8, n, UP, (30, 24, 51), GOLD)
    w.part = "clock"; c = np.array([850.0, 60.0, 60.0]); n = W.unit(np.array([-0.88, 0, 0.47])); s = W.unit(np.cross(UP, n)); w.ring(c, n, 104, 24, 26, 20, GOLD); w.rod([c + n * 14, c + n * 14 + UP * 62], 12, 10, 62, RUBY, normal=n); w.rod([c + n * 14, c + n * 14 - s * 30 + UP * 26], 14, 10, 40, RUBY, normal=n)
    for q in range(12):
        a = q * math.pi / 6; w.plate(c + n * 8 + (s * math.sin(a) + UP * math.cos(a)) * 74, n, s * math.sin(a) + UP * math.cos(a), (10, 9, 16), JADE)
    for i in (-1, 1):
        for j in (-1, 1):
            w.plate(c + s * 40 * i + UP * 40 * j, n, UP, (76, 10, 76), W.BLUE)
    for m in range(5):
        for i in (-1, 1):
            w.plate(c - UP * (164 + 88 * m) + s * 46 * i, n, UP, (88, 16, 84), GOLD if m % 2 else JADE)
    w.part = "coal scuttle"; c = np.array([-690.0, -510.0, 330.0])
    for m, r in enumerate((56, 66, 72)):
        w.ring(c + UP * (42 * m - 50), UP, r, 39, 16, 13, JADE)
    for q in range(5):
        a = 1.257 * q; orb(w, c + np.array([math.cos(a) * 32, 66, math.sin(a) * 32]), 23, 7, RUBY, 9)
    w.part = "fire irons"; c = np.array([700.0, GROUND + 26, 330.0])
    for m in range(3):
        x = c + X * (46 * m - 46); w.rod([x + UP * y for y in np.linspace(0, 250, 5)], 13, 13, 60, GOLD, normal=Z); orb(w, x + UP * 272, 14, 6, RUBY, 7)
        if m == 1:
            w.plate(x + UP * 20 + Z * 16, Z, UP, (52, 11, 70), JADE)
    w.part = "rug"
    for i in range(-3, 4):
        for j in range(2):
            w.plate(np.array([78.0 * i - 60, GROUND + 20, 640.0 - 78 * j]), UP, X, (74, 12, 74), GOLD if (i + j) % 2 else RUBY)
    w.part = "floor of boards"
    for i in range(-14, 15):
        for j in range(8):
            z = 760 - 216.0 * j + (108 if i % 2 else 0); p = np.array([70.0 * i, GROUND, z])
            if np.linalg.norm(p) < 1040 and z < 800:
                w.plate(p, UP, Z, (65, 14, 210), JADE if (i + 2 * j) % 5 == 0 else W.BLUE)


def build(w):
    grate(w)
    parlour(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "flame", "log on the fire", "round grate", "carrot for a nose", "coal eye and mouth", "snowman", "button", "scarf", "twig arm", "hat on his knees", "arm chair", "cup of tea", "steam of the tea", "maid with a tray", "cap of the maid", "tray", "tea pot", "puddle", "dog at the puddle", "picture of a mountain", "clock", "coal scuttle", "fire irons", "rug", "floor of boards")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Nodding", "membrane": "Goldenallover", "cytoplasm": ("Tenpastten", "rays"), "sky": "Smoke"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Penguin", "element": "Mass", "count": 3},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
