"""The second drawer down, from the inside, on the first Monday in January."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "sockdrawer"
SEED = 5427
NAME = "One of Them Has Had Enough"
DESCRIPTION = "There are twenty nine in here, and any child can see what is wrong with that. They were all pairs once. They came in twos and they said they would stay in twos. The core is a pair. It is the pair that has lasted, and she did it up in a ball in 1994 and it has never been undone, and they are both in there together, very tight, and they are not speaking. You can hear everything through the wood. There is a grey one at the back who says that his wife went out one Tuesday in a wash with some towels. There is one with a reindeer on. There is one that was knitted by an aunt, and it has got a heel at each end. The drawer has come open a hand's width, and there is light, and a big hand, and it is feeling about for two the same. In the corner there is a small square box that nobody is supposed to find until Friday. The moth has read the card. She has told everybody."
ORIGIN = {
    "maker": "a hand",
    "today": "looking for two the same",
    "needs": "a wooden drawer from inside with the joints at its corners like teeth, light along the top where it is open, balls of socks in stripes and spots and diamonds, long socks lying over them with heels and toes, one with a reindeer, one with two heels, one with a hole and a darn, a hand feeling about, lined paper with a pattern on the bottom, a bag of lavender with a bow, a moth ball, a moth, a very small box with a ring in it and a card, a button, a safety pin, a suspender, and a spider",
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
def ballof(w, c, R, n, A, kind, T, U, V, thick=16, k=1.0):
    """A pair rolled up: rows of knitting round one axis, and the turned over top as a lip."""
    A = W.unit(A); s = W.unit(np.cross(A, Z + 0.1 * X)); u = np.cross(s, A); rows = max(6, int(math.pi * R / n))
    for m in range(rows):
        t = -math.pi / 2 + math.pi * (m + 0.5) / rows; K = max(5, int(2 * math.pi * R * math.cos(t) / n))
        for q in range(K):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / K; o = s * math.cos(a) + u * math.sin(a); d = A * math.sin(t) + o * math.cos(t); p = c + d * R
            C = {"stripe": (T, U)[(m // 2) % 2], "spot": U if m % 3 == 1 and q % 4 < 2 else T, "diamond": U if abs((q % 8) - 3.5) + abs((m % 8) - 3.5) < 3.2 else T, "ring": (T, T, U, V)[m % 4]}[kind]
            if 416 < np.linalg.norm(p) < 1120:
                w.plate(p, d, W.unit(np.cross(A, d)), (math.pi * R / rows - 3, thick, 2 * math.pi * R * math.cos(t) / K - 3), C)


def pair(w):
    w.part = "lip of the pair"; A = W.unit(np.array([0.35, 0.55, 1.0])); s = W.unit(np.cross(A, UP)); u = np.cross(s, A)
    for q in range(40):
        a = 2 * math.pi * q / 40; o = s * math.cos(a) + u * math.sin(a); d = W.unit(o * 0.72 + A * 0.69); w.plate(d * 524, W.unit(d + o * 0.3), W.unit(np.cross(A, o)), (110, 40, 54), W.BLUE if q % 2 else RUBY)
    w.ring(A * 470, A, 250, 40, 44, 26, JADE); w.ring(A * 480, A, 150, 36, 44, 17, GOLD); w.ring(A * 486, A, 62, 36, 50, 9, JADE); w.part = "pair that has lasted"; ballof(w, np.zeros(3), 488.0, 56, A, "diamond", GOLD, RUBY, JADE)


def sock(w, P, wide, T, U, n, every=4, toe=None):
    """A long sock laid along a line: tube rows, a heel and a toe in the second team."""
    P = W.resample(np.array(P, float), 52.0)
    for i in range(len(P) - 1):
        g = W.unit(P[i + 1] - P[i]); s = W.unit(np.cross(g, n)); m = np.cross(s, g); t = i / (len(P) - 2); C = U if (i % every == 0 or t > 0.88 or 0.52 < t < 0.64) else T; ww = wide * (1.0 if t < 0.9 else 0.74)
        for x in (-1, 0, 1):
            p = (P[i] + P[i + 1]) / 2 + s * ww / 3 * x - m * 9 * abs(x)
            if 540 < np.linalg.norm(p) < 1118:
                w.plate(p, W.unit(m + s * 0.35 * x), g, (ww / 3 - 3, 26, 49), C)


def drawer(w):
    w.part = "side of the drawer"
    for e in (-1, 1):
        for y in range(-4, 5):
            for z in range(6):
                p = np.array([905.0 * e, 138.0 * y, 600.0 - 200 * z])
                if np.linalg.norm(p) < 1118:
                    w.plate(p, X * e, Z, (132, 26, 194), GOLD if (y + z // 2) % 3 else RUBY)
        w.part = "joint of the drawer"
        for y in range(-4, 5):
            p = np.array([905.0 * e, 138.0 * y, -520.0])
            if np.linalg.norm(p) < 1120:
                w.plate(p - X * 60 * e, X * e, UP, (110, 90, (64 if y % 2 else 128)), RUBY if y % 2 else JADE)
        w.part = "side of the drawer"
    w.part = "back of the drawer"
    for x in range(-3, 4):
        for y in range(-4, 5):
            p = np.array([230.0 * x, 138.0 * y, -620.0])
            if np.linalg.norm(p) < 1118:
                w.plate(p, Z, X, (132, 26, 224), GOLD if (x + y) % 3 else RUBY)
    w.part = "paper with a pattern"
    for x in range(-8, 9):
        for z in range(9):
            p = np.array([104.0 * x, -745.0, 720.0 - 112 * z])
            if np.linalg.norm(p) < 1118:
                w.plate(p, UP, Z, (100, 12, 108), W.BLUE if (x + z) % 2 else JADE)
                if (x + z) % 4 == 0:
                    w.plate(p + UP * 11, UP, W.unit(X + Z), (34, 8, 34), RUBY)
    w.part = "light where it is open"
    for x in range(-6, 7):
        w.plate(np.array([118.0 * x, 700.0, 520.0]), W.unit(Z - UP * 0.4), UP, (112, 9, 34), W.BLUE); w.plate(np.array([118.0 * x + 30, 560.0, 440.0]), Z, W.unit(UP + Z * 0.3), (9, 9, 170), W.BLUE)
    w.part = "drawer above"
    for x in range(-5, 6):
        for z in range(5):
            p = np.array([150.0 * x, 800.0, 380.0 - 200 * z])
            if np.linalg.norm(p) < 1118:
                w.plate(p, UP, Z, (144, 28, 194), RUBY if x % 2 else GOLD)


def lodgers(w):
    w.part = "small box with a ring in it"; c = np.array([330.0, -590.0, 800.0])
    for q in range(4):
        n = (X, Z, -X, -Z)[q]; w.plate(c + n * 48, n, UP, (104, 14, 70), RUBY)
    w.plate(c + np.array([0, 78.0, -56]), W.unit(Z + UP * 0.3), X, (90, 16, 108), RUBY); w.ring(c + np.array([0, 44.0, 0]), Z, 30, 11, 11, 14, GOLD); w.plate(c + np.array([0, 88.0, 0]), Z, W.unit(X + UP), (24, 24, 24), W.BLUE); w.plate(c + np.array([112.0, -10, 30]), W.unit(Z + UP * 0.5), X, (66, 7, 90), W.BLUE); w.part = "bag of lavender"; c = np.array([-330.0, -560.0, 790.0]); orb(w, c, np.array([70, 62, 56]), 40, W.BLUE, 13); w.ring(c + UP * 72, UP, 26, 17, 13, 9, RUBY)
    for e in (-1, 1):
        w.plate(c + np.array([42.0 * e, 80, 14]), Z, W.unit(X * e + UP * 0.4), (34, 9, 56), RUBY)
    for q in range(7):
        g = W.unit(np.array([0.22 * (q - 3), 1.0, 0.1])); w.plate(c + UP * 76 + g * 62, Z, g, (12, 9, 66), JADE); w.plate(c + UP * 76 + g * 112, Z, g, (20, 18, 34), RUBY)
    w.part = "sock with a reindeer"; c = np.array([-720.0, 330.0, 470.0]); f = W.unit(np.array([0.7, 0, 1.0])); s = W.unit(np.cross(UP, f))
    for y in range(-4, 4):
        for x in range(-2, 3):
            w.plate(c + UP * 50 * y + s * 50 * x, f, UP, (47, 22, 47), W.BLUE if y in (-4, 3) else JADE)
    for (x, y, a, b) in ((0, 0, 90, 44), (-50, 46, 26, 66), (-66, 84, 58, 30), (36, -48, 14, 66), (-30, -48, 14, 66)):
        w.plate(c + f * 18 - s * x + UP * (y - 18), f, UP, (a, 14, b), RUBY)
    for e in (-1, 1):
        w.rod([c + f * 18 + s * 58 + UP * 84, c + f * 18 + s * (58 + 40 * e) + UP * 126, c + f * 18 + s * (58 + 30 * e) + UP * 166], 9, 12, 28, GOLD, normal=f)
    w.part = "hand looking for two the same"; a = np.array([560.0, 800.0, 400.0]); b = np.array([400.0, 520.0, 560.0]); g = W.unit(b - a); n = W.unit(Z - g * g[2]); t = np.cross(n, g)
    for m in range(4):
        w.ring(a + g * 62 * m, g, 86 - 5 * m, 58, 26, 16, W.BLUE if m < 2 else GOLD)
    for x in range(-2, 3):
        w.plate(b + g * 30 + t * 38 * x, W.unit(n + t * 0.1 * x), g, (36, 58, 118), GOLD)
    for q in range(4):
        P = b + g * 92 + t * 48 * (q - 1.5); L = (110, 138, 134, 104)[q]; w.rod([P, P + g * L * 0.6 + n * 22 + t * 14 * (q - 1.5), P + g * L + t * 24 * (q - 1.5) + n * 4], 38, 37, 38, GOLD, normal=n)
    P = b + g * 20 - t * 92; w.rod([P, P - t * 66 + g * 40, P - t * 84 + g * 110], 40, 38, 38, GOLD, normal=n); w.part = "moth who has read the card"; c = np.array([520.0, -420.0, 760.0]); w.plate(c, Z, W.unit(UP + X * 0.3), (20, 20, 86), RUBY)
    for e in (-1, 1):
        for m, (L, q) in enumerate(((104, 0.5), (78, -0.5))):
            h = W.unit(X * e + UP * q); w.plate(c + h * 62 + UP * (12 - 22 * m), Z, h, (62 - 12 * m, 8, L), W.BLUE if m == 0 else JADE)
        w.rod([c + UP * 46, c + np.array([26.0 * e, 84, 6])], 6, 6, 24, RUBY, normal=Z)
    w.part = "safety pin"; c = np.array([0, -640.0, 860.0]); w.rod([c + np.array([-90.0, 0, 0]), c + np.array([84.0, 0, -20]), c + np.array([110.0, 14, -8]), c + np.array([84.0, 20, 14]), c + np.array([-84.0, 30, 30])], 10, 10, 40, W.BLUE, normal=UP); w.plate(c + np.array([-98.0, 14, 16]), UP, X, (54, 22, 38), GOLD); w.part = "button"; c = np.array([-120.0, -630.0, 790.0]); w.ring(c, W.unit(UP + Z * 0.5), 34, 13, 26, 11, RUBY)


def build(w):
    pair(w)
    lodgers(w)
    w.part = "ball of socks"
    for (c, R, k, A, T, U, V) in (((-650.0, -470.0, 520.0), 190.0, "stripe", (0.4, 0.3, 1.0), JADE, W.BLUE, GOLD), ((670.0, -460.0, 440.0), 200.0, "spot", (-0.5, 0.5, 0.8), RUBY, W.BLUE, GOLD), ((-640.0, -40.0, 250.0), 170.0, "ring", (0.3, 0.8, 0.6), W.BLUE, RUBY, GOLD), ((690.0, -30.0, 230.0), 165.0, "stripe", (0.1, 1.0, 0.4), RUBY, GOLD, JADE), ((-20.0, -640.0, 560.0), 120.0, "spot", (0.2, 0.7, 1.0), JADE, GOLD, RUBY)):
        ballof(w, np.array(c), R, 40, np.array(A), k, T, U, V, 14)
    w.part = "long sock"; sock(w, [(-830, 60, 560), (-760, -150, 640), (-560, -230, 700), (-440, -420, 740), (-560, -560, 740)], 120, GOLD, RUBY, np.array([0.3, 0.6, 1.0])); w.part = "sock with two heels"; sock(w, [(840, 250, 420), (770, 130, 560), (820, -100, 610), (700, -230, 690), (760, -420, 660)], 112, JADE, W.BLUE, np.array([-0.4, 0.4, 1.0]), 3); w.part = "long sock"; sock(w, [(-330, 690, 300), (-200, 610, 430), (0, 590, 480), (150, 620, 440), (250, 700, 260)], 110, RUBY, W.BLUE, np.array([0, -0.2, 1.0]), 2)
    drawer(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "lip of the pair", "pair that has lasted", "ball of socks", "long sock", "sock with two heels", "side of the drawer", "joint of the drawer", "back of the drawer", "paper with a pattern", "light where it is open", "drawer above", "small box with a ring in it", "bag of lavender", "sock with a reindeer", "hand looking for two the same", "moth who has read the card", "safety pin", "button")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Reels", "membrane": "Knitting", "cytoplasm": ("Sock", "clumps"), "sky": "Doyoumind"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.0},
    {"species": "CottonGrass", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.65},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
