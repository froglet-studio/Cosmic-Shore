"""The long gallery, room fourteen, at about ten past three in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "cometolook"
SEED = 5583
NAME = "The Paintings Have Come to Look at Him"
DESCRIPTION = "His name is Mr Pocock, and he has been looking after them for thirty-one years. He sits on the chair by the rope. Every night he goes round with the torch and has a good look at each of them, and says something nice, and then he sits down for a minute. The core is the big one at the end, with the sea in it. He is a very sound sleeper. When he starts to snore, they lean out. The lady with the fan has got her elbows on the frame. The horse has come out as far as the neck. The king has asked to have him moved a bit to the left. The sailors have let a ladder down, so as to see the back. They all agree that he is very well done. The hands are wonderful. There is some doubt about who he is by. They think that he is quite early. Somebody has made a little card for him, and stood it on the floor."
ORIGIN = {
    "maker": "the people in room fourteen",
    "today": "who think that he is quite early",
    "needs": "a round painting of the sea with a ship, a sun and a wide gold frame, a rope ladder with two sailors, frames in gold down both walls, a lady with a fan, a king with a crown, a horse, a girl with plaits and a man with a ruff who lean out of them, a guard asleep on a chair with a cap, a torch and a small card, a rope on brass posts, lamps over the frames and a floor in a pattern",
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
GROUND = -590.0


def sea_piece(w):
    F = lambda x, y, r=498.0: np.array([x, y, math.sqrt(max(1.0, r * r - x * x - y * y))])
    w.part = "frame of the sea"
    for r, t, hh, wd, n in ((506, GOLD, 90, 34, 40), (556, RUBY, 60, 38, 40), (604, GOLD, 90, 34, 44)):
        w.ring(Z * 30, Z, r, hh, wd, n, t)
    w.part = "ship on the sea"; w.rod([F(x, -20 - 14 * math.cos(x * 0.012), 512) for x in (-150, -90, -30, 30, 90, 150)], 46, 18, 58, GOLD, normal=Z)
    for x, h0 in ((-80, 150), (30, 200), (120, 130)):
        w.rod([F(x, y, 512) for y in (20, 70, 120, h0 + 30)], 11, 13, 56, GOLD, normal=Z)
        for m in range(int(h0 / 52)):
            w.plate(F(x + 4, 52 + 52 * m, 524), Z, UP, (88 - 14 * m, 11, 45), W.BLUE)
    w.part = "sun on the sea"; c = F(230, 230, 504); w.ring(c, c / 504, 34, 14, 34, 12, GOLD); w.ring(c, c / 504, 70, 12, 14, 16, GOLD); w.part = "painted sea"
    for m in range(16):
        y = -440 + 55 * m; half = math.sqrt(max(0, 484 ** 2 - y * y)); n = max(3, int(2 * half / 78))
        for q in range(n):
            x = -half + 2 * half * (q + 0.5) / n; yy = y + (9 * math.sin(x * 0.03 + m) if m < 9 else 0); p = F(x, yy, 488)
            if x * x + yy * yy < 470 ** 2:
                w.plate(p, p / np.linalg.norm(p), UP, (2 * half / n - 5, 13, 49), (JADE if (m + (q // 2)) % 3 else W.BLUE) if m < 9 else RUBY)


def leaner(w, h, f, k, coat, low=3):
    """Somebody who leans out of a frame; h is the middle of the head."""
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.ring(h + (f * 46 + s * 18 * e + u * 8) * k, f, 13 * k, 11, 10, 9, W.BLUE); w.plate(h + (f * 50 + s * 18 * e + u * 4) * k, f, u, (9, 8, 10), RUBY)
    w.plate(h + (f * 48 - u * 21) * k, f, s, (10, 9, 25 * k), RUBY); orb(w, h, 45 * k, 18, GOLD, 10)
    for m in range(low):
        w.ring(h - UP * (62 + 34 * m) * k - f * 16 * m * k, UP, (46, 62, 66, 68)[m] * k, 32 * k, 16, 13, coat if m else W.BLUE)
    return f, s, u


def frame_(w, c, a, b, t):
    """A frame on a side wall, half as wide as a and half as high as b."""
    e = 1 if c[0] > 0 else -1; w.part = "gold frame"
    for v in (-1, 1):
        for q in range(4):
            w.plate(c + UP * b * v + Z * (a * (q - 1.5) / 2), X, Z, (40, 34, a / 2 - 6), t)
            w.plate(c + Z * a * v + UP * (b * (q - 1.5) / 2 * 0.86), X, UP, (40, 34, b / 2 * 0.86 - 6), t)
        w.plate(c + UP * b * v + Z * a * 1.0 * v, X, UP, (54, 44, 54), RUBY if t != RUBY else GOLD); w.plate(c + UP * b * v - Z * a * 1.0 * v, X, UP, (54, 44, 54), RUBY if t != RUBY else GOLD)
    w.part = "back of a painting"
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            w.plate(c + X * 30 * e + Z * i * a * 0.62 + UP * j * b * 0.62, X, UP, (a * 0.58, 10, b * 0.58), JADE if (i + j) % 2 else W.BLUE)
    w.part = "lamp over a frame"; w.rod([c + UP * (b + 40) - X * 6 * e, c + UP * (b + 66) - X * 40 * e], 10, 10, 34, GOLD, normal=Z); w.rod([c + UP * (b + 62) - X * 60 * e + Z * v for v in (-50, 0, 50)], 20, 20, 48, W.BLUE, normal=UP)


def gallery(w):
    G = np.array([-150.0, -330, 760])
    A = [(850.0, 40.0, 300.0, 128, 180), (900.0, 40.0, -70.0, 128, 180), (860.0, 40.0, -420.0, 120, 180), (-850.0, 40.0, 300.0, 128, 180), (-900.0, 40.0, -70.0, 128, 180), (-860.0, 40.0, -420.0, 120, 180)]
    h = np.array([640.0, 20.0, 390.0]); f, s, u = leaner(w, h, G - h, 1.35, RUBY); w.part = "hair of the lady"; orb(w, h + UP * 84 - f * 14, 46, 17, W.BLUE, 11); w.ring(h + UP * 48 - f * 10, UP, 52, 22, 16, 13, W.BLUE); w.part = "fan"; g = h - UP * 60 + f * 90 + s * 60
    for q in range(7):
        a = 0.36 * (q - 3); d = UP * math.cos(a) + s * math.sin(a); w.plate(g + d * 52, f, d, (24, 9, 80), GOLD if q % 2 else JADE)
    h = np.array([-640.0, 40.0, 390.0]); f, s, u = leaner(w, h, G - h, 1.35, JADE); w.part = "crown"
    for q in range(8):
        a = 2 * math.pi * q / 8; d = np.array([math.cos(a), 0, math.sin(a)]); w.plate(h + UP * 66 + d * 48, d, UP, (36, 12, 34), GOLD); w.plate(h + UP * 98 + d * 48, d, UP, (14, 12, 26), RUBY)
    w.part = "beard of the king"
    for q in range(5):
        w.rod([h + f * 44 - u * 36 + s * (18 * q - 36), h + f * 50 - u * (84 - 5 * abs(q - 2)) + s * (12 * q - 24)], 17, 14, 48, W.BLUE, normal=f)
    h = np.array([700.0, 110.0, 20.0]); d = W.unit(np.array([-0.62, -0.25, 0.75])); s = W.unit(np.cross(UP, d)); w.part = "horse in a frame"; w.rod([h + X * 90 - UP * 130, h + X * 60 - UP * 50, h], 92, 72, 66, JADE, normal=Z); w.rod([h + d * 20 + UP * 10, h + d * 74 - UP * 8, h + d * 128 - UP * 32], 78, 66, 58, JADE, normal=s, taper=lambda t: 1.1 - 0.4 * t)
    for e in (-1, 1):
        w.plate(h + UP * 66 + s * 24 * e, d, UP, (20, 13, 44), JADE); w.ring(h + d * 62 + s * 42 * e + UP * 14, s, 12, 12, 10, 8, W.BLUE)
    for q in range(5):
        w.plate(h + UP * (50 - 34 * q) + X * (44 + 9 * q), s, UP, (30, 18, 32), RUBY)
    h = np.array([-720.0, 70.0, 20.0]); f, s, u = leaner(w, h, G - h, 1.35, GOLD); w.part = "ruff"; w.ring(h - UP * 66, UP, 100, 18, 48, 18, W.BLUE); w.part = "hat with a feather"; w.ring(h + UP * 48, UP, 74, 12, 36, 14, RUBY); w.ring(h + UP * 72, UP, 44, 38, 16, 11, RUBY); w.rod([h + UP * 84 + s * 40, h + UP * 130 + s * 66, h + UP * 136 + s * 116], 22, 11, 48, W.BLUE, normal=f)
    for c in A:
        frame_(w, np.array(c[:3]), c[3], c[4], GOLD)
    w.part = "rope ladder"
    for e in (-1, 1):
        w.rod([np.array([210.0 + 34 * e, y, 515.0 + 0.12 * (-250 - y)]) for y in (-255, -330, -405, -480, -555)], 9, 9, 72, W.BLUE, normal=Z)
    for m in range(6):
        w.plate(np.array([210.0, -270 - 54.0 * m, 519 + 6.5 * m]), UP, X, (15, 11, 56), GOLD)
    w.part = "sailor"
    for c, t in ((np.array([210.0, -290.0, 580.0]), JADE), (np.array([330.0, -400.0, 640.0]), RUBY)):
        f, s, u = leaner(w, c, G - c, 0.8, t, 4); w.part = "hat of a sailor"; w.ring(c + UP * 40, UP, 42, 20, 16, 11, W.BLUE); w.plate(c + UP * 54, UP, X, (46, 11, 46), W.BLUE); w.part = "sailor"
        if c[1] < -350:
            for e in (-1, 1):
                w.rod([c - UP * (160 + 26 * q) + s * 18 * e for q in range(2)], 20, 20, 26, W.BLUE, normal=f)
    w.part = "guard asleep"; h = np.array([-300.0, -270.0, 640.0]); f = W.unit(np.array([0.30, 0.32, 0.92])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.rod([h + f * 46 + s * (18 * e - 12) + u * 4, h + f * 48 + s * 18 * e - u * 2, h + f * 46 + s * (18 * e + 12) + u * 4], 7, 9, 13, RUBY, normal=f)
        w.rod([h + f * 54 + s * 6 * e - u * 18, h + f * 50 + s * 32 * e - u * 22], 13, 11, 28, W.BLUE, normal=f)
    orb(w, h, 46, 18, GOLD, 10); w.part = "cap of the guard"; k = h + u * 54 - f * 12; w.ring(k, u, 54, 26, 20, 14, W.BLUE); w.plate(k + u * 18, u, s, (60, 13, 60), W.BLUE); w.plate(k + f * 76 - u * 10, u, s, (30, 9, 76), GOLD); w.part = "guard asleep"
    for m in range(5):
        w.ring(h - UP * (66 + 36 * m) - f * 10, UP, (46, 62, 68, 70, 66)[m], 33, 17, 14, RUBY)
        w.ring(h - UP * (76 + 34 * m) + f * 66, f, 7, 8, 7, 6, GOLD)
    b = h - UP * 214
    for e in (-1, 1):
        w.rod([b + s * 34 * e + f * 40, b + s * 38 * e + f * 124], 42, 38, 76, JADE, normal=UP); w.rod([b + s * 38 * e + f * 142 - UP * 20, b + s * 38 * e + f * 146 - UP * 88], 36, 34, 64, JADE, normal=f)
    w.part = "chair of the guard"
    for q in (-1, 0, 1):
        w.rod([b - f * 86 + s * 44 * q + UP * y for y in (0, 80, 160)], 22, 16, 76, GOLD, normal=f)
    w.part = "torch"; t = b + f * 60 + UP * 40 + s * 10; w.rod([t, t + W.unit(s + f * 0.3) * 60], 22, 22, 56, W.BLUE, normal=UP); w.ring(t + W.unit(s + f * 0.3) * 84, W.unit(s + f * 0.3), 20, 22, 12, 9, GOLD); w.part = "small card"; c = np.array([-90.0, -520.0, 740.0]); n = W.unit(np.array([0.1, 0.5, 0.86])); w.plate(c, n, UP, (110, 10, 76), W.BLUE)
    for v, L in ((20, 76), (0, 60), (-18, 70)):
        w.plate(c + n * 12 + UP * v, n, X, (8, 7, L), RUBY)
    w.part = "rope on brass posts"
    for e in (-1, 1):
        P = [np.array([(520.0 + 40 * q) * e, GROUND, 480.0 - 230 * q]) for q in range(4)]
        for p in P:
            w.rod([p + UP * y for y in (20, 80, 140)], 16, 16, 58, GOLD, normal=Z); w.ring(p + UP * 184, UP, 14, 18, 14, 7, GOLD)
        for a, b2 in zip(P[:-1], P[1:]):
            w.rod([a + (b2 - a) * v + UP * (170 - 200 * v * (1 - v)) for v in np.linspace(0.08, 0.92, 7)], 15, 15, 40, RUBY, normal=X)
    w.part = "wall of the gallery"
    for e in (-1, 1):
        for j in range(9):
            for m in (0, 1, 2, 6, 7):
                p = np.array([948.0 * e, -520 + 118.0 * m, 400.0 - 118 * j])
                if np.linalg.norm(p) < 1062:
                    w.plate(p, X, UP, (112, 12, 112), RUBY if m != 2 else GOLD)
    w.part = "floor in a pattern"
    for i in range(-8, 9):
        for j in range(13):
            p = np.array([i * 118.0, GROUND, 800.0 - 118 * j])
            if np.linalg.norm(p) < 1052:
                w.plate(p, UP, X if (i + j) % 2 else Z, (112, 14, 112), W.BLUE if (i + j) % 2 else JADE)


def build(w):
    sea_piece(w)
    gallery(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "frame of the sea", "ship on the sea", "sun on the sea", "painted sea", "gold frame", "back of a painting", "lamp over a frame", "hair of the lady", "fan", "crown", "beard of the king", "horse in a frame", "ruff", "hat with a feather", "rope ladder", "sailor", "hat of a sailor", "guard asleep", "cap of the guard", "chair of the guard", "torch", "small card", "rope on brass posts", "wall of the gallery", "floor in a pattern")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Thecoral", "membrane": "Mindthewetink", "cytoplasm": ("Shaving", "even"), "sky": "Vigil"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
