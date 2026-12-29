"""A nest in the top of a warm mountain, with somebody sitting on it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "hadntthehearttotell"
SEED = 5661
NAME = "It Has Got Her Father's Chin"
DESCRIPTION = "The core is a rock. She has sat on it for a hundred and ten years. She thinks that it kicked on Tuesday. She has knitted it a bonnet, and she reads to it, and she has had the room done yellow. The family know. They have known since the beginning, because you can see where it rolled down from, and there is a seaside sort of shell stuck in the side of it. Grandmother says that it has got her father's chin. The small one asked, once, and he was given a very large bun and taken for a walk. There was to be a talk about it. But then it got to be spring, and the sun came in over the top, and she had one wing round it and she was singing, and they went and put the kettle on."
ORIGIN = {
    "maker": "a rock",
    "today": "which she is quite sure about",
    "needs": "a big round rock with moss, cracks, a stone shell in it and a knitted bonnet with ribbons, a long dragon curled all the way round it with her head on one side, a grandmother dragon with glasses and knitting, a small dragon with a bun, a nest of tree trunks, balls of wool, a mobile of little suns, the rim of the crater and a floor of warm stones",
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


def rock(w):
    w.part = "stone shell in the rock"; d = F(0.30, -0.18); s = W.unit(np.cross(UP, d)); u = np.cross(d, s); [w.plate(d * 516 + (s * math.cos(a) + u * math.sin(a)) * (13 + 6.4 * a), d, W.unit(-s * math.sin(a) + u * math.cos(a) + (s * math.cos(a) + u * math.sin(a)) * 0.2), (9 + 1.9 * a, 21, 13 + 2.0 * a), GOLD) for a in np.arange(0.6, 14.2, 0.42)]
    w.part = "crack in the rock"; [lay(w, P, 13, RUBY, 508) for P in ([(-0.62, 0.22), (-0.50, 0.12), (-0.52, 0.0), (-0.38, -0.08), (-0.36, -0.20)], [(-0.38, -0.08), (-0.26, -0.04), (-0.18, -0.14)], [(0.62, 0.30), (0.52, 0.22), (0.55, 0.10)], [(0.02, -0.50), (0.10, -0.60), (0.04, -0.70)])]; w.part = "moss on the rock"; [disc(w, x, y, ((r, 17, JADE), (r - 18, 17, JADE))[:1 + (r > 32)], 506) for x, y, r in ((-0.12, 0.10, 44), (0.02, 0.04, 26), (-0.66, -0.34, 42), (0.62, -0.46, 40), (-0.30, -0.52, 30), (0.70, 0.02, 24))]
    w.part = "bonnet"
    for m in range(9):
        for q in range(48):
            a = 2 * math.pi * (q + 0.5 * (m % 2)) / 48; e_ = 0.45 + 0.125 * m; d = W.unit(np.array([math.cos(a) * math.cos(e_), math.sin(e_), math.sin(a) * math.cos(e_)])); (w.plate(d * 548, d, W.unit(np.cross(d, UP) + UP * 0.3 * (-1) ** m), (2 * 0 + 41, 14, 548 * math.cos(e_) * 2 * math.pi / 48 * 0.9), RUBY if m % 3 == 0 else W.BLUE) if q % (1 if m < 5 else 2 if m < 7 else 4) == 0 and d[1] < 0.985 else None)
    w.part = "frill of the bonnet"; [w.ring(np.array([math.cos(a) * 520, 222.0, math.sin(a) * 520]), W.unit(np.array([math.cos(a), 0.3, math.sin(a)])), 30, 16, 14, 9, RUBY) for a in 2 * math.pi * np.arange(40) / 40]; w.part = "ribbon"; [w.rod([W.unit(np.array([e * 0.92, 0.36, 0.42])) * 540, W.unit(np.array([e * 0.80, -0.20, 0.62])) * 545, W.unit(np.array([e * 0.42, -0.66, 0.72])) * 545, W.unit(np.array([e * 0.06, -0.80, 0.66])) * 550], 36, 13, 60, RUBY, normal=np.array([e * 0.5, -0.2, 0.8])) for e in (-1, 1)]; w.part = "bow of the ribbon"; b = W.unit(np.array([0, -0.74, 0.68])) * 572; [w.ring(b + X * 52 * e, Z, 38, 22, 18, 11, RUBY) for e in (-1, 1)]
    w.part = "rock"; r = np.random.default_rng(7); [w.plate(d * (484 + 5 * r.random()), W.unit(d + r.normal(size=3) * 0.05), W.unit(np.cross(d, r.normal(size=3))), (62, 19, 62), (W.BLUE, JADE, W.BLUE, W.BLUE)[int(r.integers(4))]) for d in W.fibonacci(560) if d[1] < 0.48]


def tube(w, P, r0, r1, name, belly, k_=1.0):
    n = len(P) - 1; prev = None
    for i in range(n):
        d = P[i + 1] - P[i]; L = np.linalg.norm(d); d = d / L; o = (P[i] + P[i + 1]) / 2; r = r0 + (r1 - r0) * i / n; b = W.unit(np.cross(d, UP + X * 0.02)); t = np.cross(b, d); m = max(6, int(2 * math.pi * r / 44)); w.part = name
        for q in range(m): a = 2 * math.pi * (q + 0.5 * (i % 2)) / m; v = b * math.cos(a) + t * math.sin(a); (w.plate(o + v * r, v, d, (2 * math.pi * r / m - 3, 17, L * 0.95), belly if v[1] < -0.55 else GOLD if i % 6 == 0 else JADE) if np.linalg.norm(o + v * r) > 505 else None)
        if i % 2 == 0 and np.linalg.norm(o + t * (r + 30)) > 510: w.part = "spine of the mother"; w.plate(o + t * (r + 28), b, t, (32, 11, 44), RUBY)


def mother(w):
    P = [np.array([(690 - 0.0 * i) * math.cos(a), -455 + 26 * i / 40.0, (690) * math.sin(a)]) for i, a in enumerate(np.linspace(0.66, 0.66 - 1.86 * math.pi, 58))]; tube(w, P[::-1], 34, 118, "tail of the mother", W.BLUE)
    a0 = 0.66; Q_ = [np.array([690 * math.cos(a0 - 0.12), -340.0, 690 * math.sin(a0 - 0.12)]), np.array([700.0, -210.0, 330.0]), np.array([735.0, -30.0, 240.0]), np.array([745.0, 160.0, 190.0]), np.array([700.0, 330.0, 190.0])]; T = []
    for i in range(4):
        p0, p1, p2, p3 = Q_[max(0, i - 1)], Q_[i], Q_[i + 1], Q_[min(4, i + 2)]
        for t in np.arange(0, 1, 0.25): T.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    T.append(Q_[4]); h = np.array([690.0, 368.0, 250.0]); f = W.unit(np.array([-0.88, -0.24, 0.42])); s = W.unit(np.cross(UP + X * 0.25, f)); u = np.cross(f, s); w.part = "eye of the mother"; [w.plate(h + s * e * 104 + u * (44 - 2.2 * q * q) + f * (26 + 17 * q), W.unit(s * e), W.unit(f - u * 0.26 * q), (15, 15, 18), RUBY) for e in (-1, 1) for q in (-2, -1, 0, 1, 2)]; w.part = "smile of the mother"; [w.plate(h + s * e * 74 - u * (52 - 1.0 * q * q) + f * (112 + 17 * q), W.unit(s * e), W.unit(f + u * 0.12 * q), (11, 14, 18), RUBY) for e in (-1, 1) for q in range(-3, 4)]
    w.part = "snout of the mother"; [w.ring(h + f * (96 + 31 * m) - u * 26, f, (82, 74, 66, 60, 36)[m], 29, 26, (18, 17, 15, 14, 9)[m], W.BLUE if m % 2 else GOLD) for m in range(5)]; w.part = "horn of the mother"; [w.ring(h + u * (104 + 34 * m) + s * e * (52 + 8 * m) - f * (24 + 16 * m), W.unit(u + s * 0.3 * e - f * 0.4), 27 - 6 * m, 32, 14, 9 - m, GOLD) for e in (-1, 1) for m in range(3)]; w.part = "head of the mother"; orb(w, h, 106, 54, JADE, 17)
    tube(w, T, 108, 74, "neck of the mother", W.BLUE)


def small_dragon(w, h, look_, k, skin, nm, shut):
    f = W.unit(np.array(look_)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the " + nm; [(w.ring(h + (f * 66 + s * 35 * e + u * 26) * k, f, 22 * k, 16, 16, 11, W.BLUE), w.plate(h + (f * 73 + s * 34 * e + u * 26) * k, f, u, (11, 13, 20), RUBY)) for e in (-1, 1)]; w.part = "snout of the " + nm; [w.ring(h + (f * (66 + 19 * m) - u * 22) * k, f, (46, 42, 27)[m] * k, 19 * k, 21, (15, 13, 9)[m], W.BLUE if m == 0 else skin) for m in range(3)]; [w.plate(h + (f * 114 + s * 14 * e - u * 12) * k, f, u, (11, 11, 13), RUBY) for e in (-1, 1)]; [w.plate(h + (f * (84 - 1.4 * q * q) + s * 13 * q - u * (62 - 1.6 * q * q)) * k, f, W.unit(s + u * 0.2 * q), (9, 12, 15), RUBY) for q in range(-3, 4)]
    w.part = "horn of the " + nm; [w.ring(h + (u * (62 + 20 * m) + s * e * (38 + 7 * m)) * k, W.unit(u + s * 0.35 * e), (17 - 5 * m) * k, 18 * k, 11, 7 - m, GOLD) for e in (-1, 1) for m in range(3)]; w.part = nm; orb(w, h, 64 * k, 36, skin, 15); [w.ring(h - UP * (76 + 28 * m) * k - g0 * 6 * m, UP, (50, 62, 74, 84, 92, 96, 94, 84)[m] * k, 26 * k, 18, (12, 14, 16, 18, 20, 21, 20, 18)[m], skin if m % 3 else W.BLUE) for m in range(8)]
    w.part = "wing of the " + nm; [[w.plate(h - UP * 120 * k - g0 * 70 + W.unit(s * e * math.cos(v) + UP * math.sin(v)) * (84 + 38 * j) * k, W.unit(g0 + s * -0.3 * e), W.unit(s * e * math.cos(v) + UP * math.sin(v)), ((15 + 9 * j) * k, 10, 35 * k), RUBY if j == 3 else GOLD if skin != GOLD else JADE) for j in range(4)] for v in (-0.35, -0.02, 0.31, 0.64) for e in (-1, 1)]
    return f, s, u, g0


def family(w):
    h = np.array([-356.0, -200.0, 652.0]); f, s, u, g0 = small_dragon(w, h, (0.38, 0.24, 0.89), 1.2, RUBY, "grandmother", 0); w.part = "glasses of the grandmother"; [w.ring(h + f * 98 + s * 42 * e + u * 31, f, 38, 9, 9, 15, GOLD) for e in (-1, 1)]; w.plate(h + f * 100 + u * 31, f, s, (9, 9, 14), GOLD); g1 = arm(w, h, s, 1, f, 1.35, (100, -118, 26), (52, -150, 116), RUBY); g2 = arm(w, h, s, -1, f, 1.35, (100, -118, 26), (52, -150, 116), RUBY); w.part = "knitting needle"; [w.rod([g - UP * 26 - s * 14 * v, g + UP * 112 - s * 52 * v], 9, 9, 44, W.BLUE, normal=f) for g, v in ((g1, 1), (g2, -1))]; c = (g1 + g2) / 2 + g0 * 16; w.part = "knitting"; [w.plate(c + s * (21 * i) - UP * (6 + 22 * j) + g0 * 5 * math.sin(i + j), g0, UP, (19, 9, 20), W.BLUE if j % 2 else GOLD) for i in range(-2, 3) for j in range(6)]
    h = np.array([356.0, -270.0, 660.0]); f, s, u, g0 = small_dragon(w, h, (-0.36, 0.38, 0.85), 1.02, GOLD, "small one", 0); g1 = arm(w, h, s, 1, f, 1.15, (94, -112, 26), (30, -110, 122), GOLD); g2 = arm(w, h, s, -1, f, 1.15, (94, -112, 26), (30, -110, 122), GOLD); c = (g1 + g2) / 2 + UP * 18 + g0 * 10; w.part = "very large bun"; [w.ring(c + UP * (-16 + 20 * m), UP, (42, 50, 42, 22)[m], 19, 24, (12, 14, 12, 8)[m], RUBY if m == 2 else W.BLUE) for m in range(4)]


def nest(w):
    r = np.random.default_rng(9); w.part = "trunk of the nest"
    for q in range(66): a = 2 * math.pi * q / 66 + r.uniform(-0.05, 0.05); R = r.uniform(790, 860); t = np.array([-math.sin(a), 0, math.cos(a)]); o = np.array([R * math.cos(a), r.uniform(-560, -400), R * math.sin(a)]); d = W.unit(t + UP * r.uniform(-0.28, 0.28)); (w.rod([o - d * 88, o + d * 88], 27, 27, 58, (GOLD, RUBY, W.BLUE)[q % 3], normal=UP) if not (abs(o[0]) < 560 and o[2] > 0) and np.linalg.norm(o) < 985 else None)
    w.part = "ball of wool"
    for q, (x, z, R) in enumerate(((-120, 770, 44), (0, 840, 36), (110, 760, 40))): c = np.array([float(x), GROUND + 22 + R, float(z)]); [w.ring(c, n, R - 5 * i, 10, 9, int(R / 3.6), (RUBY, W.BLUE, GOLD)[q]) for i, n in enumerate((UP, X, Z, W.unit(X + UP + Z)))]
    c = np.array([-690.0, 360.0, 250.0]); w.part = "mobile"; w.rod([c + UP * 120, c + UP * 260], 7, 7, 40, W.BLUE, normal=Z); w.rod([c + UP * 110 - X * 130, c + UP * 110 + X * 130], 11, 11, 44, GOLD, normal=Z)
    for x, y in ((-125, 20), (-42, -30), (42, 14), (125, -40)): o = c + np.array([float(x), float(y), 0]); w.rod([o + UP * 40, c + X * x + UP * 100], 5, 5, 30, W.BLUE, normal=Z); w.ring(o, Z, 17, 13, 15, 8, GOLD); [w.plate(o + np.array([math.cos(a), math.sin(a), 0]) * 34, Z, np.array([math.cos(a), math.sin(a), 0]), (8, 9, 16), GOLD) for a in 2 * math.pi * np.arange(8) / 8]
    for q, p, n in back(905.0, 24, 0.90, 2.10):
        s = np.cross(UP, n); H = 5 + int(2.4 * abs(math.sin(q * 1.7))); w.part = "rim of the crater"; [w.plate(p * (1 - 0.02 * j) + UP * (-330 + 84 * j), W.unit(n + UP * 0.15 * math.sin(q + j)), W.unit(UP + s * 0.2 * math.sin(q * 2 + j)), (104, 24, 80), RUBY if (q + j) % 3 else W.BLUE) for j in range(H)]
        if q % 4 == 2: w.part = "glow in the rim"; [w.plate(p * 0.965 + UP * (-250 + 70 * j) + s * 12 * (-1) ** j, n, W.unit(UP + s * 0.35 * (-1) ** j), (14, 10, 66), GOLD) for j in range(H - 1)]
    w.part = "warm stone"; ground(w, lambda m, q: GOLD if (q * 3 + m) % 5 == 0 else RUBY if (q + m) % 2 else W.BLUE)


def build(w):
    rock(w)
    mother(w)
    family(w)
    nest(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "stone shell in the rock", "crack in the rock", "moss on the rock", "bow of the ribbon", "ribbon", "bonnet", "frill of the bonnet", "rock", "eye of the mother", "smile of the mother", "snout of the mother", "horn of the mother", "head of the mother", "neck of the mother", "tail of the mother", "spine of the mother", "glasses of the grandmother", "eye of the grandmother", "snout of the grandmother", "horn of the grandmother", "knitting", "knitting needle", "grandmother", "wing of the grandmother", "eye of the small one", "snout of the small one", "horn of the small one", "very large bun", "small one", "wing of the small one", "ball of wool", "mobile", "trunk of the nest", "glow in the rim", "rim of the crater", "warm stone")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Clutch", "membrane": "Flames", "cytoplasm": ("Burr", "layers"), "sky": "Whichnumber"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Lycosa", "element": "Space", "count": 3},
]
HIVES = []
