"""The inside of a school lunch box, at five past twelve, on a bench by the wall."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "lunchboxlid"
SEED = 5394
NAME = "She Is Hoping That It Is Not Egg"
DESCRIPTION = "It has been dark in here since twenty to eight. There has been some running, and a bus, and once it was upside down. The apple has got a bruise and is not speaking to the bottle. Everything smells of everything else. Then there are two clicks, and the light comes in, and there she is. She has been thinking about this since the second half of Maths. Please let it be ham. Please let it be cheese. She has shut her nose, to be on the safe side. The note from her dad says that it is a surprise. It is not a surprise. It has been egg since September. Right down in the corner behind the crisps there is something green from last term, with fur on, and it has started to think. The core is her. She has not looked down yet."
ORIGIN = {
    "maker": "a dad, in a hurry, in the dark",
    "today": "please let it be ham",
    "needs": "a girl with two long plaits that hang down into the box, round glasses, freckles and a gap in her teeth, a lid leaning back with a sun stuck on it, eight finger ends on the edge, two clips, a sandwich cut in two in silver paper, and it is egg, an apple with a bruise and one bite, a carton with a bent straw, a bag of crisps, a small orange, a pot with a spoon, four sticks of carrot, a bottle held in by a strap, a note with a heart on it, a line of ants going up the side with a crumb each, a dinosaur who is not allowed at school, and a green thing with fur on and two eyes that has been in the corner since last term",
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
def girl(w):
    N = 450
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); hair = d[2] < 0.06 or d[1] > 0.60 + 0.10 * abs(d[0]); w.part = "hair of the girl" if hair else "girl"; w.plate(d * (502 if hair else 486), d, W.unit(X * (1 if d[0] > 0 else -1) - UP * 0.6 - d * ((X * (1 if d[0] > 0 else -1) - UP * 0.6) @ d)) if hair else W.unit(np.cross(d, UP) + 0.01 * X), (46, 22, 82) if hair else (57, 13, 57), RUBY if hair else W.BLUE)
    w.part = "round glasses"
    for e in (-1, 1):
        d = W.unit(np.array([0.35 * e, 0.13, 0.92])); c = d * 520; w.ring(c, d, 146, 26, 26, 28, GOLD); w.part = "eye of the girl"; s = W.unit(np.cross(UP, d)); u = np.cross(d, s); w.ring(c - d * 6, d, 62, 16, 34, 13, JADE); w.plate(c + d * 14 + u * 8, d, u, (54, 24, 62), RUBY); w.plate(c + d * 28 + u * 24 + s * 12, d, u, (17, 10, 19), W.BLUE); w.part = "eyebrow of the girl"
        for q in range(4):
            w.plate(c + s * 46 * (q - 1.5) + u * (196 + 13 * (q - 1.5) * -e), d, W.unit(s - u * 0.32 * e), (24, 24, 45), RUBY)
        w.part = "round glasses"
    for q in range(3):
        w.plate(np.array([34.0 * (q - 1), 96.0 + 9 * (q == 1), 534.0]), Z, X, (24, 24, 32), GOLD)
    w.part = "nose of the girl"; orb(w, np.array([0, -52.0, 516.0]), np.array([46, 44, 44]), 26, GOLD, 12); w.part = "freckle"
    for q in range(14):
        e = 1 if q % 2 else -1; p = W.unit(np.array([(0.22 + 0.065 * (q // 2 % 4)) * e, -0.12 - 0.075 * (q % 3), 0.88])); w.plate(p * 508, p, UP, (15, 11, 15), GOLD)
    w.part = "mouth of the girl"
    for q in range(12):
        t = math.tau * q / 12; p = W.unit(np.array([0.27 * math.cos(t), -0.43 + 0.15 * math.sin(t), 0.84])); w.plate(p * 524, p, W.unit(-X * math.sin(t) * 0.27 + UP * math.cos(t) * 0.15), (34, 34, 66), RUBY)
    w.part = "teeth of the girl"
    for q in (-2, -1, 1, 2):
        p = W.unit(np.array([0.075 * q, -0.385, 0.86])); w.plate(p * 530, p, UP, (36, 22, 56), GOLD)


def plaits(w):
    for e in (-1, 1):
        P = [np.array([430.0 * e, 190.0, 330.0]), np.array([545.0 * e, 40.0, 430.0]), np.array([560.0 * e, -160.0, 520.0]), np.array([520.0 * e, -340.0, 600.0])]; w.part = "plait"
        for q in range(11):
            t = q / 10; k = min(2, int(t * 3)); r = t * 3 - k; c = P[k] * (1 - r) + P[k + 1] * r; g = W.unit(P[k + 1] - P[k]); s = W.unit(np.cross(g, Z)); f = np.cross(s, g)
            for m in (-1, 1):
                w.plate(c + s * 33 * m, W.unit(f + s * 0.35 * m), W.unit(g - s * 0.85 * m), (44, 40, 76), RUBY)
        w.part = "ribbon"; c = P[3]
        for m in (-1, 1):
            w.plate(c + np.array([48.0 * m, -20, 16]), Z, W.unit(X * m + UP * 0.5), (44, 16, 80), JADE); w.plate(c + np.array([22.0 * m, -78, 10]), Z, W.unit(UP + X * 0.25 * m), (22, 12, 70), JADE)
        w.plate(c + np.array([0, -20, 30.0]), Z, UP, (34, 24, 34), JADE)


def box(w):
    """The four sides run towards you from the opening, and the lid leans back behind her head."""
    w.part = "side of the box"
    for k in range(5):
        z = 330.0 + 108 * k
        for e in (-1, 1):
            for j in range(-6, 6):
                p = np.array([(812.0 - 12 * k) * e, 92.0 * j + 20, z])
                if np.linalg.norm(p) < 1110:
                    w.plate(p, X, Z, (87, 20, 102), JADE if k == 0 else W.BLUE if (j + k) % 3 else JADE)
        for i in range(-8, 9):
            p = np.array([95.0 * i, -628.0, z])
            if np.linalg.norm(p) < 1112:
                w.plate(p, UP, Z, (90, 18, 102), W.BLUE if (i + k) % 4 else JADE)
    w.part = "edge of the box"
    for e in (-1, 1):
        for j in range(-6, 7):
            w.plate(np.array([822.0 * e, 92.0 * j + 10, 262.0]), Z, UP, (66, 34, 88), GOLD)
    for i in range(-8, 9):
        w.plate(np.array([95.0 * i, -622.0, 262.0]), Z, X, (56, 34, 91), GOLD)
    w.part = "lid leaning back"; g = W.unit(np.array([0, 0.86, -0.55])); n = np.cross(X, g)
    for j in range(5):
        for i in range(-7, 8):
            p = np.array([98.0 * i, 610.0, 240.0]) + g * 96 * j
            if 560 < np.linalg.norm(p) < 1105:
                w.plate(p, n, X, (91, 20, 93), GOLD if j == 0 or abs(i) == 7 else JADE)
    w.part = "sun stuck on the lid"; c = np.array([250.0, 610.0, 240.0]) + g * 200 + n * (24 if n[2] > 0 else -24); m = n if n[2] > 0 else -n; w.ring(c, m, 56, 16, 52, 14, GOLD)
    for q in range(10):
        b = math.tau * q / 10; o = X * math.cos(b) + g * math.sin(b); w.plate(c + o * 112, m, o, (17, 12, 44), GOLD)
    w.part = "clip"
    for e in (-1, 1):
        c = np.array([380.0 * e, -590.0, 226.0]); w.plate(c, Z, UP, (110, 30, 120), RUBY); w.plate(c + UP * 74 + Z * 12, Z, X, (30, 26, 92), W.BLUE)
    w.part = "finger end on the edge"
    for e in (-1, 1):
        for q in range(4):
            c = np.array([810.0 * e, 250.0 - 74 * q, 316.0]); w.rod([c + X * 44 * e, c, c - X * 58 * e + Z * 26], 58, 52, 40, W.BLUE, normal=Z, taper=lambda t: 1 - 0.2 * t); w.plate(c - X * 58 * e + Z * 58, Z, X, (36, 9, 36), RUBY)


def lunch(w):
    y = -612.0; w.part = "bread"
    for k, (x, z, turn) in enumerate(((-60.0, 700.0, 0.25), (190.0, 610.0, -0.2))):
        g = W.unit(np.array([math.cos(turn), 0, math.sin(turn)])); s = np.cross(UP, g); c = np.array([x, y + 30, z])
        for lay in range(5):
            T = (W.BLUE, JADE, GOLD, GOLD, W.BLUE)[lay]; w.part = ("bread", "lettuce", "egg", "egg", "bread")[lay]; big = (1.0, 1.10, 1.05, 1.02, 1.0)[lay]
            for m in range(5):
                wide = (236 - 46 * m) * big; w.plate(c + UP * (20 + 40 * lay) + s * (40 * m - 74), UP, g, (37, (38, 16, 38, 38, 38)[lay], wide), T)
        w.part = "silver paper"
        for m in range(6):
            w.plate(c + g * (52 * m - 130) + s * (-122 - 10 * (m % 2)) - UP * (2 + 6 * (m % 2)), W.unit(UP + s * 0.4 * (-1) ** m), s, (49, 9, 74), W.BLUE)
    w.part = "apple"; c = np.array([-395.0, y + 122, 640.0]); r = 112
    for i in range(80):
        v = 1 - 2 * (i + 0.5) / 80; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); bite = d @ W.unit(np.array([0.55, 0.35, 0.75])) > 0.80; w.part = "bite out of the apple" if bite else "apple"; w.plate(c + d * (r - 26 if bite else r), d, W.unit(np.cross(d, UP) + 0.01 * X), (39, 13, 39), W.BLUE if bite else RUBY)
    w.part = "stalk"; w.plate(c + UP * 140, Z, W.unit(UP + X * 0.3), (12, 12, 56), GOLD); w.plate(c + UP * 150 + X * 46, W.unit(UP - X * 0.4), X, (36, 9, 66), JADE); w.part = "bruise"; p = W.unit(np.array([-0.5, -0.1, 0.86])); w.plate(c + p * 120, p, UP, (40, 10, 34), JADE)
    w.part = "carton"; c = np.array([-600.0, y + 150, 560.0]); f = W.unit(np.array([0.5, 0, 0.86])); s = np.cross(UP, f)
    for j in range(4):
        for i in range(3):
            w.plate(c + f * 72 + s * 56 * (i - 1) + UP * (70 * j - 105), f, UP, (53, 14, 67), RUBY if j in (0, 3) else JADE)
        for e in (-1, 1):
            for i in range(2):
                w.plate(c + s * 90 * e + f * (32 - 64 * i) + UP * (70 * j - 105), s, UP, (60, 13, 67), JADE)
    for i in range(3):
        w.plate(c + UP * 148 + s * 58 * (i - 1), UP, f, (55, 14, 130), GOLD)
    write_(w, "JUICE", c + f * 86, f, UP, 6.4, 9, GOLD); w.part = "bent straw"; w.rod([c + UP * 150 + s * 40, c + UP * 290 + s * 46, c + UP * 330 + s * 120], 17, 17, 40, W.BLUE, normal=f)
    w.part = "bag of crisps"; c = np.array([470.0, y + 160, 560.0]); f = W.unit(np.array([-0.45, 0.12, 0.88])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for i in range(5):
        for j in range(6):
            a, b = (i - 2) / 2, (j - 2.5) / 2.5; puff = 58 * (1 - 0.7 * a * a) * (1 - 0.7 * b * b); w.plate(c + s * 50 * (i - 2) + u * 54 * (j - 2.5) + f * puff, W.unit(f + s * 0.5 * a + u * 0.4 * b), u, (47, 12, 51), RUBY if j in (0, 5) else GOLD if (i + j) % 2 else RUBY)
    w.part = "top of the bag"
    for i in range(9):
        w.plate(c + s * 28 * (i - 4) + u * 172, W.unit(f + s * 0.5 * (-1) ** i), u, (24, 9, 34), GOLD)
    w.part = "small orange"; orb(w, np.array([-225.0, y + 66, 840.0]), 64, 48, GOLD, 13); w.plate(np.array([-225.0, y + 133, 846.0]), UP, X, (17, 10, 17), JADE)


def extras(w):
    y = -612.0; w.part = "pot"; c = np.array([392.0, y, 800.0])
    for j in range(3):
        w.ring(c + UP * (24 + 42 * j), UP, 56 + 7 * j, 39, 13, 14, W.BLUE if j != 1 else RUBY)
    w.part = "spoon"; w.rod([c + np.array([-20.0, 60, 0]), c + np.array([66.0, 236, 24])], 17, 11, 60, JADE, normal=Z); w.plate(c + np.array([84.0, 276, 29]), Z, W.unit(X * 0.4 + UP), (54, 13, 78), JADE); w.part = "carrot stick"
    for q in range(4):
        w.plate(np.array([90.0 + 31 * q, y + 19 + 6 * (q % 2), 858.0 - 9 * q]), UP, W.unit(Z + X * (0.10 * q - 0.2)), (25, 25, 156), GOLD)
    w.part = "bottle"; c = np.array([700.0, -40.0, 590.0])
    for j in range(8):
        w.ring(c + UP * (62 * j - 310), UP, 66 if j < 6 else 48 - 9 * (j - 6), 57, 14, 13, RUBY if j == 7 else JADE if j in (0, 5) else W.BLUE)
    w.part = "strap round the bottle"
    for q in range(7):
        b = math.pi * (q + 0.5) / 7 + math.pi / 2; w.plate(c + np.array([math.cos(b) * 94, -60, math.sin(b) * 94]), np.array([math.cos(b), 0, math.sin(b)]), UP, (44, 12, 58), GOLD)
    w.part = "note"; c = np.array([-20.0, -390.0, 640.0]); f = W.unit(np.array([0.05, 0.42, 0.9])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for i in range(4):
        for j in range(2):
            w.plate(c + s * 68 * (i - 1.5) + u * 66 * (j - 0.5), f, u, (66, 8, 64), W.BLUE)
    w.part = "word on the note"; write_(w, "SURPRISE", c + f * 11 + u * 26, f, UP, 5.0, 6, RUBY); w.part = "heart on the note"
    for e in (-1, 1):
        w.plate(c + f * 11 - u * 31 + s * 9 * e, f, W.unit(u + s * 0.75 * e), (19, 9, 34), RUBY)
    w.part = "ant with a crumb"
    for q in range(9):
        c = np.array([-(778.0 - 6 * (q % 2)), -520.0 + 68 * q, 700.0 - 22 * q]); g = W.unit(np.array([0, 1.0, -0.32])); s = np.cross(X, g)
        if np.linalg.norm(c) > 1090:
            continue
        for m in range(3):
            w.plate(c + g * 21 * (m - 1), X, g, ((19, 13, 17)[m], 13, 17), RUBY)
        for m in (-1, 1):
            w.plate(c + s * 21 * m, X, W.unit(s + g * 0.4 * m), (6, 6, 22), RUBY)
        w.plate(c + g * 40 + X * 7, X, g, (17, 17, 15), GOLD if q % 3 else W.BLUE)
    w.part = "green thing from last term"; c = np.array([628.0, y + 66, 640.0]); r = np.random.default_rng(4)
    for i in range(90):
        d = W.unit(r.normal(size=3) + UP * 0.35); w.plate(c + d * np.array([92, 66, 70]) * (1 + 0.12 * (i % 3)), W.unit(np.cross(d, r.normal(size=3))), d, (9, 9, 40), JADE)
    orb(w, c, np.array([66, 48, 52]), 36, JADE, 12); w.part = "eyes of the green thing"
    for e in (-1, 1):
        p = c + np.array([30.0 * e - 34, 74, 76]); orb(w, p, 23, 16, W.BLUE, 9); w.plate(p + W.unit(np.array([-0.5, 0.3, 0.8])) * 31, W.unit(np.array([-0.5, 0.3, 0.8])), UP, (15, 9, 19), RUBY)
    w.part = "dinosaur"; c = np.array([-600.0, y, 790.0]); f = W.unit(np.array([0.9, 0, 0.35])); s = np.cross(UP, f); w.rod([c + UP * 62 - f * 125, c + UP * 70 - f * 60, c + UP * 88, c + UP * 104 + f * 46, c + UP * 190 + f * 82], 58, 58, 34, JADE, normal=UP, taper=lambda t: 0.35 + 1.1 * math.sin(math.pi * min(1, 0.12 + 0.80 * t))); w.plate(c + UP * 206 + f * 116, UP, f, (40, 42, 76), JADE); w.plate(c + UP * 216 + f * 118 + s * 24, s, UP, (13, 9, 15), RUBY)
    for e in (-1, 1):
        for m in (-1, 1):
            w.plate(c + UP * 27 + f * 40 * m + s * 25 * e, f, UP, (25, 25, 54), JADE)
    for q in range(6):
        w.plate(c + UP * (108 + 10 * q + 6 * max(0, q - 3) ** 2) + f * (27 * q - 86), s, W.unit(UP - f * 0.3), (22, 9, 30), GOLD)


def build(w):
    girl(w)
    plaits(w)
    box(w)
    lunch(w)
    extras(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "girl", "hair of the girl", "round glasses", "eye of the girl", "eyebrow of the girl", "nose of the girl", "freckle", "mouth of the girl", "teeth of the girl", "plait", "ribbon", "side of the box", "edge of the box", "lid leaning back", "sun stuck on the lid", "clip", "finger end on the edge", "bread", "lettuce", "egg", "silver paper", "apple", "bite out of the apple", "stalk", "bruise", "carton", "bent straw", "bag of crisps", "top of the bag", "small orange", "pot", "spoon", "carrot stick", "bottle", "strap round the bottle", "note", "word on the note", "heart on the note", "ant with a crumb", "green thing from last term", "eyes of the green thing", "dinosaur")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Feast", "membrane": "Beetles", "cytoplasm": ("Teacup", "clumps"), "sky": "Dawn"}
FLORA = [
    {"species": "Strawberry", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Banana", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Carrot", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Ant", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Chalcosoma", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
