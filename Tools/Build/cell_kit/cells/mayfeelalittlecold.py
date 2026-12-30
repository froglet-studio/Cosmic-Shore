"""A dentist's, up where the trees stop, with the big chair wound right down."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "mayfeelalittlecold"
SEED = 5662
NAME = "This May Take Ten Thousand Years"
DESCRIPTION = "The core is a mountain. He has not been since the ice. He was told that he ought to come every six thousand years, and he has been putting it off, and now there is a draught. The dentist goes in on foot. She has a helmet with a lamp on it and a good pair of boots, and she calls out the numbers, and it takes a while for them to come back. There are bats in the upper left. He has been grinding. She says that she can put a cap on that, and he says that he has got one, and that is as near as a mountain gets. The next three are in the waiting room. They have brought their own weather. Nobody is reading the magazine, and there is one of them at the back who has gone very quiet and is hoping that they will think he is a hill."
ORIGIN = {
    "maker": "a mountain",
    "today": "who has got his mouth open",
    "needs": "a mountain with a snowy peak, craggy eyebrows and a wide open cave of a mouth with stone teeth above and below, a dentist in a helmet with a lamp and a mirror on a stick, a marmot nurse in a cap with a tray, a big lamp on a jointed arm, three smaller mountains with worried faces, bats, a glass and a basin, pine trees, a bib on a chain and a floor of slabs",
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


def mountain(w):
    w.part = "eye of the mountain"; [disc(w, 0.32 * e, 0.32, ((60, 26, W.BLUE), (35, 25, JADE), (13, 24, RUBY)), 514) for e in (-1, 1)]; w.part = "crag for an eyebrow"; [w.plate(F(e * (0.15 + 0.082 * t), 0.525 - 0.022 * t + 0.016 * (t % 2)) * (524 + 8 * (t % 2)), F(0.32 * e, 0.5), W.unit(X * e - UP * 0.35), (34, 34, 37), RUBY if t % 2 else W.BLUE) for t in range(5) for e in (-1, 1)]; w.part = "nose of the mountain"; [w.plate(F(x, y) * R, F(x, y), W.unit(UP + X * v), b, RUBY) for x, y, R, v, b in ((0, 0.20, 530, 0, (52, 34, 60)), (-0.06, 0.09, 536, 0.1, (50, 40, 48)), (0.06, 0.09, 536, -0.1, (50, 40, 48)))]
    d = F(0, -0.33); s = X; u = np.cross(d, s); u = W.unit(u); w.part = "lip of the cave"
    for m, (rx, ry, z, t) in enumerate(((252, 172, 520, RUBY), (226, 146, 548, W.BLUE))): n = 38 - 4 * m; [w.plate(d * z + s * math.cos(a) * rx + u * math.sin(a) * ry, W.unit(d + (s * math.cos(a) + u * math.sin(a)) * 0.35), W.unit(-s * math.sin(a) * rx + u * math.cos(a) * ry), (36, 30, 2 * math.pi * 205 / n * 0.95), JADE if m == 0 else RUBY) for q, a in enumerate(2 * math.pi * np.arange(n) / n)]
    w.part = "stone tooth"
    for e in (-1, 1):
        for i in range(-4, 5):
            x = 41 * i; y = 0.90 * 146 * math.sqrt(max(0, 1 - (x / 215) ** 2)); L = 3 if (i + (e > 0)) % 2 else 2
            for m in range(L): w.ring(d * 566 + s * x + u * e * (y - 12 - 27 * m), u, max(7, 17 - 4.6 * m), 26, 15, max(5, 7 - m), W.BLUE)
    w.part = "dark of the cave"; [w.plate(d * 512 + s * x + u * y, d, u, (43, 12, 43), RUBY) for x in range(-184, 185, 46) for y in range(-138, 139, 46) if (x / 222) ** 2 + (y / 145) ** 2 < 0.85]
    w.part = "peak of the mountain"; r = np.random.default_rng(3)
    for m in range(8): R = (410, 348, 288, 230, 174, 120, 70, 28)[m]; y = 306 + 66 * m; n = max(5, int(2 * math.pi * R / 66)); [w.plate(np.array([R * math.cos(a) + 5 * m, y + 12 * r.random(), R * math.sin(a)]), W.unit(np.array([math.cos(a), 0.8, math.sin(a)]) + r.normal(size=3) * 0.10), W.unit(UP - np.array([math.cos(a), 0, math.sin(a)]) * 0.8), (2 * math.pi * R / n * 0.96, 24, 80), W.BLUE if m > 3 or (m == 3 and q % 2) else GOLD if (q + m) % 3 else RUBY) for q, a in enumerate(2 * math.pi * np.arange(n) / n) if math.hypot(R, y) > 500]
    w.part = "mountain"; [w.plate(d_ * (484 + 6 * r.random()), W.unit(d_ + r.normal(size=3) * 0.07), W.unit(np.cross(d_, r.normal(size=3))), (62, 20, 62), (GOLD, GOLD, GOLD, RUBY)[int(r.integers(4))]) for d_ in W.fibonacci(620) if d_[1] < 0.62 and not (d_[2] > 0 and np.linalg.norm(d_ * 484 - d * 484) < 150)]


def people(w):
    k = 1.42; h = np.array([-358.0, -190.0, 655.0]); f, s, u = look(w, h, (0.38, 0.22, 0.90), k, GOLD, JADE, "o"); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "lamp on the helmet"; [w.ring(h + (u * 58 + f * (62 + 9 * m)) * k, f, 19 - 9 * m, 17, 15, 9 - 3 * m, W.BLUE if m else GOLD) for m in range(2)]; w.part = "helmet"; [w.ring(h + u * (40 + 18 * m) * k, u, (68, 60, 50, 28)[m] * k, 18 if m == 0 else 25, 27 if m == 0 else 19 if m < 3 else 36, (20, 18, 16, 9)[m], RUBY) for m in range(4)]; w.part = "plait of the dentist"; [w.ring(h + (s * 62 - u * (20 + 24 * m) + f * 4) * k, W.unit(UP + s * 0.4 * (-1) ** m), 18, 29, 16, 8, W.BLUE) for m in range(5)]
    w.part = "button of the dentist"; [w.ring(h - UP * (146 + 46 * m) + g0 * (114 + 6 * m) + s * 34, g0, 10, 10, 10, 7, JADE) for m in range(4)]; w.part = "dentist"; coat(w, h, k, 6, W.BLUE, (42, 60, 70, 76, 84, 92), JADE); arm(w, h, s, 1, f, k, (112, -126, 22), (84, -186, 100), W.BLUE); g = arm(w, h, s, -1, f, k, (114, -90, 28), (100, -18, 90), W.BLUE); w.part = "mirror on a stick"; e_ = W.unit(UP + s * 0.35); w.rod([g - e_ * 16, g + e_ * 110], 12, 12, 40, GOLD, normal=f); [w.ring(g + e_ * 146, f, r_, 13, b, n, t) for r_, b, n, t in ((40, 13, 15, GOLD), (17, 28, 9, W.BLUE))]
    h = np.array([356.0, -215.0, 655.0]); f = W.unit(np.array([-0.36, 0.24, 0.90])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the nurse"; [(w.ring(h + f * 78 + s * 36 * e + u * 22, f, 20, 15, 16, 10, W.BLUE), w.plate(h + f * 87 + s * 35 * e + u * 22, f, u, (13, 12, 17), RUBY)) for e in (-1, 1)]; w.part = "snout of the nurse"; [w.ring(h + f * (76 + 18 * m) - u * 24, f, (42, 34, 16)[m], 18, 22, (14, 12, 7)[m], W.BLUE) for m in range(3)]; w.plate(h + f * 122 - u * 10, f, s, (18, 14, 26), RUBY); [w.plate(h + f * 104 + s * 10 * e - u * 58, f, UP, (17, 10, 30), W.BLUE) for e in (-1, 1)]; w.part = "ear of the nurse"; [w.ring(h + s * 74 * e + u * 40, W.unit(f + s * 0.4 * e), 20, 16, 16, 9, GOLD) for e in (-1, 1)]; w.part = "cap of the nurse"; [w.plate(h + u * (88 + 18 * j) + f * 22 + s * 27 * i, W.unit(f + u * 0.2), s, (34, 12, 25), W.BLUE if j == 0 or i else RUBY) for j in (0, 2) for i in (-1, 0, 1)]
    w.part = "nurse"; orb(w, h, 74, 36, GOLD, 15); coat(w, h, k, 6, RUBY, (46, 68, 80, 88, 92, 92), W.BLUE); g1 = arm(w, h, s, 1, f, k, (112, -130, 24), (62, -140, 116), RUBY); g2 = arm(w, h, s, -1, f, k, (112, -130, 24), (62, -140, 116), RUBY); c = (g1 + g2) / 2 + UP * 26 + g0 * 22; w.part = "tray"; [w.plate(c + s * 42 * i + g0 * 38 * j, UP, s, (36, 9, 40), W.BLUE) for i in range(-2, 3) for j in (-0.5, 0.5)]; w.part = "hammer and chisel"; w.rod([c + UP * 14 - s * 70, c + UP * 14 + s * 4], 11, 11, 36, GOLD, normal=UP); w.plate(c + UP * 18 - s * 76, UP, g0, (24, 22, 52), JADE); w.rod([c + UP * 14 + s * 30, c + UP * 14 + s * 84 + g0 * 12], 14, 11, 28, JADE, normal=UP); w.part = "glass of pink water"; [w.ring(c + UP * (18 + 21 * m) + g0 * 24 + s * 10, UP, 15, 20, 8, 7, RUBY if m == 0 else JADE) for m in range(2)]


def surgery(w):
    c = np.array([640.0, 430.0, 300.0]); w.part = "big lamp"; n = W.unit(np.array([-0.55, -0.45, 0.70])); [w.ring(c - n * (22 * m), n, (96, 84, 58, 26)[m], 24, (17, 24, 28, 24)[m], (24, 21, 15, 8)[m], W.BLUE if m == 0 else JADE) for m in range(4)]; w.ring(c + n * 6, n, 34, 15, 34, 12, GOLD); w.part = "arm of the lamp"; w.rod([c - n * 90, np.array([800.0, 560.0, 60.0]), np.array([840.0, 200.0, -60.0]), np.array([800.0, -560.0, -60.0])], 24, 24, 58, W.BLUE, normal=Z); w.ring(np.array([800.0, 560.0, 60.0]), Z, 27, 34, 20, 9, GOLD)
    for q, (x, z, R, t) in enumerate(((-760, -60, 105, RUBY), (-620, -430, 120, JADE), (690, -300, 125, RUBY))):
        o = np.array([float(x), -330.0, float(z)]); f = W.unit(np.array([-x * 0.35, 0.15, 700.0 - z * 0.3])); s = W.unit(np.cross(UP, f)); w.part = "face of the next mountain"; [(w.ring(o + UP * 130 + s * 34 * e + f * (R * 0.92), f, 19, 15, 15, 10, W.BLUE), w.plate(o + UP * 130 + s * 34 * e + f * (R * 0.92 + 9), f, UP, (11, 11, 13), RUBY if t != RUBY else JADE)) for e in (-1, 1)]; [w.plate(o + UP * (66 - 1.5 * v * v) + s * 13 * v + f * (R * 1.17), f, W.unit(s - UP * 0.2 * v), (9, 11, 14), GOLD) for v in range(-3, 4)]; w.part = "next mountain"
        for m in range(10): r_ = R * (1.55 - 0.155 * m); n_ = max(5, int(2 * math.pi * r_ / 52)); [w.plate(o + UP * (-235 + 62 * m) + np.array([math.cos(a), 0, math.sin(a)]) * r_, W.unit(np.array([math.cos(a), 0.4, math.sin(a)])), UP, (2 * math.pi * r_ / n_ * 0.95, 18, 59), W.BLUE if m > 6 or (m == 6 and i % 2) else t) for i, a in enumerate(2 * math.pi * np.arange(n_) / n_)]
        w.part = "little cloud"; [w.ring(o + UP * (430 + 9 * abs(i)) + s * 40 * i, UP, 27 - 4 * abs(i), 24, 23, 8, W.BLUE) for i in (-1, 0, 1)]
    w.part = "bat"
    for q, (x, y, z) in enumerate(((-520, 420, 430), (-640, 520, 300), (-430, 560, 380), (-760, 400, 180), (470, 590, 200))): o = np.array([float(x), float(y), float(z)]); w.plate(o, Z, UP, (18, 17, 30), RUBY); [w.plate(o + X * e * (24 + 26 * i) + UP * (12 - 9 * i * i), Z, W.unit(X * e + UP * (0.5 - 0.7 * i)), (24 - 5 * i, 8, 26), JADE if i else RUBY) for e in (-1, 1) for i in (0, 1, 2)]
    w.part = "bib"; [w.plate(np.array([56.0 * i, -505.0 - 34 * j, 500.0 + 56 * j]), W.unit(UP + Z * 0.7), X, (56, 10, 53), W.BLUE if (i + j) % 2 else JADE) for i in range(-3, 4) for j in range(3)]; w.part = "chain of the bib"; [w.ring(np.array([e * (205 + 26 * i), -468.0 + 26 * i, 482.0 - 13 * i]), W.unit(X * e + Z * (i % 2)), 11, 9, 9, 7, GOLD) for e in (-1, 1) for i in range(8)]
    w.part = "basin"; c = np.array([0.0, -530.0, 790.0]); [w.ring(c + UP * (-14 + 21 * m), UP, (34, 58, 76)[m], 20, 17, (11, 16, 20)[m], W.BLUE) for m in range(3)]; w.rod([c + X * 78 + UP * 20, c + X * 80 + UP * 96, c + X * 24 + UP * 104], 13, 13, 36, GOLD, normal=Z)
    w.part = "pine tree"
    for q, p, n in back(905.0, 26, 0.93, 2.07): H = 2 + (q * 5) % 3; [w.ring(p + UP * (GROUND + 60 + 46 * m), UP, max(12, 52 - 15 * m), 38, 20, max(6, 12 - 3 * m), JADE if q % 3 else W.BLUE) for m in range(H)]
    w.part = "slab of the floor"; ground(w, lambda m, q: W.BLUE if (q + m) % 3 == 0 else GOLD if (q * 3 + m) % 8 == 0 else RUBY)


def build(w):
    mountain(w)
    people(w)
    surgery(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the mountain", "crag for an eyebrow", "nose of the mountain", "stone tooth", "lip of the cave", "dark of the cave", "peak of the mountain", "mountain", "lamp on the helmet", "helmet", "plait of the dentist", "mirror on a stick", "button of the dentist", "dentist", "eye of the nurse", "snout of the nurse", "ear of the nurse", "cap of the nurse", "hammer and chisel", "glass of pink water", "tray", "nurse", "big lamp", "arm of the lamp", "face of the next mountain", "next mountain", "little cloud", "bat", "bib", "chain of the bib", "basin", "pine tree", "slab of the floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Pumice", "membrane": "Makeawish", "cytoplasm": ("Tooth", "clumps"), "sky": "Nearlythrough"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Osprey", "element": "Mass", "count": 4},
    {"species": "Egret", "element": "Time", "count": 4},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
