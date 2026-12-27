"""A bear who juggles, and what he juggles with."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "lookathishands"
SEED = 5642
NAME = "Please Do Not Look at His Hands"
DESCRIPTION = "The core is his head. It was somebody's idea of a job, and they said that it would only be until they had found somebody. He has got nine of them up. He has been doing it since before there was any audience, and he does not drop them, and he does not count, because he did once, and got as far as seven. The small blue one he is careful with. It is wet, and there is a noise comes off it. For eleven thousand years he has had an itch behind his left knee. On Tuesdays a mouse comes, with a stick, and sees to it. She has never asked for anything. That is the only reason that any of this is still going up and coming down, and it is not in any of the books."
ORIGIN = {
    "maker": "his head",
    "today": "who has never dropped one",
    "needs": "a bear with a small hat and a ruff whose head is the core, two arms and two paws held up, nine planets in an arch over him with one that has a ring round it and one that is small and blue, a mouse with a long stick, a clown with a drum, a ring of seats with stars sitting in them, the stripes of a round tent and sawdust",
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


def bear(w):
    w.part = "eye of the bear"
    for e in (-1, 1): d = F(0.27 * e, 0.20); [w.ring(d * l, d, r, 22, b, k, t) for r, b, k, t, l in ((50, 25, 14, W.BLUE, 508), (26, 24, 9, W.BLUE, 508))]; d = F(0.255 * e, 0.25); w.ring(d * 530, d, 14, 20, 17, 7, RUBY)
    w.part = "eyebrow of the bear"; [lay(w, [(e * (0.14 + 0.07 * t), 0.40 + 0.03 * math.sin(t * 0.8)) for t in range(4)], 26, W.BLUE, 514) for e in (-1, 1)]
    w.part = "nose of the bear"; c = np.array([0, -30.0, 640.0]); [w.plate(c + UP * (24 - 21 * m), Z, X, (19, 24, 92 - 26 * m), RUBY) for m in range(3)]; w.part = "smile of the bear"; [w.rod([np.array([0, -86.0, 628]), np.array([38.0 * e, -118, 616]), np.array([86.0 * e, -104, 596])], 13, 14, 40, RUBY, normal=Z) for e in (-1, 1)]
    w.part = "muzzle of the bear"; [w.ring(np.array([0, -72.0, 512 + 26 * m]), Z, 150 - 9 * m - 2.4 * m * m * m, 25, 26, 30 - 2 * m, W.BLUE) for m in range(4)]; [w.ring(np.array([0, -72.0, 604]), Z, r, 14, 30, k, W.BLUE) for r, k in ((66, 14), (34, 8))]
    w.part = "ear of the bear"
    for e in (-1, 1): c = np.array([355.0 * e, 400, 40]); n = W.unit(Z + X * 0.25 * e); [w.ring(c + n * 6 * (r < 70), n, r, 34, b, k, t) for r, b, k, t in ((108, 40, 20, GOLD), (66, 38, 13, RUBY), (26, 34, 7, RUBY))]
    w.part = "small hat"; [w.ring(np.array([60.0 + 7 * m, 512 + 33 * m, 60]), W.unit(UP + X * 0.2), 92 - 14.5 * m, 31, 16, max(6, 20 - 3 * m), (RUBY, W.BLUE)[m % 2]) for m in range(6)]; orb(w, np.array([106.0, 712, 60]), 24, 12, JADE, 12)
    w.part = "ruff"; [[w.plate(np.array([math.cos(a), 0, math.sin(a)]) * (380 + 80 * m) + UP * (-404 - 30 * m + 13 * (-1) ** q), W.unit(UP + np.array([-math.sin(a), 0, math.cos(a)]) * 0.55 * (-1) ** q), np.array([math.cos(a), 0, math.sin(a)]), (54, 12, 84), (W.BLUE, JADE, RUBY)[(q // 2 + m) % 3]) for q, a in enumerate(2 * math.pi * np.arange(40 + 8 * m) / (40 + 8 * m))] for m in range(3)]
    w.part = "bear"; shell(w, lambda d: GOLD, 23, 484.0, 68); w.part = "arm of the bear"
    for e in (-1, 1):
        P = [np.array(p) for p in ((540.0 * e, -440.0, 100.0), (680.0 * e, -400.0, 190.0), (750.0 * e, -270.0, 270.0), (740.0 * e, -130.0, 320.0))]
        for a, b in zip(P, P[1:]): [w.ring(a + (b - a) * (m + 0.5) / 3, W.unit(b - a), 66, np.linalg.norm(b - a) / 3 - 3, 18, 14, GOLD if m else JADE) for m in range(3)]
        w.part = "paw of the bear"; o = np.array([740.0 * e, -66, 340]); w.ring(o, W.unit(UP + Z * 0.3), 82, 36, 34, 15, GOLD); w.ring(o + UP * 6, W.unit(UP + Z * 0.3), 34, 26, 36, 8, RUBY); [w.rod([o + d * 84 + UP * 14, o + d * 100 + UP * 60], 26, 24, 26, GOLD, normal=Z) for d in (np.array([math.cos(a), 0, math.sin(a)]) for a in np.linspace(0, math.pi, 5))]; w.part = "arm of the bear"


def planets(w):
    for q in range(9):
        a = math.pi * (0.03 + 0.94 * q / 8); c = np.array([math.cos(a) * 725, 60 + math.sin(a) * 690, 150.0 + 60 * math.cos(2 * a)]); R = (70, 62, 78, 52, 86, 40, 80, 58, 68)[q]; A, B = ((GOLD, RUBY), (JADE, W.BLUE), (RUBY, W.BLUE), (W.BLUE, GOLD), (JADE, GOLD), (JADE, W.BLUE), (RUBY, GOLD), (GOLD, W.BLUE), (JADE, RUBY))[q]; ax = W.unit(UP + X * 0.4 * math.cos(q * 1.9)); w.part = "planet" if q != 5 else "small blue planet"; k = 7
        if np.linalg.norm(c) + R > 990: c = c * (990 - R) / np.linalg.norm(c)
        [w.ring(c + ax * R * math.cos(v), ax, R * math.sin(v), 2 * math.pi * R / (2 * k) * 0.92, 13, max(5, int(2 * math.pi * R * math.sin(v) / 26)), (A, A, B, A, B, A, A)[i]) for i, v in enumerate(math.pi * (np.arange(k) + 0.5) / k)]
        if q in (2, 6): w.part = "ring of a planet"; n = W.unit(UP * 0.9 + X * 0.35 + Z * 0.45); [w.ring(c, n, R + 30 + 21 * j, 7, 18, 28 + 6 * j, W.BLUE if j else GOLD) for j in range(2)]


def tent(w):
    h = np.array([352.0, -215.0, 665.0]); f = W.unit(np.array([-0.36, 0.16, 0.92])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); k = 1.9; w.part = "eye of the mouse"; [w.ring(h + (f * 44 + s * 21 * e + u * 9) * k, f, 21, 17, 18, 11, W.BLUE) for e in (-1, 1)]; [w.plate(h + (f * 47 + s * 21 * e + u * 8) * k, f, u, (15, 13, 17), RUBY) for e in (-1, 1)]
    w.part = "nose of the mouse"; [w.ring(h + (f * (50 + 14 * m) - u * (12 + 3 * m)) * k, f, (22 - 6 * m) * k, 26, 16, 12 - 2 * m, JADE if m < 2 else RUBY) for m in range(3)]; w.part = "ear of the mouse"; [w.ring(h + (s * 52 * e + u * 50 - f * 4) * k, W.unit(f + s * 0.2 * e), r * k, 18, b * k, n2, t) for e in (-1, 1) for r, b, n2, t in ((38, 16, 18, JADE), (19, 17, 10, RUBY))]; w.part = "mouse"; orb(w, h, 46 * k, 40, JADE, 13); [w.ring(h - UP * (100 + 32 * m), UP, (76, 90, 102, 110, 116, 118, 114, 106)[m], 28, 19, 18, RUBY if m in (0, 4) else W.BLUE) for m in range(8)]
    g = h - s * 150 - UP * 120 + f * 74; w.rod([h - s * 88 - UP * 130, h - s * 130 - UP * 170 + f * 30, g], 30, 24, 40, JADE, normal=f); w.rod([h + s * 90 - UP * 130, h + s * 140 - UP * 210, h + s * 126 - UP * 290], 30, 24, 44, JADE, normal=f); w.part = "stick of the mouse"; e_ = W.unit(np.array([-0.45, 0.62, -0.30])); w.rod([g - e_ * 120, g + e_ * 250], 15, 15, 50, GOLD, normal=f); [w.rod([g + e_ * 252, g + e_ * 290 + s * 15 * i, g + e_ * 300 + s * 15 * i + f * 24], 9, 9, 28, GOLD, normal=f) for i in (-1, 0, 1)]
    k = 1.4; h = np.array([-355.0, -190.0, 660.0]); f, s, u = look(w, h, (0.42, 0.22, 0.88), k, W.BLUE, RUBY, "o"); w.part = "red nose"; orb(w, h + f * 74 * k, 25, 14, RUBY, 12); w.part = "hair of the clown"; [orb(w, h + (s * 66 * e + u * (22 - 30 * i) - f * 10 * i) * k, 36 - 4 * i, 14, GOLD, 12) for e in (-1, 1) for i in range(2)]; w.part = "hat of the clown"; [w.ring(h + u * (56 + 24 * m) * k, u, (44 - 8.5 * m) * k, 32, 15, 14 - 2 * m, (JADE, GOLD)[m % 2]) for m in range(5)]
    w.part = "clown"; coat(w, h, k, 8, JADE, (42, 60, 70, 80, 90, 98, 104, 104), RUBY); g1 = arm(w, h, s, -1, f, k, (112, -120, 30), (84, -92, 110), GOLD); g2 = arm(w, h, s, 1, f, k, (112, -120, 30), (84, -92, 110), GOLD); w.part = "drum"; c = h - UP * 300 + f * 175; [w.ring(c + UP * 30 * (m - 1), UP, 86, 28, 15, 18, (GOLD, W.BLUE, GOLD)[m]) for m in range(3)]; [w.ring(c + UP * 46, UP, r, 9, 25, n2, W.BLUE) for r, n2 in ((62, 15), (35, 9), (11, 5))]; w.part = "drumstick"; [w.rod([g, c + UP * 66 + s * 28 * e], 9, 9, 34, RUBY, normal=f) for g, e in ((g1, -1), (g2, 1))]
    for m, (R, y, n) in enumerate(((800.0, -470.0, 17), (865.0, -330.0, 19))):
        for q, p, i in back(R, n, 0.90, 2.10):
            s = np.cross(UP, i); w.part = "seat"; w.plate(p + UP * (y - 46), UP, s, (92, 17, 3.7 * R / n - 6), RUBY if (q + m) % 2 else GOLD); w.part = "star in the audience"; c = p + UP * (y + 14) + i * 10; t = (W.BLUE, JADE, GOLD)[(q + m) % 3]; w.plate(c, i, UP, (32, 13, 32), t); [w.plate(c + d * (25 + 14 * j), i, d, (25 - 10 * j, 12, 13), t) for d in (s * math.cos(a) + UP * math.sin(a) for a in math.pi / 2 + 2 * math.pi * np.arange(5) / 5) for j in range(2)]; [w.plate(c + i * 12 + s * 8 * e + UP * 4, i, UP, (6, 9, 9), RUBY) for e in (-1, 1)]
    w.part = "stripe of the tent"
    for q, p, n in back(960.0, 27, 0.92, 2.08):
        s = np.cross(UP, n)
        for m in range(5): c = p * (1 if m < 3 else 1 - 0.13 * (m - 2)) + UP * (-190 + 172 * m); (w.plate(c, n if m < 3 else W.unit(n - UP * 0.5), UP if m < 3 else W.unit(UP + n * 0.5), (98, 12, 166), RUBY if q % 2 else W.BLUE) if np.linalg.norm(c) < 1030 else None)
    w.part = "sawdust"; ground(w, lambda m, q: GOLD if m in (4, 7) else (JADE, W.BLUE, RUBY)[(q + m) % 3])


def build(w):
    bear(w)
    planets(w)
    tent(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "nose of the bear", "smile of the bear", "muzzle of the bear", "eye of the bear", "eyebrow of the bear", "ear of the bear", "small hat", "ruff", "bear", "small blue planet", "planet", "ring of a planet", "paw of the bear", "arm of the bear", "eye of the mouse", "nose of the mouse", "ear of the mouse", "stick of the mouse", "mouse", "red nose", "hair of the clown", "hat of the clown", "drumstick", "drum", "clown", "star in the audience", "seat", "stripe of the tent", "sawdust")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Satellites", "membrane": "Zoogarden", "cytoplasm": ("Onewheel", "rings"), "sky": "Jugglers"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
