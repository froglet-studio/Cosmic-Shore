"""The post office in New York, on the seventh of October 1897, at the end of a tube."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, seen, line

KEY = "pneumaticcat"
SEED = 5341
NAME = "The Bible, the Flag, the Peach, and Then the Cat"
DESCRIPTION = "There were pipes under the street, eight inches across, with air in them, and you put the letters in a tin with felt round it, and it went off at thirty miles an hour, and came out at the other post office with a bang. It was the first day. A hundred men in good hats had been asked to come. So what do you send first? They sent a Bible, wrapped up in a flag, and everybody clapped. Then they sent an artificial peach, because one of the men was called that in the newspapers. And then somebody looked round the room, and there was the post office cat. Nobody had asked the cat. It went from one end to the other, and round several corners, and it came out, and they opened the lid. It sat there. It was a black one, and it looked at all of them, one after another, for quite a long time. A man wrote afterwards that it seemed to be dazed for a minute or two, but then it started to run, and they caught it, and put it in a basket that had been got ready. So somebody had known. The core is the cat, in the tin, with the lid just off."
ORIGIN = {
    "maker": "whoever had got the basket ready",
    "today": "ask the cat",
    "needs": "a black cat with big round eyes looking out of the end of an enormous brass tin, its whiskers and its front paws over the edge, the lid swinging open, pipes of all sizes that bend and cross on the walls and go down through the floor, other tins flying about, rows of men in good hats, a Bible in a flag, a peach on a cushion, a basket with a blanket in it, a photographer under a cloth, a clerk with a lever, dials, bags of letters, a wall of small boxes, a mouse who has seen it all from the top of a pipe, and a second cat who was not asked either",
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

FL = -590.0


def folk(w, c, fwd, coat_, k=1.0, *a, **b):
    """Somebody of ordinary height, a hundred and thirty tall, beside the things of these scenes."""
    return man(w, c, fwd, coat_, 0.44 * k, *a, **b)
def cat(w):
    n = 760; r = np.random.default_rng(66)
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)])
        if d[2] > 0.18:
            w.part = "face of the cat"; g = W.unit(np.array([d[0], d[1] + 0.12, 0.02])); w.plate(d * 478, W.unit(d + g * 0.12), W.unit(g - d * float(g @ d)), (31, 12, 52), RUBY)
        else:
            w.part = "brass tin"; w.plate(d * 482, d, W.unit(Z - d * d[2] + 0.01 * X), (40, 14, 46), GOLD if d[2] > -0.35 else RUBY)

    def on_face(x, y, r):
        d = W.unit(np.array([-x, y, math.sqrt(max(1.0, 500.0 ** 2 - x * x - y * y))])); return d * r, d
    w.part = "eye of the cat"
    for e in (-1, 1):
        p, d = on_face(172 * e, 58, 566); u = W.unit(UP - d * d[1])
        for R, T in ((92, JADE), (68, GOLD), (45, GOLD)):
            w.ring(p + d * (8 if T == GOLD else 0), d, R, 24, 21, int(R / 4.2), T)
        w.plate(p + d * 12, d, u, (46, 20, 74), RUBY); w.plate(p + d * 28 + u * 18 - X * 9, d, u, (15, 9, 17), W.BLUE)
    w.part = "nose of the cat"
    for x, y, a, b in ((0, -72, 62, 26), (0, -96, 34, 24)):
        p, d = on_face(x, y, 540); w.plate(p, d, W.unit(UP - d * d[1]), (a, 26, b), JADE)
    for e in (-1, 1):
        for q in range(4):
            p, d = on_face((10 + 26 * q) * e, -128 - (26, 40, 38, 20)[q], 526); w.plate(p, d, W.unit(-X * e + UP * (-0.7 + 0.45 * q)), (11, 17, 30), JADE)
    w.part = "whisker"
    for e in (-1, 1):
        for q in range(4):
            p, d = on_face(110 * e, -118 - 20 * q, 520); g = W.unit(np.array([-e, 0.22 - 0.18 * q, 0.16])); w.rod([p, p + g * 130 + Z * 26, p + g * 290 - UP * 10], 7, 7, 60, W.BLUE, normal=Z)
    w.part = "ear of the cat"
    for e in (-1, 1):
        b = np.array([-250.0 * e, 420, 250.0]); g = W.unit(np.array([-0.42 * e, 0.9, 0.05]))
        for q in range(5):
            m = 170 - 33 * q; w.plate(b + g * (20 + 36 * q), W.unit(Z + X * 0.25 * e), W.unit(np.cross(g, Z)), (35, 20, m), RUBY)
            if q < 4:
                w.plate(b + g * (20 + 36 * q) + Z * 15, W.unit(Z + X * 0.25 * e), W.unit(np.cross(g, Z)), (33, 7, m * 0.55), JADE)
    w.part = "paw over the edge"
    for e in (-1, 1):
        for q in range(3):
            w.plate(np.array([-185.0 * e, -372 - 30 * q, 480.0 + 24 * q - 14 * q * q]), W.unit(Z + UP * (0.8 - 0.7 * q)), X, (44, 40, 118), RUBY)
        for q in range(3):
            w.plate(np.array([-185.0 * e + 38 * (q - 1), -452, 500.0]), W.unit(Z), UP, (27, 34, 34), W.BLUE)
    w.part = "rim of the tin"; w.ring(np.array([0.0, 0, 120.0]), Z, 536, 74, 34, 48, GOLD); w.ring(np.array([0.0, 0, 172.0]), Z, 560, 26, 44, 48, JADE)
    w.part = "lid of the tin"; c = np.array([-800.0, 60, 330.0]); g = W.unit(np.array([0.9, 0, 0.42])); s = W.unit(np.cross(UP, g))
    for R in (60, 120, 180, 240):
        w.ring(c, g, R, 17, 54, int(R / 7), GOLD if R != 180 else RUBY)
    w.ring(c + g * 17, g, 256, 34, 20, 34, JADE); w.part = "hinge"
    for y in (-90, 90):
        w.rod([np.array([-690.0, 60 + y, 250.0]), np.array([-640.0, 60 + y, 200.0]), np.array([-590.0, 60 + y, 160.0])], 26, 26, 40, RUBY, normal=UP)


def tin(w, c, g, k):
    w.part = "tin in a hurry"; g = W.unit(g); s, u = W.tangent_pair(g)
    for q in range(3):
        w.ring(c + g * (-34 + 34 * q) * k, g, 25 * k, 32 * k, 11 * k, 9, GOLD if q % 2 else JADE)
    for e in (-1, 1):
        w.ring(c + g * 58 * e * k, g, 31 * k, 14 * k, 11 * k, 10, RUBY)


def hall(w):
    r = np.random.default_rng(67)
    for i in range(-10, 11):
        for j in range(-10, 11):
            x, z = 84.0 * i, 84.0 * j
            if math.hypot(x, z) < 870:
                w.part = "tile of the floor"; w.plate(np.array([x, FL - 12, z]), UP, X, (81, 15, 81), W.BLUE if (i % 2 or j % 2) else JADE)
    w.part = "small box"; n = 60
    for i in range(n):
        a = math.tau * i / n
        if math.sin(a) > 0.77:
            continue
        for y in range(5):
            w.plate(on_(a, FL + 42 + 60 * y, 1010), on_(a, 0, 1), UP, (54, 20, 56), W.BLUE)
            if (i * 7 + y * 3) % 5 == 0:
                w.plate(on_(a, FL + 42 + 60 * y, 992), on_(a, 0, 1), UP, (30, 13, 9), GOLD)
    w.part = "pipe"
    for m in range(13):
        a = 2.62 + 0.415 * m; R = 900 + 24 * (m % 3); T = (GOLD, JADE, RUBY)[m % 3]; rr = 26 + 9 * (m % 3); top = 330 - 70 * (m % 4)
        if math.sin(a) > 0.74:
            continue
        P = [on_(a, FL + 6, R), on_(a, -300, R), on_(a, top - 160, R), on_(a + 0.10, top - 40, R), on_(a + 0.28, top, R), on_(a + 0.52, top + 24, R - 20)]; P = [p * min(1.0, 1110 / np.linalg.norm(p)) for p in P]
        for A, B in zip(P[:-1], P[1:]):
            g = W.unit(B - A); L = np.linalg.norm(B - A); k = max(1, int(L / 86))
            for q in range(k):
                w.ring(A + g * L * (q + 0.5) / k, g, rr, L / k * 0.95, 13, 9, T)
            w.ring(B, g, rr + 12, 15, 11, 10, W.BLUE)
    for a, y, g in ((0.55, 250, (-1, 0.3, 0.2)), (0.85, 500, (1, -0.2, 0)), (2.45, 430, (-0.8, -0.5, 0.2)), (2.75, 60, (0.5, 0.8, 0)), (0.30, 20, (0, 1, 0.2)), (1.7, 640, (1, 0.1, 0.1)), (2.95, 330, (0.2, -1, 0)), (4.7, 520, (1, 0.2, 0))):
        tin(w, on_(a, y, 760 if abs(y) < 520 else 620), np.array(g, float), 1.0)


def everybody(w):
    r = np.random.default_rng(68); w.part = "man in a good hat"
    for q in range(26):
        a = (0.10 + 0.105 * (q % 9)) if q < 13 else (2.22 + 0.105 * (q % 9)); R = 640 + 85 * ((q // 4) % 3); c = on_(a, FL + 4, R)
        if R > 700 and 0.95 < a < 2.2:
            continue
        f = W.unit(np.array([-c[0], 0, -c[2]])); T = (W.BLUE, JADE, RUBY)[q % 3]; k = 1.0 + 0.12 * (q % 2); folk(w, c, f, T, k, GOLD, ((0.3, 0.8 * (q % 3 == 0)), (0.2, 0.2)), T); w.ring(c + UP * 146 * k, UP, 25, 7, 13, 11, RUBY if T != RUBY else JADE); w.ring(c + UP * 166 * k, UP, 15, 34, 9, 9, RUBY if T != RUBY else JADE)
    w.part = "Bible in a flag"; c = np.array([190.0, FL + 6, 800.0]); w.plate(c + UP * 34, UP, X, (70, 9, 100), GOLD)
    for x in (-40, 40):
        w.plate(c + X * x + UP * 16, X, UP, (60, 9, 28), GOLD)
    for q in range(5):
        w.plate(c + UP * 58 + X * (-32 + 16 * q), UP, Z, (14, 32, 62), RUBY if q % 2 else W.BLUE)
    w.plate(c + UP * 78 + X * 18, UP, X, (26, 7, 30), JADE)
    w.part = "peach on a cushion"; c = np.array([10.0, FL + 6, 830.0]); w.plate(c + UP * 34, UP, X, (70, 9, 90), GOLD); w.plate(c + UP * 50, UP, X, (58, 20, 72), JADE)
    for x in (-34, 34):
        w.plate(c + X * x + UP * 16, X, UP, (60, 9, 28), GOLD)
    for i in range(24):
        y = 1 - 2 * (i + 0.5) / 24; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); w.plate(c + UP * 88 + d * 26, d, W.unit(np.cross(d, UP) + 0.01 * X), (19, 9, 19), GOLD if i % 5 else RUBY)
    w.plate(c + UP * 118 + X * 13, UP, X, (13, 5, 30), JADE)
    w.part = "basket with a blanket in it"; c = np.array([-190.0, FL + 6, 800.0])
    for q in range(3):
        w.ring(c + UP * (13 + 22 * q), UP, 50 + 4 * q, 20, 11, 14, GOLD if q % 2 else RUBY)
    w.plate(c + UP * 34, UP, X, (70, 24, 70), W.BLUE)
    w.part = "photographer under a cloth"; c = np.array([-430.0, FL + 4, 640.0]); f = W.unit(np.array([0.6, 0, -0.75])); s = np.cross(UP, f)
    for e in (-1, 0, 1):
        w.rod([c + f * 60 + UP * 120, c + f * (60 + 24 * abs(e) - 30) + s * 24 * e + UP * 60, c + f * (60 + 44 * abs(e) - 56) + s * 46 * e + UP * 3], 8, 8, 46, GOLD, normal=s)
    w.plate(c + f * 62 + UP * 150, f, UP, (58, 54, 58), RUBY); w.ring(c + f * 104 + UP * 150, f, 17, 28, 8, 10, GOLD); w.plate(c + UP * 138, UP, f, (70, 40, 64), JADE); w.plate(c - f * 30 + UP * 70, f, UP, (56, 40, 100), JADE)
    for e in (-1, 1):
        w.plate(c - f * 30 + s * 14 * e + UP * 10, f, UP, (18, 18, 20), W.BLUE)
    w.part = "clerk with a lever"; c = np.array([450.0, FL + 4, 610.0]); f = W.unit(np.array([0.7, 0, -0.6])); folk(w, c, f, GOLD, 1.25, GOLD, ((1.0, 0.3), (0.9, 0.3)), W.BLUE); w.rod([c + f * 100 + UP * 6, c + f * 92 + UP * 70, c + f * 76 + UP * 124], 13, 13, 40, RUBY, normal=np.cross(UP, f)); w.plate(c + f * 108 + UP * 12, UP, f, (60, 22, 60), RUBY)
    w.part = "dial"
    for a, y in ((0.42, -210), (0.52, -210), (2.58, -210), (2.70, -210)):
        c = on_(a, y, 870); o = -on_(a, 0, 1); w.ring(c, o, 36, 15, 13, 14, GOLD); w.plate(c, o, UP, (50, 6, 50), W.BLUE); w.plate(c + o * 8, o, W.unit(UP + on_(a + 1.57, 0, y * 0.004 + 1)), (6, 6, 40), RUBY)
    w.part = "bag of letters"
    for x, z in ((560, 400), (620, 300), (-600, 380), (330, 860), (-330, 850)):
        c = np.array([x, FL + 4, z], float)
        for q in range(3):
            w.ring(c + UP * (17 + 28 * q), UP, (32, 36, 24)[q], 26, 11, 9, JADE if (x + q) % 2 else W.BLUE)
        w.ring(c + UP * 88, UP, 13, 14, 9, 7, RUBY)
    w.part = "mouse on a pipe"; c = on_(0.62, 330, 830); w.plate(c, UP, X, (24, 22, 36), W.BLUE); w.plate(c + UP * 14 + X * 24, UP, X, (17, 17, 21), W.BLUE); w.rod([c - X * 20, c - X * 46 - UP * 9, c - X * 58 - UP * 40], 5, 5, 26, W.BLUE, normal=Z)
    for e in (-1, 1):
        w.plate(c + UP * 30 + X * 22 + Z * 10 * e, Z, UP, (13, 5, 13), JADE)
    w.part = "second cat who was not asked either"; c = np.array([80.0, FL + 6, 610.0]); w.plate(c + UP * 34, W.unit(Z + UP * 0.4), UP, (38, 38, 62), GOLD); w.plate(c + UP * 82 + Z * 8, UP, X, (36, 34, 42), GOLD); w.rod([c + X * 24 + UP * 7, c + X * 58 + UP * 8, c + X * 72 + UP * 40], 11, 11, 30, GOLD, normal=Z)
    for e in (-1, 1):
        w.plate(c + UP * 108 + X * 13 * e + Z * 6, Z, UP, (13, 7, 19), GOLD)


def build(w):
    cat(w)
    everybody(w)
    hall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face of the cat", "brass tin", "eye of the cat", "nose of the cat", "whisker", "ear of the cat", "paw over the edge", "rim of the tin", "lid of the tin", "hinge", "tin in a hurry", "tile of the floor", "small box", "pipe", "man in a good hat", "Bible in a flag", "peach on a cushion", "basket with a blanket in it", "photographer under a cloth", "clerk with a lever", "dial", "bag of letters", "mouse on a pipe", "second cat who was not asked either")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Pillarbox", "membrane": "Thereismoreofhim", "cytoplasm": ("Envelope", "streams"), "sky": "Knewhewouldcome"}
FLORA = [
    {"species": "PipeCoral", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "OrganPipe", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.49},
    {"species": "Trumpet", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "JugVine", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Nemichthys", "element": "Mass", "count": 2},
    {"species": "Eunice", "element": "Time", "count": 3},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
