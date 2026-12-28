"""A dinner for nine, in a very old house, with the wall cut away so that you can see both sides."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "halfinthekitchen"
SEED = 5603
NAME = "The Other Half Is in the Kitchen"
DESCRIPTION = "There has always been a moose on the wall of the dining room. Uncle Rupert says that he got it in Norway. He did not get it. It walked in from the garden in nineteen fifty one, to see what the smell was, and it has been standing there ever since because the dinners are good. The core is the clock, which is in the wall as well, and has half a face for the dining room and half a face for the kitchen. The kitchen half is ten minutes ahead. In the dining room they are on the soup. They have put a napkin round its neck, and Aunt Constance has just asked it whether it hunts. In the kitchen there is the rest of it. The cook has hung the tea towels along its back, where they dry in no time, and the kitchen maid gives it a carrot whenever she goes by, which is at the wrong end, and it is always very surprised. Tonight there is a new footman. He has gone in with the potatoes, and come out with the potatoes, and gone in again."
ORIGIN = {
    "maker": "the moose",
    "today": "who walked in to see what the smell was",
    "needs": "a clock with two halves, a wall seen from its edge, a moose with wide antlers and a napkin, the back half of the moose with tea towels on it, a long table with candles and soup plates, guests, a footman with a dish, a cook in a tall hat with a ladle, a kitchen maid with a carrot, a stove with pots, pans on hooks, a dining room floor and a kitchen floor",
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


def look(w, h, f, k, skin, eye_t, mouth="smile", nose=True):
    """A head at h that faces f: eyes, nose and mouth first, then the ball. Gives its three directions."""
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for e in (-1, 1):
        w.ring(h + (f * 46 + s * 18 * e + u * 9) * k, f, 15.5 * k, 10, 9 * k, 11, eye_t); w.plate(h + (f * 46 + s * 18 * e + u * 9) * k, f, u, (12.5 * k, 8, 12.5 * k), W.BLUE)
    if nose:
        w.plate(h + (f * 59 - u * 6) * k, f, u, (17 * k, 14, 14 * k), skin)
    if mouth == "smile":
        for q in (-1, 0, 1):
            w.plate(h + (f * 47 + s * 13 * q - u * (28 - 6 * abs(q))) * k, f, W.unit(s + u * 0.4 * q), (8, 9, 12 * k), RUBY if skin != RUBY else JADE)
    elif mouth == "o":
        w.ring(h + (f * 47 - u * 26) * k, f, 10 * k, 9, 8, 8, RUBY if skin != RUBY else JADE)
    else:
        w.plate(h + (f * 47 - u * 26) * k, f, s, (8, 9, 24 * k), RUBY if skin != RUBY else JADE)
    orb(w, h, 41 * k, 18, skin, 10); return f, s, u


def coat(w, h, k, n, t, radii=(44, 60, 64, 66, 70, 74, 78, 82), neck=None):
    for m in range(n):
        w.ring(h - UP * (62 + 35 * m) * k, UP, radii[min(m, len(radii) - 1)] * k, 32 * k, 17, 14, (neck if neck is not None else t) if m == 0 else t)


def arm(w, h, s, e, f, k, elbow, hand, t):
    """Elbow and hand are (along s times e, up, forwards) from the middle of the head."""
    P = [h + (s * v[0] * e + UP * v[1] + f * v[2]) * k for v in ((62, -86, 0), elbow, hand)]; w.rod(P, 26 * k, 24, 48 * k, t, normal=f); return P[-1]


def brim(w, h, u, f, k, t, band, r=66, back=8, tall=2):
    w.ring(h + (u * 38 - f * back) * k, u, r * k, 11, 30 * k, 15, t)
    for m in range(tall):
        w.ring(h + (u * (60 + 32 * m) - f * back) * k, u, 41 * k, 30 * k, 14, 12, band if m == 0 else t)
    w.plate(h + (u * (48 + 32 * tall) - f * back) * k, u, f, (56 * k, 11, 56 * k), t)


def clock(w):
    w.part = "hand of the clock"
    for a, L, k in ((0.62, 330, 40), (-1.05, 400, 30)):
        d = np.array([math.sin(a), math.cos(a), 0]); n = int(L / 66)
        for m in range(n):
            w.plate(d * (70 + 66 * m) + Z * 560, Z, d, (k - 3 * m, 16, 62), RUBY)
    w.ring(Z * 560, Z, 38, 20, 34, 12, RUBY); w.part = "hour of the clock"
    for q in range(12):
        a = q * math.pi / 6; d = np.array([math.sin(a), math.cos(a), 0]); w.plate(d * 404 + Z * 512, Z, d, (36 if q % 3 else 60, 16, 80), RUBY)
    w.part = "rim of the clock"
    w.ring(Z * 330, Z, 520, 110, 34, 50, GOLD, )
    w.part = "face of the clock"
    for m in range(8):
        r = 36 + 58 * m; n = max(6, int(2 * math.pi * r / 62) // 2 * 2)
        for q in range(n):
            a = 2 * math.pi * (q + 0.5) / n; d = np.array([math.sin(a), math.cos(a), 0]); w.plate(d * r + Z * 484, Z, d, (2 * math.pi * r / n - 4, 14, 54), W.BLUE if d[0] > 0 else JADE)
    w.part = "back of the clock"
    for q in range(190):
        y = 1 - 2 * (q + 0.5) / 190; a = q * 2.399963; h = math.sqrt(1 - y * y); d = np.array([math.cos(a) * h, y, math.sin(a) * h])
        if d[2] < 0.55:
            w.plate(d * 484, d, UP, (90, 14, 90), (W.BLUE, GOLD)[q % 2] if d[0] > 0 else (JADE, RUBY)[q % 2])


def hoof(w, x, z, y):
    for m in range(4):
        w.ring(np.array([x, y - 50 - 48 * m, z]), UP, (38, 30, 25, 24)[m], 45, 16, 10, RUBY)
    w.ring(np.array([x, GROUND + 28, z]), UP, 31, 34, 20, 10, GOLD)


def moose(w):
    w.part = "face of the moose"; h = np.array([270.0, -160.0, 660.0]); f = W.unit(np.array([0.20, 0.36, 0.90])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); orb(w, h, 66, 26, RUBY, 14)
    for e in (-1, 1):
        w.ring(h + s * 34 * e + u * 26 + f * 62, W.unit(f + s * 0.25 * e), 17, 14, 13, 9, W.BLUE); w.plate(h + s * 35 * e + u * 26 + f * 70, f, u, (15, 12, 17), JADE)
        for m in range(3):
            w.plate(h + s * (78 + 26 * m) * e + u * (14 + 8 * m) + f * 14, W.unit(f + u * 0.4), s, (40 - 9 * m, 13, 25), RUBY)
    w.part = "nose of the moose"; g = W.unit(f * 0.90 - u * 0.42)
    for m in range(3):
        w.ring(h - u * 28 + f * 34 + g * (24 + 30 * m), g, (46, 50, 56, 52)[m], 28, 17, 14, GOLD)
    c = h - u * 28 + f * 34 + g * 108; orb(w, c - g * 14, 42, 12, GOLD, 12)
    for e in (-1, 1):
        w.plate(c + g * 30 + s * 20 * e + u * 8, g, u, (13, 12, 20), JADE)
    w.part = "antler"
    for e in (-1, 1):
        b = h + u * 58 + s * 40 * e - f * 10; w.rod([b, b + s * 60 * e + u * 26, b + s * 112 * e + u * 52], 30, 26, 58, GOLD, normal=f); p = b + s * 172 * e + u * 92
        for i in range(-1, 2):
            for j in range(-1, 2):
                w.plate(p + s * 44 * i + u * 44 * j + f * 10 * abs(i), f, u, (41, 17, 41), GOLD)
        for q in range(7):
            a = -0.55 + 0.40 * q; d = s * e * math.cos(a) + u * math.sin(a)
            for m in range(2):
                w.plate(p + d * (88 + 34 * m), f, d, (25 - 10 * m, 15, 33), GOLD)
    w.part = "napkin of the moose"
    for q in range(-3, 4):
        a = 0.40 * q; o = f * math.cos(a) + s * math.sin(a)
        for m in range(2):
            w.plate(h - UP * (118 + 50 * m) + o * (74 + 16 * m) - f * 30, W.unit(o + UP * 0.35), UP, (36 + 4 * m, 11, 48), W.BLUE)
    w.part = "neck of the moose"
    for m in range(5):
        t = m / 4.0; w.ring(np.array([228.0 - 58 * m, -230.0 - 28 * m, 610.0 - 6 * m]), W.unit(np.array([1.0, 0.42, 0.1])), 74 + 9 * m, 54, 18, 16, RUBY)
    w.part = "back half of the moose"
    for m in range(8):
        w.ring(np.array([-92.0 - 62 * m, -330.0, 584.0 - 6 * m]), X, (112, 116, 116, 112, 110, 112, 108, 82)[m], 59, 18, 18, RUBY)
    w.plate(np.array([-566.0, -330.0, 540.0]), -X, UP, (110, 14, 110), RUBY); w.rod([np.array([-574.0, -268.0, 540.0]), np.array([-604.0, -290.0, 545.0]), np.array([-612.0, -340.0, 550.0])], 18, 16, 36, GOLD, normal=Z)
    for x, z in ((-150.0, 640.0), (-190.0, 530.0), (-450.0, 625.0), (-490.0, 505.0)):
        hoof(w, x, z, -390.0)
    w.part = "tea towel"
    for q in range(4):
        x = -168.0 - 98 * q; t = (W.BLUE, JADE, GOLD, W.BLUE)[q]
        for m in range(4):
            a = -0.35 + 0.42 * m; o = UP * math.cos(a) + Z * math.sin(a); w.plate(np.array([x, -330.0, 575.0]) + o * 134, o, X, (52, 9, 78), t if m % 2 == 0 else (GOLD if t == W.BLUE else W.BLUE))


def house(w):
    w.part = "edge of the wall"
    for y in range(-6, 10):
        for j in range(18):
            p = np.array([0.0, GROUND + 604 + 96 * y - 14, 700.0 - 96 * j])
            if 522 < np.linalg.norm(p) < 1040 and not (p[1] < -200 and p[2] > 430 and p[1] > -480):
                w.plate(p, X, UP, (92, 40, 92), (W.BLUE, RUBY)[(y + j) % 2] if p[1] > 0 else (GOLD, W.BLUE)[(y + j) % 2])
    w.part = "table cloth"
    for j in range(9):
        z = 430.0 - 104 * j
        for i in range(2):
            p = np.array([600.0 + 86 * i, -385.0, z])
            if np.linalg.norm(p) > 490: w.plate(p, UP, Z, (83, 14, 100), W.BLUE)
        w.plate(np.array([554.0, -424.0, z]), -X, Z, (62, 10, 100), W.BLUE if j % 2 else GOLD)
    w.part = "soup plate"
    for j in range(7):
        w.ring(np.array([612.0 + 60 * (j % 2), -368.0, 380.0 - 118 * j]), UP, 30, 10, 14, 10, JADE)
    w.part = "candle"
    for j in range(4):
        c = np.array([650.0, -366.0, 330.0 - 236 * j])
        for m in range(3):
            w.ring(c + UP * (14 + 30 * m), UP, 13, 28, 10, 7, GOLD if m else JADE)
        w.plate(c + UP * 108, Z, UP, (18, 16, 36), RUBY)
    for q, (x, z, t, sk, sm, hat) in enumerate(((800.0, 330.0, JADE, GOLD, "smile", 1), (850.0, 110.0, GOLD, W.BLUE, "o", 0), (850.0, -110.0, RUBY, GOLD, "smile", 1), (830.0, -330.0, JADE, GOLD, "o", 0))):
        w.part = "guest"; h = np.array([x, -165.0, z]); f, s, u = look(w, h, (-0.72, 0.05, 0.62), 1.05, sk, JADE if t != JADE else RUBY, sm); w.part = "hair of a guest"
        for m in range(2 + hat):
            w.ring(h + u * (30 + 24 * m) - f * 12, u, 54 - 13 * m, 25, 15, 13, RUBY if t != RUBY else JADE)
        w.part = "guest"; coat(w, h, 1.05, 6, t, (44, 66, 74, 76, 76, 76), W.BLUE); arm(w, h, s, 1, f, 1.05, (94, -120, 24), (52, -150, 104), t); arm(w, h, s, -1, f, 1.05, (94, -120, 24), (52, -150, 104), t)
    w.part = "footman"; h = np.array([-660.0, -200.0, 540.0]); f, s, u = look(w, h, (0.42, 0.20, 0.88), 1.1, GOLD, JADE, "o"); w.part = "wig of the footman"; w.ring(h + u * 30 - f * 12, u, 56, 26, 15, 13, W.BLUE); w.ring(h + u * 54 - f * 12, u, 40, 24, 15, 11, W.BLUE); w.part = "footman"; coat(w, h, 1.1, 8, JADE, (44, 64, 70, 70, 68, 74, 80, 84), GOLD); g = arm(w, h, s, -1, f, 1.1, (96, -126, 30), (60, -130, 118), JADE); arm(w, h, s, 1, f, 1.1, (96, -126, 30), (60, -130, 118), JADE); w.part = "dish of potatoes"; c = h - UP * 128 + f * 142; w.ring(c, UP, 82, 13, 30, 16, W.BLUE)
    for q in range(6):
        a = q * 1.047; orb(w, c + UP * 24 + (f * math.cos(a) + s * math.sin(a)) * 40, 21, 8, GOLD, 9)
    orb(w, c + UP * 52, 22, 8, GOLD, 9); w.part = "cook"; h = np.array([-830.0, -70.0, 200.0]); f, s, u = look(w, h, (0.50, 0.08, 0.84), 1.2, GOLD, JADE, "flat"); w.part = "tall hat"
    for m in range(4):
        w.ring(h + u * (44 + 34 * m) - f * 8, u, (54, 54, 66, 60)[m], 33, 14, 14, W.BLUE)
    w.part = "cook"; coat(w, h, 1.2, 9, JADE, (48, 76, 86, 94, 98, 98, 96, 94, 92), RUBY); w.part = "apron of the cook"; fl = W.unit(np.array([f[0], 0, f[2]]))
    for i in (-1, 0, 1):
        for m in range(4):
            a = 0.42 * i; o = fl * math.cos(a) + s * math.sin(a); w.plate(h - UP * (180 + 48 * m) + o * 138, o, UP, (46, 11, 45), W.BLUE)
    w.part = "cook"; g = arm(w, h, s, 1, f, 1.2, (110, -70, 20), (116, 10, 70), JADE); arm(w, h, s, -1, f, 1.2, (112, -120, 0), (80, -170, 60), JADE); w.part = "ladle"; w.rod([g - UP * 40, g + UP * 30, g + UP * 100, g + UP * 160], 13, 13, 66, RUBY, normal=f); w.ring(g + UP * 186 + s * 10, f, 24, 26, 13, 10, RUBY)
    w.part = "kitchen maid"; h = np.array([-480.0, -110.0, 470.0]); h = np.array([-900.0, -160.0, -40.0]); f, s, u = look(w, h, (0.62, 0.05, 0.78), 1.0, GOLD, JADE); w.ring(h + u * 28 - f * 10, u, 54, 26, 13, 13, W.BLUE); w.ring(h + u * 50 - f * 12, u, 36, 22, 13, 10, W.BLUE); coat(w, h, 1.0, 9, RUBY, (42, 60, 62, 64, 70, 76, 80, 84, 86), W.BLUE); g = arm(w, h, s, 1, f, 1.0, (96, -80, 40), (118, -30, 96), RUBY); w.part = "carrot"
    for m in range(4):
        w.ring(g + (s * 0.8 + UP * 0.5) * (24 * m - 6), W.unit(s * 0.8 + UP * 0.5), 24 - 5 * m, 24, 14, 8, GOLD)
    w.part = "stove"
    for j in range(4):
        c = np.array([-740.0, -470.0, -200.0 - 124 * j]); w.plate(c + UP * 74, UP, Z, (150, 18, 120), JADE)
        for m in range(2):
            w.plate(c + X * 74 + UP * (28 - 82 * m), X, Z, (78, 14, 118), RUBY if (j + m) % 2 else W.BLUE)
        if j < 4:
            w.part = "pot on the stove"
            for m in range(2):
                w.ring(c + UP * (104 + 36 * m), UP, 46, 34, 14, 14, (GOLD, W.BLUE, RUBY, GOLD)[j])
            w.ring(c + UP * 156, UP, 28, 12, 34, 9, JADE); w.part = "stove"
    w.part = "pan on a hook"
    for j in range(6):
        c = np.array([-860.0 + 14 * j, 190.0 + 50 * (j % 2), 330.0 - 128 * j]); w.ring(c, W.unit(np.array([0.8, 0, 0.6])), 46, 20, 16, 14, (GOLD, RUBY, W.BLUE)[j % 3]); w.plate(c, W.unit(np.array([0.8, 0, 0.6])), UP, (60, 11, 60), (GOLD, RUBY, W.BLUE)[j % 3]); w.rod([c + UP * 58, c + UP * 100, c + UP * 150], 13, 12, 46, JADE, normal=Z)
    w.part = "rail for the pans"
    for j in range(8):
        w.plate(np.array([-860.0 + 13 * j, 400.0, 380.0 - 104 * j]), UP, Z, (22, 22, 101), JADE)
    w.part = "picture in the dining room"
    for j in range(4):
        c = np.array([890.0, 210.0 + 20 * (j % 2), 300.0 - 210 * j]); n = W.unit(np.array([-0.8, 0, 0.6])); s = np.cross(UP, n); w.plate(c, n, UP, (112, 10, 142), W.BLUE); orb(w, c + n * 14 + UP * 20, 25, 8, (RUBY, JADE)[j % 2], 8); w.plate(c + n * 14 - UP * 38, n, s, (44, 10, 70), (JADE, RUBY)[j % 2])
        for e in (-1, 1):
            w.plate(c + s * 68 * e + n * 6, n, UP, (20, 20, 180), GOLD); w.plate(c + UP * 82 * e + n * 6, n, s, (20, 20, 112), GOLD)
    w.part = "floor of the dining room"
    for i in range(0, 9):
        for j in range(15):
            p = np.array([60.0 + i * 108.0, GROUND - 4, 800.0 - 108 * j])
            if np.linalg.norm(p) < 1050:
                w.plate(p, UP, X if (i + j) % 2 else Z, (104, 14, 104), RUBY if (i + j) % 2 else GOLD)
    w.part = "floor of the kitchen"
    for i in range(0, 9):
        for j in range(15):
            p = np.array([-60.0 - i * 108.0, GROUND - 4, 800.0 - 108 * j])
            if np.linalg.norm(p) < 1050:
                w.plate(p, UP, X, (104, 14, 104), JADE if (i + j) % 2 else W.BLUE)


def build(w):
    clock(w)
    moose(w)
    house(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hand of the clock", "hour of the clock", "rim of the clock", "face of the clock", "back of the clock", "face of the moose", "nose of the moose", "antler", "napkin of the moose", "neck of the moose", "back half of the moose", "tea towel", "edge of the wall", "table cloth", "soup plate", "candle", "guest", "hair of a guest", "footman", "wig of the footman", "dish of potatoes", "cook", "tall hat", "apron of the cook", "ladle", "kitchen maid", "carrot", "stove", "pot on the stove", "pan on a hook", "rail for the pans", "picture in the dining room", "floor of the dining room", "floor of the kitchen")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Antlers", "membrane": "Dollshouse", "cytoplasm": ("Spoon", "layers"), "sky": "Didntfeelathing"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Goose", "element": "Space", "count": 4},
]
HIVES = []
