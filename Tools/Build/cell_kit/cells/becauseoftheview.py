"""A suit of armour on the stairs of a big house, with a family in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "becauseoftheview"
SEED = 5636
NAME = "Grandfather Has the Helmet, Because of the View"
DESCRIPTION = "The core is behind the visor. Nobody has been in there for five hundred years, it says so on the card. They are dormice, and they have it on four floors, with the kitchen in the left boot, and a lift that runs on string. On Sundays when the house is open they wave the arm. It takes six of them on the string. They only ever do it when there is just the one person looking. He is a quiet man in a mackintosh. The first time, he looked round to see whether anybody else saw, and nobody did, and he went down and had his tea, and he did not say a word to a soul. He has bought a ticket for the year. The week after that he waved back."
ORIGIN = {
    "maker": "behind the visor",
    "today": "where nobody has been for five hundred years",
    "needs": "a helmet as big as a house with its visor up and the core inside, a plume, grandfather who is a dormouse with a telescope on the edge of the visor, shoulder plates, one iron arm that waves on a string over a wheel, six dormice on the string, a big dormouse with a lamp, a man in a mackintosh and a hat, a staircase with a rail, pictures in frames and a floor of black and white",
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


def dorm(w, h, f, k, t, nm, nose=RUBY):
    f = W.unit(np.asarray(f, float)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of a dormouse"; [w.ring(h + (f * 44 + s * 22 * e + u * 9) * k, f, 12 * k, 12 * k, 11 * k, max(6, int(7 * k)), RUBY if t != RUBY else W.BLUE) for e in (-1, 1)]
    w.part = nm; [w.ring(h + (f * (50 + 15 * m) - u * (10 + 3 * m)) * k, f, (23 - 6 * m) * k, 15 * k, 12, max(6, int((10 - 2 * m) * min(1.3, k))), W.BLUE if t != W.BLUE else GOLD) for m in range(2)]; w.ring(h + (f * 80 - u * 14) * k, f, 7 * k, 11 * k, 7 * k, 6, nose); orb(w, h, 46 * k, max(14, int(22 * k)), t, 11)
    for e in (-1, 1): [w.ring(h + (s * 42 * e + u * 45 - f * 6) * k, W.unit(f + s * 0.2 * e), r * k, 12, b * k, max(6, int(9 * min(1.3, k))), c) for r, b, c in ((27, 14, t), (11, 15, nose))]
    return f, s, u


def armour(w):
    dm = dorm(w, np.array([70.0, 70.0, 560.0]), (0.05, 0.0, 1.0), 1.25, GOLD, "grandfather"); w.part = "telescope"; d = W.unit(np.array([-0.62, 0.14, 0.77])); o = np.array([20.0, 62.0, 628.0]); [w.ring(o + d * (20 + 46 * m), d, 15 + 5 * m, 43, 11, 8 + m, RUBY if m % 2 else W.BLUE) for m in range(4)]
    w.part = "edge of the visor"; E = [F(x, y) * 520 for x, y in ((-0.72, 0.02), (-0.36, -0.07), (0, -0.10), (0.36, -0.07), (0.72, 0.02), (0.76, 0.24), (0.62, 0.44), (0.3, 0.52), (0, 0.54), (-0.3, 0.52), (-0.62, 0.44), (-0.76, 0.24), (-0.72, 0.02))]; w.rod(E, 34, 30, 60, GOLD, normal=Z)
    w.part = "visor that is up"
    for j in range(5):
        for i in range(-7, 8): d = F(0.11 * i * (1 + 0.05 * j), 0.66 + 0.12 * j); w.plate(d * (560 + 9 * (5 - j)), d, UP, (54, 15, 62), RUBY if (i % 2 and j in (1, 2, 3)) else W.BLUE)
    for e in (-1, 1): c = np.array([512.0 * e, 60, 60]); [w.ring(c + X * e * 10 * m, X * e, 62 - 24 * m, 22, 24, 15 - 5 * m, GOLD if m % 2 == 0 else RUBY) for m in range(2)]
    w.part = "breathing holes"; [w.plate(F(e * (0.13 + 0.13 * i), -0.30 - 0.12 * j) * 512, F(e * (0.13 + 0.13 * i), -0.30 - 0.12 * j), W.unit(UP + X * 0.2 * e), (17, 12, 44), RUBY) for e in (-1, 1) for i in range(5) for j in range(2)]
    w.part = "helmet"; shell(w, lambda d: None if d[2] > 0.2 and abs(math.atan2(d[0], d[2])) < 0.74 and -0.09 < math.asin(d[1]) < 0.52 else JADE if abs(d[0]) < 0.10 else W.BLUE, 25, 488.0, 66); w.part = "ridge of the helmet"; [w.plate(d * 522, X, np.cross(X, d), (34, 20, 56), GOLD) for d in (np.array([0, math.cos(a), math.sin(a)]) for a in np.linspace(-1.7, 0.10, 17))]
    w.part = "plume"
    for q in range(9): a = -0.9 + 0.17 * q; b = np.array([0, 560.0, -90]); w.rod([b + X * 8 * (q - 4), b + UP * 120 + X * 46 * (q - 4) - Z * 20, b + UP * 215 + X * 80 * (q - 4) - Z * 60, b + UP * (225 - 9 * abs(q - 4)) + X * 112 * (q - 4) - Z * 120], 36, 13, 50, RUBY if q % 2 else GOLD, normal=Z)
    w.part = "neck of the armour"; [w.ring(UP * (-420 - 38 * m), UP, (330, 400, 480, 560)[m], 34, 30, (32, 40, 48, 54)[m], (GOLD, W.BLUE, JADE, W.BLUE)[m]) for m in range(4)]
    w.part = "shoulder plate"
    for e in (-1, 1): [w.ring(np.array([(640.0 + 16 * m) * e, -300.0 - 36 * m, 0]), W.unit(UP + X * 0.45 * e), 82 + 15 * m, 32, 24, 17 + 2 * m, (JADE, W.BLUE, JADE, GOLD)[m]) for m in range(4)]
    w.part = "iron arm"; P = [np.array(p) for p in ((-735.0, -230.0, 40.0), (-800.0, -90.0, 80.0), (-820.0, 60.0, 130.0), (-770.0, 200.0, 180.0), (-735.0, 330.0, 210.0))]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        for m in range(3): w.ring(a + (b - a) * (m + 0.5) / 3, W.unit(b - a), 60 - 4 * i, np.linalg.norm(b - a) / 3 - 3, 17, 13, GOLD if m == 2 else (JADE if i % 2 else W.BLUE))
    w.part = "iron hand"; h = np.array([-722.0, 400.0, 222.0]); [w.plate(h + X * 34 * i, Z, UP, (32, 32, 70), GOLD) for i in (-1, 0, 1)]; [w.rod([h + X * 26 * (i - 1.5) + UP * 42, h + X * 36 * (i - 1.5) + UP * 126], 21, 19, 40, W.BLUE, normal=Z) for i in range(4)]; w.rod([h + X * 60, h + X * 116 + UP * 44], 22, 20, 36, W.BLUE, normal=Z)
    w.part = "string"; w.rod([np.array(p) for p in ((-690.0, 330.0, 260.0), (-560.0, 150.0, 390.0), (-470.0, -40.0, 500.0), (-300.0, -330.0, 640.0), (-120.0, -540.0, 760.0), (150.0, -540.0, 830.0))], 8, 8, 44, GOLD, normal=Z)
    for q in range(6): c = np.array([-150.0 + 62 * q, -500.0, 745.0 + 14 * q]); dorm(w, c, (0.75, 0.1, 0.62), 0.50, (JADE, GOLD, W.BLUE)[q % 3], "dormouse on the string")


def stairs(w):
    k = 1.42; h = np.array([352.0, -190.0, 660.0]); f, s, u = look(w, h, (-0.42, 0.26, 0.87), k, GOLD, JADE, "o"); w.part = "hat of the man"; w.ring(h + u * 50 * k, u, 70 * k, 12, 36, 18, RUBY); [w.ring(h + u * (66 + 21 * m) * k, u, (45 - 3 * m) * k, 28, 17, 14, W.BLUE if m == 0 else RUBY) for m in range(3)]
    w.part = "man in a mackintosh"; coat(w, h, k, 8, GOLD, (42, 62, 70, 76, 82, 88, 94, 100), RUBY); arm(w, h, s, 1, f, k, (106, -124, 10), (112, -210, 30), GOLD); g = arm(w, h, s, -1, f, k, (112, -84, 34), (118, 6, 66), GOLD); [w.rod([g + s * 11 * i + u * 10, g + s * 15 * i + u * 46], 9, 9, 32, GOLD, normal=f) for i in (-1.5, -0.5, 0.5, 1.5)]
    h = np.array([-352.0, -185.0, 660.0]); f, s, u = dorm(w, h, (0.40, 0.10, 0.90), 1.9, JADE, "big dormouse"); w.part = "scarf of the dormouse"; [w.ring(h - UP * (84 + 22 * m), UP, 70 + 9 * m, 20, 20, 15, RUBY if m else GOLD) for m in range(2)]; w.part = "big dormouse"
    for m in range(9): R = (82, 96, 108, 116, 120, 120, 114, 102, 84)[m]; [w.plate(h - UP * (134 + 31 * m) + d * R, d, UP, (2 * math.pi * R / 20 - 3, 18, 27), W.BLUE if d @ f > 0.66 else JADE) for d in (np.array([math.cos(a), 0, math.sin(a)]) for a in 2 * math.pi * np.arange(20) / 20)]
    w.part = "tail of the dormouse"; [orb(w, h - UP * 330 - s * (120 + 44 * m) - f * 40 + UP * 26 * m * m * 0.5, 34 + 5 * m, 13, JADE if m % 2 else W.BLUE, 11) for m in range(4)]
    w.part = "lamp"; c = h + f * 146 - UP * 170 + s * 30; [w.ring(c + UP * (22 * m - 30), UP, (30, 34, 34, 24)[m], 19, 10, 10, W.BLUE if m in (1, 2) else GOLD) for m in range(4)]; w.ring(c + UP * 72, f, 22, 9, 9, 9, GOLD)
    w.part = "staircase"
    for q in range(27):
        a = math.pi * (0.88 + 1.24 * q / 26); d = np.array([math.cos(a), 0, math.sin(a)]); y = -540 + 25 * q; g = np.cross(UP, d); R = 830; w.plate(d * R + UP * y, UP, g, (200, 17, 96), RUBY if q % 2 else GOLD); w.plate(d * (R - 90) + UP * (y + 74), d, UP, (15, 15, 118), W.BLUE); w.plate(d * (R - 90) + UP * (y + 146), W.unit(UP - g * 0.24), W.unit(g + UP * 0.24), (32, 20, 98), GOLD)
    w.part = "picture in a frame"
    for q, p, n in back(935.0, 11, 0.92, 2.08):
        y = 60 + 32 * q - 60; c = p + UP * (y + 120); s = np.cross(UP, n)
        if np.linalg.norm(c) > 1010: c = c * 1005 / np.linalg.norm(c)
        [w.plate(c + v * L, n, x_, (24, 24, M), GOLD) for v, L, x_, M in ((UP, 92, s, 170), (-UP, 92, s, 170), (s, 74, UP, 156), (-s, 74, UP, 156))]; [w.plate(c - n * 8 + UP * (54 - 36 * m), n, s, (33, 10, 120), (JADE, RUBY, W.BLUE)[(q + (m > 1)) % 3]) for m in range(4)]; w.ring(c + n * 6 + UP * 18, n, 24, 12, 22, 9, W.BLUE if (q + 0) % 3 != 2 else RUBY); w.plate(c + n * 6 - UP * 38, n, s, (44, 12, 72), RUBY if (q + 1) % 3 != 1 else JADE)
    w.part = "floor of black and white"; ground(w, lambda m, q: (JADE, W.BLUE, RUBY)[(q + m) % 2 if m % 4 else 2])


def build(w):
    armour(w)
    stairs(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of a dormouse", "telescope", "grandfather", "edge of the visor", "breathing holes", "visor that is up", "helmet", "ridge of the helmet", "plume", "neck of the armour", "string", "dormouse on the string", "iron hand", "iron arm", "shoulder plate", "hat of the man", "man in a mackintosh", "lamp", "scarf of the dormouse", "big dormouse", "tail of the dormouse", "staircase", "picture in a frame", "floor of black and white")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Armillary", "membrane": "Dollshouse", "cytoplasm": ("Acorn", "streams"), "sky": "Window"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
