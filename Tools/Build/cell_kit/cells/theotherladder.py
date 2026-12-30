"""The very top of a church steeple, a hundred and ninety feet up, on a Thursday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, seen, line

KEY = "theotherladder"
SEED = 5475
NAME = "They Have Sent for the Other Ladder"
DESCRIPTION = "There are eleven ladders. They are tied one on top of another, all the way up, and the last one is too short. The core is the ball. It is copper, and it wants painting gold, and it is a good deal bigger than it looks from the churchyard. There is a time box in it from 1887. The cock on the top has stuck pointing at the brewery, and the vicar would like that seen to first. The steeplejack is called Winifred. She has got one arm round the ball, and she has got the brush in her teeth. The jackdaws have moved her sandwiches. They have not eaten them. They have just moved them to the other side. She can see four counties, and her own washing, and it has started to rain on it. Everybody that she knows is down there with their mouth open."
ORIGIN = {
    "maker": "the jackdaws",
    "today": "who have just moved the sandwiches to the other side",
    "needs": "a copper ball with seams and rivets that is half painted gold, a weather cock with a comb and a great tail, four arms with letters on for the winds, a spire with rows of slates that gets wider as it goes down, ladders tied one above another with rope, a woman with one arm round the ball and a brush in her teeth, a pot of paint on a hook with drips, a plank on two ropes with a flask on it, jackdaws, a packet of sandwiches in the wrong place, small houses a long way down, a river with a bridge, a pond, a line of washing, a brewery with smoke, people looking up, clouds at the side, and a hot air balloon with somebody waving",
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
def ball_(w):
    w.part = "rivet"
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.2
        for q in range(9):
            b = -1.2 + 0.3 * q; d = np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)])
            for e in (-1, 1):
                t = np.array([math.cos(a), 0, -math.sin(a)]); w.ring(d * 526 + t * 30 * e, d, 8, 13, 11, 7, W.BLUE)
    w.part = "seam of the ball"
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.2
        for q in range(16):
            b = -1.3 + 2.6 * q / 15; d = np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]); u = np.array([-math.sin(b) * math.sin(a), math.cos(b), -math.sin(b) * math.cos(a)]); w.plate(d * 508, d, u, (30, 24, 82), RUBY)
    w.ring(np.zeros(3), UP, 520, 40, 34, 44, RUBY); w.part = "gold paint"; r = np.random.default_rng(6)
    for i in range(520):
        v = 1 - 2 * (i + 0.5) / 520; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); up_ = d[1] > 0.08 + 0.16 * math.sin(5 * math.atan2(d[0], d[2])) + 0.05 * math.sin(13 * math.atan2(d[0], d[2])); w.part = "gold paint" if up_ else "bare copper"; w.plate(d * (490 if up_ else 478), d, W.unit(np.cross(d, UP) + 0.01 * X), (56, 16, 60), GOLD if up_ else JADE)


def cock(w):
    w.part = "rod of the weather cock"; w.rod([np.array([0, 520.0, 0]), np.array([0, 800.0, 0])], 40, 40, 62, RUBY, normal=Z); w.part = "arm for a wind"
    for d, L in ((X, "W"), (-X, "E")):
        w.rod([UP * 610 + d * 40, UP * 610 + d * 270], 24, 24, 46, RUBY, normal=UP); write_(w, L, UP * 610 + d * 330 + Z * 6, Z, UP, 17.0, 14, GOLD); w.part = "arm for a wind"
    w.rod([UP * 610 + Z * 40, UP * 610 + Z * 250], 24, 24, 46, RUBY, normal=UP); write_(w, "S", UP * 616 + Z * 300, Z, UP, 15.0, 14, GOLD); w.part = "weather cock"; c = np.array([0, 870.0, 0.0])
    for i in range(9):
        x = -150.0 + 36 * i; h = (34, 74, 104, 118, 122, 112, 92, 70, 60)[i]; y = (28, 12, 0, -6, -6, 0, 12, 26, 40)[i]; w.plate(c + np.array([x, y, 0]), Z, UP, (34, 44, h), GOLD)
    w.part = "tail of the cock"
    for q in range(4):
        P = [c + np.array([186.0 + 6 * q, 78 - 34 * q, 0]), c + np.array([240.0 + 16 * q, 116 - 48 * q, 0]), c + np.array([318.0 + 12 * q, 92 - 62 * q, 0]), c + np.array([366.0 + 4 * q, 30 - 66 * q, 0])]; w.rod([p for p in P if np.linalg.norm(p) < 1120], 26, 26, 40, RUBY if q % 2 else GOLD, normal=Z)
    w.part = "head of the cock"; w.rod([c + np.array([-140.0, 36, 0]), c + np.array([-196.0, 110, 0])], 56, 44, 36, GOLD, normal=Z); w.plate(c + np.array([-250.0, 118, 0]), Z, X, (22, 24, 48), W.BLUE); w.plate(c + np.array([-226.0, 78, 0]), Z, UP, (26, 24, 44), RUBY)
    for q in range(4):
        w.plate(c + np.array([-222.0 + 22 * q, 160 + 6 * (q % 2), 0]), Z, W.unit(UP + X * 0.15 * (q - 1.5)), (18, 24, 44), RUBY)
    w.ring(c + np.array([-206.0, 122, 28]), Z, 9, 10, 9, 8, JADE)


def spire(w):
    n = 8; w.part = "edge of the spire"
    for m in range(9):
        y = -505.0 - 62 * m; R = 150.0 + 46 * m
        for j in range(n):
            b = 2 * math.pi * j / n; e = np.array([math.sin(b), 0, math.cos(b)]); p = e * (R / math.cos(math.pi / n) + 6) + UP * y
            if np.linalg.norm(p) < 1095:
                w.plate(p, W.unit(e + UP * 0.62), W.unit(UP - e * 0.62), (28, 26, 68), GOLD)
    w.part = "slate of the spire"
    for m in range(9):
        y = -505.0 - 62 * m; R = 150.0 + 46 * m
        for j in range(n):
            a = 2 * math.pi * (j + 0.5) / n; o = np.array([math.sin(a), 0, math.cos(a)]); t = np.array([math.cos(a), 0, -math.sin(a)]); L = 2 * R * math.tan(math.pi / n) - 34; k = max(1, int(L / 58))
            for q in range(k):
                p = o * R + t * L * ((q + 0.5) / k - 0.5) + UP * y
                if np.linalg.norm(p) < 1095:
                    w.plate(p, W.unit(o + UP * 0.62), W.unit(UP - o * 0.62), (L / k - 6, 15, 74), JADE if (m + q) % 3 else W.BLUE)


def ladders(w):
    w.part = "ladder"
    for c0, c1 in ((np.array([-250.0, -940.0, 470.0]), np.array([-290.0, -480.0, 440.0])), (np.array([-306.0, -560.0, 476.0]), np.array([-400.0, -40.0, 500.0])), (np.array([-416.0, -130.0, 540.0]), np.array([-400.0, 330.0, 480.0]))):
        g = W.unit(c1 - c0); L = np.linalg.norm(c1 - c0); s = W.unit(np.cross(g, Z))
        for e in (-1, 1):
            w.rod([c0 + s * 46 * e, c1 + s * 46 * e], 16, 22, 56, GOLD, normal=Z)
        for q in range(int(L / 46)):
            w.plate(c0 + g * (28 + 46 * q), Z, s, (12, 13, 76), W.BLUE)
        w.part = "rope round the ladder"
        for q in range(2):
            for e in (-1, 1):
                w.plate(c0 + g * (18 + 34 * q) + s * 46 * e + Z * 18, Z, W.unit(s + g * 0.3 * (-1) ** q), (11, 11, 42), RUBY)
        w.part = "ladder"
    w.part = "steeplejack"; c = np.array([-440.0, 260.0, 600.0]); folk(w, c - UP * 130, W.unit(np.array([0.75, 0, 0.7])), RUBY, 1.75, JADE); w.rod([c + np.array([20.0, 30, -20]), c + np.array([90.0, 70, -50]), c + np.array([170.0, 60, -40])], 28, 26, 34, RUBY, normal=Z); w.rod([c + np.array([10.0, -90, 0]), c + np.array([90.0, -130, -10]), c + np.array([120.0, -190, 0])], 28, 26, 34, RUBY, normal=Z); w.part = "brush in her teeth"; w.plate(c + np.array([44.0, 92, 36]), Z, X, (9, 10, 90), W.BLUE); w.plate(c + np.array([98.0, 92, 36]), Z, X, (26, 14, 34), GOLD); w.part = "pot of paint"; c = np.array([-560.0, 40.0, 640.0])
    for m in range(3):
        w.ring(c + UP * (26 * m - 26), UP, 44, 24, 11, 13, W.BLUE if m != 1 else GOLD)
    w.rod([c + np.array([-42.0, 30, 0]), c + np.array([0, 100.0, 0]), c + np.array([42.0, 30, 0])], 8, 8, 32, W.BLUE, normal=Z); w.part = "drip of gold"
    for q in range(6):
        w.plate(c + np.array([26.0, -66 - 54 * q, 20]), Z, UP, (10, 10, 26), GOLD)
    w.part = "plank on two ropes"; c = np.array([560.0, 60.0, 520.0]); w.rod([c - X * 130, c + X * 130], 60, 15, 64, GOLD, normal=UP)
    for e in (-1, 1):
        w.rod([c + X * 116 * e, np.array([330.0 + 40 * e, 640.0, 330.0])], 11, 11, 52, W.BLUE, normal=Z)
    w.part = "flask"; w.rod([c + np.array([-70.0, 10, 0]), c + np.array([-70.0, 84, 0])], 30, 30, 26, RUBY, normal=Z); w.part = "packet of sandwiches in the wrong place"; w.plate(c + np.array([30.0, 26, 10]), Z, X, (34, 48, 70), W.BLUE); w.plate(c + np.array([30.0, 26, 38]), Z, W.unit(X + UP * 0.3), (8, 7, 76), RUBY); w.part = "jackdaw"
    for x, y, z, e in ((c[0] + 104, 100.0, 540.0, 1), (c[0] - 20, 104.0, 540.0, -1), (430.0, 440.0, 600.0, 1), (700.0, 330.0, 480.0, -1), (-690.0, 420.0, 520.0, 1)):
        p = np.array([x, y, z]); orb(w, p, np.array([36, 26, 24]), 14, RUBY, 11); orb(w, p + np.array([-34.0 * e, 28, 0]), 20, 9, W.BLUE, 9); w.plate(p + np.array([-62.0 * e, 26, 0]), Z, X, (9, 10, 28), RUBY); w.plate(p + np.array([48.0 * e, -4, 0]), Z, W.unit(X * e - UP * 0.3), (19, 10, 46), RUBY); w.ring(p + np.array([-40.0 * e, 32, 20]), Z, 4, 7, 7, 6, JADE)
        if y > 200:
            for v in (-1, 1):
                w.plate(p + np.array([0, 34.0, 34 * v]), W.unit(UP + Z * 0.3 * v), W.unit(np.array([0.3 * e, 0.7, 1.0 * v])), (34, 8, 84), RUBY)


def village(w):
    """All the small things a long way down: they lie on the inside of the bottom."""
    r = np.random.default_rng(190); D = lambda x, z: np.array([x, -math.sqrt(max(1.0, 1040.0 ** 2 - x * x - z * z)), z])
    def on(x, z):
        p = D(x, z); return p, W.unit(-p)
    w.part = "roof of the church"
    for dx, dz, L in ((0.0, 0.0, 0),):
        pass
    w.part = "small house"
    for q in range(34):
        a = 2 * math.pi * q / 34 * 2.0 + 0.1; R = 640 + 150 * (q % 3) ; x = math.cos(a) * R; z = math.sin(a) * R
        if x * x + z * z > 960 ** 2 or (abs(x - 330) < 90 and z > 0):
            continue
        p, n = on(x, z); s = W.unit(np.cross(n, Z)); u = np.cross(s, n); w.plate(p + n * 20, s, u, (40, 44, 52), W.BLUE)
        for e in (-1, 1):
            w.plate(p + n * 54 + s * 13 * e, W.unit(n + s * 0.9 * e), u, (38, 9, 60), RUBY if q % 2 else GOLD)
        w.plate(p + n * 74 + u * 16, s, n, (9, 9, 24), RUBY)
    w.part = "river"
    for q in range(17):
        z = 700.0 - 88 * q; x = 330.0 + 80 * math.sin(q * 0.7)
        if x * x + z * z < 1000 ** 2 and x * x + z * z > 480 ** 2:
            p, n = on(x, z); w.plate(p, n, W.unit(np.array([0.35 * math.cos(q * 0.7), 0, -1.0])), (92, 9, 92), JADE)
    w.part = "bridge"; p, n = on(400.0, 520.0); s = W.unit(np.cross(n, Z))
    for m in range(5):
        w.plate(p + s * (44 * m - 88) + n * (34 - 3.0 * (m - 2) ** 2), n, s, (42, 14, 43), GOLD)
    w.part = "pond"; p, n = on(-560.0, 560.0); w.ring(p, n, 44, 52, 9, 13, JADE); w.part = "washing on a line"; p, n = on(-200.0, 720.0); s = W.unit(np.cross(n, Z)); u = np.cross(s, n)
    for e in (-1, 1):
        w.plate(p + s * 110 * e + n * 36, u, n, (8, 8, 80), GOLD)
    for q in range(6):
        w.plate(p + s * (34 * q - 85) + n * 44, u, n, (28, 7, 42 - 12 * (q % 2)), (W.BLUE, RUBY, JADE)[q % 3])
    w.part = "somebody looking up"
    for q in range(16):
        x = 60.0 + 34 * (q % 8) - 100; z = 700.0 - 46 * (q // 8); p, n = on(x, z); w.plate(p + n * 18, Z, n, (13, 13, 32), (RUBY, JADE, GOLD)[q % 3]); w.plate(p + n * 42, Z, n, (13, 13, 13), W.BLUE)
    w.part = "brewery with smoke"; c = np.array([-780.0, -470.0, 330.0]); w.plate(c, Z, UP, (110, 70, 90), RUBY); w.rod([c + np.array([30.0, 40, 0]), c + np.array([30.0, 180, 0])], 28, 28, 36, GOLD, normal=Z)
    for q in range(5):
        orb(w, c + np.array([30.0 - 26 * q, 216 + 34 * q, 0]), 20 + 7 * q, 9 + 2 * q, W.BLUE, 10)
    w.part = "cloud"
    for x, y, z, k in ((790.0, 560.0, 0.0, 1.0), (-820.0, 560.0, -100.0, 0.9), (760.0, -330.0, 330.0, 0.8)):
        for q in range(5):
            orb(w, np.array([x + (66 * q - 132) * k, y + (0, 34, 50, 30, 0)[q] * k, z]), np.array([54, 38, 40]) * k, 15, W.BLUE, 12)
    w.part = "balloon with somebody waving"; c = np.array([720.0, 380.0, 560.0]); c = np.array([690.0, 640.0, 330.0])
    for m in range(7):
        b = -1.05 + 0.36 * m; R = 92 * math.cos(b); n = 12
        for q in range(n):
            a = 2 * math.pi * q / n; o = np.array([math.cos(a), 0, math.sin(a)]); d = o * math.cos(b) + UP * math.sin(b)
            if R > 10:
                w.plate(c + d * 92, d, np.array([-math.sin(a), 0, math.cos(a)]), (34, 10, 2 * math.pi * R / n - 3), RUBY if q % 2 else GOLD)
    w.plate(c - UP * 138, Z, X, (30, 40, 42), GOLD); w.part = "balloon with somebody waving"; folk(w, c - UP * 128, Z, JADE, 0.42, RUBY)


def build(w):
    ball_(w)
    ladders(w)
    cock(w)
    spire(w)
    village(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "rivet", "seam of the ball", "gold paint", "bare copper", "rod of the weather cock", "arm for a wind", "weather cock", "tail of the cock", "head of the cock", "slate of the spire", "edge of the spire", "ladder", "rope round the ladder", "steeplejack", "brush in her teeth", "pot of paint", "drip of gold", "plank on two ropes", "flask", "packet of sandwiches in the wrong place", "jackdaw", "small house", "river", "bridge", "pond", "washing on a line", "somebody looking up", "brewery with smoke", "cloud", "balloon with somebody waving")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Swifts", "membrane": "Doublewindsor", "cytoplasm": ("Northbyabit", "streams"), "sky": "Candlelight"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Marram", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Goose", "element": "Charge", "count": 4},
    {"species": "Colinus", "element": "Space", "count": 2},
]
HIVES = []
