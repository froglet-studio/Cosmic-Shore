"""A mine, where the seam is looking glass."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "shakenhands"
SEED = 5704
NAME = "The One in the Wall Got There First"
DESCRIPTION = "The core is the biggest piece that anybody has ever found, and you can see everybody in it. It runs through the rock in sheets, and they follow it. The only trouble is that somebody is always coming the other way. You swing, and he swings. He is left handed. They say good morning to him, because he says it to them. You get used to it. But on Friday the old foreman put his pick through the last inch, and the glass was not there any more, and a hand came out. So he shook it. It was very cold and quite polite. They have been thinking about it since. The other lot have got the same lamps and the same sandwiches, and they have dug from the other side just as far. Nobody is sure now which of them has been going home for his tea."
ORIGIN = {
    "maker": "a lump of looking glass",
    "today": "with everybody in it",
    "needs": "a great round lump of mirror cut in flat faces with small upside down lamps in it, bright sheets of glass running through dark rock on every side at a slant, a miner on the left with a pick and the same miner on the right the other way round, two hands that shake through a hole, timber props, a cart full of pieces, lamps, splinters hanging in the air and rails",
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


def glass(w):
    w.part = "lamp in the glass"; [(w.ring(F(x, y) * 512, F(x, y), 20, 16, 24, 9, GOLD), w.plate(F(x, y - 0.08) * 512, F(x, y - 0.08), UP, (14, 13, 34), GOLD)) for x, y in ((-0.42, 0.22), (0.42, 0.22), (-0.20, 0.50), (0.20, 0.50), (-0.60, -0.10), (0.60, -0.10))]; w.part = "miner in the glass"
    for e in (-1, 1): x = 0.27 * e; [w.plate(F(x, y) * 512, F(x, y), X, (h, 14, wd), t) for y, h, wd, t in ((-0.02, 34, 46, W.BLUE), (0.06, 26, 66, RUBY), (-0.14, 58, 78, RUBY), (-0.28, 58, 70, RUBY), (-0.42, 58, 30, W.BLUE))]; lay(w, [(x + 0.08 * e, -0.10), (x + 0.24 * e, 0.10)], 17, RUBY, 514); lay(w, [(x + 0.15 * e, 0.20), (x + 0.26 * e, 0.14), (x + 0.32 * e, 0.02)], 18, GOLD, 514)
    w.part = "edge of a face"; G = [W.unit(p) for p in W.fibonacci(16)]
    for i in range(16):
        for j in range(i):
            if np.linalg.norm(G[i] - G[j]) > 1.05: continue
            m = W.unit(G[i] + G[j]); t = W.unit(np.cross(G[i] - G[j], m))
            for k in range(-4, 5):
                p = W.unit(m + t * 0.075 * k)
                if sorted((-p @ g for g in G))[0] > -(p @ G[i]) - 1e-6 and not (p[2] > 0.72 and abs(p[0]) < 0.62 and -0.5 < p[1] < 0.6): w.plate(p * 508, p, t, (13, 15, 36), RUBY)
    w.part = "looking glass"; shell(w, lambda d: (JADE, W.BLUE)[int(np.argmax([d @ g for g in G])) % 2], 27, 482.0, 60)


def miners(w):
    for e in (-1, 1):
        c = np.array([e * 372.0, GROUND + 18, 680.0]); f = np.array([-e * 0.85, 0, -0.5]); walker(w, c, f, 1.75, RUBY, W.BLUE, GOLD, (90, 90), "miner"); g = W.unit(f); s = np.cross(UP, g); o = c + UP * 420 + g * 90; w.part = "pick"; w.rod([c + UP * 300 + g * 104, o + g * 34 + UP * 34], 20, 20, 40, GOLD, normal=s); q = o + g * 36 + UP * 40; w.rod([q - g * 96 - UP * 34, q - g * 50, q + g * 50 + UP * 4, q + g * 98 - UP * 38], 24, 22, 38, JADE, normal=s); w.part = "lamp on the hat"; w.ring(c + UP * 372 + g * 74, g, 17, 20, 18, 8, W.BLUE)
    c = np.array([0.0, -330.0, 740.0]); w.part = "hand through the hole"
    for e, t in ((1, GOLD), (-1, JADE)): w.rod([c + X * e * 200 - UP * 30, c + X * e * 110 - UP * 6, c + X * e * 34], 52, 44, 46, t, normal=Z); [w.plate(c + UP * (30 - 20 * k) - X * e * (10) + Z * (32 if e > 0 else -20), Z, X, (18, 18, 66), t) for k in range(4)]; w.part = "cuff"; w.ring(c + X * e * 222 - UP * 36, X * e, 40, 34, 18, 10, RUBY); w.part = "hand through the hole"
    w.part = "ragged edge"; [w.plate(c + np.array([math.cos(a) * 150, math.sin(a) * 104, 0]), W.unit(Z + 0.5 * np.array([math.cos(a), math.sin(a), 0])), np.array([math.cos(a), math.sin(a), 0]), (36, 14, 56 + 22 * (i % 3)), W.BLUE if i % 2 else JADE) for i, a in enumerate(2 * math.pi * np.arange(16) / 16)]


def mine(w):
    r = np.random.default_rng(8); N = W.unit(np.array([0.30, 0.86, 0.22]))
    for i, p in enumerate(W.fibonacci(900)):
        if p[2] > 0.60 or p[1] < -0.50: continue
        q = p * 1045; h = q @ N + 60 * math.sin(q[0] / 210) ; seam = (h % 330) < 92; e = 1 if q[0] > 0 else -1; t = W.unit(np.cross(p, N))
        if seam: w.part = "sheet of glass"; w.plate(p * 985, W.unit(p + 0.18 * np.array([math.sin(i), math.cos(i * 1.3), 0])), t, (74, 16, 84), JADE if i % 3 else W.BLUE); (w.plate(p * 940 + t * 8, W.unit(np.cross(p, t) + 0.3 * p), p, (30, 10, 74), W.BLUE) if i % 5 == 0 else None)
        else: w.part = "dark rock"; w.plate(p * 1048, W.unit(p + 0.3 * np.array([math.sin(i * 1.9), math.cos(i * 0.7), math.sin(i)])), t, (72, 32, 82), RUBY if i % 4 else GOLD)
    w.part = "prop"
    for z in (300.0, 40.0, -240.0, -520.0): k = math.sqrt(960 ** 2 - z * z) / 960; [w.rod([np.array([e * 700.0 * k, GROUND + 14, z]), np.array([e * 640.0 * k, 560.0 * k, z])], 46, 46, 86, GOLD, normal=Z) for e in (-1, 1)]; w.rod([np.array([-690.0 * k, 590.0 * k + 20, z]), np.array([690.0 * k, 590.0 * k + 20, z])], 48, 50, 88, GOLD, normal=Z); w.part = "lamp on a prop"; [w.ring(np.array([e * 620.0 * k, 430.0 * k, z + 40]), UP, 18, 40, 18, 8, W.BLUE) for e in (-1, 1)]; w.part = "prop"
    w.part = "splinter in the air"
    for i in range(80):
        p = W.unit(r.normal(size=3)) * r.uniform(570, 860)
        if p[2] > 350 and abs(p[0]) < 420 or p[1] < -430: continue
        w.plate(p, W.unit(r.normal(size=3)), W.unit(r.normal(size=3) + 0.01), (20, 8, 58), W.BLUE if i % 2 else JADE)
    for e in (-1, 1):
        w.part = "cart of pieces"; c = np.array([e * 560.0, GROUND + 74, 400.0]); [w.plate(c + UP * 30 * j + v * 56, W.unit(v), np.cross(UP, W.unit(v)), (28, 14, 104 + 6 * j), RUBY if j % 2 else GOLD) for j in range(3) for v in (X, -X, Z, -Z)]; [w.ring(c + np.array([48.0 * a, -40, 50.0 * b]), X, 20, 14, 18, 10, RUBY) for a in (-1, 1) for b in (-1, 1)]; [w.plate(c + np.array([r.uniform(-30, 30), 90 + 14 * k, r.uniform(-30, 30)]), W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (30, 10, 62), JADE if k % 2 else W.BLUE) for k in range(4)]
    w.part = "rail"; [w.rod([np.array([v * 40 + e * 560.0, GROUND + 22, 560.0]), np.array([v * 40 + e * 560.0, GROUND + 22, -400.0])], 14, 16, 72, W.BLUE, normal=UP) for e in (-1, 1) for v in (-1, 1)]; w.part = "floor of the mine"; ground(w, lambda m, q: RUBY if (q + m) % 2 else JADE if (q + m) % 4 == 0 else GOLD)


def build(w):
    glass(w)
    miners(w)
    mine(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "lamp in the glass", "miner in the glass", "edge of a face", "looking glass", "hand through the hole", "cuff", "ragged edge", "pick", "lamp on the hat", "head of a miner", "hat of a miner", "miner", "leg of a miner", "arm of a miner", "lamp on a prop", "prop", "cart of pieces", "rail", "splinter in the air", "sheet of glass", "dark rock", "floor of the mine")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bismuth", "membrane": "Crazing", "cytoplasm": ("Roadworks", "clumps"), "sky": "Upforamoment"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Silverfish", "element": "Time", "count": 4},
    {"species": "Dragonfly", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
