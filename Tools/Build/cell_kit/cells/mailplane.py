"""The back of a small aeroplane, with a lot of parcels in it, over the sea, in some weather."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "mailplane"
SEED = 5409
NAME = "He Is Down in the Book as One Handbag"
DESCRIPTION = "It said on the form, live or not live, and the man at Port Moresby had put a line through it. So he is in a crate with a handle on, between the chickens and a grand father clock, and he has been very good. It was the bump over the reef that did it. The lid has come up, and he has put his nose out, and he has got a label on it. The core is him. He has a smile, but he was born with that. The pilot has looked back through the little door. He is thinking about it. There is a parachute. There is one. The chickens have stopped talking. A nun has moved her bag a small way along with her foot, and she has offered him a peppermint. He has taken it very gently. He is going to a zoo in Cairns where there is a pond, and a lady called Edna, and he would like somebody to tell him if it is far."
ORIGIN = {
    "maker": "a man with a pencil",
    "today": "bumpy",
    "needs": "a crocodile with his nose out of a crate, his teeth outside his mouth, his eyes on top, a label tied on him, planks and corners and an arrow for this way up, the ribs of an aeroplane going away, round windows with rain on them, nets, parcels with string, a crate of chickens with their eyes wide open, a tall clock, a bicycle, a parachute on a hook, a pilot looking back through a small door, a nun with a bag and a peppermint, a bag of post with letters coming out, a pine apple, a lamp that swings, a fire bucket, a parrot who is not paying, and the lightning outside",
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
def crocodile(w):
    """The head is the ball; the long jaws come out of it towards you and a little down."""
    N = 560
    for i in range(N):
        v = 1 - 2 * (i + 0.5) / N; q = math.sqrt(1 - v * v); a = 2.399963 * i; d = np.array([q * math.cos(a), v, q * math.sin(a)]); w.part = "crocodile"; g = W.unit(Z - d * d[2]) if abs(d[2]) < 0.97 else UP; w.plate(d * 492, W.unit(d + g * 0.2), g, (48, 15, 52), W.BLUE if v < -0.35 else JADE)
        if v > 0.25 and i % 5 == 0 and d[2] < 0.6:
            w.part = "scute"; w.plate(d * 516, d, g, (26, 24, 34), GOLD)
    for k in range(9):
        t = k / 8; z = 440.0 + 330 * t; y = -120.0 - 70 * t; half = 235 - 95 * t + 34 * max(0, t - 0.72) / 0.28; w.part = "jaw of the crocodile"
        for q in range(-3, 4):
            x = half * q / 3.5; w.plate(np.array([x, y + 62 - 0.0009 * x * x + 8 * (q % 2), z]), W.unit(UP + X * 0.0035 * x), Z, (half * 2 / 7 - 3, 24, 38), GOLD if (k + q) % 4 == 0 and abs(q) < 3 else JADE)
        for e in (-1, 1):
            w.plate(np.array([(half + 8) * e, y + 22, z]), W.unit(X * e + UP * 0.2), Z, (52, 22, 38), JADE); w.part = "tooth of the crocodile"; L = 58 + 22 * (k % 3 == 1); w.plate(np.array([(half + 18) * e, y - 12 - L * 0.25, z]), X * e, UP, (18, 17, L * 0.55), W.BLUE); w.plate(np.array([(half + 18) * e, y - 12 - L * 0.72, z]), X * e, UP, (14, 12, L * 0.36), W.BLUE); w.part = "jaw of the crocodile"; w.plate(np.array([(half - 6) * e, y - 96, z - 10]), W.unit(X * e - UP * 0.4), Z, (52, 22, 38), JADE); w.part = "tooth of the crocodile"
            if k % 2:
                w.plate(np.array([(half - 2) * e, y - 50, z - 8]), X * e, UP, (17, 13, 36), W.BLUE)
            w.part = "jaw of the crocodile"
    w.part = "nose of the crocodile"
    for e in (-1, 1):
        w.ring(np.array([54.0 * e, -92.0, 772.0]), W.unit(Z + UP * 0.9), 30, 18, 22, 12, JADE); w.plate(np.array([54.0 * e, -96.0, 772.0]), W.unit(Z + UP * 0.9), X, (24, 11, 24), RUBY)
    for e in (-1, 1):
        c = np.array([215.0 * e, 425.0, 330.0]); f = W.unit(np.array([0.25 * e, -0.10, 1.0])); w.part = "bump of the eye"; orb(w, c, np.array([112, 106, 104]), 60, JADE, 15); w.part = "eye of the crocodile"; k = c + f * 104; w.ring(k, f, 60, 22, 20, 18, RUBY); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
        for x in (-1, 1):
            for y in (-1, 0, 1):
                w.plate(k + f * 8 + s * 28 * x + u * 28 * y, f, u, (25, 14, 25), GOLD)
        for y in range(-1, 2):
            w.plate(k + f * 16 + u * 30 * y, f, u, (18 - 5 * abs(y), 13, 29), RUBY)
        w.plate(k + f * 26 + s * 14 + u * 28, f, u, (13, 7, 13), W.BLUE)
    w.part = "label on him"; w.rod([np.array([150.0, -70.0, 640.0]), np.array([240.0, -180.0, 670.0]), np.array([300.0, -230.0, 680.0])], 7, 7, 36, GOLD, normal=Z); c = np.array([350.0, -290.0, 690.0]); w.plate(c, W.unit(Z - X * 0.2), W.unit(X - UP * 0.5), (72, 10, 124), W.BLUE)
    for q in range(3):
        w.plate(c + Z * 10 + UP * (22 - 20 * q) + X * 6, W.unit(Z - X * 0.2), W.unit(X - UP * 0.5), (7, 7, 78 - 18 * q), RUBY)


def crate(w):
    w.part = "crate"
    for e in (-1, 1):
        for y in range(3):
            for z in range(7):
                p = np.array([585.0 * e, -640.0 + 112 * y, -330.0 + 110 * z])
                if np.linalg.norm(p) < 1100:
                    w.plate(p, X, Z, (98, 26, 106), GOLD if (y + z) % 5 else RUBY)
        w.part = "corner of the crate"; w.plate(np.array([600.0 * e, -520.0, 420.0]), Z, UP, (72, 30, 350), RUBY); w.part = "crate"
    for x in range(-4, 5):
        for y in range(2):
            p = np.array([122.0 * x, -650.0 + 104 * y, 445.0])
            if y == 0 or abs(x) > 2:
                w.plate(p, Z, X, (96, 26, 117), GOLD if (x + y) % 5 else RUBY)
    w.part = "lid that has come up"
    for q in range(8):
        for m in range(3):
            p = np.array([-430.0 + 123 * q, 560.0 + 86 * m, -230.0 - 70 * m]); w.plate(p, W.unit(Z + UP * 0.8), X, (100, 24, 118), GOLD if (q + m) % 5 else RUBY)
    w.part = "arrow for this way up"
    for e in (-1, 1):
        c = np.array([330.0 * e, -640.0, 468.0]); w.plate(c - UP * 14, Z, UP, (16, 10, 62), RUBY)
        for m in (-1, 1):
            w.plate(c + np.array([15.0 * m, 24, 0]), Z, W.unit(UP - X * 0.9 * m), (13, 10, 44), RUBY)


def plane(w):
    """Ribs and skin, a floor, and the weather through the round windows."""
    w.part = "rib of the aeroplane"; r = np.random.default_rng(18)
    for k in range(6):
        z = 590.0 - 215 * k
        for q in range(27):
            b = -0.72 + (math.pi + 1.44) * q / 26; o = np.array([math.cos(b), math.sin(b), 0]); p = o * 880 + Z * z
            if np.linalg.norm(p) < 1115:
                w.plate(p, o, np.cross(Z, o), (52, 40, 142), RUBY if k % 2 else GOLD)
    w.part = "skin of the aeroplane"
    for k in range(5):
        for m in range(2):
            z = 590.0 - 215 * k - 72 - 72 * m
            for q in range(27):
                b = -0.72 + (math.pi + 1.44) * q / 26; o = np.array([math.cos(b), math.sin(b), 0]); p = o * 915 + Z * z
                if np.linalg.norm(p) > 1118 or q in (7, 19):
                    continue
                w.plate(p, o, np.cross(Z, o), (68, 14, 142), W.BLUE if (q + k) % 6 else JADE)
        for q in (7, 19):
            b = -0.72 + (math.pi + 1.44) * q / 26; o = np.array([math.cos(b), math.sin(b), 0]); p = o * 905 + Z * (590.0 - 215 * k - 108)
            if np.linalg.norm(p) < 1105:
                w.part = "round window"; w.ring(p, o, 56, 24, 20, 16, JADE)
                for m in range(4):
                    w.plate(p + o * 20 + Z * (22 * m - 33) + UP * 12 * (-1) ** m, o, W.unit(UP + Z * 0.5), (6, 6, 42), W.BLUE)
                w.part = "skin of the aeroplane"
    w.part = "floor of the aeroplane"
    for x in range(-8, 9):
        for z in range(-8, 7):
            p = np.array([96.0 * x, -745.0, 96.0 * z])
            if np.linalg.norm(p) < 1112:
                w.plate(p, UP, Z, (90, 18, 90), JADE if x in (-6, 6) else W.BLUE)
    w.part = "lamp that swings"; w.rod([np.array([300.0, 830.0, 420.0]), np.array([240.0, 680.0, 470.0])], 8, 8, 44, W.BLUE, normal=Z); c = np.array([232.0, 640.0, 474.0]); w.ring(c + UP * 16, UP, 54, 34, 12, 14, RUBY); orb(w, c - UP * 14, 30, 16, GOLD, 9)


def cargo(w):
    w.part = "crate of chickens"; c = np.array([720.0, -560.0, 330.0])
    for y in range(4):
        w.plate(c + np.array([0, -78.0 + 62 * y, 96]), Z, X, (18, 14, 250), GOLD)
    for x in range(-3, 4):
        w.plate(c + np.array([40.0 * x, 14, 110]), Z, UP, (12, 12, 206), GOLD)
    w.part = "chicken"
    for x, y in ((-70.0, -40.0), (66.0, -34.0), (-6.0, 50.0)):
        h = c + np.array([x, y, 34.0]); orb(w, h, 44, 24, W.BLUE, 11); w.plate(h + np.array([0, 48.0, 4]), X, Z, (30, 11, 44), RUBY); w.plate(h + np.array([0, -6.0, 48]), UP, Z, (14, 13, 24), GOLD)
        for e in (-1, 1):
            w.ring(h + np.array([19.0 * e, 12, 42]), Z, 12, 9, 9, 9, GOLD); w.plate(h + np.array([19.0 * e, 12, 47]), Z, UP, (9, 8, 9), RUBY)
    w.part = "tall clock"; c = np.array([-740.0, -330.0, 330.0]); f = W.unit(np.array([0.35, 0, 1.0])); s = W.unit(np.cross(UP, f)); w.plate(c, f, UP, (120, 76, 330), RUBY); w.plate(c + UP * 226, f, UP, (164, 92, 124), RUBY); w.ring(c + UP * 226 + f * 54, f, 50, 16, 15, 16, W.BLUE); w.plate(c + UP * 238 + f * 58, f, UP, (9, 9, 46), GOLD); w.plate(c + UP * 226 + f * 58 + s * 14, f, s, (9, 9, 34), GOLD); w.plate(c + f * 44 - UP * 10, f, UP, (15, 11, 180), GOLD); w.ring(c + f * 46 - UP * 118, f, 24, 22, 13, 12, GOLD); w.part = "parcel"
    for i, (x, y, z, a, b, h, T) in enumerate(((560.0, -640.0, 640.0, 150, 110, 120, JADE), (-520.0, -660.0, 660.0, 170, 120, 96, JADE), (-560.0, -556.0, 650.0, 120, 90, 86, W.BLUE), (860.0, -330.0, 260.0, 150, 120, 110, JADE), (-330.0, -690.0, 760.0, 110, 90, 70, RUBY))):
        p = np.array([x, y, z]); g = W.unit(X + Z * 0.3 * (-1) ** i); w.plate(p, UP, g, (b, h, a), T); n = np.cross(g, UP); n = n if n[2] > 0 else -n; w.plate(p + n * (b / 2 + 7), n, UP, (9, 8, h), GOLD); w.plate(p + n * (b / 2 + 7) + g * 0 + UP * 6, n, g, (9, 7, a * 0.42), GOLD); w.plate(p + UP * (h / 2 + 7), UP, g, (9, 7, a), GOLD)
    w.part = "parachute on a hook"; c = np.array([-640.0, 330.0, 480.0]); f = W.unit(np.array([0.4, -0.2, 1.0])); s = W.unit(np.cross(UP, f)); w.plate(c, f, UP, (120, 66, 160), JADE)
    for e in (-1, 1):
        w.rod([c + UP * 80 + s * 34 * e, c + UP * 140 + s * 24 * e, c + UP * 180], 15, 11, 38, RUBY, normal=f); w.plate(c + s * 32 * e + f * 38, f, UP, (15, 8, 160), RUBY)
    w.ring(c + f * 44 + s * 0 - UP * 20, f, 15, 8, 9, 9, GOLD); w.part = "one bicycle"; c = np.array([700.0, 190.0, 420.0]); f = W.unit(np.array([-0.5, 0, 1.0])); s = W.unit(np.cross(UP, f))
    for e in (-1, 1):
        k = c + s * 118 * e - UP * 30; w.ring(k, f, 84, 13, 13, 22, W.BLUE)
        for q in range(6):
            b = math.pi * q / 3; w.plate(k + (s * math.cos(b) + UP * math.sin(b)) * 44, f, s * math.cos(b) + UP * math.sin(b), (4, 4, 66), GOLD)
    for a, b in (((-118, -30), (-60, 70)), ((-60, 70), (78, 74)), ((78, 74), (118, -30)), ((-60, 70), (6, -40)), ((6, -40), (78, 74)), ((6, -40), (-118, -30)), ((78, 74), (72, 118))):
        w.rod([c + s * a[0] + UP * a[1] + f * 12, c + s * b[0] + UP * b[1] + f * 12], 14, 14, 50, RUBY, normal=f)


def persons(w):
    w.part = "pilot looking back"; c = np.array([-560.0, 560.0, -60.0]); f = W.unit(np.array([0.4, -0.4, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for q in range(4):
        n = (s, u, -s, -u)[q]; a = np.cross(f, n)
        for m in (-1, 1):
            w.plate(c + n * 150 + a * 76 * m, f, a, (32, 26, 146), GOLD)
    orb(w, c, 92, 60, W.BLUE, 13); w.part = "cap of the pilot"
    for m in range(3):
        w.ring(c + u * (52 + 30 * m), u, 98 - 6 * m, 29, 17, 17, RUBY)
    w.plate(c + u * 48 + f * 112, W.unit(u + f * 0.3), s, (46, 12, 130), RUBY)
    for e in (-1, 1):
        w.ring(c + s * 36 * e + u * 6 + f * 88, f, 20, 12, 13, 11, W.BLUE); w.plate(c + s * 36 * e + u * 6 + f * 96, f, u, (15, 11, 18), RUBY)
    w.ring(c - u * 44 + f * 86, f, 14, 10, 12, 9, RUBY); w.part = "nun with a peppermint"; k = np.array([410.0, -480.0, 640.0]); k = np.array([-330.0, -560.0, 600.0])
    for m in range(5):
        w.ring(k + UP * (44 * m - 80), UP, 78 - 9 * m, 42, 17, 13, RUBY)
    h = k + UP * 178; orb(w, h, 46, 28, W.BLUE, 11)
    for q in range(11):
        b = math.pi * (-0.15 + 1.3 * q / 10); w.plate(h + np.array([math.cos(b) * 62, math.sin(b) * 62, -4]), W.unit(np.array([math.cos(b), math.sin(b), 0.3])), np.array([-math.sin(b), math.cos(b), 0]), (58, 13, 26), RUBY if q % 10 else W.BLUE)
    for e in (-1, 1):
        w.plate(h + np.array([16.0 * e, 4, 46]), Z, UP, (9, 8, 12), RUBY)
    w.rod([k + np.array([60.0, 70, 30]), k + np.array([130.0, 110, 70]), k + np.array([190.0, 180, 90])], 24, 24, 38, RUBY, normal=Z); w.ring(k + np.array([206.0, 208, 94]), Z, 13, 15, 11, 10, W.BLUE); w.part = "parrot"; c = np.array([560.0, 480.0, 420.0]); w.plate(c, Z, UP, (50, 44, 100), JADE); orb(w, c + UP * 72, 32, 18, RUBY, 10); w.plate(c + np.array([-14.0, 62, 34]), Z, UP, (17, 20, 30), GOLD); w.plate(c + np.array([12.0, 82, 30]), Z, UP, (10, 8, 10), W.BLUE); w.plate(c - UP * 92, Z, UP, (28, 14, 96), GOLD); w.plate(c + np.array([30.0, -6, 6]), X, UP, (40, 12, 90), GOLD); w.part = "pine apple"; c = np.array([660.0, -480.0, 650.0]); orb(w, c, np.array([40, 54, 40]), 34, GOLD, 13)
    for q in range(8):
        o = W.unit(np.array([math.cos(2.4 * q), 1.5, math.sin(2.4 * q)])); w.plate(c + UP * 62 + o * 34, W.unit(np.cross(o, X) + 0.01 * Z), o, (14, 7, 62), JADE)
    w.part = "bag of post"; c = np.array([180.0, -690.0, 640.0]); orb(w, c, np.array([88, 60, 66]), 44, W.BLUE, 13)
    for q in range(5):
        w.plate(c + np.array([44.0 * (q - 2), 70 + 14 * (q % 2), 20]), W.unit(Z + X * 0.3 * (q - 2)), W.unit(X + UP * 0.4 * (q % 2)), (38, 5, 58), W.BLUE if q % 2 else GOLD)


def build(w):
    crocodile(w)
    crate(w)
    persons(w)
    cargo(w)
    plane(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "crocodile", "scute", "jaw of the crocodile", "tooth of the crocodile", "nose of the crocodile", "bump of the eye", "eye of the crocodile", "label on him", "crate", "corner of the crate", "lid that has come up", "arrow for this way up", "rib of the aeroplane", "skin of the aeroplane", "round window", "floor of the aeroplane", "lamp that swings", "crate of chickens", "chicken", "tall clock", "parcel", "parachute on a hook", "one bicycle", "pilot looking back", "cap of the pilot", "nun with a peppermint", "parrot", "pine apple", "bag of post")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Biplanes", "membrane": "Signforhim", "cytoplasm": ("Envelope", "streams"), "sky": "Knewhewouldcome"}
FLORA = [
    {"species": "Pineapple", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Banana", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Pitaya", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Swallow", "element": "Mass", "count": 4},
    {"species": "Colinus", "element": "Time", "count": 2},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Earwig", "element": "Space", "count": 4},
]
HIVES = []
