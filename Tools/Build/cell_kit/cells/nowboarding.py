"""A cave with an airport in it, at ten to dusk, the other way up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "nowboarding"
SEED = 5657
NAME = "The Barn Is Now Boarding at Gate Four"
DESCRIPTION = "The core is the captain. He is the right way up, and it is you. Everything here goes at dusk. The barn goes at dusk, and the church goes at dusk, and so does the lamp by the bus stop, and there is always a bit of a crush. They hang up their own bags. There is a lady who has never flown, and he has told her that nobody else had either, until they let go. The meal is a moth. It has asked for a seat by the window, and it has got a book, and nobody has quite known how to say. The captain has been doing the barn for thirty years. He shouts, and he listens to what comes back, and he says that you can tell a great deal about a barn. They will be home for breakfast, and then they will say good night."
ORIGIN = {
    "maker": "the captain's head",
    "today": "which is the right way up and it is you",
    "needs": "a bat captain hanging upside down with enormous ears, goggles, a snub nose, small teeth and a cap with gold braid, a lady bat upside down in a hat with a handbag, a stout bat upside down with a newspaper and glasses, suitcases on hooks, a board that says BARN and LAMP and DUSK, numbered gates, a windsock, a moth with a book, stone icicles from the roof and a floor of stones",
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


def G(x, y): return F(x, -y)


def captain(w):
    w.part = "goggles of the captain"
    for e in (-1, 1): disc(w, 0.34 * e, -0.14, ((86, 30, GOLD), (54, 27, W.BLUE), (30, 23, JADE), (10, 19, RUBY)), 514)
    lay(w, [(x, -0.14) for x in (-0.10, 0, 0.10)], 26, GOLD, 520); [lay(w, [(e * (0.56 + 0.08 * t), -0.14) for t in range(4)], 34, GOLD, 510) for e in (-1, 1)]
    w.part = "nose of the captain"; [w.ring(G(0, -0.14) * (512 + 20 * m), G(0, -0.14), (56, 44, 20)[m], 22, 27, (15, 12, 7)[m], RUBY) for m in range(3)]; [w.plate(G(0.055 * e, -0.14) * 582, G(0, -0.14), UP, (17, 13, 26), W.BLUE) for e in (-1, 1)]; w.part = "smile of the captain"; [w.plate(G(0.058 * q, -0.45 + 0.0062 * q * q) * 520, G(0.058 * q, -0.45), W.unit(X - UP * 0.16 * q), (19, 18, 28), RUBY) for q in range(-6, 7)]; w.part = "tooth of the captain"; [w.plate(G(0.115 * e, -0.375) * 530, G(0.1 * e, -0.38), UP, (17, 14, 38), W.BLUE) for e in (-1, 1)]
    w.part = "ear of the captain"
    for e in (-1, 1):
        o = np.array([e * 330.0, -330.0, 120.0]); d = W.unit(np.array([e * 0.86, -0.42, 0.18])); s = W.unit(np.cross(Z, d))
        for i in range(8):
            b = 128 * math.sin((i + 0.9) / 9.2 * math.pi) ** 0.8; n_ = max(1, int(b / 25)); [w.plate(o + d * (44 + 47 * i) + s * (2 * b / (2 * n_ + 1)) * j + Z * (0.0011 * (b * j / n_) ** 2 * 1.5), W.unit(Z + s * -0.2 * j / n_), d, (2 * b / (2 * n_ + 1) - 3, 16, 44), RUBY if abs(j) < n_ and i < 7 else JADE) for j in range(-n_, n_ + 1) if np.linalg.norm(o + d * (44 + 47 * i)) < 985]
    w.part = "cap of the captain"; [w.ring(UP * (-436 - 34 * m), UP, (330, 372, 300, 170)[m], 33, (38, 36, 90, 110)[m], (36, 40, 30, 16)[m], (GOLD, W.BLUE, W.BLUE, W.BLUE)[m]) for m in range(4)]; [w.plate(np.array([64.0 * q, -428 + 1.5 * q * q, 408 - 7.0 * q * q]), W.unit(UP + Z * 0.3), Z, (59, 15, 92), RUBY) for q in range(-3, 4)]
    w.part = "fur of the captain"
    for q, d in enumerate(W.fibonacci(520)):
        if d[1] < -0.70 or (d[2] > 0 and (d[0] / 0.68) ** 2 + ((d[1] - 0.10) / 0.60) ** 2 < 1): continue
        g = W.unit(np.cross(np.cross(d, -UP), d) + 0.15 * math.sin(q * 1.7) * np.cross(d, UP) + 1e-6); w.plate(d * 505, W.unit(d + g * 0.12), g, (33, 14, 62 + 16 * math.sin(q * 2.3)), JADE if q % 4 else W.BLUE)
    w.part = "face of the captain"; shell(w, lambda d: JADE if d[2] > 0 and (d[0] / 0.72) ** 2 + ((d[1] - 0.10) / 0.64) ** 2 < 1 else None, 24, 482.0, 60)
    w.part = "foot of the captain"; [[w.rod([np.array([e * 70.0 + 18 * i, 520.0, 0]), np.array([e * 78.0 + 24 * i, 600.0, 14.0]), np.array([e * 80.0 + 24 * i, 650.0, -10.0])], 17, 17, 38, GOLD, normal=Z) for i in (-1, 0, 1)] for e in (-1, 1)]; w.rod([np.array([-300.0, 662, 0]), np.array([300.0, 662, 0])], 30, 30, 60, GOLD, normal=Z)


def passengers(w):
    for e in (-1, 1):
        h = np.array([e * 362.0, -205.0, 650.0]); f = W.unit(np.array([-e * 0.34, 0.12, 0.92])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); N = "lady bat" if e > 0 else "stout bat"; c1, c2 = (RUBY, GOLD) if e > 0 else (W.BLUE, JADE)
        w.part = "eye of the " + N; [w.ring(h + f * 78 + s * 32 * v - u * 10, f, 25, 16, 20, 12, W.BLUE if e > 0 else GOLD) for v in (-1, 1)]; [w.plate(h + f * 87 + s * (32 * v - 4 * e) - u * 10, f, u, (17, 13, 20), RUBY) for v in (-1, 1)]; w.part = "nose of the " + N; w.ring(h + f * 88 + u * 22, f, 13, 21, 15, 7, GOLD if e > 0 else RUBY); [w.plate(h + f * (86 - abs(q)) + s * 11 * q + u * (50 - 1.4 * q * q), f, W.unit(s - u * 0.2 * q), (8, 11, 13), RUBY) for q in range(-3, 4)]
        w.part = "ear of the " + N; [[w.plate(h + s * v * (52 + 14 * i) - u * (48 + 30 * i) + f * 14, W.unit(f + s * 0.2 * v), W.unit(s * v * 0.5 - u), ((46, 52, 40, 20)[i], 13, 28), c2 if i else c1) for i in range(4)] for v in (-1, 1)]; w.part = N; orb(w, h, 74, 34, c2, 15)
        for m in range(11): r = (54, 74, 88, 96, 100, 100, 96, 88, 76, 58, 38)[m]; w.ring(h + UP * (92 + 33 * m) - g0 * (4 * m), UP, r, 30, 19, max(8, int(r / 4.6)), c1 if m % 4 else c2)
        w.part = "foot of the " + N; [w.rod([h + UP * 460 - g0 * 42 + s * 24 * v, h + UP * 520 - g0 * 42 + s * 26 * v], 17, 17, 32, GOLD, normal=g0) for v in (-1, 1)]; w.part = "folded wing"
        for v in (-1, 1): [[w.plate(h + UP * (120 + 38 * m) + s * v * (112 + 13 * j - 0.6 * (m - 4) ** 2) + g0 * (62 - 42 * j) - g0 * 4 * m, W.unit(s * v + g0 * (0.8 - 0.5 * j)), UP, (38, 12, 36), JADE if e > 0 and (m + j) % 2 else (RUBY if e < 0 else W.BLUE)) for j in range(3)] for m in range(8)]
    h = np.array([362.0, -205.0, 650.0]); w.part = "hat of the lady bat"; [w.ring(h - UP * (62 + 17 * m), UP, (84, 52, 38)[m], 15 if m == 0 else 22, (42, 22, 26)[m], (20, 14, 10)[m], W.BLUE if m != 1 else RUBY) for m in range(3)]; w.part = "handbag"; c = h + np.array([-70.0, 126, 120.0]); [w.plate(c + X * 33 * i, Z, UP, (30, 34, 46), GOLD) for i in (-1, 0, 1)]
    h = np.array([-362.0, -205.0, 650.0]); w.part = "newspaper"; c = h + np.array([40.0, 160.0, 142.0]); [w.plate(c + X * 45 * i + UP * 46 * j + Z * (8 - 7 * abs(i)), W.unit(Z + X * 0.14 * i), UP, (42, 8, 43), W.BLUE) for i in (-1.5, -0.5, 0.5, 1.5) for j in (-1, 0, 1)]; w.part = "news"; [w.plate(c + X * 45 * i + UP * (56 - 19 * j) + Z * 20, W.unit(Z + X * 0.14 * i), X, (7, 7, 33), RUBY) for i in (-1.5, -0.5, 0.5, 1.5) for j in range(7)]


def port(w):
    b = np.array([0.0, -455.0, 640.0]); n = W.unit(np.array([0, 0.55, 0.84])); s = X; v = W.unit(np.cross(n, s)); w.part = "letter on the board"; [write_(w, t, b + n * 16 + v * y, n, v, 9, 9, W.BLUE if q % 2 else GOLD) for q, (t, y) in enumerate((("BARN", 82), ("DUSK", 0), ("LAMP", -82)))]; w.part = "board"; [w.plate(b + s * 56 * i + v * 54 * j, n, v, (53, 12, 51), RUBY) for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2)]
    w.part = "suitcase"
    for q, a in enumerate(np.linspace(-0.40, 0.40, 9)):
        for R, y, k in ((760, 420, 0), (900, 250, 1)):
            if k and q % 2: continue
            v = math.pi * (0 if q % 2 else 1) + a * (1 if q % 2 else -1); p = np.array([R * math.cos(v), y + 26 * math.sin(q * 2.0), R * math.sin(v) * -1.0 if False else -abs(R * math.sin(v)) + 90]); 
            if np.linalg.norm(p) > 960: continue
            nn = W.unit(np.array([-p[0], 0, 500.0])); ss = np.cross(UP, nn); t = (RUBY, JADE, GOLD, W.BLUE)[(q + k) % 4]; [w.plate(p + ss * 31 * i, nn, UP, (28, 40, 66), t) for i in (-1, 0, 1)]; [w.plate(p + ss * 31 * i + nn * 24, nn, UP, (8, 7, 66), W.BLUE if t != W.BLUE else RUBY) for i in (-1, 1)]; w.ring(p + UP * 44, nn, 15, 9, 9, 7, GOLD); w.rod([p + UP * 60, p + UP * 130], 7, 7, 36, W.BLUE, normal=nn)
    for q, p, n in back(870.0, 8, 0.90, 2.10):
        s = np.cross(UP, n); w.part = "gate"; [w.plate(p + UP * (-470 + 170 * math.sin(a) * 1.35) + s * 128 * math.cos(a), n, W.unit(-s * math.sin(a) * 128 + UP * math.cos(a) * 230), (34, 34, 47), GOLD if i % 2 else JADE) for i, a in enumerate(np.linspace(-0.45, math.pi + 0.45, 15))]; w.part = "number of the gate"; write_(w, str(q + 1), p + UP * -185 + n * 14, n, UP, 11, 9, W.BLUE); w.part = "rope of the gate"; [w.plate(p + s * 30 * i + UP * (-500 - 12 * (1 - (i / 2.6) ** 2)) + n * 30, n, W.unit(s + UP * 0.1 * i), (10, 10, 27), RUBY) for i in range(-2, 3)]
    r = np.random.default_rng(12); w.part = "stone icicle"
    for q in range(46):
        d = W.fibonacci(130)[q]; p = d * 985; L = int(2 + 3 * r.random())
        if d[1] < 0.55 or (d[2] > 0.35 and abs(d[0]) < 0.5): continue
        [w.ring(p - UP * (30 + 48 * m), UP, max(8, 40 - 10 * m), 46, 22, max(5, 9 - 2 * m), W.BLUE if m % 2 else RUBY) for m in range(L) if np.linalg.norm(p - UP * (30 + 48 * m)) > 540]
    c = np.array([215.0, -500.0, 760.0]); w.part = "moth with a book"; orb(w, c + UP * 40, 26, 14, W.BLUE, 10); [w.ring(c + UP * (6 - 20 * m), UP, 20 - 3 * m, 17, 11, 8, GOLD) for m in range(3)]; [[w.plate(c + X * e * (36 + 27 * i) + UP * (18 + 5 * i - 18 * j) - Z * 12, Z, W.unit(X * e + UP * 0.25), (25 + 5 * i, 8, 25), (JADE, RUBY)[(i + int(j)) % 2]) for i in range(3) for j in (0, 1.6)] for e in (-1, 1)]; w.part = "book of the moth"; [w.plate(c + X * 17 * e - UP * 2 + Z * 40, W.unit(Z * 0.6 + UP + X * -0.3 * e), Z, (32, 7, 38), W.BLUE) for e in (-1, 1)]
    w.part = "windsock"; o = np.array([745.0, 330.0, 240.0]); w.rod([o - UP * 250, o + UP * 40], 11, 11, 52, W.BLUE, normal=Z); [w.ring(o + X * -(22 + 33 * m) - UP * 3 * m * m, W.unit(X + UP * 0.12 * m), 38 - 5 * m, 31, 11, 11 - m, RUBY if m % 2 else GOLD) for m in range(5)]; w.part = "floor of stones"; ground(w, lambda m, q: RUBY if (q * 3 + m) % 7 == 0 else W.BLUE if (q + m) % 3 else JADE)


def build(w):
    captain(w)
    passengers(w)
    port(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "goggles of the captain", "nose of the captain", "smile of the captain", "tooth of the captain", "ear of the captain", "cap of the captain", "fur of the captain", "face of the captain", "foot of the captain", "hat of the lady bat", "eye of the lady bat", "nose of the lady bat", "ear of the lady bat", "handbag", "lady bat", "eye of the stout bat", "nose of the stout bat", "ear of the stout bat", "news", "newspaper", "stout bat", "foot of the lady bat", "foot of the stout bat", "folded wing", "moth with a book", "book of the moth", "letter on the board", "board", "suitcase", "number of the gate", "gate", "rope of the gate", "windsock", "stone icicle", "floor of stones")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Traffic", "membrane": "Bats", "cytoplasm": ("Moth", "streams"), "sky": "Untildark"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Osprey", "element": "Space", "count": 4},
]
HIVES = []
