"""A beach at the bottom of a cliff that is coming down a bit at a time, on a school trip."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "fossilhunt"
SEED = 5987
NAME = "Everybody Has Found One but Him"
DESCRIPTION = "The core is a big curly rock. It has been here for a hundred and ninety million years. They have all got a hammer and a hard hat and a packed lunch, and the cliff is full of them, you only have to look. Maisie has got four. Tom has got a tooth. The twins have got one each, and they fit. They are the curly ones, like a bun, and everybody holds theirs up, and Miss Okafor says ooh. And Dennis has not found one. He has looked since half past ten. He found a bolt, and he found some seaweed, and he found a thing that he was so sure about, and it was a bit of a pipe. So he has had enough. He has got up on a rock and he has put his chin in his hands. It is a very big rock. It goes round and round and round, right out from the middle, and it has got ribs, it is as big as the bus. Everybody has stopped. Nobody has told him yet. Miss Okafor has got her hand up to say wait. Let him have it for himself."
ORIGIN = {
    "maker": "a big curly rock",
    "today": "under Dennis",
    "needs": "a great round ammonite that curls out from the middle with ribs all the way round, a boy on top of it with his chin in his hands, a cliff all round in bands with little curly stones and fish bones in it, children in hard hats who hold up what they have found, stones that hang down, a teacher seen from behind with a hand up, a bucket of curly stones, a hammer",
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


def ammonite(w):
    def on(x, y, a, size, t, n=508): d = np.array([x, y, math.sqrt(1 - x * x - y * y)]); v = np.array([math.cos(a), math.sin(a), 0.0]); w.plate(d * n, d, W.unit(v - d * (v @ d)), size, t)
    h = 1.2; k = 0
    while True:
        r = 0.050 * math.exp(0.150 * h)
        if r > 0.86: break
        wide = r * (1 - math.exp(-0.150 * 2 * math.pi)); m = r - wide * 0.5; L = max(24, wide * 512 * 0.80); w.part = "rib of the big curly rock"; on(m * math.cos(h), m * math.sin(h), h, (max(20, min(46, m * 512 * 0.115)), 46, L), GOLD, 510); h += max(24, min(50, m * 512 * 0.125)) / (m * 512); k += 1
    w.part = "big curly rock"; shell(w, lambda d: RUBY, 27, 474.0, 56)


def boy(w):
    c = UP * 548 + Z * 40; k = 1.75; w.part = "boy who has not found one"; [w.ring(c + UP * k * (20 + 32 * j), UP, k * (36 - 4 * j), k * 30, k * 24, 9, GOLD) for j in range(3)]
    for v in (-1, 1): w.rod([c + k * (X * 22 * v + UP * 8 + Z * 34), c + k * (X * 26 * v + UP * 12 + Z * 100)], 40, 40, 50, W.BLUE); w.rod([c + k * (X * 26 * v + Z * 122), c + k * (X * 26 * v - UP * 44 + Z * 122)], 36, 36, 50, W.BLUE); w.rod([c + k * (X * 44 * v + UP * 44 + Z * 70), c + k * (X * 20 * v + UP * 94 + Z * 62)], 24, 24, 44, GOLD)
    w.part = "head of the boy"; w.ring(c + k * (UP * 142 + Z * 14), UP, k * 32, k * 48, k * 26, 9, RUBY); w.part = "hat of the boy"; w.ring(c + k * (UP * 176 + Z * 14), UP, k * 40, k * 14, k * 44, 11, W.BLUE); w.ring(c + k * (UP * 196 + Z * 14), UP, k * 24, k * 22, k * 32, 8, W.BLUE)


def curl(w, c, o, s, u, t):
    [w.plate(c + (s * math.cos(h) + u * math.sin(h)) * r, o, W.unit(-s * math.sin(h) + u * math.cos(h)), (15, 18, 2 * math.pi * r / n * 0.86), t) for r, n in ((34, 9), (13, 4)) for h in 2 * math.pi * np.arange(n) / n]


def cliff(w):
    g = 2 * math.pi - 1.44
    for k in range(9):
        y = GROUND + 92 + 92 * k; r = min(1000.0, math.sqrt(1088 ** 2 - (abs(y) + 46) ** 2) - 56) - 16 * (k % 2); n = round(g * r / 96)
        for i in range(n):
            a = 0.72 + g * (i + 0.5 * (k % 2) + 0.25) / n; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); w.part = "cliff in bands"; w.plate(o * (r + 13 * math.sin(i * 1.7 + 2 * k)) + UP * y, W.unit(o + 0.09 * s * math.sin(i * 2.1 + k)), s, (84, 66, g * r / n * 0.93), (W.BLUE, JADE, W.BLUE, GOLD, W.BLUE, JADE, W.BLUE, W.BLUE, JADE)[k])
            c = o * (r - 58) + UP * y
            if (i * 5 + k * 3) % 13 == 0: w.part = "curly stone in the cliff"; curl(w, c, o, s, UP, RUBY)
            elif k in (2, 5) and i % 9 == 4: w.part = "fish bones in the cliff"; w.plate(c, o, s, (9, 12, 122), RUBY); [w.plate(c + s * (22 * j - 10) + UP * 19 * v, o, W.unit(UP * v + 0.4 * s), (8, 12, 26 - 3 * abs(j)), RUBY) for j in (-1, 0, 1, 2) for v in (-1, 1)]; w.plate(c - s * 74, o, UP, (22, 14, 34), RUBY)
    m = 19
    for i in range(m):
        a = 0.86 + (2 * math.pi - 1.72) * i / (m - 1); o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); c = o * (690 + 70 * (i % 2)) + UP * (GROUND + 36); t = (JADE, RUBY, W.BLUE)[i % 3]; w.part = "child who has found one"; [w.ring(c + UP * (16 + 36 * j), UP, 32 - 5 * j, 34, 20, 8, t) for j in range(3)]; w.rod([c + s * 30 + UP * 88, c + s * 44 + UP * 168], 13, 13, 40, t); w.part = "head of a child"; w.ring(c + UP * 126, UP, 21, 38, 19, 7, GOLD); w.part = "hard hat"; w.ring(c + UP * 154, UP, 28, 12, 34, 9, W.BLUE); w.ring(c + UP * 169, UP, 15, 16, 22, 6, W.BLUE); w.part = "curly stone held up"; curl(w, c + s * 46 + UP * 230, o, s, UP, GOLD)
    T = ((W.BLUE, JADE, W.BLUE), (W.BLUE, W.BLUE, GOLD), (JADE, W.BLUE, W.BLUE))
    for i, d in enumerate(W.fibonacci(290)):
        if d[1] > 0.68 and math.hypot(d[0], d[2]) > 0.24 and (d[2] < -0.1 or abs(d[0]) > 0.40): stone(w, d * 1078, -UP, 1 + (i * 7) % 5, 32 + 5 * (i % 3), 48, T[i % 3], "stone that hangs down")


def front(w):
    c = np.array([-345.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); walker(w, c, f, 1.5, RUBY, JADE, W.BLUE, (-20, 128), "teacher"); s = np.cross(UP, f); w.part = "hand that says wait"; h = c + s * 78 + f * 92 + UP * 316; w.plate(h, f, UP, (44, 20, 44), GOLD); [w.plate(h + UP * 40 + s * 15 * v, f, UP, (11, 16, 32), GOLD) for v in (-1, 0, 1)]
    k = np.array([385.0, GROUND + 24, 655.0]); w.part = "big bucket"; [w.ring(k + UP * (24 + 44 * j), UP, 66 + 9 * j, 41, 20, 16, JADE if j != 1 else W.BLUE) for j in range(4)]; w.part = "handle of the bucket"; [w.plate(k + X * 104 * math.cos(h) + UP * (180 + 96 * math.sin(h)), Z, np.array([-math.sin(h), math.cos(h), 0]), (13, 13, 36), W.BLUE) for h in np.linspace(0.12, math.pi - 0.12, 8)]; w.part = "curly stone in the bucket"; [curl(w, k + np.array([x, y, z]), Z, X, UP, t) for x, y, z, t in ((-46, 204, 24, GOLD), (44, 206, 24, RUBY), (0, 224, -20, GOLD))]
    b = np.array([75.0, GROUND + 24, 735.0]); w.part = "handle of the hammer"; w.rod([b - X * 70 + UP * 10, b + X * 40 + UP * 10], 16, 16, 40, GOLD); w.part = "head of the hammer"; [w.plate(b + X * 62 + Z * 34 * v + UP * 14, UP, Z, (32, 28, 32), RUBY) for v in (-1, 0, 1)]; w.part = "bit of a pipe"; [w.ring(b + X * (-40 + 34 * j) + UP * 24 - Z * 76, X, 20, 31, 11, 8, JADE) for j in range(3)]; w.part = "stone of the beach"; ground(w, lambda m, q: JADE if (m * 2 + q) % 5 == 0 else GOLD if (m + 3 * q) % 17 == 0 else W.BLUE)


def build(w):
    ammonite(w)
    boy(w)
    front(w)
    cliff(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "rib of the big curly rock", "big curly rock", "head of the boy", "hat of the boy", "boy who has not found one", "hand that says wait", "head of a teacher", "hat of a teacher", "teacher", "leg of a teacher", "arm of a teacher", "curly stone in the bucket", "handle of the bucket", "big bucket", "head of the hammer", "handle of the hammer", "bit of a pipe", "curly stone held up", "head of a child", "hard hat", "child who has found one", "curly stone in the cliff", "fish bones in the cliff", "cliff in bands", "stone that hangs down", "stone of the beach")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Nautilus", "membrane": "Ammonites", "cytoplasm": ("Whelk", "streams"), "sky": "Shallows"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Egret", "element": "Mass", "count": 4},
    {"species": "Osprey", "element": "Time", "count": 4},
    {"species": "Goose", "element": "Charge", "count": 4},
    {"species": "Otter", "element": "Space", "count": 3},
]
HIVES = []
