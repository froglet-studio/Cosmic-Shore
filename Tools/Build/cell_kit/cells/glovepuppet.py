"""The inside of a glove puppet, on a pier, two minutes before the children come in."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "glovepuppet"
SEED = 5433
NAME = "There Is a Hand in Here"
DESCRIPTION = "He is a crocodile, and he has done nine hundred shows, and he has never known. He thought that everybody had one. He thought it was nerves. The core is the thumb, with a nail, and a bit of a plaster on it from the sausages. It has got four friends. They have come up through the floor all together, and they are warm, and they smell of vinegar. Two of them have gone up into his head, where his thoughts are. One has gone down each arm. He has stopped dead. He has just had a thought, and it was not his. He wanted to say good afternoon, boys and girls, and something said it for him. Somebody has sewn a name in him, and it is not his name, it is a shop. There is a moth in here who has known for years. She has never liked to say."
ORIGIN = {
    "maker": "the moth",
    "today": "who has never liked to say",
    "needs": "the inside of a green cloth glove with big stitches up the sides, five fingers coming up from below with nails and lines on the knuckles, a plaster on the thumb, a ring, a cloth tongue, two rows of felt teeth seen from behind, the backs of two buttons that are his eyes with the thread hanging down, stuffing coming out of a seam, a label with a shop on it, a moth on a coat hanger thread, a hole in a sleeve with a piece of the sea in it, a string of sausages, a cough sweet, a safety pin, and a patch",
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
def thumb(w):
    A = W.unit(np.array([0.10, 1.0, 0.12])); s = W.unit(np.cross(A, Z)); u = -np.cross(s, A); u = u if u[2] > 0 else -u; w.part = "nail of the thumb"
    for x in range(-4, 5):
        for y in range(6):
            a = 0.105 * x; t = 0.10 + 0.128 * y
            if (abs(x) == 4 and y in (0, 5)):
                continue
            d = W.unit((u * math.cos(a) + s * math.sin(a)) * math.cos(t) + A * math.sin(t)); w.plate(d * (514 - 3 * x * x * 0.3), d, W.unit(np.cross(d, s)), (50, 18, 62), W.BLUE if y < 5 and y > 0 else JADE)
    w.part = "plaster"
    for x in range(-9, 10):
        for y in range(3):
            a = 0.155 * x; t = -0.62 + 0.125 * y; d = W.unit((u * math.cos(a) + s * math.sin(a)) * math.cos(t) + A * math.sin(t)); w.plate(d * 512, d, W.unit(np.cross(d, s)), (64 if abs(x) else 60, 16, 58), W.BLUE if abs(x) < 3 else RUBY)
    w.part = "line on the thumb"
    for y in range(4):
        for x in range(-6, 7):
            a = 0.12 * x; t = -0.20 + 0.055 * y + 0.03 * math.cos(3 * a); d = W.unit((u * math.cos(a) + s * math.sin(a)) * math.cos(t) + A * math.sin(t))
            if y % 2 == 0:
                w.plate(d * 506, d, W.unit(np.cross(A, d)), (13, 14, 54), RUBY)
    w.part = "thumb"
    for m in range(18):
        t = -1.48 + 2.96 * m / 17; K = max(5, int(2 * math.pi * 486 * math.cos(t) / 86))
        for q in range(K):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / K; d = A * math.sin(t) + (u * math.cos(a) + s * math.sin(a)) * math.cos(t); w.plate(d * 486, d, W.unit(np.cross(A, d) + 1e-6 * X), (82, 16, 2 * math.pi * 486 * math.cos(t) / K - 4), GOLD)


def finger(w, P, R, nail, bandy=False):
    P = W.resample(np.array(P), 62.0); n = len(P)
    for i in range(n):
        g = W.unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); t = i / (n - 1); r = R * (1 - 0.18 * t) * (0.72 if i == n - 1 else 1) * (1.06 if i in (3, 7) else 1); w.part = "finger"; w.ring(P[i], g, r, 57, 20, 16, GOLD if i not in (3, 7) else RUBY)
    w.part = "finger"; orb(w, P[-1] + W.unit(P[-1] - P[-2]) * 26, R * 0.5, 14, GOLD, 14); g = W.unit(P[-1] - P[-2]); f = W.unit(np.array(nail) - g * (np.array(nail) @ g)); w.part = "nail"
    for y in range(3):
        for x in (-1, 0, 1):
            w.plate(P[-1] + f * (R * 0.93 - 9 * abs(x)) + np.cross(g, f) * 30 * x - g * (34 * (1 - y)), W.unit(f + np.cross(g, f) * 0.35 * x), g, (28, 12, 32), W.BLUE)


def glove(w):
    w.part = "cloth"; r = np.random.default_rng(900)
    for k in range(9):
        z = 640.0 - 118 * k; n = 28
        for q in range(n):
            b = -0.98 + (math.pi + 1.96) * (q + 0.5 * (k % 2)) / n; o = np.array([math.cos(b), math.sin(b), 0]); p = o * (890 + 16 * math.sin(4 * b + 0.8 * k)) + Z * z
            if np.linalg.norm(p) < 1110 and not (abs(b - 1.571) < 0.5 and z > 380):
                w.plate(p, W.unit(o + 0.10 * math.cos(4 * b + k) * np.array([-o[1], o[0], 0])), Z, (2 * math.pi * 890 * (math.pi + 1.96) / (2 * math.pi) / n - 4, 24, 114), JADE if (q + k) % 9 else RUBY)
    w.part = "stitch up the side"
    for e in (-1, 1):
        for k in range(10):
            p = np.array([850.0 * e, -30.0 + 10 * (-1) ** k, 640.0 - 84 * k]); w.plate(p, X * e, W.unit(UP + Z * 0.7 * (-1) ** k), (17, 17, 128), W.BLUE)
    w.part = "patch"; o = W.unit(np.array([0.72, 0.69, 0])); s = np.cross(Z, o)
    for x in range(3):
        for y in range(3):
            w.plate(o * 838 + s * 74 * (x - 1) + Z * (330 + 74 * y), o, Z, (71, 16, 71), RUBY if (x + y) % 2 else W.BLUE)
    for q in range(12):
        a = q % 3 - 1; n = q // 3; d = (s, -s, Z, -Z)[n]; g = (Z, Z, s, s)[n]; w.plate(o * 830 + Z * 404 + d * 118 + g * 74 * a, o, d, (11, 12, 46), GOLD)


def inside(w):
    finger(w, [[330.0, -760, 520], [420.0, -420, 540], [400.0, 60, 500], [330.0, 470, 470]], 74, [0, 0, 1.0]); finger(w, [[-120.0, -860, 520], [-330.0, -480, 560], [-400.0, 40, 510], [-320.0, 520, 460]], 78, [0, 0, 1.0]); finger(w, [[520.0, -760, 460], [690.0, -480, 520], [760.0, -210, 520]], 64, [-0.3, 0.2, 1.0]); finger(w, [[-420.0, -800, 480], [-660.0, -520, 520], [-770.0, -240, 500]], 60, [0.3, 0.2, 1.0])
    w.part = "ring on a finger"; w.ring(np.array([-375.0, -270.0, 540.0]), W.unit(np.array([-0.15, 1.0, 0])), 90, 30, 18, 20, W.BLUE); w.plate(np.array([-372.0, -270.0, 646.0]), Z, W.unit(X + UP), (44, 30, 44), RUBY)
    w.part = "tooth of felt"
    for e in (-1, 1):
        for q in range(9):
            a = -0.62 + 0.155 * q; c = np.array([math.sin(a) * 640, 600.0 + 66 * e + 60 * (1 - math.cos(a)) * e, 420 + 200 * math.cos(a) - 120])
            for m in range(3):
                w.plate(c - UP * e * 21 * m, Z, X, (20, 14, 58 - 20 * m), W.BLUE)
    w.part = "tongue of cloth"; w.rod([np.array([0, 575.0, 480.0]), np.array([10.0, 560.0, 610.0]), np.array([30.0, 500.0, 720.0])], 128, 16, 44, RUBY, normal=UP, taper=lambda t: 1 - 0.4 * t * t)
    w.part = "back of a button"
    for e in (-1, 1):
        c = np.array([330.0 * e, 760.0, 380.0]); f = W.unit(np.array([0, -0.45, 1.0])); w.ring(c, f, 92, 18, 22, 20, GOLD); w.ring(c, f, 50, 14, 46, 13, RUBY)
        for x, y in ((-1, -1), (1, 1), (1, -1), (-1, 1)):
            w.plate(c + f * 14 + np.array([17.0 * x, 17.0 * y, 0]), f, UP, (12, 9, 12), W.BLUE)
        w.rod([c + f * 24, c + np.array([20.0 * e, -120, 90]), c + np.array([-20.0 * e, -210, 120])], 9, 9, 34, W.BLUE, normal=Z)
    w.part = "label of a shop"; c = np.array([610.0, 300.0, 620.0]); f = W.unit(np.array([-0.4, -0.1, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in range(4):
        w.plate(c + (s if q < 2 else u) * ((106 if q < 2 else 50) * (1 if q % 2 else -1)), f, u if q < 2 else s, (10, 9, 108 if q < 2 else 220), GOLD)
    write_(w, "DAVIES", c, f, u, 6.4, 7, RUBY); w.part = "moth who has known for years"; c = np.array([-560.0, 330.0, 640.0]); w.rod([c + UP * 230 + X * 20, c + UP * 60], 6, 6, 40, W.BLUE, normal=Z)
    for m in range(5):
        w.ring(c + UP * (18 * (m - 2)), UP, (10, 16, 18, 16, 12)[m], 16, 9, 8, W.BLUE)
    for e in (-1, 1):
        for m in range(4):
            a = 0.75 - 0.5 * m; g = np.array([math.cos(a) * e, math.sin(a), 0.12]); w.plate(c + g * 74, W.unit(Z), W.unit(g), (30, 9, 92 - 9 * m), GOLD if m % 2 else RUBY)
        w.rod([c + UP * 46, c + np.array([26.0 * e, 92, 10])], 5, 5, 24, RUBY, normal=Z)
    w.part = "stuffing"; r = np.random.default_rng(12)
    for q in range(26):
        p = np.array([-720.0, 120.0, 440.0]) + r.normal(size=3) * np.array([40, 60, 60]); w.plate(p, W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (30, 22, 40), W.BLUE)
    w.part = "string of sausages"; P = [np.array([150.0 + 122 * q, -560.0 - 44 * math.sin(math.pi * q / 3.0), 800.0 - 24 * q]) for q in range(4)]
    for q in range(3):
        a, b = P[q], P[q + 1]; w.rod([a + (b - a) * 0.10, a + (b - a) * 0.5 - UP * 14, a + (b - a) * 0.90], 50, 44, 34, RUBY, normal=Z, taper=lambda t: 0.6 + 1.7 * t * (1 - t)); w.plate(b, Z, W.unit(b - a), (13, 13, 22), GOLD)
    w.part = "safety pin"; c = np.array([-330.0, -580.0, 790.0]); w.rod([c - X * 110, c + X * 100], 9, 9, 50, W.BLUE, normal=Z); w.rod([c - X * 110, c + X * 100 + UP * 52], 9, 9, 50, W.BLUE, normal=Z); w.ring(c - X * 124, Z, 18, 11, 9, 9, W.BLUE); w.plate(c + X * 122 + UP * 26, Z, UP, (36, 18, 82), GOLD)


def build(w):
    thumb(w)
    inside(w)
    glove(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "nail of the thumb", "plaster", "line on the thumb", "thumb", "finger", "nail", "cloth", "stitch up the side", "patch", "ring on a finger", "tooth of felt", "tongue of cloth", "back of a button", "label of a shop", "moth who has known for years", "stuffing", "string of sausages", "safety pin")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Moths", "membrane": "Festmasks", "cytoplasm": ("Seabreeze", "layers"), "sky": "Hewastoldawallaby"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Marram", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Swallow", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
