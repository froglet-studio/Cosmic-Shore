"""The mills inside the hill, where they do the dark."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "comesinlumps"
SEED = 5708
NAME = "It Comes In Lumps, to Start With"
DESCRIPTION = "The core is the great stone. The dark comes up out of the ground in lumps, and you can't put it out like that, or people would trip on it. It has to go through the mill. They do it twice for the winter. The summer dark goes through five times, and it is so fine that you can still see your hand and hear next door. It is put into sacks, and it goes out on the carts at tea time, and they start with the corners. The wind for the sails is brought in by a hole in the side, and it has to wipe its feet. There was a muddle in the spring, and one of the sacks went to a baker. He did say that it felt a bit light. There was a loaf in the town that nobody could find for three days, and it was on the table."
ORIGIN = {
    "maker": "the great stone",
    "today": "that grinds the dark",
    "needs": "a great round millstone with cut grooves and a gold band, six windmills standing in a cave with lattice sails turning, lumps of dark on a belt, a chute with fine dark pouring down, heaps of tied sacks, millers in tall hats seen from behind, a baker with one loaf, a round hole that the wind comes in by, streaks of wind and rock walls",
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


def stone(w):
    w.part = "groove of the millstone"
    for k in range(10):
        for m in range(9): a = 2 * math.pi * k / 10 + 0.075 * m; t = 0.26 + 0.135 * m; p = np.array([math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)]); p2 = np.array([math.sin(t + 0.02) * math.cos(a + 0.012), math.sin(t + 0.02) * math.sin(a + 0.012), math.cos(t + 0.02)]); w.plate(p * 508, p, W.unit(p2 - p), (15 + 1.6 * m, 16, 64), W.BLUE)
    w.part = "eye of the millstone"; d = Z; w.ring(Z * 516, Z, 78, 30, 26, 18, GOLD); w.ring(Z * 510, Z, 34, 20, 30, 10, JADE); w.part = "band of the millstone"; [w.plate(np.array([math.cos(a) * 512, math.sin(a) * 512, z]), np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]), (40, 22, 2 * math.pi * 512 / 46 - 5), GOLD) for a in 2 * math.pi * np.arange(46) / 46 for z in (0.0,)]
    w.part = "millstone"; shell(w, lambda d: RUBY, 27, 482.0, 60); w.part = "stand of the millstone"; [w.rod([np.array([e * 300.0, GROUND + 14, z]), np.array([e * 330.0, -390.0, z * 0.7])], 60, 60, 66, GOLD, normal=Z) for e in (-1, 1) for z in (-260.0, 260.0)]


def mill(w, c, g, k, t, t2, turn):
    g = W.unit(np.array([g[0], 0, g[2]])); s = np.cross(UP, g); w.part = "windmill"; H = 9
    for m in range(H): w.ring(c + UP * (30 + 58 * m) * k, UP, (106 - 7.5 * m) * k, 55 * k, 26, 14, W.BLUE if m % 4 == 2 else t)
    w.part = "window of a windmill"; [w.ring(c + UP * y * k + g * (R + 20) * k, g, 17 * k, 16, 22 * k, 8, GOLD if t != GOLD else JADE) for y, R in ((150, 92), (330, 68))]; w.part = "cap of a windmill"; top = c + UP * (30 + 58 * H) * k; [w.ring(top + UP * 27 * m * k, UP, (62 - 17 * m) * k, 26 * k, 26, 12 - 2 * m, t2) for m in range(3)]
    o = top - UP * 10 * k + g * 92 * k; w.part = "hub"; w.ring(o, g, 16 * k, 44, 20, 8, GOLD); w.part = "sail of a windmill"
    for q in range(4):
        a = turn + math.pi / 2 * q; d = s * math.cos(a) + UP * math.sin(a); v = -s * math.sin(a) + UP * math.cos(a); L = 300 * k
        if np.linalg.norm(o + d * L) > 1090: L = 205 * k
        if np.linalg.norm(o + d * L) > 1090: continue
        w.rod([o + d * 26 * k, o + d * L], 15 * k, 15 * k, 52, W.BLUE, normal=g); w.rod([o + d * 70 * k + v * 58 * k, o + d * L + v * 58 * k], 11 * k, 11 * k, 48, W.BLUE, normal=g); [w.plate(o + d * z + v * 32 * k, g, v, (11 * k, 10, 42 * k), t2 if j % 2 else W.BLUE) for j, z in enumerate(np.arange(76 * k, L, 29 * k))]


def sack(w, c, k, t=JADE): w.part = "sack"; [w.ring(c + UP * 25 * m * k, UP, (30, 38, 34, 15)[m] * k, 24 * k, 17 * k, (8, 10, 9, 6)[m], t) for m in range(4)]; w.ring(c + UP * 100 * k, UP, 18 * k, 14 * k, 14 * k, 7, GOLD)


def work(w):
    for (a, R, k, t, t2, turn) in ((0.98, 780.0, 1.06, RUBY, GOLD, 0.35), (-0.98, 790.0, 1.06, GOLD, RUBY, 0.8), (1.55, 800.0, 1.0, GOLD, JADE, 0.1), (-1.60, 800.0, 1.0, JADE, GOLD, 0.55), (2.25, 760.0, 1.1, JADE, RUBY, 1.1), (-2.30, 760.0, 1.1, RUBY, JADE, 0.2)): c = np.array([math.sin(a) * R, GROUND + 14, math.cos(a) * R]); mill(w, c, np.array([-c[0] * 0.7, 0, 260.0 - c[2] * 0.4]), k, t, t2, turn)
    w.part = "chute"; A, B = np.array([-60.0, -455.0, 470.0]), np.array([-150.0, -548.0, 760.0]); [w.rod([A + X * 52 * v, B + X * 52 * v], 16, 40, 48, GOLD, normal=UP) for v in (-1, 1)]; w.part = "fine dark"; [w.plate(A + (B - A) * t + X * 28 * v + UP * 4, UP, B - A, (25, 11, 30), JADE if (i + v) % 2 else W.BLUE) for i, t in enumerate(np.linspace(0.04, 0.96, 9)) for v in (-1, 0, 1)]
    r = np.random.default_rng(4); w.part = "lump of dark"
    for i in range(16): p = np.array([60 + 34 * i * 0.9, GROUND + 46 + 0.6 * i, 560.0 - 24 * i + 210]); (w.plate(p, W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (46, 40, 52), JADE) if np.linalg.norm(p) > 540 else None)
    w.part = "belt"; [w.plate(np.array([60 + 30.6 * i, GROUND + 12, 770.0 - 24 * i]), UP, W.unit(np.array([30.6, 0, -24.0])), (76, 13, 36), RUBY if i % 2 else GOLD) for i in range(17)]
    walker(w, np.array([-340.0, GROUND + 16, 680.0]), np.array([0.4, 0, -0.9]), 1.5, W.BLUE, JADE, W.BLUE, (-10, 60), "miller"); walker(w, np.array([370.0, GROUND + 16, 740.0]), np.array([-0.6, 0, -0.8]), 1.4, GOLD, W.BLUE, W.BLUE, (0, 0), "baker"); w.part = "loaf that nobody can find"; c = np.array([255.0, -400.0, 700.0]); [w.ring(c + X * 24 * m, X, (20, 27, 27, 20)[m], 22, 16, 9, RUBY) for m in range(4)]
    [sack(w, np.array([x, GROUND + 26 + y, z]), 1.0, JADE) for x, y, z in ((-470.0, 0.0, 560.0), (-545.0, 0.0, 500.0), (-505.0, 104.0, 528.0), (-250.0, 0.0, 800.0), (500.0, 0.0, 600.0), (572.0, 0.0, 530.0), (535.0, 104.0, 566.0))]


def cave(w):
    o = W.unit(np.array([0.42, 0.50, -0.75])); w.part = "hole for the wind"; [w.ring(o * 1000, -o, R, 24, 40, int(R / 9), t) for R, t in ((150, GOLD), (195, RUBY))]; w.part = "streak of wind"
    for i in range(14):
        a = 2 * math.pi * i / 14; e1 = W.unit(np.cross(o, UP)); e2 = np.cross(o, e1); b = o * 960 + (e1 * math.cos(a) + e2 * math.sin(a)) * 90; side = 1 if i % 2 else -1; Q = [b, o * 780 + UP * 230 + X * side * 260 * (0.5 + i / 28), np.array([side * (380 + 22 * i), 560 - 26 * i, 60.0]), np.array([side * (520 + 14 * i), 430 - 34 * i, 420.0])]
        L = [(1 - t) ** 3 * Q[0] + 3 * t * (1 - t) ** 2 * Q[1] + 3 * t * t * (1 - t) * Q[2] + t ** 3 * Q[3] for t in np.linspace(0, 1, 9)]
        if min(np.linalg.norm(p) for p in L) > 540: w.rod(L, 10, 10, 62, W.BLUE, normal=UP)
    w.part = "rock"
    for i, p in enumerate(W.fibonacci(760)):
        if p[1] < -0.42 or p[2] > 0.62 or p @ o > 0.974: continue
        w.plate(p * (1062 + 22 * math.sin(i * 1.3)), W.unit(p + 0.28 * np.array([math.sin(i * 2.1), math.cos(i), math.cos(i * 1.4)])), W.unit(np.cross(p, UP + 0.02 * X)), (84, 30, 90), JADE if math.sin(6 * p[1] + 3 * p[0]) > 0.1 else RUBY if i % 3 else W.BLUE)
    w.part = "floor of the mill"; ground(w, lambda m, q: GOLD if (q + m) % 2 else W.BLUE if m % 2 else JADE)


def build(w):
    stone(w)
    work(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "groove of the millstone", "eye of the millstone", "band of the millstone", "millstone", "stand of the millstone", "fine dark", "chute", "lump of dark", "belt", "loaf that nobody can find", "head of a miller", "hat of a miller", "miller", "leg of a miller", "arm of a miller", "head of a baker", "hat of a baker", "baker", "leg of a baker", "arm of a baker", "sack", "hub", "sail of a windmill", "window of a windmill", "cap of a windmill", "windmill", "hole for the wind", "streak of wind", "rock", "floor of the mill")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windcups", "membrane": "Weathercocks", "cytoplasm": ("Ash", "streams"), "sky": "Askmein"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
