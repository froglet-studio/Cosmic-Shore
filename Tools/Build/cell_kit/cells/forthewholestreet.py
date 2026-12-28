"""A giant asleep across the end of a road, and what the neighbours have done about it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "forthewholestreet"
SEED = 5640
NAME = "He Does the Snoring for the Whole Street"
DESCRIPTION = "The core is his head, and it is mostly nose. It began in the spring. It takes all the curtains in, and then it puts them out again. They wrote him a letter about it, and it went up his nose. So now number nine has put a windmill on the end of the bed, and it does for all the lights, and the baker leaves his loaves on the quilt to rise, up and down, up and down, and the children go off in no time, all together, breathing in and breathing out. There was one night when he had turned over, and he did not do it. They all sat up. They were out in the road in their coats with a lantern, listening, and then somebody very brave went in, and climbed up, and tickled him."
ORIGIN = {
    "maker": "his head",
    "today": "which is mostly nose",
    "needs": "a giant asleep with a great nose and a nightcap whose head is the core, a pillow, a patchwork quilt with loaves on it, a headboard with knobs, a row of houses on each side with curtains blown out of the windows, a windmill with four sails, a lady in curlers with a lantern, a baker in a tall hat with a loaf and a road of cobbles",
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


def giant(w):
    w.part = "nose of the giant"
    for m in range(6): c = np.array([0, 52.0 - 34 * m, 506 + 24 * m - (0 if m < 5 else 26)]); w.ring(c, W.unit(Z * 0.75 + UP * 0.66), (30, 46, 62, 78, 92, 84)[m], 33, 26, (10, 13, 17, 21, 24, 22)[m], RUBY)
    [w.ring(np.array([50.0 * e, -158, 628.0]), W.unit(UP * -0.7 + Z), 23, 22, 14, 9, GOLD) for e in (-1, 1)]
    w.part = "eye that is shut"; [lay(w, [(e * (0.36 + 0.17 * t), 0.13 - 0.085 * (1 - t * t)) for t in np.linspace(-1, 1, 8)], 27, W.BLUE, 512) for e in (-1, 1)]; [lay(w, [(e * (0.36 + 0.10 * i), 0.01 + 0.02 * abs(i)), (e * (0.38 + 0.13 * i), -0.06 + 0.02 * abs(i))], 13, W.BLUE, 512) for e in (-1, 1) for i in (-1, 0, 1)]
    w.part = "eyebrow of the giant"; [w.plate(F(e * (0.17 + 0.07 * q), 0.32 + 0.05 * math.sin(q * 0.55)) * 520, F(e * (0.17 + 0.07 * q), 0.32), W.unit(UP + X * e * 0.12 * (q - 2)), (30, 24, 56), W.BLUE) for e in (-1, 1) for q in range(6)]
    w.part = "mouth of the giant"; d = F(0, -0.46); [w.ring(d * 510, d, r, 22, b, k, t) for r, b, k, t in ((74, 26, 17, W.BLUE), (45, 24, 11, RUBY))]
    w.part = "beard of the giant"
    for j in range(4):
        for i in range(-9 + j, 10 - j): d = F(i * 0.115, -0.42 - 0.125 * j - 0.02 * abs(i) * 0); (w.plate(d * (516 + 8 * (i % 2)), d, W.unit(UP + X * 0.05 * i), (50, 20, 60), JADE) if abs(i) > 2 or j > 1 else None)
    w.part = "nightcap"; [w.ring(UP * (330 + 46 * m) + X * 6.5 * m * m, W.unit(UP + X * 0.10 * m), (392, 352, 304, 250, 190, 128)[m], 42, 26, (46, 42, 36, 30, 23, 16)[m], (W.BLUE, RUBY)[m % 2]) for m in range(6)]; [w.ring(np.array([(230.0 + 62 * m), 560 - 16 * m * m, 60]), W.unit(X - UP * 0.35 * m), 84 - 17 * m, 50, 20, 13 - 2 * m, (W.BLUE, RUBY)[m % 2]) for m in range(4)]; orb(w, np.array([478.0, 370.0, 70.0]), 42, 20, W.BLUE, 13)
    w.part = "ear of the giant"; [w.ring(np.array([505.0 * e, -10, 60]), W.unit(X * e + Z * 0.8), r, 24, b, k, t) for e in (-1, 1) for r, b, k, t in ((74, 27, 15, GOLD), (40, 24, 9, RUBY))]; w.part = "giant"; shell(w, lambda d: None if d[1] > 0.70 else GOLD, 23, 484.0, 68)


def bed(w):
    w.part = "pillow"
    for d in W.fibonacci(150):
        p = np.array([d[0] * 690, -330 + d[1] * 150, -60 + d[2] * 330]); (w.plate(p, W.unit(d * np.array([0.5, 1.6, 1])), X, (70, 14, 78), W.BLUE) if np.linalg.norm(p) > 530 else None)
    w.part = "loaf on the quilt"
    for q, (x, z) in enumerate(((-130.0, 640.0), (20.0, 700.0), (150.0, 640.0), (-60.0, 800.0), (110.0, 810.0))): y = -585 + 150 * math.cos(x / 330.0) * math.exp(-((z - 660) / 210.0) ** 2) + 52; [w.ring(np.array([x + 21 * (i - 1.5), y + 6, z]), X, 22 + 6 * (i in (1, 2)), 18, 15, 9, GOLD if i % 2 else RUBY) for i in range(4)]
    w.part = "patchwork quilt"
    for i in range(-5, 6):
        for j in range(8):
            x = 78.0 * i; z = 440 + 66 * j; y = -585 + 150 * math.cos(x / 330.0) * math.exp(-((z - 660) / 210.0) ** 2); p = np.array([x, y, z])
            if np.linalg.norm(p) < 1030: w.plate(p, W.unit(np.array([0.45 * math.sin(x / 330.0), 1, 0.0014 * (z - 660)])), Z, (74, 14, 61), (JADE, GOLD, RUBY, W.BLUE)[(i * 2 + j * 3) % 4])
    w.part = "headboard"
    for i in range(-7, 8): H = 5 + (abs(i) < 6) + (abs(i) < 3); [w.plate(np.array([92.0 * i, -430 + 118 * m, -505 + 1.5 * 0]), Z, UP, (88, 22, 114), RUBY if (i + m) % 2 else GOLD) for m in range(H)]
    for e in (-1, 1): [w.ring(np.array([740.0 * e, -540 + 90 * m, -420]), UP, 44, 86, 18, 11, GOLD) for m in range(10)]; orb(w, np.array([740.0 * e, 400, -420]), 66, 26, RUBY, 14)


def street(w):
    for e in (-1, 1):
        for q in range(4):
            x, z = ((880.0, 220.0), (905.0, 40.0), (900.0, -140.0), (850.0, -320.0))[q]; o = np.array([x * e, -500.0, z]); n = W.unit(np.array([-e, 0, 0.55])); s = np.cross(UP, n); t = (JADE, W.BLUE, RUBY, JADE)[q]; H = (4, 5, 4, 5)[q]
            if e < 0 and q == 1: continue
            for m in range(H):
                c = o + UP * 128 * m
                if np.linalg.norm(c) > 1010: continue
                w.part = "house"; [w.plate(c + s * 54 * i, n, UP, (38, 16, 122), t) for i in (-1, 1)]; w.plate(c + UP * 48, n, s, (28, 16, 66), t); w.part = "lit window"; w.plate(c - UP * 12, n, UP, (62, 9, 84), GOLD); w.part = "curtain blown out"; ([w.rod([c + n * 14 + s * 20 * i + UP * 26, c + n * 60 + s * 22 * i + UP * 18, c + n * 106 + s * 26 * i + UP * (30 - 12 * i)], 34, 9, 44, W.BLUE if t != W.BLUE else RUBY, normal=UP) for i in (-1, 1)] if (m + q) % 2 else None)
            w.part = "roof"; c = o + UP * (128 * H - 34); [(w.plate(c + UP * 26 * i, n, s, (24, 34, 150 - 40 * i), RUBY if t != RUBY else GOLD) if np.linalg.norm(c + UP * 26 * i) < 1030 else None) for i in range(4)]
    w.part = "windmill"; o = np.array([-760.0, -520.0, 90.0]); [w.ring(o + UP * 74 * m, UP, 88 - 5.5 * m, 70, 18, 15 - m // 2, W.BLUE if m % 3 else RUBY) for m in range(10)]; c = o + UP * 735; [w.ring(c + UP * (6 + 22 * m), UP, 46 - 16 * m, 20, 20, 9 - 2 * m, RUBY) for m in range(2)]
    w.part = "sail of the windmill"; c = np.array([-700.0, 170.0, 215.0]); n = W.unit(np.array([0.35, 0, 0.94])); s = np.cross(UP, n); w.ring(c, n, 17, 26, 17, 8, RUBY)
    for q in range(4): a = 0.42 + q * math.pi / 2; d = s * math.cos(a) + UP * math.sin(a); g = np.cross(n, d); w.rod([c + d * 34, c + d * 250], 11, 11, 72, GOLD, normal=n); [w.plate(c + d * (72 + 38 * m) + g * 36, W.unit(n + g * 0.3), d, (52, 9, 33), W.BLUE if m % 2 else JADE) for m in range(5)]
    k = 1.4; h = np.array([355.0, -195.0, 660.0]); f, s, u = look(w, h, (-0.42, 0.24, 0.88), k, GOLD, JADE, "o"); w.part = "curler"
    for q in range(7): a = math.pi * (0.05 + 0.9 * q / 6); d = s * math.cos(a) + u * math.sin(a); [w.ring(h + d * 70 * k + f * (20 - 44 * i), f, 15 * k, 34, 11, 8, RUBY if (q + i) % 2 else W.BLUE) for i in range(2)]
    w.part = "lady from number nine"; coat(w, h, k, 8, RUBY, (42, 60, 68, 76, 84, 90, 96, 102), W.BLUE); g = arm(w, h, s, -1, f, k, (106, -104, 30), (70, -74, 104), RUBY); arm(w, h, s, 1, f, k, (106, -124, 10), (112, -210, 30), RUBY); w.part = "lantern"; [w.ring(g - UP * (22 + 23 * m), UP, (18, 32, 35, 35, 27)[m], 20, 10, 10, GOLD if m in (0, 4) else W.BLUE) for m in range(5)]; w.ring(g + UP * 6, f, 15, 9, 8, 8, GOLD)
    h = np.array([-355.0, -195.0, 660.0]); f, s, u = look(w, h, (0.42, 0.24, 0.88), k, GOLD, JADE, "o"); w.part = "tall hat of the baker"; [w.ring(h + u * (56 + 23 * m) * k, u, (48, 47, 50, 62, 56)[m] * k, 30, 18, (15, 15, 15, 18, 17)[m], W.BLUE if m else RUBY) for m in range(5)]
    w.part = "baker"; coat(w, h, k, 8, W.BLUE, (44, 64, 74, 82, 88, 92, 96, 98), JADE); g1 = arm(w, h, s, -1, f, k, (112, -126, 30), (50, -126, 112), W.BLUE); g2 = arm(w, h, s, 1, f, k, (112, -126, 30), (50, -126, 112), W.BLUE); w.part = "loaf"; c = (g1 + g2) / 2 + UP * 46 + f * 8; [w.ring(c + s * (-70 + 28 * i), s, 30 + 11 * math.sin(math.pi * (i + 0.5) / 6), 25, 17, 11, GOLD if i % 2 else RUBY) for i in range(6)]
    w.part = "cobbles of the road"; ground(w, lambda m, q: (JADE, RUBY, W.BLUE)[(q + m) % 3])


def build(w):
    giant(w)
    street(w)
    bed(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "nose of the giant", "eye that is shut", "eyebrow of the giant", "mouth of the giant", "ear of the giant", "nightcap", "beard of the giant", "giant", "curler", "lantern", "lady from number nine", "tall hat of the baker", "loaf", "baker", "loaf on the quilt", "patchwork quilt", "sail of the windmill", "windmill", "curtain blown out", "lit window", "house", "roof", "pillow", "headboard", "cobbles of the road")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windings", "membrane": "Tieddown", "cytoplasm": ("Feather", "streams"), "sky": "Moonrise"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
