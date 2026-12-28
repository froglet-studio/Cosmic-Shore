"""A dragon's cave on the first Saturday in May, when he has his wash."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "dragontickle"
SEED = 6375
NAME = "It Is Only When You Do His Feet"
DESCRIPTION = "The core is the left one. They have done the right one, and it went very well, they only lost the curtains. Ignatius is ever so good about it. He does his own neck, he likes his back done, and he will put his head in the pond if you ask him. But you can not do a dragon's feet. He has tried. He has tried to think of something sad. He holds on to the wall and he shuts his eyes, and he says, I am ready, and Hetty puts the brush on it, and she has not even moved it yet, and it starts. It starts as a sort of a squeak. And then he laughs, and when he laughs it all comes out of the front, and there goes another ledge. So there are buckets. There are well over a hundred of them, all the way up, and most of them have got water in. The ones that are on fire have been used. And Undine has got a saucepan on her head, and she runs. She has been up and down since nine, and she has never spilt a drop until she gets there. And Hetty has said that they could leave this one until next year. And he has gone ever so quiet. And then he put it a little bit nearer. He said, well, you have started now."
ORIGIN = {
    "maker": "the bottom of a dragon's foot",
    "today": "a cave, where a dragon is having his feet washed",
    "needs": "a very large round picture of the bottom of a foot with claws, buckets of water and buckets on fire on ledges all the way round a cave, a girl from behind with a long brush, a girl with a saucepan on her head and two buckets, a bar of soap with bubbles",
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


FOOT = (".C...C.C...C.", ".C...C.C...C.", "TTT.TT.TT.TTT", "TTT.TT.TT.TTT", "TTT.TT.TT.TTT", ".TT.TT.TT.TT.", ".............", "...PPPPPPP...", ".PPPPPPPPPPP.", ".PPPPPPPPPPP.", ".PPPPPPPPPPP.", "..PPPPPPPPP..", "...PPPPPPP...", "....PPPPP....")


def foot(w):
    Q = 0.079; T = {"C": (JADE, "claw of the foot"), "T": (GOLD, "toe of the foot"), "P": (GOLD, "heel of the foot")}
    for j, row in enumerate(FOOT):
        for i, c in enumerate(row):
            if c != ".": t, w.part = T[c]; on(w, (6 - i) * Q, (6.5 - j) * Q, 0.0, (37, 26 + 8 * ((i + j) % 2), 37), t, 500)
    w.part = "soap on the foot"; [on(w, x + 0.055 * math.cos(b), y + 0.055 * math.sin(b), b, (19, 20, 19), JADE, 531) for x, y in ((0.20, -0.20), (-0.12, -0.14), (-0.02, -0.33)) for b in np.arange(6) * math.tau / 6]
    w.part = "skin behind the foot"; shell(w, lambda d: RUBY, 27, 474.0, 56)


def bucket(w, a, y, k):
    r = math.sqrt(1002.0 ** 2 - (y + 50) ** 2); o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o); t, t2 = ((JADE, RUBY), (RUBY, JADE), (JADE, RUBY), (JADE, RUBY), (RUBY, JADE))[k % 5]; c = o * r + UP * (y - 2); P = lambda x, z, q=0.0: c + g * x + UP * z - o * q; lit = k % 3 == 0
    w.part = "bucket"; [w.plate(P(0, 10 + 18 * j), o, g, (17, 34 + 3 * j, 36 + 9 * j), t) for j in range(3)]; w.part = "band of a bucket"; w.plate(P(0, 28, 23), o, g, (8, 6, 50), t2); w.part = "handle of a bucket"
    if not lit: [w.plate(P(x, z), o, W.unit(g * hx + UP * hz), (7, 9, L), t2) for x, z, hx, hz, L in ((-27, 66, 0.15, 1, 20), (-15, 82, 1, 0.7, 20), (7, 87, 1, -0.1, 22), (25, 74, 0.6, -1, 20))]
    else: w.part = "flame in a bucket"; [w.plate(P(x, z), o, W.unit(UP + g * h), (wd, 20, L), GOLD) for x, z, h, wd, L in ((-16, 68, -0.2, 14, 26), (0, 76, 0.0, 15, 42), (16, 66, 0.25, 14, 22), (6, 107, -0.35, 9, 17), (-14, 91, 0.3, 9, 16))]


def cave(w):
    k = 0
    for q, y in enumerate((-398, -258, -118, 22, 162, 302, 442, 582)):
        r = math.sqrt(1002.0 ** 2 - (y + 50) ** 2); n = int(math.tau * r / 112)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n; k += 1
            if math.cos(a) * r / 1002 < 0.51: bucket(w, a, y, i * 5 + q * 4 + k // 11)
        m = int(math.tau * r / 92); w.part = "ledge of the cave"
        for i in range(m):
            a = math.tau * i / m
            if math.cos(a) * r / 1002 < 0.54: o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * r + UP * (y - 13 + 3 * math.sin(2.1 * i)), W.unit(UP + o * 0.08 * math.sin(1.7 * i)), np.cross(UP, o), (62, 12, 86), W.BLUE)
    M, R = 27, 1072.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 8 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "rock of the cave"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), GOLD if d[1] > 0.93 else W.BLUE)


def girl(w, c, f, coat, hat):
    s = np.cross(UP, f); n = "of Hetty" if hat == "hair" else "of Undine"; w.part = "boot " + n; [w.plate(c + s * 24 * v + f * 6 + UP * 11, UP, f, (30, 20, 52), RUBY if coat != RUBY else JADE) for v in (-1, 1)]; w.part = "leg " + n; [w.ring(c + s * 24 * v + UP * 34, UP, 10, 24, 17, 6, GOLD) for v in (-1, 1)]; w.part = "frock " + n; [w.ring(c + UP * (62 + 30 * j), UP, (68, 58, 48, 50, 42)[j], 29, 30, (13, 12, 10, 11, 9)[j], coat) for j in range(5)]
    h = c + UP * 222; w.part = "head " + n; w.ring(h, UP, 31, 26, 26, 9, GOLD); return s, h


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s, h = girl(w, c, f, JADE, "hair"); w.part = "bow of Hetty"; [w.plate(c - f * 72 + s * 21 * v + UP * 122, f, W.unit(s * v + UP * 0.35), (24, 13, 34), RUBY) for v in (-1, 1)]; w.part = "hair of Hetty"; w.ring(h + UP * 28, UP, 35, 23, 30, 10, RUBY); w.ring(h + UP * 50, UP, 18, 17, 30, 7, RUBY); [w.plate(h - f * 48 + s * 30 * v + UP * (6 - 25 * j), f, UP, (21 - 4 * j, 17, 23), RUBY) for v in (-1, 1) for j in range(3)]
    w.part = "arm of Hetty"; [w.rod([c + s * 54 * v + UP * 188, c + s * 86 * v + UP * 178 + f * 24, c + s * 34 * v + UP * 214 + f * 82], 20, 20, 30, JADE) for v in (-1, 1)]; w.part = "handle of the brush"; w.rod([c + UP * 150 + f * 82, c + UP * 318 + f * 96], 12, 12, 32, GOLD); w.part = "head of the brush"; e = c + UP * 330 + f * 100; w.plate(e, f, s, (24, 26, 92), RUBY); w.part = "bristle of the brush"; [w.plate(e + s * 13 * i + UP * 27, f, UP, (9, 22, 26), JADE) for i in range(-3, 4)]
    p = np.array([395.0, GROUND + 24, 640.0]); s, h = girl(w, p, Z, RUBY, "pan"); w.part = "eye of Undine"; [w.plate(h + Z * 47 + X * 15 * v + UP * 4, Z, UP, (11, 9, 14), RUBY) for v in (-1, 1)]; w.part = "smile of Undine"; w.plate(h + Z * 46 - UP * 11, Z, X, (6, 9, 22), RUBY); w.part = "saucepan of Undine"; [w.ring(h + UP * (27 + 21 * j), UP, 36, 20, 24, 10, JADE) for j in range(2)]; w.plate(h + UP * 62, UP, X, (58, 11, 58), JADE); w.part = "handle of the saucepan"; w.rod([h + X * 54 + UP * 30, h + X * 128 + UP * 40], 13, 13, 33, GOLD)
    w.part = "arm of Undine"; [w.rod([p + X * 56 * v + UP * 188, p + X * 100 * v + UP * 158, p + X * 112 * v + UP * 126], 20, 20, 31, RUBY) for v in (-1, 1)]; w.part = "bucket of Undine"; [w.ring(p + X * 114 * v + UP * (46 + 22 * j), UP, 21 + 4 * j, 21, 15, 8, JADE) for v in (-1, 1) for j in range(2)]; w.part = "grip of a bucket"; [w.rod([p + X * (114 * v - 24) + UP * 84, p + X * 114 * v + UP * 110, p + X * (114 * v + 24) + UP * 84], 7, 8, 28, GOLD) for v in (-1, 1)]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "bar of soap"; [w.plate(q + X * 19 * v + UP * 13, UP, X, (48, 24, 36), GOLD) for v in (-1, 1)]; w.part = "bubble"; [w.ring(q + X * x + UP * z + Z * 4, Z, r, 11, 9, 7, JADE) for x, z, r in ((-14, 50, 14), (22, 62, 10), (2, 86, 9), (-26, 84, 7))]
    w.part = "floor of the cave"; ground(w, lambda m, q: JADE if (m * 3 + q) % 7 == 0 else RUBY if (m * 3 + q) % 7 == 3 else W.BLUE)


def build(w):
    foot(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "soap on the foot", "claw of the foot", "toe of the foot", "heel of the foot", "skin behind the foot", "bristle of the brush", "head of the brush", "handle of the brush", "bow of Hetty", "hair of Hetty", "head of Hetty", "arm of Hetty", "boot of Hetty", "leg of Hetty", "frock of Hetty", "eye of Undine", "smile of Undine", "handle of the saucepan", "saucepan of Undine", "head of Undine", "grip of a bucket", "bucket of Undine", "arm of Undine", "boot of Undine", "leg of Undine", "frock of Undine", "bubble", "bar of soap", "flame in a bucket", "handle of a bucket", "band of a bucket", "bucket", "ledge of the cave", "rock of the cave", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Flames", "cytoplasm": ("Bubbles", "clumps"), "sky": "Hush"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Dragonfly", "element": "Mass", "count": 4},
    {"species": "Pike", "element": "Time", "count": 4},
    {"species": "Otter", "element": "Charge", "count": 3},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
