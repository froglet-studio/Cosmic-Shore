"""A long straight street on a Sunday, where everybody is learning to ride a bicycle on the same day."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, seen, line

KEY = "bikeoneleg"
SEED = 5826
NAME = "Have You Got Me"
DESCRIPTION = "The core is the front wheel. It has only just come off its little ones. Have you got me, he says. Yes, says his dad. The whole street is at it. They go round and round, with their knees out, and behind every one of them somebody is running bent double with a hand on the saddle and no breath. Do not look down. Look where you want to go. Everyone who looks at the lamp post goes and rides into the lamp post. Have you got me, he says. Yes, says his dad. It is a bit further off than it was. There is a man at number nine who let go in 1974, and he is standing there yet, with his hand out, and he has never got his face straight again. Have you got me. He has got as far as the pillar box. He thinks he will just look round."
ORIGIN = {
    "maker": "the front wheel",
    "today": "that has only just come off its little ones",
    "needs": "a great wheel with a tyre, spokes and a hub, a fork and handlebars above it with two grips and a bell, a street of houses all the way round, children on bicycles with somebody running behind each, lamp posts, a man seen from behind with his hand out, a pillar box, a pair of little wheels that have come off",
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


def wheel(w):
    w.part = "hub of the wheel"; w.plate(Z * 540, Z, UP, (92, 60, 92), GOLD); [w.plate(np.array([math.cos(b) * 74, math.sin(b) * 74, 512]), Z, np.array([-math.sin(b), math.cos(b), 0]), (34, 44, 44), RUBY) for b in np.arange(8) * math.pi / 4]
    w.part = "spoke of the wheel"
    for i in range(16):
        b = 2 * math.pi * (i + 0.5) / 16 ; u = np.array([math.cos(b), math.sin(b), 0])
        for r in (150, 236, 322, 400): d = W.unit(u * r + Z * math.sqrt(506 ** 2 - r * r)); w.plate(d * 506, d, W.unit(u - d * (u @ d)), (17, 34, 78), W.BLUE if i % 2 else GOLD)
    w.part = "tyre of the wheel"; n = 46; [w.plate(np.array([math.cos(b), math.sin(b), 0]) * 532 + Z * z, np.array([math.cos(b), math.sin(b), 0]), np.array([-math.sin(b), math.cos(b), 0]), (74, 54, 68), RUBY if (i + (z > 0)) % 2 else W.BLUE) for i in range(n) for b in (2 * math.pi * i / n,) for z in (120, 204)]
    w.part = "fork of the bicycle"; [w.rod([np.array([95.0 * v, 40, 596]), np.array([95.0 * v, 330, 620]), np.array([70.0 * v, 640, 420])], 34, 34, 74, GOLD, normal=Z) for v in (-1, 1)]; w.part = "handlebar"; w.rod([np.array([-430.0, 640, 330]), np.array([-250.0, 735, 380]), np.array([0.0, 690, 420]), np.array([250.0, 735, 380]), np.array([430.0, 640, 330])], 40, 40, 74, GOLD, normal=Z); w.part = "grip of the handlebar"; [w.ring(np.array([(455.0 + 42 * m) * v, 624 - 24 * m, 322]), W.unit(np.array([v, -0.5, -0.1])), 34, 40, 26, 8, RUBY) for v in (-1, 1) for m in range(3)]
    w.part = "bell of the bicycle"; [w.ring(np.array([150.0, 800 + 28 * m, 400]), UP, 58 - 21 * m, 26, 20, 11 - 3 * m, JADE) for m in range(3)]; w.part = "rim of the wheel"; shell(w, lambda d: JADE, 27, 480.0, 58)


def rider(w, c, f, t, t2, q):
    s = np.cross(UP, f); w.part = "small wheel"
    for v in (-1, 1): [w.plate(c + f * (62 * v + 46 * math.cos(b)) + UP * (52 + 46 * math.sin(b)), W.unit(f * math.cos(b) + UP * math.sin(b)), W.unit(-f * math.sin(b) + UP * math.cos(b)), (16, 13, 30), W.BLUE) for b in np.arange(9) * 2 * math.pi / 9]
    w.part = "small bicycle"; w.rod([c - f * 60 + UP * 58, c - f * 20 + UP * 118], 13, 13, 34, t2); w.rod([c - f * 20 + UP * 122, c + f * 48 + UP * 122], 13, 13, 32, t2); w.rod([c + f * 64 + UP * 60, c + f * 46 + UP * 150], 13, 13, 30, t2); w.plate(c + f * 44 + UP * 166, UP, s, (14, 14, 104), t2)
    w.part = "child on a bicycle"; [w.plate(c - f * (18 - 13 * m) + UP * (150 + 34 * m), W.unit(UP + f * 0.4), s, (40, 32, 54), t) for m in range(3)]; w.ring(c + f * 22 + UP * 266, UP, 22, 46, 20, 7, GOLD if t != GOLD else W.BLUE); [w.plate(c + f * 14 + s * 52 * v + UP * 116, W.unit(s * v), W.unit(UP + f * 0.3), (22, 18, 58), t) for v in (-1, 1)]
    b = c - f * 205; w.part = "somebody running behind"; [w.plate(b + f * 34 * v + s * 16 * v + UP * 46, s, W.unit(UP + f * 0.55 * v * q), (24, 24, 90), t2) for v in (-1, 1)]; [w.plate(b + f * (6 + 30 * m) + UP * (118 + 30 * m), W.unit(UP + f * 0.9), s, (42, 32, 60), t2 if t2 != t else W.BLUE) for m in range(3)]; w.ring(b + f * 108 + UP * 226, UP, 22, 44, 20, 7, GOLD if t2 != GOLD else W.BLUE); w.rod([b + f * 88 + UP * 168, b + f * 172 + UP * 142], 16, 16, 44, t2)


def street(w):
    n = 30; w.part = "house in the street"
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n; d = (a + math.pi) % (2 * math.pi) - math.pi
        if abs(d) < 0.62: continue
        o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); L = 2 * math.pi * 1010 / n; t = (JADE, W.BLUE, RUBY)[i % 3]
        for m in range(6):
            y = -470 + 92 * m
            if m in (1, 4) and i % 2: w.part = "window in the street"; w.plate(o * 1005 + UP * y, o, s, (74, 18, 74), GOLD); w.part = "house in the street"; [w.plate(o * 1010 + s * 71 * v + UP * y, o, UP, (54, 28, 87), t) for v in (-1, 1)]
            elif m in (0, 1) and i % 2 == 0: w.part = "door in the street"; w.plate(o * 1000 + UP * y, o, s, (87, 18, 84), GOLD if t != W.BLUE else RUBY); w.part = "house in the street"; [w.plate(o * 1010 + s * 74 * v + UP * y, o, UP, (56, 28, 87), t) for v in (-1, 1)]
            else: [w.plate(o * 1010 + s * L * 0.25 * v + UP * y, o, s, (87, 28, L / 2 - 6), t) for v in (-1, 1)]
        w.part = "roof in the street"; [w.plate(o * (985 - 42 * j) + s * L * 0.25 * v + UP * (78 + 46 * j), W.unit(UP + o * 0.9), s, (56, 20, (L / 2 - 6) * (1 - 0.06 * j)), RUBY if t != RUBY else JADE) for j in range(3) for v in (-1, 1)]; w.part = "house in the street"
    for i in range(9):
        a = 0.98 + (2 * math.pi - 1.96) * i / 8; o = np.array([math.sin(a), 0, math.cos(a)]); f = np.cross(UP, o); rider(w, o * 765 + UP * (GROUND + 14), f, (JADE, RUBY, GOLD)[i % 3], (GOLD, W.BLUE, RUBY)[i % 3], 1 if i % 2 else -1)
    for i in range(6):
        a = 0.78 + (2 * math.pi - 1.56) * i / 5; o = np.array([math.sin(a), 0, math.cos(a)]); c = o * 895; w.part = "lamp post"; w.rod([c + UP * (GROUND + 60), c + UP * 60], 26, 26, 82, JADE, normal=o); w.part = "lamp of a lamp post"; [w.ring(c + UP * (92 + 40 * m), UP, (30, 40, 22)[m], 36, 18, (8, 10, 6)[m], GOLD) for m in range(3)]


def front(w):
    c = np.array([-345.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); walker(w, c, f, 1.5, JADE, RUBY, None, (15, 105), "dad"); k = np.array([385.0, GROUND + 24, 650.0]); w.part = "pillar box"
    [w.ring(k + UP * (30 + 58 * m), UP, 76, 54, 30, 14, RUBY if m else W.BLUE) for m in range(6) if m != 4]; w.part = "slot of the pillar box"; [w.plate(k + np.array([math.sin(b), 0, math.cos(b)]) * 76 + UP * 262, np.array([math.sin(b), 0, math.cos(b)]), np.array([math.cos(b), 0, -math.sin(b)]), (46, 26, 34), GOLD if abs(b) < 1 else RUBY) for b in np.arange(-6, 7) * 2 * math.pi / 13]; w.part = "top of the pillar box"; [w.ring(k + UP * (366 + 24 * m), UP, (90, 66, 30)[m], 22, 32, (16, 12, 6)[m], RUBY) for m in range(3)]
    b = np.array([75.0, GROUND + 62, 735.0]); w.part = "little wheel that came off"; [w.plate(b + np.array([58 * v + 44 * math.cos(g), 44 * math.sin(g), -16.0 * v]), np.array([math.cos(g), math.sin(g), 0]), np.array([-math.sin(g), math.cos(g), 0]), (24, 20, 28), GOLD if v > 0 else W.BLUE) for v in (-1, 1) for g in np.arange(9) * 2 * math.pi / 9]; w.part = "road"; ground(w, lambda m, q: W.BLUE if m == 3 and q % 2 else JADE if (m + q // 2) % 2 else GOLD if m == 5 else W.BLUE)


def build(w):
    wheel(w)
    front(w)
    street(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hub of the wheel", "spoke of the wheel", "tyre of the wheel", "rim of the wheel", "fork of the bicycle", "handlebar", "grip of the handlebar", "bell of the bicycle", "slot of the pillar box", "pillar box", "top of the pillar box", "head of a dad", "dad", "leg of a dad", "arm of a dad", "little wheel that came off", "child on a bicycle", "small bicycle", "small wheel", "somebody running behind", "lamp of a lamp post", "lamp post", "window in the street", "door in the street", "house in the street", "roof in the street", "road")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Clocks", "membrane": "Nobodysneeze", "cytoplasm": ("Dart", "streams"), "sky": "Dawn"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
