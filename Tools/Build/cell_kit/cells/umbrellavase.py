"""The inside of a very old vase, in a glass case, in Room Nine, on a wet Saturday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "umbrellavase"
SEED = 6215
NAME = "It Is for Umbrellas"
DESCRIPTION = "The core is the pearl. There is a dragon goes after it, all the way round, he is painted on the inside. Nobody has ever seen him. They would have to put their head in. It says on the card that it is six hundred years old, and it is the only one, and there is a rope, and there is a man called Keith on a chair. They come by and they breathe on the glass. They say what it would fetch. There is a cricket in there called Mr. Lo, and he has read what it says at the bottom. It was the potter who put it, with his little finger, before it was dry. It does not say the emperor. It says, this one has come out a bit fat, it will do for the hall. And it had been so happy in the hall. It had rain in it, it had mud, there was a stick that had been to the mountains. And it was the Saturday, and it was coming down in rods. Keith had got the case open to do the glass. And there was a boy, he was about six and he was dripping. He looked all round Room Nine. He looked at the vase. Well, there is only one thing that it could be. He put it in ever so carefully, with the point down. There were a lot of bells after that. It had not felt like that since 1431. The dragon got a drop right on the nose."
ORIGIN = {
    "maker": "a round pearl with a plum flower on it",
    "today": "inside a very old vase in a museum, that would rather hold umbrellas",
    "needs": "a very large round pearl with a flower of five petals on it, a fat vase that swells out and draws in at the neck and closes in all round with painted waves and clouds, a long dragon with a mane and claws that winds round the wall after the pearl, a cricket from behind with long feelers and a little hat, a wet umbrella that leans, a card on a stand, a puddle",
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


def pearl(w):
    w.part = "petal on the pearl"
    for q in range(5):
        h = math.pi / 2 + q * 2 * math.pi / 5; cx, cy = 0.44 * math.cos(h), 0.44 * math.sin(h); [on(w, cx + r * math.cos(a), cy + r * math.sin(a), a + math.pi / 2, (36, 16, 2 * math.pi * r * 500 / m * 0.88), RUBY if r > 0.1 else GOLD, 497) for r, m in ((0.175, 11), (0.06, 4)) for a in np.arange(m) * 2 * math.pi / m]
    w.part = "middle of the flower"; [on(w, 0.10 * math.cos(a), 0.10 * math.sin(a), a, (40, 16, 40), GOLD, 497) for a in np.arange(6) * math.pi / 3]
    w.part = "side of the pearl"; shell(w, lambda d: JADE, 27, 474.0, 56)


def RV(y):
    u = (y + 590) / 1240; return min(math.sqrt(max(1, 1080 ** 2 - (abs(y) + 46) ** 2)) - 26, 800 + 190 * math.sin(math.pi * min(1, u * 1.35) * 0.62) - (0 if u < 0.66 else 900 * (u - 0.66)) + (0 if u < 0.90 else 1500 * (u - 0.90)))


def vase(w):
    N = 64; K = 15; H = 1240.0
    D = []
    for s in np.linspace(0, 1, 90):
        a = 1.02 + 4.24 * s; y = 60 + 190 * math.sin(3.1 * 2 * s * math.pi / 2 + 0.4) - 60 * s; D.append(np.array([math.sin(a) * (RV(y) - 78), y, math.cos(a) * (RV(y) - 78)]))
    for k in range(K):
        y = GROUND + 44 + H / K * k; R = RV(y); R2 = RV(y + 40); sl = (RV(y + 30) - RV(y - 30)) / 60
        for i in range(N if R > 640 else 40):
            n = N if R > 640 else 40; a = 2 * math.pi * (i + 0.5) / n; o = np.array([math.sin(a), 0, math.cos(a)]); c = o * R + UP * y
            if o[2] > 0.67 or np.linalg.norm(c) > 1080: continue
            wave = k in (0, 1, 2) and math.sin(8 * a) > (k - 1) * 0.62; key = k == 11; cloud = k in (8, 9) and math.sin(5 * a + 1.3) > (0.35 if k == 8 else 0.72); w.part = "wave on the vase" if wave else "border of the vase" if key or k == K - 1 else "cloud on the vase" if cloud else "wall of the vase"; w.plate(c, W.unit(o - UP * sl), UP, (2 * math.pi * R / n * 0.94, 20, H / K * math.sqrt(1 + sl * sl) * 0.92), (JADE if k != 1 else GOLD) if wave else (RUBY if i % 4 < 2 else GOLD) if key or k == K - 1 else JADE if cloud else W.BLUE)
    L = [D[0]]
    for p in D[1:]:
        if np.linalg.norm(p - L[-1]) > 46: L.append(p)
    m = len(L) - 4
    for j in range(2, m):
        d = W.unit(L[j + 1] - L[j - 1]); o = W.unit(np.array([L[j][0], 0, L[j][2]])); r = 46 * min(1, 0.30 + j / 14.0); w.part = "scale of the dragon"; w.ring(L[j], d, r, 38, 22, max(6, int(r / 4.6)), RUBY if j % 2 else GOLD); u = np.cross(o, d); u = u if u[1] > 0 else -u
        if j % 2: w.part = "mane of the dragon"; w.plate(L[j] + u * (r + 32), o, W.unit(u - d * 0.7), (24, 12, 46), GOLD)
        if j % 12 == 8: w.part = "claw of the dragon"; [w.rod([L[j] - u * (r + 8), L[j] - u * (r + 52) + d * (30 + 12 * q), L[j] - u * (r + 84) + d * (50 + 34 * q)], 12, 12, 34, GOLD) for q in (-1, 0, 1)]
    j = m; d = W.unit(L[j + 1] - L[j - 1]); o = W.unit(np.array([L[j][0], 0, L[j][2]])); u = np.cross(o, d); u = u if u[1] > 0 else -u; h = L[j] + d * 14; w.part = "head of the dragon"; [w.ring(h + d * (30 * z), d, (64, 60, 46, 36)[z], 28, 26, (14, 13, 10, 8)[z], RUBY) for z in range(4)]; w.part = "horn of the dragon"; [w.rod([h + u * 60 - o * 22 * v, h + u * 110 - d * 50 - o * 34 * v, h + u * 130 - d * 110 - o * 40 * v], 14, 14, 40, GOLD) for v in (-1, 1)]; w.part = "eye of the dragon"; [w.plate(h + d * 20 + u * 50 - o * 46 * v, W.unit(u - o * v), d, (22, 14, 24), JADE) for v in (-1, 1)]; w.part = "whisker of the dragon"; [w.rod([h + d * 100 + u * 24 * v, h + d * 150 + u * 70 * v, h + d * 130 + u * 124 * v], 8, 8, 34, GOLD) for v in (-1, 1)]


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "Mr. Lo"; [w.ring(c + UP * (76 + 33 * j) - f * (18 - 6 * j), UP, (54, 64, 62, 54, 42)[j], 32, 28, (12, 14, 14, 12, 9)[j], JADE if j % 2 else RUBY) for j in range(5)]; w.part = "head of Mr. Lo"; [w.ring(c + UP * (240 + 28 * j) + f * 16, UP, (44, 42)[j], 27, 28, (11, 10)[j], JADE) for j in range(2)]; w.part = "hat of Mr. Lo"; [w.ring(c + UP * (292 + 22 * j) + f * 14, UP, (66, 42, 18)[j], 20, 28, (15, 10, 5)[j], GOLD) for j in range(3)]; w.part = "feeler of Mr. Lo"; [w.rod([c + UP * 276 + f * 48 + s * 18 * v, c + UP * 340 + f * 80 + s * 80 * v, c + UP * 370 + f * 50 + s * 150 * v, c + UP * 350 + s * 210 * v], 9, 9, 40, JADE) for v in (-1, 1)]
    w.part = "leg of Mr. Lo"; [w.rod([c + s * 54 * v + UP * 90 - f * 20, c + s * 108 * v + UP * 210 - f * 70, c + s * 122 * v + UP * 60 - f * 70, c + s * 112 * v + UP * 6 - f * 30], 18, 18, 46, RUBY) for v in (-1, 1)]; w.part = "arm of Mr. Lo"; [w.rod([c + s * 46 * v + UP * 206, c + s * 92 * v + UP * 176 + f * 30, c + s * 70 * v + UP * 170 + f * 84], 13, 13, 34, JADE) for v in (-1, 1)]
    p = np.array([385.0, GROUND + 24, 650.0]); w.part = "wet umbrella"; d = W.unit(np.array([0.10, 1.0, -0.14])); e = p + X * 40; [w.ring(e + d * (14 + 40 * j), d, (6, 16, 28, 40, 50, 56, 54, 40)[j] + 4, 38, 18, (5, 6, 8, 10, 12, 13, 13, 10)[j], RUBY if j % 2 else GOLD) for j in range(8)]; w.rod([e + d * 326, e + d * 420, e + d * 452 + X * 26, e + d * 436 + X * 58, e + d * 404 + X * 60], 17, 17, 34, JADE); w.part = "puddle"; [w.ring(p + X * 34 + Z * 40 + UP * 4, UP, r, 7, 24, m, W.BLUE if r != 100 else JADE) for r, m in ((72, 16), (100, 22), (128, 28))]
    w.part = "card on a stand"; g = p - X * 104 + Z * 10; n = W.unit(np.array([-0.2, 0.5, 1.0])); w.rod([g + UP * 4, g + UP * 104], 15, 15, 46, GOLD); r = W.unit(np.cross(UP, n)); u = np.cross(n, r); [w.plate(g + UP * 134 + r * 50 * (i - 0.5) + u * 44 * (j - 0.5), n, u, (48, 12, 42), W.BLUE) for i in range(2) for j in range(2)]; w.part = "writing on the card"; [w.plate(g + UP * 134 + n * 15 + u * (30 - 20 * j), n, u, (72 - 14 * (j % 2), 9, 8), RUBY) for j in range(4)]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "drop of rain"; [w.ring(q + X * x + Z * z + UP * (8 + 18 * j), UP, (13, 17, 9)[j], 17, 10, (5, 6, 4)[j], JADE) for x, z in ((-40, 0), (18, 20), (50, -24)) for j in range(3)]
    w.part = "bottom of the vase"; ground(w, lambda m, q: JADE if m % 5 == 2 else GOLD if m % 5 == 0 and q % 4 == 0 else W.BLUE)


def build(w):
    pearl(w)
    front(w)
    vase(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "petal on the pearl", "middle of the flower", "side of the pearl", "head of Mr. Lo", "hat of Mr. Lo", "Mr. Lo", "feeler of Mr. Lo", "arm of Mr. Lo", "leg of Mr. Lo", "writing on the card", "card on a stand", "wet umbrella", "puddle", "drop of rain", "eye of the dragon", "head of the dragon", "horn of the dragon", "whisker of the dragon", "scale of the dragon", "mane of the dragon", "claw of the dragon", "border of the vase", "wave on the vase", "cloud on the vase", "wall of the vase", "bottom of the vase")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Koi", "membrane": "Brollies", "cytoplasm": ("Rain", "braid"), "sky": "Marbling"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Cicada", "element": "Mass", "count": 4},
    {"species": "Goose", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Dragonfly", "element": "Space", "count": 4},
]
HIVES = []
