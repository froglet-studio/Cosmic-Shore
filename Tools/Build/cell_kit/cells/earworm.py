"""The inside of somebody's head, on the third day."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "earworm"
SEED = 5765
NAME = "It Has Only Got the One Line"
DESCRIPTION = "The core is the tune. It is not even a tune that you like. It was on in the shop. It has got one line, and it does not go anywhere, and when it gets to the end it goes back and does it again. The worm came in with it on Monday, by the left ear, and it has gone round twice and made itself at home. It means no harm. It really thinks that you are enjoying it. There is a gang in with crowbars. They got one end of it up on Tuesday, and it went quiet, and everybody stood back, and then somebody dropped a spoon in the kitchen and it was exactly the first note. The foreman says that there is only one thing for it, and that is to give it to somebody else. He was quite sharp about it. Then one of the men at the back was seen to be tapping his foot."
ORIGIN = {
    "maker": "the tune",
    "today": "that was on in the shop",
    "needs": "a great round tune with a pair of notes on it, a fat worm with rings on it that goes round and round the core twice with its head up at the front and headphones on, a stave of five lines that loops all the way round the walls with the same few notes on it over and over again, folds on the roof, a gang with crowbars under the tail, a foreman seen from behind with his hands on his ears, a spoon on the floor",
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
    f = W.unit(np.array([f[0], 0, f[2]])); s = np.cross(UP, f); w.part = "leg of a " + name; [w.rod([c + s * 17 * v * k + f * 14 * v * k, c + s * 17 * v * k + UP * 62 * k], 22 * k, 24 * k, 30 * k, t2, normal=f) for v in (-1, 1)]; w.part = name; [w.ring(c + UP * (76 + 24 * m) * k, UP, (34, 37, 36, 28)[m] * k, 22 * k, 18 * k, 9, t) for m in range(4)]; w.part = "head of a " + name; [w.ring(c + UP * (182 + 21 * m) * k, UP, (22, 25)[m] * k, 19 * k, 18 * k, 7, W.BLUE) for m in range(2)]; w.part = "hat of a " + name; [w.ring(c + UP * (224 + 17 * m) * k, UP, (34, 21)[m] * k, 15 * k, (24, 18)[m] * k, 8, hat) for m in range(2 if hat is not None else 0)]
    w.part = "arm of a " + name; [w.rod([c + UP * 146 * k + s * 38 * v * k, c + UP * (146 + arms[i] * 0.5) * k + s * 50 * v * k + f * 24 * k, c + UP * (146 + arms[i]) * k + s * 34 * v * k + f * 62 * k], 17 * k, 17 * k, 28 * k, t, normal=s) for i, v in enumerate((-1, 1))]


def tune(w):
    w.part = "note on the tune"; D = lambda x, y: W.unit(np.array([-x, y, math.sqrt(1 - x * x - y * y)]))
    for x in (-0.30, 0.24): g = D(x, -0.26); [w.ring(g * 530, g, r, 28, 30, max(5, int(r / 4.4)), GOLD) for r in (14, 46)]; w.rod([D(x + 0.12, -0.2 + 0.56 * q) * 530 for q in np.linspace(0, 1, 6)], 28, 26, 50, GOLD, normal=Z)
    w.rod([D(-0.18 + 0.54 * q, 0.40) * 532 for q in np.linspace(0, 1, 6)], 56, 26, 50, GOLD, normal=Z); w.part = "tune"; shell(w, lambda d: RUBY, 27, 480.0, 58)


def path(t): a = 0.62 + 2 * math.pi * 1.86 * t; R = 700 + 24 * math.sin(3 * a); y = -470 + 590 * t + 26 * math.sin(4 * a); return np.array([math.sin(a) * R, y, math.cos(a) * R]), a


def worm(w):
    n = 150
    for i in range(n):
        t = (i + 0.5) / n; c, a = path(t); d = (a + math.pi) % (2 * math.pi) - math.pi; e = W.unit(path(t + 0.002)[0] - path(t - 0.002)[0]); k = min(1, 0.35 + 5 * t); r = 74 * k; w.part = "ring of the worm" if i % 5 == 0 else "worm"; L = 2 * math.pi * 1.86 * 700 / n
        if abs(d) < 0.50 and 0.08 < t < 0.9: continue
        w.ring(c, e, r + (7 if i % 5 == 0 else 0), L - 5, 26, max(8, int(14 * k)), GOLD if i % 5 == 0 else JADE)
    w.part = "neck of the worm"; [w.ring(np.array([455.0 - 22 * m, GROUND + 60 + 50 * m, 610.0 + 9 * m]), W.unit(np.array([-0.30, 1.0, 0.1])), 72 + 2 * m, 44, 26, 15, JADE if m % 3 else GOLD) for m in range(7)]
    w.part = "head of the worm"; g = W.unit(np.array([-0.32, 0.12, 0.94])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); H = np.array([315.0, -190.0, 690.0]); [w.plate(H + W.unit(p) * np.array([92, 92, 84]), W.unit(p), W.unit(np.cross(p, [0.3, 0.2, 1.0])), (38, 24, 38), JADE) for p in W.fibonacci(74)]
    w.part = "eye of the worm"; [w.ring(H + W.unit(g + s * 0.38 * v + u * 0.30) * 106, W.unit(g + s * 0.38 * v + u * 0.30), 17, 15, 17, 8, W.BLUE) for v in (-1, 1)]; [w.plate(H + W.unit(g + s * 0.38 * v + u * 0.30) * 112, W.unit(g + s * 0.38 * v + u * 0.30), u, (13, 15, 15), RUBY) for v in (-1, 1)]; w.part = "smile of the worm"; w.rod([H + W.unit(g + s * x - u * (0.42 - 0.7 * x * x)) * 108 for x in np.linspace(-0.42, 0.42, 8)], 15, 16, 14, RUBY, normal=g)
    w.part = "headphones"; [w.ring(H + s * (112 + 20 * m) * v, s, r, 19, 24, int(r / 3.6), RUBY if m else GOLD) for v in (-1, 1) for m, r in ((0, 40), (1, 30))]; w.rod([H + s * math.cos(b) * 122 + u * math.sin(b) * 126 for b in np.linspace(0.36, math.pi - 0.36, 11)], 26, 18, 30, GOLD, normal=g)


def stave(w):
    n = 84
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n; d = (a + math.pi) % (2 * math.pi) - math.pi
        if abs(d) < 0.62: continue
        o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o)
        for lap, (y0, R) in enumerate(((-120.0, 1035.0), (330.0, 960.0))):
            y1 = y0 + 34 * math.sin(3 * a + lap); L = 2 * math.pi * R / n
            for m in range(5): w.part = "line of the stave"; w.plate(o * R + UP * (y1 + 46 * m), o, s, (15, 16, L - 4), W.BLUE)
            if i % 21 == 0: w.part = "bar line"; w.plate(o * (R - 18) + UP * (y1 + 92), o, UP, (17, 15, 200), RUBY)
            q = i % 21
            if q in (3, 6, 9, 12, 15, 18): h = (1, 1, 2, 3, 2, 0)[q // 3 - 1]; c = o * (R - 24) + UP * (y1 + 46 * h + 23); w.part = "note on the stave"; [w.ring(c, o, r, 17, 21, max(5, int(r / 3.6)), GOLD if lap == 0 else JADE) for r in (11, 32)]; w.part = "stem of a note"; w.plate(c + s * 38 + UP * 68, o, UP, (13, 16, 124), GOLD if lap == 0 else JADE)
    w.part = "fold on the roof"
    for j in range(4):
        for i in range(60):
            a = 2 * math.pi * (i + 0.5) / 60; e = 0.76 + 0.17 * j + 0.055 * math.sin(9 * a + 2.1 * j); o = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)]); g = W.unit(np.cross(UP, o)); L = 2 * math.pi * 1085 * math.cos(e) / 60; w.plate(o * 1085, o, W.unit(g + UP * 0.45 * math.cos(9 * a + 2.1 * j)), (62, 34, max(16, L - 4)), RUBY if j % 2 else W.BLUE)


def gang(w):
    f = W.unit(np.array([0.42, 0, -0.9])); walker(w, np.array([-345.0, GROUND + 16, 725.0]), f, 1.5, W.BLUE, JADE, GOLD, (70, 70), "foreman")
    for i, a in enumerate((0.92, -1.0, -1.6, 1.7, -2.3, 2.4)): o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); c = o * 860 + UP * (GROUND + 60); walker(w, c, -o, 1.05, (RUBY, W.BLUE)[i % 2], GOLD, (GOLD, JADE)[i % 2], (20, 60), "one of the gang"); w.part = "crowbar"; w.rod([c + s * 34 + UP * 190 - o * 10, c + s * 34 + UP * 90 - o * 90, c + s * 34 + UP * 74 - o * 116], 14, 14, 40, W.BLUE, normal=s)
    w.part = "spoon"; c = np.array([10.0, GROUND + 32, 790.0]); [w.plate(c + X * 22 * x + Z * 26 * z, UP, Z, (20, 14, 24), GOLD) for x in (-1, 0, 1) for z in (-1, 0, 1)]; w.rod([c - Z * 40, c - Z * 160], 17, 14, 40, GOLD, normal=UP); w.part = "floor of the head"; ground(w, lambda m, q: W.BLUE if (m + q) % 2 else RUBY if m % 2 else JADE)


def build(w):
    tune(w)
    gang(w)
    worm(w)
    stave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "note on the tune", "tune", "head of a foreman", "hat of a foreman", "foreman", "leg of a foreman", "arm of a foreman", "spoon", "eye of the worm", "smile of the worm", "headphones", "head of the worm", "neck of the worm", "ring of the worm", "worm", "crowbar", "head of a one of the gang", "hat of a one of the gang", "one of the gang", "leg of a one of the gang", "arm of a one of the gang", "note on the stave", "stem of a note", "bar line", "line of the stave", "fold on the roof", "floor of the head")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Nautilus", "membrane": "Score", "cytoplasm": ("Note", "streams"), "sky": "Slowlyatfirst"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Bee", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Cicada", "element": "Space", "count": 4},
]
HIVES = []
