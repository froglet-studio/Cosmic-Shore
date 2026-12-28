"""The works inside a hill, where they make the rain."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "donebyfour"
SEED = 5659
NAME = "It Has Got to Be Up There by Four"
DESCRIPTION = "The core is a drop. It is for Thursday. They blow them at the back and they cut them on the wheel, and they hang them on threads until they are quite dry. Then the old man looks at every one. He has been here since the flood, and that was a big order. He can hear a bad one. There is a bubble in this one, and there is somebody in the bubble, very small, with a fishing rod, who says that he was told it was a lake. So that is a second. They do a nice line in seconds, for puddles. The frog packs. It is forty to a cloud, and straw in between. And at four the whistle goes, and they open the roof, and everybody stops, and has a listen, and somebody up there says, oh, not again."
ORIGIN = {
    "maker": "a drop of rain",
    "today": "which has got somebody in the bubble",
    "needs": "an enormous drop with a long point, bright patches of light and a bubble with a small man fishing in it, an old man with a magnifying glass, an apron and a leather cap, a frog in braces with a basket of drops, curtains of drops on threads, pipes with taps, a cutting wheel on a stand, clouds in crates, a clock that is nearly at four and a wet stone floor",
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


def tear(w, c, k, t, n=10):
    [w.ring(c + UP * y * k, UP, r * k, h * k, max(5, 11 * k), n if r > 9 else 5, t) for y, r, h in ((-17, 13, 15), (0, 19, 17), (18, 14, 17), (36, 8, 17))]


def drop(w):
    w.part = "bubble in the drop"; d = F(0.13, -0.10); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); c = d * 520; [w.ring(c + d * (6 * m), d, 172 - 15 * m, 20, 16, 40 - 3 * m, W.BLUE if m % 2 == 0 else JADE) for m in range(2)]; w.part = "small man with a rod"; o = c - u * 34 - s * 40 + d * 24; [w.ring(o + u * (22 * m), u, (30, 27, 21)[m], 20, 12, 9, (RUBY, GOLD, RUBY)[m]) for m in range(3)]; w.ring(o + u * 78, u, 17, 30, 14, 8, GOLD); w.ring(o + u * 100, u, 31, 9, 18, 10, RUBY); w.ring(o + u * 112, u, 15, 17, 10, 7, RUBY); [w.plate(o + d * 22 + u * 82 + s * 8 * e, d, u, (6, 6, 8), RUBY) for e in (-1, 1)]; w.rod([o + s * 22 + u * 30, o + s * 74 + u * 84, o + s * 128 + u * 96], 8, 8, 34, GOLD, normal=d); w.part = "fishing line"; [w.plate(o + s * 128 + u * (78 - 26 * i), d, u, (4, 5, 23), W.BLUE) for i in range(5)]; w.part = "water in the bubble"; [w.plate(c + s * x + u * (-62 + 6 * math.sin(x * 0.07)) + d * 12, d, s, (13, 14, 29), JADE) for x in range(-120, 121, 32)]
    w.part = "patch of light"; [lay(w, [(-0.60 + 0.05 * math.sin(t * 0.55), 0.42 - 0.125 * t) for t in range(1, 6)], b, W.BLUE, R) for b, R in ((46, 512),)]; disc(w, -0.44, 0.46, ((34, 24, W.BLUE), (13, 20, W.BLUE)), 512); [lay(w, [(0.66 - 0.05 * t * t * 0.5, -0.34 - 0.09 * t) for t in range(4)], 24, W.BLUE, 512)]
    w.part = "point of the drop"
    for m in range(8): r = (404, 330, 256, 190, 134, 88, 50, 20)[m]; y = 330 + 72 * m; n = max(6, int(2 * math.pi * r / 58)); [w.plate(np.array([r * math.cos(a), y, r * math.sin(a)]), W.unit(np.array([math.cos(a), 0.95, math.sin(a)])), W.unit(UP - np.array([math.cos(a), 0, math.sin(a)])), (2 * math.pi * r / n - 4, 17, 98 if m < 5 else 80), W.BLUE if (q + m) % 7 == 0 else JADE) for q, a in enumerate(2 * math.pi * np.arange(n) / n) if math.hypot(r, y) > 498]
    w.part = "drop"; shell(w, lambda d: None if d[1] > 0.62 else W.BLUE if d[1] < -0.62 else JADE, 25, 482.0, 58)


def people(w):
    k = 1.42; h = np.array([-358.0, -190.0, 655.0]); f, s, u = look(w, h, (0.38, 0.20, 0.90), k, GOLD, JADE, "o"); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "beard of the old man"; [w.plate(h + (f * (54 - 3 * abs(i)) + s * 17 * i - u * (46 + 25 * j)) * k, W.unit(f + s * 0.2 * i), u, (25, 15, 33), W.BLUE) for j in range(4) for i in range(-3 + j, 4 - j)]; w.part = "leather cap"; [w.ring(h + u * (44 + 19 * m) * k, u, (58, 54, 36)[m] * k, 26, 18 if m < 2 else 38, (18, 17, 12)[m], RUBY if m else GOLD) for m in range(3)]
    w.part = "apron of the old man"; [[w.plate(h - UP * (190 + 44 * j) + g0 * (112 + 10 * j) + s * 38 * i, g0, UP, (34, 11, 40), GOLD) for i in (-1, 0, 1)] for j in range(4)]; w.part = "old man"; coat(w, h, k, 6, W.BLUE, (44, 64, 72, 76, 80, 84), RUBY); arm(w, h, s, 1, f, k, (112, -126, 22), (70, -170, 100), W.BLUE); g = arm(w, h, s, -1, f, k, (112, -96, 30), (74, -34, 108), W.BLUE); w.part = "magnifying glass"; w.rod([g - UP * 14, g + UP * 40], 15, 15, 44, RUBY, normal=f); w.ring(g + UP * 96, W.unit(f + UP * 0.1), 48, 17, 15, 18, GOLD); w.ring(g + UP * 96, W.unit(f + UP * 0.1), 22, 8, 26, 10, W.BLUE)
    h = np.array([356.0, -240.0, 655.0]); f = W.unit(np.array([-0.36, 0.30, 0.89])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the packer"; [(w.ring(h + s * 58 * e + u * 62 + f * 34, f, 25, 19, 18, 12, W.BLUE), w.plate(h + s * 57 * e + u * 62 + f * 45, f, s, (15, 13, 25), RUBY)) for e in (-1, 1)]; w.part = "lid of the packer"; [w.ring(h + s * 58 * e + u * 62 + f * 8, f, 36, 24, 16, 13, JADE) for e in (-1, 1)]; w.part = "mouth of the packer"; [w.plate(h + (f * math.cos(0.16 * q) + s * math.sin(0.16 * q)) * 92 - u * (14 - 0.7 * q * q), W.unit(f + s * 0.16 * q), W.unit(s - f * 0.16 * q), (11, 14, 14), RUBY) for q in range(-6, 7)]
    w.part = "packer"; [w.plate(h + d * np.array([96.0, 72.0, 86.0]), d, W.unit(np.cross(d, UP + X * 0.01)), (32, 15, 32), JADE if d[1] > -0.25 else GOLD) for d in W.fibonacci(82)]; coat(w, h - UP * 4, 1.3, 6, GOLD, (56, 74, 80, 84, 82, 76), GOLD); w.part = "braces of the packer"; [w.plate(h - UP * (112 + 38 * m) + g0 * (104 + 7 * min(m, 4)) + s * 42 * e, g0, UP, (19, 10, 35), RUBY) for e in (-1, 1) for m in range(5)]; w.part = "packer"; arm(w, h, s, 1, f, 1.3, (108, -150, 20), (72, -208, 104), JADE); arm(w, h, s, -1, f, 1.3, (108, -150, 20), (72, -208, 104), JADE); w.part = "drop in the basket"; c = h - UP * 262 + g0 * 176; [tear(w, c + np.array([52 * math.cos(a), 34.0, 40 * math.sin(a)]), 0.9, W.BLUE if q % 2 else JADE, 8) for q, a in enumerate(2 * math.pi * np.arange(5) / 5)]; w.part = "basket"; [w.ring(c + UP * (-30 + 22 * m), UP, 82 + 5 * m, 19, 14, 21, GOLD if m % 2 else RUBY) for m in range(3)]


def works(w):
    for q, p, n in back(820.0, 30, 0.90, 2.10):
        L = 3 + (q * 5) % 4; top = 560 - 30 * (q % 3); w.part = "thread"; w.rod([p + UP * top, p + UP * (top - 150 * L)], 5, 5, 58, W.BLUE, normal=n); w.part = "drop on a thread"; [tear(w, p + UP * (top - 66 - 150 * m), 1.32, (JADE, W.BLUE, RUBY)[(q + m) % 3] if (q * m) % 11 else GOLD) for m in range(L)]
    w.part = "pipe"
    for e in (-1, 1):
        y = 590.0; P = [np.array([e * 560.0, y, 420.0]), np.array([e * 680.0, y, 210.0]), np.array([e * 760.0, y, -20.0]), np.array([e * 740.0, y, -240.0])]; [[w.ring(a + (b - a) * (m + 0.5) / 5, W.unit(b - a), 31, np.linalg.norm(b - a) / 5 - 4, 15, 9, RUBY if m else GOLD) for m in range(5)] for a, b in zip(P, P[1:])]; w.part = "tap"; [(w.rod([p - UP * 38, p - UP * 100], 19, 19, 30, GOLD, normal=Z), w.plate(p - UP * 62 + Z * 22, Z, X, (13, 11, 56), W.BLUE)) for p in P[:3]]; w.part = "pipe"
    c = np.array([-730.0, -330.0, 260.0]); n = W.unit(np.array([0.5, 0.1, 0.85])); s = W.unit(np.cross(UP, n)); u = np.cross(n, s); w.part = "cutting wheel"; [w.ring(c, n, r, 32, b, k_, t) for r, b, k_, t in ((112, 26, 30, W.BLUE), (28, 24, 9, GOLD))]; [w.plate(c + (s * math.cos(a) + u * math.sin(a)) * 69, n, s * math.cos(a) + u * math.sin(a), (13, 18, 54), GOLD) for a in 2 * math.pi * np.arange(8) / 8]; w.part = "spark"; [w.plate(c + s * (100 + 24 * i) * 0.8 + u * (112 + 17 * i) + n * 10 * (i % 3), n, W.unit(s + u * (0.3 + 0.2 * (i % 3))), (6, 6, 19), GOLD) for i in range(7)]; w.part = "stand of the wheel"; [w.rod([c - u * 20 + s * 24 * e, c - UP * 240 + s * 104 * e], 23, 23, 52, RUBY, normal=n) for e in (-1, 1)]
    for q, (x, y, z) in enumerate(((735, -500, 260), (745, -350, 210), (660, -505, -340), (-660, -505, -340), (0, -545, 780))):
        c = np.array([float(x), float(y), float(z)]); w.part = "cloud in a crate"; [w.ring(c + np.array([a, 52 + 10 * math.cos(a * 0.05), b]), UP, 24, 28, 24, 8, W.BLUE) for a in (-46, 0, 46) for b in (-24, 24)]; w.part = "crate"; [w.plate(c + np.array([68.0 * v if ax == 0 else 0, -28.0 + 34 * j, 0 if ax == 0 else 54.0 * v]), X if ax == 0 else Z, Z if ax == 0 else X, (28, 12, 104 if ax == 0 else 146), GOLD if j % 2 else RUBY) for ax in (0, 1) for v in (-1, 1) for j in range(3)]
    c = np.array([770.0, 300.0, 210.0]); n = W.unit(np.array([-0.5, -0.05, 0.86])); s = np.cross(n, UP); s = W.unit(s); w.part = "clock at four"; [w.ring(c, n, r, 22, b, k_, t) for r, b, k_, t in ((92, 20, 26, GOLD),)]; [w.plate(c + (UP * math.cos(a) + s * math.sin(a)) * 68, n, UP * math.cos(a) + s * math.sin(a), (8, 10, 17), W.BLUE) for a in 2 * math.pi * np.arange(12) / 12]; [w.plate(c + n * 9 + (UP * math.cos(a) + s * math.sin(a)) * L * 0.55, n, UP * math.cos(a) + s * math.sin(a), (10, 9, L), RUBY) for a, L in ((math.radians(118), 34), (math.radians(-18), 50))]
    w.part = "wet floor"; ground(w, lambda m, q: W.BLUE if (q * 3 + m) % 4 == 0 else JADE if (q + 2 * m) % 5 == 0 else RUBY)


def build(w):
    drop(w)
    people(w)
    works(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "small man with a rod", "fishing line", "water in the bubble", "bubble in the drop", "patch of light", "point of the drop", "drop", "beard of the old man", "leather cap", "magnifying glass", "apron of the old man", "old man", "eye of the packer", "lid of the packer", "mouth of the packer", "braces of the packer", "packer", "drop in the basket", "basket", "drop on a thread", "thread", "tap", "pipe", "cutting wheel", "spark", "stand of the wheel", "cloud in a crate", "crate", "clock at four", "wet floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Splash", "membrane": "Crewoftwelve", "cytoplasm": ("Drop", "streams"), "sky": "Drifters"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Otter", "element": "Mass", "count": 3},
    {"species": "Dragonfly", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Egret", "element": "Space", "count": 4},
]
HIVES = []
