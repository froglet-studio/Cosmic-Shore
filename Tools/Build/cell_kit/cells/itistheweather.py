"""Underneath an island, half way across the sea."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "itistheweather"
SEED = 5638
NAME = "They Think That It Is the Weather That Changes"
DESCRIPTION = "The core is the tortoise. There is an island with a school on it, and a bus, and it is on her back, and nobody up there has ever asked. She is four thousand, and she is on a long swim to see her sister. They think that it is the weather that changes. One year they had palm trees. There is a pilot fish out in front with a map, and somebody to hold the lamp at night. When she has to come up for a breath they call it low tide, and the children all run out on the sand with buckets, and somebody has left a spade in her. She does not mind. She goes very steadily on a Sunday, because of the cakes. She would like to know what they have named it. She would like it to be something pretty."
ORIGIN = {
    "maker": "the tortoise",
    "today": "who is on a long swim to see her sister",
    "needs": "a sea tortoise whose great shell is the core, her head with kind old eyes, four flippers, an island on her back with a school with a bell, a bus, houses, palm trees and a flagpole, the top of the sea seen from below with the bottoms of boats, a pilot fish in a cap with a map, a fish with a lamp on a stalk, a shoal, weed, bubbles and the floor of the sea",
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


def tortoise(w):
    h = np.array([0.0, -235.0, 640.0]); f = W.unit(Z + UP * 0.12); s = X; u = np.cross(f, s); u = u if u[1] > 0 else -u; w.part = "eye of the tortoise"
    for e in (-1, 1): n = W.unit(f + s * 0.5 * e); [w.ring(h + s * 62 * e + u * 34 + f * 78, n, r, 18, b, k, t) for r, b, k, t in ((33, 17, 13, GOLD), (17, 14, 8, RUBY))]; w.part = "eyelid of the tortoise"; w.rod([h + s * 62 * e + u * 34 + f * 84 + (s * math.cos(a) + u * math.sin(a)) * 47 for a in np.linspace(0.1, math.pi - 0.1, 6)], 20, 24, 28, JADE, normal=n); w.part = "eye of the tortoise"
    w.part = "smile of the tortoise"; [w.plate(h + f * (118 - 3.0 * q * q) + s * 19 * q - u * (42 - 1.9 * q * q), W.unit(f + s * 0.16 * q), W.unit(s + u * 0.2 * q), (13, 13, 20), RUBY) for q in range(-4, 5)]; w.part = "nostrils"; [w.plate(h + f * 122 + s * 13 * e - u * 4, f, u, (8, 12, 13), RUBY) for e in (-1, 1)]
    w.part = "head of the tortoise"; [w.plate(h + (s * d[0] * 112 + u * d[1] * 92 + f * d[2] * 112), W.unit(s * d[0] + u * d[1] + f * d[2]), W.unit(np.cross(s * d[0] + u * d[1] + f * d[2], s + 0.1 * f)), (40, 14, 40), W.BLUE) for d in W.fibonacci(64)]
    w.part = "neck of the tortoise"; [w.ring(np.array([0, -262.0 - 4 * m, 530 - 30 * m]), W.unit(Z + UP * 0.1), 96 + 4 * m, 27, 17, 19, JADE if m % 2 else W.BLUE) for m in range(2)]
    w.part = "flipper"
    for e in (-1, 1):
        for A, B, W0 in ((np.array([430.0 * e, -300, 330]), np.array([850.0 * e, -400, 400]), 168), (np.array([400.0 * e, -350, -330]), np.array([720.0 * e, -470, -500]), 130)):
            g = B - A; L = np.linalg.norm(g); g = g / L; n = W.unit(np.cross(g, Z) * (1 if e > 0 else -1) + UP * 0.2); n = W.unit(n - g * (n @ g)); z = np.cross(g, n)
            for m in range(8):
                t = (m + 0.5) / 8; wd = W0 * (math.sin(math.pi * (0.25 + 0.72 * t))) ** 0.8; [w.plate(A + g * L * t + z * (wd * (i - 1) / 3 - 46 * t * t), n, g, (wd / 3 - 3, 24, L / 8 - 3), JADE if (m + i) % 2 else W.BLUE) for i in range(3)]
    w.part = "edge of the shell"
    for q in range(36): a = 2 * math.pi * q / 36; d = np.array([math.cos(a), 0, math.sin(a)]); w.plate(d * 536 - UP * 178, W.unit(d + UP * 0.5), np.cross(UP, d), (74, 26, 90), GOLD if q % 2 else RUBY)
    w.part = "plate of the shell"
    C = [np.array([math.cos(a) * math.cos(v), math.sin(v), math.sin(a) * math.cos(v)]) for v, n, o in ((0.0, 11, 0), (0.46, 9, 0.5)) for a in 2 * math.pi * (np.arange(n) + o) / n]
    for i, d in enumerate(C): [w.ring(d * (504 + 7 * j), d, r, 17, b, 6 * k, t) for j, (r, b, k, t) in enumerate(((118, 30, 3, RUBY), (82, 28, 2, GOLD), (46, 26, 1, GOLD)))]; w.ring(d * 526, d, 17, 15, 22, 6, W.BLUE)
    w.part = "tortoise"; shell(w, lambda d: JADE if d[1] < 0.72 else None, 23, 484.0, 72)


def island(w):
    w.part = "sand of the island"
    for m in range(5): R = 70 + 88 * m; y = 584 - 0.00052 * R * R * 1.0; n = max(6, int(2 * math.pi * R / 92)); [w.plate(np.array([R * math.cos(a), y, R * math.sin(a) * 0.72]), W.unit(UP + np.array([math.cos(a), 0, math.sin(a)]) * R * 0.001), np.array([-math.sin(a), 0, math.cos(a)]), (84, 16, 2 * math.pi * R / n * 0.9), GOLD) for a in 2 * math.pi * np.arange(n) / n]
    B = lambda x, z: np.array([x, 600 - 0.00052 * x * x, z]); w.part = "school"; o = B(-90, 60); [w.plate(o + X * 44 * i + UP * (30 + 50 * j) + Z * 40, Z, UP, (42, 14, 48), W.BLUE if (i + j) % 2 == 0 else RUBY) for i in (-1, 0, 1) for j in (0, 1)]; [w.plate(o + UP * (106 + 21 * m) + Z * 34, Z, X, (19, 60, 160 - 42 * m), RUBY) for m in range(3)]; w.ring(o + UP * 184 + Z * 34, Z, 22, 26, 13, 10, W.BLUE)
    w.part = "bus"; o = B(95, 130); [w.plate(o + X * 42 * i + UP * (34 + 34 * j), Z, UP, (40, 44, 31), JADE if j == 0 else (W.BLUE if i else RUBY)) for i in (-1, 0, 1) for j in (0, 1)]; w.plate(o + UP * 88, UP, X, (48, 12, 130), RUBY); [w.ring(o + X * 38 * e + UP * 13 + Z * 26, Z, 13, 12, 10, 8, W.BLUE) for e in (-1, 1)]
    w.part = "palm tree"
    for x, z, H in ((235.0, 40.0, 190), (-265.0, 60.0, 170), (330.0, 0.0, 140), (20.0, -60.0, 250), (-350.0, 0.0, 130)):
        o = B(x, z); P = [o + UP * (12 + H * t) + X * 34 * t * t for t in np.linspace(0, 1, 6)]; w.rod(P, 17, 17, 36, GOLD, normal=Z); [w.rod([P[-1] + UP * 14, P[-1] + UP * 34 + d * 48, P[-1] + UP * 16 + d * 92], 20, 9, 46, JADE, normal=UP) for d in (np.array([math.cos(a), 0, math.sin(a)]) for a in 2 * math.pi * np.arange(6) / 6 + 0.3)]
    w.part = "small house"; [([w.plate(B(x, z) + UP * 32 + X * 17 * i, Z, UP, (32, 40, 46), t) for i in (-1, 1)], [w.plate(B(x, z) + UP * (66 + 18 * m), Z, X, (16, 46, 86 - 34 * m), RUBY) for m in range(2)]) for x, z, t in ((165.0, 10.0, W.BLUE), (-185.0, -10.0, JADE), (285.0, 110.0, W.BLUE), (-290.0, 120.0, W.BLUE))]
    w.part = "top of the sea"
    for m in range(4):
        R = 560 + 96 * m; n = int(2 * math.pi * R / 118)
        for q in range(n): a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; y = 318 + 15 * math.sin(3 * a + m * 1.6); p = np.array([R * math.cos(a), y, R * math.sin(a)]); (w.plate(p, W.unit(UP + X * 0.15 * math.cos(3 * a + m)), np.array([-math.sin(a), 0, math.cos(a)]), (88, 13, 110), (W.BLUE, JADE, W.BLUE, RUBY)[(m + q // 2) % 4]) if p[2] < 330 or abs(p[0]) > 660 else None)
    w.part = "bottom of a boat"
    for q, (x, z) in enumerate(((720.0, 60.0), (-700.0, 120.0), (-640.0, -330.0), (650.0, -300.0))):
        o = np.array([x, 352.0, z]); [w.plate(o + UP * (20 * j) + Z * 0, UP, X, (62 + 10 * j, 18, 120 + 34 * j), RUBY if j == 0 else GOLD) for j in range(3)]; w.rod([o + UP * 58, o + UP * 190], 11, 11, 60, GOLD, normal=Z); [w.plate(o + UP * (86 + 26 * j) + X * (40 - 9 * j), Z, UP, (74 - 20 * j, 9, 25), W.BLUE if q % 2 else JADE) for j in range(4)]


def under(w):
    for x, t, nm in ((360.0, W.BLUE, "pilot fish"), (-360.0, RUBY, "fish with a lamp")):
        e0 = 1 if x > 0 else -1; h = np.array([x, -215.0 - (40 if x < 0 else 0), 650.0]); f = W.unit(np.array([-0.40 * e0, 0.06, 0.91])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); K = 1.0 if x > 0 else 1.18; w.part = "eye of the " + nm
        for e in (-1, 1): n = W.unit(f + s * 0.4 * e); w.ring(h + s * 58 * e * K + u * 40 + f * 92 * K, n, 30, 17, 20, 13, GOLD if x > 0 else W.BLUE); w.plate(h + s * 57 * e * K + u * 40 + f * 100 * K, n, u, (20, 14, 22), RUBY if x > 0 else JADE)
        w.part = "mouth of the " + nm
        if x > 0: w.ring(h - u * 26 + f * 128, f, 25, 21, 16, 10, RUBY)
        else: [w.plate(h - u * (44 - 1.6 * q * q) + f * (142 - 3 * q * q) + s * 24 * q, W.unit(f + s * 0.18 * q), W.unit(s + u * 0.2 * q), (15, 16, 25), GOLD) for q in range(-4, 5)]; [w.plate(h - u * (24 - 1.6 * q * q) + f * (142 - 3 * q * q) + s * 24 * q, f, u, (13, 12, 22), W.BLUE) for q in (-3, -1, 1, 3)]
        w.part = nm
        for m in range(12): R = (128 * math.sin(math.pi * (m + 1.6) / 14.5) ** 0.7) * K; c = h + f * (92 - 30 * m) * K - UP * 3.0 * m * m * 0.4; w.ring(c, W.unit(f - UP * 0.12), R, 27 * K, 18, max(9, int(R / 5.6)), (t if m % 3 else (JADE if x > 0 else GOLD)))
        w.part = "fin of the " + nm; [w.rod([h + s * e * 120 * K - UP * 20, h + s * e * 180 * K - UP * (40 + 30 * i), h + s * e * 222 * K - UP * (70 + 50 * i)], 30, 13, 44, GOLD if x > 0 else JADE, normal=f) for e in (-1, 1) for i in range(3)]
        if x > 0: w.part = "cap of the pilot fish"; [w.ring(h + u * (112 + 21 * m), u, (72, 70, 52)[m], 20, 18 if m < 2 else 36, 17, RUBY if m else GOLD) for m in range(3)]; w.part = "map"; c = h + f * 150 - UP * 150; n = W.unit(f + UP * 0.7); v = W.unit(UP - n * n[1]); z = np.cross(v, n); [w.plate(c + z * 48 * i, W.unit(n + z * 0.25 * (-1) ** i), v, (46, 10, 124), GOLD) for i in (-1, 0, 1)]; [w.plate(c + n * 15 + z * (-54 + 27 * q) + v * 30 * math.sin(1.4 * q), n, W.unit(z + v * 0.7 * math.cos(1.4 * q)), (9, 9, 21), RUBY) for q in range(5)]
        else: w.part = "lamp on a stalk"; w.rod([h + u * 140, h + u * 220 + f * 30, h + u * 236 + f * 110, h + u * 190 + f * 150], 13, 13, 44, RUBY, normal=s); orb(w, h + u * 158 + f * 158, 30, 20, W.BLUE, 12)
    r = np.random.default_rng(9); w.part = "shoal"
    for q in range(44): a = math.pi * (0.94 + 1.12 * r.uniform(0, 1)); R = 700 + 210 * r.uniform(0, 1); o = np.array([math.cos(a) * R, -260 + 420 * r.uniform(0, 1), math.sin(a) * R]); [w.plate(o + X * 27 * i, Z, X, ((24, 14)[i], 9, (34, 17)[i]), (JADE, GOLD, W.BLUE)[q % 3]) for i in (0, 1)]
    w.part = "weed"
    for q, p, n in back(850.0, 17, 0.86, 2.14): x = np.cross(UP, n); H = 5 + q % 4; w.rod([p + UP * (GROUND + 8 + 56 * m) + x * 30 * math.sin(m * 1.1 + q) for m in range(H)], 34, 11, 56, (RUBY, JADE, GOLD)[q % 3], normal=n)
    w.part = "floor of the sea"; ground(w, lambda m, q: (W.BLUE, RUBY, GOLD)[(q + 2 * m) % 3])


def build(w):
    tortoise(w)
    island(w)
    under(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the tortoise", "eyelid of the tortoise", "smile of the tortoise", "nostrils", "head of the tortoise", "neck of the tortoise", "edge of the shell", "plate of the shell", "tortoise", "flipper", "school", "bus", "palm tree", "small house", "sand of the island", "bottom of a boat", "top of the sea", "eye of the pilot fish", "mouth of the pilot fish", "cap of the pilot fish", "map", "fin of the pilot fish", "pilot fish", "eye of the fish with a lamp", "mouth of the fish with a lamp", "lamp on a stalk", "fin of the fish with a lamp", "fish with a lamp", "shoal", "weed", "floor of the sea")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Coral", "membrane": "Skyislands", "cytoplasm": ("Stiffbreeze", "clumps"), "sky": "Mermaids"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Pelican", "element": "Mass", "count": 3},
    {"species": "Osprey", "element": "Time", "count": 4},
    {"species": "Pike", "element": "Charge", "count": 4},
    {"species": "Penguin", "element": "Space", "count": 3},
]
HIVES = []
