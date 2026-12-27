"""The inside of a violin case, on a man's knees, on the sleeper to Vienna."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "notaviolin"
SEED = 5458
NAME = "It Is Not a Violin"
DESCRIPTION = "There are no dogs on this train. It is on the ticket, and it is on a notice, and the guard has said it twice, looking at the case. The core is a dog. He is called Franz, and he is a very long dog, but he goes round. He fits. He has got the velvet, and a rug, and a place for his chin, and there is a hook to hang his lead on where the bow would go. He has chewed the bow. He has been to Vienna eleven times. He has had an ovation. If somebody asks, his man will say that it is very old, and Italian, and that it does not like the cold. It has just snored. The lady across from him is a professor of music. She has shut her book. She has asked if she might be allowed to see it."
ORIGIN = {
    "maker": "the lady across",
    "today": "who is a professor of music",
    "needs": "a long dog curled right round with his nose on his tail, two ears, one eye not quite shut, a collar with a bell and a tag, a case in the shape of a violin with a waist to it, a rim of studs, buttoned velvet that goes away in the back of it, two catches, a handle, a bow with tooth marks and its hair hanging off, a lead on a hook, a cake of rosin, four spare strings in rings, sheet music with paw marks, a bone wrapped in a handkerchief, labels from hotels, a ticket, a hand in a glove on the edge of the lid, and little lines of a snore",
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
def franz(w):
    """A long dog, once round and a bit more, lying on the front of the ball."""
    f = W.unit(np.array([0.05, 0.16, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); D = lambda a, b: W.unit(f * math.cos(b) + (s * math.cos(a) + u * math.sin(a)) * math.sin(b))
    h = D(-1.25, 0.34); H = h * 610; g = W.unit(np.cross(h, D(-1.25 + 1.2, 0.5))); g = W.unit((D(-0.55, 0.42) - D(-1.6, 0.42))); g = W.unit(g - h * np.dot(g, h)); v = np.cross(h, g)
    v = v if np.dot(v, f * 0 + (D(-1.25, 0.1) - D(-1.25, 0.6))) > 0 else -v
    w.part = "eye not quite shut"
    for e in (-1, 1):
        c = H + g * 34 + v * 46 * e + h * 74; w.plate(c, h, g, (22, 14, 40), RUBY); w.plate(c + h * 8, h, g, (7, 14, 42), W.BLUE)
    w.part = "nose of the dog"; orb(w, H + g * 226 + h * 34, np.array([32, 32, 32]), 18, RUBY, 12); w.part = "long nose"
    for m in range(6):
        w.ring(H + g * (56 + 29 * m) + h * (26 - 2 * m), g, 74 - 8 * m, 28, 18, 13, GOLD)
    w.part = "head of the dog"
    for i in range(80):
        z = 1 - 2 * (i + 0.5) / 80; q = math.sqrt(1 - z * z); a = 2.399963 * i; d = np.array([q * math.cos(a), z, q * math.sin(a)]); w.plate(H + d * 92, d, W.unit(np.cross(d, UP) + 0.01 * X), (30, 15, 32), GOLD)
    w.part = "long ear"
    for e in (-1, 1):
        for m in range(5):
            w.plate(H - g * (18 + 24 * m) + v * (92 + 13 * m) * e + h * (44 - 17 * m), W.unit(h + v * 0.7 * e), W.unit(v * e - g * 0.9), ((54, 74, 88, 84, 58)[m], 17, 36), RUBY)
    w.part = "collar with a bell"; a0 = -1.9
    N = 62
    for i in range(N):
        t = i / (N - 1.0); a = -1.72 - 7.7 * t; b = 0.40 + 0.86 * min(1, t * 1.5) + 0.12 * max(0, t - 0.6); c = D(a, b) * (560 - 26 * t); g1 = W.unit(D(a - 0.05, b) - D(a + 0.05, b)); R = (84 + 78 * math.sin(math.pi * min(1, t * 1.12)) ** 0.7) * (1 if t < 0.80 else max(0.12, 1 - (t - 0.80) * 4.6)); L = 7.7 / (N - 1) * 545 * math.sin(b) + 5
        o = W.unit(c); q = np.cross(g1, o); w.part = "collar with a bell" if i in (1, 2) else "long back of the dog"
        for m in range(7):
            k = -1.35 + 0.45 * m; n1 = W.unit(o * math.cos(k) + q * math.sin(k)); w.plate(c + n1 * R * 0.62 - o * 10, n1, g1, (R * 0.30, 18, max(12, L - 5)), JADE if i in (1, 2) else (GOLD if m % 6 else RUBY))
        if i == 1:
            orb(w, c + o * R * 0.72 + q * 30, 24, 12, W.BLUE, 9)
    w.part = "rug under him"
    for i in range(330):
        z = 1 - 2 * (i + 0.5) / 330; q = math.sqrt(1 - z * z); a = 2.399963 * i; d = np.array([q * math.cos(a), z, q * math.sin(a)]); w.plate(d * 462, d, W.unit(np.cross(d, UP) + 0.01 * X), (64, 13, 66), (JADE, W.BLUE)[int(math.floor(d[0] * 6) + math.floor(d[1] * 6)) % 2])


def outline(t):
    """Once round a violin case, t from 0 to 1, starting at the top; two rounds and a waist."""
    a = 2 * math.pi * t; y = math.cos(a); x = math.sin(a); R = 760 - 175 * math.exp(-((y - 0.10) / 0.34) ** 2) - 95 * max(0, y) ** 2; return np.array([x * R * 0.98 * (1 if y < 0 else 0.90), y * 830 - 10, 0.0])


def case(w):
    n = 54; P = [outline(i / n) for i in range(n)]
    for k in range(8):
        z = 560.0 - 118 * k; m = 1 - 0.035 * k
        for i in range(n):
            a, b = P[i] * m, P[(i + 1) % n] * m; c = (a + b) / 2 + Z * z; t = W.unit(b - a); N = np.array([t[1], -t[0], 0]); N = N if np.dot(N, c) > 0 else -N; L = np.linalg.norm(b - a)
            if not 560 < np.linalg.norm(c) < 1090:
                continue
            if k == 0:
                w.part = "rim of the case"; w.plate(c + N * 26, N, t, (74, 40, L - 5), RUBY); w.part = "stud"
                if i % 2:
                    w.ring(c + N * 26 + Z * 46, Z, 17, 16, 15, 7, W.BLUE)
            elif (i + k) % 2:
                w.part = "buttoned velvet"; w.plate(c + N * 8, W.unit(N + Z * 0.25), W.unit(Z + t * 0.55), (30, 14, 128), JADE); w.plate(c + N * 8, W.unit(N + Z * 0.25), W.unit(Z - t * 0.55), (30, 14, 128), JADE)
            else:
                w.part = "velvet button"; w.ring(c - N * 2, N, 17, 14, 14, 7, GOLD)
    w.part = "catch"
    for y in (430.0, -430.0):
        c = np.array([-860.0, y * 0.9, 560.0]); w.plate(c, W.unit(X * -1 + Z), UP, (62, 20, 100), GOLD); w.ring(c + np.array([-22.0, 0, 26]), W.unit(X * -1 + Z), 34, 15, 11, 11, W.BLUE)
    w.part = "handle of the case"; w.rod([np.array([800.0, 190.0, 560.0]), np.array([905.0, 150.0, 520.0]), np.array([930.0, 0, 510.0]), np.array([905.0, -150.0, 520.0]), np.array([800.0, -190.0, 560.0])], 44, 40, 46, GOLD, normal=Z)


def things(w):
    w.part = "bow with tooth marks"; a, b = np.array([-560.0, 560.0, 620.0]), np.array([-520.0, -300.0, 700.0]); g = W.unit(b - a); s = np.cross(g, Z)
    for q in range(17):
        c = a + (b - a) * (q + 0.5) / 17; w.plate(c + s * (6 * (q % 5 == 2)), Z, g, (22 if q % 5 != 2 else 11, 20, np.linalg.norm(b - a) / 17 - 4), GOLD)
    for q in range(5):
        w.rod([a + s * (34 + 7 * q), a + g * 300 + s * (70 + 24 * q), a + g * 430 + s * (54 + 52 * q) + Z * 10], 5, 5, 60, W.BLUE, normal=Z)
    w.part = "lead on a hook"; c = np.array([500.0, 560.0, 620.0]); w.rod([c + UP * 40, c, c + np.array([26.0, -22, 14]), c + np.array([44.0, 6, 20])], 13, 13, 24, GOLD, normal=Z)
    for m in range(3):
        w.ring(c + np.array([18.0, -92 - 9 * m, 14]), W.unit(Z + X * 0.25 * (m - 1)), 78 - 9 * m, 14, 9, 18, RUBY)
    w.part = "cake of rosin"; c = np.array([-330.0, 640.0, 620.0]); g = W.unit(np.array([0.2, -0.3, 1.0])); w.ring(c, g, 46, 34, 44, 14, GOLD); w.plate(c - g * 24, g, X, (130, 9, 130), JADE); w.part = "spare string"
    for q in range(4):
        w.ring(np.array([560.0 + 30 * (q % 2), -60.0 - 92 * q, 640.0 - 10 * q]), W.unit(Z - X * 0.4), 42, 9, 9, 14, W.BLUE)
    w.part = "sheet music with paw marks"; c = np.array([240.0, -640.0, 660.0]); f = W.unit(np.array([-0.1, 0.45, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.plate(c, f, s, (190, 9, 270), W.BLUE)
    for m in range(3):
        for q in range(4):
            w.plate(c + f * 8 + u * (66 - 60 * m - 11 * q), f, s, (4, 6, 236), JADE)
    for x, y in ((-60.0, 20.0), (50.0, -40.0)):
        p = c + f * 13 + s * x + u * y; w.ring(p, f, 13, 9, 14, 7, RUBY)
        for q in range(4):
            w.ring(p + s * (15 * q - 22) + u * (27 - 5 * abs(q - 1.5)), f, 6, 8, 6, 5, RUBY)
    w.part = "bone in a handkerchief"; c = np.array([-280.0, -640.0, 670.0]); w.rod([c - X * 70, c + X * 70], 26, 26, 46, W.BLUE, normal=UP)
    for e in (-1, 1):
        for v in (-1, 1):
            orb(w, c + np.array([84.0 * e, 20 * v, 0]), 23, 12, W.BLUE, 9)
    for q in range(4):
        w.plate(c + np.array([-36.0 + 24 * q, -26 + 5 * (q % 2), 12]), W.unit(UP + Z), X, (62, 8, 22), RUBY if q % 2 else JADE)
    w.part = "label from a hotel"
    for (x, y, z), T, k in (((-690.0, 130.0, 600.0), GOLD, 1.0), ((660.0, 390.0, 590.0), JADE, 0.9), ((-700.0, -190.0, 610.0), RUBY, 0.85)):
        c = np.array([x, y, z]); f = W.unit(np.array([-x * 0.0008, 0.1, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.plate(c, f, W.unit(s + u * 0.2), (92 * k, 9, 130 * k), T); w.plate(c + f * 9 - u * 6, f, u, (34 * k, 8, 44 * k), W.BLUE); w.plate(c + f * 9 + u * 26 * k, f, W.unit(s + u * 0.2), (9, 8, 90 * k), W.BLUE)
    w.part = "ticket"; c = np.array([60.0, 640.0, 680.0]); f = W.unit(np.array([0, -0.3, 1.0])); w.plate(c, f, W.unit(X + UP * 0.15), (72, 9, 150), W.BLUE); write_(w, "1", c + f * 8, f, UP, 8.0, 7, RUBY)
    w.part = "gloved hand"; c = np.array([-120.0, -905.0, 470.0]); g = W.unit(np.array([0, 1.0, 0.3])); w.plate(c - g * 30, W.unit(Z - UP * 0.3), X, (90, 40, 130), JADE)
    for q in range(4):
        b = c + X * (33 * q - 50) + g * 18; w.rod([b, b + g * 50 + Z * 26, b + g * 60 + Z * 80], 27, 27, 32, JADE, normal=X)
    w.part = "line of a snore"
    for k in range(3):
        c = np.array([210.0 + 62 * k, 300.0 + 105 * k, 660.0]); L = 40 + 15 * k
        w.plate(c + UP * L * 0.55, Z, X, (11, 9, L), JADE); w.plate(c, Z, W.unit(X + UP * 1.1), (10, 9, L * 1.25), JADE); w.plate(c - UP * L * 0.55, Z, X, (11, 9, L), JADE)


def build(w):
    franz(w)
    things(w)
    case(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye not quite shut", "nose of the dog", "long nose", "head of the dog", "long ear", "collar with a bell", "long back of the dog", "rug under him", "rim of the case", "stud", "buttoned velvet", "velvet button", "catch", "handle of the case", "bow with tooth marks", "lead on a hook", "cake of rosin", "spare string", "sheet music with paw marks", "bone in a handkerchief", "label from a hotel", "ticket", "gloved hand", "line of a snore")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Orchestra", "cytoplasm": ("Paw", "streams"), "sky": "Beacon"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Dachshund", "element": "Mass", "count": 2},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Ladybird", "element": "Space", "count": 2},
]
HIVES = []
