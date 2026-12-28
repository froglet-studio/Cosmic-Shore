"""The inside of the left wellington, in the shed, on the first wet day."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, line

KEY = "footinit"
SEED = 5456
NAME = "Somebody Is About to Put Their Foot in It"
DESCRIPTION = "It has been a good winter. It is dark in here, and damp, and it smells of feet, and she could not have asked for more. The core is a toad. She moved in at the end of October, and she has got it just how she likes it. She has a snail in the toe, and he pays. There is a spider at the top who tells her about the weather. There is a marble. And now it has gone dark up there, and there is a sock coming down. It has got a hole in it, and one toe is out. She is not going to move. She has got very wide, and she has shut nothing. She has done this before, to a man called Alan, and he went over the wheelbarrow and through the beans, and he has worn shoes ever since."
ORIGIN = {
    "maker": "the snail",
    "today": "who pays",
    "needs": "a toad's face as wide as the boot with two gold eyes that have a flat pupil, a wide mouth, warts and a throat blown out, two fat hands with four fingers, a boot from the inside with ribs of rubber and a lining in a check that runs away and turns into the foot, a foot in a striped sock coming in with a big toe out through the hole, a name on a label, a loop to pull it on by, a snail with a shell in a spiral, a spider in a web across a corner, a marble with a twist in it, a dead leaf, a seed that has come up, three peanuts that a mouse has put by, a woodlouse, and drops coming in",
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
def toad(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)]); r = np.random.default_rng(31)
    for e in (-1, 1):
        g = W.unit(np.array([0.46 * e, 0.42, 1.0])); c = np.array([262.0 * e, 372.0, 330.0]); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.part = "flat pupil"
        for q in (-1, 0, 1):
            w.plate(c + g * 104 + s * 40 * q, g, s, (40 - 12 * abs(q), 16, 38), RUBY)
        w.part = "gold eye"; w.ring(c + g * 88, g, 80, 24, 38, 20, GOLD); w.ring(c + g * 74, g, 112, 24, 26, 26, W.BLUE); w.part = "lid of the eye"
        for m in range(3):
            for q in range(13):
                t = -0.25 + 3.64 * q / 12; o = s * math.cos(t) + u * math.sin(t); w.plate(c + g * (62 - 46 * m) + o * (142 + 6 * m), W.unit(o + g * 0.4), -s * math.sin(t) + u * math.cos(t), (44, 24, 38), JADE)
    w.part = "wide mouth"
    for q in range(35):
        a = -1.25 + 2.5 * q / 34; b = -0.13 - 0.10 * math.cos(a * 1.4) + 0.12 * abs(a) ** 2 * 0.5; d = f(a, b); t = W.unit(f(a + 0.03, b) - f(a - 0.03, b)); w.plate(d * 522, d, t, (22, 16, 38), RUBY); d2 = f(a, b + 0.075); w.plate(d2 * 528, W.unit(d2 - UP * 0.3), t, (36, 26, 38), JADE)
    w.part = "nostril"
    for e in (-1, 1):
        d = f(0.10 * e, 0.17); w.plate(d * 512, d, W.unit(UP + X * e), (12, 14, 26), RUBY)
    w.part = "wart"
    for q in range(54):
        d = f(r.uniform(-1.5, 1.5), r.uniform(-0.05, 1.3))
        if abs(d[0]) < 0.75:
            w.ring(d * 510, d, r.uniform(13, 24), 14, 13, 7, GOLD if q % 3 else JADE)
    w.part = "throat"
    for m in range(6):
        b = -0.42 - 0.17 * m; n = max(8, int(30 * math.cos(b)))
        for q in range(n):
            d = f(-1.35 + 2.7 * (q + 0.5) / n, b); w.plate(d * (516 + 26 * math.sin(math.pi * (m + 0.8) / 6.5)), d, W.unit(np.cross(UP, d)), (76, 16, 2.7 * 510 * math.cos(b) / n - 6), W.BLUE if (q + m) % 4 else JADE)
    w.part = "skin of the toad"
    for i in range(430):
        v = 1 - 2 * (i + 0.5) / 430; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(d * 480, d, W.unit(np.cross(d, UP) + 0.01 * X), (60, 18, 64), JADE)
    w.part = "fat hand"
    for e in (-1, 1):
        c = np.array([330.0 * e, -470.0, 470.0]); w.rod([c + np.array([40.0 * e, 130, -130]), c], 78, 70, 48, JADE, normal=Z)
        for q in range(4):
            g = W.unit(np.array([-0.55 * e + 0.42 * q * e, -0.75, 0.75])); w.rod([c, c + g * 60, c + g * 116], 27, 27, 38, JADE, normal=Z); orb(w, c + g * 138, 21, 10, GOLD, 9)


def boot(w):
    """Its leg, seen down the inside, turning up into the toe a long way off."""
    C = lambda t: np.array([0.0, -40.0 + 330.0 * max(0, t - 0.35) ** 2 * 2.2, 700.0 - 1330.0 * t]); K = 13; n = 34
    for k in range(K):
        a, b = C(k / K), C((k + 1.0) / K); g = W.unit(b - a); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); L = np.linalg.norm(b - a); rx, ry = 800 - 6 * k, 740 - 4 * k
        for q in range(n):
            t = 2 * math.pi * (q + 0.5) / n; o = s * math.cos(t) * rx + u * math.sin(t) * ry; N = W.unit(s * math.cos(t) / rx + u * math.sin(t) / ry); T = W.unit(-s * math.sin(t) * rx + u * math.cos(t) * ry); p = a + o; D = 2 * math.pi * 770 / n
            if 640 < np.linalg.norm(p) < 1095:
                w.part = "rib of rubber"; w.plate(p + N * 14, N, T, (30 if k else 60, 32 if k else 48, D - 4), GOLD if k % 3 == 0 else JADE)
            c = (a + b) / 2 + o
            if 640 < np.linalg.norm(c) < 1085:
                w.part = "check of the lining"
                if (q // 2 + k) % 2 == 0:
                    w.plate(c, N, g, (D - 26, 11, L - 44), RUBY if q % 2 else W.BLUE)
    w.part = "loop to pull it on by"
    w.rod([np.array([-820.0, 160.0, 640.0]), np.array([-930.0, 130.0, 560.0]), np.array([-960.0, 20.0, 470.0]), np.array([-930.0, -90.0, 560.0]), np.array([-820.0, -120.0, 640.0])], 50, 17, 44, RUBY, normal=X)


def foot(w):
    """It comes in from the top, toes first."""
    A = W.resample(np.array([[330.0, 960.0, 330.0], [270.0, 800.0, 500.0], [170.0, 640.0, 620.0], [40.0, 560.0, 700.0]]), 40.0); n = len(A); w.part = "big toe"; g = W.unit(A[-1] - A[-2]); c = A[-1] + g * 66 - X * 34 + UP * 10; f = W.unit(Z + UP * 0.2); w.plate(c + g * 34 + f * 34, W.unit(f + g * 0.5), W.unit(np.cross(f, g)), (40, 12, 52), W.BLUE); orb(w, c, np.array([44, 40, 40]), 30, GOLD, 13); w.part = "edge of the hole"; w.ring(A[-1] + g * 34 - X * 34 + UP * 6, g, 58, 13, 15, 14, RUBY); w.part = "striped sock"
    for i, p in enumerate(A):
        g = W.unit(A[min(i + 1, n - 1)] - A[max(i - 1, 0)]); R = (96, 92, 88, 90, 98, 108, 112, 112, 106, 98, 84, 66)[min(11, int(12 * i / n))]; w.ring(p, g, R, 37, 20, 15, W.BLUE if i % 2 else RUBY)
    w.part = "name on a label"; c = np.array([-520.0, 500.0, 600.0]); f = W.unit(np.array([0.5, -0.4, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.plate(c, f, s, (84, 10, 230), W.BLUE); write_(w, "ALAN", c + f * 9, f, u, 7.4, 7, RUBY)


def lodgers(w):
    r = np.random.default_rng(8); w.part = "snail"; c = np.array([600.0, -330.0, 560.0]); f = W.unit(np.array([-0.5, 0.1, 1.0])); s = np.cross(UP, f)
    for q in range(26):
        t = q / 25.0; a = 11.5 * t; R = 84 * (1 - t) + 8; p = c + UP * 60 + s * math.cos(a) * R + UP * math.sin(a) * R + f * 26 * t; w.plate(p, f, W.unit(-s * math.sin(a) + UP * math.cos(a)), (30 - 16 * t, 40, max(14, R * 0.50)), GOLD if q % 3 else RUBY)
    w.rod([c - s * 120 - UP * 40, c - UP * 44, c + s * 110 - UP * 40, c + s * 150 + UP * 20], 46, 26, 34, W.BLUE, normal=f)
    for e in (-1, 1):
        w.rod([c + s * 154 + UP * 34 + f * 12 * e, c + s * (180 + 14 * e) + UP * 84 + f * 20 * e], 8, 8, 26, W.BLUE, normal=f); orb(w, c + s * (182 + 15 * e) + UP * 94 + f * 21 * e, 11, 7, RUBY, 7)
    w.part = "spider's web"; c = np.array([540.0, 520.0, 590.0]); f = W.unit(np.array([-0.4, -0.4, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in range(10):
        a = 2 * math.pi * q / 10; o = s * math.cos(a) + u * math.sin(a); w.plate(c + o * 88, f, o, (6, 6, 130), W.BLUE); a2 = a + math.pi / 10; o2 = s * math.cos(a2) + u * math.sin(a2); t = -s * math.sin(a2) + u * math.cos(a2)
        for m in range(4):
            R = 44 + 32 * m; w.plate(c + o2 * R * 0.95 + f * 8, f, t, (5, 6, 0.55 * R), W.BLUE)
    w.part = "spider"; orb(w, c + f * 26, np.array([18, 24, 16]), 12, RUBY, 9)
    for e in (-1, 1):
        for q in range(4):
            w.rod([c + f * 26 + s * 16 * e + u * (12 - 8 * q), c + f * 40 + s * 44 * e + u * (34 - 20 * q), c + f * 16 + s * 66 * e + u * (26 - 26 * q)], 6, 6, 24, RUBY, normal=f)
    w.part = "marble"; c = np.array([-590.0, -390.0, 560.0])
    for i in range(46):
        v = 1 - 2 * (i + 0.5) / 46; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.plate(c + d * 62, d, W.unit(np.cross(d, UP) + 0.01 * X), (24, 13, 26), (JADE, W.BLUE, GOLD)[int(((math.atan2(d[2], d[0]) + 2.4 * d[1]) % (2 * math.pi)) / 2.0944) % 3])
    w.part = "dead leaf"; c = np.array([-150.0, -600.0, 730.0]); g = W.unit(np.array([1.0, 0.1, 0.2])); f = W.unit(np.array([0, 0.8, 0.6])); s = np.cross(g, f); w.rod([c - g * 110, c + g * 84], 9, 9, 48, RUBY, normal=f)
    for q in range(6):
        for e in (-1, 1):
            w.plate(c + g * (24 * q - 62) + s * (12 + 24 * math.sin(math.pi * (q + 0.8) / 6.6)) * e, W.unit(f + s * 0.3 * e), W.unit(s * e + g * 0.6), (20, 7, 70 * math.sin(math.pi * (q + 0.8) / 6.6) + 6), GOLD)
    w.part = "seed that has come up"; c = np.array([170.0, -620.0, 730.0]); w.rod([c, c + np.array([10.0, 60, 0]), c + np.array([-10.0, 120, 6])], 9, 9, 26, JADE, normal=Z)
    for e in (-1, 1):
        w.plate(c + np.array([-10.0 + 34 * e, 138, 6]), W.unit(UP * 0.4 + Z), W.unit(X * e + UP * 0.5), (30, 8, 58), JADE)
    w.part = "peanut"
    for x, y, z in ((330.0, -640.0, 660.0), (400.0, -610.0, 640.0), (370.0, -590.0, 700.0)):
        c = np.array([x, y, z]); orb(w, c - X * 17, 19, 10, GOLD, 9); orb(w, c + X * 17 + UP * 5, 21, 11, GOLD, 9)
    w.part = "woodlouse"; c = np.array([-690.0, 60.0, 600.0]); g = W.unit(np.array([0.1, 1.0, 0])); f = W.unit(np.array([0.7, 0, 1.0])); s = np.cross(g, f)
    for m in range(7):
        w.plate(c + g * (18 * m - 54), W.unit(f + g * 0.3), s, (16, 14, 64 - 5 * abs(m - 3) ** 1.5), RUBY if m % 2 else W.BLUE)
        for e in (-1, 1):
            w.plate(c + g * (18 * m - 54) + s * 42 * e - f * 6, f, s, (6, 6, 22), W.BLUE)
    w.part = "drop"
    for q in range(26):
        p = np.array([r.uniform(-560, 560), r.uniform(330, 700), r.uniform(560, 740)])
        if math.hypot(p[0], p[1]) > 480 and np.linalg.norm(p) < 1060:
            w.plate(p, Z, UP, (8, 8, 32), W.BLUE)


def build(w):
    toad(w)
    foot(w)
    lodgers(w)
    boot(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "flat pupil", "gold eye", "lid of the eye", "wide mouth", "nostril", "wart", "throat", "skin of the toad", "fat hand", "rib of rubber", "check of the lining", "loop to pull it on by", "big toe", "edge of the hole", "striped sock", "name on a label", "snail", "spider's web", "spider", "marble", "dead leaf", "seed that has come up", "peanut", "woodlouse", "drop")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Boots", "membrane": "Snails", "cytoplasm": ("Sock", "clumps"), "sky": "Rightthroughthemiddle"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "TreeFrog", "element": "Mass", "count": 4},
    {"species": "Earwig", "element": "Time", "count": 4},
    {"species": "Lycosa", "element": "Charge", "count": 3},
    {"species": "Triturus", "element": "Space", "count": 2},
]
HIVES = []
