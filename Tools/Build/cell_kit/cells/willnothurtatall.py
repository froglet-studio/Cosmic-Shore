"""The inside of a doctor's black bag, open on the kitchen table at number four."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, limb, loose, line

KEY = "willnothurtatall"
SEED = 5468
NAME = "It Will Not Hurt At All"
DESCRIPTION = "He is looking to see how big it is. He has got his chin on the edge, and both his hands, and one of the hands has got a splinter in it. That is what all this is about. He has been told that it will not hurt at all. He has been told that before. He can see a hammer. He does not know that it is only for knees. He can see a pair of scissors that bend, and something with a light on the end, and a bottle with a skull on it, which has got cough drops in. The core is a lollipop. It is as big as his head. It has been at the bottom of the bag for eleven years, and it is for anybody who does not make a fuss. Nobody has ever had it. The doctor would very much like to give it to somebody. The doctor has had to buy a bigger bag."
ORIGIN = {
    "maker": "the doctor",
    "today": "who would very much like to give it to somebody",
    "needs": "a huge lollipop with a swirl in it and a bow on its stick, the mouth of a bag with a brass frame and a clasp, sides of black leather with stitches that go away to the bottom, loops with bottles in them, a small boy's face over the edge with his fingers beside it, a splinter, a stethoscope in a long curl, a thermometer, a hammer for knees, scissors that bend, a roll of bandage coming undone, a bottle with a skull on it, a torch with a beam, pills, a flat stick for tongues, a chart of letters that get smaller, and a tin with a cross on it",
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
def lolly(w):
    F = W.unit(np.array([0.08, 0.10, 1.0])); S = W.unit(np.cross(UP, F)); V = np.cross(F, S); w.part = "swirl of the lollipop"
    for k in range(15):
        b = 0.09 + 0.19 * k; R = 512 * math.sin(b); n = max(5, int(2 * math.pi * R / 58)) if R > 40 else 5
        for q in range(n):
            a = 2 * math.pi * q / n; d = F * math.cos(b) + (S * math.cos(a) + V * math.sin(a)) * math.sin(b); t = -S * math.sin(a) + V * math.cos(a); m = int(((q / n) * 6 + 1.5 * b) % 2); T = (RUBY, GOLD)[m]; h = 22 if m == 0 else 0; w.plate(d * (500 + h), d, W.unit(t), (90, 26, max(20, 2 * math.pi * R / n - 6)), T)
    w.part = "rim of the lollipop"; w.ring(np.zeros(3), F, 566, 58, 30, 60, RUBY); w.part = "stick"; w.rod([np.array([0, -600.0, 90.0]), np.array([0, -1040.0, 130.0])], 62, 62, 72, W.BLUE, normal=Z); w.part = "bow on the stick"; c = np.array([0, -650.0, 200.0]); orb(w, c, 34, 14, GOLD, 13)
    for e in (-1, 1):
        for v in (-1, 1):
            for q in range(5):
                x = 44 + 34 * q; h = (16, 34, 46, 44, 24)[q]; w.plate(c + np.array([x * e, h * v, 6]), Z, W.unit(X * e + UP * v * (0.7 - 0.4 * q)), (15, 26, 38), GOLD)
        w.rod([c + np.array([14.0 * e, -28, 0]), c + np.array([70.0 * e, -130, 20])], 34, 9, 40, GOLD, normal=Z)


def bag(w):
    """You are half way in at the top, looking to the bottom."""
    K = 9
    for k in range(K):
        z = 560.0 - 128 * k; q0 = 1.0 - 0.022 * k; A = 900 * q0; B = 700 * q0
        for e in (-1, 1):
            for q in range(7):
                y = B * (-0.86 + 1.72 * (q + 0.5) / 7); p = np.array([e * (A - 70 * (y / B) ** 4 - 26 * math.cos(k * 0.9 + q)), y, z])
                if 640 < np.linalg.norm(p) < 1090:
                    w.part = "side of black leather"; w.plate(p, W.unit(X * e + UP * 0.2 * (y / B)), Z, (B * 1.72 / 7 - 9, 16, 118), W.BLUE)
            for q in range(8):
                x = A * (-0.80 + 1.60 * (q + 0.5) / 8); p = np.array([x, e * (B - 26 * math.cos(q * 1.2 + k)), z])
                if 640 < np.linalg.norm(p) < 1090 and not (e > 0 and abs(x) < 380 and z > 230):
                    w.part = "side of black leather"; w.plate(p, UP * e, Z, (A * 1.6 / 8 - 9, 16, 118), JADE)
            for v in (-1, 1):
                w.part = "stitch in the corner"; p = np.array([e * (A - 66), v * (B - 48), z])
                if np.linalg.norm(p) < 1095:
                    for m in (-1, 1):
                        w.plate(p + Z * 30 * m, W.unit(X * e + UP * v), W.unit(Z + (X * e - UP * v) * 0.8), (13, 12, 62), GOLD)
    w.part = "brass frame"
    for v in (-1, 1):
        w.rod([np.array([-760.0, 640.0 * v, 640.0]), np.array([-330.0, 728.0 * v, 640.0])], 40, 46, 80, GOLD, normal=Z); w.rod([np.array([330.0, 728.0 * v, 640.0]), np.array([760.0, 640.0 * v, 640.0])], 40, 46, 80, GOLD, normal=Z)
    for e in (-1, 1):
        w.rod([np.array([770.0 * e, 610.0, 630.0]), np.array([836.0 * e, 0, 660.0]), np.array([770.0 * e, -610.0, 630.0])], 40, 46, 80, GOLD, normal=Z); w.ring(np.array([836.0 * e, 0, 690.0]), Z, 40, 20, 14, 12, RUBY)
    w.part = "loop with a bottle in it"
    for e in (-1, 1):
        for k in range(5):
            c = np.array([e * 800.0, -120.0 + 40 * (k % 2), 330.0 - 150 * k])
            for m in range(4):
                w.ring(c + UP * (46 * m - 80), UP, (42, 44, 42, 20)[m], 42, 13, 11, (RUBY, GOLD, W.BLUE)[(k + (e > 0)) % 3] if m != 1 else W.BLUE)
            w.ring(c + UP * 100, UP, 15, 34, 15, 7, GOLD); w.part = "leather loop"; w.ring(c - UP * 10, UP, 66, 24, 12, 13, JADE); w.part = "loop with a bottle in it"


def boy(w):
    c = np.array([0, 665.0, 470.0]); w.part = "eye that looks for the needle"
    for e in (-1, 1):
        q = c + np.array([46.0 * e, 24, 104]); w.ring(q - UP * 7 + Z * 12, Z, 10, 11, 20, 8, JADE); w.ring(q, Z, 27, 12, 20, 13, W.BLUE); w.part = "eyebrow of a worried boy"; w.plate(q + UP * 46 - X * 4 * e, Z, W.unit(X - UP * 0.45 * e), (13, 14, 50), RUBY); w.part = "eye that looks for the needle"
    w.part = "small nose"; orb(w, c + np.array([0, -18.0, 118]), 15, 8, GOLD, 10); w.part = "boy's hair"
    for q in range(13):
        a = 0.35 + 2.44 * q / 12; w.plate(c + np.array([math.cos(a) * 112, 20 + math.sin(a) * 106, 40]), Z, W.unit(np.array([math.cos(a) + 0.5 * (-1) ** q, math.sin(a), 0])), (24, 40, 60), RUBY)
    w.part = "boy's ear"
    for e in (-1, 1):
        w.ring(c + np.array([128.0 * e, 0, 10]), Z, 22, 16, 13, 11, GOLD)
    w.part = "boy's face"; orb(w, c, np.array([112, 104, 92]), 60, GOLD, 14); w.part = "finger on the edge"
    for e in (-1, 1):
        for q in range(4):
            x = e * (196 + 37 * q); w.rod([np.array([x, 690.0 - 6 * q, 480.0]), np.array([x, 640.0 - 6 * q, 512.0]), np.array([x, 580.0 - 6 * q, 500.0])], 29, 28, 30, GOLD, normal=Z)
    w.part = "splinter"; w.plate(np.array([-233.0, 612.0, 536.0]), Z, W.unit(X + UP), (7, 9, 52), RUBY)


def kit(w):
    w.part = "stethoscope in a curl"; P = [np.array([-460.0 + 170 * math.cos(a) * (1 - 0.05 * a), -40.0 + 170 * math.sin(a) * (1 - 0.05 * a), 690.0 + 8 * a]) for a in np.linspace(0, 7.4, 30)]; w.rod(P, 20, 20, 38, RUBY, normal=Z); c = P[-1]; w.part = "end that is always cold"; w.ring(c + X * 20, Z, 38, 18, 18, 14, W.BLUE); w.ring(c + X * 20 + Z * 10, Z, 16, 9, 24, 9, GOLD); w.part = "ear piece"
    for e in (-1, 1):
        w.rod([P[0], P[0] + np.array([30.0 * e - 30, -90, 0]), P[0] + np.array([60.0 * e - 40, -190, 10])], 13, 13, 38, W.BLUE, normal=Z); orb(w, P[0] + np.array([60.0 * e - 40, -202, 10]), 13, 8, JADE, 9)
    w.part = "thermometer"; c = np.array([500.0, 300.0, 700.0]); g = W.unit(np.array([0.5, 1.0, 0])); w.rod([c - g * 110, c + g * 120], 32, 16, 46, W.BLUE, normal=Z); w.rod([c - g * 110 + Z * 14, c + g * 30 + Z * 14], 9, 9, 30, RUBY, normal=Z); orb(w, c - g * 126, 23, 10, RUBY, 11)
    for q in range(6):
        w.plate(c + g * (-60 + 30 * q) + np.cross(Z, g) * 10 + Z * 14, Z, np.cross(Z, g), (5, 7, 13), JADE)
    w.part = "hammer for knees"; c = np.array([560.0, 20.0, 700.0]); g = W.unit(np.array([0.3, 1.0, 0])); s = np.cross(Z, g); w.rod([c - g * 130, c + g * 70], 17, 17, 42, W.BLUE, normal=Z)
    for q in range(5):
        h = (26, 48, 66, 48, 26)[q]; w.plate(c + g * 92 + s * (24 * q - 48), Z, g, (22, 32, h), RUBY)
    w.part = "scissors that bend"; c = np.array([-560.0, -360.0, 690.0])
    for e in (-1, 1):
        w.ring(c + np.array([44.0 * e, -76, 0]), Z, 30, 13, 12, 14, W.BLUE); w.rod([c + np.array([28.0 * e, -46, 0]), c + np.array([-8.0 * e, 30, 6 * e]), c + np.array([-14.0 * e + 40, 120, 6 * e])], 19, 12, 34, W.BLUE, normal=Z)
    w.part = "roll of bandage"; c = np.array([380.0, -480.0, 720.0]); g = W.unit(np.array([0.3, 0.35, 1.0]))
    for m in range(4):
        w.ring(c, g, 20 + 17 * m, 66, 13, 10 + 4 * m, W.BLUE)
    w.rod([c - UP * 74 + X * 10, c + np.array([-90.0, -70, 20]), c + np.array([-170.0, -100, 10]), c + np.array([-250.0, -70, 24])], 62, 8, 42, W.BLUE, normal=UP); w.part = "bottle with a skull on it"; c = np.array([620.0, -290.0, 670.0])
    for m in range(4):
        w.ring(c + UP * (44 * m - 90), UP, 58, 41, 12, 15, JADE)
    w.ring(c + UP * 86, UP, 30, 30, 14, 10, JADE); w.ring(c + UP * 116, UP, 20, 30, 20, 8, GOLD); w.part = "skull"; f = c + np.array([-16.0, -10, 72]); orb(w, f + UP * 8, np.array([30, 27, 13]), 14, W.BLUE, 9)
    for e in (-1, 1):
        w.plate(f + np.array([11.0 * e, 6, 20]), Z, UP, (11, 8, 12), RUBY); w.plate(f + np.array([0, -36.0, 8]), Z, W.unit(X + UP * 0.45 * e), (8, 8, 74), W.BLUE)
    w.part = "torch"; c = np.array([-600.0, 330.0, 680.0]); g = W.unit(np.array([1.0, 0.34, 0.1])); w.rod([c - g * 80, c + g * 40], 40, 38, 40, JADE, normal=Z); w.ring(c + g * 62, g, 34, 24, 15, 13, GOLD); w.part = "beam of the torch"
    for q in range(5):
        for v in (-1, 0, 1):
            w.plate(c + g * (106 + 34 * q) + np.cross(Z, g) * v * (16 + 9 * q), Z, W.unit(g + np.cross(Z, g) * 0.26 * v), (6, 6, 27), W.BLUE)
    w.part = "chart of letters"; c = np.array([330.0, 540.0, 700.0]); f = W.unit(np.array([-0.2, -0.1, 1.0])); write_(w, "E", c + f * 16 + UP * 60, f, UP, 11.0, 7, RUBY); write_(w, "F P", c + f * 16 + UP * 4, f, UP, 7.0, 7, JADE); write_(w, "T O Z", c + f * 16 - UP * 44, f, UP, 4.5, 6, RUBY)
    for m in range(3):
        w.plate(c + UP * (62 - 62 * m), f, X, (58, 8, 170), W.BLUE)
    w.part = "tin with a cross on it"; c = np.array([-330.0, -540.0, 720.0]); f = W.unit(np.array([0.2, 0.5, 1.0])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.plate(c + f * 26, f, s, (22, 9, 72), RUBY); w.plate(c + f * 26 + u * 24, f, u, (22, 9, 24), RUBY); w.plate(c + f * 26 - u * 24, f, u, (22, 9, 24), RUBY); w.plate(c, f, s, (108, 38, 146), W.BLUE); w.part = "pill"
    for q in range(8):
        w.ring(np.array([130.0 + 32 * (q % 4), -610.0 + 34 * (q // 4), 760.0]), W.unit(UP + Z), 9, 12, 12, 7, GOLD if q % 2 else RUBY)
    w.part = "flat stick for tongues"; w.rod([np.array([-690.0, 60.0, 660.0]), np.array([-650.0, 250.0, 680.0])], 30, 8, 50, GOLD, normal=Z)


def build(w):
    lolly(w)
    boy(w)
    kit(w)
    bag(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "swirl of the lollipop", "rim of the lollipop", "stick", "bow on the stick", "side of black leather", "stitch in the corner", "brass frame", "loop with a bottle in it", "leather loop", "eye that looks for the needle", "eyebrow of a worried boy", "small nose", "boy's hair", "boy's ear", "boy's face", "finger on the edge", "splinter", "stethoscope in a curl", "end that is always cold", "ear piece", "thermometer", "hammer for knees", "scissors that bend", "roll of bandage", "bottle with a skull on it", "skull", "torch", "beam of the torch", "chart of letters", "tin with a cross on it", "pill", "flat stick for tongues")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Balloons", "membrane": "Chaseindoors", "cytoplasm": ("Button", "streams"), "sky": "Veil"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Rose", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.0},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Ladybird", "element": "Charge", "count": 2},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
