"""The inside of a chimney, looking up it, at ten to four in the morning, near the end of December."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "chimneyinside"
SEED = 5402
NAME = "It Said on the Plans That It Was Wider"
DESCRIPTION = "He has done nine thousand of these tonight, and this one goes in at the bend. It does not say that anywhere. There was a mince pie at the last house, and at the one before, and at all of the ones before that, and he did not like to say no. So he has stopped. His legs are down here, and the rest of him is up there, and the sack has come down beside him and it is stuck as well. A reindeer is looking in at the top. She has done this before. She is going to wait until he has stopped wriggling, and then she is going to pull. An owl has moved over. The core is the part of him that you would expect. There is a patch on it, in the shape of a star, which his wife sewed, and a robin's nest, with last year's feathers, is just by his left knee. Down at the bottom somebody has left out a carrot, and a small torch has gone on, on the stairs."
ORIGIN = {
    "maker": "a builder, who was paid by the brick",
    "today": "up a bit, down a bit",
    "needs": "a very round pair of trousers with a patch, a belt, a white fur edge, two legs coming towards you with boots on and nails in the soles, a sack that is stuck, a bear and a drum and a kite coming out of it, bricks on four sides with some that stick out, soot, iron steps, a reindeer looking in at the top with a bell on, an owl on a ledge, a robin's nest, a loose brick with a key behind it, a cobweb, a letter that went up the wrong way, a candy stick, a lost ball, icicles at the top, stars, and snow coming in",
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
def trousers(w):
    """Two round halves with a seam between them, a belt above, and a patch."""
    N = 600; star = W.unit(np.array([0.44, 0.02, 0.90])); s = W.unit(np.cross(UP, star)); u = np.cross(star, s)
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); dip = 26 * math.exp(-(d[0] / 0.10) ** 2) * (d[2] > 0) * (v < 0.5); x, y = d @ s, d @ u; h = math.hypot(x, y); b = math.atan2(y, x); on = d @ star > 0 and h < 0.31 * (0.70 + 0.30 * math.cos(5 * (b - math.pi / 2)))
        if 0.52 < v < 0.80:
            continue
        w.part = "patch like a star" if on else "trousers"; g, _ = W.tangent_pair(d); w.plate(d * ((512 if on else 506) - dip), W.unit(d + X * 0.7 * math.copysign(1, d[0]) * (dip > 6)), np.cross(d, W.unit(np.cross(d, UP) + 0.001 * X)), (46, 15, 60), GOLD if on else W.BLUE if v > 0.80 else RUBY)
    w.part = "stitch"
    for q in range(10):
        b = math.pi / 2 + math.pi * q / 5; h = 0.36 if q % 2 == 0 else 0.20; d = W.unit(star + (s * math.cos(b) + u * math.sin(b)) * h); w.plate(d * 526, d, W.unit(s * math.cos(b + 0.7) + u * math.sin(b + 0.7)), (9, 9, 36), W.BLUE)
    for q in range(15):
        b = 0.44 - 0.098 * q; d = np.array([0, math.sin(b), math.cos(b)]); w.plate(d * 512, d, W.unit(np.array([0.5, math.cos(b), -math.sin(b)])), (11, 11, 40), W.BLUE)
    w.part = "belt"
    for q in range(34):
        b = math.tau * q / 34; d = W.unit(np.array([math.cos(b), 0.70, math.sin(b)])); w.plate(d * 512, d, np.cross(UP, W.unit(d * np.array([1, 0, 1]))), (74, 18, 72), JADE)
    w.part = "buckle"; d = W.unit(np.array([0, 0.70, 1.0])); g = W.unit(UP - d * d[1])
    for e in (-1, 1):
        w.plate(d * 532 + X * 54 * e, d, g, (18, 16, 120), GOLD); w.plate(d * 532 + g * 52 * e, d, X, (18, 16, 88), GOLD)
    w.part = "fur edge"
    for q in range(44):
        b = math.tau * q / 44; d = W.unit(np.array([math.cos(b), 1.45, math.sin(b)])); orb(w, d * 520, 34, 8, W.BLUE, 14)
    for e in (-1, 1):
        P = [np.array([215.0 * e, -330.0, 400.0]), np.array([270.0 * e, -335.0, 540.0]), np.array([300.0 * e, -290.0, 670.0])]; w.part = "leg"; R = W.resample(np.array(P), 58)
        for i in range(len(R) - 1):
            p = (R[i] + R[i + 1]) / 2; g = W.unit(R[i + 1] - R[i]); s2 = W.unit(np.cross(UP, g)); u2 = np.cross(g, s2)
            for q in range(16):
                b = math.tau * q / 16; o = s2 * math.cos(b) + u2 * math.sin(b); x = p + o * (118 - 5 * i)
                if np.linalg.norm(x) > 535:
                    w.plate(x, o, g, (43, 15, 54), RUBY)
        w.part = "fur edge"; c = np.array([305.0 * e, -285.0, 690.0])
        for q in range(15):
            b = math.tau * q / 15; orb(w, c + np.array([math.cos(b), math.sin(b), 0]) * 112, 27, 8, W.BLUE, 13)
        w.part = "boot"; f = W.unit(np.array([0.10 * e, 0.22, 1.0])); s2 = W.unit(np.cross(UP, f)); u2 = np.cross(f, s2); k = c + f * 78
        for m in range(2):
            for q in range(20):
                b = math.tau * q / 20; o = s2 * math.cos(b) * 88 + u2 * math.sin(b) * 142 + u2 * 42; w.plate(k + o - f * (12 + 42 * (1 - m)), W.unit(s2 * math.cos(b) / 88 + u2 * math.sin(b) / 142), W.unit(-s2 * math.sin(b) * 88 + u2 * math.cos(b) * 142), (38, 16, 36), JADE)
        w.part = "sole of the boot"
        for y in range(-3, 6):
            for x in range(-2, 3):
                p = np.array([36.0 * x, 36.0 * y - 36.0])
                if (p[0] / 82) ** 2 + (p[1] / 136) ** 2 < 1.0:
                    q = k + u2 * 42 + s2 * p[0] + u2 * p[1] + f * 14; w.plate(q, f, u2, (33, 13, 33), W.BLUE if y != -1 else JADE)
                    if (x + y) % 2 == 0:
                        w.plate(q + f * 13, f, u2, (11, 9, 11), GOLD)


def bricks(w):
    """Four walls of brick that run away from you, and night at the end."""
    r = np.random.default_rng(4); w.part = "brick"; H = 770.0
    for e in range(4):
        n = (X, UP, -X, -UP)[e]; t = np.cross(Z, n)
        for k in range(14):
            z = 640.0 - 74 * k
            for q in range(-6, 7):
                x = 124.0 * (q + 0.5 * (k % 2)); p = n * H + t * x + Z * z
                if abs(x) > 712 or np.linalg.norm(p) > 1125:
                    continue
                out = 26 * (r.random() < 0.10); T = GOLD if (q * 7 + k * 5 + e * 3) % 9 == 0 else JADE if (q * 5 + k * 3 + e) % 11 == 0 else W.BLUE; w.plate(p - n * out, n, t, (68, 24, 117), T)
    w.part = "iron step"
    for k in range(4):
        c = np.array([-640.0, 640.0, 520.0 - 190 * k]); d = W.unit(np.array([1.0, 0, 0])); w.rod([np.array([-740.0, 560.0, c[2]]), np.array([-640.0, 560.0, c[2]]), np.array([-640.0, 700.0, c[2]]), np.array([-740.0, 700.0, c[2]])], 26, 26, 60, RUBY, normal=Z)
    w.part = "soot"
    for q in range(150):
        a = r.uniform(0, math.tau); h = r.uniform(560, 740); p = np.array([math.cos(a) * h, math.sin(a) * h, r.uniform(-150, 640)]); n = W.unit(r.normal(size=3)); g, _ = W.tangent_pair(n); w.plate(p, n, g, (11, 6, 15), JADE if q % 3 else W.BLUE)
    w.part = "icicle"
    for q in range(15):
        x = -660.0 + 94 * q; L = 60 + 60 * abs(math.sin(2.3 * q))
        for m in range(4):
            w.plate(np.array([x, 735.0 - L * (m + 0.5) / 4, -390.0]), Z, UP, (26 - 6 * m, 24 - 5 * m, L / 4 - 2), W.BLUE)
    w.part = "snow coming in"
    for q in range(90):
        p = np.array([r.uniform(-690, 690), r.uniform(-690, 690), r.uniform(-560, 500)])
        if np.linalg.norm(p) > 580:
            for m in range(3):
                b = math.pi * m / 3; w.plate(p + Z * 5 * m, Z, np.array([math.cos(b), math.sin(b), 0]), (4, 4, 24), W.BLUE)


def looking_in(w):
    w.part = "reindeer looking in"; c = np.array([-480.0, 500.0, 60.0]); f = W.unit(np.array([0.30, -0.30, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for i in range(90):
        v = 1 - 2 * (i + 0.5) / 90; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = s * m * math.cos(a) + u * v + f * m * math.sin(a); w.plate(c + s * (d @ s) * 98 + u * v * 128 + f * (d @ f) * 98, d, W.unit(np.cross(d, u) + 0.01 * s), (45, 14, 45), GOLD)
    w.part = "nose of the reindeer"; orb(w, c + f * 104 - u * 76, 46, 24, RUBY, 12)
    for e in (-1, 1):
        w.part = "eye of the reindeer"; p = c + s * 48 * e + u * 34 + f * 112; w.ring(p, f, 27, 14, 15, 11, W.BLUE); w.plate(p + f * 10, f, u, (20, 12, 26), RUBY); w.part = "ear of the reindeer"
        for q in range(3):
            w.plate(c + s * (118 + 36 * q) * e + u * (52 - 6 * q), f, s, (50 - 13 * q, 13, 33), GOLD)
        w.part = "antler of the reindeer"; a = c + s * 48 * e + u * 122; P = [a, a + s * 60 * e + u * 34, a + s * 130 * e + u * 20]; w.rod(P, 25, 24, 34, W.BLUE, normal=f)
        for q in range(3):
            b = a + s * (50 + 42 * q) * e + u * 32; w.rod([b, b + u * 62 + s * 10 * e], 18, 18, 30, W.BLUE, normal=f)
    w.part = "bell of the reindeer"; w.ring(c - u * 150 + f * 40, u, 30, 34, 13, 12, GOLD); orb(w, c - u * 178 + f * 40, 16, 9, RUBY, 8); w.part = "owl on a ledge"; c = np.array([640.0, 330.0, 380.0]); w.plate(c + np.array([20.0, -112, 0]), UP, X, (120, 30, 190), W.BLUE); orb(w, c, np.array([64, 92, 58]), 44, GOLD, 13); f = W.unit(np.array([-0.55, 0, 1.0])); s = W.unit(np.cross(UP, f))
    for e in (-1, 1):
        p = c + s * 29 * e + UP * 40 + f * 60; w.ring(p, f, 25, 13, 14, 13, W.BLUE); w.plate(p + f * 8, f, UP, (16, 10, 18), RUBY); w.plate(c + s * 40 * e + UP * 96, f, W.unit(UP + s * 0.5 * e), (18, 13, 44), GOLD); w.plate(c + s * 68 * e - UP * 14, W.unit(s * e + f * 0.4), UP, (56, 13, 118), JADE)
    w.plate(c + UP * 18 + f * 70, f, UP, (13, 16, 26), RUBY)


def stuck_too(w):
    w.part = "sack"; c = np.array([560.0, -220.0, 170.0])
    for i in range(120):
        v = 1 - 2 * (i + 0.5) / 120; m = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([m * math.cos(a), v, m * math.sin(a)]); p = c + d * np.array([165, 215, 190]) * (1 + 0.05 * math.sin(6 * a))
        if np.linalg.norm(p) > 545 and v < 0.86:
            w.plate(p, W.unit(d / np.array([165, 215, 190])), W.unit(np.cross(d, UP) + 0.01 * X), (58, 15, 58), JADE if i % 9 else GOLD)
    w.part = "bear in the sack"; h = np.array([620.0, 60.0, 300.0]); orb(w, h, 62, 34, GOLD, 12)
    for e in (-1, 1):
        w.ring(h + np.array([48.0 * e, 54, 0]), Z, 21, 15, 16, 11, GOLD); w.plate(h + np.array([22.0 * e, 14, 64]), Z, UP, (12, 9, 14), RUBY)
    w.plate(h + np.array([0, -14.0, 70]), Z, X, (18, 12, 26), RUBY); w.part = "drum"; k = np.array([500.0, -520.0, 520.0]); f = W.unit(np.array([-0.3, 0.6, 0.8])); w.ring(k, f, 78, 84, 15, 18, RUBY)
    for e in (-1, 1):
        w.ring(k + f * 48 * e, f, 84, 13, 15, 18, GOLD)
    for m in range(3):
        w.ring(k + f * 44, f, 14 + 24 * m, 7, 22, 8 + 5 * m, W.BLUE)
    w.part = "kite"; k = np.array([-560.0, -330.0, 380.0]); f = W.unit(np.array([0.4, 0.2, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for x in range(-3, 4):
        for y in range(-4, 5):
            if abs(x) / 3.2 + abs(y) / 4.2 <= 1:
                w.plate(k + s * 34 * x + u * 34 * y, f, u, (31, 9, 31), RUBY if (x >= 0) == (y >= 0) else JADE)
    w.rod([k - u * 150, k - u * 220 + s * 40, k - u * 280 - s * 10, k - u * 330 + s * 30], 7, 7, 34, W.BLUE, normal=f); w.part = "candy stick"; P = [np.array([-330.0, -660.0, 560.0]), np.array([-280.0, -540.0, 600.0]), np.array([-250.0, -480.0, 610.0]), np.array([-200.0, -470.0, 620.0]), np.array([-180.0, -510.0, 620.0])]; w.rod(P, 26, 26, 25, lambda k, n: RUBY if k % 2 else W.BLUE, normal=Z); w.part = "nest of the robin"; c = np.array([-600.0, 60.0, 440.0]); w.plate(c - UP * 62 - X * 60, UP, X, (110, 26, 200), W.BLUE)
    for m in range(3):
        for q in range(17):
            b = math.tau * (q + 0.4 * m) / 17; o = np.array([math.cos(b), 0, math.sin(b)]); w.plate(c + o * (62 + 8 * m) + UP * (17 * m - 32), W.unit(o - UP * 0.4), W.unit(np.cross(UP, o) + UP * 0.35 * (-1) ** q), (17, 12, 42), GOLD)
    for q in range(3):
        w.plate(c + np.array([26.0 * (q - 1), 34 + 8 * (q % 2), 10]), Z, W.unit(UP + X * 0.5 * (q - 1)), (13, 5, 62), RUBY)
    w.part = "key behind the brick"; c = np.array([725.0, 120.0, 560.0]); w.plate(c + np.array([-50.0, -40, 0]), W.unit(X + UP * 0.4), Z, (62, 60, 110), GOLD); w.ring(c + np.array([-20.0, 60, 0]), X, 22, 11, 10, 11, JADE); w.plate(c + np.array([-20.0, 60, 54]), X, Z, (11, 9, 62), JADE); w.part = "letter that went up"; c = np.array([300.0, 660.0, 420.0]); f = W.unit(np.array([-0.2, -0.6, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.plate(c, f, s, (92, 9, 136), W.BLUE)
    for q in range(3):
        w.plate(c + f * 9 + u * (24 - 24 * q) - s * 12 * (q == 2), f, s, (8, 6, 96 - 30 * q), RUBY)


def build(w):
    trousers(w)
    looking_in(w)
    stuck_too(w)
    bricks(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "trousers", "patch like a star", "stitch", "belt", "buckle", "fur edge", "leg", "boot", "sole of the boot", "brick", "iron step", "soot", "icicle", "snow coming in", "reindeer looking in", "nose of the reindeer", "eye of the reindeer", "ear of the reindeer", "antler of the reindeer", "bell of the reindeer", "owl on a ledge", "sack", "bear in the sack", "drum", "kite", "candy stick", "nest of the robin", "key behind the brick", "letter that went up")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Stargazers", "membrane": "Heisnothim", "cytoplasm": ("Snowflake", "streams"), "sky": "Lastoneforthebus"}
FLORA = [
    {"species": "Holly", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Mistletoe", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "MossBeard", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Raccoon", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
