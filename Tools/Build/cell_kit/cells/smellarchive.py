"""The library of smells, three floors under the museum, open by appointment."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "smellarchive"
SEED = 5742
NAME = "Please Put the Lid Back on Wet Dog"
DESCRIPTION = "The core is a stopper bottle with rain in it. It is the one that everybody asks for, rain on a hot road, and it is from 1911, and there is only about a third of it left. They are not allowed to open it. They all have. The small drawers go all the way round. There is new book, and old book, and there is a whole bay for other people's houses. School is on the bottom shelf, where it cannot hurt anybody. Someone has been in at the W's again. The keeper goes round with a peg on. There is a woman by the drawer for kitchens. She only came in to get out of the wet. She has opened one of them, not very far, about as wide as a finger, and she has been standing there with her eyes shut since twenty past two. Nobody has told her that they close at four."
ORIGIN = {
    "maker": "a stopper bottle",
    "today": "with the rain on a hot road in it",
    "needs": "a great round glass bottle with a neck and a cut stopper and a paper label with drops on it, the level of the rain a third of the way up, walls of small drawers with a brass pull on each, some of them open with a curl of smell coming out, a big curl in the shape of a dog's tail from a jar with no lid, a high ladder on a rail, a keeper with a peg, a woman seen from behind at an open drawer, lamps with shades",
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


def F(x, y):
    """A way out from the middle by its place on the face: x to the left and y up, in radians."""
    return W.unit(X * math.sin(x) * math.cos(y) + UP * math.sin(y) + Z * math.cos(x) * math.cos(y))


def shell(w, colour, rows=23, R=484.0, wide=66):
    for m in range(rows):
        v = math.pi * (m + 0.5) / rows; r = R * math.sin(v); n = max(5, int(2 * math.pi * r / wide))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; d = np.array([math.cos(a) * math.sin(v), math.cos(v), math.sin(a) * math.sin(v)]); t = colour(d)
            if t is not None:
                w.plate(d * R, d, UP, (2 * math.pi * r / n - 3, 13, math.pi * R / rows - 3), t)


def lay(w, pts, wide, t, R=506.0):
    """A line drawn on the ball through places on its face."""
    P = [F(*p) * R for p in pts]
    for a, b in zip(P, P[1:]):
        c = (a + b) / 2; g = b - a; w.plate(c, W.unit(c), W.unit(g), (wide, 13, np.linalg.norm(g) * 0.94), t)


def disc(w, x, y, rings, R=507.0):
    d = F(x, y)
    for r, b, t in rings:
        w.ring(d * R, d, r, 17, b, max(5, int(2 * math.pi * r / 26)), t)


def ground(w, colour, step=104.0, y=GROUND - 6):
    for m in range(9):
        R = 60 + step * m; n = max(6, int(2 * math.pi * R / 104))
        for q in range(n):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; p = np.array([R * math.cos(a), y, R * math.sin(a)])
            if np.linalg.norm(p) < 1045:
                w.plate(p, UP, np.array([-math.sin(a), 0, math.cos(a)]), (step - 6, 13, 2 * math.pi * R / n - 6), colour(m, q))


def back(R, n, lo=1.0, hi=2.0):
    """Places on the far half of a circle: the place on the floor, and the way in from it."""
    for q in range(n):
        a = math.pi * (lo + (hi - lo) * (q + 0.5) / n); d = np.array([math.cos(a), 0, math.sin(a)]); yield q, d * R, -d


def walker(w, c, f, k, t, t2, hat, arms=(-20, -20), name="walker"):
    """Somebody small, from the feet up: c between the feet, f the way they face."""
    f = W.unit(np.array([f[0], 0, f[2]])); s = np.cross(UP, f); w.part = "leg of a " + name; [w.rod([c + s * 17 * v * k + f * 14 * v * k, c + s * 17 * v * k + UP * 62 * k], 22 * k, 24 * k, 30 * k, t2, normal=f) for v in (-1, 1)]; w.part = name; [w.ring(c + UP * (76 + 24 * m) * k, UP, (34, 37, 36, 28)[m] * k, 22 * k, 18 * k, 9, t) for m in range(4)]; w.part = "head of a " + name; [w.ring(c + UP * (182 + 21 * m) * k, UP, (22, 25)[m] * k, 19 * k, 18 * k, 7, W.BLUE) for m in range(2)]; w.part = "hat of a " + name; [w.ring(c + UP * (224 + 17 * m) * k, UP, (34, 21)[m] * k, 15 * k, (24, 18)[m] * k, 8, hat) for m in range(2)]
    w.part = "arm of a " + name; [w.rod([c + UP * 146 * k + s * 38 * v * k, c + UP * (146 + arms[i] * 0.5) * k + s * 50 * v * k + f * 24 * k, c + UP * (146 + arms[i]) * k + s * 34 * v * k + f * 62 * k], 17 * k, 17 * k, 28 * k, t, normal=s) for i, v in enumerate((-1, 1))]


def bottle(w):
    w.part = "drop on the label"; c = np.array([0.0, -60.0, 0])
    for x, y, k in ((-92, 60, 1.0), (10, 84, 1.25), (104, 46, 0.95), (-40, -46, 0.95), (66, -52, 0.85)):
        for m, (q, r) in enumerate(((0, 0), (0, 24), (0, 48), (-19, 0), (19, 0))): p = np.array([x + q * k, y - 60 + r * k - 10, 0]); z = math.sqrt(536 ** 2 - p[0] ** 2 - p[1] ** 2); d = np.array([p[0], p[1], z]) / 536; w.plate(d * 552, d, W.unit(UP - d * d[1]), (18 * k * (0.6 if r > 40 else 1), 13, 23 * k), JADE)
    w.part = "label of the bottle"
    for i in range(-4, 5):
        for j in range(-3, 4):
            x, y = i * 47.0, j * 47.0 - 60; z = math.sqrt(526 ** 2 - x * x - y * y); d = np.array([x, y, z]) / 526; w.plate(d * 528, d, W.unit(UP - d * d[1]), (44, 20, 44), GOLD if abs(i) < 4 and abs(j) < 3 else RUBY)
    w.part = "neck of the bottle"; [w.ring(UP * y, UP, r, 38, 28, int(r / 6.6), W.BLUE) for y, r in ((512, 128), (552, 104), (592, 100), (632, 104), (668, 132))]
    w.part = "stopper"; [w.ring(UP * (712 + 40 * m), UP, r, 38, 34, int(r / 6), RUBY) for m, r in enumerate((58, 96, 124, 104, 60))]
    w.part = "bottle"; shell(w, lambda d: JADE if d[1] < -0.30 + 0.035 * math.sin(6 * math.atan2(d[0], d[2])) else W.BLUE, 27, 480.0, 58); w.part = "stand of the bottle"; [w.ring(UP * -540, UP, r, 44, 40, int(r / 7.4), GOLD) for r in (160, 215)]


def curl(w, c, o, k, t, turns=1.6):
    s = np.cross(UP, o); L = [c + (s * math.sin(q) * (14 + 9 * q) + UP * (q * 21) - o * (20 + 11 * q)) * k for q in np.linspace(0, turns * 2 * math.pi, 14)]; w.rod(L, 19 * k, 17 * k, 30 * k, t, normal=o)


def drawers(w):
    r = np.random.default_rng(29); H = list(range(-530, 640, 74))
    for j, y in enumerate(H):
        R = min(985.0, math.sqrt(1120 ** 2 - (abs(y) + 38) ** 2)); n = int(2 * math.pi * R / 96)
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n; d = (a + math.pi) % (2 * math.pi) - math.pi
            if abs(d) < 0.60: continue
            o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); c = o * R + UP * y; op = r.random() < 0.045 and abs(y) < 480; out = 66 if op else 0
            w.part = "small drawer"; w.plate(c - o * out, o, UP, (84, 22, 64), (RUBY, W.BLUE, JADE, W.BLUE)[(i // 5 + j // 4) % 4]); w.part = "pull of a drawer"; w.plate(c - o * (out + 20), o, UP, (28, 14, 14), GOLD)
            if op: w.part = "side of an open drawer"; [w.plate(c - o * 33 + s * 36 * v - UP * 6, s, o, (44, 12, 50), W.BLUE) for v in (-1, 1)]; w.part = "smell"; curl(w, c - o * 60 + UP * 40, o, r.uniform(1.0, 1.7), (JADE, GOLD, RUBY)[r.integers(3)], 1.3)


def people(w):
    walker(w, np.array([-345.0, GROUND + 16, 725.0]), np.array([0.30, 0, -0.95]), 1.5, RUBY, JADE, GOLD, (10, 60), "woman"); b = np.array([-205.0, -420.0, 650.0]); f = W.unit(np.array([-0.2, 0, 1.0])); s = np.cross(UP, f); w.part = "chest of kitchens"; [w.plate(b + s * x + UP * y, f, UP, (66, 60, 66), (W.BLUE, GOLD)[(i + j) % 2]) for i, x in enumerate((-35, 35)) for j, y in enumerate((-140, -70, 0, 70))]; w.part = "drawer that is open a finger"; w.plate(b + s * 0 + UP * 142 + f * 24, f, UP, (134, 84, 60), RUBY); w.part = "smell of a kitchen"; curl(w, b + UP * 190 + f * 30, f, 1.25, GOLD, 1.3)
    c = np.array([375.0, GROUND + 26, 680.0]); w.part = "jar with no lid"; [w.ring(c + UP * 36 * m, UP, r, 34, 20, int(r / 5.4), W.BLUE) for m, r in enumerate((70, 80, 82, 80, 66, 62))]; w.part = "wet dog"; q0 = c + UP * 60; [w.ring(q0 + UP * 24 * m, UP, 46 - 5 * m, 23, 22, 9, JADE) for m in range(4)]
    L = [c + np.array([math.sin(t * 1.2) * (30 + 20 * t), 190 + 36 * t, -20 * t]) for t in np.linspace(0, 5.4, 15)]; w.rod(L[:12], 58, 48, 40, JADE, normal=Z); w.rod(L[11:], 40, 32, 34, W.BLUE, normal=Z); w.part = "lid on the floor"; [w.ring(np.array([235.0, GROUND + 26, 800.0]), UP, r, 16, 26, int(r / 4.6), RUBY) for r in (18, 48)]
    for a, t in ((1.05, W.BLUE), (-1.9, GOLD), (2.6, JADE)): walker(w, np.array([math.sin(a) * 690, GROUND + 14, math.cos(a) * 690]), np.array([math.sin(a), 0, math.cos(a)]), 1.0, t, RUBY, W.BLUE, (30, 90), "keeper")
    w.part = "ladder on the rail"
    for a in (1.35, -1.35, 2.75): o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); A, B = o * 740 + UP * (GROUND + 14), o * 900 + UP * 420; [w.rod([A + s * 40 * v, B + s * 40 * v], 18, 18, 58, GOLD, normal=o) for v in (-1, 1)]; [w.rod([A + (B - A) * t - s * 30, A + (B - A) * t + s * 30], 15, 15, 28, W.BLUE, normal=o) for t in np.arange(0.04, 1, 0.062)]
    w.part = "lamp"
    for i in range(10):
        a = 2 * math.pi * (i + 0.5) / 10; o = np.array([math.sin(a), 0, math.cos(a)]); w.part = "cord of a lamp"; w.rod([o * 700 + UP * 780, o * 700 + UP * 560], 10, 10, 52, W.BLUE, normal=o); w.part = "lamp"; [w.ring(o * 700 + UP * (540 - 24 * m), UP, 26 + 26 * m, 24, 14, int((26 + 26 * m) / 4.6), GOLD if m < 2 else RUBY) for m in range(3)]
    w.part = "floor of the library"; ground(w, lambda m, q: RUBY if (m + q) % 2 else W.BLUE if m % 2 else GOLD)


def build(w):
    bottle(w)
    people(w)
    drawers(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "drop on the label", "label of the bottle", "stopper", "neck of the bottle", "bottle", "stand of the bottle", "drawer that is open a finger", "chest of kitchens", "smell of a kitchen", "head of a woman", "hat of a woman", "woman", "leg of a woman", "arm of a woman", "jar with no lid", "wet dog", "lid on the floor", "head of a keeper", "hat of a keeper", "keeper", "leg of a keeper", "arm of a keeper", "ladder on the rail", "lamp", "cord of a lamp", "smell", "side of an open drawer", "pull of a drawer", "small drawer", "floor of the library")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bronchi", "membrane": "Nolongertired", "cytoplasm": ("Tenfold", "streams"), "sky": "Hush"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Bee", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
