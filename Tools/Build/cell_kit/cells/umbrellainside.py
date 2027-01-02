"""Underneath an umbrella, at the bus stop by the pond, in the rain."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "umbrellainside"
SEED = 5411
NAME = "There Were Only Supposed to Be Two of Them"
DESCRIPTION = "It is a two person umbrella. It says so on the label. It was the two of them to start with, and then the boy from the chip shop said was there room for a small one. Then there was a lady with a cello. And that was all right, if everybody breathed in, until the dog came. The core is the dog. He does not belong to any of them. He has been in the pond, and he has come right in to the middle, and he has sat down on somebody's foot, and he is very glad to be here. He has weed on his head. He has not shaken himself yet. They have all just thought of that at the same time. One of the ribs has come away from the cloth at the end. A drip has found it, and it is going down the back of the boy. There is a frog on the handle, on the dry side. The bus is at four minutes past. It is always at four minutes past. It is only never said which hour."
ORIGIN = {
    "maker": "somebody",
    "today": "a cello",
    "needs": "an umbrella seen from under it, its eight ribs, the thin struts, the hub and the little tips, cloth in two colours, a rib that has come away, a hand on the crooked handle, a very wet shaggy dog with his tongue out and pond weed on his head, four faces that have just thought of something, a cello in its case, a bag of chips, a frog, a puddle with rings in it, feet, a pole for the bus, a duck who does not mind, drips off the edge, and rain",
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
P = W.unit(np.array([0.0, 0.42, -1.0]))
S1 = W.unit(np.cross(UP, P)); S2 = np.cross(P, S1)


def dome(t, a, R=1000.0):
    """a place on the cloth: t from the hub outwards, a round it"""
    return (P * math.cos(t) + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sin(t)) * R + Z * 165


def dog(w):
    f = W.unit(np.array([0, 0.02, 1.0])); w.part = "nose of the dog"; c = np.array([0, -40.0, 690.0]); orb(w, c, np.array([88, 62, 52]), 40, RUBY, 14, 0.85)
    for e in (-1, 1):
        w.ring(c + np.array([36.0 * e, -8, 48]), Z, 14, 12, 12, 9, W.BLUE)
    w.part = "tongue of the dog"
    for k in range(4):
        t = k / 3
        for x in (-1, 0, 1):
            w.plate(np.array([40 + 46.0 * x, -196.0 - 46 * k, 640.0 + 40 * math.sin(2.2 * t)]), W.unit(Z + UP * (0.5 - 0.7 * t)), UP, (43 - 5 * (k == 3), 20, 44), RUBY)
    w.part = "eye of the dog"
    for e in (-1, 1):
        c = np.array([165.0 * e, 150.0, 535.0]); f = W.unit(np.array([0.15 * e, 0.12, 1.0])); w.ring(c, f, 66, 28, 24, 20, W.BLUE); w.ring(c + f * 8, f, 36, 26, 24, 13, RUBY); w.plate(c + f * 10, f, UP, (48, 24, 48), RUBY); w.plate(c + f * 32 + np.array([18.0, 22, 0]), f, UP, (19, 9, 19), W.BLUE)
    w.part = "muzzle of the dog"
    for e in (-1, 1):
        for i in range(70):
            v = 1 - 2 * (i + 0.5) / 70; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)]); p = np.array([108.0 * e, -120.0, 520.0]) + d * np.array([128, 100, 120])
            if d[2] > -0.2:
                g = W.unit(X * e * 0.6 - UP); g = W.unit(g - d * (g @ d)) if abs(g @ d) < 0.97 else Z; w.plate(p, d, g, (34, 17, 58), W.BLUE)
    w.part = "wet hair of the dog"; N = 640
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); g = -UP + X * 0.5 * np.sign(d[0]) * max(0.0, d[1]) + Z * 0.3; g = W.unit(g - d * (g @ d)) if np.linalg.norm(g - d * (g @ d)) > 0.1 else X
        w.plate(d * (490 + 6 * (i % 3)), W.unit(d + UP * 0.12), g, (37, 15, 64), JADE if i % 4 else W.BLUE)
    w.part = "ear of the dog"
    for e in (-1, 1):
        for k in range(8):
            for x in range(3):
                w.plate(np.array([(415.0 + 60 * math.sin(k * 0.45) + 40 * x) * e, 270.0 - 62 * k, 250.0 - 34 * x + 10 * k]), W.unit(X * e * 0.7 + Z), W.unit(UP - X * 0.1 * e), (44, 22, 70), JADE if (k + x) % 3 else W.BLUE)
    w.part = "pond weed on his head"
    for q in range(7):
        a = -1.2 + 0.4 * q; w.rod([np.array([200 * math.sin(a), 512.0 + 14 * math.cos(a), 90.0]), np.array([330 * math.sin(a), 470.0 + 30 * math.cos(2 * a), 260.0]), np.array([395 * math.sin(a), 360.0 - 26 * (q % 3), 350.0])], 24, 10, 44, GOLD, normal=Z)


def brolly(w):
    w.part = "rib of the umbrella"
    for q in range(8):
        a = 2 * math.pi * (q + 0.5) / 8; end = 1.72 if q != 6 else 1.70; w.rod([dome(t, a, 962) for t in np.linspace(0.16, end, 13)], 20, 18, 74, W.BLUE, normal=P); p = dome(end + 0.05, a, 965); w.part = "tip of a rib"; orb(w, p, 22, 12, GOLD, 10); w.part = "rib of the umbrella"
    w.part = "cloth of the umbrella"
    for q in range(8):
        a0 = 2 * math.pi * (q + 0.5) / 8; T = (RUBY, GOLD)[q % 2]
        for m in range(13):
            t = 0.20 + 0.123 * m; half = math.pi / 8; n = max(1, int(round(1000 * math.sin(t) * 2 * half / 118)))
            if m == 12:
                n = max(1, n - 2)
            for k in range(n):
                a = a0 + 2 * half * (k + 0.5) / (n if m < 12 else n) ; sag = 1 - 0.03 * math.sin(math.pi * (k + 0.5) / n); p = dome(t, a, 1000 * sag); o = W.unit(p - Z * 165); u = W.unit(dome(t + 0.01, a) - dome(t - 0.01, a)); w.plate(p, o, u, (1000 * math.sin(t) * 2 * half / n - 7, 14, 116), T if m % 6 != 5 else JADE)
    w.part = "strut of the umbrella"; hub = P * 640 + Z * 40
    for q in range(8):
        a = 2 * math.pi * (q + 0.5) / 8; w.rod([hub + (S1 * math.cos(a) + S2 * math.sin(a)) * 40, dome(0.78, a, 940)], 13, 12, 80, GOLD, normal=P)
    w.ring(hub, P, 34, 62, 22, 10, JADE)


def people(w):
    """Four faces round the edge, and all of them have just thought of it."""
    for i, (x, y, z, T, H) in enumerate(((-640.0, 250.0, 420.0, GOLD, "cap"), (640.0, 290.0, 400.0, W.BLUE, "bun"), (-690.0, -170.0, 560.0, W.BLUE, "paper"), (700.0, -150.0, 540.0, GOLD, "hood"))):
        c = np.array([x, y, z]); f = W.unit(np.array([-x * 0.9, -y * 0.4, 700.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "face that has thought of it"
        for e in (-1, 1):
            w.ring(c + s * 40 * e + u * 16 + f * 106, f, 27, 16, 18, 13, JADE if T != JADE else GOLD); w.plate(c + s * 40 * e + u * 16 + f * 112, f, u, (22, 16, 22), RUBY); w.plate(c + s * 42 * e + u * (66 + 8 * (i % 2)) + f * 104, f, W.unit(s + u * 0.35 * e * (-1) ** i), (16, 16, 50), RUBY)
        w.ring(c - u * 54 + f * 100, f, 23, 18, 18, 11, RUBY); w.plate(c - u * 14 + f * 116, f, u, (18, 22, 26), T); orb(w, c, np.array([94, 112, 94]), 76, T, 12); w.part = "hat or hair"
        if H == "cap":
            for m in range(3):
                w.ring(c + u * (74 + 24 * m), u, 92 - 22 * m, 25, 20, 16, RUBY)
            w.plate(c + u * 72 + f * 118, W.unit(u + f * 0.2), s, (48, 11, 116), RUBY)
        elif H == "bun":
            for m in range(4):
                w.ring(c + u * (62 + 24 * m) - f * 12, u, 98 - 18 * m, 26, 20, 17, RUBY)
            orb(w, c + u * 158 - f * 14, 38, 20, RUBY, 12)
        elif H == "paper":
            for m in range(9):
                a = math.pi * m / 8; w.plate(c + s * 92 * math.cos(a) + u * (40 + 82 * math.sin(a)), W.unit(s * math.cos(a) + u * math.sin(a)), f, (36, 20, 112), GOLD)
        else:
            for m in range(11):
                a = -0.5 + (math.pi + 1.0) * m / 10; w.plate(c + (s * math.cos(a) + u * math.sin(a)) * 126, s * math.cos(a) + u * math.sin(a), f, (50, 18, 124), RUBY)
        w.part = "coat with the collar up"
        for m in range(4):
            p = c - u * (150 + 58 * m) - f * 10; w.ring(p, UP, 96 + 13 * m, 54, 20, 15, (JADE, RUBY, JADE, RUBY)[i])
    w.part = "cello in its case"; c = np.array([905.0, -120.0, 180.0]); f = W.unit(np.array([-0.6, 0, 1.0])); s = W.unit(np.cross(UP, f))
    for y, ww in ((-330, 150), (-250, 186), (-170, 150), (-90, 132), (-10, 146), (60, 96), (140, 50), (220, 46), (290, 60)):
        w.plate(c + UP * y, f, s, (76, 66, ww), RUBY)
    w.part = "bag of chips"; c = np.array([-470.0, -430.0, 720.0]); w.plate(c, Z, UP, (92, 52, 84), W.BLUE)
    for q in range(8):
        w.plate(c + np.array([11.0 * (q - 3.5), 64 + 9 * (q % 3), 10 * (-1) ** q]), Z, W.unit(UP + X * 0.07 * (q - 3.5)), (12, 12, 60), GOLD)


def handle(w):
    w.part = "crooked handle"; b = np.array([-270.0, -560.0, 660.0])
    w.rod([b + np.array([0, 190.0, -60]), b, b + np.array([0, -90.0, 14])], 30, 28, 60, W.BLUE, normal=Z); w.rod([b + np.array([0, -90.0, 14]) + np.array([54 - 54 * math.cos(t), -54 * math.sin(t), 0]) for t in np.linspace(0, math.pi * 1.1, 9)], 40, 36, 38, RUBY, normal=Z); w.part = "hand on the handle"
    for q in range(4):
        w.ring(b + UP * (60 - 32 * q), UP, 32, 29, 20, 10, GOLD)
    w.rod([b + np.array([-40.0, 10, -20]), b + np.array([-190.0, -20, -60])], 66, 60, 54, JADE, normal=Z); w.part = "frog"; c = b + np.array([54.0, -166, 34]); c = b + np.array([10.0, 128, 6]); orb(w, c + Z * 40, np.array([36, 26, 32]), 22, JADE, 11)
    for e in (-1, 1):
        orb(w, c + np.array([19.0 * e, 30, 54]), 12, 8, GOLD, 8); w.rod([c + np.array([30.0 * e, -8, 40]), c + np.array([50.0 * e, 4, 50]), c + np.array([40.0 * e, -30, 44])], 11, 10, 22, JADE, normal=Z)


def ground(w):
    w.part = "puddle with rings in it"
    for m in range(8):
        R = 60 + 74 * m; n = max(8, int(R / 11)); A = W.unit(UP + Z * 0.25); u = W.unit(Z - A * A[2])
        for q in range(n):
            a = 2 * math.pi * q / n; o = X * math.cos(a) + u * math.sin(a); p = np.array([40.0, -820.0, 420.0]) + o * R
            if np.linalg.norm(p) < 1115:
                w.plate(p, A, o, (2 * math.pi * R / n - 5, 9, 58), JADE if m % 2 else W.BLUE)
    w.part = "foot"
    for i, (x, z) in enumerate(((-560.0, 560.0), (-440.0, 610.0), (500.0, 590.0), (610.0, 540.0))):
        w.plate(np.array([x, -690.0, z]), UP, W.unit(Z - X * 0.2 * np.sign(x)), (66, 50, 138), RUBY if i % 2 else GOLD); w.plate(np.array([x, -620.0, z - 40]), Z, UP, (58, 62, 90), RUBY if i % 2 else GOLD)
    w.part = "duck who does not mind"; c = np.array([250.0, -690.0, 760.0]); orb(w, c, np.array([72, 42, 46]), 34, W.BLUE, 12); h = c + np.array([-54.0, 66, 8]); orb(w, h, 33, 18, JADE, 10); w.plate(h + np.array([-40.0, -6, 6]), UP, X, (24, 12, 34), GOLD); w.plate(h + np.array([-14.0, 10, 30]), Z, UP, (9, 8, 9), RUBY); w.plate(c + np.array([78.0, 26, 0]), W.unit(UP - X * 0.5), X, (40, 13, 44), W.BLUE); w.part = "rain"; r = np.random.default_rng(9)
    for _ in range(150):
        a = r.uniform(0, 2 * math.pi); t = r.uniform(1.78, 2.25); p = dome(t, a, r.uniform(960, 1110))
        if p[2] > -300:
            w.plate(p, Z, W.unit(UP + X * 0.08), (6, 6, 54), W.BLUE)


def build(w):
    dog(w)
    handle(w)
    people(w)
    brolly(w)
    ground(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "nose of the dog", "tongue of the dog", "eye of the dog", "muzzle of the dog", "wet hair of the dog", "ear of the dog", "pond weed on his head", "rib of the umbrella", "tip of a rib", "cloth of the umbrella", "strut of the umbrella", "face that has thought of it", "hat or hair", "coat with the collar up", "cello in its case", "bag of chips", "crooked handle", "hand on the handle", "frog", "puddle with rings in it", "foot", "duck who does not mind", "rain")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Koipond", "membrane": "Brollies", "cytoplasm": ("Threeatonce", "streams"), "sky": "Upstairsatthefront"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Liverwort", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Dachshund", "element": "Mass", "count": 2},
    {"species": "TreeFrog", "element": "Time", "count": 4},
    {"species": "Goose", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
