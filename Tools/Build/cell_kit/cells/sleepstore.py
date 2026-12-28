"""The warehouse where the lost sleep goes, on a very quiet afternoon."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, turned, line

KEY = "sleepstore"
SEED = 5744
NAME = "Mothers Get the Ends"
DESCRIPTION = "The core is a whole night. They hardly ever get one in like that, all in one piece, and it is not to be cut. Most of it comes in as bits. There are twenty minutes from a train, and there is the hour that everybody loses in March, and that is a great big pallet of it. There is a sack of what somebody lost over a noise that was only the fridge. It is all weighed and stacked up. The man on the truck drives very slowly, and he wears slippers, because if one of those splits then the whole of aisle nine is off until Friday. Students can come round the back. A mother has been standing at the counter for some time. They have given her what they had, which is eleven minutes, and a corner, and she has said thank you. She is asleep."
ORIGIN = {
    "maker": "a whole night",
    "today": "all in one piece",
    "needs": "a great round bale of sleep, quilted, with a button at each corner of the pattern and a cord round it, racks four shelves high all the way round with soft sacks on them, tied at the neck, letter Zs going up from some of them and getting bigger, a big pair of scales, a small truck with a sack on its forks and a driver in slippers, a mother seen from behind leaning on the counter, lamps turned low",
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


def night(w):
    w.part = "button of the bale"; ax = UP; pts = []
    for j, y in enumerate((-0.72, -0.36, 0.0, 0.36, 0.72)):
        n = (10, 14, 16, 14, 10)[j]
        for i in range(n): a = 2 * math.pi * (i + 0.5 * (j % 2)) / n; r = math.sqrt(1 - y * y); pts.append((j, i, n, np.array([math.sin(a) * r, y, math.cos(a) * r])))
    for j, i, n, d in pts: w.part = "button of the bale"; w.ring(d * 520, d, 13, 26, 24, 6, GOLD)
    w.part = "seam of the bale"
    for j, i, n, d in pts:
        near = sorted((p for p in pts if p[0] == j + 1), key=lambda p: -(p[3] @ d))[:2]
        for p in near: L = [W.unit(d * (1 - t) + p[3] * t) * 513 for t in np.linspace(0.09, 0.91, 6)]; w.rod(L, 17, 18, 34, RUBY, normal=W.unit(d + p[3]))
    w.part = "bale of sleep"; shell(w, lambda d: W.BLUE, 27, 480.0, 58); w.part = "pallet"; [w.plate(np.array([x, -536, z]), UP, X, (64, 26, 190), GOLD) for x in (-200, 0, 200) for z in (-210, -126, -42, 42, 126, 210)]


def sack(w, c, o, k, t, t2):
    s = np.cross(UP, o); w.part = "sack of sleep"; [w.ring(c + UP * (17 + 26 * m) * k, UP, (40, 47, 44, 32)[m] * k, 25 * k, 22 * k, (9, 10, 10, 8)[m], t) for m in range(4)]; w.part = "neck of a sack"; [w.ring(c + UP * (114 + 17 * m) * k, UP, (13, 24)[m] * k, 16 * k, 15 * k, 7, (t2, t)[m]) for m in range(2)]


def zed(w, c, g, k, t):
    s = W.unit(np.cross(UP, g)); u = np.cross(g, s); P = [c - s * -30 * k + u * 34 * k, c - s * 30 * k + u * 34 * k, c + s * 30 * k - u * 34 * k, c - s * 30 * k - u * 34 * k]; w.part = "letter Z"; w.rod(P[:2], 16 * k, 13, 32 * k, t, normal=g); w.rod([P[0] * 0.14 + P[3] * 0.86 if False else c + s * -24 * k * -1 + u * 20 * k, c - s * 24 * k - u * 20 * k], 16 * k, 13, 30 * k, t, normal=g); w.rod(P[2:], 16 * k, 13, 32 * k, t, normal=g)


def racks(w):
    r = np.random.default_rng(3); cam = np.array([0, 0, 1060.0])
    for j, y in enumerate((-560.0, -330.0, -100.0, 130.0, 360.0)):
        R = min(900.0, math.sqrt(1120 ** 2 - (abs(y) + 170) ** 2) - 60); n = int(2 * math.pi * R / 128)
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n; d = (a + math.pi) % (2 * math.pi) - math.pi
            if abs(d) < 0.62: continue
            o = np.array([math.sin(a), 0, math.cos(a)]); c = o * R + UP * y; w.part = "shelf of a rack"; w.plate(c, UP, o, (120, 18, 122), GOLD if j % 2 else RUBY)
            if i % 4 == 0 and j < 4: w.part = "post of a rack"; [w.rod([o * (R + 58 * v) + UP * (y + 14), o * (R + 58 * v) + UP * (y + 216)], 20, 20, 66, W.BLUE, normal=o) for v in (-1, 1)]
            elif r.random() < 0.86:
                k = r.uniform(0.95, 1.35); t = (JADE, W.BLUE, W.BLUE, RUBY, GOLD)[r.integers(5)]; sack(w, c + UP * 12, o, k, t, GOLD if t is not GOLD else RUBY)
                if r.random() < 0.20: g = W.unit(cam - c); q = c - o * 70 + UP * 120; [zed(w, q - o * 34 * m + UP * 62 * m + np.cross(UP, o) * 20 * m, g, 0.6 + 0.32 * m, (GOLD, RUBY)[j % 2]) for m in range(3)]


def yard(w):
    walker(w, np.array([-330.0, GROUND + 16, 745.0]), np.array([0.42, 0, -0.9]), 1.5, JADE, W.BLUE, RUBY, (-20, -10), "mother"); f = W.unit(np.array([-0.35, 0, 0.94])); s = np.cross(UP, f); c = np.array([-190.0, GROUND + 16, 590.0]); w.part = "counter"; [w.plate(c + s * x + UP * y, f, UP, (66, 30, 66), GOLD if (i + j) % 2 else W.BLUE) for i, x in enumerate((-105, -35, 35, 105)) for j, y in enumerate((36, 106))]; [w.plate(c + s * x + UP * 150, UP, s, (96, 17, 66), RUBY) for x in (-105, -35, 35, 105)]; w.part = "eleven minutes"; [w.ring(c + s * 40 + UP * (176 + 20 * m), UP, 22 - 5 * m, 19, 17, 7, W.BLUE) for m in range(3)]
    c = np.array([375.0, GROUND + 60, 640.0]); f = W.unit(np.array([-0.75, 0, 0.66])); s = np.cross(UP, f); w.part = "truck"; [w.plate(c + s * 58 * v + f * x + UP * y, s, f, (52, 16, 62), GOLD) for v in (-1, 1) for x in (-66, 0) for y in (20, 76)]; [w.plate(c - f * 104 + UP * y, f, s, (52, 16, 98), GOLD) for y in (20, 76)]; [w.rod([c + f * 38 + s * 48 * v + UP * -10, c + f * 38 + s * 48 * v + UP * 260], 20, 20, 54, W.BLUE, normal=f) for v in (-1, 1)]; [w.plate(c + f * (76 + 58 * m) + s * 34 * v + UP * 60, UP, f, (26, 14, 54), W.BLUE) for m in range(3) for v in (-1, 1)]; w.part = "wheel of the truck"; [w.ring(c + f * x + s * 78 * v - UP * 26, s, 20, 20, 18, 8, RUBY) for x in (-74, 24) for v in (-1, 1)]; sack(w, c + f * 138 + UP * 68, f, 1.45, JADE, RUBY); walker(w, c - f * 34 + UP * 50, f, 0.95, RUBY, JADE, W.BLUE, (10, 10), "driver")
    w.part = "scales"; c = np.array([-610.0, GROUND + 20, 250.0]); w.rod([c, c + UP * 300], 26, 26, 56, RUBY, normal=Z); w.rod([c + UP * 316 - X * 120 + UP * 24, c + UP * 316, c + UP * 292 + X * 120], 22, 20, 44, RUBY, normal=UP)
    for v, h in ((-1, 336), (1, 290)): q = c + X * 124 * v + UP * h; [w.rod([q, q - UP * 120 + X * 40 * u], 8, 8, 44, W.BLUE, normal=Z) for u in (-1, 1)]; [w.ring(q - UP * 132, UP, e, 14, 26, int(e / 4.4), GOLD) for e in (18, 46)]
    w.part = "low lamp"
    for i in range(9):
        a = 2 * math.pi * (i + 0.5) / 9; o = np.array([math.sin(a), 0, math.cos(a)]); [w.ring(o * 660 + UP * (640 - 26 * m), UP, 24 + 24 * m, 26, 14, int((24 + 24 * m) / 4.6), RUBY) for m in range(3)]
    w.part = "floor of the warehouse"; ground(w, lambda m, q: W.BLUE if (m + q) % 2 else GOLD if m % 2 else RUBY)


def build(w):
    night(w)
    yard(w)
    racks(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "button of the bale", "seam of the bale", "bale of sleep", "pallet", "head of a mother", "hat of a mother", "mother", "leg of a mother", "arm of a mother", "eleven minutes", "counter", "head of a driver", "hat of a driver", "driver", "leg of a driver", "arm of a driver", "truck", "wheel of the truck", "scales", "letter Z", "neck of a sack", "sack of sleep", "low lamp", "post of a rack", "shelf of a rack", "floor of the warehouse")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Swings", "membrane": "Elevenofthem", "cytoplasm": ("Feather", "streams"), "sky": "Nothingtoday"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
