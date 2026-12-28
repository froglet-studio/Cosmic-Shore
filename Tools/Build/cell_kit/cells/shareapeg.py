"""The changing room, where the day and the night change over, at six."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "shareapeg"
SEED = 5633
NAME = "They Share a Peg"
DESCRIPTION = "The core is the sun, who has only just sat down. The moon is doing up a cufflink. There are owls coming in at one door and larks going out of the other, and there is a bat asleep on the rail that is meant for the hats. The stars have a long bench to themselves and they are all looking for the other glove. The sun says that it was very warm out, and the moon says was it, and he has never been sure what she means by that. They have shared a peg for four thousand million years and they have hardly had a proper talk. Once, only the once, somebody had written it down wrong and they were both on at the same time. It went quite dark in the middle of the day, and everybody got out of their cars, and looked up, and clapped."
ORIGIN = {
    "maker": "the sun",
    "today": "who has only just sat down",
    "needs": "a sun with a tired face and twenty-four rays, a crescent moon with a face, a bow tie and a cufflink, an owl in a cap with a lunch tin, nineteen stars on a long bench with their feet not touching the floor, lockers in three colours, a rail with coats and hats on pegs, bats, a clock that says six, a towel and a floor of tiles",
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
    w.part = "eye of the sun"
    for e in (-1, 1): disc(w, 0.29 * e, 0.06, ((56, 26, W.BLUE), (32, 20, W.BLUE)), 508); disc(w, 0.27 * e, 0.02, ((13, 24, RUBY),), 526); w.part = "eyelid of the sun"; lay(w, [(e * (0.14 + 0.075 * t), 0.165 + 0.025 * math.sin(0.78 * t)) for t in range(5)], 40, GOLD, 530); w.part = "eye of the sun"
    w.part = "eyebrow of the sun"
    for e in (-1, 1): lay(w, [(e * (0.13 + 0.09 * t), 0.36 - 0.020 * t * t * 0.5) for t in range(5)], 28, RUBY, 514)
    w.part = "cheek of the sun"
    for e in (-1, 1): disc(w, 0.50 * e, -0.20, ((66, 27, RUBY), (36, 27, RUBY), (12, 18, RUBY)), 508)
    w.part = "mouth of the sun"; lay(w, [(0.24 * t, -0.32 + 0.05 * t * t) for t in np.linspace(-1, 1, 9)], 28, RUBY, 512)
    w.part = "nose of the sun"; d = F(0, -0.07); w.ring(d * 518, d, 30, 34, 26, 9, RUBY)
    w.part = "ray of the sun"
    for q in range(24):
        a = 2 * math.pi * (q + 0.5) / 24; d = X * math.cos(a) + UP * math.sin(a); s = np.cross(Z, d); L = 300 if q % 2 else 190
        if d[1] < -0.80: continue
        for m in range(6):
            t = (m + 0.5) / 6; b = 0.17 * math.sin(5.5 * t) if q % 2 else 0; p = d * (545 + L * t) + s * 90 * b; w.plate(p, Z, W.unit(d + s * 0.6 * b), ((92 if q % 2 else 74) * (1 - t) + 7, 22, L / 6 - 3), GOLD if (m + q) % 5 else RUBY)
    w.part = "sun"; shell(w, lambda d: GOLD, 23, 484.0, 68)


def star(w, c, f, k, t):
    f = W.unit(f); s = W.unit(np.cross(UP, f)); w.part = "face of a star"; [w.plate(c + (s * 9 * e + UP * 5) * k + f * 15, f, UP, (7 * k, 10, 11 * k), RUBY if t != RUBY else W.BLUE) for e in (-1, 1)]; w.part = "star on the bench"
    for q in range(5):
        a = math.pi / 2 + 2 * math.pi * q / 5; d = s * math.cos(a) + UP * math.sin(a); [w.plate(c + d * (26 + 15 * m) * k, f, d, ((29 - 10 * m) * k, 13, 14 * k), t) for m in range(3)]
    w.plate(c, f, UP, (33 * k, 14, 33 * k), t)


def two(w):
    h = np.array([-372.0, -250.0, 640.0]); f = W.unit(np.array([0.30, 0.12, 0.94])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of the moon"; o = h + s * -108 + u * 50; w.ring(o + f * 26, f, 25, 16, 17, 11, JADE); w.plate(o + f * 32 + s * 5, f, u, (15, 14, 15), RUBY); w.part = "eyelashes of the moon"; [w.plate(o + f * 30 + (u * math.cos(a) + s * math.sin(a)) * 46, f, u * math.cos(a) + s * math.sin(a), (9, 11, 24), RUBY) for a in (-0.7, -0.25, 0.2, 0.65)]
    w.part = "smile of the moon"; [w.plate(h + f * 26 + s * (-34 - 15 * q) - u * (76 + 5 * abs(q - 2.5) * -1), f, W.unit(s + u * 0.17 * (2.5 - q)), (11, 12, 13), RUBY) for q in range(5)]
    w.part = "moon"; R = 205.0
    for j in range(17):
        y = -R + 2 * R * (j + 0.5) / 17; x0 = -math.sqrt(R * R - y * y); q2 = 172.0 ** 2 - y * y; x1 = (98 - math.sqrt(q2)) if q2 > 0 else 98; x1 = min(x1, -x0)
        if abs(y - 0) < 34: x1 += 34 - 0.5 * abs(y)
        n = max(1, int(round((x1 - x0) / 27)))
        if x1 - x0 < 10: continue
        for i in range(n):
            for l in (-1, 1): w.plate(h + s * (x0 + (x1 - x0) * (i + 0.5) / n) + u * y + f * 10 * l, f, s, (2 * R / 17 - 2, 13, (x1 - x0) / n - 2), W.BLUE)
    w.part = "bow tie of the moon"; b = h - u * 222 + f * 16; [w.plate(b + s * e * (20 + 21 * m), f, u, (18, 16, 26 + 21 * m), RUBY) for e in (-1, 1) for m in range(3)]; w.ring(b + f * 6, f, 10, 20, 11, 7, GOLD)
    w.part = "coat of the moon"
    for m in range(7): w.ring(h - UP * (252 + 32 * m) - f * 8, UP, (52, 88, 100, 106, 112, 118, 124)[m], 28, 20, 19, JADE if m % 3 else RUBY)
    g = arm(w, h + UP * 60, s, -1, f, 1.35, (108, -270, 20), (30, -262, 96), JADE); arm(w, h + UP * 60, s, 1, f, 1.35, (108, -280, 20), (52, -270, 96), JADE); w.part = "cufflink"; w.ring(g + f * 26, f, 13, 13, 11, 8, GOLD)
    h = np.array([360.0, -200.0, 655.0]); f = W.unit(np.array([-0.38, 0.10, 0.92])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of the owl"
    for e in (-1, 1): [w.ring(h + f * (66 + z) + s * 36 * e + u * 10, f, r, 15, b, k, t) for r, b, k, t, z in ((42, 17, 16, W.BLUE, 0), (25, 15, 11, GOLD, 4))]; w.plate(h + f * 76 + s * 35 * e + u * 10, f, u, (17, 14, 17), RUBY)
    w.part = "beak of the owl"; [w.plate(h + f * (80 + 5 * m) - u * (18 + 15 * m), f, s, (14, 17, 27 - 9 * m), GOLD) for m in range(3)]; w.part = "cap of the owl"; [w.ring(h + u * (52 + 20 * m), u, (76, 74, 56)[m], 19, 20 if m < 2 else 36, 19, RUBY) for m in range(3)]; [w.plate(h + u * 46 + f * 98 + s * 27 * q, W.unit(u + f * 0.25), f, (25, 12, 46), GOLD) for q in (-1, 0, 1)]
    w.part = "owl"; orb(w, h, 72, 30, JADE, 13)
    for m in range(11): w.ring(h - UP * (80 + 32 * m), UP, (84, 96, 106, 114, 120, 122, 122, 118, 112, 102, 90)[m], 28, 20, 20, JADE if m % 2 else W.BLUE)
    w.part = "wing of the owl"; [[w.rod([h + s * e * (128 + 5 * m) - UP * (110 + 40 * m), h + s * e * (150 + 4 * m) - UP * (190 + 40 * m) - f * 20, h + s * e * (138 + 0 * m) - UP * (258 + 36 * m) - f * 30], 34, 15, 42, JADE if m % 2 else RUBY, normal=f) for m in range(4)] for e in (-1, 1)]
    w.part = "lunch tin"; c = np.array([190.0, -515.0, 790.0]); [w.plate(c + Z * 30 * i, Z, UP, (110, 13, 78), RUBY) for i in (-1, 1)]; [w.plate(c + X * 60 * i, X, UP, (46, 12, 78), GOLD) for i in (-1, 1)]; w.plate(c + UP * 46, UP, X, (74, 12, 134), GOLD); w.ring(c + UP * 78, Z, 24, 12, 10, 9, W.BLUE)


def changing(w):
    r = np.random.default_rng(4)
    for q, p, n in back(745.0, 19, 0.92, 2.08): star(w, p + UP * (-352 + 12 * math.sin(q * 2.1)), n + 0.15 * UP, 1.25, (W.BLUE, JADE, W.BLUE, RUBY)[q % 4]); w.part = "long bench"; w.plate(p - UP * 432, UP, np.cross(UP, n), (96, 18, 130), GOLD); (w.rod([p - UP * 446, p - UP * 575], 20, 20, 60, GOLD, normal=n) if q % 3 == 1 else None)
    for q, p, n in back(890.0, 21, 0.90, 2.10):
        s = np.cross(UP, n); t = (JADE, RUBY, W.BLUE)[q % 3]; w.part = "locker"
        for m in range(4): c = p + UP * (-420 + 158 * m); w.plate(c, n, UP, (124, 14, 152), t); [w.plate(c + n * 12 + UP * (34 + 13 * i), n, s, (6, 7, 62), GOLD) for i in range(3)] if m in (1, 3) else None
        w.part = "rail with pegs"; c = p * 0.955 + UP * 182; w.plate(c, n, s, (26, 20, 122), GOLD); w.ring(c + n * 28, n, 7, 32, 7, 6, W.BLUE); w.part = "coat on a peg"
        if q % 5 == 2:
            w.part = "bat asleep"; o = c + n * 30 - UP * 70; [w.ring(o - UP * 22 * m, UP, (15, 23, 25, 20)[m], 20, 12, 8, RUBY) for m in range(4)]; [w.plate(o - UP * 86 + s * 13 * e, n, UP, (12, 10, 20), RUBY) for e in (-1, 1)]; [w.plate(o - UP * 28 + s * 38 * e, W.unit(n + s * e * 0.5), UP, (24, 9, 92), JADE) for e in (-1, 1)]
        else:
            t2 = (GOLD, W.BLUE, RUBY, JADE)[(q * 3) % 4]; [w.plate(c + n * (30 + 5 * (m % 2)) - UP * (44 + 42 * m) + s * 27 * e, W.unit(n + s * 0.4 * e), UP, (46 + 5 * m, 12, 39), t2) for m in range(5) for e in (-1, 1)]; w.part = "hat on a peg"; w.ring(c + n * 34 + UP * 22, UP, 38, 9, 18, 11, t2 if t2 != GOLD else RUBY); w.ring(c + n * 34 + UP * 40, UP, 23, 25, 12, 8, t2 if t2 != GOLD else RUBY)
    w.part = "clock that says six"; c = np.array([-640.0, 560.0, 150.0]); n = W.unit(-c + Z * 900); u = W.unit(UP - n * n[1]); s = np.cross(u, n); w.ring(c, n, 92, 26, 21, 22, GOLD)
    for q in range(12): a = q * math.pi / 6; d = u * math.cos(a) + s * math.sin(a); w.plate(c + d * 64, n, d, (8, 9, 16), W.BLUE)
    w.rod([c + n * 5, c + n * 5 + u * 54], 9, 9, 25, W.BLUE, normal=n); w.rod([c + n * 5 - u * 4, c + n * 5 - u * 42], 12, 9, 19, RUBY, normal=n)
    w.part = "towel"; c = np.array([20.0, -520.0, 760.0]); [w.plate(c + X * (-66 + 33 * m) + UP * 6 * math.sin(m * 2), W.unit(UP + X * 0.2 * (-1) ** m), Z, (31, 10, 150), (W.BLUE, JADE)[m % 2]) for m in range(5)]
    w.part = "floor of tiles"; ground(w, lambda m, q: (JADE, W.BLUE)[(q + m) % 2] if m % 3 else RUBY)


def build(w):
    sun(w)
    two(w)
    changing(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the sun", "eyelid of the sun", "eyebrow of the sun", "nose of the sun", "cheek of the sun", "mouth of the sun", "sun", "ray of the sun", "eye of the moon", "eyelashes of the moon", "smile of the moon", "bow tie of the moon", "cufflink", "moon", "coat of the moon", "eye of the owl", "beak of the owl", "cap of the owl", "owl", "wing of the owl", "lunch tin", "face of a star", "star on the bench", "long bench", "bat asleep", "rail with pegs", "hat on a peg", "coat on a peg", "locker", "clock that says six", "towel", "floor of tiles")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Moon", "membrane": "Lampions", "cytoplasm": ("Star", "rings"), "sky": "Untildark"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Bee", "element": "Charge", "count": 4},
    {"species": "Egret", "element": "Space", "count": 4},
]
HIVES = []
