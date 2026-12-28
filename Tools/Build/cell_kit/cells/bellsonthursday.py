"""A cathedral for snails, in the bottom of an old wall."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "bellsonthursday"
SEED = 5626
NAME = "The Bells Will Be Along on Thursday"
DESCRIPTION = "The core is the great round window. They began the place nine hundred years ago, which is a long time even for a snail, and there is not a stair in it anywhere, only the one slope, round and round, from the door to the roof. The wedding started on Monday. The bride has got as far as the third pillar. The groom has not been told to hurry. He is a snail, and he thinks that it is all going by rather quickly. There are fourteen in the choir and they are all still on the way in, and the first hymn has been the first hymn since breakfast. The verger has polished the whole of the floor with himself. A thrush put its head in on Tuesday, and everybody went indoors, and it was very quiet, and then one at a time they came out again, and somebody found the place, and they went on from the word that they had got to."
ORIGIN = {
    "maker": "the bride",
    "today": "who has got as far as the third pillar",
    "needs": "a great round window with twelve petals of coloured glass and the light coming through it, a bride who is a snail with a veil and flowers, a groom in a top hat, fourteen snails in the choir going up a slope that winds round the walls, pillars with curled tops, pointed arches over them, candles, two bells on the way in and a floor with silver trails",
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


def spiral(w, c, n, u, R, t, t2, turns=2.3, thick=18):
    """A snail's shell seen from its side."""
    n = W.unit(n); u = W.unit(np.asarray(u, float) - n * (np.asarray(u, float) @ n)); s = np.cross(u, n); a = 0.0; q = 0
    while a < turns * 2 * math.pi:
        r = R * (1 - a / (turns * 2 * math.pi + 1.6)); wide = R * 0.40 * (1 - 0.72 * a / (turns * 2 * math.pi)); da = 0.34 if a < 9 else 0.55; d = u * math.cos(a) + s * math.sin(a)
        w.plate(c + d * (r - wide * 0.5) + n * 9 * a / 2, n, W.unit(s * math.cos(a) - u * math.sin(a)), (wide * 0.94, thick, max(9, (r - wide * 0.1) * da * 0.95)), t if q % 4 else t2); a += da; q += 1


def snail(w, c, f, k, skin, sh, sh2, name, side=1):
    """A snail that goes along f, c on the ground under the middle of it."""
    f = W.unit(np.array([f[0], 0, f[2]], float)); s = np.cross(UP, f) * side; w.part = name
    for m in range(6): w.plate(c + (f * (62 - 36 * m) + UP * 11) * k, UP, f, ((40, 46, 46, 42, 32, 18)[m] * k, 20 * k, 35 * k), skin)
    for m in range(3): w.ring(c + (f * (76 + 7 * m) + UP * (34 + 23 * m)) * k, W.unit(UP + f * 0.3), (21 - 2 * m) * k, 23 * k, 13, 9, skin)
    h = c + (f * 98 + UP * 100) * k; orb(w, h, 22 * k, 10, skin, 9); w.part = "eye of a snail"
    for e in (-1, 1): p = h + (f * 14 + s * 26 * e + UP * 52) * k; w.rod([h + (s * 10 * e + UP * 16) * k, p], 7 * k, 7, 20 * k, skin, normal=f); w.ring(p + UP * 8 * k, f, 10 * k, 13, 9 * k, 7, W.BLUE if skin != W.BLUE else GOLD)
    w.part = "shell of a snail"
    for e in (-1, 1): spiral(w, c + (UP * 76 - f * 22 + s * 17 * e) * k, s * e, f, 66 * k, sh, sh2, 1.7, 13)


def rose(w):
    w.part = "stone of the window"; Z0 = 512.0
    for R, b, t in ((500, 40, GOLD), (452, 18, RUBY), (150, 24, GOLD)): 
        z = Z0 if R < 300 else 190.0 if R > 480 else 262.0; w.ring(Z * z, Z, R, 40, b, max(12, int(R / 7)), t)
    def on(r, a, l=506.0): d = r / 506.0; return W.unit(np.array([math.sin(a) * math.sin(d), math.cos(a) * math.sin(d), math.cos(d)])) * l
    for q in range(12):
        a = 2 * math.pi * q / 12
        for m in range(9): p, p2 = on(176 + 54 * m, a), on(176 + 54 * m + 50, a); w.plate((p + p2) / 2, W.unit(p + p2), W.unit(p2 - p), (21, 26, 49), GOLD)
        b = a + math.pi / 12; c = on(430, b); n = W.unit(c); w.ring(c, n, 74, 26, 17, 17, GOLD); w.part = "glass of the window"
        for r2, t in ((50, RUBY), (24, JADE)): w.ring(c - n * 8, n, r2, 11, 22, r2 // 4, t if q % 2 else (JADE if t == RUBY else RUBY))
        for m in range(4):
            for e in (-1, 0, 1): 
                if m == 0 and e: continue
                p = on(196 + 46 * m, b + e * 0.145, 498); w.plate(p, W.unit(p), W.unit(on(230 + 46 * m, b) - on(190 + 46 * m, b)), ((52 if m else 62) , 10, 41), (JADE, W.BLUE, RUBY, W.BLUE)[(m + q + e) % 4])
        w.part = "stone of the window"
    w.part = "glass of the window"
    for r2, n2, t in ((112, 18, RUBY), (74, 12, W.BLUE), (36, 7, JADE)): w.ring(Z * 507, Z, r2, 11, 34, n2, t)
    w.part = "back of the window"
    for d in W.fibonacci(760):
        if d[2] < 0.05 and (d[0] * d[0] + d[2] * d[2]) > 0.02: w.plate(d * 488, d, W.unit(np.cross(UP, d)), (60, 13, 62), JADE if d[1] > 0.4 else W.BLUE if d[1] > -0.2 else RUBY)


def wedding(w):
    for x, name, t, a_, b_ in ((350.0, "bride", W.BLUE, RUBY, GOLD), (-350.0, "groom", JADE, GOLD, RUBY)):
        k = 1.3; e0 = 1 if x > 0 else -1; h = np.array([x, -150.0, 650.0]); f = W.unit(np.array([-0.36 * e0, 0.12, 0.93])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of the " + name
        for e in (-1, 1):
            p = h + (s * 34 * e + u * 104 + f * 14) * k; w.ring(p, f, 21 * k, 16, 12 * k, 12, GOLD); w.plate(p + f * 6, f, u, (19 * k, 12, 19 * k), RUBY if t != RUBY else JADE); w.part = name; w.rod([h + (s * 16 * e + u * 34) * k, h + (s * 28 * e + u * 80) * k], 14 * k, 14, 30, t, normal=f); w.part = "eye of the " + name
        w.part = "smile of the " + name
        for q in range(-3, 4): w.plate(h + (f * 47 + s * 10 * q - u * (20 - 1.7 * q * q)) * k, W.unit(f + s * 0.2 * q), W.unit(s + u * 0.25 * q), (11, 10, 13), RUBY)
        w.part = name; orb(w, h, 42 * k, 24, t, 10)
        for m in range(8): w.ring(h - UP * (48 + 34 * m) * k - f * (2 * m * m * 0.5) * k, UP, (38, 42, 48, 56, 66, 78, 90, 100)[m] * k, 32 * k, 17, 14, t)
        w.part = "shell of the " + name; g = W.unit(np.array([f[0], 0, f[2]])); spiral(w, h + s * e0 * 92 - UP * 190 - g * 96, W.unit(g + s * -0.30 * e0), UP, 178, a_, b_, 2.3, 26)
        if x > 0:
            w.part = "veil"
            for m in range(8):
                for q in range(9): b = math.pi * (0.42 + 1.16 * q / 8); d = g * math.cos(b) + s * math.sin(b); w.plate(h + UP * (52 - 36 * m) * 1 + d * (66 + 7 * m), W.unit(d + UP * 0.2), UP, (22, 8, 27), W.BLUE) if (m + q) % 2 else None
            w.part = "flowers of the bride"; o = h - UP * 168 + g * 118
            for q in range(9): b = 2.4 * q; r2 = 17 * math.sqrt(q); c = o + s * r2 * math.cos(b) + UP * r2 * math.sin(b); w.ring(c, g, 15, 14, 12, 7, (RUBY, GOLD, JADE)[q % 3])
        else:
            w.part = "hat of the groom"; w.ring(h + u * 62, u, 62, 11, 26, 16, RUBY); [w.ring(h + u * (84 + 34 * m), u, 40, 32, 14, 13, GOLD if m == 0 else RUBY) for m in range(2)]; w.plate(h + u * 138, u, s, (62, 11, 62), RUBY)


def nave(w):
    w.part = "slope round the walls"; N = 74; T = []
    for q in range(N):
        t = q / (N - 1); a = math.pi * (2.08 - 1.16 * ((t * 2.0) % 1)) if False else math.pi * (0.92 + 1.16 * abs(((t * 3.0) % 2) - 1)); y = -520 + 860 * t; d = np.array([math.cos(a), 0, math.sin(a)]); R = 860 - 0.13 * max(0, y); c = d * R + UP * y; g = np.cross(UP, d) * (-1 if ((t * 3.0) % 2) < 1 else 1); T.append((c, W.unit(g + UP * 0.1), d)); w.plate(c, W.unit(UP - g * 0.13), W.unit(g + UP * 0.13), (108, 17, 104), GOLD); w.plate(c - d * 58 + UP * 32, d, W.unit(g + UP * 0.13), (44, 11, 104), RUBY)
    for q in range(14):
        c, g, d = T[4 + 5 * q]; snail(w, c + UP * 12, g, 0.86, (W.BLUE, JADE, GOLD)[q % 3], (RUBY, GOLD, JADE)[q % 3], (GOLD, RUBY, RUBY)[q % 3], "snail in the choir")
    w.part = "pillar"; Q = [(e, z) for e in (-1, 1) for z in (330.0, 60.0, -230.0, -520.0)]
    for e, z in Q:
        o = np.array([e * 640.0, 0, z])
        for m in range(8): w.ring(o + UP * (-535 + 100 * m), UP, 40 if m else 58, 96, 18, 11, W.BLUE); 
        w.part = "curled top of a pillar"
        for i in (-1, 1): spiral(w, o + UP * 262 + X * 34 * i + Z * 42, Z, X * i, 40, GOLD, RUBY, 1.4, 14)
        w.part = "pillar"
    w.part = "pointed arch"
    for z in (330.0, 60.0, -230.0, -520.0):
        for e in (-1, 1):
            P = [np.array([e * (640 * math.cos(b)), 300 + 480 * math.sin(b) ** 0.9, z]) for b in np.linspace(0.02, math.pi / 2 - 0.03, 13)]; w.rod([p for p in P if np.linalg.norm(p) < 1030], 34, 40, 62, GOLD if z in (330.0, -230.0) else W.BLUE, normal=Z)
    w.part = "bell on the way in"
    for q, (x, z) in enumerate(((-560.0, 520.0), (560.0, 520.0))):
        o = np.array([x, GROUND + 70, z]); [w.ring(o + UP * 24 * m, UP, (74, 64, 56, 48, 34)[m], 23, 14, (15, 14, 12, 11, 9)[m], GOLD) for m in range(5)]; w.ring(o + UP * 128, Z, 17, 13, 9, 9, JADE)
    w.part = "candle"
    for q in range(12):
        a = math.pi * (1.0 + (q + 0.5) / 12); o = np.array([math.cos(a) * 740, GROUND + 8, math.sin(a) * 740]); w.ring(o + UP * 60, UP, 13, 112, 10, 7, W.BLUE); w.plate(o + UP * 136, Z, UP, (15, 13, 32), GOLD); w.ring(o + UP * 6, UP, 30, 12, 16, 10, JADE)
    w.part = "silver trail"
    for q in range(4):
        a = 0.55 + 0.7 * q; P = [np.array([math.cos(a + 0.35 * math.sin(3 * t)) * (150 + 640 * t), GROUND + 9, math.sin(a + 0.35 * math.sin(3 * t)) * (150 + 640 * t)]) for t in np.linspace(0, 1, 20)]; w.rod(P, 30, 7, 40, W.BLUE, normal=UP)
    w.part = "floor of the cathedral"; ground(w, lambda m, q: (RUBY, JADE)[(q + m) % 2])


def build(w):
    rose(w)
    wedding(w)
    nave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "stone of the window", "glass of the window", "back of the window", "eye of the bride", "smile of the bride", "flowers of the bride", "veil", "bride", "shell of the bride", "eye of the groom", "smile of the groom", "hat of the groom", "groom", "shell of the groom", "pillar", "curled top of a pillar", "pointed arch", "eye of a snail", "snail in the choir", "shell of a snail", "slope round the walls", "bell on the way in", "candle", "silver trail", "floor of the cathedral")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Nautilus", "membrane": "Tracery", "cytoplasm": ("Whelk", "streams"), "sky": "Forthebirds"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
