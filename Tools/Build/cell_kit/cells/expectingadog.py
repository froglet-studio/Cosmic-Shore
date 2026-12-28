"""A small town, on a cat, in front of a fire."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "expectingadog"
SEED = 5630
NAME = "They Are Expecting a Dog"
DESCRIPTION = "The core is the cat, who is asleep, and who does not know that there is a town. They have been there since the spring. They have got streets, and lamps in the windows, and a mayor. It has gone round that there is a dog next door. Their grandfathers came over on a dog, and they still talk about it, the size of it, and the weather, and how you could go for days and never meet a soul. So the flags are out, and the band has been practising, and the old ones have packed. They have been sitting on their cases by the left ear since Friday with their hats on, all facing the door. Now and then the cat stretches, and the whole of the High Street goes up in the air and comes down again, and nobody spills a drop. They have never told the cat. They think that it might be hurt."
ORIGIN = {
    "maker": "the cat",
    "today": "who does not know that there is a town",
    "needs": "a cat asleep whose head is the core, with two ears, whiskers and a bell on its collar, a town of small houses with lit windows on top of its head, a string of flags between the ears, seven old fleas in hats on suitcases, a mayor who is a flea with a chain and a top hat, his mother with a bag and a hat with a flower, a fireplace with a fire in it, a clock and a rug",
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


def flea(w, c, f, k, t, hat_, name):
    f = W.unit(np.array([f[0], 0, f[2]], float)); s = np.cross(UP, f); w.part = "eye of a flea"
    for e in (-1, 1): w.ring(c + (f * 31 + s * 14 * e + UP * 8) * k, f, 10 * k, 11, 10 * k, 7, W.BLUE)
    w.part = name; orb(w, c, 30 * k, 12, t, 11)
    for m in range(4): w.ring(c - UP * (34 + 21 * m) * k - f * 6 * m * k, UP, (24, 31, 34, 30)[m] * k, 19 * k, 12, 10, t)
    for e in (-1, 1): w.rod([c + (s * 30 * e - UP * 84) * k, c + (s * 58 * e - UP * 40 - f * 10) * k, c + (s * 62 * e - UP * 116) * k], 9 * k, 9, 32 * k, t, normal=f)
    w.part = "hat of a flea"; w.ring(c + UP * 31 * k, UP, 35 * k, 9, 18 * k, 11, hat_); w.ring(c + UP * 47 * k, UP, 22 * k, 23 * k, 11, 8, hat_)


def house(w, c, u, f, k, t, roof):
    u = W.unit(u); f = W.unit(f - u * (f @ u)); s = np.cross(u, f); w.part = "small house"
    for d, a in ((f, s), (-f, s), (s, f), (-s, f)): w.plate(c + d * 32 * k + u * 32 * k, d, u, (56 * k, 12, 62 * k), t)
    w.part = "roof"; [w.plate(c + u * 84 * k + s * 22 * e * k, W.unit(u + s * e * 1.1), f, (62 * k, 12, 80 * k), roof) for e in (-1, 1)]
    w.part = "lit window"; [w.plate(c + f * (45 * k) + s * 14 * e * k + u * 38 * k, f, u, (13 * k, 10, 19 * k), GOLD if t != GOLD else W.BLUE) for e in (-1, 1)]


def cat(w):
    w.part = "eye that is shut"
    for e in (-1, 1): lay(w, [(e * (0.34 + 0.17 * t), 0.06 - 0.085 * (1 - t * t)) for t in np.linspace(-1, 1, 8)], 27, W.BLUE, 512); [lay(w, [(e * (0.36 + 0.10 * i), -0.07 + 0.02 * abs(i)), (e * (0.38 + 0.13 * i), -0.14 + 0.02 * abs(i))], 13, W.BLUE, 512) for i in (-1, 0, 1)]
    w.part = "nose of the cat"; d = F(0, -0.10); [w.plate(d * 526 + UP * (18 - 17 * m), d, X, (14, 26, 78 - 24 * m), RUBY) for m in range(3)]
    w.part = "mouth of the cat"; [lay(w, [(e * (0.10 - 0.10 * math.cos(t)), -0.18 - 0.09 * math.sin(t)) for t in np.linspace(0, 2.7, 7)], 20, RUBY, 514) for e in (-1, 1)]
    w.part = "whisker"
    for e in (-1, 1):
        for q in range(3): a = F(0.27 * e, -0.15 - 0.05 * q) * 520; g = W.unit(X * e + UP * (0.16 - 0.16 * q) + Z * 0.35); w.rod([a, a + g * 120, a + g * 250 - UP * 14, a + g * 370 - UP * 48], 10, 10, 52, W.BLUE, normal=Z)
    w.part = "stripe of the cat"
    for e in (-1, 0, 1): lay(w, [(0.15 * e, 0.62 - 0.09 * i) for i in range(4 if e == 0 else 3)], 44, RUBY, 508)
    for e in (-1, 1):
        for q in range(3): lay(w, [(e * (0.82 + 0.13 * i), 0.05 - 0.20 * q - 0.03 * i) for i in range(4)], 42, RUBY, 508)
    w.part = "ear of the cat"
    for e in (-1, 1):
        o = np.array([330.0 * e, 372, 0]); n = W.unit(np.array([0.25 * e, -0.1, 0.96])); u = W.unit(np.array([0.36 * e, 0.93, 0.0])); u = W.unit(u - n * (u @ n)); s = np.cross(n, u)
        for m in range(9): W0 = 300 * (1 - m / 9.4); w.plate(o + u * (34 + 35 * m), n, s, (33, 22, W0), GOLD); 
        for m in range(6): w.plate(o + u * (52 + 35 * m) + n * 26, n, s, (33, 13, 180 * (1 - m / 6.4)), RUBY)
    w.part = "collar"; [w.ring(UP * -372 + Z * 14, W.unit(UP + Z * 0.1), 360 + 0 * m, 44, 24, 44, JADE) for m in range(1)]; w.part = "bell"; c = np.array([0, -420.0, 470.0]); orb(w, c, 58, 34, W.BLUE, 14); w.plate(c + Z * 74 - UP * 10, Z, UP, (13, 12, 48), RUBY); w.ring(c + UP * 74, Z, 16, 12, 12, 8, W.BLUE)
    w.part = "cat asleep"; shell(w, lambda d: GOLD if d[1] > -0.72 else None, 23, 484.0, 68)


def town(w):
    r = np.random.default_rng(8)
    for q in range(26):
        x = 0.50 * math.sin(2.4 * q) * math.sqrt(q / 26); z = 0.52 * math.cos(2.4 * q) * math.sqrt(q / 26); d = W.unit(np.array([x * 0.86, 0.94, z + 0.08])); house(w, d * 512, d, np.array([0.1 * math.sin(q), 0, 1.0]), 0.86 + 0.25 * r.uniform(0, 1), (W.BLUE, JADE, RUBY)[q % 3], (RUBY, RUBY, JADE)[q % 3])
    w.part = "string of flags"; P = [np.array([430.0 * t, 742 - 74 * (1 - t * t) + 0, 60.0]) for t in np.linspace(-1, 1, 21)]; w.rod(P, 7, 7, 46, W.BLUE, normal=Z)
    for q in range(1, 20): p = P[q] - UP * 26; w.plate(p, Z, UP, (30, 9, 35), (JADE, RUBY, GOLD)[q % 3]); w.plate(p - UP * 27, Z, UP, (14, 9, 15), (JADE, RUBY, GOLD)[q % 3])
    for q in range(7):
        a = (0.78 + 0.24 * (q % 4) + 0.12 * (q // 4), 0.40 - 0.42 * (q // 4) - 0.03 * (q % 4)); d = F(*a); c = d * 520 + UP * 172 + d * 40; w.part = "suitcase"; b = d * 528 + UP * 10 + d * 40; g = W.unit(np.array([d[0], 0, d[2]])); [w.plate(b + g * 22 * i, g, UP, (84, 14, 52), RUBY if q % 2 else JADE) for i in (-1, 1)]; w.ring(b + UP * 30, g, 11, 8, 8, 6, W.BLUE); flea(w, c, np.array([0.35, 0, 0.94]), 1.05, (JADE, W.BLUE, RUBY)[q % 3], (RUBY, GOLD, GOLD)[q % 3], "old flea")


def big(w, x, t, name):
    e0 = 1 if x > 0 else -1; k = 1.35; h = np.array([x, -170.0, 650.0]); f = W.unit(np.array([-0.36 * e0, 0.10, 0.93])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the " + name
    for e in (-1, 1): w.ring(h + (f * 57 + s * 26 * e + u * 14) * k, f, 21 * k, 14, 14 * k, 12, W.BLUE); w.plate(h + (f * 62 + s * 24 * e + u * 14) * k, f, u, (15 * k, 13, 18 * k), RUBY if t != RUBY else JADE)
    w.part = "smile of the " + name; [w.plate(h + (f * 56 + s * 9 * q - u * (30 - 1.3 * q * q)) * k, f, W.unit(s + u * 0.22 * q), (9, 12, 14), RUBY if t != RUBY else W.BLUE) for q in range(-3, 4)]
    w.part = name; orb(w, h, 54 * k, 30, t, 12); [w.rod([h + u * 66 + s * 22 * e, h + u * 122 + s * 52 * e + f * 20, h + u * 140 + s * 96 * e + f * 34], 9, 9, 34, t, normal=f) for e in (-1, 1)]
    for m in range(10): w.ring(h - UP * (72 + 33 * m) - g * 2.2 * m, UP, (54, 72, 88, 100, 108, 112, 112, 106, 96, 84)[m], 29, 22, 17, t if m % 2 else (GOLD if t != GOLD else JADE))
    for e in (-1, 1): w.rod([h + s * 84 * e - UP * 120, h + s * 150 * e - UP * 170 + g * 50, h + s * 104 * e - UP * 232 + g * 116], 17, 17, 40, t, normal=f); w.rod([h + s * 100 * e - UP * 310, h + s * 218 * e - UP * 190 - g * 30, h + s * 236 * e - UP * 395 + g * 20], 25, 22, 52, t, normal=f)
    return h, f, s, u, g


def hall(w):
    h, f, s, u, g = big(w, 355.0, JADE, "mayor"); w.part = "top hat of the mayor"; w.ring(h + u * 66, u, 74, 12, 30, 18, RUBY); [w.ring(h + u * (90 + 34 * m), u, 48, 32, 15, 15, RUBY if m else GOLD) for m in range(3)]; w.plate(h + u * 180, u, s, (74, 11, 74), RUBY); w.part = "chain of the mayor"
    for q in range(-5, 6): w.ring(h - UP * (112 + 74 * math.cos(q * 0.3) ** 2) + g * (124 - 5 * abs(q)) + s * 15.5 * q, g, 11, 9, 10, 7, W.BLUE)
    w.ring(h - UP * 226 + g * 132, g, 25, 12, 18, 11, GOLD)
    h, f, s, u, g = big(w, -355.0, W.BLUE, "mother of the mayor"); w.part = "hat with a flower"; w.ring(h + u * 58, u, 84, 12, 40, 18, RUBY); w.ring(h + u * 82, u, 50, 34, 15, 15, RUBY); w.plate(h + u * 104, u, s, (74, 11, 74), RUBY); c = h + u * 96 + f * 62 + s * 24
    for q in range(6): a = math.pi * q / 3; w.plate(c + (s * math.cos(a) + u * math.sin(a)) * 23, f, s * math.cos(a) + u * math.sin(a), (17, 11, 25), GOLD)
    w.ring(c + f * 8, f, 7, 13, 10, 6, JADE); w.part = "bag"; c = h - UP * 268 + g * 150
    for i in (-1, 1): w.plate(c + g * 18 * i, g, UP, (118, 13, 78), RUBY)
    w.ring(c + UP * 62, g, 31, 11, 11, 11, GOLD)
    w.part = "fireplace"; z = -170.0
    for e in (-1, 1): [w.plate(np.array([770.0 * e, -480 + 108 * m, z]), Z, UP, (150, 60, 102), RUBY if m % 2 else JADE) for m in range(10)]
    for q in range(11): w.plate(np.array([-650.0 + 130 * q, 640, z]), UP, X, (120, 36, 125), RUBY if q % 2 else JADE)
    w.part = "fire"
    for q in range(15):
        x = -630 + 90 * q; H = 250 + 210 * abs(math.sin(q * 1.9)); P = [np.array([x + 24 * math.sin(t * 5 + q), -560 + H * 2.0 * t, z - 130 - 30 * (q % 2)]) for t in np.linspace(0, 1, 9)]
        for i, (a, b) in enumerate(zip(P, P[1:])):
            if np.linalg.norm((a + b) / 2) > 575: w.plate((a + b) / 2, Z, W.unit(b - a), (56 * (1 - i / 8.6) + 4, 17, np.linalg.norm(b - a) * 0.95), (GOLD, GOLD, RUBY, W.BLUE)[(q + (i > 4)) % 4])
    w.part = "clock"; c = np.array([-600.0, 545.0, z + 70]); w.ring(c, Z, 76, 40, 20, 18, JADE); [w.plate(c + Z * 22 + np.array([math.sin(a), math.cos(a), 0]) * 54, Z, np.array([math.sin(a), math.cos(a), 0]), (8, 9, 15), W.BLUE) for a in np.arange(12) * math.pi / 6]; w.rod([c + Z * 24, c + Z * 24 + UP * 40], 9, 9, 36, W.BLUE, normal=Z); w.rod([c + Z * 36, c + Z * 36 + X * 30], 9, 9, 26, GOLD, normal=Z)
    w.part = "rug"; ground(w, lambda m, q: (JADE, RUBY, W.BLUE)[m % 3] if (q + m) % 4 else GOLD)


def build(w):
    cat(w)
    town(w)
    hall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye that is shut", "nose of the cat", "mouth of the cat", "whisker", "stripe of the cat", "ear of the cat", "bell", "collar", "cat asleep", "lit window", "small house", "roof", "string of flags", "eye of a flea", "suitcase", "hat of a flea", "old flea", "eye of the mayor", "smile of the mayor", "top hat of the mayor", "chain of the mayor", "mayor", "eye of the mother of the mayor", "smile of the mother of the mayor", "hat with a flower", "bag", "mother of the mayor", "fire", "fireplace", "clock", "rug")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Village", "membrane": "Chimneytops", "cytoplasm": ("Paw", "rays"), "sky": "Lamplighters"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
