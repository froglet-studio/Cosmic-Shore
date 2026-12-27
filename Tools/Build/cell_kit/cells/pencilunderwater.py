"""The bottom of the sea off a small island in the Pacific, about as deep as a house, with the post office in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, limb, loose, line

KEY = "pencilunderwater"
SEED = 5329
NAME = "Please Write in Pencil"
DESCRIPTION = "It is a proper post office. It has a counter, and it opens at ten. When there is a flag up on the float, there is somebody in. You buy a card on the beach, and it is made of something that does not mind, and you write it with a pencil, because of the ink. Then you put on your mask and swim down. The postman is wearing a mask as well, and a cap, and lead in his belt so that he does not float away from the counter. There is no use putting a wet stamp on a wet card, so he has a thing like a pair of pliers that bites it, and that is your postmark. He nods. Nobody has ever complained about the queue. He had to be taught to dive, and the fish had to be taught that cards are not for eating. It has been hit by a cyclone, and it was closed for a time, while they looked for it. The core is the postman. He would like to ask you if there is anything of value in the parcel, but he can only make bubbles."
ORIGIN = {
    "maker": "a postmaster who could swim",
    "today": "if you want to send a card from here then hold your breath",
    "needs": "a great face in a diving mask with a pipe to breathe through and a postman's cap on, bubbles going up, a post office with a sign and a counter on the sand, a postman biting a card with his pliers, divers in a line with cards in their hands, fish in the line behind them, an octopus who stamps eight at once, a turtle with a parcel on its back, a seahorse, a letter box with coral on it, a crab weighing a parcel, cards floating off, coral and sponges and weed, a shark who has come about a letter, a float with a flag, a boat from underneath, and somebody's feet",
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
def on_face(x, y, r):
    """A place on the front of the core, x to the left on the screen and y up, at a distance r from the middle."""
    d = W.unit(np.array([x, y, math.sqrt(max(1.0, 500.0 ** 2 - x * x - y * y))])); return d * r, d


def bubble(w, c, r, T=W.BLUE):
    n = max(6, int(r / 5)); w.part = "bubble"; w.ring(c, Z, r, 7, 7, n + 3, T); w.ring(c, X, r * 0.88, 7, 7, n + 2, T)


def postman(w):
    n = 800
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)])
        if y > 0.60:
            continue
        w.part = "hair in the water" if d[2] < 0.0 else "face of the postman"; w.plate(d * 482, W.unit(d + (0.3 * math.sin(5 * t) * UP if d[2] < 0 else 0 * UP)), W.unit(np.cross(UP, d) + 0.001 * X), (34, 11, 46), (RUBY if i % 3 == 0 else W.BLUE) if d[2] < 0.0 else W.BLUE)
    w.part = "glass of the mask"
    for row in range(5):
        for col in range(11):
            x, y = (col - 5) * 58.0, 28.0 + 46 * row
            if (col in (0, 10) and row in (0, 4)) or (col == 5 and row < 2):
                continue
            p, d = on_face(x, y, 512); w.plate(p, d, W.unit(UP - d * d[1]), (52, 7, 41), JADE)
    w.part = "rubber of the mask"; P = []
    for q in range(56):
        t = math.tau * q / 56; x = 336 * np.sign(math.cos(t)) * abs(math.cos(t)) ** 0.55; y = 120 + 142 * np.sign(math.sin(t)) * abs(math.sin(t)) ** 0.55 + (58 * math.exp(-(x / 70) ** 2) if math.sin(t) < 0 else 0); P.append(on_face(x, y, 530)[0])
    for q in range(56):
        g = P[(q + 1) % 56] - P[q]; m = P[q] + g / 2; w.plate(m, W.unit(m), W.unit(g), (32, 46, np.linalg.norm(g) * 0.92), GOLD)
    for e in (-1, 1):
        for q in range(9):
            a = math.pi / 2 - e * (0.86 + 0.24 * q); w.plate(on_(a, 118, 514), on_(a, 0, 1), on_(a + 1.57, 0, 1), (42, 14, 116), GOLD)
    w.part = "eye of the postman"
    for e in (-1, 1):
        p, d = on_face(150 * e, 118, 530); w.ring(p, d, 46, 20, 13, 16, W.BLUE); w.plate(p - UP * 6, d, UP, (36, 16, 40), RUBY)
        for q in range(-2, 3):
            p, d = on_face(150 * e + 30 * q, 192 - 5 * q * q, 530); w.plate(p, d, W.unit(X - UP * 0.16 * q), (15, 15, 29), RUBY)
    w.part = "mouth round the pipe"; p, d = on_face(0, -170, 516); w.ring(p, d, 62, 30, 26, 14, GOLD); w.ring(p + d * 34, d, 32, 44, 18, 10, RUBY)
    w.part = "pipe to breathe through"; Q = [p + d * 62, p + d * 74 + X * -120 + UP * 10]
    for x, y in ((-280, 20), (-400, 160), (-452, 330), (-470, 520), (-480, 720)):
        Q.append(np.array([x, y - 60.0, 420.0 if x > -300 else 330.0 if x > -420 else 220.0]))
    w.rod(Q, 46, 46, 62, RUBY, normal=UP * 0.2 + Z)
    w.part = "postman's cap"
    for q in range(4):
        y = 318 + 52 * q; R = (430, 410, 414, 400)[q]; w.ring(UP * (y + 8), UP, R, 44, 24, int(R * math.tau / 62), RUBY if q else GOLD)
    for i in range(70):
        t = math.sqrt((i + 0.5) / 70); a = 2.399963 * i; w.plate(on_(a, 506, 376 * t), UP, on_(a, 0, 1), (68, 16, 74), RUBY)
    w.part = "peak of the cap"
    for q in range(-5, 6):
        a = math.pi / 2 + 0.115 * q; w.plate(on_(a, 322 - 3 * abs(q), 508 + 6 * (5 - abs(q))), W.unit(UP + on_(a, 0, 0.35)), on_(a, 0, 1), (58, 13, 118), GOLD)
    w.part = "badge on the cap"; c = np.array([0.0, 430.0, 436.0]); f = Z; w.ring(c, f, 46, 15, 14, 14, JADE); w.plate(c, f, X, (40, 13, 60), JADE)
    for e in (-1, 1):
        w.plate(c + f * 10 + X * 14 * e + UP * 8, f, W.unit(X * e + UP * 0.6), (7, 10, 34), GOLD)
    r = np.random.default_rng(12)
    for q in range(16):
        bubble(w, np.array([110 + 330 * min(1, q / 5) + 30 * math.sin(2.1 * q), -170 + 62 * q, 640 - 16 * q]), 15 + 2.4 * q)


def diver(w, c, f, T, k=1.0, card=True):
    s = np.cross(UP, f); folk(w, c, f, T, k, GOLD, ((0.9, 0.3), (0.3, -0.5)), T); w.plate(c + UP * 128 * k + f * 18 * k, f, UP, (36 * k, 9 * k, 20 * k), JADE if T != JADE else RUBY); w.plate(c + UP * 82 * k - f * 32 * k, f, UP, (24 * k, 22 * k, 64 * k), RUBY if T != RUBY else JADE)
    for e in (-1, 1):
        w.plate(c + f * 34 * k + s * 13 * e * k + UP * 5 * k, UP, f, (22 * k, 6 * k, 54 * k), RUBY if T != RUBY else GOLD)
    if card:
        w.plate(c + f * 70 * k + UP * 108 * k, W.unit(f + UP * 0.5), s, (28 * k, 5 * k, 40 * k), W.BLUE)


def fish(w, c, f, k, T, U, card=True):
    s = np.cross(UP, f); w.part = "fish in the line"
    for q, h in enumerate((22, 46, 58, 50, 30)):
        w.plate(c + f * (46 - 23 * q) * k, s, UP, (22 * k, (13 + 8 * (q in (1, 2, 3))) * k, h * k), U if q % 2 else T)
    for e in (-1, 1):
        w.plate(c - f * 72 * k + UP * 17 * e * k, s, W.unit(UP * e - f * 0.6), (22 * k, 6 * k, 34 * k), U); w.plate(c + f * 34 * k + s * 12 * e * k + UP * 8 * k, s, UP, (9 * k, 7 * k, 9 * k), GOLD if T != GOLD else RUBY)
    if card:
        w.plate(c + f * 74 * k, s, UP, (28 * k, 5 * k, 20 * k), W.BLUE)


def seabed(w):
    r = np.random.default_rng(45); w.part = "sand under the sea"
    for i in range(-11, 12):
        for j in range(-11, 12):
            x, z = 80.0 * i + 40 * (j % 2), 80.0 * j
            if x * x + z * z < 870 ** 2:
                w.plate(np.array([x, FL - 16 + 9 * math.sin(x / 60 + z / 45), z]), W.unit(UP + X * -0.12 * math.cos(x / 60 + z / 45) + 0.03 * r.normal(size=3)), Z, (76, 13, 77), W.BLUE if (3 * i + j) % 8 else GOLD)
    w.part = "coral like antlers"
    for a, R, k, T in ((0.50, 800, 1.2, RUBY), (0.16, 860, 1.4, GOLD), (2.62, 830, 1.2, JADE), (2.98, 850, 1.5, RUBY), (3.4, 860, 1.2, GOLD), (6.0, 860, 1.3, JADE), (4.4, 840, 1.4, RUBY), (5.2, 850, 1.3, GOLD), (1.0, 830, 0.7, JADE)):
        b = on_(a, FL, R); s = on_(a + 1.57, 0, 1); f = on_(a, 0, 1)
        for q in range(7):
            t = -0.9 + 0.3 * q; g = W.unit(UP + s * math.tan(t * 0.8) + f * 0.3 * math.sin(3 * q)); m = b + g * 104 * k; w.rod([b + g * 20 * k, m], 17 * k, 15 * k, 42 * k, T, normal=f)
            for e in (-1, 1):
                h = W.unit(g + s * 0.5 * e); w.plate(m + h * 36 * k, f, h, (12 * k, 12 * k, 58 * k), T)
    w.part = "coral like a brain"
    for a, R, k in ((0.32, 740, 1.0), (2.80, 700, 1.1), (3.16, 740, 1.0), (5.7, 760, 1.1)):
        b = on_(a, FL, R)
        for i in range(30):
            y = (i + 0.5) / 30; q = math.sqrt(1 - y * y); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); w.plate(b + d * 58 * k, d, W.unit(np.cross(d, UP) + 0.01 * X), (15 * k, 15, 36 * k), JADE)
    w.part = "weed"
    for q in range(26):
        a = 2.399963 * q
        if math.sin(a) > 0.72:
            continue
        b = on_(a, FL, 900); h = 260 + 50 * (q % 5); w.rod([b + on_(a + 1.57, h * t, 34 * math.sin(6 * t + q)) for t in np.linspace(0, 1, 7)], 24, 7, 72, JADE, normal=on_(a, 0, 1))


def everybody(w):
    w.part = "post office"; c = np.array([-420.0, FL, 560.0]); f = W.unit(np.array([0.68, 0, 0.74])); s = np.cross(f, UP)
    for y in range(6):
        for q in range(7):
            if 2 <= y <= 4 and 1 <= q <= 5:
                continue
            w.plate(c + s * (-108 + 36 * q) + UP * (18 + 34 * y), f, s, (31, 16, 33), W.BLUE)
        for e in (-1, 1):
            for q in range(3):
                w.plate(c + s * 126 * e - f * (24 + 38 * q) + UP * (18 + 34 * y), s, f, (31, 13, 35), W.BLUE)
    w.part = "roof of the post office"
    for q in range(4):
        w.plate(c - f * (0 + 36 * q) + UP * 212, UP, s, (33, 14, 286), RUBY)
    w.part = "sign of the post office"; b = c + f * 16 + UP * 246; w.plate(b, f, s, (56, 9, 232), GOLD); write_(w, "POST", b + f * 10, f, UP, 7.0, 8, RUBY); w.part = "counter"; w.plate(c + f * 26 + UP * 70, UP, s, (56, 11, 214), RUBY)
    w.part = "postman with his pliers"; diver(w, c - f * 44 + UP * 8, f, W.BLUE, 1.05, False); w.plate(c - f * 44 + UP * 164, UP, f, (52, 15, 58), RUBY); p = c + f * 34 + UP * 112
    for e in (-1, 1):
        w.plate(p + UP * 9 * e, W.unit(UP + f * 0.3 * e), f, (12, 8, 62), JADE)
    w.plate(p + f * 34, UP, s, (30, 4, 44), W.BLUE)
    w.part = "diver with a card"
    for q in range(5):
        x, z = -230.0 + 92 * q, 742.0 + 16 * math.sin(2 * q); diver(w, np.array([x, FL + 3 + 5 * (q % 2), z]), W.unit(np.array([-1.0, 0, -0.12])), (JADE, RUBY, W.BLUE)[q % 3], 0.94 + 0.06 * (q % 3))
        bubble(w, np.array([x - 8, FL + 184, z]), 10); bubble(w, np.array([x + 6, FL + 214, z]), 13)
    for q in range(5):
        fish(w, np.array([250.0 + 62 * q, FL + 96 + 26 * (q % 2), 720.0 - 86 * q]), W.unit(np.array([-0.8, 0, 0.6])), 0.8 + 0.12 * (q % 3), (GOLD, JADE, RUBY)[q % 3], (RUBY, W.BLUE, GOLD)[q % 3])
    w.part = "octopus who stamps eight at once"; c = np.array([-110.0, FL + 78, 610.0])
    for i in range(46):
        y = 1 - 1.7 * (i + 0.5) / 46; q = math.sqrt(max(0, 1 - y * y)); t = 2.399963 * i; d = np.array([q * math.cos(t), y, q * math.sin(t)]); w.plate(c + UP * 22 + d * np.array([46, 60, 46]), d, W.unit(np.cross(d, UP) + 0.01 * X), (22, 9, 25), RUBY)
    for q in range(8):
        a = math.tau * (q + 0.5) / 8; P = [c + on_(a, -26, 34), c + on_(a, -48, 74), c + on_(a, -30, 106), c + on_(a, -14, 124)]; w.rod(P, 17, 15, 30, RUBY, normal=UP); w.plate(c + on_(a, -36, 130), UP, on_(a, 0, 1), (15, 28, 15), GOLD); w.plate(c + on_(a, -70, 130), UP, on_(a, 0, 1), (26, 5, 36), W.BLUE)
    for e in (-1, 1):
        w.plate(c + np.array([20.0 * e, 16, 48]), Z, UP, (15, 11, 19), GOLD)
    w.part = "turtle with a parcel"; c = np.array([330.0, 40.0, 650.0]); f = W.unit(np.array([-0.9, 0.12, 0.3])); u = W.unit(UP - f * f[1]); s = np.cross(u, f)
    for i in range(36):
        t = math.sqrt((i + 0.5) / 36); a = 2.399963 * i; w.plate(c + f * 86 * t * math.cos(a) + s * 66 * t * math.sin(a) + u * 34 * math.sqrt(1 - t * t), W.unit(u + (f * math.cos(a) + s * math.sin(a)) * 0.6 * t), f, (24, 11, 26), JADE)
    w.plate(c + f * 116 + u * 4, u, f, (34, 28, 42), GOLD)
    for x, k in ((56, 1.25), (-60, 0.7)):
        for e in (-1, 1):
            w.plate(c + f * (x - 14) + s * (62 + 46 * k) * e, W.unit(u + s * 0.35 * e), W.unit(s * e - f * 0.6), (38 * k, 8, 92 * k), GOLD)
    w.plate(c + u * 62, u, f, (52, 40, 62), RUBY); w.plate(c + u * 85, u, f, (8, 5, 66), W.BLUE); w.plate(c + u * 85, u, s, (8, 5, 25), W.BLUE)
    w.part = "letter box with coral on it"; c = np.array([-590.0, FL, 330.0]); w.ring(c + UP * 62, UP, 34, 116, 15, 11, RUBY); w.ring(c + UP * 130, UP, 41, 18, 20, 11, RUBY); w.plate(c + UP * 144, UP, X, (44, 9, 44), RUBY); w.plate(c + UP * 100 + W.unit(-c * np.array([1, 0, -1])) * 46, W.unit(-c * np.array([1, 0, -1])), UP, (44, 8, 9), GOLD)
    w.part = "crab weighing a parcel"; c = np.array([60.0, FL + 34, 850.0]); w.plate(c, UP, X, (44, 24, 66), GOLD)
    for e in (-1, 1):
        for q in range(3):
            w.rod([c + X * 30 * e + Z * (-15 + 15 * q), c + X * 60 * e + Z * (-22 + 22 * q) + UP * 11, c + X * 80 * e + Z * (-28 + 28 * q) - UP * 28], 7, 7, 30, GOLD, normal=Z)
        w.plate(c + X * 12 * e + UP * 25 + Z * 13, Z, UP, (6, 6, 25), GOLD); w.rod([c + X * 34 * e + Z * 22, c + X * 58 * e + Z * 26 + UP * 46], 12, 12, 40, GOLD, normal=Z); w.plate(c + X * 62 * e + Z * 26 + UP * 66, Z, UP, (30, 12, 26), RUBY)
    w.plate(c + UP * 88 + Z * 26 , UP, X, (34, 28, 60), JADE)
    w.part = "seahorse"; c = np.array([190.0, FL + 150, 560.0]); w.rod([c + UP * 60, c + UP * 38 - X * 13, c - X * 3, c - UP * 44 - X * 9, c - UP * 72 + X * 10, c - UP * 66 + X * 27], 25, 17, 29, GOLD, normal=Z); w.plate(c + UP * 66 - X * 27, Z, X, (13, 13, 40), GOLD)
    w.part = "card floating off"; r = np.random.default_rng(18)
    for q in range(26):
        a = 2.399963 * q; y = -380 + 42 * q; R = math.sqrt(960 ** 2 - y * y * 0.8) * (0.72 + 0.1 * (q % 3))
        if math.sin(a) > 0.62 and abs(y) < 420:
            continue
        g = W.unit(r.normal(size=3)); p = on_(a, y, max(R, 560)); w.plate(p, g, W.tangent_pair(g)[0], (38, 5, 56), W.BLUE); w.plate(p + g * 5, g, W.tangent_pair(g)[0], (12, 4, 14), (RUBY, JADE, GOLD)[q % 3])
    w.part = "shark who has come about a letter"; c = on_(3.06, 210, 800); f = W.unit(on_(3.06 + 1.57, 0, -1)); s = np.cross(UP, f)
    for q in range(9):
        k = math.sin(math.pi * (q + 0.9) / 10.4) ** 0.8; w.ring(c + f * (150 - 40 * q), f, 47 * k, 38, 14, 9, W.BLUE)
    w.plate(c + UP * 78, s, W.unit(UP - f * 0.5), (54, 11, 76), W.BLUE); w.plate(c + f * 178, f, UP, (24, 26, 22), W.BLUE)
    for e in (-1, 1):
        w.plate(c - f * 196 + UP * 34 * e, s, W.unit(UP * e - f * 0.6), (36, 9, 78), W.BLUE); w.plate(c + f * 22 + s * 66 * e - UP * 28, UP, W.unit(s * e - f * 0.6), (36, 8, 78), W.BLUE); w.plate(c + f * 128 + s * 34 * e + UP * 14, s, UP, (11, 9, 11), GOLD)
    w.part = "float with a flag"; b = np.array([470.0, 640.0, 380.0]); w.ring(b, UP, 50, 34, 24, 13, GOLD); w.plate(b + UP * 86, Z, UP, (9, 9, 150), RUBY)
    for q in range(4):
        w.plate(b + UP * (130 + 6 * math.sin(2 * q)) - X * (20 + 29 * q), Z, X, (52, 6, 27), JADE if q % 2 else W.BLUE)
    w.rod([b - UP * 24, np.array([540.0, FL + 10, 420.0])], 6, 6, 72, W.BLUE, normal=Z)
    w.part = "boat from underneath"; c = np.array([-330.0, 780.0, 300.0]); f = W.unit(np.array([0.9, 0, 0.35])); s = np.cross(UP, f)
    for q in range(9):
        t = (q - 4) / 4.6; h = 92 * (1 - t * t) ** 0.6
        for e in (-1, 1):
            w.plate(c + f * 46 * (q - 4) + s * h * 0.5 * e, W.unit(-UP + s * 0.7 * e), f, (h * 0.98, 13, 44), RUBY if q % 2 else GOLD)
    w.part = "somebody's feet"; b = c + f * 40 + s * 130 - UP * 10
    for e in (-1, 1):
        w.plate(b + f * 15 * e, f, UP, (16, 16, 78), GOLD); w.plate(b + f * 15 * e - UP * 62 + s * 14, W.unit(s + UP * 0.6), UP, (28, 7, 58), JADE)


def build(w):
    postman(w)
    everybody(w)
    seabed(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hair in the water", "face of the postman", "glass of the mask", "rubber of the mask", "eye of the postman", "mouth round the pipe", "pipe to breathe through", "postman\'s cap", "peak of the cap", "badge on the cap", "bubble", "fish in the line", "sand under the sea", "coral like antlers", "coral like a brain", "weed", "post office", "roof of the post office", "sign of the post office", "counter", "postman with his pliers", "diver with a card", "octopus who stamps eight at once", "turtle with a parcel", "letter box with coral on it", "crab weighing a parcel", "seahorse", "card floating off", "shark who has come about a letter", "float with a flag", "boat from underneath", "somebody\'s feet")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Koi", "membrane": "Starfish", "cytoplasm": ("Bubbles", "streams"), "sky": "Shallows"}
FLORA = [
    {"species": "MermaidCup", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "SeaFan", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.54},
    {"species": "BubbleCoral", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.48},
]
FAUNA = [
    {"species": "Lophius", "element": "Mass", "count": 2},
    {"species": "Cowfish", "element": "Time", "count": 4},
    {"species": "Pagurus", "element": "Charge", "count": 4},
    {"species": "Hapalochlaena", "element": "Space", "count": 3},
]
HIVES = []
