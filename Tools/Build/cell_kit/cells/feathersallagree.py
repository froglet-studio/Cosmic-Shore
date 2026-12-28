"""The inside of a pillow, on the left hand side of the bed, at ten past three in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "feathersallagree"
SEED = 5531
NAME = "The Feathers All Agree"
DESCRIPTION = "People think that it is the head. It is not the head. The core is the dent that the head makes, from underneath, and it has been snoring since eleven. There are nine thousand feathers in here and every night they have a meeting. They have to choose the dream. It is not easy, because they are all goose, and what a goose would like is a long flat field with some water in it. They have sent that one up a good many times. The head never remembers it. So tonight somebody has said, what about the one with the ship, and somebody has said, he had the ship on Monday. There is one with a stair that goes up and does not stop. There is one with a fish who has got a hat on. They have put the ship on the stair and they have put the fish in charge. A small feather at the back has asked if he could be late for something, and with no trousers on, and they have all agreed. They always put that in. It is the only one that they do for themselves."
ORIGIN = {
    "maker": "the goose",
    "today": "who sends her love",
    "needs": "a great round dent in striped cloth that hangs down from above, with a row of stitches and a button, walls of striped ticking that bend round you and pull in at a seam, hundreds of feathers with a curved shaft and rows of barbs that lie on the floor, stand in rows and drift, a feather that stands up to speak, and small round dreams that float up in a line, with a ship, a stair, a fish with a hat, a moon and a pair of trousers in them",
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
def feather(w, c, u, n, L, t, t2, pairs=9):
    """A feather whose shaft starts at C and goes along U, flat to N, L long."""
    s = W.unit(np.cross(n, u)); P = [c + u * L * k / 6 + s * 0.10 * L * math.sin(math.pi * k / 6) for k in range(7)]; w.rod(P, 7 + L * 0.018, 7, L / 6.2, W.BLUE if t != W.BLUE else GOLD, normal=n)
    for q in range(pairs):
        k = 0.24 + 0.72 * q / (pairs - 1); p = c + u * L * k + s * 0.10 * L * math.sin(math.pi * k); b = L * 0.27 * math.sin(math.pi * min(1, 0.18 + 0.80 * (k - 0.2))) ** 0.7
        for e in (-1, 1):
            d = W.unit(s * e + u * 0.75); w.plate(p + d * (b * 0.5 + 7), W.unit(n + s * 0.25 * e), d, (L * 0.066, 5, b), t if q < pairs - 3 else t2)


def dent(w):
    w.part = "button"; f = lambda x, y, r: np.array([x, y, math.sqrt(max(60.0, r * r - x * x - y * y))]); p = f(0, -40.0, 520); g = W.unit(p); w.ring(p, g, 62, 24, 26, 16, RUBY)
    for k in range(4):
        a = math.pi / 4 + math.pi * k / 2; w.ring(p + g * 6 + np.array([math.cos(a) * 24, math.sin(a) * 24, 0]), g, 9, 14, 8, 7, W.BLUE)
    w.part = "fold round the button"
    for q in range(14):
        a = 2 * math.pi * q / 14; P = [f(math.cos(a) * r, -40 + math.sin(a) * r, 506) for r in (110.0, 165.0, 220.0 + 36 * (q % 2))]; w.rod(P, 15, 14, 50, GOLD, normal=Z, taper=lambda t: 1 - 0.6 * t)
    w.part = "stitch of the seam"
    for q in range(34):
        a = 2 * math.pi * q / 34; y = 236.0; r = math.sqrt(508.0 ** 2 - y * y); d = np.array([math.cos(a) * r, y + 14 * (-1) ** q, math.sin(a) * r]); w.plate(d, W.unit(d), W.unit(UP + 0.5 * np.array([-math.sin(a), 0, math.cos(a)])), (13, 15, 58), RUBY)
    w.part = "striped dent"
    for m in range(16):
        b = -1.42 + 0.186 * m; R = 490 * math.cos(b); n = 24
        if R < 90:
            n = 6
        elif R < 200:
            n = 12
        for q in range(n):
            a = 2 * math.pi * q / n; d = np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]); w.plate(d * 484, d, np.array([-math.sin(a), 0, math.cos(a)]), (88, 11, 2 * math.pi * abs(R) / n - 5), JADE if q % 2 and n == 24 else W.BLUE)
    w.part = "cloth it hangs from"
    for q in range(26):
        a = 2 * math.pi * q / 26; d = np.array([math.cos(a), 0, math.sin(a)]); P = [d * 440 + UP * 330, d * 520 + UP * 480, d * 660 + UP * 590, d * 790 + UP * 640]
        for i in range(3):
            c = (P[i] + P[i + 1]) / 2; u = W.unit(P[i + 1] - P[i]); 
            if np.linalg.norm(c) > 560:
                w.plate(c, W.unit(np.cross(u, np.array([-d[2], 0, d[0]]))), u, (2 * math.pi * np.linalg.norm([c[0], c[2]]) / 26 - 6, 10, np.linalg.norm(P[i + 1] - P[i]) - 6), JADE if q % 2 else W.BLUE)


def ticking(w):
    w.part = "striped wall"
    for e in (-1, 1):
        for q in range(9):
            b = -1.0 + 0.25 * q
            for m in range(11):
                z = 640.0 - 130 * m; R = math.sqrt(max(0, 1040.0 ** 2 - z * z)); k = 1 - 0.30 * abs(b) ** 2; p = np.array([math.cos(b * 0.95) * R * e, math.sin(b * 0.95) * R * 0.80, z])
                if 640 < np.linalg.norm(p) < 1075:
                    w.plate(p, W.unit(p * np.array([1, 1.4, 0.6])), Z, (150, 12, 124), W.BLUE if q % 2 == 0 else RUBY if q in (1, 7) else GOLD)
    w.part = "seam of the pillow"
    for e in (-1, 1):
        for m in range(18):
            z = 700.0 - 80 * m; R = math.sqrt(max(0, 1010.0 ** 2 - z * z)); p = np.array([R * e, 10.0 * (-1) ** m, z]); w.plate(p, W.unit(p), W.unit(UP + Z * 0.6), (15, 16, 74), RUBY)


def dreams(w):
    D = [(-300, -330, 730), (-470, -170, 690), (-560, 40, 620), (-500, 260, 590), (-330, 440, 540)]
    for k, (x, y, z) in enumerate(D):
        c = np.array([float(x), float(y), float(z)]); g = W.unit(np.array([-x * 0.3, 0, 900.0])); s = W.unit(np.cross(UP, g)); w.part = "small dream"
        if k == 0:
            for m in range(3):
                w.plate(c - UP * (22 + 13 * m), g, s, (12, 30, 104 - 22 * m), GOLD)
            w.rod([c - UP * 14, c + UP * 58], 7, 7, 34, GOLD, normal=g)
            for m in range(3):
                w.plate(c + UP * (6 + 18 * m) + s * 21, g, s, (15, 7, 44 - 12 * m), RUBY); w.plate(c + UP * (6 + 18 * m) - s * 18, g, s, (15, 7, 34 - 9 * m), RUBY)
        elif k == 1:
            for m in range(6):
                w.plate(c + s * (50 - 20 * m) + UP * (-44 + 17 * m), UP, g, (18, 10, 40), JADE if m % 2 else W.BLUE)
        elif k == 2:
            orb(w, c, np.array([44, 26, 18]), 15, GOLD, 9); w.plate(c + s * -58, g, UP, (22, 8, 50), RUBY); w.ring(c + s * 12 + UP * 30, UP, 22, 7, 13, 9, JADE); w.ring(c + s * 12 + UP * 46, UP, 13, 24, 8, 8, JADE)
        elif k == 3:
            for q in range(8):
                a = 1.1 + 4.1 * q / 7; w.plate(c + (s * math.cos(a) + UP * math.sin(a)) * 42, g, -s * math.sin(a) + UP * math.cos(a), (31 - 5 * abs(q - 3.5), 9, 24), GOLD)
        else:
            w.plate(c + UP * 34, g, s, (22, 14, 68), RUBY)
            for e in (-1, 1):
                w.rod([c + s * 19 * e + UP * 20, c + s * 26 * e - UP * 52], 28, 14, 34, RUBY, normal=g)
        w.part = "edge of a dream"; w.ring(c, g, 88, 12, 13, 26, W.BLUE); w.ring(c + g * 6 + (UP - s) * 74, g, 13, 9, 9, 8, W.BLUE)
        w.part = "small bubble"
        if k < 4:
            n = np.array(D[k + 1], float); orb(w, c + (n - c) * 0.5 + Z * 20 - X * 30, 13, 7, W.BLUE, 7)


def down(w):
    r = np.random.default_rng(14); w.part = "feather that speaks"; feather(w, np.array([210.0, -560.0, 700.0]), W.unit(np.array([-0.10, 1.0, -0.12])), W.unit(np.array([-0.15, 0.1, 1.0])), 420, W.BLUE, GOLD, 12); w.part = "feather in the front row"
    for q in range(7):
        x = -470.0 + 128 * q
        if 90 < x < 330:
            continue
        a = r.uniform(-0.25, 0.25); feather(w, np.array([x, -560.0 + 10 * (q % 2), 640.0 - 0.0002 * x * x]), W.unit(np.array([math.sin(a), 1.0, -0.2])), W.unit(np.array([0.2 * math.sin(q), 0.2, 1.0])), 200 + 40 * (q % 3), (RUBY, W.BLUE, JADE)[q % 3], (GOLD, RUBY, W.BLUE)[q % 3], 7)
    w.part = "feather that drifts"
    for q in range(34):
        for _ in range(60):
            p = np.array([r.uniform(-900, 900), r.uniform(-520, 620), r.uniform(-650, 640)]); R = np.linalg.norm(p)
            if 700 < R < 930 and (abs(p[0]) > 380 or p[1] < -330) and not (p[0] < -200 and p[2] > 420 and p[1] > -420):
                break
        u = W.unit(r.normal(size=3) + np.array([0, 0.3, 0])); n = W.unit(np.cross(u, W.unit(r.normal(size=3)))); n = n if n[2] > 0 else -n; L = r.uniform(130, 220); T = (W.BLUE, GOLD, JADE, RUBY)[q % 4]; feather(w, p - u * L / 2, u, n, L, T, GOLD if T != GOLD else W.BLUE, 6)
    w.part = "down on the floor"
    for q in range(60):
        for _ in range(60):
            p = np.array([r.uniform(-820, 820), -600.0 + r.uniform(-16, 26), r.uniform(-700, 640)])
            if 640 < np.linalg.norm(p) < 1000:
                break
        a = r.uniform(0, 6.28); feather(w, p, np.array([math.cos(a), 0.10, math.sin(a)]), UP, r.uniform(110, 170), (W.BLUE, JADE, GOLD, RUBY)[q % 4], (GOLD, W.BLUE, RUBY, W.BLUE)[q % 4], 5)


def build(w):
    dent(w)
    dreams(w)
    down(w)
    ticking(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "button", "fold round the button", "stitch of the seam", "striped dent", "cloth it hangs from", "small dream", "edge of a dream", "small bubble", "feather that speaks", "feather in the front row", "feather that drifts", "down on the floor", "striped wall", "seam of the pillow")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Twentymattresses", "cytoplasm": ("Bedtime", "streams"), "sky": "Shehasbeenreadysincesix"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
