"""The inside of a photocopier, at an office party, at ten past nine."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "photocopier"
SEED = 5436
NAME = "You Can Not Tell Who It Is"
DESCRIPTION = "It is from Accounts. You could tell that by the noise. The core is a face, and it has been pressed down on the glass, and the nose has gone flat and white, and the lips have come open like a snail going up a window. There are the hands as well, one on each side, to hold on. The lamp goes along underneath, all green, and gives everybody a good look. The rollers do not say anything. They have done forty thousand forms today, about parking. They are doing twenty of these, in colour, on both sides. There is a bit of paper in the back that has been jammed since the spring. It has gone into a fan, and it has got used to it. It thinks that this is the best one so far. On Monday they are all going to be on the board, and somebody is going to say, well, you can not tell who it is. It has got her name badge on it."
ORIGIN = {
    "maker": "the jammed one",
    "today": "in the back since the spring",
    "needs": "a face pressed flat on glass with a flat nose, two flat cheeks and an open mouth, two hands with the lines on the palms, a bright bar that goes across from side to side on two rails, a frame with marks like a ruler, big rollers with a belt, a drum, sheets of paper with the same face on that come out at the bottom, a sheet folded like a fan, a name badge, a paper clip, staples, a party hat with a string, a paper cup, wires in bunches, four fat bottles of colour, and a small green light that says all is well",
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
def flat(w, fn, step, k, team, z=0.0):
    """Things pressed against the glass: squares in a sheet that leans on the front of the core."""
    n = int(560 / step)
    for x in range(-n, n + 1):
        for y in range(-n, n + 1):
            p = np.array([x * step, y * step, 0.0])
            if fn(p[0], p[1]):
                r = math.hypot(p[0], p[1]); w.plate(np.array([p[0], p[1], math.sqrt(max(0.0, 548.0 ** 2 - r * r)) * 0.35 + 352 + z]), Z, UP, (step - 2, k, step - 2), team)


def face_(w):
    E = lambda cx, cy, a, b: (lambda x, y: ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 < 1); w.part = "nose gone flat"; flat(w, E(0, 10, 74, 88), 25, 26, W.BLUE, 16)
    for e in (-1, 1):
        w.part = "hole in the nose"; w.plate(np.array([25.0 * e, -34, 566.0]), Z, W.unit(UP + X * 0.4 * e), (20, 16, 30), RUBY); w.part = "eye shut tight"
        for q in range(7):
            t = (q - 3) / 3; w.plate(np.array([165.0 * e + 74 * t, 128 - 26 * t * t, 556.0]), Z, W.unit(X - UP * 0.7 * t), (17, 22, 29), RUBY)
        for q in range(4):
            a = -0.6 + 0.4 * q; w.plate(np.array([165.0 * e + 92 * math.sin(a), 92 - 18 * math.cos(a), 554.0]), Z, W.unit(np.array([math.sin(a), -1.0, 0])), (11, 16, 40), RUBY)
        w.part = "brow"; w.rod([np.array([82.0 * e, 206, 546.0]), np.array([170.0 * e, 246, 540.0]), np.array([262.0 * e, 206, 522.0])], 36, 26, 40, RUBY, normal=Z); w.part = "cheek gone flat"; flat(w, E(215 * e, -70, 108, 122), 36, 20, W.BLUE, 6)
    w.part = "mouth like a snail on a window"
    for q in range(26):
        t = 2 * math.pi * q / 26; w.plate(np.array([124 * math.cos(t), -222 + 74 * math.sin(t), 552.0 - 10 * abs(math.cos(t))]), Z, np.array([-124 * math.sin(t), 74 * math.cos(t), 0]), (46, 26, 26), RUBY)
    w.part = "tooth"
    for q in range(4):
        w.plate(np.array([-54.0 + 36 * q, -184.0, 530.0]), Z, UP, (33, 18, 38), W.BLUE)
    w.part = "tongue"; flat(w, E(0, -248, 60, 34), 24, 16, GOLD, -24); w.part = "face"; N = 520; r = np.random.default_rng(9)
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); hair = d[1] > 0.58 or d[2] < 0.05; w.plate(d * (500 if hair else 484), W.unit(d + (0.22 if hair else 0) * r.normal(size=3)), W.unit(np.cross(d, UP) + 0.01 * X) if not hair else W.unit(UP - d * d[1] + 0.3 * r.normal(size=3)), (40 if hair else 54, 18, 78 if hair else 58), JADE if hair else GOLD)


def hand(w, c, e):
    f = Z; w.part = "palm on the glass"
    for x in range(-2, 3):
        for y in range(-2, 3):
            if abs(x) + abs(y) < 4:
                w.plate(c + np.array([42.0 * x, 42.0 * y, 0]), f, UP, (40, 20, 40), W.BLUE if abs(x) + abs(y) < 2 else GOLD)
    w.part = "line on the palm"
    for m in range(2):
        for q in range(4):
            t = q / 3; w.plate(c + np.array([(-62 + 124 * t) * e, 40 - 54 * m + 26 * math.sin(2.4 * t + m), 16]), f, W.unit(X * e + UP * (0.7 * math.cos(2.4 * t + m))), (10, 10, 42), RUBY)
    w.part = "finger on the glass"
    for q in range(5):
        a = (1.95, 0.62, 0.22, -0.14, -0.52)[q] * -e; g = np.array([math.sin(a), math.cos(a), 0]); L = (3, 4, 5, 4, 3)[q]; s = np.cross(f, g)
        for m in range(L):
            p = c + g * (122 + 46 * m); w.plate(p, f, g, (44, 24, 43), W.BLUE if m == L - 1 else GOLD)


def lamp(w):
    w.part = "bar of light"
    for q in range(17):
        w.plate(np.array([-800.0 + 100.0 * q, 395.0 + 0.0 * q, 650.0 - 0.00012 * (-800.0 + 100 * q) ** 2]), Z, X, (62, 40, 97), JADE)
    for e in (-1, 1):
        w.part = "carriage of the lamp"; w.plate(np.array([815.0 * e, 395.0, 540.0]), X * e, UP, (120, 70, 150), RUBY); w.part = "rail"; P = [np.array([905.0 * e, y, 500.0 - 0.00015 * y * y]) for y in np.linspace(-430, 520, 9)]; w.rod(P, 30, 30, 60, W.BLUE, normal=X)
    w.part = "beam from the lamp"
    for q in range(11):
        x = -700 + 140.0 * q; w.plate(np.array([x, 330.0, 620.0 - 0.0001 * x * x]), Z, UP, (8, 8, 62), W.BLUE)


def glass(w):
    w.part = "frame with marks like a ruler"
    for e in (-1, 1):
        for q in range(9):
            for s in (0, 1):
                t = -480 + 120.0 * q; p = np.array([t * 1.4, 640.0 * e, 170.0]) if s else np.array([770.0 * e, t, 230.0])
                if np.linalg.norm(p) < 1090:
                    w.plate(p, Z, X if s else UP, (64, 40, 164 if s else 117), GOLD if s else JADE); w.plate(p + Z * 28 - (UP if s else X) * e * 14, Z, UP if s else X, (9, 9, 40 if q % 2 else 24), RUBY)


def works(w):
    w.part = "roller"
    for y, z, R, T in ((-500.0, 300.0, 88, RUBY), (-640.0, 480.0, 66, GOLD)):
        for q in range(9):
            w.ring(np.array([-560.0 + 140 * q, y, z]), X, R, 134, 22, 14, T if q % 2 else W.BLUE)
    w.part = "belt"
    for q in range(30):
        t = 2 * math.pi * q / 30; c = np.array([690.0, -500 + 160 * math.sin(t) * 0.7, 480 + 170 * math.cos(t)]); w.plate(c, W.unit(np.array([0, math.sin(t) / 0.7, math.cos(t)])), np.array([0, math.cos(t) * 0.7, -math.sin(t)]), (52, 14, 32), JADE)
    for q in range(5):
        w.part = "sheet with the same face on"; c = np.array([-350.0 + 178.0 * q, -480.0 - 20 * (q % 2), 760.0 - 0.0003 * (-350 + 178 * q) ** 2]); f = W.unit(Z + UP * 0.6 + X * 0.14 * (q - 2)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.plate(c, f, u, (140, 7, 176), W.BLUE if q % 2 else GOLD); k = c + f * 9; w.part = "copy of the face"
        for e in (-1, 1):
            w.plate(k + s * 30 * e + u * 34, f, s, (9, 7, 30), RUBY)
        w.plate(k, f, u, (18, 8, 28), RUBY); w.ring(k - u * 44, f, 22, 7, 10, 9, RUBY)
        for n in range(16):
            t = 2 * math.pi * n / 16; w.plate(k + s * 56 * math.cos(t) + u * 76 * math.sin(t), f, -s * 56 * math.sin(t) + u * 76 * math.cos(t), (8, 6, 23), RUBY)
    w.part = "sheet folded like a fan"
    for q in range(12):
        a = 0.25 + 0.21 * q; g = np.array([math.cos(a), math.sin(a), 0]); w.plate(np.array([-700.0, -340.0, 600.0]) + g * 160, W.unit(Z + np.cross(Z, g) * 0.6 * (-1) ** q), g, (24, 7, 170), W.BLUE if q % 2 else GOLD)
    w.part = "bottle of colour"
    for q, T in enumerate((JADE, RUBY, GOLD, W.BLUE)):
        c = np.array([-860.0, -190.0 + 134 * q, 190.0])
        for m in range(4):
            w.ring(c + Z * 58 * m, Z, 58, 55, 17, 12, T)
        w.ring(c + Z * 218, Z, 28, 34, 14, 8, W.BLUE if T != W.BLUE else GOLD)
    w.part = "bunch of wires"
    for q in range(7):
        P = [np.array([860.0 + 10 * math.sin(3 * t + q), 420.0 - 760 * t, 160.0 + 34 * q + 46 * math.sin(4 * t + 0.7 * q)]) for t in np.linspace(0, 1, 9)]; w.rod(P, 15, 15, 58, (JADE, RUBY, GOLD, W.BLUE)[q % 4], normal=X)
    w.part = "name badge"; c = np.array([470.0, -300.0, 640.0]); f = W.unit(np.array([-0.2, 0.1, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.plate(c, f, s, (92, 12, 210), RUBY); write_(w, "SANDRA", c + f * 13, f, u, 5.6, 7, W.BLUE); w.part = "party hat"; c = np.array([330.0, 600.0, 470.0]); g = W.unit(np.array([0.45, 0.85, 0.2]))
    for m in range(6):
        w.ring(c + g * 32 * m, g, 86 - 14 * m, 30, 12, 16 - 2 * m, GOLD if m % 2 else RUBY)
    orb(w, c + g * 206, 24, 14, W.BLUE, 9); w.part = "paper cup"; c = np.array([-430.0, 640.0, 450.0])
    for m in range(4):
        w.ring(c + UP * 31 * m, W.unit(UP + X * 0.3), 42 + 6 * m, 29, 10, 13, JADE if m % 2 else W.BLUE)
    w.part = "paper clip"; c = np.array([-560.0, 60.0, 720.0]); w.rod([c + np.array(p) for p in ([-20.0, -70, 0], [-20, 60, 0], [0, 84, 0], [24, 60, 0], [24, -60, 0], [4, -78, 0], [-6, -56, 0], [-6, 40, 0], [6, 52, 0], [12, 34, 0], [12, -44, 0])], 8, 8, 26, W.BLUE, normal=Z); w.part = "staple"; r = np.random.default_rng(3)
    for q in range(10):
        c = np.array([r.uniform(-640, 640), r.uniform(-330, -120) if q % 2 else r.uniform(480, 560), r.uniform(690, 760)]); s = W.unit(np.array([r.normal(), r.normal(), 0])); u = np.cross(Z, s); w.plate(c, Z, s, (8, 8, 42), W.BLUE); w.plate(c + s * 18 - u * 12, Z, u, (8, 8, 16), W.BLUE); w.plate(c - s * 18 - u * 12, Z, u, (8, 8, 16), W.BLUE)
    w.part = "small green light"; w.ring(np.array([690.0, 520.0, 420.0]), Z, 34, 20, 20, 10, JADE); w.plate(np.array([690.0, 520.0, 430.0]), Z, UP, (32, 18, 32), JADE)


def build(w):
    face_(w)
    lamp(w)
    hand(w, np.array([660.0, 60.0, 470.0]), 1)
    hand(w, np.array([-660.0, 60.0, 470.0]), -1)
    works(w)
    glass(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "nose gone flat", "hole in the nose", "eye shut tight", "brow", "cheek gone flat", "mouth like a snail on a window", "tooth", "tongue", "face", "bar of light", "carriage of the lamp", "rail", "beam from the lamp", "palm on the glass", "line on the palm", "finger on the glass", "roller", "belt", "sheet with the same face on", "copy of the face", "sheet folded like a fan", "bottle of colour", "bunch of wires", "name badge", "party hat", "paper cup", "paper clip", "staple", "small green light", "frame with marks like a ruler")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Waltz", "membrane": "Circuit", "cytoplasm": ("Confetti", "streams"), "sky": "Skyrockets"}
FLORA = [
    {"species": "Radiolarian", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Halimeda", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Earwig", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
