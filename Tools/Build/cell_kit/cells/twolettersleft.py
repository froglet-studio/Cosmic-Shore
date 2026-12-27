"""The big glass house at the botanic gardens, which has its own post round."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "twolettersleft"
SEED = 5574
NAME = "He Has Got Two Letters Left"
DESCRIPTION = "The post has got to be delivered whatever the weather is like. It says so on his bag. He does the ice rink, and the fishmonger, and the north side of the hill, and he has never been late. This is his first day doing the gardens. The core is the biggest orange in the world, and it has got its own number and gets a good many cards. He came in by the far door at five past nine, and he was six foot two. There is one for the pineapples, and one for the lady who does the ferns. He has borrowed a parasol. The parrots are fanning. Somebody has gone to find a bucket, in the kindest possible way. If you look at the path, you can see exactly where he has been, and how big he was when he was there. He is four foot now. He says that it is only round the corner. He has got his hat right down over his eyes, but that is not on purpose."
ORIGIN = {
    "maker": "the postman",
    "today": "who was six foot two when he came in",
    "needs": "an orange with a stalk and leaves, a snowman with a carrot, coal buttons, a peaked cap, a post bag, letters and a parasol, puddles along a path, palms with rings and long leaves, parrots with fans, pineapples with crowns, a glass roof with iron ribs, a lady with a bucket and a thermometer",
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


def orange(w):
    w.part = "leaf of the orange"
    for a in (0.5, 2.5, 4.4):
        d = np.array([math.cos(a), 0, math.sin(a)]); w.rod([UP * 500 + d * 30, UP * 545 + d * 110, UP * 540 + d * 200, UP * 500 + d * 280], 96, 14, 86, JADE, normal=UP, taper=lambda t: 0.35 + 1.2 * math.sin(math.pi * min(1, t + 0.12)))
    w.part = "stalk of the orange"; w.rod([UP * y for y in (500, 570, 640)], 40, 40, 68, JADE, normal=Z); w.part = "orange"
    for i in range(210):
        y = 1 - 2 * (i + 0.5) / 210; a = 2.39996 * i; R = math.sqrt(1 - y * y); d = np.array([math.cos(a) * R, y, math.sin(a) * R])
        if y < 0.985:
            w.plate(d * 482, d, W.unit(np.cross(d, UP) + X * 0.001), (92, 16, 92), GOLD)


def snowman(w):
    b = np.array([235.0, GROUND + 26, 590.0]); f = W.unit(np.array([-0.38, 0.0, 0.92])); s = W.unit(np.cross(UP, f)); g = W.unit(f + UP * 0.52); u = np.cross(s, g); u = u if u[1] > 0 else -u; h = b + UP * 300; w.part = "carrot"; w.rod([h + g * 80, h + g * 122, h + g * 160 - UP * 12], 30, 30, 42, GOLD, normal=u, taper=lambda t: 1.15 - 0.8 * t); w.part = "coal"
    for e in (-1, 1):
        w.plate(h + g * 82 + s * 33 * e + u * 26, g, u, (24, 14, 24), RUBY)
    for q in range(5):
        a = 0.45 * (q - 2); w.plate(h + g * 78 + s * 46 * math.sin(a) - u * (20 + 20 * math.cos(a)), g, u, (13, 11, 13), RUBY)
    for m in range(3):
        w.plate(b + UP * (170 - 46 * m) + f * (84 + 14 * m), f, UP, (17, 14, 17), RUBY)
    w.part = "cap of the postman"; k = h + u * 76 - g * 16; w.ring(k, u, 58, 30, 20, 13, JADE); w.plate(k + u * 20, u, s, (66, 13, 66), JADE); w.plate(k + g * 78 - u * 12, W.unit(u + g * 0.2), s, (34, 10, 84), RUBY); w.part = "snowman"
    for m, y in enumerate((-46, -10, 28)):
        w.ring(h + u * y, u, (54, 70, 62)[m], 37, 18, (11, 13, 12)[m], W.BLUE)
    w.plate(h + g * 72 - u * 10, g, u, (96, 9, 100), W.BLUE)
    for m in range(6):
        w.ring(b + UP * (196 - 36 * m), UP, (60, 82, 92, 92, 100, 128)[m], 35, 20, 14, W.BLUE)
    w.part = "strap of the bag"; w.rod([b + UP * 204 + s * 66 + f * 34, b + UP * 150 + f * 96 + s * 20, b + UP * 104 + f * 98 - s * 44, b + UP * 70 + f * 60 - s * 104], 22, 10, 50, GOLD, normal=f); w.part = "post bag"; c = b + UP * 58 - s * 142 + f * 40; w.plate(c, f, UP, (92, 34, 84), RUBY); w.plate(c + UP * 28 + f * 22, f, s, (30, 10, 96), GOLD); w.part = "letter"
    g = b + UP * 190 - s * 172 + f * 40
    for q in (0, 1):
        c = g + s * (12 - 62 * q) + UP * (18 - 22 * q); n = W.unit(f + s * 0.1); w.plate(c, n, W.unit(UP + s * 0.2), (76, 9, 54), W.BLUE); w.plate(c + n * 12 + UP * 12 - s * 22, n, UP, (15, 8, 17), RUBY if q else GOLD)
    w.part = "arm of twigs"; w.rod([b + UP * 186 - s * 74, b + UP * 176 - s * 126 + f * 20, g - UP * 36 + s * 10], 13, 13, 50, GOLD, normal=f); w.rod([b + UP * 186 + s * 76, b + UP * 196 + s * 128, b + UP * 250 + s * 158], 13, 13, 54, GOLD, normal=f); w.part = "parasol"; p = b + s * 162; w.rod([p + UP * y for y in (262, 330, 400)], 12, 12, 72, GOLD, normal=Z); t = p + UP * 420 - s * 10
    for m, (r, y) in enumerate(((24, 12), (62, 0), (98, -20))):
        n = 12
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; d = np.array([math.cos(a), 0, math.sin(a)]); w.plate(t + d * r + UP * y, W.unit(UP + d * (0.1 + 0.2 * m)), d, (2 * math.pi * r / n - 4, 11, 36), RUBY if q % 2 else W.BLUE)


def palm(w, x, z, H, k, t):
    c = np.array([x, GROUND, z]); w.part = "trunk of a palm"; n = int(H / 62)
    for m in range(n):
        q = m / n; w.ring(c + UP * (30 + 62 * m) + X * 40 * q * q * (-1 if x > 0 else 1), UP, (46 - 14 * q) * k, 54, 18, 9, GOLD if m % 2 else RUBY)
    T = c + UP * (H + 10) + X * 40 * (-1 if x > 0 else 1); w.part = "leaf of a palm"
    for q in range(9):
        a = 2 * math.pi * q / 9 + x; d = np.array([math.cos(a), 0, math.sin(a)]); L = 250 * k; P = [T + d * L * v + UP * (90 * k * math.sin(math.pi * v * 0.85) - 150 * k * v * v) for v in np.linspace(0.08, 1, 7)]
        if max(np.linalg.norm(p) for p in P) > 1060:
            P = [p for p in P if np.linalg.norm(p) < 1060]
        if len(P) < 3:
            continue
        w.rod(P, 60 * k, 11, 44 * k, t, normal=UP, taper=lambda v: 0.5 + 1.0 * math.sin(math.pi * min(1, v * 0.9 + 0.1)))


def parrot(w, c, f, k, t):
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); h = c + UP * 118 * k; w.part = "parrot"
    for e in (-1, 1):
        w.ring(h + (f * 30 + s * 22 * e + UP * 8) * k, W.unit(f + s * 0.6 * e), 12 * k, 11, 9, 8, W.BLUE); w.plate(h + (f * 36 + s * 26 * e + UP * 8) * k, W.unit(f + s * 0.6 * e), UP, (9, 9, 10), RUBY if t != RUBY else JADE)
    w.rod([h + (f * 36 - UP * 2) * k, h + (f * 58 - UP * 14) * k, h + (f * 58 - UP * 36) * k], 24 * k, 20 * k, 26 * k, GOLD if t != GOLD else W.BLUE, normal=s, taper=lambda v: 1.15 - 0.7 * v); orb(w, h, 36 * k, 14, t, 9)
    for m in range(3):
        w.ring(c + UP * (70 - 34 * m) * k, UP, (42, 44, 30)[m] * k, 32 * k, 14, 10, t if m != 1 else W.BLUE)
    for m in range(4):
        w.plate(c - UP * (32 + 40 * m) * k - f * (24 + 6 * m) * k, f, UP, ((34 - 4 * m) * k, 11, 38 * k), (JADE if t != JADE else GOLD) if m % 2 else t)
    w.part = "fan"; g = c + (s * 92 + UP * 60 + f * 30) * k; w.rod([c + (s * 44 + UP * 60) * k, g], 22 * k, 13, 40 * k, t, normal=f)
    for q in range(5):
        a = 0.42 * (q - 2) + 0.5; d = UP * math.cos(a) + s * math.sin(a); w.plate(g + d * 58 * k, f, d, (30 * k, 9, 76 * k), GOLD if q % 2 else W.BLUE)


def garden(w):
    snowman(w); w.part = "puddle on the path"
    for q, (x, z, r) in enumerate(((60.0, 740.0, 34), (400.0, 440.0, 46), (500.0, 320.0, 54), (560.0, 200.0, 64), (590.0, 0.0, 74))):
        for v in range(7):
            a = 1.047 * v; w.plate(np.array([x + r * math.cos(a) * (v > 0), GROUND + 20, z + r * 0.8 * math.sin(a) * (v > 0)]), UP, W.unit(np.array([math.cos(a), 0, math.sin(a)])), (r * 0.86, 10, r * 0.86), W.BLUE)
    palm(w, 760.0, 330.0, 700, 1.0, JADE); palm(w, -760.0, 330.0, 760, 1.0, JADE); palm(w, 800.0, -120.0, 820, 1.05, JADE); palm(w, -800.0, -120.0, 700, 1.05, JADE); palm(w, 640.0, -520.0, 860, 1.0, JADE); palm(w, -640.0, -520.0, 860, 1.0, JADE)
    w.part = "perch"
    for x, y, z in ((-430.0, 250.0, 560.0), (520.0, 300.0, 470.0), (-640.0, -20.0, 520.0)):
        w.rod([np.array([x + v, y - 6, z]) for v in (-90, -30, 30, 90)], 14, 14, 58, GOLD, normal=UP)
    parrot(w, np.array([-430.0, 262.0, 566.0]), (0.4, -0.1, 0.9), 1.0, RUBY); parrot(w, np.array([520.0, 312.0, 476.0]), (-0.5, -0.1, 0.8), 1.05, JADE); parrot(w, np.array([-640.0, -8.0, 526.0]), (0.5, 0, 0.8), 1.0, GOLD); w.part = "pineapple"
    for x, z, k in ((-300.0, 680.0, 0.95), (-470.0, 600.0, 1.2), (-90.0, 740.0, 0.7)):
        c = np.array([x, GROUND + 26, z])
        for m in range(5):
            w.ring(c + UP * (24 + 38 * m) * k, UP, (52, 64, 66, 58, 42)[m] * k, 35 * k, 19, 9, GOLD if m % 2 else RUBY)
        for r, y, n in ((40, 214, 7), (18, 254, 5)):
            for q in range(n):
                a = 2 * math.pi * q / n; d = np.array([math.cos(a), 0, math.sin(a)]); w.plate(c + (UP * y + d * r) * k, W.unit(d - UP * 0.4), W.unit(UP + d * 0.7), (24 * k, 11, 84 * k), JADE)
    w.part = "lady with a bucket"; h = np.array([-520.0, -240.0, 330.0]); f = W.unit(np.array([0.6, 0, 0.8])); s = W.unit(np.cross(UP, f))
    for e in (-1, 1):
        w.plate(h + f * 50 + s * 18 * e + UP * 8, f, UP, (12, 10, 14), RUBY)
    orb(w, h, 46, 18, GOLD, 10); w.ring(h + UP * 40, UP, 88, 10, 40, 16, W.BLUE); w.ring(h + UP * 60, UP, 42, 30, 16, 11, W.BLUE)
    for m in range(8):
        w.ring(h - UP * (68 + 38 * m), UP, (46, 56, 56, 60, 66, 72, 78, 84)[m], 35, 15, 13, RUBY if m > 2 else W.BLUE)
    w.part = "bucket"; c = h - UP * 214 + s * 128 + f * 20
    for m in range(3):
        w.ring(c + UP * (30 * m), UP, 38 + 8 * m, 28, 13, 11, JADE if m != 2 else GOLD)
    w.rod([h - UP * 74 + s * 58, h - UP * 116 + s * 104 + f * 10, c + UP * 92], 24, 22, 46, W.BLUE, normal=f); w.part = "thermometer"; c = np.array([420.0, 60.0, 640.0]); w.rod([c + UP * v for v in (-20, 50, 120, 190)], 26, 13, 68, W.BLUE, normal=Z); w.rod([c + UP * v + Z * 15 for v in (-20, 50, 120, 180)], 12, 8, 66, RUBY, normal=Z); w.ring(c - UP * 78, Z, 20, 18, 26, 10, RUBY); w.part = "iron rib of the roof"
    for z in (480.0, 240.0, 0.0, -240.0, -480.0):
        R = min(960.0, math.sqrt(1040.0 ** 2 - z * z)); P = [np.array([R * math.cos(a), R * math.sin(a) * 0.98, z]) for a in np.linspace(-0.45, math.pi + 0.45, 32)]; w.rod(P, 26, 20, 100, W.BLUE, normal=Z)
    w.part = "glass of the roof"
    for j, z in enumerate((360.0, 120.0, -120.0, -360.0)):
        R = min(965.0, math.sqrt(1035.0 ** 2 - z * z)) - 10
        for q in range(15):
            a = -0.35 + (math.pi + 0.7) * (q + 0.5) / 15; d = np.array([math.cos(a), math.sin(a), 0])
            if (q + j) % 2 == 0:
                w.plate(d * R + Z * z, d, Z, (2 * math.pi * R / 37, 9, 196), JADE if q % 4 else RUBY)
    w.part = "path"
    for i in range(-7, 8):
        for j in range(13):
            p = np.array([i * 122.0, GROUND, 800.0 - 122 * j])
            if np.linalg.norm(p) < 1052:
                w.plate(p, UP, X, (116, 14, 116), RUBY if (i + j) % 2 else GOLD if abs(i) > 5 else JADE)


def build(w):
    orange(w)
    garden(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "leaf of the orange", "stalk of the orange", "orange", "carrot", "coal", "cap of the postman", "snowman", "strap of the bag", "post bag", "letter", "arm of twigs", "parasol", "puddle on the path", "trunk of a palm", "leaf of a palm", "perch", "parrot", "fan", "pineapple", "lady with a bucket", "bucket", "thermometer", "iron rib of the roof", "glass of the roof", "path")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Firs", "membrane": "Postroom", "cytoplasm": ("Envelope", "braid"), "sky": "Shafts"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Macaw", "element": "Mass", "count": 4},
    {"species": "Dragonfly", "element": "Time", "count": 4},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Cicada", "element": "Space", "count": 4},
]
HIVES = []
