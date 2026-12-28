"""A cave in a wood, on the twenty third of April, with the decorations up."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "aprilparcels"
SEED = 6328
NAME = "They Do It Again for Him in April"
DESCRIPTION = "The core is Oswin. He is a dormouse. He goes off in October, and he is out until it is warm, and he had never had one. He did not know. Somebody let it slip, about a pudding, and he said, what pudding. Well, they all looked at their feet. So they do it again. They keep his to one side, everybody does, they have been up on the shelves since the winter with his name on. And they get the tree back in. It has gone a bit thin. They have all got to put their woollies on, it is seventeen degrees out there, there are lambs, and Hollis goes up the ladder with a sieve and two pounds of flour and he does the snow. He is a badger, he takes it very seriously, he does flurries. And they wake him up with a bell. And he comes out with his eyes all stuck together and he says, has he been. And they say, he has been, he has been. They have carols. They have done the sprouts. A cuckoo got in one year and they had to say that it was a robin. He thinks that it is wonderful. He says that it is so good of everybody to stay up for it. He goes round and he kisses them all, and he says that he does not know how they get through the rest of the winter, afterwards, with nothing to look forward to."
ORIGIN = {
    "maker": "a dormouse asleep",
    "today": "a cave where they have the whole of the winter holiday again in April, for a dormouse who was asleep",
    "needs": "a very large round picture of a dormouse curled up asleep with his tail over him, parcels with ribbons on shelves all the way round a cave, a badger from behind up a ladder with a sieve, a dormouse in a night shirt and a paper hat with a parcel, a small tree with a star on it",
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


def asleep(w):
    Q = 0.0615; S = (".....wwwww.....", "...wwwwwwwww...", "..wwwwwwwwwww..", ".wwwrrwwwwwwwt.", ".wwrrrrwwwwwtt.", "wwwrrrrwwwwwwtt", "wwwwrrwwwwwwwtt", "wewwwewwwwwwwtt", "wweeewwwwwwwwtt", "wwwwwwwwwwwwttt", "nnwwwwwwwwwtttt", ".nwtttwwwtttttt"[:14] + ".", ".wttttttttttttt"[:14] + ".", "..ttttttttttt..", "...ttttttttt...", ".....ttttt....."); N = {"w": ("the sleeping dormouse", GOLD), "r": ("ear of the sleeping dormouse", RUBY), "e": ("shut eye of the dormouse", RUBY), "n": ("nose of the sleeping dormouse", RUBY), "t": ("tail of the sleeping dormouse", RUBY)}
    for j, r in enumerate(S):
        for i, ch in enumerate(r):
            if ch != ".": w.part = N[ch][0]; on(w, (7 - i) * Q, 0.46 - j * Q, 0.0, (28.5, 25 if ch != "w" else 18, 28.5), N[ch][1], 501 if ch != "w" else 497)
    w.part = "back of the picture"; shell(w, lambda d: JADE, 27, 474.0, 56)


def parcel(w, a, y, k):
    r = math.sqrt(1004.0 ** 2 - (y + 45) ** 2); o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o); A, B = (74, 92, 60, 84, 70)[k % 5], (72, 50, 88, 64, 40)[k % 5]; t = (RUBY, GOLD, JADE)[k % 3]; t2 = (GOLD, JADE, RUBY)[k % 3] if k % 2 else (JADE, RUBY, GOLD)[k % 3]; c = o * r + UP * (y + B / 2)
    w.part = "parcel"; [w.plate(c + g * A / 4 * v, o, UP, (A / 2 - 1, 50, B), t) for v in (-1, 1)]
    w.part = "ribbon of a parcel"; w.plate(c - o * 31, o, UP, (12, 9, B), t2); [w.plate(c - o * 31 + g * (A / 4 + 3) * v, o, g, (12, 9, A / 2 - 7), t2) for v in (-1, 1)]
    w.part = "bow of a parcel"; [w.plate(c + UP * (B / 2 + 10) + g * 15 * v, o, W.unit(g * v + UP * 0.5), (14, 13, 26), t2) for v in (-1, 1)]


def cave(w):
    k = 0
    for q, y in enumerate((-400, -258, -116, 26, 168, 310, 452, 594, 720)):
        r = math.sqrt(1004.0 ** 2 - (y + 45) ** 2); n = int(math.tau * r / 128)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n; k += 1
            if math.cos(a) * r / 1004 < 0.51: parcel(w, a, y, i * 7 + q * 4 + k // 9)
        m = int(math.tau * r / 92); w.part = "shelf of parcels"
        for i in range(m):
            a = math.tau * i / m
            if math.cos(a) * r / 1004 < 0.54: o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * r + UP * (y - 9), UP, np.cross(UP, o), (76, 13, 86), W.BLUE)
    M, R = 27, 1072.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 8 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "rock of the wood cave"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), JADE if d[1] > 0.93 else W.BLUE)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "ladder of Hollis"; [w.rod([c + s * 62 * v + f * 96 + UP * 4, c + s * 48 * v + f * 96 + UP * 226], 15, 15, 44, GOLD) for v in (-1, 1)]; [w.plate(c + f * 96 + UP * (40 + 48 * j), UP, s, (22, 13, 88 - 5 * j), GOLD) for j in range(4)]; b = c + UP * 50; w.part = "step under Hollis"; w.plate(c + UP * 38 + f * 36, UP, s, (92, 14, 90), GOLD); w.part = "leg of Hollis"; [w.ring(b + s * 30 * v + UP * 18, UP, 25, 33, 24, 8, W.BLUE) for v in (-1, 1)]; w.part = "jumper of Hollis"; [w.ring(b + UP * (54 + 34 * j), UP, (72, 74, 66, 50)[j], 33, 29, (15, 15, 13, 10)[j], RUBY if j % 2 == 0 else JADE) for j in range(4)]; w.part = "head of Hollis"; [w.ring(b + UP * (188 + 30 * j), UP, (43, 38)[j], 29, 27, (10, 9)[j], W.BLUE) for j in range(2)]; w.part = "stripe of Hollis"; [w.plate(b - f * (62 - 2 * j) + s * 13 * v + UP * (190 + 30 * j), f, UP, (13, 9, 29), GOLD) for v in (-1, 1) for j in range(2)]; w.part = "ear of Hollis"; [w.ring(b + s * 50 * v + UP * 240, f, 10, 15, 13, 6, GOLD) for v in (-1, 1)]
    w.part = "arm of Hollis"; [w.rod([b + s * 66 * v + UP * 154, b + s * 108 * v + UP * 182 + f * 16, b + s * 88 * v + UP * 236 + f * 30], 23, 23, 35, RUBY) for v in (-1, 1)]; w.part = "sieve of Hollis"; e = b + UP * 272 + f * 32; w.ring(e, UP, 68, 26, 13, 14, GOLD); [w.plate(e - UP * 6 + s * 31 * x, UP, f, (28, 7, 112 - 26 * abs(x)), W.BLUE) for x in (-1, 0, 1)]; w.part = "flour"; [w.plate(e + s * (86 * math.cos(2.4 * i)) + f * (86 * math.sin(2.4 * i)) - UP * (28 + 17 * i), UP, X, (9, 9, 9), JADE) for i in range(9)]
    p = np.array([395.0, GROUND + 24, 640.0]); w.part = "foot of Oswin"; [w.plate(p + X * 34 * v + Z * 78 + UP * 13, UP, Z, (38, 24, 56), RUBY) for v in (-1, 1)]; w.part = "night shirt of Oswin"; [w.ring(p + UP * (20 + 35 * j), UP, (80, 76, 68, 56)[j], 34, 30, (16, 15, 14, 11)[j], W.BLUE if j % 2 else JADE) for j in range(4)]; h = p + UP * 158; w.part = "head of Oswin"; [w.ring(h + UP * 32 * j, UP, (58, 64, 54)[j], 31, 29, (12, 13, 11)[j], GOLD) for j in range(3)]; w.part = "ear of Oswin"; [w.ring(h + X * 84 * v + UP * 76, W.unit(Z + X * 0.3 * v), 23, 17, 20, 9, GOLD) for v in (-1, 1)]; [w.plate(h + X * 84 * v + UP * 76, W.unit(Z + X * 0.3 * v), UP, (28, 12, 28), RUBY) for v in (-1, 1)]; w.part = "eye of Oswin"; [w.ring(h + Z * 84 + X * 28 * v + UP * 42, W.unit(Z + X * 0.2 * v), 10, 12, 11, 8, RUBY) for v in (-1, 1)]; w.part = "nose of Oswin"; w.plate(h + Z * 88 + UP * 18, Z, X, (13, 16, 18), RUBY); w.part = "smile of Oswin"; [w.plate(h + Z * 80 + X * 12 * i + UP * (-3 + 3 * i * i), Z, W.unit(X + UP * 0.45 * i), (8, 10, 13), RUBY) for i in (-1, 0, 1)]; w.part = "paper hat of Oswin"; w.ring(h + UP * 92, UP, 44, 22, 18, 12, RUBY); [w.plate(h + UP * 114 + np.array([math.sin(a), 0, math.cos(a)]) * 53, np.array([math.sin(a), 0, math.cos(a)]), UP, (15, 12, 21), GOLD) for a in np.arange(8) * math.tau / 8]
    w.part = "arm of Oswin"; [w.rod([p + X * 66 * v + UP * 128, p + X * 104 * v + UP * 96 + Z * 40, p + X * 62 * v + UP * 84 + Z * 100], 22, 22, 36, GOLD) for v in (-1, 1)]; w.part = "parcel for Oswin"; e = p + Z * 134 + UP * 92; [w.plate(e + X * 22 * v, Z, UP, (42, 46, 62), RUBY) for v in (-1, 1)]; w.plate(e + Z * 28, Z, UP, (12, 8, 62), GOLD); [w.plate(e + UP * 42 + X * 15 * v, Z, W.unit(X * v + UP * 0.5), (14, 13, 27), GOLD) for v in (-1, 1)]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "pot of the tree"; w.ring(q + UP * 14, UP, 24, 26, 13, 8, RUBY); w.part = "the thin tree"; [w.ring(q + UP * (46 + 27 * j), UP, (45, 34, 23, 12)[j], 20, 20, (11, 9, 7, 5)[j], JADE) for j in range(4)]; w.part = "star on the tree"; [w.plate(q + UP * 158 + (X * math.cos(a) + UP * math.sin(a)) * 13, Z, X * math.cos(a) + UP * math.sin(a), (10, 11, 20), GOLD) for a in np.arange(5) * math.tau / 5 + math.pi / 2]
    w.part = "floor of the wood cave"; ground(w, lambda m, q: JADE if (m * 3 + q) % 7 == 0 else GOLD if (m * 3 + q) % 7 == 3 else W.BLUE)


def build(w):
    asleep(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shut eye of the dormouse", "ear of the sleeping dormouse", "nose of the sleeping dormouse", "tail of the sleeping dormouse", "the sleeping dormouse", "back of the picture", "flour", "sieve of Hollis", "stripe of Hollis", "ear of Hollis", "head of Hollis", "arm of Hollis", "jumper of Hollis", "leg of Hollis", "step under Hollis", "ladder of Hollis", "eye of Oswin", "nose of Oswin", "smile of Oswin", "paper hat of Oswin", "ear of Oswin", "head of Oswin", "parcel for Oswin", "arm of Oswin", "foot of Oswin", "night shirt of Oswin", "star on the tree", "the thin tree", "pot of the tree", "bow of a parcel", "ribbon of a parcel", "parcel", "shelf of parcels", "rock of the wood cave", "floor of the wood cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Firs", "membrane": "Bunting", "cytoplasm": ("Snowflake", "even"), "sky": "Frost"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
