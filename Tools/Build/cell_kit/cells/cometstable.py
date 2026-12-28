"""The stable where they keep a comet, in between."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "cometstable"
SEED = 5722
NAME = "It Will Not Stand Still for the Tail"
DESCRIPTION = "The core is the head of it. It only goes out every seventy six years, and the rest of the time it is in here, eating. It has got ice in its tail. It always comes back with ice in its tail, and bits, and once it was somebody's washing. You cannot let it go out again like that, with everybody looking. So there are two girls with rakes, and they start at the end and they work up. Their grandmothers did it. It takes about eleven years. It will let you do the end, and it will let you do the middle, and then you get to the part by the neck, and it goes round and round the stall and there are sparks. It is very fond of them. It has knocked the wall down twice. They have found the washing, and it was a vest."
ORIGIN = {
    "maker": "the head of the comet",
    "today": "that will not stand still",
    "needs": "a great round comet's head with a bright cap and a collar on it, a tail of many long strands that starts behind it and goes round the whole stable twice, lumps of ice and stars caught in the tail, two girls with long rakes seen from behind, a stall with posts and boards, lanterns, a pail, straw, wooden roof beams, a vest on the floor",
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


def head(w):
    w.part = "bright cap of the comet"; d0 = W.unit(np.array([0.42, 0.30, 0.86])); [w.ring(d0 * 508 * math.cos(q), d0, 508 * math.sin(q), 34, 26, max(7, int(508 * math.sin(q) * 6.28 / 40)), GOLD) for q in (0.07, 0.16, 0.25)]; [w.plate(d * 510, d, W.unit(d - d0 * (d @ d0)), (26, 24, 84 if i % 2 else 52), GOLD) for i in range(16) for b in (2 * math.pi * i / 16,) for e1 in (W.unit(np.cross(d0, UP)),) for e2 in (np.cross(d0, W.unit(np.cross(d0, UP))),) for d in (W.unit(d0 * math.cos(0.40 + 0.03 * (i % 2)) + (e1 * math.cos(b) + e2 * math.sin(b)) * math.sin(0.40 + 0.03 * (i % 2))),)]
    w.part = "collar of the comet"; n = W.unit(np.array([0.62, 0.10, 0.45])); w.ring(-n * 205, n, 474, 62, 26, 50, RUBY); w.part = "head of the comet"; shell(w, lambda d: W.BLUE if d @ d0 < -0.35 else JADE, 27, 480.0, 58)


def tail(w):
    r = np.random.default_rng(11)
    for q in range(15):
        off = (q - 7) / 7.0; L = []
        for t in np.linspace(0, 1, 74):
            a = -2.35 - 2 * math.pi * 1.62 * t; spread = min(1.0, 0.25 + 2.2 * t); y = -40 - 250 * math.sin(2 * math.pi * 0.62 * t + 0.4) + 330 * t + off * 150 * spread + 22 * math.sin(11 * t + q); R = 690 + 190 * min(1, 3.2 * t) + 46 * math.sin(9 * t + 1.9 * q) - 24 * (q % 3); p = np.array([math.sin(a) * R, y, math.cos(a) * R]); dd = (a + math.pi) % (2 * math.pi) - math.pi
            L.append(p if 560 < np.linalg.norm(p) < 1075 and not (abs(dd) < 0.60 and abs(y) < 420) else None)
        run = []
        for i, p in enumerate(L + [None]):
            if p is not None and i < 74 - 3 * abs(q - 7): run.append(p); continue
            if len(run) > 3: w.part = "strand of the tail"; w.rod(run, 34, 15, 76, (W.BLUE, JADE, W.BLUE, GOLD)[q % 4], normal=UP)
            run = []
        if q % 2 == 0:
            for i in (13 + q, 29 + q, 47 + q // 2):
                if i < 70 and L[i] is not None: w.part = "ice in the tail"; [w.plate(L[i] + UP * 34 + r.uniform(-16, 16, 3), W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (34, 28, 38), RUBY if q % 4 else W.BLUE) for _ in range(3)]


def girls(w):
    for x, t, t2, nm in ((-335.0, RUBY, GOLD, "girl with a rake"), (340.0, GOLD, RUBY, "other girl")):
        e = 1 if x > 0 else -1; walker(w, np.array([x, GROUND + 16, 715.0]), np.array([e * 0.45, 0, -0.9]), 1.4, t, t2, t2, (40, 80), nm); A, B = np.array([x + e * 30, -330.0, 650.0]), np.array([x + e * 215, 20.0, 560.0]); w.part = "rake"; w.rod([A, B], 17, 17, 52, GOLD if t != GOLD else W.BLUE, normal=Z); s = W.unit(np.array([0.72 * e * -1, 0.5, 0.3])); w.rod([B - s * 74, B + s * 74], 20, 20, 38, RUBY, normal=Z); [w.rod([B + s * z, B + s * z + W.unit(B - A) * 44], 11, 11, 36, RUBY, normal=s) for z in (-60, -30, 0, 30, 60)]


def stall(w):
    w.part = "post of the stall"
    for i in range(12):
        a = 2 * math.pi * (i + 0.5) / 12; d = (a + math.pi) % (2 * math.pi) - math.pi; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.array([math.cos(a), 0, -math.sin(a)])
        if abs(d) < 0.7: continue
        w.part = "post of the stall"; w.rod([o * 985 + UP * y for y in (-440, -100, 300, 420)], 52, 52, 84, RUBY, normal=o); w.part = "beam of the roof"; w.rod([o * 940 + UP * 450, o * 640 + UP * 760, o * 260 + UP * 985], 50, 44, 82, GOLD, normal=s); w.part = "board of the stall"; [w.rod([o * 1010 + s * 60 + UP * y, W.unit(o + s * 0.0) * 0 + np.array([math.sin(a + 0.47), 0, math.cos(a + 0.47)]) * 1010 + UP * y], 58, 18, 84, RUBY if j % 2 else W.BLUE, normal=UP) for j, y in enumerate((-410, -330, -250)) if abs((a + 0.52 + math.pi) % (2 * math.pi) - math.pi) > 0.7]
    w.part = "lantern"; [[w.ring(np.array([math.sin(a) * 760, 560 + 27 * m, math.cos(a) * 760 * 0.9]), UP, (18, 30, 30, 14)[m], 25, 16, (6, 9, 9, 6)[m], GOLD) for m in range(4)] for a in (0.8, -0.8, 2.2, -2.2)]
    w.part = "pail"; c = np.array([115.0, GROUND + 30, 800.0]); [w.ring(c + UP * 25 * m, UP, 36 + 6 * m, 22, 14, 12, W.BLUE) for m in range(4)]; w.ring(c + UP * 98, X, 46, 14, 11, 14, RUBY)
    c = np.array([-120.0, GROUND + 40, 780.0]); w.part = "vest"; g = W.unit(np.array([0.1, 0.8, 0.6])); u = W.unit(np.cross(g, X)) * -1; [w.plate(c + X * x + u * y, g, X, (34, 13, 42), JADE) for x in (-24, 24) for y in (-54, -18, 18)]; [w.plate(c + X * x + u * 54, g, u, (24, 13, 36), JADE) for x in (-36, 36)]
    r = np.random.default_rng(7); w.part = "straw"
    for i in range(190): a = r.uniform(0.62, 2 * math.pi - 0.62); R = r.uniform(430, 860); b = r.uniform(0, 3.14); w.plate(np.array([math.sin(a) * R, GROUND + 30 + 26 * r.random(), math.cos(a) * R]), W.unit(UP + 0.35 * r.normal(size=3)), np.array([math.sin(b), 0.1, math.cos(b)]), (10, 9, r.uniform(60, 100)), GOLD)
    w.part = "floor of the stable"; ground(w, lambda m, q: RUBY if (m + q) % 2 else W.BLUE if m % 2 else JADE)


def build(w):
    head(w)
    girls(w)
    tail(w)
    stall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bright cap of the comet", "collar of the comet", "head of the comet", "rake", "head of a girl with a rake", "hat of a girl with a rake", "girl with a rake", "leg of a girl with a rake", "arm of a girl with a rake", "head of a other girl", "hat of a other girl", "other girl", "leg of a other girl", "arm of a other girl", "pail", "vest", "ice in the tail", "strand of the tail", "lantern", "post of the stall", "beam of the roof", "board of the stall", "straw", "floor of the stable")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Constellation", "cytoplasm": ("Reared", "streams"), "sky": "Madamorderedthefish"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Goose", "element": "Space", "count": 4},
]
HIVES = []
