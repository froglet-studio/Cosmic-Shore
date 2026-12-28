"""The inside of a football, at the final, on the spot."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "footballinside"
SEED = 6136
NAME = "He Thinks That They Have Gone Home"
DESCRIPTION = "The core is a blancmange. It is how he tells. He is a Mr Capstick, and he lives in a football, and he does not follow football. He has got a dresser and a rug and a good armchair. He thinks that it is the weather. He moved in at the end of the summer and it was ever so still, it was in a cupboard. And then there was a Saturday. He has got hooks for everything now. He has got a strap on the chair. It goes up and it comes down, and it goes round, and there is a man who bounces it, and there is a great big roar that comes in at the stitches, he thinks that is the sea. And you look at the blancmange. If it is only trembling then you can pour the tea. And today it has been the worst that he has ever known. It has been two hours. He has been on the ceiling with the cat. And then it stopped. Somebody put it down, ever so gently, and turned it so that the lace was at the front. And it went quiet. It has gone so quiet out there that you can hear a flag. He thinks that they have all gone home. He has got the cups down off the hooks. He has put his slippers on, and he is cutting himself a slice. And there is a pair of feet. It is only the one pair, a long way off, and they are running."
ORIGIN = {
    "maker": "a very large blancmange",
    "today": "inside a football, in the last quiet second before the penalty",
    "needs": "a very large fluted blancmange with a cherry on it on a plate, a round wall of five sided and six sided patches with stitched seams that closes in all round, a dresser with hooked cups, pictures hung crooked, a man from behind holding a knife and a plate, an armchair with a strap, a cat holding on to the wall, a teapot",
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


def walker(w, c, f, k, t, t2, hat, arms=(-20, -20), name="walker"):
    """Somebody small, from the feet up: c between the feet, f the way they face."""
    f = W.unit(np.array([f[0], 0, f[2]])); s = np.cross(UP, f); w.part = "leg of a " + name; [w.rod([c + s * 17 * v * k + f * 14 * v * k, c + s * 17 * v * k + UP * 62 * k], 22 * k, 24 * k, 30 * k, t2, normal=f) for v in (-1, 1)]; w.part = name; [w.ring(c + UP * (76 + 24 * m) * k, UP, (34, 37, 36, 28)[m] * k, 22 * k, 18 * k, 9, t) for m in range(4)]; w.part = "head of a " + name; [w.ring(c + UP * (182 + 21 * m) * k, UP, (22, 25)[m] * k, 19 * k, 18 * k, 7, W.BLUE) for m in range(2)]; w.part = "hat of a " + name; [w.ring(c + UP * (224 + 17 * m) * k, UP, (34, 21)[m] * k, 15 * k, (24, 18)[m] * k, 8, hat) for m in range(2 if hat is not None else 0)]
    w.part = "arm of a " + name; [w.rod([c + UP * 146 * k + s * 38 * v * k, c + UP * (146 + arms[i] * 0.5) * k + s * 50 * v * k + f * 24 * k, c + UP * (146 + arms[i]) * k + s * 34 * v * k + f * 62 * k], 17 * k, 17 * k, 28 * k, t, normal=s) for i, v in enumerate((-1, 1))]


def stone(w, base, up, n, r, h, t, name):
    w.part = name
    for j in range(n): q = j / max(1, n - 1); w.ring(base + up * h * (j + 0.5), up, max(12, r * (1 - q) ** 0.8 * (1 + 0.16 * math.sin(j * 2.3 + r)) + 8), h * 0.93, max(12, 26 * (1 - 0.5 * q)), max(5, round(3 + r * (1 - q) / 9)), t[j % len(t)])


def on(w, x, y, a, size, t, n=508):
    d = np.array([x, y, math.sqrt(1 - x * x - y * y)]); v = np.array([math.cos(a), math.sin(a), 0.0]); w.plate(d * n, d, W.unit(v - d * (v @ d)), size, t)


def pixels(w, rows, q, y0, t, tall=1.0, n=512):
    mid = (len(rows[0]) - 1) / 2; [on(w, (mid - i) * q, y0 - j * q * tall, 0, (q * 508 * 0.95 * tall, 26, q * 508 * 0.95), t, n) for j, row in enumerate(rows) for i, ch in enumerate(row) if ch == '#']


def hanging(w, teams=((W.BLUE, JADE, W.BLUE), (W.BLUE, W.BLUE, GOLD)), low=0.80):
    for i, d in enumerate(W.fibonacci(520)):
        if d[1] > low and math.hypot(d[0], d[2]) > 0.36 and not (d[2] > 0 and abs(d[0]) < 0.32): stone(w, d * 1085, -UP, 2 + (i * 7) % 4, 32 + 6 * (i % 3), 48, teams[i % 2], "stone that hangs")


G = (1 + 5 ** 0.5) / 2
PENT = [W.unit(np.array(p, float)) for a in (-1, 1) for b in (-G, G) for p in ((0, a, b), (a, b, 0), (b, 0, a))]
HEXA = [W.unit(sum(t)) for i, p in enumerate(PENT) for j, q in enumerate(PENT) for k, r in enumerate(PENT) if i < j < k and p @ q > 0.4 and q @ r > 0.4 and p @ r > 0.4 for t in ((p, q, r),)]


def pudding(w):
    w.part = "flute of the blancmange"
    for i in range(9):
        x = -0.60 + 0.15 * i
        for j in range(7):
            y = 0.30 - 0.105 * j
            if i % 2 == 0 and x * x + y * y < 0.46: on(w, x * (1 - 0.10 * (j < 2)), y, 0.0, (48, 18, 40), W.BLUE, 499)
    w.part = "top of the blancmange"; [on(w, 0.105 * i, 0.44 + 0.02 * math.cos(i * math.pi), 0.0, (44, 18, 48), W.BLUE, 499) for i in range(-3, 4)]
    w.part = "side of the blancmange"; shell(w, lambda d: RUBY, 27, 474.0, 56)
    w.part = "cherry"; [w.ring(UP * (520 + 36 * j), UP, (44, 60, 44)[j], 34, 40, (9, 12, 9)[j], GOLD) for j in range(3)]; w.rod([UP * 620, UP * 690 + X * 20, UP * 740 + X * 60], 14, 14, 34, JADE)
    w.part = "plate of the blancmange"; w.ring(UP * (GROUND + 66), UP, 400, 22, 90, 34, W.BLUE); w.ring(UP * (GROUND + 84), UP, 500, 24, 80, 42, GOLD)


def ball(w):
    H = 26
    for k in range(H):
        e = -0.56 + 2.06 * k / (H - 1); R = 1000; r = R * math.cos(e); y = R * math.sin(e); n = max(8, int(2 * math.pi * r / 82))
        if y < GROUND + 40: continue
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; d = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)]); s = np.array([math.cos(a), 0, -math.sin(a)])
            if d[2] > 0.66: continue
            z = sorted([(math.acos(min(1, d @ p)) * (1.0), 0, q) for q, p in enumerate(PENT)] + [(math.acos(min(1, d @ p)) - 0.058, 1, q) for q, p in enumerate(HEXA)]); seam = z[1][0] - z[0][0] < 0.055
            w.part = "stitched seam" if seam else "black patch" if z[0][1] == 0 else "white patch"; w.plate(d * (R - 24 * seam), d, s, (2.06 * R / (H - 1) * 0.95, 26 if not seam else 34, 2 * math.pi * r / n * 0.96), GOLD if seam else JADE if z[0][1] == 0 else W.BLUE)


def things_on_hooks(w):
    for q, a in enumerate((1.55, 4.75)):
        o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); c = o * 830; w.part = "dresser"; w.plate(c + UP * (GROUND + 110), UP, s, (110, 170, 300), W.BLUE); w.plate(c + UP * (GROUND + 206), UP, s, (130, 20, 330), RUBY); [w.plate(c + UP * (GROUND + 310 + 110 * j), UP, s, (70, 16, 320), RUBY) for j in range(3)]; [w.plate(c + s * 162 * v + UP * (GROUND + 372), s, UP, (80, 16, 320), RUBY) for v in (-1, 1)]
        w.part = "plate on the dresser"; [w.ring(c + s * x + UP * (GROUND + 262 + 110 * j) + o * 14, o, 22, 12, 26, 10, GOLD if (x + j) % 2 else W.BLUE) for j in range(3) for x in (-105, 0, 105)]
        w.part = "cup on a hook"; [(w.ring(c - o * 40 + s * x + UP * (GROUND + 272 + 110 * j), UP, 15, 26, 10, 8, JADE)) for j in range(3) for x in (-52, 52)]
    w.part = "crooked picture"
    for a, y, g, t in ((2.15, -20, 0.35, RUBY), (2.75, 170, -0.45, GOLD), (3.55, 60, 0.5, RUBY), (4.15, 210, -0.3, GOLD), (2.45, 380, 0.7, JADE), (3.95, -160, 0.4, JADE)):
        o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); u = UP * math.cos(g) + s * math.sin(g); v = np.cross(u, o); c = o * math.sqrt(900 ** 2 - y * y) + UP * y; w.plate(c, o, u, (92, 14, 116), W.BLUE); [w.plate(c + v * 58 * q - o * 6, o, u, (20, 22, 160), t) for q in (-1, 1)]; [w.plate(c + u * 70 * q - o * 6, o, v, (20, 22, 92), t) for q in (-1, 1)]; w.plate(c - o * 16, o, u, (34, 12, 44), t)


def front(w):
    c = np.array([-345.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); walker(w, c, f, 1.45, JADE, W.BLUE, None, arms=(50, 50), name="Mr Capstick")
    w.part = "nightcap"; [w.ring(c + UP * (322 + 24 * j) - f * 12 * j, UP, (42, 32, 20)[j], 23, 15, (11, 9, 7)[j], GOLD) for j in range(3)]; w.rod([c + UP * 392 - f * 40, c + UP * 384 - f * 84, c + UP * 340 - f * 108], 20, 18, 34, GOLD); w.ring(c + UP * 314 - f * 110, UP, 10, 24, 18, 7, W.BLUE)
    p = c + f * 124; w.part = "small plate"; w.ring(p + UP * 276 - s * 52, UP, 34, 12, 40, 12, W.BLUE); w.part = "knife"; w.rod([p + s * 52 + UP * 270, p + s * 52 + UP * 316], 18, 18, 40, RUBY); w.rod([p + s * 52 + UP * 320, p + s * 52 + UP * 440], 24, 10, 56, W.BLUE)
    k = np.array([385.0, GROUND + 24, 650.0]); d = W.unit(np.array([-0.5, 0, 0.85])); t = np.cross(UP, d); w.part = "strap on the chair"; w.plate(k + UP * 98 + d * 6, UP, t, (30, 14, 196), GOLD); w.part = "armchair"; w.plate(k + UP * 58, UP, d, (150, 62, 140), RUBY); [w.plate(k - d * 84 + UP * (70 + 72 * j), W.unit(d + 0.15 * UP), UP, (170 - 14 * j, 40, 68), RUBY) for j in range(3)]; [(w.plate(k + t * 104 * v + UP * 74, t, d, (118, 40, 150), RUBY), w.ring(k + t * 104 * v + UP * 144, d, 16, 140, 14, 8, W.BLUE)) for v in (-1, 1)]
    b = np.array([75.0, GROUND + 24, 735.0]); w.part = "teapot"; [w.ring(b + UP * (13 + 22 * j), UP, (24, 34, 26)[j], 21, 18, (9, 11, 9)[j], JADE) for j in range(3)]; w.ring(b + UP * 76, UP, 6, 16, 12, 6, GOLD); w.rod([b - X * 40 + UP * 30, b - X * 64 + UP * 54], 13, 13, 30, JADE)
    w.part = "cat holding on"; o = W.unit(np.array([-0.80, 0.30, 0.20])); g = o * 930; u = W.unit(UP - o * (UP @ o)); v = np.cross(u, o); [w.ring(g + u * (-50 + 32 * j), u, (30, 34, 30)[j], 30, 22, 9, RUBY) for j in range(3)]; w.ring(g + u * 54 - o * 10, o, 14, 40, 26, 9, RUBY); [w.plate(g + u * 92 + v * 24 * q - o * 10, o, u, (18, 20, 26), GOLD) for q in (-1, 1)]; [w.rod([g + u * y + v * 26 * q, g + u * (y + z) + v * 92 * q + o * 14], 18, 18, 34, GOLD) for q in (-1, 1) for y, z in ((24, 40), (-40, -40))]; w.rod([g - u * 70, g - u * 120 + v * 30, g - u * 160 - v * 10], 15, 15, 32, RUBY)
    w.part = "rug in the football"; ground(w, lambda m, q: RUBY if m == 5 else GOLD if m == 7 and q % 2 else W.BLUE)


def build(w):
    pudding(w)
    front(w)
    things_on_hooks(w)
    ball(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "flute of the blancmange", "top of the blancmange", "side of the blancmange", "cherry", "plate of the blancmange", "nightcap", "knife", "small plate", "Mr Capstick", "strap on the chair", "armchair", "teapot", "cat holding on", "crooked picture", "cup on a hook", "plate on the dresser", "dresser", "stitched seam", "black patch", "white patch", "rug in the football")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Stitches", "cytoplasm": ("Teacup", "clumps"), "sky": "Hush"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
