"""A rehearsal room for rain, up in a cloud."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "lighterontheroofs"
SEED = 5628
NAME = "From the Top, and Lighter on the Roofs"
DESCRIPTION = "The core is the conductor, who is the biggest drop they have got, and who has been to the sea and back eleven times. The others are all on the long benches with their feet together, the little ones at the front where they can see. There is a tin roof down there to practise on, and an umbrella, and a bald man who has kindly come up on the bus. The fat ones have the first four notes and then everybody comes in. There is always one that comes in early. It is always the same one, and it is always the back of somebody's neck. The thunder has been told twice that it is only a rehearsal. The hail is in the corridor with its coat on, and it is not coming in until somebody says sorry."
ORIGIN = {
    "maker": "the conductor",
    "today": "who has been to the sea and back eleven times",
    "needs": "a drop as big as a house with a face and a point at the top, a baton, forty small drops with faces on long curved benches, a bald man in a scarf with a drop on his head, an umbrella that is open, a tin roof on two posts, a black cloud with drumsticks, puffs of cloud for the walls and a floor of cloud",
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


def drop(w, c, k, t, look_at, e_=W.BLUE):
    """A small drop with a point and a face."""
    f = W.unit(np.array([look_at[0] - c[0], 0, look_at[2] - c[2]])); s = np.cross(UP, f); w.part = "face of a drop"
    for e in (-1, 1): w.plate(c + f * 45 * k + s * 17 * e * k + UP * 9 * k, f, UP, (13 * k, 12, 21 * k), e_)
    w.plate(c + f * 45 * k - UP * 16 * k, f, s, (9 * k, 12, 25 * k), e_); w.part = "drop on a bench"
    for y, r in ((-33, 24), (-14, 38), (9, 39), (31, 30), (51, 19), (69, 10)): w.ring(c + UP * y * k, UP, r * k, 20 * k, 11, max(5, int(r * k / 4.4)), t)
    w.plate(c + UP * 92 * k, f, UP, (12 * k, 12 * k, 25 * k), t)


def conductor(w):
    w.part = "eye of the conductor"
    for e in (-1, 1): disc(w, 0.27 * e, 0.10, ((62, 28, W.BLUE), (36, 24, W.BLUE)), 508); disc(w, 0.25 * e, 0.07, ((14, 26, RUBY),), 528)
    w.part = "eyebrow of the conductor"
    for e in (-1, 1): lay(w, [(e * (0.14 + 0.07 * t), 0.36 + 0.05 * math.sin(t * 0.8)) for t in range(5)], 30, GOLD, 516)
    w.part = "mouth of the conductor"; d = F(0, -0.25); w.ring(d * 510, d, 58, 24, 22, 14, RUBY); w.ring(d * 508, d, 28, 14, 30, 8, GOLD)
    w.part = "bow tie of the conductor"; d = F(0, -0.62); u = W.unit(UP - d * d[1])
    for e in (-1, 1):
        for m in range(4): w.plate(d * 524 + X * e * (34 + 29 * m), d, u, (27, 20, 46 + 27 * m), RUBY if m % 2 else GOLD)
    w.ring(d * 526, d, 14, 17, 15, 7, GOLD); w.part = "conductor"
    shell(w, lambda d: None if d[1] > 0.80 else JADE if d[1] > -0.05 else W.BLUE if d[1] > -0.45 else JADE, 23, 484.0, 68)
    for m in range(13): t = m / 12; w.ring(np.array([70 * t ** 2.4, 418 + 480 * t, 0]), W.unit(UP + X * 0.3 * t), 268 * (1 - t) ** 1.25 + 10, 38, 15, max(6, int(48 * (1 - t) ** 1.2)), JADE if m % 3 else W.BLUE)
    w.part = "arm of the conductor"
    for e in (-1, 1): h = np.array([(640.0 if e > 0 else 610) * e, 250.0 if e < 0 else 60.0, 330.0]); w.rod([np.array([488.0 * e, -60, 130]), np.array([590.0 * e, -30, 230]), h], 40, 32, 44, JADE, normal=Z); w.ring(h + UP * 30, Z, 30, 30, 25, 9, GOLD)
    w.part = "baton"; h = np.array([-610.0, 285.0, 366.0]); w.rod([h, h + np.array([-20, 110, 60.0]), h + np.array([-40, 220, 120.0])], 13, 13, 44, W.BLUE, normal=Z)


def players(w):
    k0 = 0
    for m, (R, y, n) in enumerate(((735.0, -455.0, 15), (835.0, -270.0, 17), (915.0, -85.0, 19))):
        for q, p, i in back(R, n, 0.94, 2.06):
            s = np.cross(UP, i); w.part = "long bench"; w.plate(p + UP * (y - 52), UP, s, (92, 17, math.pi * 1.12 * R / n - 5), GOLD); w.plate(p + UP * (y - 78) + i * 34, i, s, (34, 13, math.pi * 1.12 * R / n - 5), RUBY)
            drop(w, p + UP * y, (1.0, 1.15, 1.3)[m], (JADE, W.BLUE, RUBY)[(q + m) % 3], np.zeros(3), GOLD)
    w.part = "bald man"; h = np.array([355.0, -190.0, 660.0]); f, s, u = look(w, h, (-0.34, 0.10, 0.94), 1.4, GOLD, JADE, "o"); w.part = "scarf of the bald man"
    for m in range(3): w.ring(h - UP * (76 + 23 * m), UP, 66 + 4 * m, 21, 20, 14, RUBY if m % 2 else W.BLUE)
    for m in range(5): w.plate(h - UP * (142 + 34 * m) + f * (112 + 5 * m) + s * 34, f, UP, (42, 12, 30), RUBY if m % 2 else W.BLUE)
    w.part = "bald man"; coat(w, h - UP * 18, 1.4, 8, JADE, (44, 60, 68, 74, 78, 82, 86, 90), GOLD); drop(w, h + u * 128, 0.85, JADE, h + f * 100, RUBY); w.part = "splash"
    for q in range(7): a = 2 * math.pi * q / 7; d = f * math.cos(a) + s * math.sin(a); w.rod([h + u * 84 + d * 38, h + u * 104 + d * 74, h + u * 92 + d * 96], 11, 10, 24, W.BLUE, normal=u)
    w.part = "umbrella"; o = np.array([-365.0, -210.0, 640.0]); a_ = W.unit(np.array([0.22, 0.95, 0.24]))
    for m in range(6):
        b = 0.16 + 0.225 * m; r = 178 * math.sin(b); w.ring(o + a_ * (178 * math.cos(b) - 60), W.unit(a_), r, 38, 13, 8 * (1 if m < 1 else 2 if m < 3 else 3), (RUBY, GOLD)[m % 2] if m < 5 else RUBY)
    w.rod([o + a_ * 134, o + a_ * 178], 12, 12, 30, GOLD, normal=Z); w.part = "handle of the umbrella"; w.rod([o + a_ * 96, o - a_ * 60, o - a_ * 270], 15, 15, 48, W.BLUE, normal=Z); c = o - a_ * 270; w.rod([c, c - UP * 34 + X * 16, c - UP * 44 + X * 48, c - UP * 14 + X * 66], 19, 17, 24, GOLD, normal=Z)
    w.part = "tin roof"; c = np.array([0.0, -440.0, 760.0])
    for e in (-1, 1):
        n = W.unit(UP + X * 0.55 * e); g = W.unit(np.cross(n, Z))
        for q in range(9): w.plate(c + X * 62 * e - UP * 34 + Z * (-80 + 21 * q), n, g, (18, 13 + 9 * (q % 2), 132), W.BLUE if q % 2 else JADE)
    for e in (-1, 1): w.rod([c + X * 88 * e - UP * 66 , c + X * 88 * e - UP * 142], 20, 20, 50, GOLD, normal=Z)


def cloud(w):
    w.part = "thunder"; r = np.random.default_rng(3); c = np.array([700.0, 460.0, 140.0])
    for q, d in enumerate(W.fibonacci(9)): orb(w, c + d * np.array([112, 60, 74]), 72, 26, RUBY, 12)
    w.part = "drumstick"
    for e in (-1, 1): a = np.array([700.0 + 60 * e, 400.0, 300.0]); w.rod([a, a + np.array([26 * e, -60, 62.0]), a + np.array([44 * e, -116, 110.0])], 14, 14, 42, GOLD, normal=Z); w.ring(a + np.array([48 * e, -138, 124.0]), Z, 15, 20, 15, 7, W.BLUE)
    w.part = "puff of cloud"
    for q, p, n in back(985.0, 15, 0.90, 2.10):
        for m in range(2):
            c = p * (0.99 if m == 0 else 0.86) + UP * (130 + 270 * m); 
            for i, d in enumerate(W.fibonacci(34)):
                if d @ n > -0.1: w.plate(c + d * 92, d, UP + 0.1 * X, (44, 12, 44), W.BLUE if (q + m) % 2 else JADE)
    w.part = "floor of cloud"; ground(w, lambda m, q: (W.BLUE, RUBY, JADE)[(q // 2 + m) % 3])


def build(w):
    conductor(w)
    players(w)
    cloud(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the conductor", "eyebrow of the conductor", "mouth of the conductor", "bow tie of the conductor", "conductor", "arm of the conductor", "baton", "face of a drop", "drop on a bench", "long bench", "splash", "scarf of the bald man", "bald man", "umbrella", "handle of the umbrella", "tin roof", "thunder", "drumstick", "puff of cloud", "floor of cloud")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bronchi", "membrane": "Drizzle", "cytoplasm": ("Umbrella", "rays"), "sky": "Smoke"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Dragonfly", "element": "Mass", "count": 4},
    {"species": "Egret", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Otter", "element": "Space", "count": 3},
]
HIVES = []
