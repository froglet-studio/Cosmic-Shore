"""The inside of a machine that tells your weight, on platform four, at the seaside."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, picture, seen, line

KEY = "oneatatimeplease"
SEED = 5493
NAME = "One at a Time, Please"
DESCRIPTION = "You put in a penny, and it tells you what you weigh, and it gives you a card with your fortune on. The core is the dial. It has been round once and it is going round again. There were eleven children and a dog, and they had one penny, and they all got on. They are holding hands so that nobody falls off. It has never had a number like that. The weights have gone up as far as they will go. The spring is making a noise. All the little wheels are asking each other what to do, and the cards have started to come out by themselves. It has to say something. It has thought about it, and it has given them the card that it keeps for best. You will be very happy, it says, and you will never be alone. The woodlouse in the works has been in there for forty years. She has never seen it cry before."
ORIGIN = {
    "maker": "the woodlouse",
    "today": "who has never seen it cry",
    "needs": "a very big round dial with marks and numbers and a long pointer that has gone round, a case of iron with its back and sides going away from you with a pattern of swags, toothed wheels in a train on both sides, a big spring in coils, brass weights in a row on a bar, a stack of cards with fortunes coming out, a penny falling, levers and rods, a plate at the top with the soles of eleven pairs of shoes and four paws on it, oil drops, an oil can, a crescent moon and a hand on a card, and a woodlouse",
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
def dial(w):
    R = 470.0; at_ = lambda a, r, z: np.array([-math.sin(a) * r, math.cos(a) * r, z]); w.part = "pointer that has gone round"; a = 2.35; d = at_(a, 1.0, 0.0); t = np.cross(Z, d)
    for m in range(8):
        w.plate(d * (46 * m + 24) + Z * 566, Z, d, (54 - 5 * m, 19, 43), RUBY)
    for e in (-1, 1):
        w.plate(d * 385 + t * 17 * e + Z * 566, Z, W.unit(d - t * 0.45 * e), (25, 19, 72), RUBY)
    w.plate(-d * 70 + Z * 566, Z, d, (70, 19, 88), RUBY); w.ring(Z * 584, Z, 24, 26, 46, 10, GOLD); w.part = "number on the dial"
    for q, T_ in enumerate(("0", "2", "4", "6", "8", "10", "12", "14")):
        b = 2 * math.pi * q / 8; write_(w, T_, at_(b, 300.0, 530.0) + UP * 36, Z, UP, 9.6, 14, JADE)
    w.part = "mark on the dial"
    for q in range(48):
        b = 2 * math.pi * q / 48; L = 56 if q % 6 == 0 else 28; w.plate(at_(b, 424 - L / 2, 520), Z, at_(b, 1.0, 0.0), (17 if q % 6 == 0 else 9, 13, L), RUBY if q % 6 == 0 else JADE)
    w.part = "rim of the dial"; w.ring(Z * 500, Z, 474, 64, 52, 40, GOLD); w.ring(Z * 440, Z, 520, 58, 40, 44, RUBY); w.part = "bead of the rim"
    for q in range(28):
        b = 2 * math.pi * (q + 0.5) / 28; w.plate(at_(b, 478, 540), Z, at_(b, 1.0, 0.0), (28, 20, 28), W.BLUE)
    w.part = "face of the dial"
    for m in range(5):
        w.ring(Z * 498, Z, 408.0 - 84 * m, 15, 80, 32 - 6 * m, W.BLUE)
    w.part = "drum behind the dial"
    for m in range(8):
        b = -1.25 + 0.27 * m; w.ring(Z * (math.sin(b) * 486), Z, math.cos(b) * 490, 128, 18, max(8, int(34 * math.cos(b))), GOLD if m % 2 else JADE)


def cog(w, c, g, R, n, T, T2):
    x = W.unit(np.cross(UP, g)) if abs(g[1]) < 0.9 else X; y = np.cross(g, x); w.ring(c, g, R - 13, 26, 27, max(10, int(R / 5.5)), T); w.ring(c, g, 22, 34, 16, 8, T2)
    for q in range(n):
        a = 2 * math.pi * q / n; o = x * math.cos(a) + y * math.sin(a); w.plate(c + o * (R + 14), g, o, (2 * math.pi * R / n * 0.46, 22, 25), T)
    for q in range(5):
        a = 2 * math.pi * q / 5; o = x * math.cos(a) + y * math.sin(a); w.plate(c + o * (R * 0.5 + 2), g, o, (17, 15, max(12, R - 60)), T2)


def works(w):
    w.part = "toothed wheel"
    for e in (-1, 1):
        g = W.unit(np.array([-0.45 * e, 0, 1.0]))
        for x, y, z, R, n, T, T2 in ((690.0, 130.0, 540.0, 118, 20, GOLD, RUBY), (800.0, -120.0, 430.0, 96, 16, JADE, W.BLUE), (640.0, 370.0, 470.0, 86, 14, RUBY, GOLD), (820.0, 330.0, 250.0, 104, 18, JADE, RUBY), (840.0, 60.0, 80.0, 118, 20, GOLD, W.BLUE), (840.0, -230.0, -60.0, 104, 18, RUBY, GOLD), (820.0, 220.0, -260.0, 96, 16, JADE, W.BLUE)):
            cog(w, np.array([x * e, y, z]), g if z > 200 else W.unit(np.array([-e, 0, 0.5])), R, n, T, T2)
    w.part = "spring in coils"; w.rod([np.array([-470.0 + 78 * math.cos(a), -700 + 34 * a, 560 + 78 * math.sin(a)]) for a in np.linspace(0, 5 * 2 * math.pi * 0.5, 44)], 23, 23, 52, W.BLUE, normal=UP); w.part = "brass weight"
    for q in range(6):
        c = np.array([-160.0 + 104 * q, -560.0, 720.0 - 14 * abs(q - 2.5)]); k = 0.62 + 0.10 * q
        for m in range(3):
            w.ring(c + UP * (30 * k * m), UP, (44, 42, 24)[m] * k, 28 * k, 15, (12, 12, 8)[m], GOLD if q % 2 else JADE)
        orb(w, c + UP * 84 * k, 17 * k, 7, RUBY, 8)
    w.part = "bar for the weights"
    for q in range(8):
        w.plate(np.array([-260.0 + 104 * q, -596.0, 712.0]), UP, X, (76, 17, 100), RUBY if q % 2 else W.BLUE)
    w.part = "lever"
    for e in (-1, 1):
        w.rod([np.array([470.0 * e, 640.0, 380.0]), np.array([560.0 * e, 480.0, 420.0]), np.array([520.0 * e, 250.0, 440.0])], 24, 19, 62, W.BLUE, normal=Z)


def shoes(w):
    w.part = "plate at the top"
    for q in range(8):
        for m in range(3):
            p = np.array([-665.0 + 190 * q, 830.0, 420.0 - 200 * m])
            if 650 < np.linalg.norm(p) < 1092:
                w.plate(p, UP, X, (194, 14, 184), JADE if (q + m) % 2 else W.BLUE)
    w.part = "sole of a shoe"
    for q in range(11):
        for e in (-1, 1):
            x = -640.0 + 128 * q + 26 * e; z = 470.0 - 150 * (q % 2); c = np.array([x, 794.0, z]); T = (RUBY, GOLD, RUBY)[q % 3]
            if np.linalg.norm(c) < 1070:
                w.plate(c + Z * 26, -UP, Z, (38, 17, 54), T); w.plate(c - Z * 26, -UP, Z, (28, 15, 38), T); w.plate(c - Z * 58, -UP, Z, (31, 26, 25), W.BLUE)
    w.part = "paw of the dog"
    for q in range(4):
        c = np.array([-160.0 + 110 * q, 780.0, 610.0 - 40 * (q % 2)]); w.ring(c, -UP, 13, 12, 22, 8, GOLD)
        for m in range(4):
            a = 0.4 + 0.75 * m; w.plate(c + np.array([math.cos(a) * 35, 0, math.sin(a) * 35]), -UP, X, (16, 13, 17), GOLD)


def cards(w):
    r = np.random.default_rng(4); w.part = "card with a fortune on it"
    P = [np.array([560.0, 560.0, 560.0]), np.array([640.0, -330.0, 640.0]), np.array([560.0, -440.0, 690.0]), np.array([720.0, -470.0, 600.0]), np.array([-640.0, 560.0, 560.0]), np.array([-640.0, -260.0, 640.0]), np.array([430.0, 640.0, 600.0]), np.array([-760.0, -420.0, 480.0])]
    for q, c in enumerate(P):
        g = W.unit(np.array([-0.4 * np.sign(c[0]) + r.uniform(-0.2, 0.2), r.uniform(-0.3, 0.3), 1.0])); b = r.uniform(-0.6, 0.6); u = W.unit(np.array([math.sin(b), math.cos(b), 0])); u = W.unit(u - g * np.dot(u, g)); s = np.cross(u, g); w.part = "picture on a card"
        if q % 2:
            for m in range(7):
                a = 0.9 + 0.75 * m; w.plate(c + g * 12 + u * 24 + (s * math.cos(a) + u * math.sin(a)) * 28, g, -s * math.sin(a) + u * math.cos(a), (17 - 2 * abs(m - 3), 8, 21), RUBY)
        else:
            w.plate(c + g * 12 + u * 14, g, u, (34, 8, 34), RUBY)
            for m in range(4):
                w.plate(c + g * 12 + s * (12 * m - 18) + u * 52, g, u, (9, 8, 34), RUBY)
        for m in range(3):
            w.plate(c + g * 12 - u * (26 + 16 * m), g, s, (6, 7, 76 - 16 * m), JADE)
        w.part = "card with a fortune on it"; w.plate(c, g, u, (112, 9, 166), W.BLUE)
    w.part = "penny falling"; w.ring(np.array([-330.0, 640.0, 610.0]), W.unit(np.array([0.5, 0.2, 1.0])), 30, 13, 26, 11, GOLD); w.ring(np.array([-330.0, 640.0, 610.0]), W.unit(np.array([0.5, 0.2, 1.0])), 9, 13, 14, 6, GOLD); w.part = "line of the fall"
    for m in range(3):
        w.plate(np.array([-352.0 + 22 * m, 720.0, 600.0]), Z, UP, (6, 6, 60), W.BLUE)
    w.part = "tear of oil"
    for m, (x, y) in enumerate(((-120.0, -470.0), (-150.0, -540.0), (120.0, -480.0))):
        c = np.array([x, y, 560.0 + 40 * m]); orb(w, c, 21, 9, W.BLUE, 9); w.plate(c + UP * 28, Z, UP, (13, 12, 24), W.BLUE)
    w.part = "oil can"; c = np.array([-700.0, 330.0, 620.0]); c = c * 0.98
    for m in range(4):
        w.ring(c + UP * (24 * m - 40), UP, (58, 52, 38, 18)[m], 22, 13, (14, 13, 10, 7)[m], RUBY)
    w.rod([c + UP * 50, c + np.array([40.0, 130, 0]), c + np.array([110.0, 160, 0])], 13, 13, 34, RUBY, normal=Z); w.part = "woodlouse"; c = np.array([330.0, -420.0, 780.0]); s = W.unit(np.array([-1.0, 0.1, 0.2]))
    for m in range(8):
        t = m / 7; w.plate(c + s * (22 * m - 77) + UP * 13 * math.sin(math.pi * t), W.unit(Z + UP * 0.5), s, (34 + 44 * math.sin(math.pi * (0.15 + 0.7 * t)), 22, 20), JADE if m % 2 else GOLD)
    for e in (-1, 1):
        w.rod([c + s * 92 + UP * 6 * e, c + s * 130 + UP * (30 * e + 14)], 7, 7, 24, RUBY, normal=Z); w.ring(c + s * 88 + UP * 13 * e + Z * 18, Z, 5, 7, 8, 6, W.BLUE)
    for q in range(6):
        w.rod([c + s * (24 * q - 60) - UP * 26, c + s * (24 * q - 66) - UP * 58], 7, 7, 30, RUBY, normal=Z)


def case(w):
    for k in range(8):
        z = 520.0 - 150 * k
        for e in (-1, 1):
            for q in range(5):
                p = np.array([970.0 * e, -480.0 + 240 * q, z])
                if 650 < np.linalg.norm(p) < 1094:
                    w.part = "iron case"; w.plate(p, X, UP, (142, 13, 232), RUBY if (q + k) % 2 else JADE)
        for q in range(5):
            p = np.array([-480.0 + 240 * q, -800.0, z])
            if 650 < np.linalg.norm(p) < 1090:
                w.part = "iron case"; w.plate(p, UP, X, (142, 13, 232), RUBY if (q + k) % 2 else JADE)


def build(w):
    dial(w)
    cards(w)
    shoes(w)
    works(w)
    case(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "pointer that has gone round", "number on the dial", "mark on the dial", "rim of the dial", "bead of the rim", "face of the dial", "drum behind the dial", "toothed wheel", "spring in coils", "brass weight", "bar for the weights", "lever", "plate at the top", "sole of a shoe", "paw of the dog", "card with a fortune on it", "picture on a card", "penny falling", "line of the fall", "tear of oil", "oil can", "woodlouse", "iron case")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Seesaw", "membrane": "Robot", "cytoplasm": ("Assemblyline", "streams"), "sky": "Beacon"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Cicada", "element": "Space", "count": 4},
]
HIVES = []
