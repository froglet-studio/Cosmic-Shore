"""A bend in a river, and a heron who has swallowed an alarm clock."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "wellthoughtof"
SEED = 5637
NAME = "It Goes Off at Ten to Seven"
DESCRIPTION = "The core is the clock. He has stood in this river for eleven years without moving a feather. It is what he does, and he is very well thought of. Now everybody knows where he is. The fish have started getting up by him. They come out and do their stretches, and there is one who brings him the time on a piece of slate, in case he cannot hear it from in there. He has tried standing on the other leg. He has tried holding his breath. It has a little hammer and two bells, and on the first morning he thought that he was going to die of it, and now it is Sunday, and it does not go off on a Sunday, and he has been awake since six, waiting, and it is very quiet."
ORIGIN = {
    "maker": "the clock",
    "today": "which goes off at ten to seven",
    "needs": "a heron whose round body is the core with a clock face showing through the feathers, a long bent neck, a head with a crest and a beak, two bells and a hammer, two thin legs, a fish in a nightcap with a slate that says 650, a fish in a dressing gown stretching, six small fish in a row, bulrushes, lily pads with flowers, a dragonfly and rings on the water",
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


def heron(w):
    w.part = "face of the clock"; d = F(0, 0.02); u = W.unit(UP - d * d[1]); s = np.cross(d, u); w.ring(d * 508, d, 256, 22, 26, 46, GOLD)
    for q in range(12): a = q * math.pi / 6; g = u * math.cos(a) + s * math.sin(a); e = W.unit(d * 470 + g * 205); w.plate(e * 512, e, W.unit(g - e * (g @ e)), (30 if q % 3 == 0 else 19, 16, 62 if q % 3 == 0 else 40), GOLD)
    w.part = "hand of the clock"
    for a, L, b, l in ((2 * math.pi * (6.83 / 12), 118, 28, 522), (2 * math.pi * 50 / 60, 178, 19, 536)): g = u * math.cos(a) + s * math.sin(a); [w.plate(d * l + g * L * (m + 0.5) / 4, d, g, (b, 13, L / 4 - 3), JADE) for m in range(4)]
    w.ring(d * 550, d, 15, 22, 17, 8, GOLD); w.part = "feather on the front"
    for j in range(4):
        for i in range(-5 - j % 2, 7):
            a = F((i - 0.5 + 0.5 * (j % 2)) * 0.135, 0.76 - 0.10 * j)
            if a @ d > 0.80: continue
            w.plate(a * 520, a, UP, (56, 13, 62), JADE if (i + j) % 2 else W.BLUE)
    w.part = "bell"
    for e in (-1, 1):
        c = np.array([215.0 * e, 520.0, 60]); n = W.unit(UP + X * 0.55 * e); [w.ring(c + n * 25 * m, n, (92, 84, 66, 38)[m], 24, 15, (22, 20, 16, 10)[m], GOLD) for m in range(4)]; w.ring(c + n * 104, n, 13, 17, 12, 7, RUBY)
    w.part = "hammer"; w.rod([np.array([-70.0, 520, 110]), np.array([-60.0, 640, 110])], 13, 13, 40, RUBY, normal=Z); w.plate(np.array([-60.0, 668, 110]), Z, X, (36, 36, 74), RUBY)
    w.part = "neck of the heron"; P = [np.array(p) for p in ((-20.0, 560.0, 60.0), (-130.0, 670.0, 60.0), (-280.0, 740.0, 60.0), (-430.0, 710.0, 80.0), (-540.0, 610.0, 110.0))]
    for i, (a, b) in enumerate(zip(P, P[1:])): [w.ring(a + (b - a) * (m + 0.5) / 3, W.unit(b - a), 62 - 6 * i - 2 * m, np.linalg.norm(b - a) / 3 - 3, 16, 13, W.BLUE if (i * 3 + m) % 4 else JADE) for m in range(3)]
    h = np.array([-600.0, 545.0, 150.0]); w.part = "eye of the heron"; w.ring(h + Z * 56 + X * 8 + UP * 10, Z, 27, 18, 19, 12, GOLD); w.plate(h + Z * 62 + X * 8 + UP * 10, Z, UP, (19, 15, 19), RUBY); w.part = "head of the heron"; orb(w, h, 60, 28, W.BLUE, 12); w.part = "beak"; bk = W.unit(np.array([0.62, -0.50, 0.60]))
    for m in range(7): w.ring(h + bk * (76 + 31 * m), bk, 27 - 3.2 * m, 28, 13, 8 - m // 3, GOLD)
    w.part = "crest"; [w.rod([h - X * 52 + UP * (34 - 16 * i), h - X * 120 + UP * (40 - 26 * i), h - X * 190 + UP * (10 - 36 * i)], 13, 10, 48, RUBY, normal=Z) for i in range(3)]
    w.part = "wing of the heron"
    for e in (-1, 1):
        for q in range(7): a = [F(e * (1.00 + 0.055 * q + 0.27 * t), 0.42 - 0.13 * q - 0.42 * t) * (532 + 17 * (q % 2)) for t in (0, 0.33, 0.66, 1.0)]; w.rod(a, 58, 15, 70, JADE if q % 2 else RUBY, normal=W.unit(a[1]))
    w.part = "heron"; shell(w, lambda d: W.BLUE, 23, 484.0, 68); w.part = "leg of the heron"
    for e in (-1, 1): [w.ring(np.array([120.0 * e, y, 60]), UP, 21, 24, 13, 8, GOLD) for y in (-505, -532, -559)]; [w.rod([np.array([120.0 * e, -574, 75]), np.array([120.0 * e + 46 * i, -574, 175 if i else 200])], 17, 15, 44, GOLD, normal=UP) for i in (-1, 0, 1)]


def fish(w, x, t, belly, nm):
    e0 = 1 if x > 0 else -1; h = np.array([x, -185.0, 655.0]); f = W.unit(np.array([-0.40 * e0, 0.10, 0.91])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of " + nm
    for e in (-1, 1): w.ring(h + s * 60 * e + u * 34 + f * 62, W.unit(f + s * 0.45 * e), 31, 17, 21, 13, W.BLUE if t != W.BLUE else GOLD); w.plate(h + s * 58 * e + u * 34 + f * 70, W.unit(f + s * 0.45 * e), u, (22, 14, 24), RUBY if t != RUBY else JADE)
    w.part = "mouth of " + nm; w.ring(h - u * 26 + f * 98, f, 33, 25, 19, 13, RUBY if t != RUBY else GOLD); w.part = nm
    for m in range(13):
        y = 96 - 38 * m; R = 118 * math.sin(math.pi * (m + 1.1) / 15.5) ** 0.75; c = h + UP * y; n = max(9, int(R / 5.6)); [w.plate(c + d * R * (1.0 if abs(d @ f) > 0.5 else 0.9), d, UP, (2 * math.pi * R / n - 3, 17, 34), belly if d @ f > 0.60 else t) for d in (np.array([math.cos(a), 0, math.sin(a)]) for a in 2 * math.pi * np.arange(n) / n)]
    w.part = "fin of " + nm; [w.rod([h + s * e * 132 - UP * (150 + 14 * i), h + s * e * (182 + 10 * i) - UP * ((110 if x < 0 else 180) - 24 * i), h + s * e * (218 + 8 * i) - UP * ((-10 if x < 0 else 206) - 30 * i) + f * (0 if x < 0 else 60)], 27, 13, 44, RUBY if t != RUBY else GOLD, normal=f) for e in (-1, 1) for i in range(3)]
    return h, f, s, u


def river(w):
    h, f, s, u = fish(w, 355.0, GOLD, W.BLUE, "fish with the slate"); w.part = "nightcap"; [w.ring(h + u * (104 + 27 * m) + s * 5 * m * m, W.unit(u + s * 0.14 * m), 78 - 12 * m, 25, 15, 18 - 2 * m, RUBY if m % 2 else W.BLUE) for m in range(6)]; w.part = "slate"; c = h + f * 165 - UP * 150; n = W.unit(f + UP * 0.35); v = W.unit(UP - n * n[1]); z = np.cross(v, n); w.plate(c, n, v, (176, 12, 108), JADE); write_(w, "650", c + n * 14, n, v, 9.4, 11, W.BLUE); [w.plate(c + v * 64 * i, n, z, (18, 20, 196), GOLD) for i in (-1, 1)]; [w.plate(c + z * 98 * i, n, v, (18, 20, 106), GOLD) for i in (-1, 1)]
    h, f, s, u = fish(w, -355.0, JADE, W.BLUE, "fish who stretches"); w.part = "dressing gown cord"; [w.ring(h - UP * y, UP, 132, 15, 13, 24, RUBY) for y in (205,)]; [w.rod([h - UP * 212 + f * 138 + s * 9 * e, h - UP * 262 + f * 146 + s * 24 * e, h - UP * 310 + f * 148 + s * 16 * e], 13, 11, 34, RUBY, normal=f) for e in (-1, 1)]
    for q in range(6):
        o = np.array([-165.0 + 66 * q, -490.0 + 14 * (q % 2), 760.0 + 14 * math.sin(q)]); t = (RUBY, GOLD, JADE)[q % 3]; w.part = "small fish in a row"; [w.ring(o + UP * (44 - 17 * m), UP, (12, 20, 24, 23, 17, 10)[m], 15, 10, (6, 8, 9, 9, 8, 6)[m], t) for m in range(6)]; [w.plate(o - UP * 58 + X * 13 * e, Z, W.unit(-UP + X * e), (14, 9, 26), t) for e in (-1, 1)]; [w.rod([o + X * 22 * e + UP * 8, o + X * 40 * e + UP * 42], 9, 9, 34, t, normal=Z) for e in (-1, 1)]; [w.plate(o + X * 9 * e + UP * 28 + Z * 20, Z, UP, (6, 8, 8), W.BLUE) for e in (-1, 1)]
    r = np.random.default_rng(6)
    for q, p, n in back(860.0, 33, 0.88, 2.12):
        p = p * (0.88 + 0.13 * (q % 3) / 2); H = 520 + 330 * r.uniform(0, 1); x = np.cross(UP, n); b = r.uniform(-60, 60); w.part = "bulrush"; P = [p + UP * (GROUND + 10 + H * t) + x * b * t * t for t in np.linspace(0, 1, 9)]; w.rod(P, 15, 15, 80, JADE, normal=n); [w.ring(P[-1] + UP * (18 + 34 * m), UP, 25, 31, 12, 9, GOLD if q % 3 else RUBY) for m in range(4)]; w.plate(P[-1] + UP * 162, n, UP, (9, 9, 34), JADE)
        w.part = "blade of the reeds"; [w.rod([p + x * 26 * e + UP * (GROUND + 10 + H * 0.62 * t) + x * e * 95 * t * t for t in np.linspace(0, 1, 7)], 23, 9, 70, (W.BLUE, JADE, RUBY)[(q + (e > 0)) % 3], normal=n) for e in (-1, 1)]
    w.part = "lily pad"
    for q, (x, z) in enumerate(((610.0, 420.0), (-640.0, 390.0), (520.0, 90.0 + 480), (-520.0, 560.0), (720.0, 220.0), (-740.0, 180.0))):
        o = np.array([x, GROUND + 16, z]); [w.ring(o, UP, rr, 13, 34, int(rr / 5), JADE if rr > 50 else W.BLUE) for rr in (82, 46)]
        if q % 2 == 0: w.part = "lily flower"; [w.plate(o + UP * (26 + 10 * k2) + d * (32 - 11 * k2), W.unit(UP + d * 0.7), d, (17, 9, 34), RUBY if k2 == 0 else GOLD) for k2 in (0, 1) for d in (np.array([math.cos(a), 0, math.sin(a)]) for a in 2 * math.pi * (np.arange(8) + 0.5 * k2) / 8)]; w.part = "lily pad"
    w.part = "dragonfly"; o = np.array([590.0, 420.0, 330.0]); d = W.unit(np.array([0.8, 0.3, 0.2])); [w.ring(o + d * 24 * m, d, 13 - m, 22, 9, 6, RUBY if m % 2 else GOLD) for m in range(8)]; [w.plate(o + d * (22 + 30 * i) + UP * 62 * e, d * 0.2 + Z, UP + X * 0.25 * i, (24, 7, 104), W.BLUE) for e in (-1, 1) for i in (0, 1)]
    w.part = "rings on the water"; ground(w, lambda m, q: (RUBY, W.BLUE, JADE, GOLD)[m % 4])


def build(w):
    heron(w)
    river(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hand of the clock", "face of the clock", "hammer", "bell", "feather on the front", "eye of the heron", "beak", "head of the heron", "crest", "neck of the heron", "wing of the heron", "heron", "leg of the heron", "eye of fish with the slate", "mouth of fish with the slate", "slate", "nightcap", "fin of fish with the slate", "fish with the slate", "eye of fish who stretches", "mouth of fish who stretches", "dressing gown cord", "fin of fish who stretches", "fish who stretches", "small fish in a row", "bulrush", "blade of the reeds", "lily pad", "lily flower", "dragonfly", "rings on the water")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Clocks", "membrane": "Alwaysabigger", "cytoplasm": ("Minnow", "streams"), "sky": "Anglers"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Egret", "element": "Mass", "count": 4},
    {"species": "Dragonfly", "element": "Time", "count": 4},
    {"species": "Pike", "element": "Charge", "count": 4},
    {"species": "Otter", "element": "Space", "count": 3},
]
HIVES = []
