"""The Larder, which is what they call the third chamber, and it is only a name."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "stonefood"
SEED = 6046
NAME = "He Has Sharpened His Knife Twice"
DESCRIPTION = "The core is a fried egg. It is not, it is a stone. It is where a drip has landed in the same place for sixty thousand years and gone yellow in the middle. They have got bacon in here as well, great long bits of it, hanging up, with stripes in. There is a cauliflower the size of a sofa. There is a ham. And they put it all in the leaflet, with pictures, and a chef saw it. He is a very famous one. He has come on the train with his own pan. He has laid a table for sixty. He has got his good hat on. He has been at the bacon since nine o'clock, and he says that it wants resting. He has tried the egg from the side. He has bent two spoons, and he has sent for a bigger pan. The guide has not said anything. He does not know how you would put it. And there is a small boy who has got his tongue out, he had a go when nobody was looking, and he says that it wants salt. The chef looked at him. He had a go himself. He says that the boy is quite right."
ORIGIN = {
    "maker": "a fried egg",
    "today": "that is a stone",
    "needs": "a great round fried egg with a yellow middle and a wavy white edge, long striped curtains of bacon that hang all round the cave, a cauliflower, a large ham, hanging stones like sausages in strings, a long table that goes round the cave with plates on it, a chef seen from behind with a tall hat and a knife, a frying pan as big as a cart wheel, a bent spoon, a salt pot",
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
    f = W.unit(np.array([f[0], 0, f[2]])); s = np.cross(UP, f); w.part = "leg of a " + name; [w.rod([c + s * 17 * v * k + f * 14 * v * k, c + s * 17 * v * k + UP * 62 * k], 22 * k, 24 * k, 30 * k, t2, normal=f) for v in (-1, 1)]; w.part = name; [w.ring(c + UP * (76 + 24 * m) * k, UP, (34, 37, 36, 28)[m] * k, 22 * k, 18 * k, 9, t) for m in range(4)]; w.part = "head of a " + name; [w.ring(c + UP * (182 + 21 * m) * k, UP, (22, 25)[m] * k, 19 * k, 18 * k, 7, W.BLUE) for m in range(2)]; w.part = "hat of a " + name; [w.ring(c + UP * (224 + 17 * m) * k, UP, (34, 21)[m] * k, 15 * k, (24, 18)[m] * k, 8, hat) for m in range(2 if hat is not None else 0)]
    w.part = "arm of a " + name; [w.rod([c + UP * 146 * k + s * 38 * v * k, c + UP * (146 + arms[i] * 0.5) * k + s * 50 * v * k + f * 24 * k, c + UP * (146 + arms[i]) * k + s * 34 * v * k + f * 62 * k], 17 * k, 17 * k, 28 * k, t, normal=s) for i, v in enumerate((-1, 1))]


def stone(w, base, up, n, r, h, t, name):
    w.part = name
    for j in range(n): q = j / max(1, n - 1); w.ring(base + up * h * (j + 0.5), up, max(12, r * (1 - q) ** 0.8 * (1 + 0.16 * math.sin(j * 2.3 + r)) + 8), h * 0.93, max(12, 26 * (1 - 0.5 * q)), max(5, round(3 + r * (1 - q) / 9)), t[j % len(t)])


def egg(w):
    w.part = "middle of the egg"; d0 = W.unit(np.array([0.10, 0.06, 1.0])); e = W.unit(np.cross(UP, d0)); u = np.cross(d0, e)
    for r, z, n in ((0.0, 566, 1), (0.092, 562, 6), (0.184, 554, 12), (0.276, 542, 18), (0.368, 528, 24)):
        for i in range(n): h = 2 * math.pi * (i + 0.5 * (n % 2)) / n; d = W.unit(d0 * math.sqrt(1 - r * r) + (e * math.cos(h) + u * math.sin(h)) * r); v = -e * math.sin(h) + u * math.cos(h); w.plate(d * z, d, W.unit(v - d * (v @ d)), (49, 40, min(49, 2 * math.pi * r * z / n * 0.95) if n > 1 else 49), GOLD)
    w.part = "shine on the egg"; [w.plate(q * 588, q, W.unit(X - q * q[0]), (22, 14, 40), W.BLUE) for q in [W.unit(d0 + e * (0.16 + 0.07 * i) + u * (0.20 - 0.05 * i)) for i in range(3)]]
    w.part = "crisp edge of the egg"; n = 54
    for i in range(n):
        h = 2 * math.pi * i / n; r = 0.80 + 0.075 * math.sin(3 * h + 0.6) + 0.04 * math.sin(7 * h); d = np.array([math.cos(h) * r, math.sin(h) * r, 0]); d[2] = math.sqrt(1 - d @ d); v = np.array([-math.sin(h), math.cos(h), 0]); w.plate(d * 512, d, W.unit(v - d * (v @ d)), (44, 52, 2 * math.pi * r * 512 / n * 0.92), GOLD if i % 6 == 0 else W.BLUE)
    w.part = "plate under the egg"; shell(w, lambda d: W.BLUE if d[2] > 0.58 + 0.10 * math.sin(3 * math.atan2(d[1], d[0]) + 0.6) - 0.10 else RUBY, 27, 474.0, 56)


def larder(w):
    w.part = "bacon"
    for i in range(34):
        a = 0.84 + (2 * math.pi - 1.68) * i / 33; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); R = 790 + 46 * (i % 2); top = 470 - 60 * math.sin(i * 1.9); L = 560 + 70 * math.sin(i * 2.7); m = 8
        if i % 6 == 4:
            w.part = "string of sausages"
            for j in range(5): w.ring(o * R + UP * (top - 60 - 118 * j) + s * 14 * (-1) ** j, UP, 19, 84, 26, 7, RUBY); w.plate(o * R + UP * (top - 118 - 118 * j), o, UP, (12, 12, 22), GOLD)
            continue
        w.part = "bacon"
        for j in range(m):
            y = top - L * (j + 0.5) / m; g = 26 * math.sin(j * 1.25 + i)
            for b, t in ((-42, (RUBY, GOLD, RUBY, JADE)[i % 4]), (-14, W.BLUE), (14, (RUBY, GOLD, RUBY, JADE)[i % 4]), (42, W.BLUE)): w.plate(o * (R + g) + s * b + UP * y, W.unit(o + 0.42 * math.cos(j * 1.25 + i) * UP), W.unit(UP - 0.42 * math.cos(j * 1.25 + i) * o), (26, 14, L / m * 0.95), t)
    w.part = "long table"; n = 44; R = 662
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n; o = np.array([math.sin(a), 0, math.cos(a)])
        if o[2] > 0.60: continue
        w.part = "long table"; w.plate(o * R + UP * (GROUND + 128), UP, np.cross(UP, o), (110, 18, 2 * math.pi * R / n * 0.94), W.BLUE); w.plate(o * (R - 54) + UP * (GROUND + 100), o, np.cross(UP, o), (36, 9, 2 * math.pi * R / n * 0.94), JADE if i % 2 else W.BLUE); w.part = "plate on the table"; w.ring(o * R + UP * (GROUND + 144), UP, 23, 9, 17, 10, GOLD)
    for i, d in enumerate(W.fibonacci(560)):
        if d[1] > 0.70 and not (d[2] > 0 and abs(d[0]) < 0.36): stone(w, d * 1085, -UP, 3 + (i * 7) % 4, 32 + 6 * (i % 3), 48, ((W.BLUE, JADE, W.BLUE), (W.BLUE, W.BLUE, JADE))[i % 2], "stone that hangs")
    c = np.array([-690.0, GROUND + 50, -330.0]); w.part = "cauliflower"; [w.ring(c + UP * (110 + 26 * math.sin(i)) + q * 84, W.unit(q + 0.6 * UP), 17, 44, 28, 8, W.BLUE) for i, q in enumerate(W.fibonacci(20)) if q[1] > -0.25]; w.part = "leaf of the cauliflower"; [w.plate(c + UP * 74 + np.array([math.cos(h), 0, math.sin(h)]) * 120, W.unit(np.array([math.cos(h), -0.35, math.sin(h)])), W.unit(UP + 0.35 * np.array([math.cos(h), 0, math.sin(h)])), (72, 15, 118), JADE) for h in np.arange(9) * 2 * math.pi / 9]


def front(w):
    c = np.array([-345.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); walker(w, c, f, 1.5, W.BLUE, RUBY, None, (100, 70), "chef"); s = np.cross(UP, f); w.part = "tall hat of the chef"; [w.ring(c + UP * (326 + 40 * j), UP, (44, 46, 62)[j], 38, 26, (12, 12, 15)[j], (GOLD, W.BLUE, W.BLUE)[j]) for j in range(3)]; p = c + f * 160 + UP * 268 + s * 62; w.part = "knife"; w.plate(p, s, UP, (24, 18, 50), RUBY); w.plate(p + UP * 78, s, UP, (40, 9, 100), GOLD)
    k = np.array([385.0, GROUND + 24, 655.0]); m = W.unit(UP + 0.55 * Z); e = W.unit(np.cross(m, X)); q = k + UP * 74; w.part = "frying pan"; w.ring(q + m * 18, m, 104, 40, 20, 24, JADE); [w.plate(q + X * 58 * i + e * 58 * j, m, X, (54, 14, 54), JADE) for i in (-1, 0, 1) for j in (-1, 0, 1)]; w.part = "handle of the frying pan"; w.rod([q + X * 122 + m * 24, q + X * 250 + m * 44], 28, 20, 44, GOLD)
    w.part = "stand of the frying pan"; w.ring(k + UP * 8, UP, 60, 26, 24, 14, W.BLUE); b = np.array([75.0, GROUND + 24, 735.0]); w.part = "salt pot"; [w.ring(b + UP * (20 + 36 * j), UP, (30, 26)[j], 34, 18, 10, W.BLUE) for j in range(2)]; w.ring(b + UP * 88, UP, 17, 22, 22, 9, RUBY); w.part = "bent spoon"; w.plate(b + X * 84 + UP * 8, UP, X, (13, 12, 58), GOLD); w.plate(b + X * 126 + UP * 26, W.unit(UP - X), W.unit(UP + X), (13, 12, 42), GOLD); w.plate(b + X * 146 + UP * 66, X, UP, (38, 13, 44), GOLD)
    w.part = "floor of the cave"; ground(w, lambda m, q: JADE if (m * 2 + q) % 5 == 0 else W.BLUE)


def build(w):
    egg(w)
    front(w)
    larder(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shine on the egg", "middle of the egg", "crisp edge of the egg", "plate under the egg", "knife", "tall hat of the chef", "head of a chef", "chef", "leg of a chef", "arm of a chef", "frying pan", "handle of the frying pan", "stand of the frying pan", "salt pot", "bent spoon", "plate on the table", "long table", "leaf of the cauliflower", "cauliflower", "string of sausages", "bacon", "stone that hangs", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Slices", "cytoplasm": ("Spoon", "layers"), "sky": "Pleats"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Gallus", "element": "Space", "count": 3},
]
HIVES = []
