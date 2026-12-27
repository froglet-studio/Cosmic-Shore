"""The brass pipes in the walls of a department store, at five to six on Christmas Eve."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, seen, turned, line

KEY = "foraccounts"
SEED = 5457
NAME = "This Was for Accounts"
DESCRIPTION = "You put the money in a tin, and you put the tin in the pipe, and it goes. There are nine miles of pipe in Dobson's. The core is a tin. It has got a felt ring at each end and a little window, so that you can see the money, and it is not money. It is a mouse. She got in at Gloves, because of the sandwich. She has been to Hats, and Carpets, and twice to Accounts, and Accounts screamed. Nobody has taken her out. They look in at the window, and they shut the lid, and they send her to somebody that they do not like. She has seen all of it now. She likes Toys the best. She has got the sandwich still, and a five pound note on her for a blanket, and she has started to wave."
ORIGIN = {
    "maker": "Accounts",
    "today": "who screamed",
    "needs": "a brass tin end on with a felt ring round it, a round window in it with a mouse's face, ears, whiskers and one paw up, a pipe of brass hoops with glass between that bends and goes away, four more pipes that cross it and come in at the sides, collars with bolts, other tins on their way, a bell, a flap with a handle, a basket under it with papers, a dial with the names of the floors, a sandwich, a bank note, a glove, a hat, paper stars, a sprig of holly, a lost receipt on a spike, and little lines of wind",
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
def tin(w):
    """End on, a little turned, so that you see how long it is."""
    f = W.unit(np.array([0.16, 0.12, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); O = f * 520
    w.part = "eye of the mouse"
    for e in (-1, 1):
        w.ring(O + s * 62 * e + u * 34 + f * 66, f, 15, 16, 28, 9, RUBY); w.ring(O + s * 62 * e + u * 34 + f * 54, f, 36, 16, 14, 14, W.BLUE)
    w.part = "nose of the mouse"; orb(w, O + f * 104 - u * 34, np.array([28, 21, 22]), 14, RUBY, 10); w.part = "whisker"
    for e in (-1, 1):
        for q in range(3):
            w.plate(O + f * 92 - u * (40 + 12 * q) + s * 74 * e, f, W.unit(s * e + u * (0.25 - 0.28 * q)), (6, 6, 84), W.BLUE)
    w.part = "ear of the mouse"
    for e in (-1, 1):
        c = O + s * 118 * e + u * 122 + f * 24; w.ring(c, f, 58, 15, 18, 16, W.BLUE); w.ring(c, f, 28, 10, 34, 10, RUBY)
    w.part = "paw that waves"; c = O - s * 170 - u * 62 + f * 40; w.rod([c - u * 74 + s * 50, c], 27, 27, 30, W.BLUE, normal=f)
    for q in range(4):
        g = W.unit(u + s * (0.5 * q - 0.75)); w.plate(c + g * 34, f, g, (13, 15, 34), RUBY)
    w.part = "face of the mouse"
    for i in range(130):
        v = 1 - 2 * (i + 0.5) / 130; q = math.sqrt(1 - v * v); a = 2.399963 * i; h = np.array([q * math.cos(a), q * math.sin(a), v]); w.plate(O + s * h[0] * 118 + u * h[1] * 108 + f * (h[2] * 62 - 14), W.unit(s * h[0] / 118 + u * h[1] / 108 + f * h[2] / 62), W.unit(np.cross(h, UP) + 0.01 * X)[0] * s + W.unit(np.cross(h, UP) + 0.01 * X)[1] * u + W.unit(np.cross(h, UP) + 0.01 * X)[2] * f, (28, 14, 30), W.BLUE)
    w.part = "bank note for a blanket"
    for q in range(5):
        w.plate(O - u * (128 + 4 * (q % 2)) + s * (56 * q - 112) + f * (40 - 5 * abs(q - 2)), W.unit(f + u * 0.4), s, (62, 10, 50), JADE)
    w.part = "rim of the window"; w.ring(O + f * 14, f, 262, 40, 40, 34, GOLD); w.part = "screw"
    for q in range(8):
        a = 2 * math.pi * (q + 0.5) / 8; w.ring(O + f * 24 + (s * math.cos(a) + u * math.sin(a)) * 330, f, 16, 20, 15, 8, W.BLUE)
    w.part = "end of the tin"
    for m in range(2):
        w.ring(O - f * (10 + 24 * m), f, 338 + 56 * m, 22, 54, 40, RUBY if m else GOLD)
    w.part = "felt ring"
    for z in (440.0, -440.0):
        for q in range(52):
            a = 2 * math.pi * q / 52; o = s * math.cos(a) + u * math.sin(a); w.plate(f * z + o * 474, W.unit(o), W.unit(f + (-s * math.sin(a) + u * math.cos(a)) * 0.5), (44, 40, 84), W.BLUE if q % 2 else RUBY)
    w.part = "side of the tin"
    for k in range(8):
        for q in range(30):
            a = 2 * math.pi * (q + 0.5 * (k % 2)) / 30; o = s * math.cos(a) + u * math.sin(a); w.plate(f * (330 - 94 * k) + o * 455, o, f, (90, 16, 88), GOLD)


def pipe(w):
    C = lambda t: np.array([-190.0 * t * t, -230.0 * t * t, 660.0 - 1230.0 * t]); K = 12; n = 32
    for k in range(K):
        a, b = C(k / (K - 1.0)), C((k + 1) / (K - 1.0)); g = W.unit(b - a); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); L = np.linalg.norm(b - a); col = k % 4 == 0
        for q in range(n):
            t = 2 * math.pi * (q + 0.5) / n; o = s * math.cos(t) + u * math.sin(t); T = -s * math.sin(t) + u * math.cos(t); p = a + o * 760
            if 640 < np.linalg.norm(p) < 1095:
                w.part = "collar of the pipe" if col else "hoop of the pipe"; w.plate(p, o, T, (52 if col else 24, 44 if col else 24, 2 * math.pi * 760 / n - 5), GOLD if col else JADE)
                if col and q % 4 == 0:
                    w.part = "bolt"; w.ring(p + o * 38, o, 17, 20, 15, 7, RUBY)
            c = (a + b) / 2 + o * 760
            if q % 4 == 1 and 640 < np.linalg.norm(c) < 1085:
                w.part = "shine on the glass"; w.plate(c, o, W.unit(g + T * 0.3), (15, 8, L - 40), W.BLUE)


def small(w, P, R, T, U):
    P = W.resample(np.array(P, float), 62.0); n = len(P)
    for i, p in enumerate(P):
        g = W.unit(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); w.part = "pipe that crosses"
        if 620 < np.linalg.norm(p) < 1060:
            w.ring(p, g, R + (13 if i % 3 == 0 else 0), 30 if i % 3 == 0 else 54, 13, 14, T if i % 3 else U)


def store(w):
    small(w, [[-960.0, 400.0, -100.0], [-840.0, 420.0, 300.0], [-700.0, 480.0, 480.0], [-560.0, 700.0, 500.0], [-400.0, 900.0, 300.0]], 62, JADE, RUBY); small(w, [[960.0, -330.0, -60.0], [860.0, -390.0, 280.0], [740.0, -470.0, 430.0], [560.0, -640.0, 480.0], [330.0, -860.0, 330.0]], 62, JADE, RUBY)
    small(w, [[880.0, 600.0, -160.0], [800.0, 560.0, 200.0], [690.0, 440.0, 480.0], [760.0, 220.0, 620.0], [900.0, 60.0, 480.0]], 54, RUBY, GOLD); small(w, [[-940.0, -460.0, -40.0], [-830.0, -430.0, 330.0], [-650.0, -520.0, 520.0], [-420.0, -720.0, 540.0]], 54, RUBY, GOLD)
    w.part = "tin on its way"
    for c, g in (([-330.0, 640.0, 620.0], [1.0, 0.3, 0.3]), ([420.0, -480.0, 720.0], [1.0, 0.4, -0.2]), ([520.0, 640.0, 560.0], [0.6, -1.0, 0.2])):
        c = np.array(c); g = W.unit(np.array(g))
        for m in range(4):
            w.ring(c + g * (32 * m - 48), g, 40 if m in (0, 3) else 34, 29, 18, 13, RUBY if m in (0, 3) else GOLD)
    w.part = "bell"; c = np.array([60.0, 660.0, 640.0])
    for m in range(4):
        w.ring(c - UP * 22 * m, UP, (20, 38, 48, 58)[m], 21, 11, 12, GOLD)
    orb(w, c - UP * 88, 14, 8, RUBY, 8); w.part = "flap with a handle"; c = np.array([-680.0, 40.0, 620.0]); f = W.unit(np.array([0.7, 0, 1.0])); s = np.cross(UP, f); w.ring(c, f, 92, 15, 26, 20, GOLD); w.ring(c - UP * 10, W.unit(f + UP * 0.5), 60, 12, 34, 15, W.BLUE); w.rod([c - s * 30 - UP * 70 + f * 24, c - UP * 86 + f * 48, c + s * 30 - UP * 70 + f * 24], 13, 13, 26, RUBY, normal=f); w.part = "basket with papers"; c = np.array([-600.0, -240.0, 680.0])
    for m in range(4):
        w.ring(c + UP * 22 * m, UP, 62 + 6 * m, 11, 12, 16, GOLD)
    for q in range(5):
        w.plate(c + np.array([-34.0 + 17 * q, 92 + 8 * (q % 2), 6 * q - 10]), W.unit(Z + X * 0.2 * (q - 2)), W.unit(UP + X * 0.12 * (q - 2)), (54, 6, 78), W.BLUE if q % 2 else JADE)
    w.part = "dial with the floors"; c = np.array([650.0, 20.0, 640.0]); f = W.unit(np.array([-0.5, 0, 1.0])); s = np.cross(UP, f); w.ring(c, f, 104, 15, 20, 24, GOLD); w.plate(c + s * 26 + UP * 30 + f * 8, f, W.unit(s + UP), (12, 10, 100), RUBY)
    for q in range(8):
        a = 2 * math.pi * q / 8; o = s * math.cos(a) + UP * math.sin(a); w.plate(c + o * 76, f, o, (9, 9, 26), W.BLUE)
    w.part = "sandwich"; c = np.array([170.0, -560.0, 740.0]); g = W.unit(np.array([0.2, 1.0, 0.6]))
    for m in range(4):
        w.plate(c + g * (14 * m - 21), g, W.unit(np.cross(g, Z)), (88, 12, 88), (W.BLUE, JADE, RUBY, W.BLUE)[m])
    w.part = "glove"; c = np.array([-190.0, -590.0, 720.0]); w.plate(c, W.unit(Z + UP * 0.4), UP, (76, 20, 84), RUBY)
    for q in range(4):
        w.plate(c + np.array([-29.0 + 19 * q, 78 - 6 * abs(q - 1.5), 0]), W.unit(Z + UP * 0.4), W.unit(UP + X * 0.12 * (q - 1.5)), (16, 18, 62), RUBY)
    w.plate(c + np.array([56.0, 20, 0]), W.unit(Z + UP * 0.4), W.unit(UP + X * 0.9), (17, 18, 56), RUBY); w.ring(c - UP * 54, UP, 44, 18, 10, 11, W.BLUE); w.part = "hat"; c = np.array([330.0, 520.0, 700.0]); g = W.unit(np.array([0.25, 1.0, 0.45])); w.ring(c, g, 78, 9, 34, 18, JADE)
    for m in range(3):
        w.ring(c + g * (20 + 24 * m), g, 42 - 2 * m, 23, 11, 12, RUBY if m == 0 else JADE)
    w.part = "paper star"
    for c in ([-520.0, 330.0, 640.0], [-90.0, 800.0, 480.0], [560.0, -200.0, 700.0]):
        c = np.array(c)
        for q in range(5):
            a = math.pi / 2 + 2 * math.pi * q / 5; o = np.array([math.cos(a), math.sin(a), 0]); w.plate(c + o * 30, Z, o, (20, 9, 46), GOLD)
    w.part = "holly"; c = np.array([-430.0, 480.0, 690.0])
    for q in range(3):
        a = 0.5 + 2.1 * q; o = np.array([math.cos(a), math.sin(a), 0]); w.plate(c + o * 52, Z, o, (32, 8, 74), JADE); orb(w, c + np.array([math.cos(a + 1) * 15, math.sin(a + 1) * 15, 16]), 12, 7, RUBY, 7)
    w.part = "receipt on a spike"; c = np.array([400.0, -300.0, 780.0]); w.rod([c - UP * 60, c + UP * 74], 8, 8, 44, GOLD, normal=Z); w.ring(c - UP * 66, UP, 36, 10, 20, 11, GOLD)
    for q in range(3):
        w.plate(c + UP * (30 - 24 * q), W.unit(UP + X * 0.3 * (-1) ** q), X, (44, 6, 62), W.BLUE)
    w.part = "line of wind"; r = np.random.default_rng(24)
    for q in range(40):
        a = r.uniform(0, 6.28); R = r.uniform(600, 700); z = r.uniform(-200, 560); w.plate(np.array([math.cos(a) * R, math.sin(a) * R, z]), np.array([math.cos(a), math.sin(a), 0]), Z, (6, 6, r.uniform(50, 110)), W.BLUE)


def build(w):
    tin(w)
    store(w)
    pipe(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the mouse", "nose of the mouse", "whisker", "ear of the mouse", "paw that waves", "face of the mouse", "bank note for a blanket", "rim of the window", "screw", "end of the tin", "felt ring", "side of the tin", "collar of the pipe", "hoop of the pipe", "bolt", "shine on the glass", "pipe that crosses", "tin on its way", "bell", "flap with a handle", "basket with papers", "dial with the floors", "sandwich", "glove", "hat", "paper star", "holly", "receipt on a spike", "line of wind")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Reels", "membrane": "Keys", "cytoplasm": ("Coin", "streams"), "sky": "Lanterns"}
FLORA = [
    {"species": "Holly", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Mistletoe", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Swallow", "element": "Space", "count": 4},
]
HIVES = []
