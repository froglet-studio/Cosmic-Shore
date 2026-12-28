"""A pond in the reeds, a little before it gets light."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "goodlistener"
SEED = 5693
NAME = "She Is a Very Good Listener"
DESCRIPTION = "The core is a duck, and she is made of wood. She came out of the shed on a string. The drake saw her on the first morning, and he has been coming ever since. It has been three weeks. He has told her about the winter, and about his brother, and about what he thinks of geese. She has never once looked bored. She has never said a word against anybody. He says that you do not often meet somebody who will just let you finish. He has brought her some weed. The man who carved her is up in the reeds with a flask, and he is supposed to be there for the other thing. He has not done any of it since Tuesday. He made her out of an old bed. He gave her a bit of a smile, because he had some paint left over, and now he would give anything to know what to do."
ORIGIN = {
    "maker": "a wooden duck",
    "today": "with a bit of a smile",
    "needs": "a round wooden duck's head with rings of grain and painted eyes and a flat beak with a chip in it, a string with a lead weight, a drake with a curl and a bow of weed, a man in a hat stuck with reeds holding a handkerchief and a flask, tall reeds and bulrushes all round, a row of sleeping ducks, lily pads, rings on the water and a dog who has worked it out",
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


def decoy(w):
    for e in (-1, 1): w.part = "painted eye"; disc(w, 0.42 * e, 0.20, ((66, 22, W.BLUE), (44, 22, JADE), (20, 24, JADE)), 512); w.part = "painted eyelash"; [lay(w, [(0.42 * e + 0.15 * math.cos(a) * 1.0, 0.20 + 0.15 * math.sin(a)), (0.42 * e + 0.21 * math.cos(a), 0.20 + 0.21 * math.sin(a))], 20, JADE, 512) for a in (0.9, 1.57, 2.24)]
    w.part = "beak of the decoy"
    for j, (y, W_) in enumerate(((-0.06, 0.20), (-0.13, 0.27), (-0.21, 0.31))):
        for i in range(-3, 4):
            x = W_ * i / 3
            if j == 2 and i == 2: continue
            q = 520 + 92 - 9 * i * i + 16 * j; w.plate(F(x, y) * q, W.unit(UP * 0.7 + Z * 0.7), X, (56, 26, W_ * 480 / 3 - 2), RUBY if j != 1 else JADE)
    w.part = "bit of a smile"; lay(w, [(-0.40, -0.28), (-0.30, -0.37), (-0.15, -0.42), (0.0, -0.43), (0.15, -0.42), (0.30, -0.37), (0.40, -0.28)], 26, JADE, 516); w.part = "crack in the wood"; lay(w, [(0.36, 0.88), (0.31, 0.74), (0.36, 0.62), (0.31, 0.52)], 18, JADE, 508); w.part = "grain of the wood"; [lay(w, [(0.0 + R * math.cos(a), 0.52 + 0.8 * R * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)], 13, RUBY, 504) for R in (0.07, 0.15, 0.24)]; [lay(w, [(e * (0.70 + 0.02 * i), -0.12 - 0.13 * i), (e * (0.55 - 0.02 * i), -0.30 - 0.11 * i)], 13, RUBY, 504) for e in (-1, 1) for i in range(4)]; w.part = "wooden duck"; shell(w, lambda d: GOLD if d[1] > -0.80 else RUBY, 25, 482.0, 60)
    w.part = "string and weight"; w.rod([np.array([150.0, -480.0, 130.0]), np.array([215.0, -500.0, 420.0]), np.array([190.0, -520.0, 620.0]), np.array([90.0, -530.0, 745.0])], 15, 15, 32, W.BLUE, normal=UP); c = np.array([60.0, -520.0, 790.0]); [w.ring(c + UP * 21 * m, UP, 42 - 10 * m, 20, 26, 10 - 2 * m, JADE) for m in range(3)]


def pair(w):
    h = np.array([350.0, -165.0, 650.0]); f = W.unit(np.array([-0.46, 0.16, 0.87])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the drake"; [(w.ring(h + W.unit(f * 0.85 + s * 0.6 * e + u * 0.36) * 74, W.unit(f * 0.85 + s * 0.6 * e + u * 0.36), 25, 16, 18, 12, W.BLUE), w.plate(h + W.unit(f * 0.85 + s * 0.55 * e + u * 0.42) * 86, W.unit(f * 0.85 + s * 0.6 * e + u * 0.36), u, (13, 14, 15), RUBY)) for e in (-1, 1)]; w.part = "beak of the drake"; [[w.plate(h + f * (86 + 34 * m) - u * (16 + 3 * m) + s * v * (24 + 3 * m), u, f, (44, 18, 32), GOLD) for v in (-0.5, 0.5)] for m in range(3)]
    w.part = "drake"; orb(w, h, 74, 34, JADE, 15); w.ring(h - UP * 82, UP, 62, 20, 22, 16, W.BLUE); [w.ring(h - UP * (112 + 30 * m) - g0 * 14 * m, UP, (76, 104, 126, 136, 130)[m], 28, 24, (17, 22, 26, 28, 27)[m], GOLD if m < 2 else W.BLUE) for m in range(5)]; w.part = "wing of the drake"; [w.plate(h - UP * (178 + 26 * j) - g0 * (22 + 48 * i) + s * e * (146 + 4 * j), s * e, W.unit(g0 - UP * 0.1), (24, 13, 46), (W.BLUE, JADE, GOLD)[(i + j) % 3]) for e in (-1, 1) for i in range(3) for j in range(3)]
    w.part = "curl of the tail"; b = h - UP * 200 - g0 * 170; w.rod([b, b - g0 * 40 + UP * 50, b - g0 * 20 + UP * 90, b + g0 * 14 + UP * 74], 20, 18, 26, JADE, normal=s); w.part = "bunch of weed"; c = h + f * 172 - u * 34; [w.rod([c, c - u * 34 + s * 22 * v, c - u * 78 + s * 42 * v], 15, 11, 28, JADE if v % 2 else W.BLUE, normal=f) for v in (-2, -1, 0, 1, 2)]; [w.ring(c - u * 26 + s * 24 * v + f * 12, f, 11, 12, 13, 7, RUBY) for v in (-1, 1)]
    h = np.array([-352.0, -175.0, 655.0]); f = W.unit(np.array([0.40, 0.14, 0.91])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "handkerchief"; o = np.array([-190.0, -285.0, 745.0]); [w.plate(o + X * 33 * i + UP * (-30 * j + 8 * math.sin(2 * i + j)), W.unit(Z + X * 0.2 * math.sin(3 * i + j)), UP, (31, 11, 28), W.BLUE if (i + j) % 2 else RUBY) for i in (-1, 0, 1) for j in range(4)]; w.part = "nose of the man"; w.ring(h + f * 86 - u * 24, f, 15, 22, 15, 8, RUBY)
    hands = look(w, h, tuple(f), 1.28, GOLD, W.BLUE, "o"); w.part = "coat of the man"; coat(w, h, 1.28, 6, JADE, (62, 82, 92, 96, 94, 90), W.BLUE); w.part = "arm of the man"; w.rod([h - UP * 130 + X * 92 + f * 40, h - UP * 176 + X * 118 + f * 84, np.array([-200.0, -290.0, 728.0])], 38, 34, 36, JADE, normal=UP)
    w.part = "hat of the man"; [w.ring(h + UP * (82 + 25 * m), UP, (108, 66, 60, 44)[m], 23, 44 if m == 0 else 22, (22, 16, 15, 11)[m], JADE if m != 1 else RUBY) for m in range(4)]; w.part = "reed in the hat"; [(w.rod([h + UP * 120 + X * 60 * math.cos(a) + Z * 60 * math.sin(a), h + UP * 215 + X * 92 * math.cos(a) + Z * 72 * math.sin(a)], 11, 11, 32, JADE, normal=Z), w.rod([h + UP * 222 + X * 95 * math.cos(a) + Z * 73 * math.sin(a), h + UP * 268 + X * 104 * math.cos(a) + Z * 76 * math.sin(a)], 25, 25, 24, GOLD, normal=Z)) for a in (0.2, 1.0, 2.1, 2.9)]


def pond(w):
    r = np.random.default_rng(14); w.part = "bulrush"
    for q in range(64):
        a = 0.95 + (2 * math.pi - 1.9) * q / 63; R = r.uniform(700, 960); b = np.array([math.sin(a) * R, GROUND, math.cos(a) * R]); H = r.uniform(620, 1120) * (0.8 if abs(a - math.pi) < 0.5 else 1); l = 46 * math.sin(q * 2.3); top = b + UP * H + X * l
        if np.linalg.norm(top) > 1040: top = b + (top - b) * 0.78; 
        if np.linalg.norm(top) > 1060: continue
        w.part = "reed"; w.rod([b, (b + top) / 2 + X * l * 0.2, top], 17, 17, 86, JADE if q % 3 else W.BLUE, normal=Z)
        if q % 2 == 0: w.part = "bulrush"; w.rod([top + UP * 8, top + UP * 104], 40, 40, 46, GOLD if q % 4 else RUBY, normal=Z)
        else:
            w.part = "leaf of a reed"; e = 1 if q % 4 == 1 else -1; m = b + (top - b) * 0.55; w.rod([m, m + X * 46 * e + UP * 110, m + X * 110 * e + UP * 150, m + X * 170 * e + UP * 120], 26, 9, 52, JADE, normal=Z)
    w.part = "sleeping duck"
    for i, (x, z) in enumerate(((-560.0, 330.0), (-690.0, 150.0), (560.0, 300.0), (690.0, 120.0), (640.0, 440.0))):
        c = np.array([x, GROUND + 44, z]); g = W.unit(np.array([-x, 0, 500.0 - z])); t = (RUBY, GOLD, W.BLUE)[i % 3]; [w.ring(c + UP * 27 * m - g * 8 * m, UP, (74, 80, 66, 38)[m], 25, 22, (16, 17, 14, 9)[m], t) for m in range(4)]; orb(w, c + UP * 118 + g * 36, 36, 17, JADE if t != W.BLUE else GOLD, 12); [w.plate(c + UP * 112 + g * (78 + 20 * m), UP, g, (30, 13, 19), GOLD if t == W.BLUE or True else RUBY) for m in range(2)]
    w.part = "lily pad"
    for i, (x, z, R) in enumerate(((-170.0, 830.0, 66), (190.0, 850.0, 58), (-480.0, 700.0 - 120, 60), (480.0, 610.0, 52))): c = np.array([x, GROUND + 30, z]); w.ring(c, UP, R * 0.68, 12, R * 0.62, 12, JADE); w.part = "lily"; [w.plate(c + UP * 24 + np.array([math.cos(a), 0, math.sin(a)]) * 15, W.unit(np.array([math.cos(a), 0.8, math.sin(a)])), W.unit(np.array([math.cos(a), 1.2, math.sin(a)])), (16, 9, 30), RUBY) for a in 2 * math.pi * np.arange(6) / 6]; w.part = "lily pad"
    w.part = "ring on the water"; [w.ring(np.array([0.0, GROUND + 6, 0.0]), UP, R, 14, 22, int(R / 15), W.BLUE if i % 2 else JADE) for i, R in enumerate((455, 540, 640, 750))]; w.part = "water"; ground(w, lambda m, q: JADE if (q * 2 + m * 3) % 5 < 2 else W.BLUE if (q + m) % 3 else RUBY)


def build(w):
    decoy(w)
    pair(w)
    pond(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "painted eye", "painted eyelash", "beak of the decoy", "bit of a smile", "crack in the wood", "grain of the wood", "wooden duck", "string and weight", "eye of the drake", "beak of the drake", "drake", "wing of the drake", "curl of the tail", "bunch of weed", "handkerchief", "nose of the man", "hat of the man", "reed in the hat", "coat of the man", "arm of the man", "lily", "lily pad", "ring on the water", "bulrush", "reed", "leaf of a reed", "sleeping duck", "water")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Musicfestival", "cytoplasm": ("Leapyear", "rings"), "sky": "Reedtip"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Dragonfly", "element": "Mass", "count": 4},
    {"species": "Goose", "element": "Time", "count": 4},
    {"species": "Pike", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
