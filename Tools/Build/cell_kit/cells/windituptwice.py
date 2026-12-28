"""A barn on the top of a hill, at twenty to six in the morning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "windituptwice"
SEED = 5685
NAME = "It Takes Nine Hens"
DESCRIPTION = "The core is the sun, and he does not like mornings either. He is kept in the barn overnight, on a sledge. It takes nine hens to get him up. They have a winch and a good rope, and they do it by the clock, a tooth at a time, and they are out of breath by breakfast. The cockerel stands on the roof and shouts. All of the paintings are of the cockerel. Today he has got a cold, and he has lost his voice, and there is a flannel round his neck. He has been told to sit on the bucket and not to talk. The oldest hen has said that she will do the shouting, if it is only shouting. She has not got any notes. She has cleared her throat and she has said, well, come on, then, and he has opened one eye."
ORIGIN = {
    "maker": "the sun",
    "today": "who has asked for five more minutes",
    "needs": "a sun with one eye open and a frown, short rays all round, a harness of rope, a sledge on rails, two great toothed wheels with hens on the handles, a cockerel with a flannel round his neck and his feet in a bucket, an old hen with spectacles and a shawl, a clock, barn doors standing open, rafters, sheaves of corn, eggs in a basket and the straw",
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


def sun(w):
    w.part = "eye that is open"; disc(w, 0.29, 0.10, ((84, 28, W.BLUE), (56, 26, W.BLUE), (28, 26, RUBY)), 516); w.part = "eye that is shut"; [w.plate(F(-0.29 + 0.17 * v, 0.06 + 0.05 * v * v) * 516, F(-0.29, 0.06), W.unit(X + UP * 0.6 * v), (24, 22, 28), RUBY) for v in np.linspace(-1, 1, 7)]; w.part = "frown of the sun"; lay(w, [(0.10, 0.32), (0.28, 0.44), (0.46, 0.42)], 30, RUBY, 518); lay(w, [(-0.08, 0.28), (-0.26, 0.24), (-0.46, 0.20)], 30, RUBY, 518)
    w.part = "mouth of the sun"; lay(w, [(-0.30, -0.42), (-0.16, -0.33), (0.0, -0.31), (0.16, -0.34), (0.26, -0.40)], 26, RUBY, 514); w.part = "nose of the sun"; d = F(0, -0.06); [w.ring(d * (516 + 24 * m), d, 48 - 11 * m, 25, 22, 15 - 3 * m, RUBY if m == 0 else GOLD) for m in range(3)]; w.part = "cheek of the sun"; [disc(w, 0.58 * e, -0.16, ((56, 15, RUBY), (38, 15, RUBY)), 512) for e in (-1, 1)]
    w.part = "ray of the sun"
    for q in range(26):
        a = 2 * math.pi * (q + 0.5) / 26; g = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-math.sin(a), math.cos(a), 0]); L = 190 if q % 2 else 120
        if g[1] < -0.72: continue
        [w.plate(g * (520 + L * (i + 0.5) / 3) + Z * 60, Z, g, (74 - 24 * i, 26 - 5 * i, L / 3 - 3), (GOLD, RUBY if q % 2 else GOLD, W.BLUE)[i]) for i in range(3)]
    w.part = "harness"; [w.plate(np.array([math.sin(a) * 512, -300.0 + 26 * v, math.cos(a) * 424]), np.array([math.sin(a), -0.6, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)]), (16, 22, 58), W.BLUE if (q + v) % 2 else JADE) for q, a in enumerate(2 * math.pi * np.arange(44) / 44) for v in (0, 1)]; w.part = "sun"; shell(w, lambda d: GOLD, 25, 482.0, 60)
    w.part = "sledge"; [(w.rod([np.array([e * 250.0, -548.0, -330.0]), np.array([e * 250.0, -548.0, 430.0]), np.array([e * 250.0, -505.0, 530.0]), np.array([e * 250.0, -440.0, 560.0])], 34, 34, 66, RUBY, normal=UP)) for e in (-1, 1)]; [w.plate(np.array([84.0 * i, -526.0 + 0, z]), UP, X, (44, 20, 80), GOLD) for i in range(-3, 4) for z in (-120.0, 120.0, 360.0) if abs(i) < 3]


def hen(w, c, g, k, t=W.BLUE):
    q = np.cross(UP, g); [w.ring(c + UP * y * k + g * z * k, UP, R * k, 24 * k, 13, max(7, int(R * k / 4)), t) for y, z, R in ((14, -8, 30), (38, -8, 40), (62, -2, 34), (86, 10, 21))]; w.ring(c + UP * 110 * k + g * 14 * k, UP, 18 * k, 24 * k, 12, 8, t); w.plate(c + UP * 108 * k + g * 40 * k, UP, g, (12 * k, 10, 20 * k), GOLD); [w.plate(c + UP * (128 + 5 * (v == 0)) * k + g * (14 + 13 * v) * k, q, UP, (12 * k, 9, 20 * k), RUBY) for v in (-1, 0, 1)]; [w.plate(c + UP * (60 + 15 * v) * k - g * (52 + 6 * v) * k, q, W.unit(UP - g * 0.6), (18 * k, 10, 40 * k), t) for v in (0, 1)]; [w.plate(c + UP * 44 * k + q * e * 42 * k, q * e, g, (30 * k, 10, 48 * k), JADE if t == W.BLUE else GOLD) for e in (-1, 1)]


def team(w):
    for e in (-1, 1):
        c = np.array([e * 715.0, 60.0, 235.0]); n = W.unit(np.array([-e * 0.42, 0, 0.91])); s = W.unit(np.cross(UP, n)); w.part = "great toothed wheel"; w.ring(c, n, 176, 36, 40, 26, GOLD); [w.plate(c + (s * math.cos(a) + UP * math.sin(a)) * 214, n, s * math.cos(a) + UP * math.sin(a), (28, 34, 36), RUBY) for a in 2 * math.pi * np.arange(22) / 22]; w.ring(c, n, 34, 44, 26, 12, JADE); [w.plate(c + (s * math.cos(a) + UP * math.sin(a)) * 102, n, s * math.cos(a) + UP * math.sin(a), (24, 22, 100), JADE) for a in 2 * math.pi * np.arange(8) / 8]
        w.part = "rope of the winch"; w.rod([c + n * 40 - UP * 24, np.array([e * 600.0, -300.0, 420.0]), np.array([e * 480.0, -400.0, 430.0])], 18, 18, 46, W.BLUE, normal=n)
        for i, (a, r_) in enumerate(((0.9, 250), (2.2, 250), (-1.0, 236), (3.7, 240))): o = c + (s * math.cos(a) + UP * math.sin(a)) * r_ + n * 20; w.part = "hen on the winch"; (hen(w, o - UP * (20 if math.sin(a) > 0 else 110), W.unit(-s * math.cos(a) + n * 0.6), 1.05, W.BLUE if i % 2 else RUBY) if np.linalg.norm(o) < 930 else None)
    h = np.array([-356.0, -190.0, 655.0]); f = W.unit(np.array([0.36, 0.16, 0.92])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "sad eye of the cockerel"; [(w.ring(h + f * 58 + s * 34 * e + u * 18, W.unit(f + s * e * 0.2), 25, 16, 17, 12, W.BLUE), w.plate(h + f * 68 + s * 33 * e + u * 12, f, u, (13, 13, 14), JADE), w.plate(h + f * 68 + s * 36 * e + u * 40, f, W.unit(s - u * 0.4 * e), (16, 14, 50), JADE)) for e in (-1, 1)]; w.part = "beak of the cockerel"; [w.ring(h + f * (68 + 22 * m) - u * (8 + 4 * m), f, 26 - 6 * m, 22, 14, 9 - m, GOLD) for m in range(3)]; [w.plate(h + f * 62 - u * 46 + s * 13 * e, f, u, (22, 16, 44), RUBY) for e in (-1, 1)]
    w.part = "comb of the cockerel"; [w.plate(h + u * (70 + 14 * math.cos((v) * 0.9)) + f * (26 - 27 * (v + 1.5)) + 0 * s, s, W.unit(u + f * -0.18 * v), (26, 24, 58), RUBY) for v in (-1.5, -0.5, 0.5, 1.5)]; w.part = "cockerel"; orb(w, h, 60, 29, GOLD, 14); w.part = "flannel round his neck"; [w.ring(h - UP * (74 + 27 * m), UP, 62 + 9 * m, 25, 26, 16, RUBY if m else W.BLUE) for m in range(2)]; w.part = "cockerel"; [w.ring(h - UP * (132 + 29 * m) - g0 * (4 + 6 * m), UP, (84, 100, 108, 106, 94, 72)[m], 27, 23, (18, 21, 22, 22, 20, 16)[m], GOLD if m < 3 else JADE) for m in range(6)]
    w.part = "tail of the cockerel"; [w.rod([h - UP * 230 - g0 * 100 - s * (20 + 26 * i), h - UP * (130 - 14 * i) - g0 * 170 - s * (70 + 30 * i), h - UP * (110 - 4 * i) - g0 * 200 - s * (130 + 34 * i), h - UP * (190 + 6 * i) - g0 * 200 - s * (170 + 30 * i)], 26, 15, 46, (JADE, RUBY, GOLD, JADE)[i], normal=g0) for i in range(4)]; w.part = "bucket for his feet"; b = np.array([h[0] + 40, GROUND + 26, h[2] + 95]); [w.ring(b + UP * 24 * m, UP, 58 + 7 * m, 23, 15, 15 + m, W.BLUE if m != 1 else RUBY) for m in range(3)]
    h = np.array([356.0, -205.0, 660.0]); f = W.unit(np.array([-0.40, 0.24, 0.88])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "spectacles of the oldest hen"; [(w.ring(h + f * 66 + s * 35 * e + u * 18, f, 31, 12, 11, 14, GOLD), w.ring(h + f * 60 + s * 34 * e + u * 18, f, 15, 14, 15, 9, W.BLUE), w.ring(h + f * 68 + s * 34 * e + u * 18, f, 7, 11, 9, 6, RUBY)) for e in (-1, 1)]; w.part = "open beak of the oldest hen"; [[w.plate(h + f * (74 + 19 * m) - u * (12 - v * (10 + 5 * m)), W.unit(u + f * -0.3 * v), f, (34 - 10 * m, 11, 20), GOLD) for m in range(3)] for v in (-1, 1)]; [w.plate(h + u * (66 + 7 * (v == 0)) + f * (18 - 24 * v), s, u, (20, 18, 32), RUBY) for v in (-1, 0, 1)]; w.part = "oldest hen"; orb(w, h, 59, 28, W.BLUE, 14)
    w.part = "shawl"; [w.ring(h - UP * (76 + 28 * m) - g0 * 5 * m, UP, 64 + 21 * m, 27, 22, 16 + 3 * m, (RUBY, JADE, RUBY, JADE)[m]) for m in range(4)]; w.part = "oldest hen"; [w.ring(h - UP * (188 + 30 * m) - g0 * (24 + 6 * m), UP, (122, 114, 92)[m], 28, 24, (25, 23, 19)[m], W.BLUE) for m in range(3)]; [[w.plate(h - UP * (176 - 26 * j) - g0 * (128 + 18 * j) + s * 26 * v, W.unit(g0 - UP * 0.2), W.unit(UP - g0 * 0.4), (25, 14, 52), W.BLUE if v else RUBY) for v in (-1, 0, 1)] for j in (0, 1)]


def barn(w):
    c = np.array([0.0, 800.0, 150.0]); w.part = "hand of the clock"; [w.rod([c + Z * 18, c + Z * 18 + (UP * math.cos(a) - X * math.sin(a)) * L], 13, 10, 32, RUBY, normal=Z) for a, L in ((math.radians(170), 40), (math.radians(240), 58))]; w.part = "clock"; w.ring(c, Z, 88, 26, 20, 24, JADE); w.ring(c - Z * 6, Z, 42, 10, 74, 14, W.BLUE)
    w.part = "basket of eggs"; b = np.array([30.0, GROUND + 28, 800.0]); [w.ring(b + UP * 22 * m, UP, 66 + 9 * m, 21, 15, 17, GOLD if m % 2 else RUBY) for m in range(3)]; [orb(w, b + np.array([x, 58.0, z]), 21, 11, W.BLUE, 8) for x, z in ((-30.0, 8.0), (22.0, 22.0), (8.0, -28.0))]; w.part = "rafter"
    for i in range(6):
        z = 180.0 - 145 * i; k = math.sqrt(max(0, 970 ** 2 - z * z)) / 970; [w.rod([np.array([e * 800.0 * k, 330.0 * k, z]), np.array([e * 420.0 * k, 640.0 * k + 60, z]), np.array([e * 40.0, 930.0 * k, z])], 40, 44, 84, GOLD if i % 2 else JADE, normal=Z) for e in (-1, 1)]
    w.part = "plank of the barn"; [[w.plate(p + UP * (-470 + 100 * j), n, UP, (84, 13, 96), RUBY if q % 3 == 0 else W.BLUE if (q + j) % 2 else JADE) for j in range(9) if np.linalg.norm(p + UP * (-470 + 100 * j)) < 1005] for q, p, n in back(930.0, 34, 0.90, 2.10)]
    w.part = "straw"; ground(w, lambda m, q: GOLD if (q * 5 + m * 3) % 4 == 0 else JADE if (q + m) % 2 else RUBY)


def build(w):
    sun(w)
    team(w)
    barn(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye that is open", "eye that is shut", "frown of the sun", "mouth of the sun", "nose of the sun", "cheek of the sun", "harness", "sun", "ray of the sun", "sledge", "sad eye of the cockerel", "beak of the cockerel", "comb of the cockerel", "cockerel", "flannel round his neck", "tail of the cockerel", "bucket for his feet", "spectacles of the oldest hen", "open beak of the oldest hen", "shawl", "oldest hen", "hen on the winch", "great toothed wheel", "rope of the winch", "hand of the clock", "clock", "basket of eggs", "rafter", "plank of the barn", "straw")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Wheat", "cytoplasm": ("Crackofdawn", "rays"), "sky": "Dawn"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Gallus", "element": "Mass", "count": 3},
    {"species": "Goose", "element": "Time", "count": 4},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
