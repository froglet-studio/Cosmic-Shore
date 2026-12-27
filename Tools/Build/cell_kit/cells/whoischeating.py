"""The swimming baths on Tuesday, during the badge for one length, seen from the bottom."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "whoischeating"
SEED = 5569
NAME = "You Can Tell Who Is Cheating"
DESCRIPTION = "From up there it all looks very good. Mrs Tidmarsh is walking along the edge with the long pole, and she has counted twelve heads going the right way, twelve pairs of arms, and a good deal of puffing. From down here you can see the legs. There are eleven lots of kicking. Then there is one lot that is walking. He is doing the arms beautifully. He has been doing them since the shallow end, on his toes, and he has got a very calm look on his face, for somebody with a cramp in the foot. The core is the beach ball that nobody will own up to. On the bottom there is a brick in pyjamas, a watch that has stopped, two pairs of goggles and a set of teeth. The deep end starts in about four steps. He does not know that yet. The brick does."
ORIGIN = {
    "maker": "the one who is third from the end",
    "today": "who has got one foot on the bottom",
    "needs": "a beach ball as big as the pool with wide stripes, the top of the water with gaps of light, swimmers in striped costumes who kick their legs, one who walks along the bottom, arms, floats, a floor of tiles with dark lanes, walls of tiles, steps with a rail, a teacher with a whistle and a long pole who looks down, a brick in striped pyjamas, a watch, goggles and a set of teeth",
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
TOP = 470.0


def beach_ball(w):
    w.part = "beach ball"; A = W.unit(np.array([0.35, 0.80, 0.45])); B = W.unit(np.cross(A, Z)); C = np.cross(A, B)
    for m in range(13):
        v = -1.26 + 0.21 * m; R = 482 * math.cos(v); n = 24 if abs(v) < 0.75 else 12
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; d = (B * math.cos(a) + C * math.sin(a)) * math.cos(v) + A * math.sin(v); k = int(6 * (q + 0.5) / n); w.plate(d * 480, d, -B * math.sin(a) + C * math.cos(a), (94, 15, 2 * math.pi * R / n - 7), (GOLD, W.BLUE, RUBY, W.BLUE, JADE, W.BLUE)[k])
    for e in (-1, 1):
        w.ring(A * 490 * e, A, 50, 16, 50, 12, W.BLUE)


def leg(w, a, b, c, foot, t):
    """A leg from the hip a by the knee b to the heel c, with a foot along `foot`."""
    n = W.unit(np.cross(W.unit(b - a) + X * 0.01, UP + Z * 0.3)); w.part = "leg of a swimmer"; w.rod([a, a + (b - a) * 0.55, b, b + (c - b) * 0.55, c], 36, 34, 48, t, normal=n, taper=lambda q: 1.15 - 0.45 * q); w.part = "foot"; w.rod([c + foot * 14, c + foot * 50, c + foot * 88], 34, 18, 34, t, normal=np.cross(foot, X) if abs(foot[0]) < 0.8 else UP, taper=lambda q: 0.9 + 0.5 * q)


def swimmer(w, p, d, ph, t, o):
    """p is the middle of the body at the top of the water, d is the way that the swimmer goes."""
    s = W.unit(np.cross(UP, d)); w.part = "costume of a swimmer"
    for m in range(5):
        w.ring(p + d * (36 * m - 70) - UP * (14 - 3 * m), d, (34, 40, 40, 44, 40)[m], 33, 14, 10, o if m % 2 else t)
    for e in (-1, 1):
        k = math.sin(ph) * e; h = p - d * 92 + s * 25 * e - UP * 18; b = h - d * (74 - 10 * abs(k)) - UP * (52 + 46 * k); c = b - d * (84 + 14 * k) - UP * (36 - 50 * k); leg(w, h, b, c, W.unit(-d * 0.8 - UP * 0.6), W.BLUE if t != W.BLUE else GOLD); w.part = "arm of a swimmer"; j = math.cos(ph) * e; a = p + d * 72 + s * 50 * e; w.rod([a, a + d * 60 + s * 26 * e - UP * (22 + 26 * j), a + d * 128 - s * 8 * e - UP * (30 + 52 * j)], 25, 23, 46, W.BLUE if t != W.BLUE else GOLD, normal=UP)


def cheat(w):
    p = np.array([430.0, 300.0, 520.0]); d = W.unit(np.array([-0.93, 0, 0.36])); s = W.unit(np.cross(UP, d)); w.part = "one who walks"
    for m in range(7):
        w.ring(p + UP * (34 * m - 80), UP, (56, 58, 58, 54, 52, 56, 56)[m], 31, 15, 12, GOLD if m % 2 else RUBY)
    for e, K, C in ((1, (62, -300, 0), (22, -790, 0)), (-1, (90, -270, 0), (-10, -560, 0))):
        h = p - UP * 98 + s * 30 * e; b = p + d * K[0] + UP * K[1] + s * 32 * e; c = p + d * C[0] + UP * C[1] + s * 32 * e; w.rod([h, h + (b - h) * 0.5, b, b + (c - b) * 0.33, b + (c - b) * 0.66, c], 46, 44, 62, GOLD, normal=d, taper=lambda q: 1.15 - 0.4 * q); f = W.unit(d - UP * (0.12 if e > 0 else 0.7)); w.rod([c - UP * 26 + f * 8, c - UP * 28 + f * 58, c - UP * 28 + f * 108], 46, 24, 48, GOLD, normal=UP)
        for q in range(4):
            w.plate(c - UP * 28 + f * 146 + s * (12 * q - 18), UP, f, (10, 16, 20), W.BLUE)
    for e in (-1, 1):
        a = p + UP * 112 + s * 58 * e; w.rod([a, a + d * 80 + s * 50 * e + UP * 22, a + d * 170 + s * 34 * e + UP * 28], 30, 28, 56, GOLD, normal=UP)


def bath(w):
    cheat(w); T = (RUBY, GOLD, RUBY, W.BLUE, GOLD)
    for q, (x, z, ph, y) in enumerate(((-420.0, 560.0, 0.6, 300), (-640.0, 400.0, 2.4, 310), (-470.0, 240.0, 4.0, 350), (-740.0, 90.0, 1.4, 330), (-560.0, -160.0, 5.2, 380), (640.0, 210.0, 2.0, 340), (770.0, 0.0, 0.2, 340), (560.0, -220.0, 3.6, 420), (-120.0, 660.0, 1.2, 330), (-200.0, -640.0, 1.0, 420), (240.0, -640.0, 3.0, 420))):
        swimmer(w, np.array([x, float(y), z]), W.unit(np.array([-0.95 if q % 2 else -0.8, 0, 0.3 + 0.2 * (q % 3)])), ph, T[q % 5], W.BLUE if T[q % 5] != W.BLUE else RUBY)
    w.part = "teacher"; h = np.array([330.0, 700.0, 540.0]); f = W.unit(np.array([-0.1, -0.35, 0.92])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.ring(h + f * 58 + s * 21 * e + u * 8, f, 15, 12, 10, 9, RUBY); w.plate(h + f * 61 + s * 21 * e + u * 6, f, u, (9, 8, 10), W.BLUE)
    w.plate(h + f * 60 - u * 24, f, s, (9, 8, 26), RUBY); orb(w, h, 54, 22, GOLD, 10); w.part = "hair of the teacher"; orb(w, h + UP * 66 - f * 18, 40, 15, RUBY, 10); w.part = "whistle"; w.ring(h + f * 78 - u * 62, X, 13, 20, 12, 8, W.BLUE); w.part = "long pole"; w.rod([np.array([200.0, 830.0, 520.0]), np.array([150.0, 690.0, 545.0]), np.array([100.0, 540.0, 570.0])], 14, 14, 62, GOLD, normal=X); w.part = "top of the water"
    for i in range(-9, 10):
        for j in range(-9, 8):
            p = np.array([i * 108.0 + (54 if j % 2 else 0), TOP + 16 * math.sin(i * 1.3 + j * 0.9), j * 104.0])
            if (i * 3 + j * 5) % 4 == 0 or (abs(p[0] - 222) < 150 and 590 < p[2] < 860) or (i + 2 * j) % 5 == 0 or np.linalg.norm(p) > 1040 or math.hypot(p[0], p[2]) < 190:
                continue
            n = W.unit(np.array([-0.16 * math.cos(i * 1.3 + j * 0.9), 1, -0.12 * math.cos(i * 1.3 + j * 0.9)])); w.plate(p, n, X, (88, 9, 92), JADE if (i + j) % 3 else W.BLUE)
    w.part = "steps"; x = -830.0
    for z in (400.0, 490.0):
        w.rod([np.array([x, y, z]) for y in np.linspace(-420, 420, 9)], 14, 14, 98, GOLD, normal=Z)
    for m in range(7):
        w.plate(np.array([x, -380 + 120.0 * m, 445.0]), UP, Z, (44, 14, 74), W.BLUE)
    w.part = "wall of tiles"
    for e in (-1, 1):
        for j in range(12):
            for m in range(7):
                p = np.array([890.0 * e, -500 + 132.0 * m, 560.0 - 132 * j])
                if np.linalg.norm(p) < 1050:
                    w.plate(p, X, UP, (124, 13, 124), RUBY if m == 5 else W.BLUE if (j + m) % 2 else JADE)
    w.part = "brick in pyjamas"; c = np.array([-290.0, GROUND + 48, 640.0]); d = W.unit(np.array([0.95, 0, 0.3]))
    for m in range(6):
        w.ring(c + d * (28 * m - 70), d, 50, 25, 13, 4, GOLD if m % 2 else RUBY)
    for m in range(3):
        w.ring(c + d * (28 * m - 14) + UP * 42 + W.unit(np.cross(UP, d)) * 30, Z, 7, 8, 7, 6, W.BLUE)
    w.part = "watch"; c = np.array([-40.0, GROUND + 24, 730.0]); w.ring(c, UP, 34, 16, 14, 12, GOLD); w.plate(c, UP, X, (36, 12, 36), W.BLUE)
    for e in (-1, 1):
        w.rod([c + X * 48 * e, c + X * 84 * e, c + X * 118 * e], 26, 8, 36, RUBY, normal=UP)
    w.part = "goggles"
    for c, t in ((np.array([200.0, GROUND + 26, 760.0]), JADE), (np.array([-560.0, GROUND + 26, 480.0]), GOLD)):
        for e in (-1, 1):
            w.ring(c + X * 34 * e, W.unit(UP + Z * 0.5), 26, 16, 13, 10, t); w.plate(c + X * 34 * e, W.unit(UP + Z * 0.5), X, (26, 8, 26), W.BLUE)
        w.rod([c + X * 66, c + X * 90 - Z * 40, c - Z * 74, c - X * 90 - Z * 40, c - X * 66], 14, 9, 40, RUBY, normal=UP)
    w.part = "set of teeth"; c = np.array([60.0, GROUND + 34, 640.0])
    for y, r in ((0, 40), (38, 38)):
        for q in range(7):
            a = 0.35 + 0.41 * q; w.plate(c + UP * y + np.array([math.cos(a) * r, 0, math.sin(a) * r]), np.array([math.cos(a), 0, math.sin(a)]), UP, (15, 13, 22), W.BLUE)
        w.rod([c + UP * (y - 18 if y == 0 else y + 18) + np.array([math.cos(a) * r, 0, math.sin(a) * r]) for a in (0.2, 0.9, 1.57, 2.24, 2.94)], 14, 18, 28, RUBY, normal=UP)
    w.part = "tile of the floor"
    for i in range(-8, 9):
        for j in range(16):
            p = np.array([i * 108.0, GROUND, 800.0 - 108 * j])
            if np.linalg.norm(p) < 1052:
                w.plate(p, UP, X, (102, 14, 102), RUBY if i in (-6, -2, 2, 6) else W.BLUE if (i + j) % 2 else JADE)


def build(w):
    beach_ball(w)
    bath(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "beach ball", "leg of a swimmer", "foot", "costume of a swimmer", "arm of a swimmer", "one who walks", "teacher", "hair of the teacher", "whistle", "long pole", "top of the water", "steps", "wall of tiles", "brick in pyjamas", "watch", "goggles", "set of teeth", "tile of the floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Splash", "membrane": "Highdive", "cytoplasm": ("Backflip", "streams"), "sky": "Shallows"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Otter", "element": "Mass", "count": 3},
    {"species": "Penguin", "element": "Time", "count": 3},
    {"species": "Pike", "element": "Charge", "count": 4},
    {"species": "Dragonfly", "element": "Space", "count": 4},
]
HIVES = []
