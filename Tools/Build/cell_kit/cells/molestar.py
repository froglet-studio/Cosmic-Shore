"""An observatory at the bottom of a hill, underneath it, with the roof on."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "molestar"
SEED = 6322
NAME = "He Has Found One"
DESCRIPTION = "The core is what he can see. He is a mole. He has got a telescope that he sent away for, and he has had it down there for nine years, pointing at the ceiling. He has never told anybody that he can not see. Nobody has ever told him that he is under the ground. He writes it all down, he puts, cloudy. And he has done the maps, all round, he does them by feel, there is a root, and there is a pebble, and he has joined them up and there is a ladle and a goose and his Auntie. And then it was a Wednesday, at ten to three, and there was a light. It was right in the middle. It was green. He went ever so quiet. And it is a glow worm. He is called Hubert, he had only stopped on the end of it for a minute to do his shoe. And he looked down the wrong end, and there was a great big eye, and it was crying. Well, what would you do. He has kept still. He has done eleven years. He has a sandwich when it is cloudy. They have named it after the mole's mother, there was a do, there were people came from the university, and they all had a look, one after the other, and every one of them saw him in there, waving, and every one of them wrote it down as a star."
ORIGIN = {
    "maker": "a star at the end of a telescope",
    "today": "an observatory under the ground, kept by a mole who has found a glow worm",
    "needs": "a very large round view of a star with two small eyes in it, stars joined up with lines into pictures all the way round a cave, a mole from behind on a stool at a telescope, a lady mole with a note book and spectacles, a sandwich on a plate",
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


def view(w):
    Q = 0.062; S = (".......s.......", ".......s.......", "......sss......", "...s..sss..s...", "....sssssss....", "....ssssssss..."[:11] + "....", "..ssseessee"[:0] + "..sssssssssss..", "sssssessse" + "sssss", "..ssssessse"[:0] + "..sssessessss.."[:0] + "..ssssssssss" + "s..", "....sssssss....", "....sssssss....", "...s..sss..s...", "......sss......", ".......s.......", ".......s.......")
    S = list(S); S[7] = "sssssesssesssss"
    for j, r in enumerate(S):
        for i, ch in enumerate(r):
            if ch != ".": w.part = "eye of the star" if ch == "e" else "the star he found"; on(w, (7 - i) * Q, (7 - j) * Q, 0.0, (29, 25 if ch == "e" else 19, 29), RUBY if ch == "e" else GOLD, 501 if ch == "e" else 497)
    w.part = "smile of the star"; [on(w, 0.031 * 1.9 * i, -0.095 + 0.010 * i * i, 0.35 * i, (12, 25, 26), RUBY, 503) for i in (-1, 0, 1)]
    w.part = "edge of the view"; [on(w, 0.625 * math.cos(a), 0.625 * math.sin(a), a + math.pi / 2, (32, 28, 42), W.BLUE if i % 4 else JADE, 503) for i, a in enumerate(np.arange(44) * math.tau / 44)]
    w.part = "back of the view"; shell(w, lambda d: RUBY, 27, 474.0, 56)


SKY = ((((-3, 1), (-2, 0.4), (-1, 0.3), (0, 0), (0.3, -1.2), (2.2, -1.2), (2.5, 0.1)), ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3))), (((-2.6, 1.6), (-2, 0.8), (-1, -0.4), (0.4, -1.1), (2, -0.9), (2.9, 0.2), (0.6, 0.3)), ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 2))), (((-2.5, -1), (-1.4, 1), (0, -0.3), (1.4, 1), (2.5, -1)), ((0, 1), (1, 2), (2, 3), (3, 4))), (((0, 1.8), (-1.8, 0.2), (0, -1.6), (1.8, 0.2), (0, 0.2)), ((0, 1), (1, 2), (2, 3), (3, 0), (4, 0), (4, 2))), (((-1.2, 1.7), (1.0, 1.5), (-0.4, 0.2), (0.4, -0.1), (-1.3, -1.7), (1.4, -1.6)), ((0, 2), (1, 3), (2, 3), (2, 4), (3, 5), (0, 1))))


def picture(w, a, th, k, S=43.0, R=1006.0):
    h = np.array([math.sin(a), 0, math.cos(a)]); d = h * math.cos(th) + UP * math.sin(th); g = np.cross(UP, h); u = np.cross(d, g); tw = 0.5 * math.sin(2.7 * k); G, V = g * math.cos(tw) + u * math.sin(tw), u * math.cos(tw) - g * math.sin(tw); pts, ln = SKY[k % 5]; t = (GOLD, JADE, GOLD, RUBY)[k % 4]; t2 = (JADE, RUBY, RUBY, GOLD)[k % 4]
    if k % 2: G = -G
    P = [W.unit(d * R + G * S * x + V * S * y) * R for x, y in pts]
    w.part = "line between the stars"
    for i, j in ln:
        p, q = P[i], P[j]; L = np.linalg.norm(q - p); m = (p + q) / 2
        if L > 50: w.plate(m, W.unit(m), W.unit(q - p), (7, 12, L - 44), t2)
    w.part = "star on the map"
    for i, p in enumerate(P):
        o = W.unit(p); s1 = W.unit(np.cross(o, V)); z = 33 if i == k % len(P) else 25
        [w.plate(p - o * 3 * v, o, W.unit(s1 + np.cross(o, s1)), (z * 0.62, 16, z * 0.62), t) for v in (0,)]; [w.plate(p + (s1 * x + np.cross(o, s1) * y) * z * 0.80, o, W.unit(s1 * x + np.cross(o, s1) * y), (z * 0.24, 12, z * 0.72), t) for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))]


def cave(w):
    k = 0
    for q, th in enumerate((-0.30, -0.06, 0.18, 0.42, 0.66, 0.90)):
        n = int(math.tau * 1006 * math.cos(th) / 312)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n; k += 1
            if math.cos(a) * math.cos(th) < 0.46: picture(w, a, th, i * 3 + q * 2 + k // 9)
    M, R = 27, 1066.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 8 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "rock of the observatory"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), JADE if d[1] > 0.93 else W.BLUE)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "stool of the mole"; w.rod([c + UP * 4, c + UP * 58], 30, 30, 27, GOLD); w.ring(c + UP * 68, UP, 38, 18, 40, 11, GOLD); b = c + UP * 80; w.part = "back of the mole"; [w.ring(b + UP * (18 + 35 * j), UP, (76, 78, 68, 54)[j], 34, 30, (15, 15, 13, 11)[j], RUBY) for j in range(4)]; w.part = "head of the mole"; [w.ring(b + UP * (158 + 30 * j), UP, (46, 34)[j], 29, 28, (10, 8)[j], RUBY) for j in range(2)]; w.part = "night cap of the mole"; [w.ring(b + UP * (208 + 19 * j) + s * 10 * j, UP, (32, 24, 15)[j], 18, 22, (8, 7, 5)[j], (GOLD, JADE, GOLD)[j]) for j in range(3)]
    w.part = "arm of the mole"; w.rod([b + s * 68 + UP * 118, b + s * 116 + UP * 110 + f * 20, b + s * 124 + UP * 142 + f * 46], 24, 24, 34, RUBY); w.rod([b - s * 68 + UP * 118, b - s * 112 + UP * 84, b - s * 92 + UP * 50 + f * 30], 24, 24, 34, RUBY); w.part = "telescope of the mole"; e = b + s * 128 + UP * 166 + f * 50; ax = W.unit(f * 0.55 + UP * 0.8 - s * 0.05); [w.ring(e + ax * (31 * j - 30), ax, (13, 13, 18, 18, 24, 24)[j], 29, 11, (7, 7, 8, 8, 9, 9)[j], JADE if j % 2 == 0 else GOLD) for j in range(6)]; w.part = "legs of the telescope"; o = c + s * 150 + f * 76; [w.rod([o + s * x + f * z + UP * 6, o + s * x * 0.3 + f * z * 0.3 + UP * 190], 11, 11, 44, W.BLUE) for x, z in ((-44, -26), (44, -26), (0, 48))]
    p = np.array([395.0, GROUND + 24, 640.0]); w.part = "skirt of Lavinia"; [w.ring(p + UP * (18 + 34 * j), UP, (82, 76, 68)[j], 33, 30, (16, 15, 14)[j], GOLD) for j in range(3)]; w.part = "blouse of Lavinia"; [w.ring(p + UP * (120 + 34 * j), UP, (64, 52)[j], 33, 28, (13, 11)[j], JADE) for j in range(2)]; w.part = "head of Lavinia"; [w.ring(p + UP * (188 + 31 * j), UP, (46, 50, 38)[j], 30, 28, (10, 11, 9)[j], RUBY) for j in range(3)]; h = p + UP * 208; w.part = "snout of Lavinia"; [w.ring(h + Z * (74 + 24 * j) + UP * 2, Z, (19, 13)[j], 23, 19, (7, 6)[j], RUBY) for j in range(2)]; w.part = "nose of Lavinia"; w.plate(h + Z * 118 + UP * 2, Z, UP, (20, 15, 20), GOLD); w.part = "spectacles of Lavinia"; [w.ring(h + Z * 72 + X * 24 * v + UP * 28, Z, 14, 9, 8, 9, GOLD) for v in (-1, 1)]; w.plate(h + Z * 74 + UP * 32, Z, X, (7, 9, 14), GOLD)
    w.part = "arm of Lavinia"; w.rod([p - X * 64 + UP * 150, p - X * 100 + UP * 112 + Z * 30, p - X * 58 + UP * 108 + Z * 92], 23, 23, 34, JADE); w.rod([p + X * 64 + UP * 150, p + X * 102 + UP * 122 + Z * 30, p + X * 62 + UP * 122 + Z * 88], 23, 23, 34, JADE); w.part = "note book"; e = p + Z * 116 + UP * 128; nn = W.unit(Z * 0.5 + UP * 0.86); up = np.cross(X, nn) * -1; [w.plate(e + X * 32 * v, W.unit(nn + X * 0.15 * v), X, (76, 10, 60), W.BLUE) for v in (-1, 1)]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "plate of the glow worm"; w.ring(q + UP * 10, UP, 46, 10, 26, 13, W.BLUE); w.part = "sandwich of the glow worm"; [w.plate(q + UP * (28 + 21 * j), UP, W.unit(X + Z * 0.3), ((62, 60, 62)[j], 19 if j != 1 else 17, (72, 80, 72)[j]), (GOLD, JADE, GOLD)[j]) for j in range(3)]
    w.part = "floor of the observatory"; ground(w, lambda m, q: JADE if (m * 3 + q) % 7 in (0, 5) else GOLD if (m * 3 + q) % 7 in (2, 3) else W.BLUE)


def build(w):
    view(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the star", "smile of the star", "the star he found", "edge of the view", "back of the view", "telescope of the mole", "legs of the telescope", "night cap of the mole", "head of the mole", "arm of the mole", "back of the mole", "stool of the mole", "spectacles of Lavinia", "nose of Lavinia", "snout of Lavinia", "head of Lavinia", "note book", "arm of Lavinia", "blouse of Lavinia", "skirt of Lavinia", "sandwich of the glow worm", "plate of the glow worm", "star on the map", "line between the stars", "rock of the observatory", "floor of the observatory")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Orrery", "membrane": "Constellation", "cytoplasm": ("Star", "rings"), "sky": "Lanterns"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
