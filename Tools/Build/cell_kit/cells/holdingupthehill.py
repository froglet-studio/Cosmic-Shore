"""An old mine, a long way under a hill."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "holdingupthehill"
SEED = 5691
NAME = "Nobody Is to Let Go"
DESCRIPTION = "The core is the hill, and it is asleep. It is resting on the posts. They are only small oak posts, and they were put in a very long time ago and told to hold it up, and nobody has been back to say that they can stop. So they are holding it up. They don't talk much. They don't scratch. A new one came down on the last cart, and he has got a question. He would like to know what happens if they all let go at once. The oldest post waited until the new one had gone to sleep. Then he said that somebody did, in 1840. He had to sneeze. And nothing happened at all. The hill stayed exactly where it was. He has never told the others. He said that it is very good for a post to have something to hold up."
ORIGIN = {
    "maker": "a hill",
    "today": "fast asleep, with a church on it",
    "needs": "a round green hill with closed eyes and a contented mouth, a church and trees and sheep on top of it, a ring of short posts underneath with their arms up, an old post with a beard and a new post with a leaf still on him each holding up a lump of rock, timber frames running away down a tunnel, a cart on rails, a lantern, roots coming through, layers of rock and the rubble",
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


def hill(w):
    w.part = "shut eye of the hill"
    for e in (-1, 1): lay(w, [(0.14 * e, 0.10), (0.24 * e, 0.02), (0.36 * e, 0.01), (0.47 * e, 0.09)], 28, RUBY, 516); w.part = "eyelash of the hill"; [w.plate(F(x * e, y - 0.06) * 516, F(x * e, y - 0.06), W.unit(np.array([x * e - 0.30 * e, -0.5, 0])), (14, 20, 40), RUBY) for x, y in ((0.18, 0.0), (0.30, -0.05), (0.43, -0.01))]; w.part = "shut eye of the hill"
    w.part = "mouth of the hill"; lay(w, [(-0.24, -0.33), (-0.12, -0.42), (0.0, -0.44), (0.12, -0.42), (0.24, -0.33)], 26, RUBY, 514); w.part = "nose of the hill"; d = F(0, -0.12); [w.ring(d * (514 + 24 * m), d, 56 - 13 * m, 25, 26, 16 - 3 * m, GOLD) for m in range(3)]; w.part = "cheek of the hill"; [disc(w, 0.55 * e, -0.20, ((54, 15, RUBY), (35, 15, RUBY)), 512) for e in (-1, 1)]
    w.part = "path up the hill"; lay(w, [(0.50, 0.42), (0.20, 0.38), (-0.14, 0.44), (-0.30, 0.56), (-0.12, 0.70), (0.12, 0.76), (0.10, 0.88)], 34, W.BLUE, 508); w.part = "hill"; shell(w, lambda d: GOLD if d[1] < -0.52 else JADE, 25, 482.0, 60)
    b = np.array([10.0, 505.0, 40.0]); w.part = "church"; [w.plate(b + UP * (34 + 50 * j) + X * 44, Z, UP, (74, 74, 48), W.BLUE) for j in range(4)]; [w.ring(b + X * 44 + UP * (222 + 32 * m), UP, 46 - 13 * m, 31, 18, max(4, 10 - 2 * m), RUBY) for m in range(4)]; [w.plate(b - X * 58 + UP * (24 + 44 * j), Z, UP, (112, 84, 42), W.BLUE) for j in range(2)]; [w.plate(b - X * 58 + UP * 120 + Z * 26 * v, W.unit(UP + Z * v), X, (72, 16, 116), RUBY) for v in (-1, 1)]; w.part = "tree on the hill"
    for x, y, z in ((-0.46, 0.84, 0.28), (-0.62, 0.74, 0.12), (0.44, 0.86, 0.24), (0.62, 0.74, 0.22), (0.72, 0.60, 0.0), (-0.75, 0.58, 0.2), (-0.32, 0.92, -0.2), (0.34, 0.90, -0.3)): d = W.unit(np.array([x, y, z])); w.plate(d * 524, X, d, (18, 18, 40), RUBY); [w.ring(d * (560 + 26 * m), d, 40 - 10 * m, 25, 22, max(5, 11 - 2 * m), JADE) for m in range(4)]
    w.part = "sheep"; [(w.ring(F(x, y) * 536, F(x, y), 17, 25, 25, 8, W.BLUE), w.plate(F(x + 0.055, y + 0.012) * 548, F(x, y), UP, (20, 22, 22), RUBY)) for x, y in ((-0.44, 0.36), (-0.62, 0.30), (0.02, 0.58), (0.62, 0.50))]


def post(w, c, g, k, y1, t, t2, name, old):
    f = W.unit(g); s = W.unit(np.cross(UP, f)); H = int((y1 - GROUND) / (54 * k)); L = (y1 - GROUND) / H; h = np.array([c[0], y1 - 150 * k, c[1]]); w.part = "eye of " + name; [(w.ring(h + f * 78 * k + s * 30 * e * k + UP * 22 * k, f, 25 * k, 15, 16, 12, W.BLUE), w.ring(h + f * 86 * k + s * 27 * e * k + UP * (16 if old else 28) * k, f, 8 * k, 13, 11, 7, RUBY if t2 != RUBY else JADE)) for e in (-1, 1)]; w.part = "brow of " + name; [w.plate(h + f * 84 * k + s * 32 * e * k + UP * (60 if old else 68) * k, f, W.unit(s + UP * e * (0.35 if old else -0.35)), (18 * k, 18, 46 * k), t2) for e in (-1, 1)]; w.part = "nose of " + name; w.rod([h + f * 78 * k - UP * 14 * k, h + f * (118 if old else 100) * k - UP * 20 * k], 24 * k, 24 * k, 20, t2, normal=UP)
    if old: w.part = "beard of moss"; [w.plate(h + f * (82 - 4 * abs(i)) * k + s * 25 * i * k - UP * (66 + 37 * j + 5 * abs(i)) * k, W.unit(f + s * 0.2 * i), UP, (23 * k, 18, 35 * k), JADE if (i + j) % 2 else W.BLUE) for i in range(-2, 3) for j in range(4 - abs(i))]
    else: w.part = "mouth of " + name; w.ring(h + f * 78 * k - UP * 52 * k, f, 13 * k, 16, 12, 8, RUBY)
    w.part = name; [w.ring(np.array([c[0], GROUND + L * (j + 0.5), c[1]]), UP, 58 * k, L - 3, 24, 9, t) for j in range(H)]; return h, f, s


def posts(w):
    for (x, z), t, t2, old, y1, nm in (((-366.0, 640.0), GOLD, RUBY, True, -10.0, "the oldest post"), ((362.0, 650.0), RUBY, GOLD, False, -55.0, "the new post")):
        g = np.array([-x / 900.0, 0.06, 0.9]); h, f, s = post(w, (x, z), g, 1.18, y1, t, t2, nm, old); w.part = "arm of " + nm; top = np.array([x, y1 + 95, z]); [w.rod([h - UP * 40 + s * 72 * e, h + UP * 40 + s * 132 * e, h + UP * 160 + s * 118 * e, top + s * 88 * e - UP * 20], 28, 28, 38, t, normal=f) for e in (-1, 1)]; w.part = "lump of rock"; r = np.random.default_rng(4); [w.plate(top + UP * (12 + 40 * j) + s * 66 * i + f * r.uniform(-10, 10), W.unit(f + s * r.uniform(-0.2, 0.2)), W.unit(s + UP * r.uniform(-0.12, 0.12)), (38, 90, 63), JADE if (q + j) % 2 else W.BLUE) for j in range(2) for q, i in enumerate((-1.5, -0.5, 0.5, 1.5) if j == 0 else (-1, 0, 1))]
        if not old: w.part = "leaf still on him"; o = np.array([x + 66, y1 - 8.0, z + 40]); w.rod([o, o + X * 34 + UP * 30], 9, 9, 26, JADE, normal=f); [w.plate(o + X * (52 + 30 * m) + UP * (44 + 14 * m), f, W.unit(X + UP * 0.45), ((22, 38, 24)[m], 9, 30), JADE) for m in range(3)]
    for i, a in enumerate(2 * math.pi * np.arange(14) / 14 + 0.22):
        d = np.array([math.sin(a), 0, math.cos(a)]); t = GOLD if i % 2 else RUBY; c = d * 452; w.part = "small post"; [w.ring(np.array([c[0], GROUND + 24 + 46 * j, c[2]]), UP, 32, 43, 16, 8, t) for j in range(6)]; w.part = "eye of a small post"; q = np.cross(UP, d); [w.ring(c + d * 42 + q * 15 * e - UP * 366, d, 11, 12, 12, 7, W.BLUE) for e in (-1, 1)]; w.part = "arm of a small post"; [w.rod([c - UP * 400 + q * 36 * e, c - UP * 370 + q * 66 * e + d * 10, c - UP * 312 + q * 62 * e + d * 26], 14, 14, 28, t, normal=d) for e in (-1, 1)]


def mine(w):
    w.part = "lantern"; c = np.array([0.0, -478.0, 700.0]); [w.ring(c + UP * 30 * m, UP, (52, 40, 40, 50, 26)[m], 28, 18, (12, 9, 9, 12, 7)[m], W.BLUE if m in (1, 2) else GOLD) for m in range(5)]
    w.part = "timber frame"
    for i in range(6):
        z = 330.0 - 215 * i; k = math.sqrt(max(0.0, 985 ** 2 - z * z)) / 985; x = 770.0 * k; y = 560.0 * k; t = GOLD if i % 2 else RUBY; [w.rod([np.array([e * x, GROUND + 20, z]), np.array([e * x * 0.94, y, z])], 58, 58, 92, t, normal=Z) for e in (-1, 1)]; w.rod([np.array([-x * 1.02, y + 62, z]), np.array([x * 1.02, y + 62, z])], 58, 62, 96, t, normal=Z) if math.hypot(x * 1.02, y + 62, z) < 1140 else None; [w.rod([np.array([e * x * 0.88, y * 0.50, z]), np.array([e * x * 0.56, y + 18, z])], 34, 40, 60, W.BLUE, normal=Z) for e in (-1, 1)]
    w.part = "layer of rock"; r = np.random.default_rng(12)
    for e in (-1, 1):
        for i in range(12):
            for j in range(9):
                z = 420.0 - 112 * i; x = 860.0 + r.uniform(-20, 20); y = -500.0 + 118 * j
                if math.sqrt(x * x + y * y + z * z) < 1090: w.plate(np.array([e * x, y + 22 * math.sin(i * 0.8 + j * 0.3), z]), W.unit(np.array([-e, r.uniform(-0.12, 0.12), r.uniform(-0.12, 0.12)])), Z, (112, 24, 108), (JADE, W.BLUE, RUBY, JADE, GOLD)[(j + (i // 5)) % 5])
    w.part = "root through the roof"
    for q in range(9): a = -1.2 + 0.3 * q; b = np.array([math.sin(a) * 560, 830.0 - 60 * abs(a), 60.0 - 70 * (q % 3)]); w.rod([b, b - UP * 70 + X * 24 * math.sin(q), b - UP * 140 - X * 30 * math.sin(q * 2), b - UP * (190 + 20 * (q % 3))], 20, 20, 38, W.BLUE, normal=Z)
    w.part = "cart"; c = np.array([-560.0, GROUND + 90, 400.0]); f = W.unit(np.array([0.5, 0, 0.86])); s = np.cross(UP, f); [w.plate(c + f * 66 * v + UP * 34 * j, f, s, (32, 16, 150 + 14 * j), GOLD if j % 2 else JADE) for v in (-1, 1) for j in range(3)]; [w.plate(c + s * 76 * v + UP * 34 * j, s, f, (32, 16, 112), GOLD if j % 2 else JADE) for v in (-1, 1) for j in range(3)]; [w.ring(c + s * 62 * v + f * 46 * q - UP * 40, s, 24, 16, 20, 11, RUBY) for v in (-1, 1) for q in (-1, 1)]; [orb(w, c + UP * 90 + s * x + f * z, 30, 14, W.BLUE, 11) for x, z in ((-38, 12), (32, 20), (0, -28))]; w.part = "rubble"; ground(w, lambda m, q: RUBY if (q * 7 + m * 3) % 5 == 0 else GOLD if (q + m) % 3 == 0 else JADE if m % 2 else W.BLUE)


def build(w):
    hill(w)
    posts(w)
    mine(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shut eye of the hill", "eyelash of the hill", "mouth of the hill", "nose of the hill", "cheek of the hill", "path up the hill", "hill", "church", "tree on the hill", "sheep", "eye of the oldest post", "brow of the oldest post", "nose of the oldest post", "beard of moss", "the oldest post", "arm of the oldest post", "eye of the new post", "brow of the new post", "nose of the new post", "mouth of the new post", "the new post", "leaf still on him", "arm of the new post", "lump of rock", "small post", "eye of a small post", "arm of a small post", "lantern", "timber frame", "layer of rock", "root through the roof", "cart", "rubble")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Firs", "membrane": "Roots", "cytoplasm": ("Leaf", "layers"), "sky": "Upforamoment"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
