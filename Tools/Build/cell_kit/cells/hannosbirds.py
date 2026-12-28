"""The top of a tall house in Carthage, by the round harbour, on the morning that he opened the cage."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "hannosbirds"
SEED = 5333
NAME = "They Remembered It for About a Day"
DESCRIPTION = "There was a man called Hanno who would have liked to be a god. He had looked into it, and it seemed to be mostly a matter of who said so. So he bought a great many birds that could learn to talk, and kept them in the dark where they could not hear anybody else, and every day he said the same thing to them, until they could all say it. Hanno is a god. Then one morning he carried the cage up on to the roof, and opened the door. They went off in all directions, to Africa and to Spain and over the sea, and he sat down to wait for the news to come round. The birds were very pleased to be out. They said it to each other once or twice. Then one of them heard another bird, a proper one, in a tree, and tried that instead, and it was much nicer. After that there was nobody in the world who said it, apart from Hanno. The core is the cage. One of them has come back, and it would like some seed."
ORIGIN = {
    "maker": "a man who had looked into being a god",
    "today": "if you let them go then they will say what they like",
    "needs": "a great round cage of golden bars with its door wide open, hundreds of birds going out of it in a long curl and off over the sea, a flat roof with a man on it who has his hand behind his ear, words coming out of the first birds and only notes out of the last ones, a round harbour with an island in it and long ships in their sheds, towers and flat white houses going up the hill, a market with jars, an elephant carrying a carpet, a statue that has been started, with only the feet so far, a woman hanging out purple cloth, a cat, palm trees, sails, and one bird sitting on the cage door",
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

FL = -590.0


def folk(w, c, fwd, coat_, k=1.0, *a, **b):
    """Somebody of ordinary height, a hundred and thirty tall, beside the things of these scenes."""
    return man(w, c, fwd, coat_, 0.44 * k, *a, **b)
def cage(w):
    w.part = "golden bar of the cage"; n = 26
    for i in range(n):
        a = math.tau * (i + 0.5) / n; door = abs(a - math.pi / 2) < 0.42; P = []
        for q in range(15):
            y = -1.32 + 2.70 * q / 14; P.append(on_(a, 500 * math.sin(y), 500 * math.cos(y)))
        for A, B in zip(P[:-1], P[1:]):
            m = (A + B) / 2
            if door and -210 < m[1] < 190:
                continue
            w.plate(m, W.unit(m), W.unit(B - A), (17, 17, np.linalg.norm(B - A) * 0.96), GOLD)
    w.part = "hoop of the cage"
    for y in (-330, -215, 0, 215, 350):
        R = math.sqrt(520 ** 2 - y * y); m = int(R * math.tau / 62)
        for i in range(m):
            a = math.tau * (i + 0.5) / m
            if y == 0 and abs(a - math.pi / 2) < 0.44:
                continue
            w.plate(on_(a, y, R), on_(a, 0, 1), on_(a + 1.57, 0, 1), (24, 13, 60), RUBY if abs(y) == 215 else GOLD)
    w.part = "floor of the cage"
    for i in range(90):
        t = math.sqrt((i + 0.5) / 90); a = 2.399963 * i; w.plate(on_(a, -470 + 14 * t, 300 * t), UP, on_(a, 0, 1), (50, 14, 50), W.BLUE)
    w.ring(UP * -440, UP, 330, 60, 24, 34, RUBY); w.part = "ring on the top"; w.ring(UP * 560, Z, 56, 22, 18, 16, GOLD); w.plate(UP * 500, UP, X, (110, 26, 110), RUBY)
    w.part = "dark of the cage"; n = 420
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)])
        if d[2] > 0.15 and abs(d[1]) < 0.9:
            continue
        w.plate(d * 462, d, W.unit(np.cross(UP, d) + 0.001 * X), (30, 9, 40), W.BLUE)
    w.part = "cage door"; h = on_(math.pi / 2 - 0.44, 0, 520); g = W.unit(np.array([0.62, 0, 0.78]))
    for q in range(5):
        w.plate(h + g * (22 + 48 * q), np.cross(g, UP), UP, (15, 15, 380), GOLD)
    for y in (-196, 0, 196):
        w.plate(h + g * 118 + UP * y, np.cross(g, UP), g, (22, 18, 236), RUBY)


def bird(w, c, f, k, T, flap, up=UP):
    s = W.unit(np.cross(up, f)); u = np.cross(f, s); w.part = "bird"
    w.plate(c, u, f, (26 * k, 24 * k, 58 * k), T); w.plate(c + f * 38 * k + u * 9 * k, u, f, (24 * k, 24 * k, 26 * k), T if T != W.BLUE else GOLD); w.plate(c + f * 57 * k + u * 5 * k, s, W.unit(f - u * 0.7), (12 * k, 9 * k, 18 * k), GOLD if T != GOLD else RUBY); w.plate(c - f * 60 * k, u, f, (17 * k, 6 * k, 62 * k), JADE if T != JADE else RUBY)
    for e in (-1, 1):
        v = W.unit(s * e + u * flap); w.plate(c + s * 13 * e * k + v * 32 * k, W.unit(np.cross(f, v)), v, (42 * k, 6 * k, 50 * k), T); w.plate(c + s * 13 * e * k + v * 80 * k - f * 11 * k, W.unit(np.cross(f, v)), W.unit(v - f * 0.4), (30 * k, 5 * k, 50 * k), W.BLUE if T != W.BLUE else JADE)


def birds(w):
    n = 74; r = np.random.default_rng(49); B = []
    for i in range(n):
        t = i / (n - 1); a = math.pi / 2 - 0.10 - 7.2 * t ** 0.9; R = 600 + 330 * t ** 0.6; y = -40 + 760 * t - 80 * math.sin(5 * t); R = min(R, math.sqrt(1090 ** 2 - y * y)); c = on_(a, y, R) + r.normal(size=3) * 26; B.append((c, a, t))
    for i, (c, a, t) in enumerate(B):
        if np.linalg.norm(c) < 590 or (t < 0.12 and abs(c[0]) < 120 and abs(c[1]) < 60 and i % 2):
            continue
        f = W.unit(on_(a - 1.57, 0.25, 1) + 0.15 * r.normal(size=3)); bird(w, c, f, 0.86 + 0.2 * (i % 3), (JADE, RUBY, GOLD)[i % 3], (0.7, 0.1, -0.5, 0.3)[i % 4])
    f = W.unit(np.array([0.3, 0, 1.0])); bird(w, on_(math.pi / 2 - 0.44, 224, 520) + W.unit(np.array([0.62, 0, 0.78])) * 100, f, 1.0, JADE, -1.6)
    w.part = "words in the air"
    for a, y, R, t in ((0.60, 330, 800, "HANNO"), (0.60, 246, 830, "IS A"), (0.60, 162, 850, "GOD")):
        c = on_(a, y, R); f = W.unit(np.array([0, 60, 1160.0]) - c); write_(w, t, c, f, UP, 9.6, 8, GOLD)
    w.part = "note instead of the words"
    for q in range(16):
        a = 2.2 + 0.46 * q; y = 40 + 40 * q; R = min(850, math.sqrt(1050 ** 2 - y * y)); c = on_(a, y, R)
        if math.sin(a) > 0.7 and y < 420:
            continue
        f = on_(a, 0, -1); s = np.cross(f, UP); T = (GOLD, JADE)[q % 2]; w.plate(c, f, W.unit(s + UP * 0.35), (25, 13, 34), T); w.plate(c + s * 15 + UP * 40, f, UP, (6, 9, 70), T); w.plate(c + s * 27 + UP * 64, f, W.unit(s - UP * 0.8), (12, 8, 30), T)


def ship(w, c, g, k, T):
    s = np.cross(UP, g); w.part = "long ship"
    for q in range(6):
        h = (12, 26, 32, 32, 26, 12)[q] * k
        for e in (-1, 1):
            w.plate(c + g * (-80 + 32 * q) * k + s * h * 0.6 * e + UP * (14 + 7 * abs(q - 2.5)) * k, W.unit(s * e - UP * 0.5), g, (24 * k, 7, 31 * k), T)
    w.plate(c + UP * 60 * k, s, UP, (7, 7, 90 * k), GOLD); w.plate(c + UP * 74 * k + g * 4, g, s, (50 * k, 5, 84 * k), W.BLUE if T == RUBY else RUBY)
    for e in (-1, 1):
        for q in range(4):
            w.plate(c + g * (-40 + 27 * q) * k + s * 44 * e * k + UP * 6 * k, UP, W.unit(s * e - UP * 0.25), (4, 4, 46 * k), GOLD)


def harbour(w):
    r = np.random.default_rng(50); C = np.array([0.0, FL, 0.0])
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 80.0 * i + 40 * (j % 2), 80.0 * j; R = math.hypot(x, z)
            if R > 890:
                continue
            roof = z > 560
            if roof:
                w.part = "flat roof of the tall house"; w.plate(np.array([x, FL - 12, z]), UP, X, (77, 14, 77), W.BLUE if (i + 2 * j) % 7 else GOLD)
            else:
                w.part = "water of the harbour"; w.plate(np.array([x, FL - 62 + 6 * math.sin(x / 50 + z / 70), z]), W.unit(UP + 0.05 * r.normal(size=3)), X, (74, 9, 77), JADE if (i + j * 2) % 3 else W.BLUE)
    w.part = "edge of the roof"
    for q in range(17):
        x = -680 + 85 * q
        if x * x + 545 ** 2 < 880 ** 2:
            w.plate(np.array([x, FL + 18, 530.0]), Z, X, (40, 24, 80), W.BLUE)
    w.part = "shed for a ship"
    for i in range(34):
        a = math.tau * (i + 0.5) / 34
        if math.sin(a) > 0.52:
            continue
        s = on_(a + 1.57, 0, 1); w.plate(on_(a, FL + 24, 800) + s * 72, s, UP, (110, 20, 150), W.BLUE); w.plate(on_(a, FL + 118, 800), UP, s, (116, 17, 148), GOLD if i % 2 else W.BLUE)
        if i % 3 == 0:
            ship(w, on_(a, FL - 40, 700), on_(a, 0, 1), 0.9, RUBY)
    w.part = "white house on the hill"
    for i in range(40):
        a = math.tau * (i * 0.618 % 1); lev = i % 3; R = 930 + 24 * lev; h = 100 + 50 * ((i * 7) % 3)
        if math.sin(a) > 0.66:
            continue
        p = on_(a, FL + 170 + 92 * lev + h / 2, R)
        if np.linalg.norm(p) > 1090:
            continue
        w.plate(p, on_(a, 0, 1), UP, (92, 56, h), W.BLUE); w.plate(p - on_(a, 0, 31) + UP * 10, on_(a, 0, 1), UP, (20, 6, 30), RUBY if i % 2 else JADE); w.plate(p + UP * (h / 2 + 6), UP, on_(a, 0, 1), (64, 11, 100), GOLD if i % 4 == 0 else W.BLUE)
    w.part = "palm tree"
    for a, R in ((0.62, 700), (2.52, 700), (0.24, 900), (2.94, 900), (4.0, 890), (5.4, 890)):
        b = on_(a, FL, R); w.rod([b, b + UP * 90 + X * 8, b + UP * 190 + X * 26], 19, 19, 40, RUBY, normal=Z); t = b + UP * 196 + X * 27
        for q in range(8):
            o = on_(math.tau * q / 8, 0, 1); w.plate(t + o * 42 + UP * 8, W.unit(UP + o * 0.2), o, (26, 6, 76), JADE); w.plate(t + o * 104 - UP * 16, W.unit(UP + o * 0.9), W.unit(o - UP * 0.8), (21, 6, 58), JADE)


def everybody(w):
    w.part = "Hanno with his hand behind his ear"; c = np.array([-120.0, FL + 2, 690.0]); f = W.unit(np.array([0.9, 0, 0.35])); s = np.cross(UP, f); folk(w, c, f, RUBY, 1.45, GOLD, ((0.15, 1.35), (0.5, 0.3)), RUBY); w.ring(c + UP * 40, UP, 38, 78, 9, 12, RUBY); w.ring(c + UP * 212, UP, 26, 15, 8, 11, GOLD)
    for q in range(3):
        w.plate(c + UP * (146 - 16 * q) + f * 34, f, UP, (24 - 5 * q, 13, 17), W.BLUE)
    w.part = "chair he is going to wait in"; b = c - f * 96 - Z * 20; w.plate(b + UP * 46, UP, f, (72, 14, 72), GOLD); w.plate(b + UP * 104 - f * 32, f, UP, (72, 12, 112), GOLD)
    for x in (-28, 28):
        for e in (-1, 1):
            w.plate(b + f * x + s * 28 * e + UP * 20, f, UP, (11, 11, 38), GOLD)
    w.part = "statue that has been started"; c = np.array([330.0, FL, 730.0]); w.plate(c + UP * 34, UP, X, (130, 66, 170), W.BLUE); w.plate(c + UP * 74, UP, X, (146, 13, 186), GOLD)
    for e in (-1, 1):
        w.plate(c + X * 42 * e + UP * 96 + Z * 12, UP, Z, (46, 30, 92), W.BLUE); w.plate(c + X * 42 * e + UP * 140 - Z * 16, Z, UP, (44, 44, 60), W.BLUE)
        for q in range(4):
            w.plate(c + X * (42 * e - 16 + 11 * q) + UP * 92 + Z * 62, Z, UP, (9, 9, 20), GOLD)
    w.part = "man with a chisel"; folk(w, c - X * 128 + Z * 40, W.unit(np.array([1.0, 0, -0.2])), JADE, 1.0, GOLD, ((0.8, 0.5), (0.7, 0.9)), W.BLUE); w.plate(c - X * 62 + Z * 28 + UP * 112, UP, X, (8, 8, 36), RUBY)
    w.part = "elephant carrying a carpet"; c = np.array([-400.0, FL + 2, 680.0]); f = W.unit(np.array([0.5, 0, 0.8])); s = np.cross(UP, f)
    for i in range(46):
        y = 1 - 2 * (i + 0.5) / 46; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), q * math.sin(t), y]); w.plate(c + UP * 122 + f * 92 * d[2] + UP * 60 * d[1] + s * 54 * d[0], W.unit(f * d[2] * 0.6 + UP * d[1] + s * d[0]), f, (36, 11, 40), W.BLUE)
    for x in (-54, 54):
        for e in (-1, 1):
            w.ring(c + f * x + s * 30 * e + UP * 34, UP, 19, 68, 10, 8, W.BLUE)
    h = c + f * 122 + UP * 150; w.plate(h, f, UP, (72, 60, 78), W.BLUE); w.rod([h + f * 36 - UP * 20, h + f * 60 - UP * 70, h + f * 66 - UP * 120, h + f * 88 - UP * 134], 25, 23, 34, W.BLUE, normal=s)
    for e in (-1, 1):
        w.plate(h + s * 66 * e - f * 8, W.unit(f + s * 0.3 * e), UP, (66, 8, 88), JADE); w.plate(h + f * 46 + s * 24 * e - UP * 34, s, W.unit(f - UP * 0.5), (10, 10, 48), GOLD); w.plate(h + f * 31 + s * 25 * e + UP * 12, f, UP, (10, 8, 10), RUBY)
    for q in range(3):
        w.plate(c + UP * (190 + 15 * q) - f * 4, UP, s, (84 - 8 * q, 13, 124 - 12 * q), (RUBY, GOLD, RUBY)[q])
    w.part = "jar"
    for q in range(7):
        c = np.array([110.0 + 44 * (q % 4), FL, 830.0 + 40 * (q // 4)]); k = 0.8 + 0.2 * (q % 3)
        for y, R in ((16, 12), (38, 22), (60, 18), (78, 9)):
            w.ring(c + UP * y * k, UP, R * k, 21 * k, 8, 8, GOLD if q % 2 else JADE)
    w.part = "woman hanging out purple cloth"; a = np.array([420.0, FL + 160, 590.0]); b = np.array([610.0, FL + 160, 440.0]); g = W.unit(b - a); w.rod([a, b], 6, 6, 60, W.BLUE, normal=UP)
    for p in (a, b):
        w.plate(p - UP * 80, Z, UP, (12, 12, 160), GOLD)
    for q in range(4):
        for y in range(3):
            w.plate(a + g * (34 + 56 * q) - UP * (26 + 40 * y) + np.cross(g, UP) * 5 * math.sin(2 * q + y), np.cross(g, UP), UP, (48, 5, 39), RUBY)
    folk(w, a - g * 50 - UP * 158, g, JADE, 1.0, GOLD, ((0.6, 1.2), (0.6, 1.2)), JADE)
    w.part = "cat on the roof"; c = np.array([20.0, FL + 2, 830.0]); f = W.unit(np.array([0.3, 0.0, -1.0])); s = np.cross(UP, f); w.plate(c + UP * 28, W.unit(f + UP * 0.3), UP, (32, 30, 54), RUBY); w.plate(c + UP * 68 + f * 5, W.unit(f - UP * 0.5), UP, (30, 26, 27), RUBY); w.rod([c - f * 18 + UP * 7, c - f * 42 + UP * 7, c - f * 50 + UP * 32], 10, 10, 26, RUBY, normal=s)
    for e in (-1, 1):
        w.plate(c + UP * 88 + s * 10 * e, f, UP, (11, 7, 14), RUBY)


def build(w):
    cage(w)
    birds(w)
    everybody(w)
    harbour(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "golden bar of the cage", "hoop of the cage", "floor of the cage", "ring on the top", "dark of the cage", "cage door", "bird", "words in the air", "note instead of the words", "long ship", "flat roof of the tall house", "water of the harbour", "edge of the roof", "shed for a ship", "white house on the hill", "palm tree", "Hanno with his hand behind his ear", "chair he is going to wait in", "statue that has been started", "man with a chisel", "elephant carrying a carpet", "jar", "woman hanging out purple cloth", "cat on the roof")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Balloons", "membrane": "Mobiles", "cytoplasm": ("Goodcatch", "rays"), "sky": "Everythingup"}
FLORA = [
    {"species": "FanPalm", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Papyrus", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.55},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Protea", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Cacatua", "element": "Mass", "count": 3},
    {"species": "Agapornis", "element": "Time", "count": 3},
    {"species": "Macaw", "element": "Charge", "count": 4},
    {"species": "Phoenicopterus", "element": "Space", "count": 3},
]
HIVES = []
