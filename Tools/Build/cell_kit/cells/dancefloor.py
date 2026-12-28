"""Underneath the glass dance floor at the Alhambra, on a Saturday, looking up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, turned, line

KEY = "dancefloor"
SEED = 5448
NAME = "You Can Tell a Lot from the Soles"
DESCRIPTION = "The floor is glass. It was the owner's idea, and nobody has told the dancers about downstairs. The core is the mirror ball. You see it between the shoes. Everybody up there looks very smart, and you can tell a lot from the soles. Those two have danced together for thirty years, and they never come apart by more than an inch. That one has got a hole in the left one, and he has put the seven of diamonds in it. Those are new, with the price still on. That one is standing on her foot, and he has not noticed, and she has not said. The one over there on his own is Leonard. He goes round the edge with nobody. He has got odd shoes on. He is easily the best dancer in the room, and you can only see it from here."
ORIGIN = {
    "maker": "Leonard",
    "today": "who is easily the best",
    "needs": "a mirror ball made of little square mirrors with spots of light flying out of it, a floor of glass squares between metal bars seen from underneath, pairs of soles standing on it with heels and toes, long skirts from below like flowers, a hole in a sole with a playing card in it, a price ticket, a shoe standing on another shoe, odd shoes on their own at the edge, footprints of two people dancing, a dropped earring, a glove, a piece of chewing gum, a trumpet and a double bass from below, a ladder, a mop in a bucket, and a mouse who dances too",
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
FZ = 640.0


def shine(w):
    """The mirror ball: rows of square mirrors, each row turned a little."""
    for m in range(19):
        b = -1.42 + 2.84 * m / 18; R = 500; n = max(5, int(2 * math.pi * R * math.cos(b) / 84)); w.part = "little mirror"
        for q in range(n):
            a = 2 * math.pi * (q + 0.3 * m) / n; d = np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]); w.plate(d * R, d, W.unit(np.cross(UP, d) + 1e-6 * X), (70, 20, 2 * math.pi * R * math.cos(b) / n - 9), (W.BLUE, JADE, W.BLUE, GOLD, W.BLUE, RUBY, JADE)[(q * 3 + m * 2) % 7])
    w.part = "spot of light"; r = np.random.default_rng(3)
    for q in range(64):
        a = 2.399963 * q; b = r.uniform(-0.5, 1.3); d = np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a) * 0.6 - 0.35]); d = W.unit(d); p = d * r.uniform(780, 1050); s = r.uniform(18, 34); w.plate(p, d, W.unit(np.cross(UP, d) + 1e-6 * X), (s, 7, s), (W.BLUE, GOLD, JADE, RUBY)[q % 4])


def shoe(w, x, y, a, T, k=1.0, lady=False, card=False):
    """A sole seen from below, standing on the glass, its toe pointing along a."""
    g = np.array([math.sin(a), math.cos(a), 0.0]); s = np.array([g[1], -g[0], 0.0]); c = np.array([x, y, FZ - 34]); w.part = "sole"
    if card:
        w.part = "seven of diamonds"; w.plate(c + g * 40 * k + Z * 16, Z, W.unit(g + s * 0.3), (34, 9, 46), RUBY); w.ring(c + g * 40 * k + Z * 15, Z, 38, 12, 14, 14, GOLD); w.part = "sole"
    P = ((-92, 26), (-66, 27), (-38, 20), (-12, 24), (14, 33), (40, 38), (66, 36), (92, 25)) if not lady else ((-10, 17), (14, 27), (38, 33), (62, 28), (86, 15))
    for i, (t, h) in enumerate(P):
        z = 8.0 if i < 2 and not lady else 0.0
        w.plate(c + g * t * k + Z * z, Z, g, (2 * h * k, 18 + z, 24 * k), T)
    for e in (-1, 1):
        for i, (t, h) in enumerate(P):
            if i % 2:
                w.plate(c + g * t * k + s * (h + 7) * e * k - Z * 6, Z, g, (8, 22, 42 * k), W.BLUE)
    if lady:
        w.part = "high heel"; w.ring(c - g * 84 * k + Z * 4, Z, 14, 28, 13, 8, T); w.rod([c - g * 84 * k - Z * 20, c - g * 80 * k - Z * 110], 17, 17, 40, T, normal=X); w.plate(c - g * 46 * k - Z * 60, W.unit(Z + g * 0.7), g, (24, 12, 80), T)
    w.part = "trouser leg" if not lady else "ankle"
    for m in range(2):
        w.ring(c - g * 62 * k - Z * (66 + 52 * m), Z, (44 if not lady else 24) + 3 * m, 46, 12, 11, T if m % 2 else W.BLUE)


def skirt(w, x, y, R, T, U):
    w.part = "long skirt from below"
    for m in range(1):
        n = 22 - 4 * m
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * m) / n; o = np.array([math.cos(a), math.sin(a), 0]); p = np.array([x, y, FZ - 210 - 44 * m]) + o * (R - 48 * m) * (1 + 0.07 * (-1) ** q); w.plate(p, W.unit(o * 0.5 + Z), o, (2 * math.pi * R / n * 0.50, 13, 74), T if (q + m) % 2 else U)


def dancers(w):
    r = np.random.default_rng(7)
    for i, (x, y, a, T, U) in enumerate(((-390.0, 385.0, 0.785, JADE, GOLD), (0.0, 700.0, 1.5708, GOLD, RUBY), (390.0, 385.0, 2.356, JADE, RUBY), (-390.0, -385.0, -0.785, RUBY, GOLD), (390.0, -385.0, 0.785, JADE, GOLD))):
        g = np.array([math.sin(a), math.cos(a), 0]); s = np.array([g[1], -g[0], 0]); c = np.array([x, y, 0])
        for e in (-1, 1):
            p = c - g * 116 + s * 46 * e + g * 14 * e; shoe(w, p[0], p[1], a, T, 1.08, card=(i == 0 and e > 0)); p = c + g * 104 + s * 42 * e - g * 14 * e; shoe(w, p[0], p[1], a + math.pi, U, 1.05, lady=True)
        skirt(w, *(c + g * 150)[:2], 128, U, W.BLUE)
    w.part = "price ticket"; w.plate(np.array([-120.0, 750.0, FZ + 8]), Z, X, (30, 9, 44), W.BLUE); shoe(w, 740.0, 70.0, -0.9, GOLD, 1.25); shoe(w, 730.0, -80.0, 0.7, RUBY, 1.25)
    w.part = "footprint"
    for q in range(12):
        a = -1.2 + 0.17 * q; p = np.array([780 * math.cos(a), 780 * math.sin(a), FZ - 6]); t = np.array([-math.sin(a), math.cos(a), 0]); o = np.array([math.cos(a), math.sin(a), 0])
        if abs(a - 0.1) > 0.28:
            w.plate(p + o * 24 * (-1) ** q, Z, t, (26, 8, 44), W.BLUE); w.plate(p + o * 24 * (-1) ** q - t * 42, Z, t, (22, 8, 22), W.BLUE)


def floor(w):
    n = 5; S = 372.0
    for i in range(n + 1):
        for j in range(n):
            u = (i - n / 2) * S; v = (j - n / 2 + 0.5) * S
            for p, t in ((np.array([u, v - S / 4, FZ]), UP), (np.array([u, v + S / 4, FZ]), UP), (np.array([v - S / 4, u, FZ]), X), (np.array([v + S / 4, u, FZ]), X)):
                R = math.hypot(p[0], p[1])
                if R < 470 or np.linalg.norm(p) > 1085:
                    continue
                w.part = "bar of the floor"; w.plate(p, Z, t, (20, 30, S / 2 - 22), JADE if (i + j) % 4 else GOLD)
    for i in range(n + 1):
        for j in range(n + 1):
            p = np.array([(i - n / 2) * S, (j - n / 2) * S, FZ + 4])
            if np.linalg.norm(p) < 1085 and math.hypot(p[0], p[1]) > 240:
                w.part = "stud of the floor"; w.ring(p + Z * 34, Z, 24, 18, 20, 9, RUBY)
    w.part = "edge of the floor"; n = 40
    for q in range(n):
        a = 2 * math.pi * q / n; o = np.array([math.cos(a), math.sin(a), 0]); w.plate(o * 905 + Z * (FZ - 8), o, np.array([-o[1], o[0], 0]), (60, 26, 2 * math.pi * 905 / n - 6), JADE if q % 2 else W.BLUE)


def band(w):
    w.part = "double bass from below"; c = np.array([-330.0, 760.0, 300.0])
    for m, (y, h) in enumerate(((-90, 92), (-50, 112), (-10, 92), (30, 66), (66, 78), (100, 62))):
        w.plate(c + UP * y * 0.9, Z, UP, (2 * h, 54, 34), RUBY)
    w.part = "trumpet"; c = np.array([420.0, 800.0, 260.0]); g = W.unit(np.array([-1.0, 0.1, 0.5]))
    for m in range(4):
        w.ring(c + g * (120 + 22 * m), g, 22 + 14 * m, 22, 11, 12, GOLD)
    w.rod([c - g * 130, c + g * 112], 20, 20, 46, GOLD, normal=Z); w.rod([c - g * 60 - UP * 10, c - g * 66 - UP * 52, c + g * 60 - UP * 52, c + g * 66 - UP * 10], 15, 15, 40, GOLD, normal=Z)
    w.part = "ladder"
    for e in (-1, 1):
        w.rod([np.array([-690.0 + 52 * e, -330.0, 700.0]), np.array([-560.0 + 52 * e, -560.0, 730.0])], 18, 18, 60, GOLD, normal=Z)
    for q in range(5):
        c = np.array([-690.0, -330.0, 700.0]) + (np.array([130.0, -230.0, 30.0])) * (0.1 + 0.2 * q); w.plate(c, Z, X, (15, 15, 80), GOLD)
    w.part = "mop in a bucket"; c = np.array([500.0, -470.0, 720.0])
    for m in range(4):
        w.ring(c + UP * (24 * m - 36), UP, 46 + 5 * m, 22, 11, 13, JADE if m % 3 else W.BLUE)
    w.rod([c + UP * 40, c + np.array([70.0, 250, -30])], 14, 14, 52, GOLD, normal=Z)
    for q in range(9):
        w.plate(c + np.array([-34.0 + 8.5 * q, 66, 26]), Z, W.unit(UP + X * 0.1 * (q - 4)), (6, 8, 44), W.BLUE)
    w.part = "mouse who dances too"; c = np.array([-60.0, -440.0, 760.0]); orb(w, c, np.array([32, 42, 28]), 20, W.BLUE, 10); h = c + UP * 56; orb(w, h, 24, 14, W.BLUE, 9)
    for e in (-1, 1):
        w.ring(h + np.array([24.0 * e, 24, 0]), Z, 15, 8, 9, 8, RUBY); w.rod([c + np.array([26.0 * e, 14, 8]), c + np.array([66.0 * e, 44, 14])], 9, 9, 24, W.BLUE, normal=Z); w.rod([c + np.array([12.0 * e, -36, 0]), c + np.array([24.0 * e, -70, 8])], 11, 11, 20, W.BLUE, normal=Z)
    w.rod([c + np.array([-20.0, -30, -20]), c + np.array([-90.0, -40, -10]), c + np.array([-120.0, 14, 0])], 7, 7, 26, RUBY, normal=Z)
    w.part = "earring"; c = np.array([330.0, -330.0, FZ + 44]); w.ring(c, Z, 20, 9, 9, 10, GOLD); w.plate(c - UP * 46, Z, UP, (20, 14, 38), JADE); w.part = "chewing gum"; orb(w, np.array([-420.0, -330.0, FZ + 40]), np.array([30, 26, 16]), 12, RUBY, 9)


def build(w):
    shine(w)
    dancers(w)
    band(w)
    floor(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "little mirror", "spot of light", "sole", "seven of diamonds", "high heel", "trouser leg", "ankle", "long skirt from below", "price ticket", "footprint", "bar of the floor", "stud of the floor", "edge of the floor", "double bass from below", "trumpet", "ladder", "mop in a bucket", "mouse who dances too", "earring", "chewing gum")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bandstand", "membrane": "Lastonehome", "cytoplasm": ("Confetti", "whorl"), "sky": "Itwilltakethetuba"}
FLORA = [
    {"species": "Rose", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.59},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Ladybird", "element": "Space", "count": 2},
]
HIVES = []
