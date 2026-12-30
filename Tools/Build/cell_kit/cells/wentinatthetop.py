"""The inside of a sand dune, about a second after the lightning."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "wentinatthetop"
SEED = 5679
NAME = "It Went In at the Top and Did Not Come Out"
DESCRIPTION = "The core is where it stopped. It came down out of a black sky at four in the afternoon and went into the top of the dune, and it was hotter than the sun for less time than it takes to blink. All the sand that it touched has run together and gone to glass. It has made a root of it, hollow all the way down, with branches, and little branches on the branches, and rough on the outside and smooth as a bottle within. The sand has not moved. You can still see how the wind laid it down, one afternoon on top of another. The beetle has been here for years and has never had a hall before. He has swept it. The scorpion next door has been round to ask if they could have a quieter one next time, and the gecko is putting in for the top flat, for the light."
ORIGIN = {
    "maker": "the place where the lightning stopped",
    "today": "still too hot to touch",
    "needs": "a ball of cracked glass, a thick glass trunk going up to the top of the dune, hollow glass branches with smaller branches on them, layers of sand laid by the wind, a beetle with a broom and a doormat, a scorpion in a dressing gown with a candle, a gecko on the glass, grains of sand and the glow",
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


def glass(w):
    rng = np.random.default_rng(23); w.part = "crack in the hot glass"
    for a0 in np.linspace(0, 2 * math.pi, 9, endpoint=False):
        x, y = 0.10 * math.cos(a0), 0.10 * math.sin(a0); a = a0; P = [(x, y)]
        for _ in range(5): a = a0 + rng.uniform(-0.8, 0.8); x += 0.15 * math.cos(a); y += 0.15 * math.sin(a); P.append((x, y))
        P = [p for p in P if p[0] ** 2 + p[1] ** 2 < 0.86]; lay(w, P, 20, GOLD, 512)
    w.part = "eye of the strike"; d = F(0, 0); [w.ring(d * (514 + 7 * m), d, 84 - 30 * m, 26, 24, 22 - 7 * m, (RUBY, GOLD, W.BLUE)[m]) for m in range(3)]; w.part = "ball of glass"; shell(w, lambda d: W.BLUE if rng.random() < 0.62 else JADE if rng.random() < 0.7 else RUBY, 25, 482.0, 60)
    w.part = "trunk of glass"; P = [np.array([0.0, 500.0, 0.0])]
    for i in range(8): P.append(P[-1] + np.array([(-34, 48, -52, 60, -40, 44, -50, 36)[i], 62.0, (10, -14, 16, -10, 12, -8, 6, 0)[i]]))
    for i in range(len(P) - 1): d = W.unit(P[i + 1] - P[i]); [w.ring(P[i] + (P[i + 1] - P[i]) * t, d, 104 - 5 * i, 34, 24, 18, (W.BLUE, RUBY)[int(t > 0.5)]) for t in (0.25, 0.75)]; [w.plate(P[i] + (P[i + 1] - P[i]) * 0.5 + W.unit(np.cross(d, Z)) * v * 128, W.unit(np.cross(d, Z)) * v, d, (40, 22, 26), GOLD) for v in (-1, 1)]
    def branch(p, d, R, L, depth):
        n = max(2, int(L / 46)); s = p.copy()
        for i in range(n):
            d = W.unit(d + rng.normal(0, 0.16, 3)); q = s + d * L / n
            if np.linalg.norm(q) > 1005 or np.linalg.norm(q) < 520: return
            w.part = "branch of glass" if depth < 2 else "small branch"; w.ring((s + q) / 2, d, max(9, R * (1 - 0.22 * i / n)), L / n * 0.93, max(9, R * 0.30), max(6, int(R / 4.6)), GOLD if depth == 3 else (W.BLUE, JADE, RUBY)[(i + depth) % 3 if depth else (0 if i % 2 else 2)]); s = q
        if depth < 3:
            for k in range(3 if depth < 2 else 2): a = rng.uniform(0, 2 * math.pi); e1 = W.unit(np.cross(d, np.array([0.3, 0.5, 0.8]))); e2 = np.cross(d, e1); branch(s.copy(), W.unit(d + (e1 * math.cos(a + 2.1 * k) + e2 * math.sin(a + 2.1 * k)) * 0.72), R * 0.68, L * 0.80, depth + 1)
    for d, z in ((( 1.0, 0.15, 0.10), 0), ((-1.0, 0.22, 0.12), 0), ((0.75, 0.72, 0.05), 0), ((-0.78, 0.70, 0.02), 0), ((0.72, -0.62, 0.35), 0), ((-0.74, -0.60, 0.36), 0), ((0.12, -0.80, 0.62), 0), ((0.9, -0.2, 0.45), 0), ((-0.9, -0.18, 0.45), 0)): d = W.unit(np.array(d)); branch(d * 522, d, 52, 210, 0)


def neighbours(w):
    h = np.array([356.0, -236.0, 668.0]); f = W.unit(np.array([-0.36, 0.26, 0.89])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the beetle"; [(w.ring(h + f * 58 + s * 36 * e + u * 20, f, 25, 16, 17, 12, W.BLUE), w.ring(h + f * 66 + s * 35 * e + u * 20, f, 9, 14, 11, 6, RUBY)) for e in (-1, 1)]; w.part = "feeler of the beetle"; [w.rod([h + u * 56 + s * 26 * e, h + u * 108 + s * 60 * e, h + u * 122 + s * 116 * e], 13, 13, 32, GOLD, normal=f) for e in (-1, 1)]; w.part = "smile of the beetle"; [w.plate(h + f * 62 + s * 13 * q - u * (28 - 2.2 * q * q), f, W.unit(s + u * 0.3 * q), (10, 12, 14), RUBY) for q in range(-2, 3)]; w.part = "beetle"; orb(w, h, 60, 29, JADE, 14); [w.ring(h - UP * (84 + 31 * m) - g0 * 12, UP, (76, 100, 112, 114, 104, 80)[m], 28, 24, (16, 20, 22, 23, 21, 16)[m], JADE if m != 1 else GOLD) for m in range(6)]
    w.part = "broom"; a = h - UP * 150 + g0 * 130 + s * 60; w.rod([a + UP * 150 + s * 20, a - UP * 120 - s * 14], 14, 14, 50, GOLD, normal=g0); [w.plate(a - UP * (146 + 0 * v) - s * (17 - 15 * v), g0, W.unit(-UP + s * 0.14 * v), (13, 24, 54), RUBY if v % 2 else GOLD) for v in range(-3, 4)]; w.part = "arm of the beetle"; [w.rod([h - UP * 122 + s * e * 124 + g0 * 20, h - UP * 150 + s * e * 134 + g0 * 90, a + UP * (30 if e > 0 else -20) + g0 * 24], 22, 22, 38, JADE, normal=UP) for e in (-1, 1)]; w.part = "doormat"; [w.plate(np.array([52.0 * i, GROUND + 34, 760.0 + 40 * j]), UP, X, (36, 11, 48), RUBY if (i + j) % 2 else GOLD) for i in range(-2, 3) for j in range(3)]
    h = np.array([-350.0, -236.0, 668.0]); f = W.unit(np.array([0.36, 0.26, 0.89])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "cross eye of the scorpion"; [(w.ring(h + f * 58 + s * 32 * e + u * 16, f, 23, 16, 17, 11, W.BLUE), w.plate(h + f * 68 + s * 30 * e + u * 12, f, u, (13, 13, 14), JADE), w.plate(h + f * 72 + s * 34 * e + u * 42, f, W.unit(s * e + u * 0.5), (13, 13, 46), JADE)) for e in (-1, 1)]; w.part = "mouth of the scorpion"; [w.plate(h + f * 62 + s * 13 * q - u * (32 + 0 * q), f, s, (10, 12, 12), JADE) for q in (-1, 0, 1)]
    w.part = "tail of the scorpion"; P = [h - g0 * (110 + 14 * i - 5.2 * i * i) - UP * 90 + UP * (48 * i - 1.5 * i * i) - s * (70 + 0 * i) for i in range(8)]; [w.ring(p, W.unit(P[min(i + 1, 7)] - P[max(i - 1, 0)]), 36 - 2 * i, 42, 18, 11 - i // 3, RUBY if i % 2 else GOLD) for i, p in enumerate(P)]; [w.ring(P[7] + g0 * (30 + 22 * m) - UP * 9 * m, W.unit(g0 - UP * 0.4 * m), 22 - 7 * m, 21, 13, 8 - 2 * m, W.BLUE) for m in range(3)]; w.part = "scorpion"; orb(w, h, 60, 29, RUBY, 14); w.part = "dressing gown"; coat(w, h, 1.36, 6, RUBY, (42, 64, 76, 82, 90, 100), W.BLUE); g1 = arm(w, h, s, 1, f, 1.36, (118, -122, 26), (78, -104, 100), RUBY); arm(w, h, s, -1, f, 1.36, (118, -122, 26), (60, -150, 100), RUBY); w.part = "candle"; c = g1 + UP * 16 + g0 * 20; w.ring(c, UP, 34, 10, 22, 12, GOLD); w.rod([c + UP * 6, c + UP * 64], 20, 20, 28, W.BLUE, normal=g0); [w.plate(c + UP * (80 + 18 * m), g0, UP, (17 - 6 * m, 15 - 5 * m, 17), GOLD) for m in range(2)]
    c = np.array([-520.0, 380.0, 300.0]); d = W.unit(np.array([0.35, 0.93, -0.1])); n = W.unit(np.array([-0.35, 0.15, 0.92])); q = W.unit(np.cross(d, n)); w.part = "gecko"; [w.ring(c + d * z, d, R, 28, 13, max(7, int(R / 3.6)), JADE if i % 2 else GOLD) for i, (z, R) in enumerate(((-150, 9), (-121, 13), (-92, 18), (-62, 27), (-32, 34), (-2, 36), (28, 32), (56, 24)))]; orb(w, c + d * 96, 36, 19, JADE, 11); w.part = "eye of the gecko"; [w.ring(c + d * 110 + n * 38 + q * 27 * e, W.unit(n + q * 0.6 * e), 14, 13, 13, 8, W.BLUE) for e in (-1, 1)]; w.part = "foot of the gecko"; [(w.rod([c + d * z + q * e * 32, c + d * (z + 24) + q * e * 76], 14, 14, 30, JADE, normal=n), [w.plate(c + d * (z + 32 + 14 * v) + q * e * (96 - 5 * abs(v)), n, W.unit(q * e + d * 0.6 * v), (9, 10, 24), GOLD) for v in (-1, 0, 1)]) for z in (-60, 40) for e in (-1, 1)]


def dune(w):
    w.part = "layer of sand"
    for q, p, n in back(935.0, 46, 0.86, 2.14):
        s = np.cross(UP, n)
        for j in range(15):
            slope = 0.36 if (j // 4) % 2 else -0.22; y = -470 + 70 * j + 26 * math.sin(q * 0.33 + (j // 4) * 1.9); c = W.unit(p) * (935 - 0.10 * abs(y)) + UP * y; r = np.linalg.norm(c); c = c * min(1, 1005 / r)
            if y > 760 or np.linalg.norm(c) < 700: continue
            w.plate(c, n, W.unit(s + UP * slope * (1 if (j // 4) % 2 else -1)), (30 + 16 * ((q * 3 + j) % 3 == 0), 12, 112), (GOLD, W.BLUE, GOLD, JADE, RUBY)[(j + (q // 9)) % 5])
    w.part = "ripple of sand"
    for m in range(9): R = 505 + 58 * m; n_ = int(2 * math.pi * R / 92); [w.plate(np.array([R * math.cos(a), GROUND + 14 * math.sin(3 * a + 1.1 * m), R * math.sin(a)]), W.unit(UP + 0.30 * np.array([math.cos(a), 0, math.sin(a)]) * (1 if m % 2 else -1)), np.array([-math.sin(a), 0, math.cos(a)]), (50, 14, 86), (GOLD, JADE, W.BLUE)[(m + (q // 5)) % 3]) for q, a in enumerate(2 * math.pi * (np.arange(n_) + 0.5 * (m % 2)) / n_) if math.hypot(R, GROUND) < 1080]


def build(w):
    glass(w)
    neighbours(w)
    dune(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "crack in the hot glass", "eye of the strike", "ball of glass", "trunk of glass", "eye of the beetle", "feeler of the beetle", "smile of the beetle", "broom", "beetle", "arm of the beetle", "doormat", "cross eye of the scorpion", "mouth of the scorpion", "candle", "scorpion", "dressing gown", "tail of the scorpion", "eye of the gecko", "gecko", "foot of the gecko", "branch of glass", "small branch", "layer of sand", "ripple of sand")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Storm", "membrane": "Headinthesand", "cytoplasm": ("Onduty", "rays"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Lycosa", "element": "Time", "count": 3},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
