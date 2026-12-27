"""The bottom of a harbour in 1789, with a bell coming down on it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "threementhreefeet"
SEED = 5684
NAME = "There Are Three Pairs of Boots in the Window"
DESCRIPTION = "The core is a diving bell. There are three men in it and a candle. They are sitting on a bench that goes round, with their feet over a hole, and the hole has got the harbour in it. They have come down to put a stone straight. It takes them an hour, and then someone up above lets down a barrel of fresh air. The lobster has lived here all his life and he has never seen anything so rude. It has come down in the middle of his Sunday, through the roof as it were, and it has got a light on. The eel has had a good look in from underneath. He has reported that it is full of boots. Everything that anybody has ever dropped off the quay is down here, and he has kept it nicely. One of the men has leaned over and has picked up his own hat, that he lost in the spring."
ORIGIN = {
    "maker": "a great iron bell with three men in it",
    "today": "on the end of a chain",
    "needs": "a bell with rivets, a heavy rim and a round window with three faces at it, boots under the rim, a chain going up to a boat with a winch, a barrel of air on a rope, a lobster in an armchair with a newspaper, an eel coming out of a drainpipe, a bicycle wheel, a teapot, an anchor, keys, bottles, the wall of the quay, weed and the mud",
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


def bell(w):
    w.part = "face at the window"
    for x, y, t in ((-0.17, 0.10, GOLD), (0.17, 0.10, GOLD), (0.0, -0.10, GOLD)): d = F(x, y); w.ring(d * 512, d, 34, 14, 30, 14, t); [w.ring(F(x + 0.028 * e, y + 0.02) * 526, d, 8, 11, 9, 6, RUBY) for e in (-1, 1)]; w.plate(F(x, y - 0.045) * 526, d, X, (8, 11, 26), RUBY); [w.plate(F(x + 0.035 * i, y + 0.085) * 524, d, UP, (17, 12, 20), JADE) for i in (-1, 0, 1)]
    w.part = "round window"; d = F(0, 0.04); [w.ring(d * (518 + 9 * m), d, 196 + 22 * m, 32, 24, 34 + 3 * m, (RUBY, GOLD)[m]) for m in range(2)]; w.part = "rivet"; [w.ring(F(0.44 * math.cos(a), 0.04 + 0.44 * math.sin(a)) * 540, F(0.44 * math.cos(a), 0.04 + 0.44 * math.sin(a)), 8, 17, 9, 6, W.BLUE) for a in 2 * math.pi * np.arange(16) / 16]; [w.plate(np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]) * 516, np.array([math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)]), UP, (15, 14, 15), W.BLUE) for b in (0.72, -0.45) for a in 2 * math.pi * np.arange(34) / 34]
    w.part = "rim of the bell"; [w.ring(UP * y, UP, R, 40, 38, int(R / 9.5), t) for y, R, t in ((-330, 425, GOLD), (-374, 442, RUBY), (-418, 452, GOLD))]; w.part = "boot under the rim"
    for i, a in enumerate((0.95, 1.18, 1.46, 1.68, 1.96, 2.19)): g = np.array([math.cos(a), 0, math.sin(a)]); c = g * 372 - UP * 478; w.ring(c, UP, 27, 60, 14, 9, JADE); w.plate(c - UP * 42 + g * 22, UP, g, (34, 26, 72), JADE)
    w.part = "candle in the bell"; d = F(0, 0.22); w.rod([F(0, 0.17) * 520, F(0, 0.25) * 520], 17, 17, 38, W.BLUE, normal=Z); w.plate(F(0, 0.30) * 524, d, UP, (16, 14, 30), GOLD); w.part = "bell"; shell(w, lambda d: W.BLUE if d[2] > 0.92 else (JADE if abs(d[1] - 0.72) < 0.1 else RUBY), 25, 482.0, 60); w.part = "crown of the bell"; [w.ring(UP * (505 + 32 * m), UP, (150, 104, 58)[m], 31, 42, (22, 16, 9)[m], GOLD) for m in range(3)]; w.part = "chain"; [w.ring(UP * (622 + 46 * i), X if i % 2 else Z, 26, 18, 14, 10, GOLD) for i in range(4)]


def above(w):
    w.part = "boat with a winch"
    for i in range(-6, 7):
        x = 78.0 * i; k = math.sqrt(1 - (i / 7.2) ** 2)
        for v in np.linspace(-1.25, 1.25, 7): c = np.array([x, 905.0 - 95 * k * math.cos(v), 150 * k * math.sin(v)]); (w.plate(c, W.unit(np.array([0.0, -math.cos(v), math.sin(v)])), X, (max(20, 46 * k), 16, 74), JADE if abs(v) < 0.3 else GOLD if i % 2 else RUBY) if np.linalg.norm(c) < 1015 else None)
    w.part = "barrel of air"; b = np.array([640.0, 250.0, 200.0]); [w.ring(b + UP * (-52 + 35 * m), UP, (50, 60, 60, 50)[m], 33, 17, (13, 15, 15, 13)[m], GOLD if m in (0, 3) else JADE) for m in range(4)]; w.ring(b + UP * 70, UP, 26, 11, 40, 9, GOLD); w.part = "rope of the barrel"; w.rod([b + UP * 80, np.array([600.0, 560.0, 150.0]), np.array([420.0, 800.0, 60.0])], 10, 10, 52, W.BLUE, normal=Z); [w.ring(b + np.array([20.0 * (-1) ** i, -95.0 - 0 * i, 0]) + UP * -0.0 + X * 46 * (i + 1.6) - UP * -34 * i, Z, 13 + 3 * i, 11, 9, 8, W.BLUE) for i in range(4)]


def locals_(w):
    h = np.array([356.0, -205.0, 660.0]); f = W.unit(np.array([-0.36, 0.18, 0.92])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the lobster"
    for e in (-1, 1): tip = h + s * 46 * e + u * 72 + f * 16; w.ring(tip + f * 30, f, 22, 15, 15, 11, W.BLUE); w.plate(tip + f * 40, f, u, (12, 12, 12), JADE); w.plate(tip + f * 40 + u * 17, f, W.unit(s + u * 0.4 * e), (13, 13, 44), JADE); w.part = "stalk of the lobster"; orb(w, tip, 28, 15, RUBY, 10); w.part = "eye of the lobster"
    w.part = "moustache of the lobster"; [w.plate(h + f * 64 + s * e * (14 + 20 * m) - u * (22 - 4 * m), f, W.unit(s * e + u * 0.2 * m), (18 - 4 * m, 13, 25), W.BLUE) for e in (-1, 1) for m in range(3)]; w.part = "feeler of the lobster"; [w.rod([h + f * 40 + s * 24 * e + u * 40, h + s * 110 * e + u * 120, h + s * 150 * e + u * 210 - f * 60], 11, 11, 46, RUBY, normal=f) for e in (-1, 1)]; w.part = "lobster"; orb(w, h, 60, 29, RUBY, 14); [w.ring(h - UP * (78 + 29 * m) - g0 * 5 * m, UP, (62, 78, 86, 86, 80, 70)[m], 27, 21, (15, 18, 20, 20, 18, 16)[m], RUBY if m % 2 else GOLD) for m in range(6)]
    w.part = "newspaper"; c = h - UP * 128 + g0 * 150; [w.plate(c + s * (e * (33 + 0)) + UP * 38 * j + s * 0, W.unit(g0 + s * e * -0.3), UP, (62, 9, 36), W.BLUE) for e in (-1, 1) for j in (-1, 0, 1)]; [w.plate(c + s * e * 33 + UP * (44 - 17 * j) + g0 * 12, W.unit(g0 + s * e * -0.3), s, (5, 7, 46 if j else 30), RUBY) for e in (-1, 1) for j in range(6)]; w.part = "claw of the lobster"
    for e in (-1, 1): a = c + s * e * 86 + g0 * 4; w.rod([h - UP * 104 + s * e * 78, h - UP * 150 + s * e * 118 + g0 * 50, a - g0 * 12], 28, 28, 38, RUBY, normal=UP); [w.plate(a + UP * (20 + 26 * i) + s * v * (17 + 8 * math.sin(i * 1.2)), g0, W.unit(UP - s * v * (0.4 - 0.4 * i)), (25 - 5 * i, 24, 27), RUBY) for i in range(3) for v in (-1, 1)]
    w.part = "armchair"; b = h - UP * 205 - g0 * 90; [w.plate(b + s * 60 * i + UP * 66 * j, g0, UP, (56, 28, 62), JADE if (i + j) % 2 else GOLD) for i in (-1, 0, 1) for j in (-1, 0, 1, 2)]; [w.ring(b + s * e * 128 - UP * 20 + g0 * (50 + 62 * m), g0, 36, 58, 22, 11, JADE) for e in (-1, 1) for m in range(2)]
    c = np.array([-690.0, -430.0, 330.0]); g = W.unit(np.array([0.62, 0.10, 0.78])); w.part = "drainpipe"; [w.ring(c + g * 62 * m, g, 104 if m < 3 else 116, 58, 24, 21, W.BLUE if m < 3 else GOLD) for m in range(4)]; P = [c + g * 210, np.array([-520.0, -345.0, 590.0]), np.array([-440.0, -330.0, 690.0]), np.array([-385.0, -270.0, 730.0]), np.array([-365.0, -190.0, 710.0])]; Q = [P[i] + (P[i + 1] - P[i]) * t for i in range(4) for t in (0.0, 0.33, 0.67)] + [P[-1]]; w.part = "eel"; [w.ring(p, W.unit(Q[min(i + 1, 12)] - Q[max(i - 1, 0)]), 66 - 1.0 * i, 38, 22, 15, JADE if i % 3 else W.BLUE) for i, p in enumerate(Q[:-1])]
    h = P[-1] + UP * 34; f = W.unit(np.array([0.40, 0.16, 0.90])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eel"; orb(w, h, 64, 30, JADE, 14); w.part = "jaw of the eel"; [w.ring(h + f * (68 + 25 * m) - u * 12, f, 48 - 8 * m, 24, 20, 14 - 2 * m, JADE if m < 2 else GOLD) for m in range(3)]; [w.plate(h + f * 80 + s * e * 46 - u * 14, W.unit(s * e), f, (9, 14, 70), GOLD) for e in (-1, 1)]; w.part = "eye of the eel"; [(w.ring(h + f * 52 + s * 38 * e + u * 34, f, 24, 16, 17, 12, W.BLUE), w.ring(h + f * 61 + s * 37 * e + u * 36, f, 9, 13, 11, 6, RUBY)) for e in (-1, 1)]; w.part = "fin of the eel"; [w.plate(h - f * (6 + 30 * i) + u * (78 - 12 * i * i * 0.5), s, W.unit(u - f * 0.4), (28, 9, 40), RUBY) for i in range(4)]


def bottom(w):
    c = np.array([-64.0, GROUND + 80, 800.0]); w.part = "bicycle wheel"; n = W.unit(np.array([0.3, 0.5, 0.8])); e1 = W.unit(np.cross(n, UP)); e2 = np.cross(n, e1); w.ring(c, n, 88, 15, 13, 24, RUBY); [w.plate(c + (e1 * math.cos(a) + e2 * math.sin(a)) * 46, n, e1 * math.cos(a) + e2 * math.sin(a), (6, 7, 64), W.BLUE) for a in 2 * math.pi * np.arange(10) / 10]; w.ring(c, n, 10, 18, 9, 7, GOLD)
    c = np.array([92.0, GROUND + 46, 780.0]); w.part = "teapot"; [w.ring(c + UP * 21 * m, UP, (34, 48, 50, 38, 20)[m], 20, 14 if m < 4 else 22, (11, 15, 15, 12, 7)[m], JADE if m % 2 else GOLD) for m in range(5)]; w.rod([c + X * 54 + UP * 22, c + X * 84 + UP * 42, c + X * 98 + UP * 70], 17, 17, 24, JADE, normal=Z); w.part = "bottle"; [[w.ring(np.array([x, GROUND + 30, z]) + d * 24 * m, d, (19, 19, 19, 11)[m], 22, 10, (8, 8, 8, 6)[m], JADE) for m in range(4)] for x, z, d in ((30.0, 700.0, W.unit(np.array([1.0, 0.1, 0.4]))), (-150.0, 700.0, W.unit(np.array([0.5, 0.1, -1.0]))))]
    c = np.array([620.0, -400.0, 330.0]); w.part = "anchor"; w.rod([c + UP * 190, c - UP * 90], 30, 30, 52, GOLD, normal=Z); w.ring(c + UP * 218, Z, 26, 18, 15, 11, GOLD); w.rod([c + UP * 140 - X * 74, c + UP * 140 + X * 74], 24, 24, 46, GOLD, normal=Z); w.rod([c - X * 122 - UP * 16, c - X * 76 - UP * 76, c - UP * 98, c + X * 76 - UP * 76, c + X * 122 - UP * 16], 30, 30, 40, GOLD, normal=Z)
    w.part = "stone of the quay"; [[w.plate(p + UP * (-470 + 78 * j) + np.cross(UP, n) * (22 if j % 2 else -22), W.unit(n + 0.10 * np.array([math.sin(q * 3 + j), math.cos(q + 2 * j), 0])), np.cross(UP, n), (70, 24, 96), GOLD if (q * 7 + j * 3) % 9 == 0 else W.BLUE if (q + j) % 2 else JADE) for j in range(12) if np.linalg.norm(p + UP * (-470 + 78 * j)) < 1000] for q, p, n in back(905.0, 26, 0.93, 2.07)]
    w.part = "weed"; [[w.plate(np.array([x + 24 * math.sin(j * 0.9 + x), GROUND + 50 + 84 * j, z]), W.unit(Z + X * 0.5 * math.sin(j + x)), W.unit(UP + X * 0.3 * math.cos(j * 0.9 + x)), (44 - 4 * j, 11, 80), RUBY if x > 0 else JADE) for j in range(H)] for x, z, H in ((760.0, 160.0, 6), (820.0, 240.0, 4), (-790.0, 90.0, 7), (-860.0, 170.0, 5), (700.0, 30.0, 7))]
    w.part = "mud"; ground(w, lambda m, q: GOLD if (q * 3 + m) % 5 == 0 else RUBY if (q + m) % 2 else W.BLUE)


def build(w):
    bell(w)
    locals_(w)
    above(w)
    bottom(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face at the window", "candle in the bell", "rivet", "round window", "bell", "boot under the rim", "rim of the bell", "crown of the bell", "chain", "eye of the lobster", "stalk of the lobster", "moustache of the lobster", "feeler of the lobster", "newspaper", "lobster", "claw of the lobster", "armchair", "eye of the eel", "jaw of the eel", "eel", "fin of the eel", "drainpipe", "barrel of air", "rope of the barrel", "boat with a winch", "bicycle wheel", "teapot", "bottle", "anchor", "weed", "stone of the quay", "mud")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Anchors", "membrane": "Fishingvillage", "cytoplasm": ("Goodcatch", "streams"), "sky": "Harbour"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Pike", "element": "Mass", "count": 4},
    {"species": "Otter", "element": "Time", "count": 3},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Pelican", "element": "Space", "count": 3},
]
HIVES = []
