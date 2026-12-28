"""The dark under a sofa, looking out, at about the height of a mouse, on a Tuesday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "undersofa"
SEED = 5405
NAME = "So That Is Where They All Went"
DESCRIPTION = "It is very low, and it goes back a long way. There are nine socks under here, and no two of them have ever met. There is a marble, and a spoon, and the piece of the jigsaw that would have been the dog's nose, and the money that he said she had never given him. The dust has been left alone so long that it has got shapes, and one of them has got ears. Somebody has pulled up the frill to have a look. The core is him. He is a cat, and he is upside down, and he only wants the one thing. It is a small rubber ball with a bell in it, and it is right at the back, behind you. He has put one arm in, as far as it will go, and he is patting. He has got a biscuit, and a hair slide, and a very surprised spider. He is going to be here until tea."
ORIGIN = {
    "maker": "four people and a dog, over eleven years",
    "today": "never",
    "needs": "a cat looking in upside down, an arm with a white paw and the claws out, a frill of cloth with tassels lifted at the middle, springs hanging down through the sacking, floor boards going away, socks that do not match, balls of dust, a dust ball with ears, a marble, a spoon, a piece of a jigsaw, coins, a pencil, a hair slide, a biscuit with a bite out of it, a remote control, a toy car, a spider with its arms up, a small ball with a bell in it, a playing card, a wooden foot on each side, a slipper beyond, and the light from the room",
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
def cat(w):
    """The whole of it is upside down: chin at the top, ears at the floor."""
    N = 600
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); white = d[2] > 0.2 and v > 0.22 and abs(d[0]) < 0.62; stripe = v < 0.1 and math.sin(11 * d[0] * (1.4 - v)) > 0.45; w.part = "cat"; g = W.unit(d * np.array([1, 0.4, 0]) + 0.02 * X + UP * 0.6 * v); g = W.unit(g - d * (g @ d)); w.plate(d * 492, W.unit(d + g * 0.22), g, (42, 14, 66), W.BLUE if white else RUBY if stripe else GOLD)
    for e in (-1, 1):
        d = W.unit(np.array([0.42 * e, -0.10, 0.90])); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 516; w.part = "eye of the cat"; w.ring(c, d, 104, 22, 28, 24, RUBY)
        for x in range(-2, 3):
            for y in range(-2, 3):
                if math.hypot(x, y) < 2.5 and x:
                    w.plate(c + d * 6 + s * 36 * x + u * 36 * y, d, u, (34, 15, 34), JADE)
        for y in range(-2, 3):
            w.plate(c + d * 14 + u * 36 * y, d, u, (34 - 7 * abs(y), 15, 35), RUBY)
        w.plate(c + d * 28 + s * 30 - u * 42, d, u, (24, 9, 24), W.BLUE); w.part = "ear of the cat"
        for m in range(5):
            wide = 210 * (1 - m / 5.2); p0 = np.array([330.0 * e, -400.0 - 50 * m, 215.0 + 6 * m]) + X * 13 * m * e
            for x in range(3):
                p = p0 + X * wide / 3 * (x - 1)
                if np.linalg.norm(p) > 515:
                    w.plate(p, W.unit(Z + X * 0.2 * e), UP, (wide / 3 - 4, 20, 46), RUBY if x == 1 and m < 4 else GOLD)
        w.part = "whisker"
        for q in range(4):
            w.rod([np.array([110.0 * e, 150.0, 535.0]), np.array([330.0 * e, 160.0 + 34 * (q - 1.5), 545.0]), np.array([560.0 * e, 170.0 + 74 * (q - 1.5), 470.0])], 8, 8, 62, W.BLUE, normal=Z)
        w.part = "cheek of the cat"; orb(w, np.array([84.0 * e, 178.0, 506.0]), np.array([98, 78, 66]), 40, W.BLUE, 14)
    w.part = "nose of the cat"
    for m in range(3):
        w.plate(np.array([0, 86.0 + 21 * m, 562.0]), Z, X, (19, 22, 76 - 24 * m), RUBY)
    w.part = "mouth of the cat"; orb(w, np.array([0, 262.0, 478.0]), np.array([58, 42, 46]), 20, RUBY, 13)
    for e in (-1, 1):
        w.plate(np.array([34.0 * e, 214.0, 566.0]), Z, UP, (13, 13, 40), W.BLUE)


def arm(w):
    w.part = "arm of the cat"; P = W.resample(np.array([[-560.0, -190.0, 140.0], [-560.0, -340.0, 330.0], [-430.0, -440.0, 500.0], [-250.0, -480.0, 640.0]]), 52)
    for i in range(len(P) - 1):
        p = (P[i] + P[i + 1]) / 2; g = W.unit(P[i + 1] - P[i]); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); r = 92 - 1.2 * i
        for q in range(14):
            b = math.tau * q / 14; o = s * math.cos(b) + u * math.sin(b); x = p + o * r
            if np.linalg.norm(x) > 520:
                w.plate(x, o, g, (math.tau * r / 14 - 4, 15, 48), W.BLUE if i > len(P) - 5 else RUBY if i % 3 == 1 else GOLD)
    c = P[-1]; g = W.unit(np.array([0.72, -0.12, 0.45])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.part = "paw of the cat"; orb(w, c + g * 40, np.array([104, 78, 88]), 44, W.BLUE, 15)
    for q in range(4):
        k = c + g * 118 + s * (39 * q - 58) - u * 10; orb(w, k, 34, 14, W.BLUE, 12); w.part = "claw of the cat"; w.rod([k + g * 32, k + g * 62 - u * 4, k + g * 78 - u * 24], 11, 13, 25, RUBY, normal=s); w.part = "paw of the cat"


def under(w):
    w.part = "floor board"; r = np.random.default_rng(13)
    for x in range(-10, 11):
        off = r.uniform(0, 150)
        for z in range(-5, 6):
            p = np.array([86.0 * x, -672.0, 150.0 * z + off])
            if np.linalg.norm(p) < 1085:
                w.plate(p, UP, Z, (80, 20, 143), GOLD if (x * 3 + z * 5) % 11 == 0 else W.BLUE)
    w.part = "sacking"
    for x in range(-9, 10):
        for z in range(-2, 9):
            p = np.array([90.0 * x, 640.0 - 26 * math.cos(0.5 * x) * math.cos(0.6 * z), 90.0 * z - 60])
            if np.linalg.norm(p) < 1090 and r.random() > 0.05:
                w.plate(p, UP, X if (x + z) % 2 else Z, (76, 13, 84), JADE if (x + z) % 2 else W.BLUE)
    w.part = "spring"
    for x, z, T in ((-560.0, 420.0, GOLD), (-250.0, 600.0, GOLD), (330.0, 560.0, GOLD), (640.0, 380.0, GOLD), (-700.0, 160.0, GOLD), (690.0, 90.0, GOLD)):
        for q in range(38):
            b = 0.55 * q; h = 46 + 18 * math.cos(math.tau * q / 38); p = np.array([x + h * math.cos(b), 590.0 - 5.4 * q, z + h * math.sin(b)]); w.plate(p, UP, W.unit(np.array([-math.sin(b), -0.12, math.cos(b)])), (12, 12, 0.55 * h * 0.9), T)
    w.part = "frill of the sofa"
    for q in range(-16, 17):
        x = 52.0 * q; lift = 330 * math.exp(-(x / 330) ** 2); top = 600.0; bottom = -430.0 + lift * 2.6
        n = max(1, int((top - bottom) / 78)) if abs(x) > 480 else 1 if abs(x) > 420 else 0; z = 130.0 + 24 * (-1) ** q
        for m in range(n):
            p = np.array([x, top - 78 * (m + 0.5), z])
            if 560 < np.linalg.norm(p) < 1090:
                w.plate(p, W.unit(Z + X * 0.4 * (-1) ** q), UP, (50, 13, 73), RUBY)
        if n > 1:
            w.part = "tassel"; p = np.array([x, top - 78 * n - 22, z]); w.plate(p, Z, UP, (16, 14, 38), GOLD); w.part = "frill of the sofa"
    w.part = "foot of the sofa"
    for e in (-1, 1):
        for m in range(5):
            w.ring(np.array([760.0 * e, 400.0 - 0 * m, 0]) * 0 + np.array([745.0 * e, -620.0 + 62 * m, 330.0]), UP, 44 + 10 * abs(m - 2), 58, 20, 13, GOLD if m % 2 else JADE)
        w.ring(np.array([745.0 * e, -310.0, 330.0]), UP, 84, 40, 22, 16, JADE)


def lost(w):
    r = np.random.default_rng(14); w.part = "sock"
    for i, (x, z, a, T, U) in enumerate(((430.0, 560.0, 0.4, RUBY, W.BLUE), (640.0, 540.0, 2.0, JADE, GOLD), (-600.0, 560.0, 2.6, JADE, RUBY), (250.0, 700.0, -0.5, GOLD, JADE), (560.0, 160.0, 1.0, W.BLUE, RUBY))):
        g = np.array([math.cos(a), 0, math.sin(a)]); s = np.cross(UP, g); c = np.array([x, -640.0, z])
        for q in range(8):
            t = q; p = c + g * 24 * (min(t, 4) - 3) + s * 24 * max(0, t - 4)
            w.plate(p, UP, g if t < 5 else s, (62, 26, 23), T if q % 2 else U)
    w.part = "ball of dust"
    for x, z, R, n in ((-330.0, 740.0, 50, 60), (90.0, 640.0, 40, 44), (760.0, 220.0, 72, 80), (-760.0, 80.0, 64, 70)):
        c = np.array([x, -652.0 + R, z])
        for q in range(n):
            d = W.unit(r.normal(size=3)); p = c + d * R * r.uniform(0.75, 1.1); g = W.unit(np.cross(d, W.unit(r.normal(size=3)))); w.plate(p, d, g, (6, 6, r.uniform(28, 56)), W.BLUE)
    w.part = "dust ball with ears"; c = np.array([760.0, -580.0, 220.0])
    for e in (-1, 1):
        w.plate(c + np.array([-34.0 + 34 * e, 96, 30]), Z, W.unit(UP + X * 0.3 * e), (22, 9, 56), W.BLUE); w.plate(c + np.array([-30.0 + 17 * e, 14, 84]), Z, UP, (13, 9, 17), RUBY)
    w.part = "marble"; orb(w, np.array([110.0, -622.0, 760.0]), 36, 26, JADE, 11); w.part = "small ball with a bell"; c = np.array([-60.0, -590.0, 800.0]); orb(w, c, 60, 40, RUBY, 13); w.ring(c, W.unit(X + UP * 0.4), 70, 15, 9, 18, GOLD); w.part = "spoon"; w.rod([np.array([330.0, -645.0, 420.0]), np.array([470.0, -640.0, 330.0])], 15, 12, 50, W.BLUE, normal=UP); w.ring(np.array([300.0, -645.0, 440.0]), UP, 24, 12, 17, 12, W.BLUE); w.part = "piece of a jigsaw"; c = np.array([-470.0, -630.0, 690.0]); w.plate(c, UP, X, (62, 16, 62), JADE)
    for q, d in enumerate((X, Z, -X)):
        w.plate(c + d * 42, UP, d, (24, 16, 20), JADE); w.plate(c + d * 58, UP, np.cross(UP, d), (15, 16, 30), JADE)
    w.part = "coin"
    for q in range(6):
        p = np.array([560.0 + 40 * math.cos(2.4 * q), -650.0 + 13 * (q % 3), 690.0 + 44 * math.sin(2.4 * q)]); 
        if np.linalg.norm(p) < 1130:
            w.ring(p, UP, 15, 11, 15, 10, GOLD)
    w.part = "biscuit with a bite out"; c = np.array([-160.0, -630.0, 560.0])
    for q in range(12):
        b = math.tau * q / 16 + 0.5
        for m in range(3):
            w.plate(c + np.array([math.cos(b), 0, math.sin(b)]) * (16 + 21 * m), UP, np.array([-math.sin(b), 0, math.cos(b)]), (19, 20, (16 + 21 * m) * 0.36), GOLD if (q + m) % 5 else RUBY)
    w.part = "toy car"; c = np.array([-690.0, -600.0, 360.0]); g = W.unit(np.array([0.6, 0, 0.8])); s = np.cross(UP, g); w.plate(c, UP, g, (70, 34, 146), RUBY); w.plate(c + UP * 34 - g * 10, UP, g, (58, 32, 74), JADE)
    for e in (-1, 1):
        for m in (-1, 1):
            w.ring(c + s * 42 * e + g * 46 * m - UP * 18, s, 17, 14, 13, 10, GOLD)
    w.part = "remote control"; c = np.array([560.0, -640.0, 350.0]); g = W.unit(np.array([1.0, 0, 0.5])); s = np.cross(UP, g); w.plate(c, UP, g, (58, 24, 178), JADE)
    for q in range(12):
        w.plate(c + UP * 17 + g * (26 * (q // 2) - 65) + s * (13 if q % 2 else -13), UP, g, (13, 8, 13), RUBY if q == 11 else W.BLUE)
    w.part = "playing card"; c = np.array([-250.0, -648.0, 400.0]); w.plate(c, W.unit(UP + X * 0.1), W.unit(Z + X * 0.4), (72, 7, 104), W.BLUE); w.plate(c + UP * 9, UP, W.unit(X + Z), (26, 7, 26), RUBY); w.part = "surprised spider"; c = np.array([330.0, -565.0, 690.0]); orb(w, c, 32, 18, JADE, 10); orb(w, c + np.array([-8.0, 26, 26]), 22, 12, JADE, 9)
    for e in (-1, 1):
        w.plate(c + np.array([-8.0 + 10 * e, 34, 48]), Z, UP, (13, 8, 15), W.BLUE)
        for q in range(4):
            w.rod([c + X * 26 * e, c + np.array([(62.0 + 6 * q) * e, 46 - 34 * q + 30, 10 * q - 14]), c + np.array([(92.0 + 4 * q) * e, 96 - 62 * q, 14 * q - 20])], 8, 8, 34, JADE, normal=Z)
    w.part = "slipper beyond"; c = np.array([700.0, -610.0, -330.0])
    for q in range(7):
        w.ring(c + Z * 34 * (q - 3), Z, 56 - 5 * abs(q - 4), 31, 18, 12, RUBY if q != 0 else W.BLUE)


def build(w):
    cat(w)
    arm(w)
    lost(w)
    under(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cat", "eye of the cat", "ear of the cat", "whisker", "cheek of the cat", "nose of the cat", "mouth of the cat", "arm of the cat", "paw of the cat", "claw of the cat", "floor board", "sacking", "spring", "frill of the sofa", "tassel", "foot of the sofa", "sock", "ball of dust", "dust ball with ears", "marble", "small ball with a bell", "spoon", "piece of a jigsaw", "coin", "biscuit with a bite out", "toy car", "remote control", "playing card", "surprised spider", "slipper beyond")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Cheeseboard", "membrane": "Talltale", "cytoplasm": ("Sock", "clumps"), "sky": "Itwasthisbig"}
FLORA = [
    {"species": "CottonGrass", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.65},
    {"species": "PowderPuff", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "StarMoss", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
