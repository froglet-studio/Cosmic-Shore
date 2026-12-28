"""Pettigrew and Daughter, on the harbour front, where they have every size."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "onlytheleft"
SEED = 5605
NAME = "He Only Wants the Left One"
DESCRIPTION = "It is a round shop, and the core is where the boxes are. There are four thousand of them in there and only Miss Pettigrew knows which is which, and she has gone up the ladder for a nine and a half. The captain on the one side has got a wooden leg. He has been coming here for thirty years, and he only wants the left one. Well, you cannot throw a good boot away. So every time she has put the right one by on the shelf under the counter, and in the week after that a captain comes in from the other side of the harbour, and he only wants the right one. They take the same size. They like the same buckle. Neither of them has ever known that there was another. Today it was raining, and they have both come in on a Tuesday. Nobody has said a word yet. The centipede is not helping. She has been here since Friday, and she has got the first forty on, and she has just asked if she could see them in the green."
ORIGIN = {
    "maker": "the two captains",
    "today": "who have been sharing their boots for thirty years",
    "needs": "a round tower of shoe boxes, a ladder with a lady on it, two captains with one wooden leg each, hats with three corners, a parrot, a pair of boots with buckles on a cushion, a centipede with shoes on its feet, heaps of open boxes, shelves of shoes, umbrellas in a stand, a bell, a mirror and a floor of boards",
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


def boxes(w):
    r = np.random.default_rng(9); w.part = "shoe box"
    for m in range(14):
        y = -455 + 70 * m; n = 24
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.sin(a), 0, math.cos(a)]); s = np.array([math.cos(a), 0, -math.sin(a)]); out = 14 * int(r.integers(0, 4)); k = int(r.integers(0, 7)); t = (W.BLUE, JADE, W.BLUE, RUBY, W.BLUE, JADE, GOLD)[k]
            R = 486 if abs(y) < 200 else 478
            if m > 11 and q % 5 == 0:
                continue
            w.plate(d * (R + out) + UP * y, d, s, (62, 40, 2 * math.pi * R / n - 6), t); w.part = "label of a box"; w.plate(d * (R + out + 25) + UP * (y + 6), d, s, (24, 9, 46), RUBY if t in (GOLD, W.BLUE) else GOLD); w.part = "shoe box"
    w.part = "roof of the boxes"
    for m in range(5):
        R = 80 + 90 * m; n = max(6, int(2 * math.pi * R / 96))
        for q in range(n):
            a = 2 * math.pi * q / n; d = np.array([math.sin(a), 0, math.cos(a)]); w.plate(d * R + UP * (520 + 7 * (5 - m)), UP, d, (2 * math.pi * R / n - 4, 16, 86), JADE if q % 2 else GOLD); w.plate(d * R - UP * 512, UP, d, (2 * math.pi * R / n - 4, 16, 86), JADE if q % 2 else RUBY)


def shoe(w, c, f, k, t, buckle, name):
    """A shoe that points along f: a sole, a heel, a round toe, a high back and a buckle."""
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); w.part = name
    w.plate(c - UP * 14 * k + f * 14 * k, UP, f, (30 * k, 9 * k, 84 * k), RUBY if t != RUBY else JADE); w.plate(c - UP * 26 * k - f * 24 * k, UP, f, (26 * k, 15 * k, 24 * k), RUBY if t != RUBY else JADE); w.ring(c + f * 26 * k, f, 14 * k, 34 * k, 13 * k, 8, t); w.plate(c + f * 48 * k, f, UP, (24 * k, 10 * k, 22 * k), t); w.ring(c - f * 18 * k + UP * 14 * k, UP, 17 * k, 40 * k, 11 * k, 9, t); w.plate(c + f * 24 * k + UP * 24 * k, UP, s, (17 * k, 9 * k, 24 * k), buckle)


def captain(w, h, d, t, sash, e0, feather, q):
    w.part = "captain"; f, s, u = look(w, h, d, 1.2, GOLD, JADE if t != JADE else RUBY, "o" if q else "flat"); w.part = "beard of a captain"
    for i in range(-3, 4):
        a = 0.34 * i; o = f * math.cos(a) + s * math.sin(a); w.rod([h + (o * 50 - u * 40) * 1.2, h + (o * 58 - u * (92 + 16 * (3 - abs(i)))) * 1.2], 22, 14, 60, W.BLUE if q else RUBY, normal=f)
    w.part = "hat with three corners"; w.ring(h + u * 50 - f * 8, u, 58, 26, 16, 14, t)
    for i in range(3):
        a = 2.094 * i; o = f * math.cos(a) + s * math.sin(a); v = np.cross(u, o)
        for j in (-1, 0, 1):
            w.plate(h + u * (78 + 10 * abs(j)) - f * 8 - o * 0 + W.unit(-o) * 0 + (f * math.cos(a + 1.047) + s * math.sin(a + 1.047)) * (78 - 8 * abs(j)) + np.cross(u, f * math.cos(a + 1.047) + s * math.sin(a + 1.047)) * 50 * j, W.unit((f * math.cos(a + 1.047) + s * math.sin(a + 1.047)) + u * 0.35), u, (47, 13, 56), t if j else feather)
    w.part = "captain"; coat(w, h, 1.2, 6, t, (50, 80, 90, 94, 92, 96), W.BLUE); w.part = "belt of a captain"; fl = W.unit(np.array([f[0], 0, f[2]])); w.ring(h - UP * 312, UP, 104, 24, 16, 18, sash); w.plate(h - UP * 312 + fl * 118, fl, UP, (40, 12, 36), GOLD if sash != GOLD else W.BLUE); w.part = "tail of a coat"
    for i in range(-4, 5):
        if abs(i) > 0:
            a = 0.62 * i; o = fl * math.cos(a) + s * math.sin(a); w.plate(h - UP * 356 + o * 108, W.unit(o + UP * 0.2), UP, (54, 14, 62), t)
    w.part = "wooden leg"; b = h - UP * 330 - s * 40 * e0; L = b[1] - GROUND
    for m in range(4):
        w.ring(np.array([b[0], GROUND + 24 + (L - 30) * m / 4.0, b[2]]) + fl * 14, UP, (15, 18, 24, 32)[m], (L - 30) / 4.0 - 4, 14, 9, GOLD)
    w.part = "captain"; b = h - UP * 330 + s * 44 * e0
    for m in range(3):
        w.ring(np.array([b[0], GROUND + 44 + (L - 40) * m / 3.0, b[2]]) + fl * 10, UP, 40, (L - 40) / 3.0 - 4, 16, 11, RUBY if t != RUBY else JADE)
    return f, s, u


def shop(w):
    hl = np.array([340.0, -120.0, 640.0]); f, s, u = captain(w, hl, (-0.50, 0.12, 0.86), RUBY, GOLD, 1, W.BLUE, 0); w.part = "captain"; g = arm(w, hl, s, -1, f, 1.2, (112, -110, 20), (62, -150, 110), RUBY); arm(w, hl, s, 1, f, 1.2, (118, -120, 10), (112, -200, 40), RUBY)
    w.part = "parrot"; p = hl + s * 112 - UP * 30; w.ring(p, W.unit(UP + s * 0.2), 24, 34, 12, 9, JADE); w.ring(p + UP * 34, UP, 27, 34, 12, 9, JADE); orb(w, p + UP * 74 + f * 6, 25, 9, GOLD, 9); w.plate(p + UP * 68 + f * 40, W.unit(f - UP * 0.5), UP, (14, 24, 22), RUBY)
    for m in range(2):
        w.plate(p - UP * (34 + 32 * m) - f * 14 * m, f, UP, (24, 11, 34), GOLD)
    hr = np.array([-340.0, -120.0, 640.0]); f, s, u = captain(w, hr, (0.50, 0.12, 0.86), JADE, W.BLUE, 1, GOLD, 1); w.part = "captain"; arm(w, hr, s, 1, f, 1.2, (112, -110, 20), (62, -150, 110), JADE); arm(w, hr, s, -1, f, 1.2, (118, -120, 10), (112, -200, 40), JADE)
    w.part = "hook of a captain"; a = hr - s * 134 - UP * 240 + f * 48; w.rod([a, a - UP * 40, a - UP * 66 + s * 26, a - UP * 46 + s * 52], 12, 12, 40, GOLD, normal=f)
    c = np.array([0.0, -390.0, 690.0]); w.part = "cushion"
    for i in (-1, 0, 1):
        w.plate(c + X * 74 * i - UP * 58, UP, Z, (71, 24, 124), W.BLUE)
    w.ring(c - UP * 96, UP, 84, 40, 60, 14, RUBY); w.ring(c - UP * 146, UP, 60, 56, 20, 12, GOLD)
    for e in (-1, 1):
        shoe(w, c + X * 52 * e, (0.18 * e, 0, 1), 1.35, GOLD, JADE, "boot on the cushion"); w.ring(c + X * 52 * e + UP * 72 - Z * 26, UP, 25, 58, 13, 10, GOLD); w.ring(c + X * 52 * e + UP * 112 - Z * 26, UP, 33, 18, 13, 11, W.BLUE)
    w.part = "centipede"; r = 0; P = W.resample([np.array(p, float) for p in ((-560, -400, 540), (-640, -500, 420), (-800, -520, 200), (-830, -520, -60), (-740, -520, -300), (-560, -520, -520), (-300, -520, -660), (0, -520, -700), (300, -520, -660), (560, -520, -500), (720, -520, -260), (800, -520, 0), (780, -520, 230), (640, -520, 400))], 62)
    for m, p in enumerate(P):
        d = W.unit(P[min(m + 1, len(P) - 1)] - P[max(m - 1, 0)]); w.part = "centipede"; w.ring(p, d, 50 - 1.0 * max(0, m - len(P) + 12) * 3, 54, 17, 12, W.BLUE if m % 2 else GOLD); s2 = W.unit(np.cross(UP, d))
        if 0 < m < len(P) - 3 and m % 2 == 0:
            for e in (-1, 1):
                w.part = "leg of the centipede"; q0 = p + s2 * 58 * e; q1 = p + s2 * 96 * e; q1 = np.array([q1[0], GROUND + 44, q1[2]]); w.rod([q0, q0 + s2 * 32 * e + UP * 6, q1], 13, 13, 40, RUBY, normal=d); shoe(w, q1, -d + s2 * 0.4 * e, 0.60, (JADE, RUBY, GOLD)[m // 2 % 3] if m < 26 else JADE, W.BLUE, "shoe of the centipede")
    w.part = "face of the centipede"; h = np.array([-560.0, -330.0, 610.0]); f = W.unit(np.array([0.45, 0.30, 0.84])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); orb(w, h, 56, 22, GOLD, 13)
    for e in (-1, 1):
        w.ring(h + s * 23 * e + u * 12 + f * 52, f, 15, 13, 12, 8, W.BLUE); w.plate(h + s * 23 * e + u * 12 + f * 60, f, u, (12, 10, 15), JADE); w.rod([h + u * 50 + s * 18 * e, h + u * 88 + s * 34 * e, h + u * 112 + s * 62 * e], 10, 10, 38, RUBY, normal=f)
    w.plate(h + f * 57 - u * 22, f, s, (10, 9, 34), RUBY); w.part = "ladder"; b0 = np.array([330.0, GROUND + 20, 545.0]); b1 = np.array([210.0, 330.0, 520.0]); dd = W.unit(b1 - b0); n = W.unit(np.array([0.38, 0, 0.92])); s = W.unit(np.cross(dd, n))
    for e in (-1, 1):
        w.rod(W.resample([b0 + s * 44 * e, b1 + s * 44 * e], 84), 15, 15, 82, GOLD, normal=n)
    for m in range(14):
        w.plate(b0 + dd * (36 + 66 * m), dd, s, (18, 13, 70), GOLD)
    w.part = "lady on the ladder"; h = np.array([165.0, 420.0, 585.0]); f, s, u = look(w, h, (-0.10, -0.35, 0.93), 1.05, GOLD, JADE); w.part = "hair of the lady"; w.ring(h + u * 30 - f * 14, u, 52, 26, 15, 13, RUBY); orb(w, h + u * 72 - f * 12, 26, 9, RUBY, 10); w.part = "lady on the ladder"; coat(w, h, 1.05, 7, W.BLUE, (42, 58, 58, 52, 62, 72, 80), RUBY); g = arm(w, h, s, -1, f, 1.05, (100, -40, 20), (118, 40, 50), W.BLUE); arm(w, h, s, 1, f, 1.05, (92, -120, 20), (60, -160, 60), W.BLUE); w.part = "nine and a half"; w.plate(g + UP * 40, W.unit(f), s, (54, 44, 104), GOLD); w.plate(g + UP * 74, W.unit(UP + f * 0.4), s, (54, 12, 112), RUBY)
    for e in (-1, 1):
        for y in (-190.0, 0.0, 190.0, 380.0):
            for j in range(9):
                p = np.array([(905.0 if y > -100 else 880) * e, y, 340.0 - 112 * j])
                if np.linalg.norm(p) < 1035:
                    w.part = "shelf in the shop"; w.plate(p, UP, Z, (110, 15, 107), GOLD if y in (0.0, 380.0) else JADE)
                    if j < 7:
                        shoe(w, p + UP * 40 - X * 10 * e, (-e, 0, 0.35), 0.95, (JADE, RUBY, GOLD, W.BLUE)[int(j + y / 190 + (e > 0)) % 4], W.BLUE if int(j + y / 190 + (e > 0)) % 4 != 3 else GOLD, "shoe on a shelf")
    w.part = "open box"
    for q, (x, z, t) in enumerate(((190.0, 770.0, JADE), (-170.0, 780.0, RUBY), (520.0, 640.0, W.BLUE), (640.0, 520.0, GOLD), (-120.0, 880.0, W.BLUE))):
        c = np.array([x, GROUND + 40, z]); a = 0.7 * q; d = np.array([math.cos(a), 0, math.sin(a)]); s = np.cross(UP, d)
        for e in (-1, 1):
            w.plate(c + s * 34 * e, s, d, (44, 9, 110), t); w.plate(c + d * 58 * e, d, UP, (56, 9, 44), t)
        shoe(w, c + UP * 14, d, 0.8, GOLD if t != GOLD else RUBY, W.BLUE, "open box")
    w.part = "floor of boards"
    for i in range(-10, 11):
        for j in range(10):
            p = np.array([i * 92.0, GROUND - 6, 880.0 - 186 * j - 90 * (i % 2)])
            if np.linalg.norm(p) < 1045:
                w.plate(p, UP, Z, (87, 14, 181), (JADE, W.BLUE, RUBY, W.BLUE)[(i + 2 * j) % 4])


def build(w):
    boxes(w)
    shop(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shoe box", "label of a box", "roof of the boxes", "captain", "beard of a captain", "hat with three corners", "belt of a captain", "tail of a coat", "wooden leg", "parrot", "hook of a captain", "cushion", "boot on the cushion", "centipede", "leg of the centipede", "shoe of the centipede", "face of the centipede", "ladder", "lady on the ladder", "hair of the lady", "nine and a half", "shelf in the shop", "shoe on a shelf", "open box", "floor of boards")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Brollies", "cytoplasm": ("Goodcatch", "rings"), "sky": "Harbour"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Macaw", "element": "Charge", "count": 4},
    {"species": "Pelican", "element": "Space", "count": 3},
]
HIVES = []
