"""A cave under a main road, below a grating, in January."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "wheretheotherone"
SEED = 5663
NAME = "This Is Where the Other One Goes"
DESCRIPTION = "The core is a glove. It is a left one. They are nearly all left ones. They come down through the bars when it is dark, and wet through, and very upset, and somebody shakes hands with them. They are asked where they were last seen. Then there is soup. The long white one came from the opera, and she has never got used to it. The gardener does the door. There is a pair here, which is a thing that they do not like to mention. They are mittens, and they came on a string, and they are very happy, and they sit at the back. A sock came once. He was quite sure that he had the right address. They had a meeting, and they let him stay, and he does the washing up, with nothing to complain about but the draught."
ORIGIN = {
    "maker": "a glove",
    "today": "which is waving",
    "needs": "an enormous knitted glove with five spread fingers, stripes, a heart on the palm and a ribbed cuff, a long opera glove with buttons and a ring, a gardener's glove with patches and a thorn in it, a pair of mittens on a string, a sock, rows of small gloves on pegs, a grating with light coming down through it, a pot of soup on a fire, coins and a floor of cobbles",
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


def finger(w, a, d, L, r0, n_, t1, t2, nm, side):
    d = W.unit(d); s = W.unit(np.cross(d, side)); b = np.cross(s, d); w.part = nm
    for m in range(n_ + 1):
        r = r0 * (1.0 if m < n_ - 1 else 0.86 if m == n_ - 1 else 0.50); o = a + d * L * (m + 0.5) / n_; k_ = max(6, int(2 * math.pi * r / 50))
        for q in range(k_): v = 2 * math.pi * (q + 0.5 * (m % 2)) / k_; g = s * math.cos(v) + b * math.sin(v); (w.plate(o + g * r, W.unit(g + d * (0 if m < n_ - 1 else 0.6 if m == n_ - 1 else 1.4)), W.unit(d - g * (0 if m < n_ - 1 else 0.5 if m == n_ - 1 else 1.0)), (2 * math.pi * r / k_ * 0.94, 17, L / n_ * 0.93), t2 if m % 3 == 1 else t1) if np.linalg.norm(o + g * r) > 500 else None)


def glove(w):
    for q, (a, L, r, n_) in enumerate(((0.62, 330, 92, 6), (0.21, 400, 98, 7), (-0.20, 390, 98, 7), (-0.60, 290, 86, 5))): d = np.array([math.sin(a) * 0.92, math.cos(a), 0]); d = W.unit(d); finger(w, d * 440, W.unit(d + UP * 0.12), L, r, n_, JADE, (GOLD, RUBY, GOLD, RUBY)[q], "finger of the glove", Z)
    finger(w, np.array([-430.0, -70.0, 60.0]), np.array([-0.86, 0.50, 0.05]), 360, 98, 6, JADE, RUBY, "thumb of the glove", Z)
    w.part = "heart on the palm"; P = [(16 * math.sin(t) ** 3, 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) for t in np.linspace(0, 2 * math.pi, 35)[:-1]]
    for k_, t_ in ((0.0208, RUBY), (0.0135, RUBY), (0.0062, GOLD)): [w.plate(F(x * k_, y * k_ + 0.10) * 522, F(x * k_, y * k_), W.unit(F(x2 * k_, y2 * k_) - F(x * k_, y * k_) + 1e-6), (32, 21, max(9, 0.92 * 500 * k_ * math.hypot(x2 - x, y2 - y))), t_) for (x, y), (x2, y2) in list(zip(P, P[1:] + P[:1]))[::1 if k_ > 0.01 else 3]]
    w.part = "cuff of the glove"; [[w.plate(np.array([R * math.cos(a), -392 - 52 * m, R * math.sin(a)]), np.array([math.cos(a), 0, math.sin(a)]), UP, (31, 26 if q % 2 else 15, 49), GOLD if q % 2 else RUBY) for q, a in enumerate(2 * math.pi * np.arange(68) / 68)] for m in range(4) for R in (400 + 5 * m,) if math.hypot(R, 392 + 52 * m) > 512]
    w.part = "knitting of the glove"; shell(w, lambda d: RUBY if abs(d[1] + 0.66) < 0.06 else GOLD if abs(d[1] + 0.54) < 0.06 else JADE, 27, 483.0, 40)


def person(w, h, look_, L4, r0, t1, t2, nm, H):
    f = W.unit(np.array(look_)); s = W.unit(np.cross(UP, f)); g0 = W.unit(np.array([f[0], 0, f[2]])); a = h - UP * 60
    for q, (v, L) in enumerate(zip((-0.52, -0.17, 0.17, 0.50), L4)): d = W.unit(UP + s * v * 0.9 + g0 * 0.10); finger(w, a + s * 78 * v * 2.95 + UP * 14, d, L, r0, 5, t1, t2 if q % 2 else t1, "finger of " + nm, g0)
    finger(w, a - UP * 60 + s * 96, W.unit(UP * 0.62 + s * 0.8 + g0 * 0.2), 170, r0 * 1.02, 4, t1, t2, "finger of " + nm, g0); w.part = nm
    for m in range(H): rx = (128, 132, 126, 112, 98, 90, 88, 90, 96, 104)[m]; rz = (62, 68, 68, 66, 64, 62, 62, 64, 68, 74)[m]; n_ = 20; [w.plate(a - UP * (4 + 34 * m) + s * rx * math.cos(v) + g0 * rz * math.sin(v), W.unit(s * math.cos(v) / rx + g0 * math.sin(v) / rz), UP, (2 * math.pi * (rx + rz) / 2 / n_ * 0.93, 16, 32), t2 if m in (H - 1, H - 2) else t1) for v in 2 * math.pi * (np.arange(n_) + 0.5 * (m % 2)) / n_]
    return a, s, g0


def two(w):
    a, s, g0 = person(w, np.array([-356.0, -190.0, 655.0]), (0.34, 0.1, 0.92), (170, 205, 198, 158), 32, W.BLUE, W.BLUE, "the opera glove", 10); w.part = "button of the opera glove"; [w.ring(a + g0 * 82 - UP * (110 + 36 * m) + s * 14, g0, 11, 13, 11, 7, GOLD) for m in range(6)]; w.part = "ring on the opera glove"; o = a + s * 48 + UP * 82 + g0 * 7; w.ring(o, W.unit(UP + s * 0.15 + g0 * 0.1), 53, 16, 12, 15, GOLD); [w.plate(o + g0 * 68, g0, W.unit(UP + s * v), (15, 14, 24), RUBY) for v in (-0.5, 0.5)]; w.part = "lace of the opera glove"; [w.ring(a - UP * 330 + s * 112 * math.cos(v) + g0 * 84 * math.sin(v), W.unit(s * math.cos(v) + g0 * math.sin(v)), 18, 14, 9, 7, RUBY) for v in 2 * math.pi * np.arange(15) / 15]
    a, s, g0 = person(w, np.array([356.0, -195.0, 655.0]), (-0.34, 0.1, 0.92), (140, 166, 160, 128), 36, GOLD, RUBY, "the gardener's glove", 9); w.part = "patch"; [w.plate(a + g0 * 84 + s * 27 * (i - 0.5) + UP * (-62 + 27 * j), g0, UP, (25, 10, 25), JADE if (i + j) % 2 else W.BLUE) for i in (0, 1, 2) for j in (0, 1, 2)]; w.part = "thorn"; w.rod([a + s * -46 + UP * 96 + g0 * 46, a + s * -52 + UP * 142 + g0 * 88], 9, 9, 26, W.BLUE, normal=s); w.part = "flower in the cuff"; c = a - UP * 236 + g0 * 88 + s * 34; w.rod([c - UP * 30, c + UP * 40], 7, 7, 30, JADE, normal=g0); [w.plate(c + UP * 62 + (s * math.cos(v) + UP * math.sin(v)) * 23, g0, s * math.cos(v) + UP * math.sin(v), (17, 9, 23), RUBY) for v in 2 * math.pi * np.arange(6) / 6]; w.ring(c + UP * 62 + g0 * 8, g0, 8, 12, 8, 6, W.BLUE)


def little(w, c, n, k, t, t2, rot=0.0):
    n = W.unit(n); s = W.unit(np.cross(UP, n)); u = W.unit(np.cross(n, s) * math.cos(rot) + s * math.sin(rot)); s = np.cross(u, n); [w.plate(c + s * 13 * i * k, n, u, (24 * k / 1.9, 17, 40 * k), t) for i in (-1, 0, 1)]; [w.plate(c + (u * (40 - 3 * abs(i)) + s * 12.5 * i) * k, n, W.unit(u + s * 0.16 * i), (10 * k, 14, (34 - 5 * abs(i)) * k), t) for i in (-1.5, -0.5, 0.5, 1.5)]; w.plate(c + (s * 29 + u * 6) * k, n, W.unit(u + s * 0.9), (10 * k, 14, 28 * k), t); [w.plate(c + (s * 13 * i - u * 30) * k, n, u, (11 * k, 17, 15 * k), t2) for i in (-1, 0, 1)]


def cave(w):
    for q, p, n in back(870.0, 19, 0.92, 2.08):
        s = np.cross(UP, n)
        for r in range(5):
            y = -400 + 178 * r
            if np.linalg.norm(p + UP * (y + 90)) > 1000: continue
            w.part = "glove on a peg"; little(w, p + UP * (y + 20 + 14 * math.sin(q * 2 + r)) + n * 10, n, 1.45, (JADE, RUBY, W.BLUE, GOLD)[(q + 2 * r) % 4], (GOLD, W.BLUE, RUBY, JADE)[(q + 2 * r) % 4], 0.30 * math.sin(q * 1.9 + r)); w.part = "peg rail"; (w.plate(p + UP * (y - 56), n, s, (15, 20, 132), RUBY if r % 2 else W.BLUE))
    c = np.array([0.0, 800.0, 330.0]); w.part = "grating"; [w.plate(c + X * 62 * i, UP, Z, (24, 24, 260), W.BLUE) for i in range(-4, 5)]; [w.plate(c + X * 292 * e, UP, Z, (24, 40, 300), RUBY) for e in (-1, 1)]; [w.plate(c + Z * 146 * e + X * 74 * i, UP, X, (24, 40, 70), RUBY) for e in (-1, 1) for i in range(-3, 4)]
    w.part = "light through the bars"; [w.rod([np.array([e * 330.0 + 95 * e * i, 740.0 - 30 * i, 300.0]), np.array([e * 560.0 + 120 * e * i, 220.0 - 30 * i, 330.0 - 60 * i])], 15, 6, 58, W.BLUE, normal=Z) for e in (-1, 1) for i in range(3)]
    c = np.array([0.0, -520.0, 735.0]); w.part = "pot of soup"; [w.ring(c + UP * (-14 + 25 * m), UP, (56, 72, 78, 72)[m], 24, 16, (15, 19, 21, 19)[m], RUBY if m != 3 else W.BLUE) for m in range(4)]; w.ring(c + UP * 52, UP, 38, 10, 46, 12, GOLD); w.part = "steam"; [w.ring(c + np.array([26 * math.sin(m * 1.4), 82.0 + 30 * m, 20.0]), UP, 13 + 4 * m, 13, 9, 7, W.BLUE) for m in range(4)]; w.part = "fire"; [w.plate(c + np.array([46 * math.cos(a), -44.0, 46 * math.sin(a)]), np.array([math.cos(a), 0.2, math.sin(a)]), UP, (20, 12, 34), GOLD) for a in 2 * math.pi * np.arange(9) / 9]
    w.part = "string"; a, b = np.array([600.0, 60.0, 330.0]), np.array([800.0, 30.0, 190.0]); w.rod([a + UP * 60, a + (b - a) * 0.25 + UP * 118, a + (b - a) * 0.6 + UP * 122, b + UP * 64], 9, 9, 32, W.BLUE, normal=Z); w.part = "mitten on a string"
    for o in (a, b): n = W.unit(np.array([-0.4, 0, 0.9])); s = np.cross(UP, n); [w.plate(o + s * 25 * i + UP * (0 + 46 * j), n, UP, (23, 34, 43), RUBY if j < 1 else GOLD) for i in (-1, 0, 1) for j in (-1, 0)]; [w.plate(o + s * 22 * i + UP * 36, n, UP, (21, 28, 26), RUBY) for i in (-0.5, 0.5)]; w.plate(o + s * 52 - UP * 4, n, W.unit(UP + s * 0.7), (20, 26, 44), RUBY); [w.plate(o + s * 13 * e + n * 22 - UP * 2, n, UP, (9, 8, 11), W.BLUE) for e in (-1, 1)]; [w.plate(o + s * 9 * v + n * 22 - UP * (28 - 2 * v * v), n, W.unit(s + UP * 0.25 * v), (5, 8, 9), W.BLUE) for v in (-1, 0, 1)]
    w.part = "sock"; o = np.array([-725.0, 60.0, 260.0]); n = W.unit(np.array([0.45, 0, 0.88])); s = np.cross(UP, n); [w.ring(o + UP * (90 - 36 * m), UP, 40, 34, 14, 10, W.BLUE if m % 2 else RUBY) for m in range(4)]; [w.ring(o - UP * (62 + 7 * m) + s * (22 + 34 * m), s, 40 - 5 * m, 32, 14, 10, GOLD if m == 2 else RUBY if m % 2 else W.BLUE) for m in range(3)]
    w.part = "coin"; r = np.random.default_rng(5); [w.ring(np.array([R * math.cos(a), GROUND + 22, R * math.sin(a)]), UP, 11, 8, 13, 7, GOLD) for R, a in ((r.uniform(520, 830), r.uniform(0.2, 2.9)) for _ in range(16))]; w.part = "cobble"; ground(w, lambda m, q: RUBY if (q * 3 + m) % 5 == 0 else W.BLUE if (q + m) % 2 else JADE if m % 2 else W.BLUE)


def build(w):
    glove(w)
    two(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "heart on the palm", "finger of the glove", "thumb of the glove", "cuff of the glove", "knitting of the glove", "ring on the opera glove", "button of the opera glove", "lace of the opera glove", "finger of the opera glove", "the opera glove", "thorn", "patch", "flower in the cuff", "finger of the gardener's glove", "the gardener's glove", "string", "mitten on a string", "sock", "grating", "light through the bars", "pot of soup", "steam", "fire", "glove on a peg", "peg rail", "coin", "cobble")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Tuft", "membrane": "Itisallintheneck", "cytoplasm": ("Mitten", "clumps"), "sky": "Askmein"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
