"""The school behind the sky where the thunder is taught."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "doinghisbest"
SEED = 5641
NAME = "He Is Only Little and He Is Doing His Best"
DESCRIPTION = "The core is a very small storm, and it is his first day. The others are great black ones in the back row, with moustaches. They have done a crash. They have done a roll that went on for a quarter of a mile and brought a chimney down. And now he has got up on the box, and taken a breath, and gone quite purple, and what has come out is a sort of a pop. A dog looked up. It was only the one dog, but it did look up, and it went under the table. They have told him about it. He has been very quiet since, and he has put his hand up, and he has asked if he could possibly have its address, because he would like to write and say sorry, and also, would it mind if he did it again."
ORIGIN = {
    "maker": "a very small storm",
    "today": "who is on his first day",
    "needs": "a small round storm with puffed cheeks whose head is the core, a school cap, a tuft of cloud, one very small flash, a box that he stands on, six great black clouds with moustaches, forks of lightning, a teacher who is an owl with a stick, a dog under a table with its paws over its ears and a floor of cloud",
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


def small(w):
    w.part = "eye of the small storm"
    for e in (-1, 1): disc(w, 0.27 * e, 0.10, ((62, 27, W.BLUE), (36, 23, W.BLUE), (14, 24, GOLD)), 510)
    w.part = "eyebrow of the small storm"; [lay(w, [(e * (0.12 + 0.075 * t), 0.40 - 0.028 * t) for t in range(5)], 27, W.BLUE, 516) for e in (-1, 1)]
    w.part = "cheek that is puffed out"
    for e in (-1, 1): d = F(0.47 * e, -0.17); [w.ring(d * l, d, r, 24, 30, max(6, r // 5), JADE if r > 90 else W.BLUE) for r, l in ((116, 512), (92, 534), (64, 550), (34, 560))]
    w.part = "mouth of the small storm"; d = F(0, -0.22); w.ring(d * 520, d, 38, 28, 20, 12, GOLD); w.part = "very small flash"; P = [d * 545 + v for v in (np.array([0, 0, 0.0]), np.array([22, -30, 26.0]), np.array([-14, -46, 44.0]), np.array([12, -86, 72.0]))]; w.rod(P, 16, 13, 34, GOLD, normal=Z)
    w.part = "school cap"; [w.ring(UP * (372 + 34 * m), UP, (372, 356, 322, 262)[m], 31, 26, (44, 42, 38, 31)[m], (GOLD, JADE, GOLD, JADE)[m]) for m in range(4)]; [w.ring(UP * 500, UP, 210 - 56 * m, 22, 52, max(6, 26 - 7 * m), GOLD if m % 2 else JADE) for m in range(4)]; [w.plate(np.array([math.sin(a), 0, math.cos(a)]) * 436 + UP * 366, W.unit(UP + Z * 0.2), np.array([math.sin(a), 0, math.cos(a)]), (44, 15, 96), JADE) for a in np.linspace(-0.62, 0.62, 13)]; w.ring(UP * 528, UP, 22, 24, 20, 8, W.BLUE)
    w.part = "tuft of cloud"
    for e in (-1, 1): [orb(w, np.array([(520.0 + 34 * m) * e, -250 - 80 * m, 60]), 56 - 6 * m, 18, W.BLUE, 13) for m in range(2)]
    w.part = "small storm"; shell(w, lambda d: None if d[1] > 0.74 else RUBY, 23, 484.0, 68)
    w.part = "box that he stands on"; [w.plate(np.array([90.0 * i, -535, 330 + 0 * i]), Z, UP, (86, 17, 84), GOLD if i % 2 else W.BLUE) for i in range(-3, 4)]; [w.plate(np.array([90.0 * i, -486 - 0.0, 290.0]), UP, X, (72, 15, 86), GOLD) for i in range(-3, 4) if abs(i) > 0 or True]


def big(w):
    r = np.random.default_rng(6)
    for q, (x, y, z) in enumerate(((760.0, -130.0, 120.0), (740.0, 270.0, 60.0), (500.0, 620.0, -60.0), (-760.0, -130.0, 120.0), (-740.0, 270.0, 60.0), (-500.0, 620.0, -60.0))):
        c = np.array([x, y, z]); f = W.unit(np.array([0, 0, 1060.0]) - c); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of a black cloud"; [w.ring(c + f * 122 + s * 36 * e + u * 26, f, 20, 15, 15, 10, W.BLUE) for e in (-1, 1)]; [w.plate(c + f * 126 + s * 36 * e + u * 56, f, W.unit(s - u * 0.4 * e), (13, 14, 52), GOLD) for e in (-1, 1)]
        w.part = "moustache of a black cloud"; [w.rod([c + f * 130 + s * 7 * e - u * 14, c + f * 130 + s * 52 * e - u * 30, c + f * 122 + s * 92 * e - u * 12, c + f * 112 + s * 112 * e + u * 20], 24, 16, 36, W.BLUE if q % 2 else GOLD, normal=f) for e in (-1, 1)]; w.part = "mouth of a black cloud"; w.ring(c + f * 124 - u * 58, f, 21, 15, 15, 9, GOLD); w.part = "great black cloud"
        for d, k in ((np.zeros(3), 104), (s * 104 - u * 16, 66), (-s * 104 - u * 16, 66), (u * 92 + s * 30, 58), (u * 78 - s * 48, 52)):
            [w.plate(c + d + g * k, g, UP + 0.1 * X, (k * 0.44, 13, k * 0.44), JADE if q % 2 else (RUBY if i % 3 else JADE)) for i, g in enumerate(W.fibonacci(46 if k > 90 else 28)) if g @ f > -0.35 and np.linalg.norm(c + d + g * k) < 1010]
    w.part = "fork of lightning"
    for x, y, z in ((560.0, 480.0, 60.0), (-610.0, 480.0, 60.0), (700.0, -260.0, 170.0), (-756.0, -260.0, 170.0)):
        o = np.array([x, y, z]); e = 1 if x > 0 else -1; P = [o, o + np.array([46 * e, -62, 0.0]), o + np.array([-4 * e, -84, 0.0]), o + np.array([48 * e, -170, 0.0]), o + np.array([14 * e, -186, 0.0]), o + np.array([56 * e, -280, 0.0])]; w.rod(P, 25, 13, 46, GOLD, normal=Z)


def school(w):
    h = np.array([355.0, -190.0, 660.0]); f = W.unit(np.array([-0.40, 0.10, 0.91])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of the teacher"; [w.ring(h + f * (72 + 4 * (r2 < 30)) + s * 36 * e + u * 12, f, r2, 15, b, k, t) for e in (-1, 1) for r2, b, k, t in ((42, 17, 16, GOLD), (25, 15, 11, W.BLUE))]; [w.plate(h + f * 80 + s * 34 * e + u * 12, f, u, (16, 14, 16), RUBY) for e in (-1, 1)]
    w.part = "beak of the teacher"; [w.plate(h + f * (84 + 6 * m) - u * (18 + 16 * m), f, s, (15, 17, 28 - 9 * m), GOLD) for m in range(3)]; w.part = "flat hat of the teacher"; w.ring(h + u * 66, u, 62, 26, 18, 16, RUBY); [w.plate(h + u * 88 + s * 48 * i + f * 48 * j, u, f, (46, 13, 46), RUBY) for i in (-1, 0, 1) for j in (-1, 0, 1)]; w.rod([h + u * 98, h + u * 98 + s * 78, h + u * 40 + s * 96], 9, 9, 36, GOLD, normal=f)
    w.part = "teacher"; orb(w, h, 72, 32, JADE, 13); [w.ring(h - UP * (80 + 32 * m), UP, (84, 96, 106, 114, 120, 122, 122, 118, 112, 102, 90)[m], 28, 20, 20, JADE if m % 2 else W.BLUE) for m in range(11)]; w.part = "wing of the teacher"; g = h - s * 176 - UP * 130 + f * 60; w.rod([h - s * 112 - UP * 120, h - s * 156 - UP * 176, g], 46, 20, 46, JADE, normal=f); w.rod([h + s * 126 - UP * 120, h + s * 154 - UP * 230, h + s * 138 - UP * 320], 46, 20, 50, JADE, normal=f); w.part = "stick"; e = W.unit(np.array([-0.35, 0.9, 0.1])); w.rod([g + e * 20, g + e * 230], 10, 10, 50, GOLD, normal=f)
    h = np.array([-355.0, -350.0, 670.0]); f = W.unit(np.array([0.36, 0.42, 0.84])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of the dog"; [w.ring(h + f * 78 + s * 32 * e + u * 24, f, 21, 15, 15, 10, W.BLUE) for e in (-1, 1)]; [w.plate(h + f * 82 + s * 32 * e + u * 20, f, u, (14, 13, 15), RUBY) for e in (-1, 1)]; w.part = "nose of the dog"; [w.ring(h + f * (82 + 21 * m) - u * (22 + 3 * m), f, 38 - 5 * m, 20, 17, 12, W.BLUE if m < 2 else RUBY) for m in range(3)]
    w.part = "dog under the table"; orb(w, h, 78, 40, GOLD, 13); w.part = "paw over an ear"; [w.rod([h + s * 96 * e - u * 60 + f * 30, h + s * 128 * e + u * 20 + f * 30, h + s * 92 * e + u * 84 + f * 24], 42, 28, 42, GOLD, normal=f) for e in (-1, 1)]; w.part = "dog under the table"; [w.ring(h - UP * (92 + 26 * m) - Z * (20 + 34 * m), W.unit(UP + Z * 0.5), 88 + 9 * m, 26, 19, 17, GOLD if m % 2 else W.BLUE) for m in range(4)]
    w.part = "table"; c = np.array([-355.0, -178.0, 650.0]); [w.plate(c + X * 78 * i + Z * 84 * j, UP, X, (80, 17, 74), JADE if (i + j) % 2 else W.BLUE) for i in (-1.5, -0.5, 0.5, 1.5) for j in (-1, 0, 1)]; [w.rod([c + X * 142 * e + Z * z - UP * 14, c + X * 142 * e + Z * z - UP * 390], 22, 22, 62, JADE, normal=Z) for e in (-1, 1) for z in (-100, 100)]
    w.part = "floor of cloud"; ground(w, lambda m, q: (W.BLUE, JADE, RUBY, GOLD)[(q // 2 + m) % 4])


def build(w):
    small(w)
    big(w)
    school(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "very small flash", "mouth of the small storm", "eye of the small storm", "eyebrow of the small storm", "cheek that is puffed out", "school cap", "tuft of cloud", "small storm", "box that he stands on", "eye of the teacher", "beak of the teacher", "flat hat of the teacher", "stick", "teacher", "wing of the teacher", "eye of the dog", "nose of the dog", "paw over an ear", "table", "dog under the table", "eye of a black cloud", "moustache of a black cloud", "mouth of a black cloud", "fork of lightning", "great black cloud", "floor of cloud")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Storm", "membrane": "Lightning", "cytoplasm": ("Rain", "streams"), "sky": "Stormfront"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Dragonfly", "element": "Time", "count": 4},
    {"species": "Egret", "element": "Charge", "count": 4},
    {"species": "Osprey", "element": "Space", "count": 4},
]
HIVES = []
