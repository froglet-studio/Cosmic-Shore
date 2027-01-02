"""A cave with a great many ways on, nine days in, at a corner."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "nothisstring"
SEED = 6310
NAME = "It Is Not His String"
DESCRIPTION = "The core is the map. Mr Tolland is making it. He has got a ball of string, he ties it on at the door, and he lets it out behind him, and he writes it all down, left, left, up a bit, bats. So that he can get home. He had used up nine miles of it. And on the ninth day he came round a corner and there was some string. He was very cross. He thought that he had been round in a ring. He picked it up and it was green. Well, his is red. And he stood there with it in his hand and it gave a sort of a twitch. She had got the other end of it. That was Miss Hester Quayle, she had come in from the other side of the hill, she had been let out from there since the Sunday week. She had got a map as well. It had got all of the bits that his had not. They put them down side by side on a stone, and they had a lamp each, and it fitted, all the way down, there was not a gap in it anywhere. It was finished. And neither of them said so. He said that he was not altogether happy about the bats. She said that she would like another look at that corner. They have got it all to wind in, that is eighteen miles, and you can not hurry string. They have tied it in a bow for the time being."
ORIGIN = {
    "maker": "two halves of a map",
    "today": "a cave where two people with string, one from each side, have met in the middle",
    "needs": "a very large round map with a red way and a green way that meet at a bow, round cave mouths all the way round a cave with red string and green string going from one to the next, a man from behind with a ball of string and a lamp, a lady with a map and a helmet, a tin with two mugs",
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


def chart(w):
    def line(P, t, part):
        w.part = part
        for a, b in zip(P, P[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / 0.075)); h = math.atan2(b[1] - a[1], b[0] - a[0]); [on(w, a[0] + (b[0] - a[0]) * (i + 0.5) / n, a[1] + (b[1] - a[1]) * (i + 0.5) / n, h, (24, 24, L / n * 440), t, 501) for i in range(n)]
    A = [(0.60, 0.20), (0.44, 0.20), (0.44, 0.42), (0.20, 0.42), (0.20, 0.24), (0.32, 0.08), (0.32, -0.14), (0.52, -0.14), (0.52, -0.32), (0.22, -0.32), (0.14, -0.04)]; B = [(-0.60, -0.24), (-0.44, -0.24), (-0.44, -0.44), (-0.16, -0.44), (-0.16, -0.26), (-0.34, -0.10), (-0.34, 0.08), (-0.54, 0.08), (-0.54, 0.28), (-0.30, 0.28), (-0.30, 0.46), (-0.04, 0.46), (-0.04, 0.26), (-0.14, 0.04)]
    line(A, RUBY, "his way on the map"); line(B, JADE, "her way on the map"); w.part = "bow on the map"
    for v, t in ((1, RUBY), (-1, JADE)): [on(w, v * (0.085 + 0.052 * math.cos(a)), 0.0 + 0.052 * math.sin(a) + 0.03, a + math.pi / 2, (17, 32, 25), t, 511) for a in np.arange(8) * math.tau / 8]; on(w, v * 0.05, -0.07, math.pi / 2 - 0.5 * v, (17, 32, 44), t, 511)
    on(w, 0.0, 0.02, 0.0, (28, 40, 28), W.BLUE, 515); w.part = "cross on the map"; [on(w, x, y, h, (13, 24, 48), W.BLUE, 501 + 9 * (h > 0)) for x, y in ((0.44, 0.02), (-0.06, -0.58), (0.02, 0.60)) for h in (0.8, -0.8)]
    w.part = "side of the map"; shell(w, lambda d: GOLD, 27, 474.0, 56)


def cave(w):
    R = 1010.0; P = []; k = 0
    for q, th in enumerate((-0.36, -0.10, 0.17, 0.44, 0.71, 0.98)):
        n = int(2 * math.pi * R * math.cos(th) / 236)
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (q % 2)) / n + 0.03 * math.sin(4 * i + q); y = th + 0.03 * math.sin(3 * i + 2 * q); h = np.array([math.sin(a), 0, math.cos(a)]); d = h * math.cos(y) + UP * math.sin(y); k += 1
            if d[2] > 0.52: continue
            g = np.cross(UP, h); u = np.cross(d, g); r = (74, 60, 68)[k % 3]; w.part = "mouth of a way on"; m = max(9, int(math.tau * r / 44)); [w.plate(d * R + (g * math.cos(b) + u * math.sin(b) * 1.12) * (r + 5 * math.sin(3 * j + k)), d, W.unit(-g * math.sin(b) + u * math.cos(b) * 1.12), (24 + 6 * (j % 2), 30, math.tau * r / m * 0.9), GOLD if j % 4 == 0 else W.BLUE) for j, b in enumerate(np.arange(m) * math.tau / m)]; w.part = "inside of a way on"; w.ring(d * (R + 32), d, r - 24, 24, 12, max(7, int(math.tau * (r - 24) / 40)), W.BLUE)
            P.append((d, a, y, q))
    w.part = "string"
    def run(d1, d2, t, sag, off):
        L = 960 * math.acos(max(-1, min(1, float(d1 @ d2)))); n = max(3, int(L / 44)); pts = []
        for i in range(n + 1): f = i / n; d = W.unit(d1 * (1 - f) + d2 * f); pts.append(d * (968 - 26 * math.sin(math.pi * f)) - UP * (sag * math.sin(math.pi * f) + off))
        w.part = "red string" if t == RUBY else "green string"; w.rod(pts, 11, 11, 44, t)
    for i, (d, a, y, q) in enumerate(P):
        for (e, b, z, p) in P[i + 1:]:
            c = math.acos(max(-1, min(1, float(d @ e)))); same = q == p
            if (same and c < 0.34) or (not same and p == q + 1 and c < 0.31 and (i * 7) % 3 == 0):
                x = (d + e)[0]
                if (d + e)[2] / 2 < 0.50: run(d, e, RUBY if x > 0 else JADE, 34 if same else 8, 8)
    M, R = 27, 1078.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th)
            if d[2] > 0.60 or d[1] * R < GROUND + 24: continue
            w.part = "rock of the string cave"; w.plate(d * R, d, np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), (RUBY if d[0] > 0 else JADE) if d[1] > 0.80 or (3 * i + 4 * k) % 12 == 0 else W.BLUE)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "boot of Mr Tolland"; [w.ring(c + s * 28 * v + UP * (18 + 34 * j), UP, 24, 33, 24, 8, GOLD) for v in (-1, 1) for j in range(2)]; w.part = "overall of Mr Tolland"; [w.ring(c + s * 27 * v + UP * 86, UP, 23, 33, 24, 8, RUBY) for v in (-1, 1)]; [w.ring(c + UP * (120 + 33 * j), UP, (57, 58, 56, 46)[j], 32, 27, (13, 13, 13, 11)[j], RUBY) for j in range(4)]; w.part = "pack of Mr Tolland"; [w.plate(c - f * 92 + s * 22 * v + UP * (150 + 38 * j), f, UP, (40, 44, 35), JADE if (j + (v > 0)) % 2 else W.BLUE) for v in (-1, 1) for j in range(2)]
    w.part = "head of Mr Tolland"; w.ring(c + UP * 246, UP, 31, 30, 26, 8, W.BLUE); w.part = "helmet of Mr Tolland"; [w.ring(c + UP * (270 + 19 * j), UP, (43, 35, 18)[j], 18, 26, (10, 8, 6)[j], GOLD) for j in range(3)]; w.part = "arm of Mr Tolland"; w.rod([c + s * 56 + UP * 220, c + s * 104 + UP * 192, c + s * 118 + UP * 222 + f * 16], 21, 21, 36, RUBY); w.rod([c - s * 56 + UP * 220, c - s * 104 + UP * 212 + f * 14, c - s * 120 + UP * 252 + f * 36], 21, 21, 36, RUBY)
    w.part = "ball of string"; e = c + s * 122 + UP * 268 + f * 20; [w.ring(e + W.unit(a) * 0, W.unit(a), r, 18, 14, 9, RUBY if i % 2 == 0 else W.BLUE) for i, (a, r) in enumerate(((UP + s * 0.2, 31), (s, 21)))]; w.part = "string in his hand"; e = c - s * 120 + UP * 268 + f * 40; w.rod([e, e + UP * 6 - s * 60 + f * 40, e + UP * 26 - s * 130 + f * 70], 10, 10, 34, JADE)
    p = np.array([395.0, GROUND + 24, 640.0]); w.part = "boot of Miss Quayle"; [w.ring(p + X * 28 * v + UP * (18 + 34 * j), UP, 24, 33, 24, 8, GOLD) for v in (-1, 1) for j in range(2)]; w.part = "overall of Miss Quayle"; [w.ring(p + X * 27 * v + UP * 86, UP, 23, 33, 24, 8, JADE) for v in (-1, 1)]; [w.ring(p + UP * (120 + 33 * j), UP, (57, 54, 56, 44)[j], 32, 27, (13, 12, 13, 10)[j], JADE) for j in range(4)]; w.part = "head of Miss Quayle"; w.ring(p + UP * 246, UP, 32, 32, 26, 8, W.BLUE); w.part = "hair of Miss Quayle"; [w.rod([p + X * 38 * v + UP * 256, p + X * 58 * v + UP * 214, p + X * 56 * v + UP * 172], 19, 19, 32, RUBY) for v in (-1, 1)]; w.part = "eye of Miss Quayle"; [w.plate(p + Z * 50 + X * 15 * v + UP * 250, Z, UP, (11, 9, 15), RUBY) for v in (-1, 1)]
    w.part = "helmet of Miss Quayle"; [w.ring(p + UP * (272 + 19 * j), UP, (43, 35, 18)[j], 18, 26, (10, 8, 6)[j], GOLD) for j in range(3)]; w.part = "lamp on a helmet"; w.ring(p + UP * 284 + Z * 60, Z, 13, 18, 12, 7, JADE); w.ring(c + UP * 284 + f * 60, f, 13, 18, 12, 7, JADE); w.part = "arm of Miss Quayle"; [w.rod([p + X * 55 * v + UP * 218, p + X * 104 * v + UP * 172 + Z * 14, p + X * 72 * v + UP * 158 + Z * 66], 21, 21, 36, JADE) for v in (-1, 1)]; w.part = "map in her hands"; m = p + Z * 88 + UP * 170; [w.plate(m + X * (-45 + 30 * i) + UP * (17 - 34 * j) + Z * 6 * (i % 2), W.unit(Z + UP * 0.35 + X * (0.25 if i % 2 else -0.25)), UP, (29, 8, 32), GOLD if (i + j) % 2 else W.BLUE) for i in range(4) for j in range(2)]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "flat stone"; w.ring(q + UP * 15, UP, 52, 28, 24, 13, W.BLUE); w.plate(q + UP * 33, UP, X, (82, 11, 82), GOLD); w.part = "mug on the stone"; [w.ring(q + X * 27 * v + UP * 54, UP, 15, 28, 9, 7, RUBY if v > 0 else JADE) for v in (-1, 1)]
    w.part = "floor of the string cave"; ground(w, lambda m, q: RUBY if (m * 3 + q) % 9 == 0 else JADE if (m * 3 + q) % 9 == 4 else W.BLUE)


def build(w):
    chart(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bow on the map", "his way on the map", "her way on the map", "cross on the map", "side of the map", "ball of string", "string in his hand", "lamp on a helmet", "helmet of Mr Tolland", "head of Mr Tolland", "arm of Mr Tolland", "pack of Mr Tolland", "overall of Mr Tolland", "boot of Mr Tolland", "eye of Miss Quayle", "map in her hands", "helmet of Miss Quayle", "hair of Miss Quayle", "head of Miss Quayle", "arm of Miss Quayle", "overall of Miss Quayle", "boot of Miss Quayle", "mug on the stone", "flat stone", "red string", "green string", "mouth of a way on", "inside of a way on", "rock of the string cave", "floor of the string cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Knot", "membrane": "Contours", "cytoplasm": ("Bolt", "streams"), "sky": "Coal"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
