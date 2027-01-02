"""The pond in the park, an extraordinary meeting."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "complaintbread"
SEED = 5587
NAME = "There Has Been a Complaint About the Bread"
DESCRIPTION = "The ducks have formed a committee. There is a table, a jug of water, and a chairman with a small bell. The core is the loaf, which is the exhibit. An old man stands in front of them with his hat in his hands and a paper bag. He has come every morning for nineteen years and he had thought that it was going well. They do not want to make a fuss. It is only that it was brown on Tuesday, and that on Thursday there was a crust. One of them has been keeping a note. A duck at the back would like it written down that she has never had any, and that it always goes to the same four. He has said that he is sorry, and that he could do seeds. There is a silence while they think about seeds. The swan has been asked to come as an expert and has not said anything yet. It is only looking at the bag."
ORIGIN = {
    "maker": "the chairman with a small bell",
    "today": "who does not want to make a fuss",
    "needs": "a round loaf with a cross cut in it, a table with a cloth, a jug and glasses, a chairman duck with a bell and spectacles, two rows of ducks on benches, a swan, an old man with a hat in his hands and a paper bag, a pond with ripples, lily pads, reeds, a park lamp and a sign with a duck on it",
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


def loaf(w):
    w.part = "cross cut in the loaf"
    for a in (0.62, 2.19):
        s = np.array([math.cos(a), math.sin(a), 0])
        for q in range(-4, 5):
            v = q * 0.17; d = W.unit(Z * math.cos(v) + s * math.sin(v)); t = W.unit(-Z * math.sin(v) + s * math.cos(v))
            if q or a < 1:
                w.plate(d * 504, d, t, (78 - 7 * abs(q), 14, 80), W.BLUE)
    w.part = "round loaf"
    for m in range(1, 16):
        v = m * 0.196; r = 484 * math.sin(v); n = max(6, int(2 * math.pi * r / 92))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.sin(v), math.sin(a) * math.sin(v), math.cos(v)]); w.plate(d * (484 + 5 * (m % 2)), d, np.array([-math.sin(a), math.cos(a), 0]), (90, 15, 2 * math.pi * r / n - 6), RUBY if m == 9 or (m * 7 + q * 5) % 23 == 0 else GOLD)


def duck(w, c, f, k, t, head, name="duck", up=0.12):
    """A duck that sits, c at its middle."""
    f = W.unit(np.array([f[0], 0, f[2]], float)); s = W.unit(np.cross(UP, f)); w.part = name; h = c + (f * 40 + UP * 108) * k; g = W.unit(f + UP * up); u = np.cross(g, s); u = u if u[1] > 0 else -u
    for e in (-1, 1):
        w.ring(h + (g * 26 + s * 27 * e + u * 12) * k, W.unit(g + s * 0.7 * e), 12 * k, 11, 10 * k, 9, W.BLUE if head != W.BLUE else JADE); w.plate(h + (g * 30 + s * 30 * e + u * 12) * k, W.unit(g + s * 0.7 * e), u, (9 * k, 10, 9 * k), RUBY)
    w.part = "bill"
    for m, (a, b) in enumerate(((42, 42), (66, 50), (90, 44))):
        w.plate(h + (g * a - u * (8 + 2 * m)) * k, W.unit(u + g * 0.25), s, (24 * k, 14, b * k), GOLD if t != GOLD else RUBY)
    w.part = name; orb(w, h, 38 * k, 16, head, 10); w.ring(c + (f * 34 + UP * 60) * k, UP, 32 * k, 15, 14, 10, W.BLUE if head != W.BLUE else t)
    for m, (r, y) in enumerate(((46, 40), (66, 16), (72, -12), (58, -38))):
        for q in range(12):
            a = 2 * math.pi * q / 12; d = f * math.cos(a) * 1.35 + s * math.sin(a); w.plate(c + (d * r + UP * y) * k, W.unit(d + UP * (0.7 - 0.45 * m)), UP, (27 * k, 13, 2 * math.pi * r * 1.15 / 12 * k - 4), t)
    for e in (-1, 1):
        for m in range(3):
            w.plate(c + (s * (82 - 4 * m) * e + UP * (20 - 14 * m) - f * (10 + 26 * m)) * k, W.unit(s * e + UP * 0.3), W.unit(f - UP * 0.2), (24 * k, 12, 66 * k), JADE if t != JADE else W.BLUE)
    for m in range(3):
        w.plate(c + (-f * (100 + 18 * m) + UP * (24 + 16 * m)) * k, W.unit(UP + f * 0.8), s, (24 * k, 12, (56 - 14 * m) * k), t)


def meeting(w):
    w.part = "table with a cloth"; T = np.array([-350.0, -400.0, 560.0]); n = W.unit(np.array([0.35, 0, 0.94])); s = W.unit(np.cross(UP, n))
    for i in range(4):
        for j in (-1, 1):
            w.plate(T + s * (96 * i - 144) + n * 48 * j, UP, s, (92, 14, 91), W.BLUE)
        for m in range(2):
            w.plate(T + s * (96 * i - 144) + n * 102 - UP * (34 + 48 * m), n, UP, (90, 13, 45), W.BLUE if m == 0 else RUBY)
    w.part = "chairman"; c = T - n * 200 + UP * 62 + s * -30; duck(w, c, n, 1.75, RUBY, JADE, "chairman", 0.12); w.part = "bell"; b = T + s * 60 + n * 40 + UP * 14
    for m, r in enumerate((34, 28, 20)):
        w.ring(b + UP * (14 + 20 * m), UP, r, 18, 12, 10, GOLD)
    w.rod([b + UP * 62, b + UP * 104], 13, 13, 40, RUBY, normal=n); w.part = "jug and glasses"; b = T - s * 100 + n * 20 + UP * 12
    for m, r in enumerate((30, 36, 34, 24, 27)):
        w.ring(b + UP * (12 + 22 * m), UP, r, 20, 11, 11, JADE)
    w.rod([b + s * -38 + UP * 90, b - s * 62 + UP * 66, b - s * 44 + UP * 32], 10, 10, 32, JADE, normal=n)
    for q in (0, 1):
        for m in range(2):
            w.ring(T + (s * (-20 - 20 * q) + n * (62 - 70 * q)) + UP * (20 + 22 * m), UP, 15, 20, 7, 8, JADE)
    w.part = "bench of the ducks"
    for e in (-1, 1):
        for j in range(4):
            c = np.array([(560.0 + 60 * j) * e, -400.0 + 62 * j, 380.0 - 185 * j]); f = np.array([-0.55 * e, 0, 0.84])
            if e < 0 and j < 2:
                continue
            duck(w, c, f, 1.12, (W.BLUE, GOLD, RUBY, W.BLUE)[j] if e > 0 else (W.BLUE, RUBY, W.BLUE, GOLD)[j], (JADE, RUBY, GOLD, JADE)[j] if e > 0 else (JADE, GOLD, JADE, RUBY)[j], up=0.1); w.part = "bench of the ducks"
            for m in range(3):
                w.plate(c + np.array([(70 * m - 70), -64.0, 0]), UP, X, (110, 15, 66), GOLD if j % 2 else JADE)
            for m in (-1, 1):
                w.rod([np.array([c[0] + 70 * m, y, c[2]]) for y in (GROUND + 22, c[1] - 78)], 15, 15, 74, W.BLUE, normal=Z)
    w.part = "old man"; h = np.array([215.0, -285.0, 645.0]); f = W.unit(np.array([-0.45, 0.34, 0.83])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.ring(h + f * 46 + s * 18 * e + u * 8, f, 15, 10, 9, 10, JADE); w.plate(h + f * 46 + s * 18 * e + u * 8, f, u, (12, 9, 12), W.BLUE); w.plate(h + f * 52 + s * 14 * e - u * 18, f, W.unit(s + u * -0.25 * e), (11, 10, 30), W.BLUE)
    w.plate(h + f * 62 - u * 4, f, u, (20, 15, 15), RUBY); orb(w, h, 41, 18, GOLD, 10)
    for q in range(8):
        a = math.pi * (0.75 + 1.5 * q / 7) - math.pi * 0.0; d = f * math.cos(a) + s * math.sin(a); w.plate(h + d * 52 - u * 4, d, u, (26, 11, 32), W.BLUE)
    for m in range(6):
        w.ring(h - UP * (62 + 36 * m), UP, (46, 62, 66, 68, 70, 72)[m], 33, 17, 14, W.BLUE if m == 0 else RUBY)
    p = h - UP * 150 + f * 104
    for e in (-1, 1):
        w.rod([h - UP * 82 + s * 64 * e, h - UP * 136 + s * 92 * e + f * 24, p + s * 44 * e], 25, 23, 48, RUBY, normal=f)
    w.part = "hat in his hands"; k = W.unit(f + UP * 1.1); w.ring(p + f * 18, k, 48, 10, 24, 13, JADE); w.ring(p + f * 18 + k * 20, k, 26, 28, 13, 9, JADE); w.part = "paper bag"; b = np.array([95.0, GROUND + 60, 740.0])
    for m in range(3):
        for q in range(4):
            a = q * math.pi / 2 + 0.4; d = np.array([math.cos(a), 0, math.sin(a)]); w.plate(b + d * 36 + UP * (34 * m - 24), d, UP, (62, 9, 31), GOLD)
    for q in range(4):
        a = q * math.pi / 2 + 0.4 + 0.785; d = np.array([math.cos(a), 0, math.sin(a)]); w.plate(b + d * 32 + UP * 78, W.unit(d + UP * 0.2), UP, (26, 9, 30), W.BLUE)
    w.part = "swan"; c = np.array([-90.0, -440.0, 700.0]); c = np.array([420.0, -500.0, 640.0]); f = W.unit(np.array([-0.95, 0, 0.32])); s = W.unit(np.cross(UP, f)); P = W.resample([c + f * 84 + UP * 20, c + f * 128 + UP * 80, c + f * 96 + UP * 160, c + f * 60 + UP * 222, c + f * 92 + UP * 272, c + f * 136 + UP * 262], 34); w.rod(P, 32, 30, 34, W.BLUE, normal=s); h = c + f * 150 + UP * 256; w.plate(h + f * 40 - UP * 10, W.unit(UP + f * 0.4), f, (20, 16, 44), GOLD); w.plate(h + f * 16 - UP * 2, f, s, (24, 24, 20), RUBY)
    for m, (r, y) in enumerate(((44, 52), (66, 26), (72, -4), (58, -32))):
        for q in range(12):
            a = 2 * math.pi * q / 12; d = f * math.cos(a) * 1.5 + s * math.sin(a); w.plate(c + d * r + UP * y, W.unit(d + UP * (0.7 - 0.45 * m)), UP, (27, 13, 2 * math.pi * r * 1.2 / 12 - 4), W.BLUE)
    w.part = "park lamp"
    for x, z in ((-820.0, -120.0), (820.0, -330.0)):
        w.rod([np.array([x, y, z]) for y in np.linspace(GROUND + 30, 210, 10)], 17, 17, 78, JADE, normal=Z)
        for m in range(4):
            w.ring(np.array([x, 252.0 + 34 * m, z]), UP, (32, 44, 44, 26)[m], 30, 12, 11, (JADE, GOLD, GOLD, JADE)[m])
    w.part = "sign with a duck on it"; c = np.array([-560.0, 40.0, 420.0]); w.rod([np.array([c[0], y, c[2]]) for y in np.linspace(GROUND + 30, -60, 7)], 18, 18, 74, W.BLUE, normal=Z); n = W.unit(np.array([0.3, 0.05, 0.95])); s = W.unit(np.cross(UP, n)); D = ["....##...", "....###..", "....##...", ".#..##...", ".######..", ".######..", "..####..."]
    for a, row in enumerate(D):
        for b2, ch in enumerate(row):
            if ch == "#":
                w.plate(c + s * -(4 - b2) * 17 * -1 * -1 + UP * (3 - a) * 17 + n * 18, n, UP, (15, 14, 15), GOLD)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            w.plate(c + s * 58 * i + UP * 50 * j, n, UP, (55, 12, 47), JADE)
    w.part = "reed"; r = np.random.default_rng(8)
    for q in range(34):
        a = r.uniform(0, 2 * math.pi); R = r.uniform(840, 930); x, z = R * math.cos(a), R * math.sin(a)
        if z < 330:
            H = r.uniform(180, 330); w.rod([np.array([x, GROUND + 26, z]), np.array([x + 6, GROUND + 26 + H * 0.5, z]), np.array([x * 0.985, GROUND + 26 + H, z])], 11, 11, 80, JADE, normal=Z); w.rod([np.array([x * 0.985, GROUND + 34 + H, z]), np.array([x * 0.985, GROUND + 100 + H, z])], 24, 24, 66, RUBY, normal=Z)
    w.part = "lily pad"
    for x, z, k in ((-60.0, 520.0, 1.0), (60.0, 340.0, 0.9), (-190.0, 330.0, 1.1), (300.0, 420.0, 1.0), (-430.0, 200.0, 1.0), (180.0, -400.0, 1.2), (-220.0, -500.0, 1.2), (330.0, 120.0, 1.0)):
        c = np.array([x, GROUND + 26, z])
        for q in range(7):
            a = 2 * math.pi * q / 8 + x; d = np.array([math.cos(a), 0, math.sin(a)]); w.plate(c + d * 44 * k, UP, d, (32 * k, 11, 64 * k), JADE)
    w.part = "ripple of the pond"
    for m in range(8):
        R = 120 + 118.0 * m; n2 = int(2 * math.pi * R / 118)
        for q in range(n2):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n2; p = np.array([R * math.cos(a), GROUND, R * math.sin(a)])
            if np.linalg.norm(p) < 1052 and p[2] < 860:
                w.plate(p, UP, np.array([-math.sin(a), 0, math.cos(a)]), (56 if m % 2 else 100, 12, 2 * math.pi * R / n2 - 8), W.BLUE if m % 2 else JADE)


def build(w):
    loaf(w)
    meeting(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cross cut in the loaf", "round loaf", "duck", "bill", "chairman", "table with a cloth", "bell", "jug and glasses", "bench of the ducks", "old man", "hat in his hands", "paper bag", "swan", "park lamp", "sign with a duck on it", "reed", "lily pad", "ripple of the pond")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bandstand", "membrane": "Mindthewetink", "cytoplasm": ("Waterside", "streams"), "sky": "Herons"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Dragonfly", "element": "Time", "count": 4},
    {"species": "Otter", "element": "Charge", "count": 3},
    {"species": "Egret", "element": "Space", "count": 4},
]
HIVES = []
