"""The underneath of a patch of quicksand, where everybody ends up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "underquicksand"
SEED = 5737
NAME = "The First Thing Is Not to Struggle"
DESCRIPTION = "The core is a beach ball. It came down in 1974, and they use it for the sun. Everybody is fine. That is what people do not know about quicksand. You go down very slowly, with one arm up, and somebody goes home to tell your wife, and then your feet come through and there is a man with a chair. There is a camel. There is a small aeroplane. There are two explorers who have been looking for each other since before the war, and they have the next chairs, and they have not been introduced. It does come down on you a bit, the sand. You get it in the sandwiches. There is somebody arriving now. You can see the boots. Nobody shouts, because it only makes them kick. They have put the kettle on."
ORIGIN = {
    "maker": "a beach ball",
    "today": "that they use for the sun",
    "needs": "a great striped beach ball with a cap at the top, a ceiling of sand in ripples with pairs of boots and one camel's legs coming through it, thin falls of sand with a heap under each, deckchairs in rows with people in them, a camel standing, a small aeroplane with its nose in the ground, a signpost, a kettle on a stove, a man in a sun hat seen from behind holding a chair",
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


def ball(w):
    w.part = "cap of the beach ball"; ax = W.unit(np.array([0.34, 0.52, 0.80])); [w.ring(ax * 512, ax, r, 42, 24, max(6, int(r / 6.5)), JADE) for r in (26, 70)]; e = W.unit(np.cross(ax, X)); g = np.cross(ax, e)

    w.part = "beach ball"; shell(w, lambda d: RUBY if int((math.atan2(d @ g, d @ e) + math.pi) / (2 * math.pi) * 10) % 2 else W.BLUE, 27, 480.0, 58)


def boots(w, c, t, r):
    w.part = "leg coming through"; f = W.unit(np.array([r.normal(), 0, r.normal()])); s = np.cross(UP, f)
    for v in (-1, 1): L = r.uniform(70, 150); b = c + s * 30 * v; w.part = "leg coming through"; w.rod([b, b - UP * L], 34, 34, 36, t, normal=f); w.part = "boot"; q = b - UP * (L + 16); [w.ring(q, UP, 16, 34, 30, 7, W.BLUE), w.rod([q - UP * 16 - f * 16, q - UP * 16 + f * 56], 38, 22, 36, W.BLUE, normal=UP)]


def ceiling(w):
    r = np.random.default_rng(31); w.part = "ripple of the sand"
    for m, R in enumerate(range(40, 900, 66)):
        n = max(6, int(2 * math.pi * R / 74)); y = 640 + 34 * math.sin(m * 1.25)
        if R > 760: y = min(y, math.sqrt(1130 ** 2 - (R + 50) ** 2) - 24)
        for i in range(n): a = 2 * math.pi * (i + 0.5 * (m % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * R + UP * (y + 14 * math.sin(3 * a + m)), W.unit(UP + o * 0.45 * math.cos(m * 1.25)), o, (68, 26, 2 * math.pi * R / n - 6), GOLD if m % 3 else JADE)
    for i, (a, R) in enumerate(((0.45, 560), (-0.5, 610), (1.2, 640), (1.9, 520), (2.6, 640), (-1.25, 600), (-2.0, 660), (-2.75, 540), (0.0, 760), (0.62, 760), (-0.62, 760), (0.3, 700), (-0.28, 740))): boots(w, np.array([math.sin(a) * R, 610 - 50 * (R > 690), math.cos(a) * R]), (RUBY, JADE)[i % 2], r)
    w.part = "leg of the camel coming through"; c = np.array([-560.0, 610, 330.0]); [(w.rod([c + np.array([x, 0, z]), c + np.array([x + 8, -90, z]), c + np.array([x, -180, z])], 30, 30, 42, GOLD, normal=Z), w.ring(c + np.array([x, -194, z]), UP, 20, 25, 18, 8, W.BLUE)) for x in (-80, 80) for z in (-34, 34)]
    w.part = "fall of sand"
    for i in range(16):
        a = 2 * math.pi * (i + 0.5) / 16; R = 800 + 60 * (i % 2)
        if abs((a + math.pi) % (2 * math.pi) - math.pi) < 0.8: continue
        o = np.array([math.sin(a), 0, math.cos(a)]); w.part = "fall of sand"; [w.rod([o * R + s * 1.0 + UP * 560, o * R + s * 1.0 + UP * (GROUND + 110)], 17, 15, 54, GOLD, normal=o) for q, s in enumerate((np.cross(UP, o) * -20, np.cross(UP, o) * 20))]; w.part = "heap of sand"; [w.ring(o * R + UP * (GROUND + 28 + 28 * m), UP, 112 - 32 * m, 44, 26, max(6, int((112 - 32 * m) / 7.5)), GOLD) for m in range(4)]


def chair(w, c, f, t, who, j):
    f = W.unit(np.array([f[0], 0, f[2]])); s = np.cross(UP, f); w.part = "deckchair"; [w.plate(c + f * (34 - 38 * m) + UP * (46 + (0, 4, 34, 74, 114)[m]), W.unit(UP + f * (0.1, 0.2, 1.3, 2.2, 2.2)[m]), s, (42, 13, 88), (t, W.BLUE)[m % 2]) for m in range(5)]; w.part = "frame of a deckchair"; [(w.rod([c + s * 52 * v + f * 70 + UP * 6, c + s * 52 * v - f * 122 + UP * 170], 13, 13, 50, JADE, normal=s), w.rod([c + s * 52 * v - f * 90 + UP * 6, c + s * 52 * v + f * 40 + UP * 60], 13, 13, 50, JADE, normal=s)) for v in (-1, 1)]
    if who: w.part = "somebody in a deckchair"; q = c + UP * 86 - f * 6; tt = (JADE, RUBY, GOLD)[j % 3]; [w.ring(q + (UP * 26 - f * 11) * m, W.unit(UP - f * 0.4), 27, 24, 17, 8, tt) for m in range(3)]; [w.rod([q + s * 16 * v, q + s * 16 * v + f * 76 - UP * 8, q + s * 16 * v + f * 88 - UP * 66], 19, 19, 32, W.BLUE, normal=s) for v in (-1, 1)]; w.part = "head of somebody"; [w.ring(q + UP * (84 + 17 * m) - f * 34, UP, 19, 18, 16, 7, W.BLUE) for m in range(2)]; w.part = "sun hat"; [w.ring(q + UP * (118 + 12 * m) - f * 34, UP, (40, 18)[m], 20, 12, (12, 7)[m], GOLD if tt is not GOLD else RUBY) for m in range(2)]


def village(w):
    walker(w, np.array([-345.0, GROUND + 16, 725.0]), np.array([0.42, 0, -0.9]), 1.5, JADE, W.BLUE, GOLD, (30, 60), "man with the chairs"); chair(w, np.array([-175.0, -560.0, 720.0]), (-0.3, 0, 1), RUBY, False, 0); j = 0
    for R, n in ((640, 12), (0, 0)):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n; d = (a + math.pi) % (2 * math.pi) - math.pi; j += 1
            if abs(d) < 0.7 or 1.4 < d < 2.2: continue
            o = np.array([math.sin(a), 0, math.cos(a)]); chair(w, o * R + UP * (GROUND + 18), o, (RUBY, GOLD)[i % 2], i % 4 != 3, j)
    c = np.array([395.0, GROUND + 20, 640.0]); f = W.unit(np.array([-0.95, 0, 0.3])); s = np.cross(UP, f); w.part = "camel"; [w.ring(c + UP * 178 + f * 30 * m, f, r, 28, 26, int(r / 4.6), GOLD) for m, r in ((-3, 34), (-2, 52), (-1, 58), (0, 54), (1, 58), (2, 48))]; [w.ring(c + UP * (244 + 22 * q) + f * v, UP, 30 - 11 * q, 24, 22, 9 - 2 * q, GOLD) for v in (-42, 34) for q in range(2)]; [w.rod([c + f * x + s * 32 * v + UP * 140, c + f * (x + 7) + s * 32 * v + UP * 70, c + f * x + s * 32 * v + UP * 4], 24, 24, 38, GOLD, normal=s) for x in (-74, 58) for v in (-1, 1)]; w.rod([c + f * 80 + UP * 176, c + f * 128 + UP * 166, c + f * 156 + UP * 214, c + f * 152 + UP * 268], 34, 34, 32, GOLD, normal=s); w.part = "head of the camel"; h = c + f * 164 + UP * 288; [w.ring(h + f * 24 * (m - 1), f, (22, 21, 17)[m], 22, 19, 8, GOLD) for m in range(3)]; w.part = "saddle"; [w.plate(c + UP * 212 + s * 52 * v + f * 26 * (q - 0.5), W.unit(s * v + UP * 0.6), f, (62, 14, 25), (RUBY, JADE)[q]) for v in (-1, 1) for q in range(2)]
    c = np.array([700.0, -330.0, -250.0]); f = W.unit(np.array([0.2, -0.75, 0.62])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "small aeroplane"; [w.ring(c - f * 44 * m, f, 56 - 5 * m, 42, 26, 11, RUBY) for m in range(8)]; [w.plate(c - f * 60 + u * 44 * v + s * x, u, s, (92, 16, 66), W.BLUE) for v in (-1.6, 1.6) for x in range(-210, 211, 70) if abs(x) > 40 or v > 0]; [w.plate(c - f * 330 + s * x, u, s, (56, 14, 54), JADE) for x in (-60, 60)]; w.plate(c - f * 330 + u * 58, s, u, (60, 14, 60), JADE)
    c = np.array([-640.0, GROUND + 20, 280.0]); w.part = "signpost"; w.rod([c, c + UP * 270], 22, 22, 50, W.BLUE, normal=Z); [w.rod([c + UP * (250 - 52 * m) - X * 10 * v, c + UP * (256 - 52 * m) + X * 110 * v], 36, 14, 38, (RUBY, JADE, GOLD)[m], normal=W.unit(np.array([0.5, 0, 0.8]))) for m, v in enumerate((1, -1, 1))]
    c = np.array([110.0, GROUND + 30, 830.0]); w.part = "stove"; [w.ring(c + UP * 26 * m, UP, 44, 26, 18, 10, RUBY) for m in range(2)]; w.part = "kettle"; [w.ring(c + UP * (56 + 21 * m), UP, (34, 32, 20)[m], 21, 17, 9, W.BLUE) for m in range(3)]; w.rod([c + UP * 70 + X * 36, c + UP * 104 + X * 68], 14, 14, 24, W.BLUE, normal=Z); w.part = "floor under the sand"; ground(w, lambda m, q: GOLD if (m + q) % 2 else JADE if m % 2 else W.BLUE)


def build(w):
    ball(w)
    village(w)
    ceiling(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "cap of the beach ball", "beach ball", "head of a man with the chairs", "hat of a man with the chairs", "man with the chairs", "leg of a man with the chairs", "arm of a man with the chairs", "head of the camel", "saddle", "camel", "kettle", "stove", "sun hat", "head of somebody", "somebody in a deckchair", "deckchair", "frame of a deckchair", "small aeroplane", "signpost", "boot", "leg coming through", "leg of the camel coming through", "fall of sand", "heap of sand", "ripple of the sand", "floor under the sand")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Swings", "membrane": "Contours", "cytoplasm": ("Grain", "streams"), "sky": "Dawn"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Lycosa", "element": "Mass", "count": 3},
    {"species": "Gallus", "element": "Time", "count": 3},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Macaw", "element": "Space", "count": 4},
]
HIVES = []
