"""The hail works, in the thick part of the cloud."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "hailworks"
SEED = 5713
NAME = "That One Would Go Through a Greenhouse"
DESCRIPTION = "The core is the big one, still on its string. A hailstone starts off as nothing much. It goes up the pipe, and gets a coat, and falls down the pipe, and goes up again for another coat, and you are supposed to take it off when it is about like a pea. Somebody went to the dentist, and nobody took over, and this one has been round four hundred times. They all came and looked at it. It is lovely, really. There is a rule about how big, and there is a brass ring to put them through, and it is a very long way from going through the ring. They have looked underneath to see what is there, and it is a man who has just finished a greenhouse. It took him three years, and he is standing back to look at it. So it is staying on the string, for now, and nobody is to touch the string."
ORIGIN = {
    "maker": "the big one",
    "today": "that is still on its string",
    "needs": "a great round hailstone with its coats showing where a slice is out of it, a string going up to a hook, a pipe going round and round the room with small hailstones riding in it and getting bigger, a brass ring for measuring, a tin tray with hail on it, crates of hail in rows of sizes, workers in hats, one with a hand up, puffs of cloud for walls, a hatch in the floor with a glass house far down, and a man beside it",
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
    d0 = W.unit(np.array([0.30, 0.16, 0.94])); w.part = "coat of the hailstone"; [w.ring(d0 * 508 * math.cos(q), d0, 508 * math.sin(q), 40, 26, max(7, int(508 * math.sin(q) * 6.28 / 40)), t) for q, t in ((0.065, GOLD), (0.155, W.BLUE), (0.245, RUBY), (0.335, W.BLUE), (0.425, RUBY), (0.515, GOLD))]
    w.part = "bump of the hailstone"
    for p in W.fibonacci(46):
        if p @ d0 > 0.74 or p[1] > 0.93: continue
        [w.ring(p * (504 + 17 * m), p, 40 - 15 * m, 25, 18, 9 - 2 * m, JADE) for m in range(2)]
    w.part = "hailstone"; shell(w, lambda d: JADE, 27, 480.0, 58); w.part = "string"; w.rod([UP * 520, UP * 1010], 15, 15, 52, GOLD, normal=X); w.part = "hook"; w.ring(UP * 1030, Z, 38, 24, 22, 12, RUBY); w.part = "knot"; [w.ring(UP * (524 + 22 * m), UP, 34 - 8 * m, 20, 16, 9, GOLD) for m in range(3)]


def bead(w, c, R, t): n = max(2, int(R / 9)); [w.ring(c + UP * R * math.sin(l), UP, max(5, R * math.cos(l)), 2.4 * R / n + 4, 11, max(5, int(R * math.cos(l) * 6.28 / 21)), t) for l in (np.linspace(-1.1, 1.1, n) if n > 2 else (-0.5, 0.5))]


def pipe(w):
    N = 250; P = []
    for i in range(N): t = i / (N - 1); a = 0.72 + 2 * math.pi * 3.15 * t; y = -470 + 1080 * t; R = min(800.0, math.sqrt(1015 ** 2 - y * y)); P.append(np.array([math.sin(a) * R, y, math.cos(a) * R]))
    for i in range(1, N - 1):
        p = P[i]; a = math.atan2(p[0], p[2]); d = W.unit(P[i + 1] - P[i - 1]); o = W.unit(p * np.array([1, 0, 1])); u = W.unit(np.cross(d, o)); u = u * np.sign(u[1])
        if abs(a) < 0.47: continue
        w.part = "pipe"; [w.plate(p + o * 62 * math.sin(b) - u * 62 * math.cos(b), o * math.sin(b) - u * math.cos(b), d, (46, 13, 56), t) for b, t in ((-0.85, RUBY), (0.0, W.BLUE), (0.85, RUBY))]
        if i % 6 == 0: w.part = "hailstone in the pipe"; bead(w, p + u * 6, 15 + 27 * i / N, JADE if i % 12 else W.BLUE)


def works(w):
    w.part = "brass ring"; c = np.array([330.0, -300.0, 720.0]); g = W.unit(np.array([-0.35, 0.05, 0.94])); w.ring(c, g, 82, 36, 34, 22, GOLD); w.rod([c - UP * 104, c * np.array([1, 0, 1]) + UP * (GROUND + 24)], 34, 34, 44, GOLD, normal=g); w.ring(c * np.array([1, 0, 1]) + UP * (GROUND + 20), UP, 74, 34, 22, 14, GOLD)
    walker(w, np.array([-350.0, GROUND + 16, 720.0]), np.array([0.42, 0, -0.9]), 1.5, RUBY, W.BLUE, GOLD, (-10, 140), "worker"); w.part = "tin tray"; c = np.array([10.0, GROUND + 60, 800.0]); [w.plate(c + X * x + Z * z, UP, X, (44, 12, 54), W.BLUE) for x in (-86, -28, 28, 86) for z in (-48, 0, 48)]; [w.rod([c + X * x + UP * 14 - Z * 78, c + X * x + UP * 14 + Z * 78], 14, 26, 38, GOLD, normal=X) for x in (-122, 122)]; w.part = "hail on the tray"; [bead(w, c + np.array([x, 30.0, z]), 19, JADE) for x, z in ((-62, 20), (-6, -30), (44, 26), (84, -22))]
    for k, a in enumerate((1.05, 1.5, 1.95, 2.4, -1.05, -1.5, -1.95, -2.4)):
        b = np.array([math.sin(a) * 640, GROUND + 14, math.cos(a) * 640]); g = -W.unit(b * np.array([1, 0, 1])); s = np.cross(UP, g); R = 12 + 4 * (k % 4); w.part = "crate"; [w.plate(b + g * 62 * e + UP * y, g, s, (27, 13, 140), GOLD) for e in (-1, 1) for y in (20, 54)]; [w.plate(b + s * 74 * e + UP * y, s, g, (27, 13, 108), GOLD) for e in (-1, 1) for y in (20, 54)]; w.part = "hail in a crate"; [bead(w, b + s * x + g * z + UP * (62 + R * 0.4), R, JADE) for x in (-42, 0, 42) for z in (-24, 24)]
        if k % 2 == 0: walker(w, np.array([math.sin(a + 0.24) * 730, GROUND + 14, math.cos(a + 0.24) * 730]), -b, 0.85, (GOLD, W.BLUE)[(k // 2) % 2], RUBY, W.BLUE, (50, 80), "helper")


def cloud(w):
    w.part = "puff of cloud"
    for i, p in enumerate(W.fibonacci(150)):
        if p[2] > 0.64 or p[1] < -0.5 or p[1] > 0.95: continue
        c = p * 1052; n = W.unit(p); R = 74 + 26 * math.sin(i * 2.3); [w.ring(c - n * (R * 0.5 * math.cos(q) - 20), n, R * math.sin(q), 34, 24, max(6, int(R * math.sin(q) * 6.28 / 38)), W.BLUE if (i % 5) else RUBY) for q in (0.35, 0.85, 1.35)]
    w.part = "greenhouse far down"; [w.rod([np.array([x, -960.0, z]), np.array([x, -880.0, z])], 13, 13, 44, GOLD, normal=X) for x in (-110.0, 110.0) for z in np.linspace(-200, 200, 6)]; [w.rod([np.array([x, y, -200.0]), np.array([x, y, 200.0])], 13, 13, 58, GOLD, normal=X) for x in (-110.0, 110.0) for y in (-960.0, -872.0)]; w.part = "roof far down"; [w.rod([np.array([-110.0, -858.0, z]), np.array([0.0, -790.0, z]), np.array([110.0, -858.0, z])], 15, 13, 50, GOLD, normal=Z) for z in np.linspace(-200, 200, 9)]; w.rod([np.array([0.0, -774.0, -205.0]), np.array([0.0, -774.0, 205.0])], 17, 15, 58, GOLD, normal=UP)
    w.part = "tomato far down"; [w.ring(np.array([x, -930.0, z]), UP, 13, 30, 15, 7, RUBY if (i + j) % 2 else JADE) for i, x in enumerate((-60.0, 0.0, 60.0)) for j, z in enumerate(np.linspace(-160, 160, 8))]; w.part = "man far down"; m = np.array([205.0, -950.0, 60.0]); [w.ring(m + UP * 26 * q, UP, (22, 24, 18, 14)[q], 25, 17, 8, (W.BLUE, JADE, JADE, RUBY)[q]) for q in range(4)]
    w.part = "edge of the hatch"; w.ring(UP * (GROUND + 12), UP, 336, 34, 36, 46, GOLD); w.part = "floor of the works"; [w.plate(np.array([math.sin(a) * R, GROUND, math.cos(a) * R]), UP, np.array([math.cos(a), 0, -math.sin(a)]), (72, 16, 2 * math.pi * R / n - 6), W.BLUE if (i + j) % 2 else RUBY) for j, R in enumerate(np.arange(410, 900, 80)) for n in (int(2 * math.pi * R / 84),) for i in range(n) for a in (2 * math.pi * i / n,)]


def build(w):
    stone(w)
    works(w)
    pipe(w)
    cloud(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "coat of the hailstone", "bump of the hailstone", "string", "hook", "knot", "hailstone", "brass ring", "head of a worker", "hat of a worker", "worker", "leg of a worker", "arm of a worker", "hail on the tray", "tin tray", "hail in a crate", "crate", "head of a helper", "hat of a helper", "helper", "leg of a helper", "arm of a helper", "hailstone in the pipe", "pipe", "roof far down", "greenhouse far down", "tomato far down", "man far down", "edge of the hatch", "puff of cloud", "floor of the works")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gears", "membrane": "Crewoftwelve", "cytoplasm": ("Rain", "whorl"), "sky": "Stormfront"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Penguin", "element": "Time", "count": 3},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Goose", "element": "Space", "count": 4},
]
HIVES = []
