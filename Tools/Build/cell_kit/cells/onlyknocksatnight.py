"""The attic, in January, at ten past three in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "onlyknocksatnight"
SEED = 5492
NAME = "It Only Knocks When Everybody Is in Bed"
DESCRIPTION = "It goes knock. Then it waits until you have nearly gone to sleep, and it goes knock knock. The core is the tank. It has been up here since they built the house, and it holds the water for all the baths. Nobody ever comes. It has got a copper ball on a long arm, and pipes that go down through the floor to every room, and it can hear everything. It has heard four babies, and a piano, and somebody crying about a hamster. It has never once been told that it is doing a good job. So at ten past three, when the house is quiet, it knocks. It only wants to say good night. The rocking horse nods. The dress on the stand gives a little bow. Down in the back bedroom a small boy puts his hand out of the bed into the cold, and knocks twice on the pipe. The bat has seen the tank go quite pink."
ORIGIN = {
    "maker": "the bat",
    "today": "who has seen the tank go quite pink",
    "needs": "a very big round copper tank with bands and rivets and a lid pushed over and frost on it and a shy face made of two taps and a dent, a copper ball on a long arm, pipes with elbows going out to every side and down, rafters in a point that go away from you with slates and stars between them, icicles, a rocking horse, a dressmaker's stand with a dress on, a trunk with labels, a gramophone with a horn, a birdcage, a small boy's hand and face with a pipe, notes of knocking in rings, a skylight with the moon in it, and a bat upside down",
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
def tank(w):
    R = 470.0; g_ = lambda a: np.array([math.sin(a), 0, math.cos(a)]); w.part = "tap for an eye"
    for e in (-1, 1):
        o = g_(0.40 * e); c = o * (R + 40) + UP * 90; t = np.cross(UP, o); w.ring(c + o * 34, o, 17, 26, 26, 9, JADE); w.ring(c + o * 20, o, 62, 24, 20, 17, W.BLUE)
        for m in range(3):
            a = math.pi * m / 3 + 0.3; w.plate(c + o * 20, o, t * math.cos(a) + UP * math.sin(a), (15, 17, 100), W.BLUE)
        w.part = "eyebrow of a shy tank"
        for q in range(5):
            b = 0.40 * e + 0.075 * (q - 2) * e; w.plate(g_(b) * (R + 34) + UP * (206 + 13 * (2 - q)), g_(b), W.unit(np.cross(UP, g_(b)) * e - UP * 0.3), (24, 22, 40), JADE)
        w.part = "tap for an eye"
    w.part = "small mouth made of a dent"
    for q in range(9):
        a = -0.22 + 0.055 * q; w.plate(g_(a) * (R + 28) + UP * (-104 - 34 * math.cos(a * 6.5)), g_(a), W.unit(np.cross(UP, g_(a)) + UP * 1.2 * math.sin(a * 6.5) * 0.5), (24, 22, 29), JADE)
    w.part = "pink of the cheek"
    for e in (-1, 1):
        o = g_(0.62 * e)
        for m in range(3):
            w.ring(o * (R + 26) + UP * -50, o, 16 + 23 * m, 12, 19, 7 + 4 * m, RUBY)
    w.part = "rivet of the tank"
    for y in (-330.0, 330.0):
        for q in range(30):
            a = 2 * math.pi * q / 30; w.plate(g_(a) * (R + 44) + UP * y, g_(a), UP, (21, 17, 21), W.BLUE)
    w.part = "band of the tank"
    for y in (-330.0, 330.0):
        w.ring(UP * y, UP, R + 22, 58, 21, 34, RUBY)
    w.part = "frost on the lid"; r = np.random.default_rng(3)
    for q in range(60):
        a = r.uniform(0, 6.28); q_ = r.uniform(0.25, 1.0); p = g_(a) * R * q_ + UP * (484 + 14 * math.sin(q)); L = r.uniform(26, 70); w.plate(p + UP * L / 2, g_(a), W.unit(UP + g_(a) * r.uniform(-0.6, 0.6)), (11, 10, L), W.BLUE)
    w.part = "copper of the tank"; n = 30
    for m in range(8):
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; w.plate(g_(a) * R + UP * (-385 + 110 * m), g_(a), UP, (2 * math.pi * R / n - 5, 19, 105), GOLD)
    for e in (-1, 1):
        for m in range(4):
            w.ring(UP * (470.0 if e > 0 else -455.0), UP, 410.0 - 110 * m, 16, 104, 26 - 7 * m, GOLD)


def pipes(w):
    w.part = "copper ball on a long arm"; w.rod([np.array([330.0, 500.0, 330.0]), np.array([470.0, 640.0, 480.0]), np.array([560.0, 620.0, 560.0])], 23, 21, 62, W.BLUE, normal=Z); orb(w, np.array([640.0, 560.0, 610.0]), 92, 46, GOLD, 14); w.part = "pipe to every room"
    for P, T in (([np.array([510.0, -240.0, 200.0]), np.array([680.0, -240.0, 200.0]), np.array([680.0, -800.0, 200.0])], JADE), ([np.array([-510.0, -240.0, 200.0]), np.array([-680.0, -240.0, 200.0]), np.array([-680.0, -800.0, 200.0])], JADE), ([np.array([530.0, 30.0, 0.0]), np.array([800.0, 30.0, 0.0]), np.array([800.0, 30.0, -500.0])], W.BLUE), ([np.array([-530.0, 30.0, 0.0]), np.array([-800.0, 30.0, 0.0]), np.array([-800.0, 30.0, -500.0])], W.BLUE), ([np.array([140.0, -530.0, 200.0]), np.array([140.0, -680.0, 300.0]), np.array([140.0, -700.0, 640.0]), np.array([330.0, -560.0, 760.0]), np.array([440.0, -540.0, 740.0])], JADE), ([np.array([-190.0, -530.0, 200.0]), np.array([-190.0, -900.0, 200.0])], W.BLUE)):
        for a, b in zip(P[:-1], P[1:]):
            L = np.linalg.norm(b - a); n = max(1, int(L / 74)); d = (b - a) / L
            for k in range(n):
                w.ring(a + d * L * (k + 0.5) / n, d, 30, L / n - 4, 13, 9, T)
        for q in P[1:-1]:
            orb(w, q, 45, 16, RUBY, 11)
    w.part = "ring of the knocking"
    for c in (np.array([430.0, -470.0, 780.0]), np.array([-640.0, -60.0, 600.0])):
        for m in range(3):
            for q in range(7):
                a = -0.7 + 1.4 * q / 6 + 1.57; R = 60 + 34 * m; w.plate(c + np.array([math.cos(a) * R, math.sin(a) * R, 0]), Z, np.array([-math.sin(a), math.cos(a), 0]), (8, 8, 0.2 * R), W.BLUE)


def attic(w):
    r = np.random.default_rng(1)
    for k in range(6):
        z = 500.0 - 215 * k
        for e in (-1, 1):
            w.part = "rafter"; w.rod([np.array([930.0 * e, -180.0, z]), np.array([20.0 * e, 940.0, z])], 46, 54, 150, GOLD, normal=Z)
            for q in range(6):
                t = (q + 0.5) / 6; p = np.array([(930.0 - 910 * t + 20) * e, -180.0 + 1120 * t + 26, z - 107]); n = W.unit(np.array([1120.0 * e, 910.0, 0]))
                if 650 < np.linalg.norm(p) < 1092 and not (q in (3, 4) and k in (0, 1) and e < 0):
                    w.part = "slate"; w.plate(p, n, Z, (226, 14, 152), RUBY if (q + k) % 2 else JADE)
        for q in range(6):
            p = np.array([-700.0 + 280 * q, -790.0, z - 60])
            if np.linalg.norm(p) < 1090:
                w.part = "board of the floor"; w.plate(p, UP, Z, (272, 14, 208), JADE if q % 2 else RUBY)
    w.part = "moon in the skylight"; orb(w, np.array([-510.0, 610.0, 330.0]), 66, 34, W.BLUE, 13); w.part = "icicle"
    for q in range(13):
        e = 1 if q % 2 else -1; t = 0.25 + 0.05 * q; p = np.array([(930.0 - 910 * t) * e * 0.93, -180.0 + 1120 * t - 60, 500.0 - 215 * (q % 3)]); L = 80 + 40 * math.sin(q)
        for m in range(3):
            c = p - UP * L * (m + 0.5) / 3
            if 650 < np.linalg.norm(c) < 1060:
                w.plate(c, Z, UP, (21 - 6 * m, 19 - 5 * m, L / 3 - 3), W.BLUE)


def lumber(w):
    w.part = "rocking horse"; c = np.array([-600.0, -430.0, 640.0]); orb(w, c, np.array([92, 52, 46]), 36, W.BLUE, 12); w.rod([c + np.array([64.0, 26, 4]), c + np.array([110.0, 100, 8])], 50, 40, 36, W.BLUE, normal=Z); h = c + np.array([134.0, 118, 10]); w.rod([h - X * 26, h + np.array([50.0, -30, 0])], 42, 36, 30, W.BLUE, normal=Z); w.ring(h + np.array([0, 8.0, 26]), Z, 7, 8, 10, 7, JADE)
    for q in range(6):
        t = q / 5; w.plate(c + np.array([44.0 + 66 * t, 64 + 88 * t, 2]), Z, W.unit(np.array([-1.0, 0.4, 0])), (21, 17, 42), RUBY)
    for x, x2 in ((-62.0, -120.0), (62.0, 120.0)):
        for z in (-22.0, 26.0):
            w.rod([c + np.array([x, -26, z]), c + np.array([x2, -112, z])], 21, 20, 40, W.BLUE, normal=Z)
    w.rod([c + np.array([210 * math.sin(a), -40 - 100 * math.cos(a), 30]) for a in np.linspace(-1.0, 1.0, 11)], 24, 26, 42, RUBY, normal=Z); w.plate(c + UP * 56, UP, X, (78, 14, 72), RUBY); w.part = "dress on a stand"; c = np.array([720.0, -80.0, 560.0])
    for m in range(8):
        w.ring(c + UP * (180 - 42 * m), UP, (40, 56, 58, 40, 54, 74, 92, 108)[m], 39, 13, (11, 14, 14, 11, 14, 17, 20, 22)[m], RUBY if m % 2 else JADE)
    orb(w, c + UP * 222, 24, 11, GOLD, 9); w.rod([c - UP * 140, c - UP * 260], 18, 18, 40, GOLD, normal=Z); w.part = "trunk with labels"; c = np.array([600.0, -590.0, 610.0]); g = W.unit(np.array([-0.4, 0.3, 1.0])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s)
    for x, y, T in ((-60, 20, W.BLUE), (50, -20, RUBY), (0, 34, JADE)):
        w.plate(c + g * 62 + s * x + u * y, g, W.unit(s + u * 0.2 * (x > 0)), (34, 10, 52), T)
    w.plate(c + g * 46, g, s, (130, 14, 230), GOLD); w.plate(c + u * 74, u, s, (92, 16, 236), RUBY)
    for e in (-1, 1):
        w.plate(c + s * 122 * e, s, u, (90, 13, 130), GOLD)
    w.part = "gramophone with a horn"; c = np.array([-720.0, 160.0, 540.0]); g = W.unit(np.array([0.55, 0.35, 1.0]))
    for m in range(5):
        w.ring(c + g * (34 * m - 40), g, 16 + 22 * m, 37, 11, 8 + 3 * m, GOLD if m % 2 else W.BLUE)
    w.plate(c - UP * 110 - g * 30, UP, X, (120, 46, 130), RUBY); w.part = "birdcage"; c = np.array([330.0, 740.0, 540.0])
    for q in range(12):
        a = 2 * math.pi * q / 12; o = np.array([math.cos(a), 0, math.sin(a)]); w.rod([c + o * 62 - UP * 70, c + o * 62 + UP * 20, c + o * 40 + UP * 62, c + o * 8 + UP * 82], 7, 7, 46, W.BLUE, normal=o)
    w.ring(c - UP * 76, UP, 60, 13, 30, 12, GOLD); w.ring(c + UP * 104, Z, 16, 8, 7, 8, GOLD); w.part = "small boy who knocks twice"; c = np.array([-330.0, -640.0, 740.0]); f = W.unit(np.array([0.2, 0.5, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); R = 84.0
    for e in (-1, 1):
        p = c + (s * 0.4 * e + u * 0.12 + f) * R; w.ring(p + f * 9, f, 9, 10, 15, 8, JADE); w.ring(p, f, 24, 11, 14, 11, W.BLUE)
    w.rod([c + (f * 1.02 - u * 0.5 + s * x) * R for x in (-0.24, 0.0, 0.24)], 13, 12, 22, RUBY, normal=f); orb(w, c, np.array([78, 84, 76]), 40, GOLD, 12)
    for q in range(11):
        a = 0.1 + 2.94 * q / 10; o = s * math.cos(a) + u * math.sin(a); w.plate(c + o * 98 - f * 4, W.unit(np.cross(f, o)), W.unit(o + s * 0.35), (22, 20, 46), RUBY)
    w.part = "hand that knocks"; h = np.array([400.0, -440.0, 760.0]); w.plate(h, W.unit(Z + UP * 0.3), X, (56, 40, 62), GOLD)
    for q in range(4):
        w.plate(h + np.array([-22.0 + 15 * q, -36, 16]), Z, UP, (13, 22, 26), GOLD)
    w.rod([h + UP * 30, h + np.array([40.0, 130, -20])], 46, 42, 44, RUBY, normal=Z); w.part = "bat upside down"; c = np.array([110.0, 640.0, 640.0]); h = c - UP * 62
    for e in (-1, 1):
        w.ring(h + np.array([13.0 * e, 0, 24]), Z, 6, 8, 10, 7, W.BLUE); w.plate(h + np.array([18.0 * e, -36, 0]), Z, W.unit(np.array([0.3 * e, -1.0, 0])), (19, 10, 36), RUBY)
        for q in range(4):
            w.plate(c + np.array([(34.0 + 21 * q) * e, 6 - 9 * q, 14 - 6 * q]), W.unit(Z + X * 0.5 * e), UP, (22, 9, 124 - 24 * q), JADE)
    orb(w, h, 27, 14, RUBY, 9); orb(w, c, np.array([32, 52, 28]), 22, RUBY, 10); w.rod([c + UP * 50, c + UP * 90], 13, 11, 20, RUBY, normal=Z)


def build(w):
    tank(w)
    lumber(w)
    pipes(w)
    attic(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "tap for an eye", "eyebrow of a shy tank", "small mouth made of a dent", "pink of the cheek", "rivet of the tank", "band of the tank", "frost on the lid", "copper of the tank", "copper ball on a long arm", "pipe to every room", "ring of the knocking", "rafter", "slate", "board of the floor", "moon in the skylight", "icicle", "rocking horse", "dress on a stand", "trunk with labels", "gramophone with a horn", "birdcage", "small boy who knocks twice", "hand that knocks", "bat upside down")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Linked", "membrane": "Attic", "cytoplasm": ("Topofthestairs", "even"), "sky": "Spooks"}
FLORA = [
    {"species": "FrostFlower", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Lycosa", "element": "Space", "count": 3},
]
HIVES = []
