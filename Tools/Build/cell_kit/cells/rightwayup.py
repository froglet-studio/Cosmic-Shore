"""Two thousand feet up, over a church they have seen before."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "rightwayup"
SEED = 5673
NAME = "She Has Got the Map the Right Way Up"
DESCRIPTION = "The core is the goose at the front. It is the first time that she has been let lead. She has got the goggles on, and she has got the map, and she has been told that it is only a matter of keeping the sea on the one side. That is the third time for the church. The vicar has started to wave. Nobody at the back has said a word. The old gander has done it for twenty years, and he is looking very hard at a cloud. The smallest one has got a wing up, and he has had it up since Tuesday. He is going to ask her why all the writing is standing on its head. It is getting colder, which is funny, and there was a bear just now, and he was white. She says that it is just round the next corner."
ORIGIN = {
    "maker": "the goose who is leading",
    "today": "with a pair of flying goggles on",
    "needs": "a goose's head with goggles, a leather strap and a great beak, a map with south at the top of it and upside down, an old gander in a scarf who is looking at a cloud, a very small goose with a wing up, two lines of geese going away behind, clouds, a church, fields and hedges a long way down",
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


def leader(w):
    w.part = "goggles of the leader"; [disc(w, 0.33 * e, 0.22, ((112, 40, GOLD), (80, 26, W.BLUE), (52, 24, W.BLUE), (26, 24, RUBY)), 518) for e in (-1, 1)]; w.rod([F(-0.12, 0.25) * 530, F(0, 0.27) * 532, F(0.12, 0.25) * 530], 30, 24, 36, GOLD, normal=Z); w.part = "strap of the goggles"; [[w.plate(F(e * (0.60 + 0.065 * i), 0.24 + 0.012 * i) * 508, F(e * (0.60 + 0.065 * i), 0.24), UP, (32, 16, 48), RUBY) for i in range(6)] for e in (-1, 1)]
    d = F(0, -0.24); u = W.unit(np.cross(d, X)); u = u if u[1] > 0 else -u; w.part = "nostril of the leader"; [w.plate(d * 660 + X * 34 * e + u * 74, W.unit(d + u * 0.6), d, (17, 15, 40), RUBY) for e in (-1, 1)]; w.part = "beak of the leader"
    for m in range(9): z = 512 + 34 * m; rx = 176 - 13.5 * m; ry = 104 - 8.6 * m; n_ = max(12, 32 - 2 * m); [w.plate(d * z + X * math.cos(a) * rx + u * (math.sin(a) * ry * (1.0 if math.sin(a) > 0 else 0.7) - 4 * m), W.unit(X * math.cos(a) * ry + u * math.sin(a) * rx + d * 24), d, (2 * math.pi * (rx + ry) / 2 / n_ * 0.92, 18, 31), RUBY if abs(math.sin(a) + 0.12) < 0.13 else GOLD) for a in 2 * math.pi * np.arange(n_) / n_]
    [w.plate(d * 822 + X * 26 * i - u * 34, d, X, (30, 15, 24), GOLD) for i in (-1, 0, 1)]
    w.part = "feather on the leader"; [w.plate(np.array([22.0 * i, 545 - 9 * i * i + 36.0 * j, -30.0 - 40 * abs(i)]), Z, W.unit(UP + X * 0.3 * i), (21, 13, 34), JADE if j else W.BLUE) for i in range(-3, 4) for j in range(3)]; w.part = "cheek of the leader"; [disc(w, 0.62 * e, -0.22, ((50, 15, JADE), (32, 15, JADE)), 508) for e in (-1, 1)]
    w.part = "leader"; shell(w, lambda d: W.BLUE if d[1] > -0.6 else JADE, 25, 482.0, 60)
    c = np.array([0.0, -462.0, 700.0]); n = W.unit(np.array([0, 0.5, 0.87])); u = W.unit(UP - n * n[1]); w.part = "south"; write_(w, "SOUTH", c + n * 20 + u * 22, n, -u, 13, 13, RUBY); w.part = "map"; [w.plate(c + X * 62 * i + u * 60 * j + n * (6 if i % 2 else -6), W.unit(n + X * (0.16 if i % 2 else -0.16)), X, (56, 12, 60), W.BLUE if (i + j) % 2 else JADE) for i in range(-3, 4) for j in (-1, 0, 1)]


def flock(w):
    h = np.array([356.0, -190.0, 660.0]); f = W.unit(np.array([-0.40, 0.36, 0.84])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([-0.36, 0, 0.93])); s0 = np.cross(UP, g0); w.part = "eye of the old gander"; [(w.ring(h + f * 56 + s * 42 * e + u * 26, W.unit(f + s * e * 0.4), 24, 16, 16, 12, W.BLUE), w.plate(h + f * 68 + s * 44 * e + u * 34, W.unit(f + s * e * 0.4), u, (13, 13, 16), RUBY), w.plate(h + f * 62 + s * 42 * e + u * 60, f, s, (12, 14, 46), RUBY)) for e in (-1, 1)]; w.part = "beak of the old gander"; [w.ring(h + f * (74 + 24 * m) - u * (8 + 3 * m), f, 35 - 4 * m, 24, 16, 12 - m, GOLD) for m in range(5)]; w.part = "old gander"; orb(w, h, 64, 31, W.BLUE, 14); [w.ring(h - UP * (76 + 25 * m) - g0 * (14 + 3 * m), UP, 40, 23, 17, 12, W.BLUE) for m in range(2)]
    w.part = "scarf of the old gander"; [w.ring(h - UP * (126 + 24 * m) - g0 * 20, UP, 54 + 8 * m, 23, 24, 15, RUBY if m else GOLD) for m in range(2)]; [w.plate(h - UP * (136 + 5 * i) + s0 * (84 + 38 * i) - g0 * (20 + 20 * i), W.unit(g0 + UP * 0.3 * math.sin(i * 1.4)), s0, (34, 12, 36), GOLD if i % 2 else RUBY) for i in range(5)]; w.part = "old gander"; [w.ring(h - UP * (176 + 28 * m) - g0 * (24 + 8 * m), UP, (78, 100, 114, 116, 104, 78)[m], 26, 22, (17, 21, 23, 24, 21, 17)[m], W.BLUE) for m in range(6)]
    w.part = "wing of the old gander"; [[w.rod([h + s0 * e * (106 + 44 * i) - UP * (190 - 6 * i) + g0 * 20, h + s0 * e * (120 + 50 * i) - UP * (212 + 6 * i) - g0 * (90 + 10 * i), h + s0 * e * (116 + 50 * i) - UP * (246 + 10 * i) - g0 * (200 + 6 * i)], 40, 12, 52, JADE if i % 2 else W.BLUE, normal=UP) for i in range(3)] for e in (-1, 1)]
    h = np.array([-350.0, -275.0, 690.0]); f = W.unit(np.array([0.40, 0.30, 0.86])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the smallest one"; [(w.ring(h + f * 58 + s * 32 * e + u * 20, f, 26, 16, 17, 12, W.BLUE), w.ring(h + f * 68 + s * 31 * e + u * 20, f, 9, 14, 11, 6, RUBY)) for e in (-1, 1)]; w.part = "beak of the smallest one"; [w.ring(h + f * (68 + 20 * m) - u * 16, f, 24 - 5 * m, 20, 14, 9 - m, RUBY) for m in range(3)]; w.part = "smallest one"; orb(w, h, 60, 30, GOLD, 14); [w.ring(h - UP * (74 + 26 * m) - g0 * 6 * m, UP, (58, 78, 90, 90, 74)[m], 24, 19, (15, 18, 20, 20, 17)[m], GOLD) for m in range(5)]; [w.plate(h + u * (70 + 8 * abs(v)) + s * 14 * v, f, W.unit(u + s * 0.5 * v), (8, 9, 36), JADE) for v in (-1, 0, 1)]
    w.part = "wing that is up"; a = h - UP * 104 - s * 84; [w.plate(a - s * (10 + 5 * i) + UP * (12 + 36 * i) + s * 21 * v, f, W.unit(UP + s * 0.2 * v), (20, 12, 35), JADE if i > 4 else GOLD) for i in range(8) for v in (-1, 0, 1)]
    for e in (-1, 1):
        for i in range(4):
            c = np.array([e * (625 + 108 * i), 385.0 - 72 * i, 150.0 - 30 * i]); k = 0.95; g = W.unit(np.array([-e * 0.25, 0.0, 0.97])); q = np.cross(UP, g); w.part = "goose in the line"; [w.ring(c + g * z * k, g, R * k, H * k, 13, max(7, int(R * k / 4)), t) for z, R, H, t in ((-52, 24, 30, W.BLUE), (-20, 38, 32, W.BLUE), (14, 38, 32, JADE if i % 2 else W.BLUE), (46, 26, 28, W.BLUE), (76, 14, 28, W.BLUE), (102, 20, 24, W.BLUE))]; w.plate(c + g * 128 * k, UP, g, (18, 14, 28), GOLD); w.part = "wing in the line"
            [[w.plate(c + q * v * (48 + 36 * j) * k + UP * (18 + 20 * j - 5.5 * j * j) * k * (1 if i % 2 else -0.6) - g * 8 * j, W.unit(UP - q * v * 0.2), g, (33 * k, 9, (62 - 11 * j) * k), (W.BLUE, JADE, RUBY)[j]) for j in range(3)] for v in (-1, 1)]


def below(w):
    r = np.random.default_rng(9); w.part = "cloud"
    for x, y, z in ((850.0, -150.0, 240.0), (-850.0, -170.0, 240.0), (-500.0, 640.0, 170.0), (530.0, 630.0, 120.0), (-600.0, -330.0, 420.0), (610.0, -360.0, 440.0)): [orb(w, np.array([x + 62 * i, y + r.uniform(-14, 24), z + r.uniform(-24, 24)]), R, 24, W.BLUE if i else RUBY, 12) for i, R in ((-1, 40), (0, 56), (1, 42))]
    c = np.array([0.0, GROUND + 30, 860.0]); w.part = "church down there"; [w.plate(c + np.array([26.0 * i, 14 + 28.0 * j, 24.0 * v]), Z, UP, (24, 11, 26), GOLD) for i in range(-1, 3) for j in (0, 1) for v in (-1, 1)]; [w.plate(c + np.array([13.0 + 0 * i, 72.0, 13.0 * v]), W.unit(UP + Z * v), X, (32, 9, 100), RUBY) for i in (0,) for v in (-1, 1)]; [w.ring(c + np.array([-56.0, 14 + 27 * j, 0]), UP, 20, 25, 11, 8, GOLD) for j in range(4)]; [w.ring(c + np.array([-56.0, 122 + 24 * j, 0]), UP, 17 - 7 * j, 22, 9, 6 - j, RUBY) for j in range(2)]
    w.part = "field"; ground(w, lambda m, q: (JADE, GOLD, JADE, W.BLUE, RUBY)[(q // 2 + (m // 2) * 2) % 5])
    w.part = "hill a long way off"; [[w.plate(p + UP * (GROUND + 50 + 64 * j), W.unit(n + UP * 0.6), UP, (96, 14, 62), JADE if (q + j) % 3 else GOLD) for j in range(int(2.6 + 1.7 * math.sin(q * 0.9)))] for q, p, n in back(920.0, 32, 0.90, 2.10)]


def build(w):
    leader(w)
    flock(w)
    below(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "goggles of the leader", "strap of the goggles", "nostril of the leader", "beak of the leader", "feather on the leader", "cheek of the leader", "leader", "south", "map", "eye of the old gander", "beak of the old gander", "scarf of the old gander", "old gander", "wing of the old gander", "eye of the smallest one", "beak of the smallest one", "smallest one", "wing that is up", "goose in the line", "wing in the line", "church down there", "cloud", "hill a long way off", "field")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flock", "membrane": "Geese", "cytoplasm": ("Northbyabit", "streams"), "sky": "Dawn"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Osprey", "element": "Time", "count": 4},
    {"species": "Egret", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
