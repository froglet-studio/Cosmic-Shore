"""The end of the village, where the hill used to be."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "bitwarm"
SEED = 5588
NAME = "He Only Said It Was a Bit Warm"
DESCRIPTION = "The dragon has got a cold. The core is the hot water bottle, which is the boiler from the laundry with a cover that the whole village knitted. They have given him eleven blankets, sewn together. They have put a ladder against him, and the smith has gone up it with a mustard plaster on a broom. There is a thermometer in his mouth, and he has been told not to talk and not to breathe out. The vicar has brought a handkerchief. It is the mainsail of a fishing boat. Everybody else is behind a door. He is very sorry about the bakery. He had only said that it was a bit warm in there, and then he had felt it coming, and he did turn his head. They say it does not matter. They were going to do something about that roof. Now he has shut his eyes, and lifted up his chin, and gone quite still, and the whole street is holding on to something."
ORIGIN = {
    "maker": "the dragon with a cold",
    "today": "who is about to do it again",
    "needs": "a hot water bottle with a neck and a knitted cover, a dragon curled round it with a patched blanket, a red nose, horns, shut eyes, a thermometer and smoke, a ladder, a smith with a plaster on a broom, a vicar with a sail for a handkerchief, houses with doors a little open and eyes in the gap, a bakery with no roof, and a street of stones",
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


def bottle(w):
    w.part = "neck of the hot water bottle"
    for m, r in enumerate((150, 118, 112, 132)):
        w.ring(np.array([0, 500.0 + 44 * m, 0]), UP, r, 40, 20, 18, W.BLUE if m < 3 else RUBY)
    w.ring(np.array([0, 672.0, 0]), UP, 70, 34, 60, 10, GOLD); w.rod([np.array([-70.0, 712, 0]), np.array([-50.0, 768, 0]), np.array([50.0, 768, 0]), np.array([70.0, 712, 0])], 18, 18, 56, GOLD, normal=Z); w.part = "knitted cover"
    for m in range(17):
        v = -1.36 + 0.17 * m; R = 482 * math.cos(v); n = max(6, int(2 * math.pi * R / 74)); n += n % 2
        for q in range(n):
            a = 2 * math.pi * q / n; d = np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)]); t = np.array([-math.sin(a), 0, math.cos(a)]); lean = W.unit(np.array([0, 1, 0]) * 1.0 + t * (0.55 if q % 2 else -0.55)); lean = W.unit(lean - d * float(lean @ d)); w.plate(d * 486, d, lean, (2 * math.pi * R / n * 0.80, 15, 72), (RUBY, W.BLUE, JADE, W.BLUE)[(m // 2) % 4])


def bed(w):
    w.part = "head of the dragon"; h = np.array([-480.0, -235.0, 520.0]); f = W.unit(np.array([0.70, 0.12, 0.70])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); f, s, u = f * 1.36, s * 1.36, u * 1.36
    for e in (-1, 1):
        w.part = "red nose"; w.ring(h + f * 205 + s * 34 * e + u * 14, W.unit(f + s * 0.25 * e), 28, 20, 26, 10, RUBY); w.part = "shut eye"
        for q in range(5):
            a = (q - 2) * 0.42; w.plate(h + f * 82 + s * (66 * e + 34 * math.sin(a)) + u * (66 - 18 * math.cos(a)), W.unit(f + u * 0.7), W.unit(s * math.cos(a) + u * 0.5 * math.sin(a)), (17, 16, 25), W.BLUE)
        w.rod([h + f * 78 + s * 26 * e + u * 104, h + f * 72 + s * 104 * e + u * 86], 15, 15, 42, JADE, normal=f); w.part = "horn"; w.rod(W.resample([h - f * 10 + s * 66 * e + u * 90, h - f * 60 + s * 100 * e + u * 150, h - f * 60 + s * 150 * e + u * 210], 32), 34, 30, 34, W.BLUE, normal=f, taper=lambda t: 1.0 - 0.7 * t); w.part = "ear of the dragon"
        for m in range(3):
            w.plate(h - f * 30 + s * (116 + 26 * m) * e + u * (44 + 8 * m), W.unit(f + u * 0.3), s, (84 - 24 * m, 12, 34), JADE)
    w.part = "thermometer"; q0 = h + f * 150 + s * 78 - u * 48; q1 = q0 + W.unit(f * 0.5 + s * 1.0 + u * 0.15) * 190; w.rod([q0, q1], 24, 20, 48, W.BLUE, normal=f); orb(w, q1 + (q1 - q0) / 190 * 22, 21, 8, RUBY, 9); w.part = "head of the dragon"
    for m, (a, rx, ry, y) in enumerate(((186, 62, 40, 0), (150, 74, 50, 0), (112, 82, 58, 4), (70, 92, 74, 14), (26, 102, 88, 22), (-20, 104, 92, 24), (-66, 92, 84, 20))):
        n = 16
        for q in range(n):
            g = 2 * math.pi * (q + 0.5) / n; d = s * math.cos(g) * rx + u * math.sin(g) * ry; w.plate(h + f * a + u * y + d, W.unit(s * math.cos(g) / rx + u * math.sin(g) / ry), f, (2 * math.pi * (rx + ry) / 2 / n * 1.28, 14, 56), JADE if math.sin(g) > -0.45 else GOLD)
    for q in range(-1, 2):
        w.plate(h + f * 208 + s * 42 * q - u * 16, f, u, (52, 12, 52), RUBY)
    w.part = "smoke from the nose"
    for e in (-1, 1):
        for m in range(4):
            c = h + f * (238 + 14 * m) + s * (52 + 30 * m) * e + UP * (30 + 46 * m); w.ring(c, W.unit(f + UP * 0.2), 12 + 6 * m, 10, 10, 8, GOLD if m < 1 else W.BLUE)
    w.part = "body of the dragon"; P = []
    for q in range(46):
        t = q / 45.0; a = 2.30 + 5.05 * t; R = 690 + 20 * math.sin(math.pi * t); P.append(np.array([R * math.cos(a), -425 + 70 * math.sin(math.pi * t) - 90 * max(0, t - 0.75) * 4 * 0.9, R * math.sin(a)]))
    P[0] = h - f * 120 - UP * 40; P = [P[0]] + [p for p in P[5:]]; Q = W.resample(P, 62)
    for q in range(len(Q) - 1):
        t = q / (len(Q) - 1.0); g = W.unit(Q[q + 1] - Q[q]); r = 72 + 60 * min(1.0, t / 0.18) if t < 0.76 else 132 * (1 - (t - 0.76) / 0.24) + 14; r = max(18, r); c = (Q[q] + Q[q + 1]) / 2; s2 = W.unit(np.cross(UP, g)); u2 = np.cross(g, s2); u2 = u2 if u2[1] > 0 else -u2; n = max(7, int(2 * math.pi * r / 58)); blanket = 0.10 < t < 0.74
        for k in range(n):
            b = 2 * math.pi * (k + 0.5 * (q % 2)) / n; d = s2 * math.cos(b) + u2 * math.sin(b)
            if c[1] + d[1] * r < GROUND + 16:
                continue
            on = blanket and math.sin(b) > -0.15; w.part = "patched blanket" if on else "body of the dragon"; w.plate(c + d * (r + (14 if on else 0)), d, g, (2 * math.pi * r / n - 4, 14, 57), (RUBY, GOLD, W.BLUE)[(q // 2 + k // 2) % 3] if on else JADE if math.sin(b) > -0.5 else GOLD)
        if not blanket and q > 1:
            w.part = "spine of the dragon"; w.plate(c + u2 * (r + 26), s2, u2, (44, 13, 46), RUBY)
    w.part = "ladder"; a0, a1 = np.array([400.0, GROUND + 22, 700.0]), np.array([560.0, -190.0, 380.0]); g = W.unit(a1 - a0); s3 = W.unit(np.cross(g, UP)); n3 = np.cross(s3, g)
    for e in (-1, 1):
        w.rod([a0 + s3 * 42 * e, a1 + s3 * 42 * e + g * 60], 15, 15, 74, GOLD, normal=n3)
    for m in range(1, 8):
        w.plate(a0 + g * 62 * m, n3, s3, (11, 11, 66), W.BLUE)
    w.part = "smith with a plaster"; h = np.array([410.0, -130.0, 600.0]); f = W.unit(np.array([-0.30, 0.12, 0.95])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.ring(h + f * 42 + s * 17 * e + u * 8, f, 14, 9, 8, 10, RUBY); w.plate(h + f * 42 + s * 17 * e + u * 8, f, u, (11, 8, 11), W.BLUE)
    for q in range(-1, 2):
        w.plate(h + f * 44 - u * (22 + 8 * (q == 0)) + s * 20 * q, f, u, (18, 13, 28), RUBY)
    orb(w, h, 38, 15, GOLD, 10); w.ring(h + u * 34 - f * 6, u, 34, 18, 13, 11, W.BLUE)
    for m in range(5):
        w.ring(h - UP * (58 + 33 * m), UP, (42, 58, 60, 58, 52)[m], 31, 16, 13, W.BLUE if m < 2 else RUBY)
    A, B = h - UP * 120 + s * -70 + f * 40, h + UP * 120 + s * 190 + f * -10; w.rod([A, B], 13, 13, 60, GOLD, normal=f)
    for e, p in ((-1, A * 0.85 + B * 0.15), (1, A * 0.55 + B * 0.45)):
        w.rod([h - UP * 78 + s * 58 * e, h - UP * 116 + s * 70 * e + f * 40, p], 23, 21, 40, W.BLUE, normal=f)
    w.part = "mustard plaster"; n = W.unit(f + UP * 0.2)
    for i in (-1, 1):
        for j in (-1, 1):
            w.plate(B + W.unit(B - A) * 40 + s * 36 * i + UP * 36 * j, n, UP, (68, 13, 68), GOLD if i * j > 0 else W.BLUE)
    w.part = "vicar"; h = np.array([110.0, -330.0, 690.0]); f = W.unit(np.array([-0.35, 0.42, 0.84])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.ring(h + f * 42 + s * 17 * e + u * 6, f, 15, 9, 8, 11, JADE); w.plate(h + f * 42 + s * 17 * e + u * 6, f, u, (11, 8, 11), W.BLUE)
    w.ring(h + f * 45 - u * 20, f, 9, 9, 8, 7, RUBY); orb(w, h, 38, 15, GOLD, 10); w.ring(h - UP * 50, UP, 36, 14, 16, 11, W.BLUE)
    for m in range(5):
        w.ring(h - UP * (72 + 34 * m), UP, (54, 58, 60, 64, 68)[m], 32, 16, 13, RUBY)
    w.part = "sail for a handkerchief"; p = np.array([-40.0, -410.0, 715.0]); n = W.unit(np.array([0.05, 0.35, 0.93]))
    for i in range(3):
        for j in range(3):
            w.plate(p + X * (62 * i - 70) + UP * (60 * j - 62) + Z * 10 * (i % 2), n, UP, (58, 10, 56), W.BLUE if (i + j) % 2 == 0 else JADE)
    w.rod([h - UP * 86 - s * 58, h - UP * 112 - s * 76 + f * 40, p + X * 78 + UP * 40], 23, 21, 40, RUBY, normal=f); w.part = "house"
    for q, (a, H) in enumerate(((0.15, 330.0), (-0.45, 400.0), (-1.05, 350.0), (-2.09, 350.0), (-2.69, 420.0), (-3.29, 330.0))):
        c = np.array([955 * math.cos(a), GROUND + 20, 955 * math.sin(a)]) * np.array([0.93, 1, 0.93]); n = W.unit(np.array([-c[0], 0, -c[2]])); s = W.unit(np.cross(UP, n)); bake = q == 5; w.part = "bakery with no roof" if bake else "house"; t = (JADE, W.BLUE, GOLD, W.BLUE, JADE, GOLD)[q]
        for i in range(3):
            for m in range(int(H / 88) + 3):
                y = 60 + 88 * m
                if m >= 5 and not bake:
                    continue
                if bake and m > 4 - i:
                    continue
                if m in (3, 4) and i != 1 and not bake:
                    w.part = "eyes in the gap"
                    if m == 3:
                        for e in (-1, 1):
                            w.ring(c + s * (92 * i - 92 + 17 * e) + UP * (y + 30) + n * 6, n, 12, 10, 8, 8, GOLD if t != GOLD else JADE)
                    w.part = "house"
                    if m == 3:
                        w.plate(c + s * (92 * i - 92) + UP * (y + 34) - n * 14, n, UP, (76, 9, 80), RUBY)
                    continue
                w.plate(c + s * (92 * i - 92) + UP * y, n, UP, (88, 14, 84), t if not (bake and m > 2) else RUBY)
        if not bake:
            w.part = "roof"
            for m in range(4):
                for e in (-1, 1):
                    w.plate(c + UP * (520 + 48 * m) + s * (150 - 42 * m) * e * 0.98 + n * 10, W.unit(UP * 0.7 + s * 0.7 * e), n, (62, 14, 128), RUBY if t != RUBY else W.BLUE)
    w.part = "street of stones"
    for m in range(8):
        R = 120 + 118.0 * m; n2 = int(2 * math.pi * R / 118)
        for q in range(n2):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n2; p = np.array([R * math.cos(a), GROUND, R * math.sin(a)])
            if np.linalg.norm(p) < 1052 and p[2] < 860:
                w.plate(p, UP, np.array([-math.sin(a), 0, math.cos(a)]), (111, 14, 2 * math.pi * R / n2 - 8), W.BLUE if (q + m) % 5 else GOLD)


def build(w):
    bottle(w)
    bed(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "neck of the hot water bottle", "knitted cover", "head of the dragon", "red nose", "shut eye", "horn", "ear of the dragon", "thermometer", "smoke from the nose", "body of the dragon", "patched blanket", "spine of the dragon", "ladder", "smith with a plaster", "mustard plaster", "vicar", "sail for a handkerchief", "house", "eyes in the gap", "bakery with no roof", "roof", "street of stones")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Village", "membrane": "Itwasonlydamp", "cytoplasm": ("Bubbles", "clumps"), "sky": "Hearth"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Gallus", "element": "Space", "count": 3},
]
HIVES = []
