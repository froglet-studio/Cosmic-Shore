"""A sea cave with a rail round it, where a mermaid is learning to walk."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, picture, line

KEY = "mermaidlegs"
SEED = 6407
NAME = "She Has Only Had Them since Tuesday"
DESCRIPTION = "The core is her feet. She will keep on looking at them. Nerys has only had them since Tuesday. There was a form. There was a small box on it about giving up your voice, and she did not tick that one, nobody had told her that you did not have to. And she has got ten toes, and she has named them. But they do not tell you everything. Nobody had said knees. She had thought that you did them both at the same time, like a tail, and she had gone all the way to the post office like that, hop, hop, hop, with everybody watching. So Mrs Tunnicliffe has got the bars out. She says, now that one, and now the other one, and do not look down. And Nerys had such a good go at it that she could not stop. You can see where she has been. It goes all the way round the walls, five times, and it goes over the bats. She has crossed them, that was a mistake. She has sat on them. And everybody has asked her if there is a prince. And there is not. She was under the quay one morning in the winter, looking up, and there was a man there. He was quite an old man. He sat down on a box by a little stove, and he took his boots off, and he put his feet up in front of it. And he said, ah. She has been thinking about it ever since."
ORIGIN = {
    "maker": "the soles of two feet, with ten toes",
    "today": "a sea cave, where a mermaid has got legs and is learning to walk",
    "needs": "a very large round picture of two bare feet, wobbly footprints going five times round the walls of a cave with shells between, a lady from behind with her arms out, a mermaid with legs between two bars, a tail over a rail, a small stove",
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


def feet(w):
    for v in (-1, 1):
        w.part = "sole of a foot"; Q = 0.074
        for j in range(12):
            y = 0.24 - j * Q; W0 = (0.20, 0.215, 0.21, 0.185, 0.155, 0.13, 0.12, 0.125, 0.14, 0.145, 0.135, 0.10)[j]; x0 = v * (0.30, 0.30, 0.305, 0.32, 0.34, 0.35, 0.35, 0.34, 0.325, 0.315, 0.31, 0.305)[j]; m = max(3, round(2 * W0 / Q)); [on(w, x0 - W0 + (i + 0.5) * 2 * W0 / m, y, 0.0, (2 * W0 / m * 460, 36, Q * 460), GOLD, 503) for i in range(m)]
        w.part = "toe"
        for i in range(5):
            r = (0.082, 0.052, 0.050, 0.047, 0.044)[i]; x = v * (0.125, 0.278, 0.395, 0.503, 0.595)[i]; y = (0.44, 0.46, 0.425, 0.36, 0.27)[i]; [on(w, x + r * a, y + r * b, 0.0, (r * 440, 38, r * 440), JADE, 504) for a in (-0.5, 0.5) for b in (-0.5, 0.5)]
        w.part = "nail on a toe"; on(w, v * 0.125, 0.48, 0.0, (34, 12, 26), GOLD, 529)
    w.part = "ring round the feet"; [on(w, 0.86 * math.cos(b), 0.86 * math.sin(b), b + math.pi / 2, (32, 40, 60), GOLD if i % 2 else JADE, 501) for i, b in enumerate(np.arange(38) * math.tau / 38)]
    w.part = "dark behind the feet"; shell(w, lambda d: RUBY, 27, 474.0, 56)


def cave(w):
    n, K = 33, 1.5
    for k in range(int(n * 5.4)):
        a = math.tau * k / n; y = -376 + 178 * k / n + 13 * math.sin(1.9 * k); v = 1 if k % 2 else -1; y += 26 * v; r = math.sqrt(1002.0 ** 2 - y ** 2); o = np.array([math.sin(a), 0, math.cos(a)])
        if math.cos(a) * r / 1002 > 0.51: continue
        t = 0.35 * math.sin(2.7 * k) + 0.12 * v; g = np.cross(UP, o); u = g * math.cos(t) + UP * math.sin(t); s = np.cross(u, o); c = o * r + UP * y; P = lambda x, z, d=0.0: c + (u * x + s * z) * K - o * d; T = (GOLD, JADE, RUBY)[(k // 2 + k // 23) % 3]
        w.part = "heel of a footprint"; w.plate(P(-25, 0), o, u, (24 * K, 16, 21 * K), T); w.part = "footprint"; w.plate(P(-5, 2 * v), o, u, (20 * K, 15, 17 * K), T); w.plate(P(16, 0), o, u, (30 * K, 16, 23 * K), T); w.part = "toe of a footprint"; [w.plate(P(36 - 1.6 * (i + 2), (6.7 * i + 0.4) * v), o, u, (5.4 * K, 14, (13 - 1.5 * (i + 2)) * K), T) for i in range(-2, 3)]
        if k % 2 == 0:
            y2 = y - 26 * v + 89; b = a + math.pi / n; r2 = math.sqrt(1004.0 ** 2 - y2 ** 2); o = np.array([math.sin(b), 0, math.cos(b)]); g = np.cross(UP, o); c2 = o * r2 + UP * y2
            if y2 < 650: w.part = "shell on the wall"; [w.plate(c2 + (g * math.cos(q) + UP * math.sin(q)) * 25, o, g * math.cos(q) + UP * math.sin(q), (14, 15, 38), (JADE, RUBY, GOLD)[(k // 2) % 3]) for q in np.linspace(0.35, 2.79, 5)]; w.plate(c2 - UP * 5, o, g, (13, 16, 28), (RUBY, GOLD, JADE)[(k // 2) % 3])
    M, R = 27, 1066.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 8 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "rock of the cave"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), JADE if d[1] > 0.93 else W.BLUE)


def front(w):
    c = np.array([-350.0, GROUND + 24, 720.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); P = lambda x, y, d=0.0: c + s * x + UP * y + f * d; w.part = "shoe of Mrs Tunnicliffe"; [w.plate(P(23 * v, 10, 6), UP, f, (27, 18, 48), RUBY) for v in (-1, 1)]; w.part = "leg of Mrs Tunnicliffe"; [w.ring(P(23 * v, 33), UP, 11, 25, 18, 6, GOLD) for v in (-1, 1)]; w.part = "uniform of Mrs Tunnicliffe"; [w.ring(P(0, 63 + 29 * j), UP, (64, 58, 50, 54, 42)[j], 28, 29, (13, 12, 10, 11, 9)[j], JADE) for j in range(5)]; w.part = "belt of Mrs Tunnicliffe"; w.plate(P(0, 121, -70), f, s, (13, 10, 54), GOLD); w.part = "head of Mrs Tunnicliffe"; w.ring(P(0, 216), UP, 29, 25, 25, 8, GOLD); w.part = "hair of Mrs Tunnicliffe"; w.ring(P(0, 239), UP, 35, 22, 30, 9, RUBY); w.plate(P(0, 254), UP, s, (44, 11, 44), RUBY); w.plate(P(0, 224, -48), f, s, (20, 15, 34), RUBY)
    w.part = "arm of Mrs Tunnicliffe"; [w.rod([P(56 * v, 172), P(100 * v, 162, 14), P(108 * v, 160, 70)], 20, 20, 31, JADE) for v in (-1, 1)]
    p = np.array([395.0, GROUND + 24, 635.0]); w.part = "foot of Nerys"; w.plate(p + X * 40 + Z * 22 + UP * 9, UP, W.unit(Z + X * 0.7), (24, 16, 52), GOLD); w.plate(p - X * 26 + Z * 30 + UP * 9, UP, W.unit(Z + X * 0.6), (24, 16, 52), GOLD); w.part = "leg of Nerys"; w.rod([p + X * 38 + UP * 22, p + X * 4 + UP * 64 + Z * 14, p + X * 14 + UP * 96], 19, 19, 25, GOLD); w.rod([p - X * 34 + UP * 22 + Z * 6, p - X * 40 + UP * 62 + Z * 16, p - X * 18 + UP * 96], 19, 19, 25, GOLD); w.part = "frock of Nerys"; [w.ring(p + UP * (112 + 28 * j), UP, (52, 44, 38, 40)[j], 27, 27, (11, 10, 8, 9)[j], RUBY) for j in range(4)]
    h = p + UP * 228; w.part = "head of Nerys"; [w.ring(h + UP * 23 * j, UP, 28, 22, 24, 8, GOLD) for j in range(2)]; w.part = "eye of Nerys"; [w.plate(h + Z * 45 + X * 13 * v + UP * 18, Z, UP, (10, 9, 13), RUBY) for v in (-1, 1)]; w.part = "mouth of Nerys"; w.plate(h + Z * 45 - UP * 3, Z, X, (8, 8, 10), RUBY); w.part = "hair of Nerys"; w.ring(h + UP * 45, UP, 33, 20, 30, 9, JADE); [w.plate(h + X * (47 + 4 * j) * v + UP * (22 - 25 * j) - Z * 8, X, UP, (36, 14, 23), JADE) for v in (-1, 1) for j in range(5)]; w.part = "shell in her hair"; w.plate(h + Z * 45 + X * 24 + UP * 47, Z, W.unit(UP + X * 0.4), (16, 10, 17), GOLD)
    w.part = "arm of Nerys"; [w.rod([p + X * 46 * v + UP * 196, p + X * 88 * v + UP * 168, p + X * 90 * v + UP * 128 + Z * 14], 16, 16, 28, GOLD) for v in (-1, 1)]; w.part = "bar"; [w.rod([p + X * 92 * v + UP * 108 + Z * z0, p + X * 92 * v + UP * 108 + Z * (z0 + 62)], 11, 11, 30, JADE) for v in (-1, 1) for z0 in (-60, 4)]; [w.rod([p + X * 92 * v + UP * 4 + Z * z0, p + X * 92 * v + UP * 100 + Z * z0], 11, 11, 31, JADE) for v in (-1, 1) for z0 in (-52, 58)]
    q = np.array([160.0, GROUND + 24, 735.0]); w.part = "rail for the tail"; w.rod([q - X * 44 + UP * 118, q + X * 44 + UP * 118], 9, 9, 29, GOLD); [w.rod([q + X * 50 * v + UP * 3, q + X * 50 * v + UP * 124], 10, 10, 30, GOLD) for v in (-1, 1)]; w.part = "tail on the rail"; [w.plate(q + Z * 12 + UP * (106 - 19 * j), Z, X, (18, 11, 58 - 9 * j), JADE if j % 2 else RUBY) for j in range(5)]; [w.plate(q + Z * 12 + X * 17 * v + UP * 13, Z, W.unit(UP - X * 0.9 * v), (17, 10, 31), JADE) for v in (-1, 1)]
    q = np.array([5.0, GROUND + 24, 750.0]); w.part = "stove"; [w.ring(q + UP * (16 + 27 * j), UP, 24, 25, 12, 9, RUBY) for j in range(2)]; w.plate(q + UP * 60, UP, X, (38, 10, 38), RUBY); w.part = "fire in the stove"; [w.plate(q + X * 9 * i + Z * 33 + UP * 24, Z, UP, (7, 6, 20 - 5 * abs(i)), GOLD) for i in (-1, 0, 1)]
    w.part = "floor of the cave"; ground(w, lambda m, q: JADE if (m * 3 + q) % 7 == 0 else RUBY if (m * 3 + q) % 7 == 3 else W.BLUE)


def build(w):
    feet(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "nail on a toe", "toe", "sole of a foot", "ring round the feet", "dark behind the feet", "belt of Mrs Tunnicliffe", "hair of Mrs Tunnicliffe", "head of Mrs Tunnicliffe", "arm of Mrs Tunnicliffe", "shoe of Mrs Tunnicliffe", "leg of Mrs Tunnicliffe", "uniform of Mrs Tunnicliffe", "eye of Nerys", "mouth of Nerys", "shell in her hair", "hair of Nerys", "head of Nerys", "arm of Nerys", "foot of Nerys", "leg of Nerys", "frock of Nerys", "bar", "rail for the tail", "tail on the rail", "fire in the stove", "stove", "toe of a footprint", "footprint", "heel of a footprint", "shell on the wall", "rock of the cave", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Starfish", "cytoplasm": ("Bubbles", "rings"), "sky": "Shallows"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Penguin", "element": "Mass", "count": 3},
    {"species": "Otter", "element": "Time", "count": 3},
    {"species": "Pike", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
