"""The inside of a hair dryer at Maison Pauline, the kind that comes down over your head."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "toomuchoffthetop"
SEED = 5460
NAME = "What Did You Say, Dear"
DESCRIPTION = "She can not hear a thing under here. It is like being in a jet. The core is Mrs Plum. She has got thirty curlers in, and a net, and she is telling Pauline about the operation. She thinks that she is whispering. They have heard it at the bus stop. A man has stopped his van. Pauline has put a finger to her lips, and Mrs Plum has said yes, dear, two sugars. She has got to the part with the vicar now. The vicar is in the next chair, having his ears done. A hairpin has come out and it is going round and round in the hot air with a wasp and a bit of somebody else's perm. The dial goes up to nine. It should be on four. It has been twenty minutes, and nobody is going to tell her to stop, because they want to know what he did with the bucket."
ORIGIN = {
    "maker": "the vicar",
    "today": "who is in the next chair",
    "needs": "an old lady's face with her mouth wide open, round spectacles on a chain, powder and two spots of rouge, rows of curlers with a pin through every one, a net over them, a dome of steel with rings of round holes and hot air coming out of them in lines, a chrome rim with rivets, a dial with a pointer, a flex that curls, a magazine held open, a cup of tea with two biscuits, a mirror with a handle, combs in a jar, scissors, a bottle with a bulb to squeeze, a finger up to a pair of lips, a vicar with a towel on, hairpins going round, a wasp, and a dog with the same hair as she has",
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
def plum(w):
    f = lambda a, b: np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)])
    w.part = "spectacles"
    for e in (-1, 1):
        d = f(0.38 * e, 0.17); w.ring(d * 545, d, 112, 17, 24, 26, RUBY); w.part = "her eye"; w.ring(d * 532, d, 22, 16, 36, 9, RUBY); w.ring(d * 524, d, 66, 14, 34, 16, W.BLUE); w.part = "spectacles"
        for q in range(6):
            d2 = f(e * (0.63 + 0.14 * q), 0.20); w.plate(d2 * 524, d2, W.unit(np.cross(UP, d2)), (14, 14, 62), RUBY)
        for q in range(12):
            t = q / 11.0; a = e * (1.30 - 0.55 * t); b = 0.14 - 1.05 * t; orb(w, f(a, b) * (560 + 40 * math.sin(math.pi * t)), 11, 6, GOLD if q % 2 else W.BLUE, 8)
    w.plate(f(0, 0.19) * 550, Z, X, (16, 14, 70), RUBY); w.part = "her nose"; orb(w, f(0.0, -0.03) * 545, np.array([36, 44, 40]), 22, GOLD, 13); w.part = "her tongue"
    for q in range(7):
        t = -1 + q / 3.0; d = f(0.13 * t, -0.62 + 0.035 * t * t); w.plate(d * 512, d, W.unit(np.cross(UP, d)), (62 * (1 - 0.3 * t * t), 18, 21), RUBY)
    w.part = "mouth wide open"; C = f(0, -0.47); s = X; u = np.cross(C, s); u = u if u[1] > 0 else -u
    for q in range(26):
        t = 2 * math.pi * q / 26; d = W.unit(C * 1.0 + s * 0.27 * math.cos(t) + u * 0.22 * math.sin(t)); g = W.unit(-s * 0.27 * math.sin(t) + u * 0.22 * math.cos(t)); w.plate(d * 530, d, W.unit(g - d * np.dot(g, d)), (32, 28, 30), RUBY)
    w.part = "tooth"
    for q in range(6):
        d = W.unit(C + s * (0.066 * q - 0.165) + u * (0.165 - 0.018 * abs(q - 2.5))); w.plate(d * 522, d, UP, (29, 16, 34), W.BLUE)
    w.part = "spot of rouge"
    for e in (-1, 1):
        d = f(0.66 * e, -0.20); w.ring(d * 510, d, 38, 11, 40, 13, RUBY)
    w.part = "curler"
    rows = [(0.62, 9, 1.45), (0.95, 9, 1.75), (1.27, 6, 3.14)]
    for m, (b, n, A) in enumerate(rows):
        for q in range(n):
            a = -A + 2 * A * (q + 0.5) / n; d = f(a, b); t = W.unit(np.cross(UP, d)); v = np.cross(d, t); T = (JADE, W.BLUE, JADE)[(q + m) % 3]; c = d * 556
            for k in range(3):
                w.ring(c + t * (40 * k - 40), t, 52, 34, 15, 11, T)
            w.part = "pin through a curler"; w.plate(c + d * 82, d, W.unit(t + v * 0.5), (13, 11, 150), GOLD); w.part = "curler"
    w.part = "hair net"
    for q in range(26):
        a = 2 * math.pi * q / 26
        for m in range(6):
            d = f(a + 0.12 * (m % 2), 0.52 + 0.17 * m); w.plate(d * 668, d, W.unit(np.cross(UP, d) * 0.6 * (-1) ** (m + q) + UP - d * d[1]), (6, 6, 104), W.BLUE)
    w.part = "her face"
    for i in range(420):
        v = 1 - 2 * (i + 0.5) / 420; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); inside = d[2] > 0 and math.hypot(d[0] / 0.25, (math.asin(d[1]) + 0.49) / 0.20) < 1
        if not inside:
            w.plate(d * 482, d, W.unit(np.cross(d, UP) + 0.01 * X), (63, 16, 65), GOLD if v < 0.55 else W.BLUE)


def dome(w):
    """Steel, with holes in it: it is all round her head, and it goes a long way back."""
    K = 9
    for k in range(K):
        t = k / (K - 1.0); b = 0.12 + 1.30 * t; R = 830 * math.cos(b * 0.93) ** 0.8; z = 520.0 - 1290 * math.sin(b * 0.80); n = max(10, int(2 * math.pi * R / 170))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (k % 2)) / n; o = np.array([math.cos(a), math.sin(a), 0]); T0 = np.array([-o[1], o[0], 0]); p = o * R + Z * z; N = W.unit(o * math.cos(b) - Z * math.sin(b) * 0.8); g = np.cross(T0, N)
            if not 640 < np.linalg.norm(p) < 1090:
                continue
            w.part = "round hole"; w.ring(p, N, 47, 18, 18, 13, JADE if k % 2 else RUBY); w.part = "steel of the dome"
            for e in (-1, 1):
                w.plate(p + T0 * 74 * e, N, g, (24, 13, 118), GOLD)
            w.part = "hot air"
            if (q + k) % 2 == 0 and k < 6:
                for m in range(3):
                    w.plate(p - N * (54 + 44 * m) + T0 * 9 * (-1) ** m, T0, W.unit(-N + T0 * 0.35 * (-1) ** m), (7, 7, 40), W.BLUE)
    w.part = "chrome rim"; n = 44
    for m in range(2):
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * m) / n; o = np.array([math.cos(a), math.sin(a), 0]); w.plate(o * (862 + 30 * m) + Z * (612 - 40 * m), W.unit(o + Z * (0.8 - m)), np.array([-o[1], o[0], 0]), (44, 24, 2 * math.pi * 870 / n - 6), JADE if m else W.BLUE)
    w.part = "rivet"
    for q in range(22):
        a = 2 * math.pi * q / 22; o = np.array([math.cos(a), math.sin(a), 0]); w.ring(o * 850 + Z * 648, W.unit(Z + o * 0.4), 14, 16, 13, 7, RUBY)


def salon(w):
    w.part = "dial with a pointer"; c = np.array([640.0, 430.0, 640.0]); f = W.unit(np.array([-0.4, -0.3, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.ring(c, f, 84, 18, 20, 20, GOLD); w.plate(c + f * 8 + (s + u) * 20, f, W.unit(s + u), (13, 10, 80), RUBY)
    for q in range(9):
        a = 4.0 - 0.60 * q; o = s * math.cos(a) + u * math.sin(a); w.plate(c + o * 60, f, o, (8, 8, 20), W.BLUE)
    w.part = "flex that curls"; P = []
    for q in range(40):
        a = 0.9 * q; P.append(np.array([760.0 + 22 * math.cos(a) - 2 * q, 260.0 - 13 * q, 560.0 + 22 * math.sin(a)]))
    w.rod(P, 10, 10, 20, RUBY, normal=UP); w.part = "magazine held open"; c = np.array([-130.0, -600.0, 760.0])
    for e in (-1, 1):
        f = W.unit(np.array([-0.35 * e, 0.6, 1.0])); w.plate(c + X * 70 * e, f, W.unit(UP - f * f[1]), (132, 9, 150), W.BLUE); w.plate(c + X * 70 * e + f * 9 + UP * 22, f, W.unit(UP - f * f[1]), (80, 7, 60), RUBY if e > 0 else JADE)
        for m in range(3):
            w.plate(c + X * 70 * e + f * 9 - UP * (22 + 14 * m), f, W.unit(X + Z * 0.35 * e), (6, 6, 90 - 20 * (m == 2)), JADE)
    w.part = "cup of tea with two biscuits"; c = np.array([330.0, -520.0, 720.0]); w.ring(c - UP * 30, UP, 78, 9, 40, 19, W.BLUE)
    for m in range(3):
        w.ring(c + UP * (18 * m - 14), UP, 30 + 7 * m, 17, 9, 11, JADE if m == 1 else W.BLUE)
    w.ring(c + X * 56 + UP * 10, Z, 16, 9, 8, 8, W.BLUE)
    for e in (0, 1):
        w.ring(c + np.array([-64.0 - 10 * e, -14 + 12 * e, 22]), W.unit(UP + X * 0.3), 24, 10, 22, 9, GOLD)
    w.part = "mirror with a handle"; c = np.array([-690.0, 60.0, 660.0]); f = W.unit(np.array([0.6, 0, 1.0])); w.ring(c, f, 92, 16, 20, 22, GOLD); w.ring(c - f * 4, f, 52, 8, 56, 13, W.BLUE); w.rod([c - UP * 104, c - UP * 230], 28, 20, 40, GOLD, normal=f); w.part = "combs in a jar"; c = np.array([-560.0, -400.0, 690.0])
    for m in range(4):
        w.ring(c + UP * (30 * m - 60), UP, 50, 27, 10, 13, JADE)
    for q in range(3):
        b = c + np.array([-24.0 + 24 * q, 110 + 12 * q, 8 * q]); g = W.unit(UP + X * 0.16 * (q - 1)); w.plate(b, Z, g, (12, 10, 130), RUBY)
        for m in range(6):
            w.plate(b + g * (18 * m - 44) + X * 17, Z, X, (6, 7, 24), RUBY)
    w.part = "scissors"; c = np.array([540.0, -240.0, 740.0])
    for e in (-1, 1):
        g = W.unit(np.array([0.32 * e, 1.0, 0])); w.plate(c + g * 62, Z, g, (17, 9, 130), W.BLUE); w.ring(c - g * 52, Z, 30, 12, 11, 11, GOLD)
    w.ring(c, Z, 10, 16, 9, 6, RUBY); w.part = "bottle with a bulb"; c = np.array([-420.0, 560.0, 680.0])
    for m in range(4):
        w.ring(c + UP * (26 * m - 40), UP, (34, 46, 40, 16)[m], 25, 13, 11, RUBY)
    w.rod([c + UP * 60, c + np.array([50.0, 70, 0]), c + np.array([90.0, 40, 0])], 9, 9, 24, GOLD, normal=Z); orb(w, c + np.array([112.0, 22, 0]), 27, 14, JADE, 9)
    w.part = "Pauline with a finger up"; c = np.array([420.0, 560.0, 640.0]); w.plate(c, Z, UP, (30, 24, 128), GOLD); w.plate(c + UP * 58 + Z * 13, Z, UP, (20, 8, 28), RUBY)
    for q in range(3):
        w.plate(c + np.array([33.0 + 28 * q, -34 - 6 * q, 8]), Z, UP, (26, 30, 56), GOLD)
    w.plate(c + np.array([26.0, -92, 0]), Z, UP, (110, 32, 56), GOLD)
    for v in (-1, 1):
        for q in range(7):
            t = -1 + q / 3.0; w.plate(c + np.array([72.0 * t, 20 + v * (17 + 9 * (1 - t * t)), -30]), Z, W.unit(X - UP * 0.3 * t * v), (18, 16, 24), RUBY)
    w.part = "vicar with a towel on"; folk(w, np.array([660.0, -130.0, 560.0]), W.unit(np.array([-0.6, 0, 1.0])), W.BLUE, 1.5, GOLD); w.part = "hairpin going round"
    for q in range(16):
        a = 2 * math.pi * q / 16 + 0.2; o = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-o[1], o[0], 0]); c = o * (700 + 30 * (-1) ** q) + Z * (470 + 30 * math.sin(3 * a))
        for e in (-1, 1):
            w.plate(c + o * 8 * e, Z, t, (6, 7, 62), GOLD)
        w.plate(c + t * 34, Z, o, (6, 7, 20), GOLD)
    w.part = "wasp"; c = np.array([60.0, 690.0, 640.0])
    for m in range(6):
        w.ring(c + X * (20 * m - 50) - UP * 3 * m, X, (13, 21, 26, 24, 18, 10)[m], 18, 10, 10, GOLD if m % 2 else RUBY)
    for e in (-1, 1):
        w.plate(c + np.array([-16.0, 46, 24 * e]), W.unit(UP * 0.3 + Z), W.unit(X * 0.8 + UP), (30, 7, 84), W.BLUE)
    w.part = "dog with the same hair"; c = np.array([110.0, -640.0, 740.0]); orb(w, c, np.array([50, 40, 40]), 24, GOLD, 12); h = c + np.array([10.0, 66, 22]); orb(w, h, 34, 18, GOLD, 11); w.plate(h + Z * 40 - UP * 6, Z, X, (14, 10, 18), RUBY)
    for e in (-1, 1):
        w.plate(h + np.array([14.0 * e, 8, 36]), Z, UP, (8, 8, 11), RUBY)
        for q in range(3):
            w.ring(h + np.array([22.0 * (q - 1), 38 - 5 * abs(q - 1), 6 - 20 * (e > 0)]), X, 13, 17, 8, 7, JADE)


def build(w):
    plum(w)
    salon(w)
    dome(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "spectacles", "her eye", "her nose", "her tongue", "mouth wide open", "tooth", "spot of rouge", "curler", "pin through a curler", "hair net", "her face", "round hole", "steel of the dome", "hot air", "chrome rim", "rivet", "dial with a pointer", "flex that curls", "magazine held open", "cup of tea with two biscuits", "mirror with a handle", "combs in a jar", "scissors", "bottle with a bulb", "Pauline with a finger up", "vicar with a towel on", "hairpin going round", "wasp", "dog with the same hair")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windcups", "membrane": "Mobiles", "cytoplasm": ("Teacup", "rings"), "sky": "Barometer"}
FLORA = [
    {"species": "Dahlia", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.59},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.0},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Fuchsia", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Dachshund", "element": "Mass", "count": 2},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Swallow", "element": "Space", "count": 4},
]
HIVES = []
