"""The inside of the coal scuttle, by the fire, at ten to twelve on the last night of the year."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "lastlump"
SEED = 6209
NAME = "He Is the Last One in the Scuttle"
DESCRIPTION = "The core is a lump of coal. It is the last one. It is copper, it has got dents, and he has been at the bottom of it since October. The tongs come down and he sits up. And it is always the one next to him. They were all very nice about it, they said that it was only because he was at the back. And he can see it on the ceiling, it goes all gold, he can hear them having a lovely time. He has polished himself on a bit of sack. There was a mouse in there called Mrs. Pirie, she comes for the warm, and she told him that somebody would be along. And tonight they let it go out. They had all got their hats on. There were none of the others left at all, it was only him in the whole scuttle, and it was cold. And it was not the tongs. It was a hand, and it had a glove on. It was Mr. Buchan from next door, he is six foot two and he has got black hair. He carried him out at the back and all the way round to the front, in the snow, in the dark, with everybody whispering. And they stood on the step. And all the bells went. And the door came open and it was all gold in there. They had to have him in first. Nobody else is allowed to come in until he has. He is on the mantel piece."
ORIGIN = {
    "maker": "a round lump of coal, that has polished himself",
    "today": "inside a coal scuttle, where the last lump is waiting to be asked",
    "needs": "a very large round lump of coal with flat faces and a shine, copper walls beaten in dents that lean out and close in all round with painted roses, a wide lip that rolls over, a handle over the top, coal dust and small bits, a mouse from behind in a head scarf with a basket, tongs that lean, a little shovel, a glass with a drop in it",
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


def coal(w):
    V = [(0.0, 0.62), (0.52, 0.40), (0.66, -0.12), (0.30, -0.62), (-0.34, -0.58), (-0.68, -0.06), (-0.46, 0.44)]; C = [(0.18, 0.12), (-0.20, 0.02), (0.02, -0.26)]
    w.part = "edge of a face of the coal"
    def seg(a, b, t):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(2, int(L / 0.105)); h = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2; [on(w, a[0] + (b[0] - a[0]) * (i + 0.5) / n, a[1] + (b[1] - a[1]) * (i + 0.5) / n, h, (20, 16, L / n * 500 * 0.92), t, 497) for i in range(n)]
    [seg(V[i], V[(i + 1) % 7], GOLD) for i in range(7)]; [seg(C[i], C[(i + 1) % 3], JADE) for i in range(3)]; [seg(C[a], V[b], GOLD) for a, b in ((0, 1), (0, 2), (1, 5), (1, 6), (2, 3), (2, 4))]
    w.part = "side of the coal"; shell(w, lambda d: RUBY, 27, 474.0, 56)


def scuttle(w):
    N = 60; RO = [(a, y) for a, y in ((1.6, -60), (2.5, 120), (3.75, 120), (4.7, -60), (3.14, -160))]
    def RR(y): return min(800 + 0.34 * (y + 590), math.sqrt(max(1, 1080 ** 2 - (abs(y) + 48) ** 2)) - 26)
    for k in range(11):
        y = GROUND + 52 + 88 * k; R = RR(y); lip = k == 10
        for i in range(N):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / N; o = np.array([math.sin(a), 0, math.cos(a)]); t = np.array([math.cos(a), 0, -math.sin(a)])
            if o[2] > 0.67: continue
            c = o * R + UP * y; near = min(np.linalg.norm(c - (np.array([math.sin(q), 0, math.cos(q)]) * RR(v) + UP * v)) for q, v in RO)
            if near < 128: continue
            tl = 0.16 * math.sin(7.3 * i + 3.1 * k); tm = 0.16 * math.sin(4.7 * i - 5.9 * k); w.part = "lip of the scuttle" if lip else "band of the scuttle" if k in (1, 9) else "beaten copper"; w.plate(c, W.unit(o - UP * 0.30 + t * tl + UP * tm) if not lip else W.unit(o * 0.5 + UP), t, (82, 44 if lip else 20, 2 * math.pi * R / N * 0.90), GOLD if lip or k in (1, 9) and i % 2 else JADE if k in (1, 9) else JADE if (i * 7 + k * 11) % 17 == 0 else W.BLUE)
    for q, v in RO:
        o = np.array([math.sin(q), 0, math.cos(q)]); c = o * (RR(v) - 12) + UP * v; n = W.unit(-o + UP * 0.3); w.part = "painted rose"; [w.ring(c + n * 8 * (3 - j), n, r, 20, 26, m, (JADE, RUBY, GOLD, RUBY)[j]) for j, (r, m) in enumerate(((104, 20), (76, 15), (48, 10), (20, 5)))]
    w.part = "handle of the scuttle"; w.rod([np.array([860 * math.cos(h), 330 + 590 * math.sin(h), -120.0]) for h in np.linspace(0.06, math.pi - 0.06, 34)], 40, 40, 62, GOLD); [w.ring(np.array([860 * math.cos(h), 330 + 590 * math.sin(h), -120.0]), np.array([-math.sin(h) * 860, 590 * math.cos(h), 0.0]) / math.hypot(math.sin(h) * 860, 590 * math.cos(h)), 58, 50, 24, 12, JADE if j % 2 else RUBY) for j, h in enumerate(np.linspace(math.pi / 2 - 0.42, math.pi / 2 + 0.42, 9))]
    w.part = "bit of coal"
    for i in range(46):
        a = 1.1 + (2 * math.pi - 2.2) * ((i * 0.618) % 1); r = 630 + 130 * ((i * 0.381) % 1); z = 22 + 7 * (i % 4); w.plate(np.array([math.sin(a) * r, GROUND + 26 + z / 2, math.cos(a) * r]), W.unit(np.array([math.sin(3 * i) * 0.7, 1, math.cos(5 * i) * 0.7])), W.unit(np.array([math.cos(i), 0, math.sin(i)])), (z * 1.4, z, z * 1.7), RUBY if i % 3 else JADE)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "Mrs. Pirie"; [w.ring(c + UP * (30 + 33 * j), UP, (96, 90, 82, 72, 58, 46)[j], 32, 30, (20, 19, 17, 15, 12, 10)[j], W.BLUE if j < 2 else GOLD if j == 2 else JADE) for j in range(6)]; w.part = "head scarf of Mrs. Pirie"; [w.ring(c + UP * (234 + 27 * j) + f * 6, UP, (52, 48, 32)[j], 26, 28, (12, 11, 8)[j], RUBY if j != 1 else GOLD) for j in range(3)]; w.plate(c + UP * 216 - f * 66, f, W.unit(UP + s), (34, 13, 34), RUBY); w.part = "ear of Mrs. Pirie"; [w.ring(c + UP * 306 + s * 50 * v, f, r, 15, 16, m, JADE if r > 30 else RUBY) for v in (-1, 1) for r, m in ((34, 10), (15, 5))]; w.part = "tail of Mrs. Pirie"; w.rod([c - f * 128 + UP * 20, c - f * 150 + s * 60 + UP * 14, c - f * 120 + s * 130 + UP * 14], 13, 13, 36, JADE)
    w.part = "basket of Mrs. Pirie"; g = c + s * 146 + f * 20; [w.ring(g + UP * (24 + 27 * j), UP, 44 + 7 * j, 25, 16, 11 + 2 * j, GOLD if j % 2 else W.BLUE) for j in range(3)]; w.rod([g + s * 58 * math.cos(h) + UP * (92 + 74 * math.sin(h)) for h in np.linspace(0.1, math.pi - 0.1, 8)], 12, 12, 26, GOLD); w.part = "arm of Mrs. Pirie"; w.rod([c + s * 62 + UP * 182, c + s * 112 + UP * 178, g + UP * 178], 16, 16, 34, JADE)
    p = np.array([385.0, GROUND + 24, 650.0]); w.part = "coal tongs"; [w.rod([p + X * (70 + 40 * v) + UP * 6, p + X * (70 + 62 * v) + UP * 130, p + X * (70 + 30 * v) + UP * 270, p + X * (70 + 6 * v) + UP * 330], 18, 18, 52, W.BLUE) for v in (-1, 1)]; w.ring(p + X * 70 + UP * 346, UP, 22, 26, 18, 8, GOLD); w.ring(p + X * 70 + UP * 392, Z, 30, 16, 14, 9, GOLD); [w.plate(p + X * (70 + 30 * v) + UP * 12, UP, X, (40, 13, 34), RUBY) for v in (-1, 1)]
    w.part = "little shovel"; q = p - X * 90 + Z * 20; [w.plate(q + X * 40 * (i - 1) + UP * (30 + 42 * j), W.unit(Z + UP * 0.25), UP, (38, 13, 40), W.BLUE if (i + j) % 2 else JADE) for i in range(3) for j in range(3)]; w.rod([q + UP * 150 - Z * 20, q + UP * 320 - Z * 60], 17, 17, 52, GOLD); w.ring(q + UP * 346 - Z * 66, Z, 26, 16, 14, 8, RUBY)
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "glass with a drop in it"; w.ring(q + UP * 5, UP, 24, 9, 24, 8, W.BLUE); [w.ring(q + UP * (22 + 23 * j), UP, 24 + 4 * j, 21, 12, 8, GOLD if j < 2 else W.BLUE) for j in range(4)]
    w.part = "bottom of the scuttle"; ground(w, lambda m, q: RUBY if (m * 3 + q * 2) % 9 == 0 else JADE if (m + 2 * q) % 11 == 0 else W.BLUE)


def build(w):
    coal(w)
    front(w)
    scuttle(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "edge of a face of the coal", "side of the coal", "head scarf of Mrs. Pirie", "Mrs. Pirie", "ear of Mrs. Pirie", "tail of Mrs. Pirie", "arm of Mrs. Pirie", "basket of Mrs. Pirie", "coal tongs", "little shovel", "glass with a drop in it", "painted rose", "handle of the scuttle", "lip of the scuttle", "band of the scuttle", "beaten copper", "bit of coal", "bottom of the scuttle")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flutter", "membrane": "Flames", "cytoplasm": ("Ash", "rays"), "sky": "Hearth"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Kitten", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
