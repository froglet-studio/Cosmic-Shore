"""Under the Eiffel Tower, in Paris, one morning in the spring of 1925."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "toolittlepaint"
SEED = 5254
NAME = "He Did Not Like to Tell the Police"
DESCRIPTION = "It was costing a lot in paint. That was in the newspaper, and it was true. A man called Victor read it, in bed in a very good hotel, and he thought, well. He had some writing paper printed. He was not Victor any more, he was from the government, and he asked six men to lunch who bought old iron. He told them that it was a secret. The tower had only ever been meant to stay up for twenty years, he said, and it wobbled, and it was seven thousand tons, and it was going to have to go. He took them round it in a big car. He let them knock on it. Then he picked out the one who looked the most worried, and that one paid him for it, in a suitcase, and gave him a bit extra not to mention it. Victor got on the train to Vienna and read the newspapers every day for a month. There was nothing in them. The man had gone to fetch his tower, and he had understood, and he had not liked to tell anybody at all. So Victor came back and sold it again. The core is the money. It is all there. Nobody has ever counted it out loud."
ORIGIN = {
    "maker": "some very good writing paper",
    "today": "if somebody lets you knock on it then that does not make it theirs",
    "needs": "the four iron legs of a tower a thousand feet high with the middle of it over your head, all crosses and arches, going up to a point, a bag of money as big as a house standing on the ground between the legs, tied round the neck with rope, a man in a top hat with a cane and a suitcase going away on his toes, six men in round hats, one of them hitting a leg with a hammer and listening to it and one with a tape measure and one with a magnet, a painter on a plank half way up with a pot, two lifts, a horse and cart that has come for the tower, a big label on a string, a policeman who is looking at a pigeon, trees cut square, and grey roofs with chimney pots all the way round",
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


def horse(w, c, f, team, K=1.5):
    """The horses do not know."""
    s = np.cross(UP, f)
    def q(x, y, z=0.0):
        return c + (f * x + UP * y + s * z) * K
    def rod(pts, a, b, l, t, **k):
        w.rod(pts, a * K, b * K, l * K, t, **k)
    def plate(p, n, g, size, t):
        w.plate(p, n, g, tuple(K * z for z in size), t)
    t2 = GOLD if team != GOLD else RUBY; t3 = RUBY if team != RUBY else JADE
    w.part = "horse"
    rod([q(-74, 0), q(-30, -4), q(20, -2), q(70, 8)], 62, 72, 44, team, normal=UP)
    rod([q(74, 26), q(102, 74), q(112, 116)], 46, 36, 38, team, normal=f, taper=lambda t: 1.2 - 0.4 * t)
    rod([q(112, 122), q(150, 104), q(178, 84)], 34, 32, 30, team, normal=UP, taper=lambda t: 1.15 - 0.4 * t)
    for e in (-1, 1):
        plate(q(108, 148, 11 * e), f, UP, (11, 11, 24), team); plate(q(138, 118, 19 * e), s, UP, (13, 7, 13), t3)
        rod([q(62, -24, 20 * e), q(96 + 16 * e, -62, 20 * e), q(74 + 16 * e, -104, 20 * e)], 20, 20, 40, team, normal=s); rod([q(-66, -24, 20 * e), q(-88 - 16 * e, -70, 20 * e), q(-116 - 14 * e, -104, 20 * e)], 20, 20, 40, team, normal=s)
        plate(q(72 + 16 * e, -112, 20 * e), UP, f, (24, 16, 28), t2); plate(q(-118 - 14 * e, -112, 20 * e), UP, f, (24, 16, 28), t2)
    w.part = "mane and tail"
    for i in range(5):
        plate(q(60 + 11 * i, 58 + 20 * i), W.unit(-f + UP * 0.4), UP, (12, 26, 23), t2)
    rod([q(-84, 14), q(-124, 0), q(-136, -52)], 24, 22, 32, t2, normal=s)
    w.part = "saddle"
    plate(q(-10, 41), UP, f, (60, 12, 62), t3)
    for e in (-1, 1):
        plate(q(-10, 8, 38 * e), s, UP, (56, 9, 52), t3)



FL = -690.0
GLYPH = {"A": "01110100011000111111100011000110001", "B": "11110100011000111110100011000111110", "C": "01110100011000010000100001000101110", "D": "11110100011000110001100011000111110", "F": "11111100001000011110100001000010000", "G": "01110100011000010111100011000101110", "H": "10001100011000111111100011000110001", "I": "01110001000010000100001000010001110", "K": "10001100101010011000101001001010001", "L": "10000100001000010000100001000011111", "M": "10001110111010110101100011000110001", "N": "10001110011010110011100011000110001", "P": "11110100011000111110100001000010000", "R": "11110100011000111110101001001010001", "S": "01111100001000001110000010000111110", "T": "11111001000010000100001000010000100", "V": "10001100011000110001100010101000100", "X": "10001100010101000100010101000110001", "Y": "10001100010101000100001000010000100", "Z": "11111000010001000100010001000011111", "0": "01110100011000110001100011000101110", "1": "00100011000010000100001000010001110", "2": "01110100010000100110010001000011111", "3": "11110000010000101110000010000111110", "4": "00010001100101010010111110001000010", "5": "11111100001111000001000011000101110", "6": "01110100001000011110100011000101110", "7": "11111000010001000100010000100001000", "8": "01110100011000101110100011000101110", "9": "01110100011000101111000010000101110", "E": "11111100001000011110100001000011111", "Q": "01110100011000110001101011001001101", "U": "10001100011000110001100011000101110", "J": "00111000100001000010000101001001100", "W": "10001100011000110101101011010101010", "O": "01110100011000110001100011000101110", "!": "00100001000010000100001000000000100"}


def write_(w, text, c, n, up, size, thick, t):
    """a line of letters made of upright and level strokes; c is its middle, size is one dot"""
    n = W.unit(n); s = W.unit(np.cross(n, up)); up = np.cross(s, n); wide = 6 * len(text) - 1
    for q, ch in enumerate(text):
        g = GLYPH[ch]
        for row in range(7):
            col = 0
            while col < 5:
                if g[row * 5 + col] == "0":
                    col += 1; continue
                e = col
                while e < 5 and g[row * 5 + e] == "1":
                    e += 1
                w.plate(c + s * size * (q * 6 + (col + e - 1) / 2 - (wide - 1) / 2) + up * size * (3 - row), n, s, (size * 0.86, thick, size * (e - col) * 0.95), t); col = e

FL = -665.0


def bag(w):
    w.part = "bag of money"
    coat(w, lambda x, y, d: None if y > 1.05 else JADE if d[2] > 0 and math.hypot(x, y + 0.08) > 0.60 and math.hypot(x, y + 0.08) < 0.72 else GOLD, 1150, 492, size=(56, 16, 62), along=lambda d: d * d[1] - UP + 1e-3 * X)
    w.part = "big letter on the bag"
    for (x, y, L, a) in ((-0.14, -0.08, 1, "v"), (0.06, 0.20, 0, "h"), (0.02, -0.04, 2, "h")):
        for i in range(-4 if a == "v" else -2, 5 if a == "v" else 3 - (L == 2)):
            p, n = spot(Z, -x - (0.10 * i if a == "h" else 0), y + (0.075 * i if a == "v" else 0), 524); w.plate(p, n, UP if a == "v" else X, (62 if a == "v" else 56, 20, 36 if a == "v" else 50), RUBY)
    w.part = "neck of the bag"
    for k in range(22):
        g = math.tau * k / 22; o = on_(g, 0, 1); e = 1 if k % 2 else -1
        for i, (R, y, L) in enumerate(((235, 455, 64), (165, 508, 52), (180, 580, 56), (214, 632, 52))):
            sl = (-1.0, -0.5, 0.45, 0.8)[i]; w.plate(on_(g, y, R + 10 * e), W.unit(o - UP * sl + on_(g + 1.57, 0, 0.3 * e)), W.unit(UP + o * sl), (math.tau * R / 22 * 0.92, 14, L), GOLD)
    w.part = "rope round the neck"
    for q in range(3):
        w.ring(UP * (524 + 25 * q), UP, 196, 22, 20, 26, RUBY)
    for e in (-1, 1):
        w.rod([np.array([30.0 * e, 555, 216]), np.array([90.0 * e, 530, 262]), np.array([120.0 * e, 470, 330]), np.array([104.0 * e, 380, 400])], 20, 20, 40, RUBY, normal=Z)


def leg_at(y):
    """how far out a leg of the tower stands, and how thick it is, at a height"""
    Y = [-665, -480, -300, -100, 60, 220, 400, 540, 680, 800, 900, 1000]; return float(np.interp(y, Y, [590, 530, 490, 452, 432, 408, 344, 268, 172, 108, 72, 46])), float(np.interp(y, [-665, 0, 500, 1000], [138, 112, 78, 34]))


def tower(w):
    ys = [FL + 20, -540, -420, -300, -180, -60, 60, 180, 300, 410, 510, 600, 690, 780, 870, 960]
    for sx in (-1, 1):
        for sz in (-1, 1):
            for a, b in zip(ys, ys[1:]):
                (R, T), (S, V) = leg_at(a), leg_at(b); w.part = "leg of the tower"
                C = [np.array([sx * (R + T * p / 2), a, sz * (R + T * q / 2)]) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; D = [np.array([sx * (S + V * p / 2), b, sz * (S + V * q / 2)]) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                th = max(13, 25 - 0.011 * (a - FL)); out = W.unit(np.array([sx, 0, sz]))
                for i in range(4):
                    if np.linalg.norm(C[i]) < 1165 and np.linalg.norm(D[i]) < 1165:
                        w.rod([C[i], D[i]], th, th, 126, JADE, normal=out); j = (i + 1) % 4; w.part = "iron cross"
                        if np.linalg.norm(C[j]) < 1160 and np.linalg.norm(D[j]) < 1160:
                            for p, q, k in ((C[i], D[j], 0), (C[j], D[i], 1)):
                                m = (p + q) / 2; n = W.unit(np.cross(D[i] - C[i], C[j] - C[i])); w.plate(m + n * 6 * k, n, W.unit(q - p), (th * 0.62, 9, float(np.linalg.norm(q - p)) * 0.84), JADE)
                        w.part = "leg of the tower"
    for y, m, t in ((330.0, 13, RUBY), (735.0, 6, RUBY)):
        R, T = leg_at(y); H = R + T / 2 + 16; w.part = "floor of the tower"
        for i in range(m):
            u_ = -H + 2 * H * (i + 0.5) / m
            for e in (-1, 1):
                for q in range(2):
                    w.plate(np.array([u_, y + 34 * q, H * e]), Z, X, (30, 20 + 10 * q, 2 * H / m * 0.94), t if q else GOLD); w.plate(np.array([H * e, y + 34 * q, u_]), X, Z, (30, 20 + 10 * q, 2 * H / m * 0.94), t if q else GOLD)
    w.part = "arch"
    for e in (-1, 1):
        for i in range(17):
            g = math.pi * (i + 0.5) / 17; R = 405; p = np.array([R * math.cos(g), -330 + 400 * math.sin(g), 0]); d = W.unit(np.array([-R * math.sin(g), 420 * math.cos(g), 0]))
            for q in range(2):
                w.plate(p + Z * 600 * e + np.cross(Z, d) * -30 * q, Z, d, (18, 18, 82), GOLD if q else JADE); w.plate(np.array([600.0 * e, 0, 0]) + np.array([0, p[1], p[0]]) + np.array([0, np.cross(Z, d)[1], np.cross(Z, d)[0]]) * -30 * q, X, np.array([0, d[1], d[0]]), (18, 18, 82), GOLD if q else JADE)
    w.part = "lift"
    for sx, y in ((-1, -330.0), (1, -470.0)):
        R, T = leg_at(y); c = np.array([sx * R, y, R])
        for e in (-1, 1):
            w.plate(c + X * 44 * e, X, UP, (84, 12, 84), GOLD); w.plate(c + UP * 46 * e, UP, X, (92, 12, 96), RUBY)
        ball(w, c + UP * 14, 20, UP, W.BLUE, 14, 8)
    w.part = "very top"
    w.ring(UP * 1010, UP, 46, 34, 16, 10, GOLD); w.rod([UP * 1040, UP * 1150], 14, 14, 36, RUBY, normal=X)


def chaps(w):
    w.part = "man who is going away on his toes"
    p, f, u, s = man(w, np.array([-150.0, FL + 6, 770.0]), W.unit(np.array([-0.85, 0, 0.5])), RUBY, 0.98, GOLD, ((0.5, -0.4), (0.4, -0.6)), W.BLUE)
    w.plate(p(4, 338, 0), u, f, (104, 10, 112), W.BLUE)
    for q in range(3):
        w.ring(p(2, 358 + 30 * q, 0), u, 34 + 2 * q, 29, 12, 10, W.BLUE if q else GOLD)
    w.rod([p(66, 180, -52), p(108, 10, -56)], 9, 9, 42, GOLD, normal=s); w.part = "suitcase"; c = p(40, 92, 78); pan(w, c, s, f, 124, 92, GOLD, s=66, thick=34); w.ring(c + u * 58, s, 18, 9, 9, 8, RUBY)
    for e in (-1, 1):
        w.plate(p(56, 292, 12 * e), f, W.unit(s + u * 0.5 * e), (10, 9, 26), RUBY)
    w.part = "man in a round hat"
    for i, (x, z, dx, dz, k, hands, t) in enumerate(((-405.0, 610.0, -0.8, 0.0, 0.80, ((0.9, 0.9), (0.5, 1.0)), GOLD), (385.0, 700.0, 0.7, 0.5, 0.82, ((0.9, 0.2), (0.9, 0.5)), W.BLUE), (240.0, 610.0, 0.9, 0.1, 0.78, ((0.6, 1.2), (0.3, -0.4)), RUBY), (60.0, 660.0, -0.1, 1.0, 0.80, ((0.3, 1.6), (0.3, -0.5)), GOLD), (-520.0, 760.0, -0.6, -0.4, 0.80, ((0.9, 0.4), (0.9, 0.4)), W.BLUE), (520.0, 520.0, 0.5, 0.6, 0.76, ((0.4, 1.0), (0.9, 0.5)), RUBY))):
        p, f, u, s = man(w, np.array([x, FL + 6, z]), W.unit(np.array([dx, 0, dz])), t, k, GOLD if t != GOLD else JADE, hands, RUBY if t != RUBY else GOLD); w.plate(p(2, 326 * k, 0), u, f, (96 * k, 9, 104 * k), W.BLUE); ball(w, p(2, 336 * k, 0), 38 * k, u, W.BLUE, 20, 10, skip=lambda d: float(d @ u) < 0.05)
        if i == 0:
            w.part = "hammer"; w.rod([p(94, 290, -40), p(128, 372, -40)], 10, 10, 30, GOLD, normal=f); w.plate(p(130, 380, -40), u, f, (24, 24, 58), RUBY)
        elif i == 1:
            w.part = "tape measure"
            for j in range(9):
                w.plate(p(100 + 20 * j, 210 - 14 * math.sin(0.35 * j), 0), u, f, (14, 5, 19), GOLD if j % 2 else RUBY)
        elif i == 2:
            w.part = "magnet"
            for j in range(9):
                g = -0.25 + (math.pi + 0.5) * j / 8; w.plate(p(96, 340, 0) + (f * math.cos(g) * 40 - u * math.sin(g) * 40), W.unit(f * math.cos(g) - u * math.sin(g)), W.unit(-f * math.sin(g) - u * math.cos(g)), (17, 20, 18), RUBY if 0 < j < 8 else W.BLUE)
        w.part = "man in a round hat"
    w.part = "policeman who is looking at a pigeon"
    p, f, u, s = man(w, np.array([690.0, FL + 6, 330.0]), W.unit(np.array([-0.4, 0, 0.9])), JADE, 0.86, GOLD, ((0.2, -0.6), (0.2, -0.6)), JADE)
    for q in range(2):
        w.ring(p(2, 288 + 24 * q, 0), u, 40, 24, 11, 10, RUBY if q else JADE)
    w.part = "pigeon"
    for x, z in ((620.0, 440.0), (560.0, 400.0), (-640.0, 330.0), (-20.0, 860.0), (-590.0, 300.0)):
        c = np.array([x, FL + 26, z]); f = on_(x, 0, 1); ball(w, c, 19, UP, W.BLUE, 15, 7); ball(w, c + f * 18 + UP * 22, 10, UP, JADE, 9, 6); w.plate(c - f * 28, UP, f, (18, 7, 30), W.BLUE); w.plate(c + f * 30 + UP * 20, UP, f, (6, 6, 11), GOLD)
    w.part = "painter on a plank"
    c = np.array([-590.0, -150, 610.0]); w.plate(c, UP, X, (44, 10, 200), GOLD)
    for e in (-1, 1):
        w.rod([c + X * 92 * e, c + X * 84 * e + UP * 300], 7, 7, 46, W.BLUE, normal=Z)
    p, f, u, s = man(w, c + UP * 8 - X * 20, W.unit(np.array([0.6, 0, -0.6])), W.BLUE, 0.66, GOLD, ((0.9, 1.2), (0.3, -0.4)), JADE); w.ring(c + X * 66 + UP * 28, UP, 20, 36, 8, 8, RUBY); w.plate(p(94, 262, -30), f, u, (26, 9, 34), RUBY)


def cart(w):
    w.part = "horse"; c = np.array([720.0, FL, 40.0]); f = W.unit(np.array([0.1, 0, 1.0])); s = np.cross(UP, f)
    for a in (-1, 1):
        for b in (-1, 1):
            w.rod([c + f * 72 * a + s * 24 * b + UP * 6, c + f * 66 * a + s * 22 * b + UP * 100], 22, 24, 48, GOLD, normal=f)
    for i in range(5):
        for e in (-1, 1):
            w.plate(c + f * (-76 + 38 * i) + s * 20 * e + UP * (134 + 3 * abs(i - 2)), W.unit(s * e + UP * 0.35), f, (72, 32, 36), GOLD)
    w.rod([c + f * 88 + UP * 150, c + f * 128 + UP * 226], 44, 34, 40, GOLD, normal=s); w.plate(c + f * 156 + UP * 226, W.unit(UP + f * 0.5), W.unit(f - UP * 0.5), (34, 34, 76), GOLD); w.plate(c + f * 122 + UP * 256, W.unit(UP - f * 0.2), f, (74, 9, 60), RUBY)
    w.part = "cart that has come for the tower"; q = c - f * 260
    for i in range(4):
        w.plate(q + f * (-96 + 64 * i) + UP * 92, UP, s, (60, 14, 150), RUBY)
    for e in (-1, 1):
        w.ring(q + s * 88 * e + UP * 64, s, 58, 16, 13, 14, JADE); w.rod([q + s * 50 * e + f * 120 + UP * 96, q + s * 40 * e + f * 330 + UP * 118], 11, 11, 50, RUBY, normal=UP)
        for i in range(2):
            w.plate(q + s * (88 + 0.1 * i) * e + UP * 64, s, W.unit(UP * math.cos(1.57 * i) + f * math.sin(1.57 * i)), (10, 7 + 5 * i, 96), JADE)
    w.part = "label on a string"; c = np.array([610.0, 250.0, 540.0]); n = W.unit(np.array([-0.15, 0, 1])); s = np.cross(UP, n)
    pan(w, c, n, UP, 124, 330, GOLD, s=70, thick=12); write_(w, "SOLD", c + n * 14, n, UP, 11.5, 12, RUBY); w.rod([c + X * 172 + UP * 10, np.array([770.0, 330, 400.0]), np.array([600.0, 420, 400.0])], 7, 7, 40, W.BLUE, normal=Z)


def paris(w):
    r = np.random.default_rng(1925); n = 26
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        if math.sin(a) > 0.80:
            continue
        o = on_(a, 0, 1); s = on_(a + 1.5708, 0, 1); H = 300 + 60 * (k % 3) + r.uniform(-20, 20); wd = math.tau * 936 / n; c = on_(a, FL + 8, 926); w.part = "tall grey house"
        for j in range(3):
            for i in range(3):
                w.plate(c + UP * H * (j + 0.5) / 3 + s * wd * (i - 1) / 3, o, UP, (wd / 3 * 0.94, 14, H / 3 * 0.94), W.BLUE)
                if i != 1 or j:
                    w.part = "window"; w.plate(c + UP * H * (j + 0.5) / 3 + s * wd * (i - 1) / 3 - o * 13, o, UP, (22, 9, 44), GOLD if r.uniform() < 0.6 else JADE); w.part = "tall grey house"
        w.part = "grey roof"
        for j in range(2):
            w.plate(c + UP * (H + 28 + 46 * j) + o * (14 + 30 * j), W.unit(UP * (0.45 + 0.9 * j) - o), s, (52, 12, wd * 0.95), RUBY)
        w.part = "chimney pot"
        for i in range(3):
            w.ring(c + UP * (H + 118) + s * (-34 + 26 * i) + o * 40, UP, 9, 34, 6, 6, GOLD)
    w.part = "tree cut square"
    for k in range(12):
        a = math.pi * 0.72 + (math.pi * 1.56) * k / 11; c = on_(a, FL, 800)
        if abs(c[0]) > 620 and c[2] > -260:
            continue
        w.plate(c + UP * 40, on_(a, 0, 1), UP, (17, 17, 74), GOLD)
        for i in range(2):
            for j in range(2):
                w.plate(c + UP * (108 + 62 * j) + on_(a + 1.57, 0, 34 * (2 * i - 1)), on_(a, 0, 1), UP, (62, 100, 58), JADE)
    w.part = "gravel"
    for i in range(-8, 9):
        for j in range(-8, 9):
            x, z = 108.0 * i, 108.0 * j
            if x * x + z * z < 900 ** 2:
                w.plate(np.array([x, FL - 16, z]), UP, Z, (104, 16, 104), W.BLUE)


def build(w):
    bag(w)
    tower(w)
    chaps(w)
    cart(w)
    paris(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bag of money", "big letter on the bag", "neck of the bag", "rope round the neck", "leg of the tower", "iron cross", "floor of the tower", "arch", "lift", "very top", "man who is going away on his toes", "suitcase", "man in a round hat", "hammer", "tape measure", "magnet", "policeman who is looking at a pigeon", "pigeon", "painter on a plank", "horse", "cart that has come for the tower", "label on a string", "tall grey house", "window", "grey roof", "chimney pot", "tree cut square", "gravel")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Post", "membrane": "Buildingsite", "cytoplasm": ("Goingup", "streams"), "sky": "Lunchbreak"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 1.0},
    {"species": "GlowThreads", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "CaveFlower", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Starling", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
