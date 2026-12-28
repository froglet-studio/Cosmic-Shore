"""A very big cave by the sea, with one town on the floor of it and another one on the ceiling, at about nine o'clock."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "darklighthouse"
SEED = 6457
NAME = "It Shines Dark"
DESCRIPTION = "The core is the lamp. It is a lighthouse, and it is for the bats, so it hangs down, and it shines dark. It goes round, and wherever it goes you can not see your hand in front of your face, and they are ever so glad of it. They would be flying out into the afternoon, otherwise. It is Mr Pip who does it. He goes down to the top at sunset and he gives it a polish. And there is the other one, on the floor, that is only the ordinary sort, and a Miss Trewin has that. She goes up to the top. And they had never met. You would not. He can not see a thing in hers, and she can not see a thing in his. But they go round, the pair of them, and on the stroke of nine they go across each other. And there is a place, out on a rock, where it is not the one and it is not the other. It is about as big as a table. It is the colour that you get just after tea. And he had looked at that every night for eleven years, and he thought, I wonder. And she had been wondering as well, she had brought a flask. They have put out two chairs. He hangs off the back of his. It is only four seconds, and then it is a minute and ten until it comes round. They have got as far as the names of their sisters. Last night they both of them forgot to wind it up. It stopped just there."
ORIGIN = {
    "maker": "the lamp of a lighthouse that hangs from the roof",
    "today": "a cave with two lighthouses in it, and one of them shines dark",
    "needs": "a very large lamp with rings of glass, a striped lighthouse that comes down to it from the roof, a town upside down on the ceiling, an ordinary lighthouse and a town on the floor, a beam of light and a beam of dark that meet on a rock, a table with two chairs, a lady, a bat, a flask, bats, the sea",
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




def ledges(w, thing, gap, rock, crown):
    """Rows of one thing all the way round on ledges, with the rock of the cave behind them."""
    for q, y in enumerate((-396, -264, -132, 0, 132, 264, 396, 528)):
        r = math.sqrt(1002.0 ** 2 - (y + 100 if y > 0 else y) ** 2); n = int(math.tau * r / gap)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n
            if math.cos(a) * r / 1002 < 0.51: thing(w, a, y, i + q * 3)
        m = int(math.tau * r / 92); w.part = "ledge"
        for i in range(m):
            a = math.tau * i / m
            if math.cos(a) * r / 1002 < 0.54: o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * (r - 4) + UP * (y - 7), UP, np.cross(UP, o), (50, 12, 86), W.BLUE)
    M, R = 27, 1078.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 8 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = rock; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), crown if d[1] > 0.93 else W.BLUE)


def picture(w, rows, teams, Q=0.084):
    """Filled squares on the core: one letter a square, a dot for none."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            x, y = (6 - i) * Q, (6 - j) * Q
            if ch == "." or math.hypot(x, y) > 0.77: continue
            t, w.part = teams[ch]; on(w, x, y, 0.0, (Q * 460, 36, Q * 460), t, 503)


def tube(w, pts, r, n, long, thick, colour, step=36.0):
    """Rings along a smooth line through pts; r and colour are asked at 0 to 1 along it."""
    p = np.array(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); line = []
    for i in range(1, len(p) - 2):
        for t in np.arange(0, 1, 0.05): line.append(0.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    line = np.array(line + [p[-2]]); far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]); k = int(far[-1] / step)
    for j in range(k):
        s = (j + 0.5) / k; a, c, b = [np.array([np.interp(x * far[-1], far, line[:, i]) for i in range(3)]) for x in (s - 0.3 / k, s, s + 0.3 / k)]; w.ring(c, W.unit(b - a), r(s), long, thick, n, colour(s, j))


def roof(w, name, colour):
    """Large stones laid over the top, with the sky between them."""
    w.part = name
    for m in range(7):
        v = 0.1 + 0.16 * m; n = max(5, int(math.tau * 1145 * math.sin(v) / 178))
        for q in range(n): a = math.tau * (q + 0.5 * (m % 2)) / n; d = np.array([math.sin(v) * math.cos(a), math.cos(v), math.sin(v) * math.sin(a)]); w.plate(d * 1146, d, np.cross(UP, d), (170, 16, 168), colour(m, q))


MEET = np.array([215.0, -300, 800])


def lamp(w):
    def colour(d):
        y = d[1]; k = int((y + 1) * 9.99); return GOLD if k in (3, 16) else JADE if k % 2 else W.BLUE
    w.part = "lamp of the hanging lighthouse"; shell(w, colour, 40, 484.0, 62); w.part = "frame round the lamp"; [w.rod([np.array([math.cos(a) * math.cos(q), math.sin(q), math.sin(a) * math.cos(q)]) * 528 for q in np.linspace(-1.2, 1.25, 22)], 18, 30, 52, RUBY) for a in np.arange(10) * math.tau / 10 + math.pi / 10]
    w.part = "hanging lighthouse"; [w.ring(UP * (574 + 47 * j), UP, 172 + 7 * j, 43, 27, 18, GOLD if j % 4 < 2 else RUBY) for j in range(11)]; w.part = "gallery of the hanging lighthouse"; w.ring(UP * 540, UP, 236, 14, 74, 22, JADE); [w.plate(np.array([272 * math.cos(b), 512, 272 * math.sin(b)]), np.array([math.cos(b), 0, math.sin(b)]), UP, (9, 9, 42), JADE) for b in np.arange(22) * math.tau / 22]; w.ring(UP * 488, UP, 272, 10, 10, 26, JADE)


def beam(w, a, b, r0, r1, T, name):
    """Four long edges and the hoops between them, from a to b."""
    w.part = name; f = W.unit(b - a); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); L = np.linalg.norm(b - a); n = max(3, int(L / 52))
    for j in range(n):
        t = (j + 0.5) / n; r = r0 + (r1 - r0) * t; [w.plate(a + f * L * t + (s * math.cos(q) + u * math.sin(q)) * r, s * math.cos(q) + u * math.sin(q), f, (10 + 14 * t, 8, L / n * 0.8), T) for q in np.arange(5) * math.tau / 5 + 0.35 * j]


def house(w, p, up, f, h, T, U, name):
    """A small house h high that stands at p with up for its own way up."""
    s = np.cross(up, f); w.part = "window of " + name; [w.plate(p + up * 0.36 * h + f * 0.37 * h + s * 0.17 * h * v, f, up, (0.13 * h, 0.07 * h, 0.17 * h), U) for v in (-1, 1)]; w.part = "wall of " + name; w.plate(p + up * 0.27 * h, up, s, (0.64 * h, 0.5 * h, 0.76 * h), T); w.part = "roof of " + name; [w.plate(p + up * 0.71 * h + s * 0.23 * h * v, W.unit(up * 0.8 + s * v), f, (0.6 * h, 0.09 * h, 0.8 * h), RUBY if T != RUBY else GOLD) for v in (-1, 1)]; w.part = "chimney of " + name; w.plate(p + up * 0.92 * h + s * 0.3 * h - f * 0.2 * h, f, up, (0.12 * h, 0.12 * h, 0.3 * h), U)


def bat(w, p, f, h, T, spread=1.0):
    f = W.unit(np.array(f, float)); s = W.unit(np.cross(UP, f)); w.part = "bat"; w.plate(p, f, UP, (0.24 * h, 0.2 * h, 0.4 * h), T); w.part = "ear of a bat"; [w.plate(p + UP * 0.3 * h + s * 0.08 * h * v, f, UP, (0.08 * h, 0.08 * h, 0.16 * h), T) for v in (-1, 1)]; w.part = "wing of a bat"
    for v in (-1, 1): [w.plate(p + s * v * (0.29 + 0.27 * j) * h * spread + UP * (0.11 - 0.09 * j) * h, f, W.unit(s * v + UP * (0.3 - 0.75 * j)), ((0.34, 0.22)[j] * h, 0.07 * h, 0.27 * h), T) for j in range(2)]


def towns(w):
    k = 0
    for m in range(5):
        v = 0.27 + 0.2 * m; n = int(math.tau * math.sin(v) * 1125 / (150 + 9 * m))
        for q in range(n):
            a = math.tau * (q + 0.5 * (m % 2)) / n + 0.08 * math.sin(5 * q); d = np.array([math.sin(v) * math.cos(a), math.cos(v), math.sin(v) * math.sin(a)]); k += 1; g = W.unit(np.array([-math.sin(a + k), 0, math.cos(a + k)])); up = W.unit(-d * 0.6 - UP); g = W.unit(g - up * (g @ up)); house(w, d * 1105, up, g, 92 + 26 * math.sin(2.7 * k), (JADE, GOLD, W.BLUE, JADE)[k % 4], RUBY if k % 4 != 1 else JADE, "a house on the ceiling")
            w.part = "ceiling"; w.plate(d * 1128, d, np.cross(UP, d), (138, 18, 138), W.BLUE)
    n = 26
    for q in range(n):
        a = math.tau * (q + 0.5) / n; o = np.array([math.sin(a), 0, math.cos(a)])
        if o[2] > 0.84: continue
        for t, (r, y) in enumerate(((890, -555), (965, -430))):
            b = a + 0.12 * t; o = np.array([math.sin(b), 0, math.cos(b)]); house(w, o * r + UP * y, UP, -o, 112 + 24 * math.sin(3.1 * q + t), (GOLD, W.BLUE, JADE, GOLD)[(q + 2 * t) % 4], RUBY if (q + 2 * t) % 4 != 0 else JADE, "a house on the floor"); w.part = "cliff"; w.plate(o * (r + 8) + UP * (y - 28), W.unit(UP - o * 0.2), np.cross(UP, o), (120, 42, math.tau * r / n - 14), W.BLUE)
    for k in range(48):
        a = 2.39996 * k; y = 330 - 11 * k; r = 760 + 190 * math.sin(1.7 * k)
        if math.sin(a) < 0.72: bat(w, np.array([r * math.cos(a), y, r * math.sin(a)]), (math.sin(3 * k), 0.2, math.cos(2 * k)), 78 + 16 * math.sin(k), RUBY if k % 3 else JADE, 0.85 + 0.15 * math.sin(2 * k))


def pillars(w):
    """Stone that has grown up and stone that has grown down, and they have met."""
    w.part = "pillar of the cave"
    for k in range(9):
        a = 0.62 + (math.tau - 1.24) * k / 8; o = np.array([math.sin(a), 0, math.cos(a)]); waist = 60 * math.sin(2.1 * k)
        for j in range(21): y = -385 + 38 * j; r = 40 + 62 * (abs(y - waist) / 400) ** 1.7 + 7 * (j % 2); w.ring(o * (935 - 0.00016 * y * y) + UP * y, UP, r, 35, 24, 10, GOLD if j % 5 == k % 5 else W.BLUE)


def floor_of(w):
    p = np.array([-430.0, GROUND + 6, 560.0]); w.part = "lighthouse on the floor"; [w.ring(p + UP * (22 + 41 * j), UP, 74 - 4.5 * j, 38, 20, 12, RUBY if j % 4 < 2 else W.BLUE) for j in range(9)]; w.part = "gallery of the lighthouse on the floor"; w.ring(p + UP * 385, UP, 50, 11, 34, 13, GOLD); top = p + UP * 424; w.part = "lamp of the lighthouse on the floor"; w.plate(top, Z, UP, (44, 44, 50), GOLD); w.part = "roof of the lighthouse on the floor"; [w.ring(top + UP * (38 + 18 * j), UP, 42 - 18 * j, 16, 30 - 8 * j, 10 - 3 * j, RUBY) for j in range(2)]
    beam(w, top + W.unit(MEET - top) * 60, MEET + UP * 62 - W.unit(MEET - top) * 60, 18, 40, GOLD, "beam of light"); a = np.array([120.0, 60, 520]); beam(w, a, MEET + UP * 98, 18, 42, JADE, "beam of dark")
    for a in (math.pi * 0.0, math.pi): d = np.array([math.cos(a + 0.15), 0.12, -math.sin(a + 0.15) * 0.5]); d = W.unit(d); beam(w, d * 560, d * 1010, 60, 150, JADE, "beam of dark")
    w.part = "rock in the sea"; [w.ring(MEET + UP * (-24 - 38 * j), UP, 92 + 8 * j + 9 * (j % 2), 36, 34, 12, W.BLUE) for j in range(7)]; [w.plate(MEET + (X * math.cos(b) + Z * math.sin(b)) * R + UP * -2, UP, -X * math.sin(b) + Z * math.cos(b), (44, 12, math.tau * R / m - 5), W.BLUE) for R, m in ((24, 4), (73, 9)) for b in np.arange(m) * math.tau / m]
    w.part = "table for two"; w.plate(MEET + UP * 62, UP, X, (52, 9, 52), RUBY); w.rod([MEET + UP * 8, MEET + UP * 56], 11, 11, 24, RUBY); w.part = "flask"; w.plate(MEET + UP * 81, Z, UP, (13, 13, 27), JADE)
    for v in (-1, 1):
        c = MEET + X * 60 * v; w.part = "chair"; w.plate(c + UP * 38, UP, X, (32, 8, 32), GOLD); w.plate(c + X * 17 * v + UP * 64, X, UP, (32, 8, 48), GOLD); [w.plate(c + X * 12 * e + Z * 12 * g + UP * 20, Z, UP, (6, 6, 30), GOLD) for e in (-1, 1) for g in (-1, 1)]
    c = MEET - X * 58; w.part = "Miss Trewin"; [w.plate(c + UP * y, Z, UP, (b, 24, 24), T) for y, b, T in ((58, 28, RUBY), (83, 24, RUBY), (106, 20, W.BLUE))]; w.plate(c + UP * 121, UP, X, (30, 8, 30), RUBY); w.part = "Mr Pip"; c = MEET + X * 82 + UP * 70; w.plate(c, X, UP, (27, 15, 48), RUBY); w.plate(c - UP * 36, X, UP, (22, 20, 20), RUBY); [w.plate(c - UP * 52 + Z * 8 * v, X, UP, (7, 7, 14), RUBY) for v in (-1, 1)]
    w.part = "sea in the cave"; ground(w, lambda m, q: JADE if (m * 2 + q) % 5 in (0, 1) else W.BLUE)


def build(w):
    lamp(w)
    floor_of(w)
    pillars(w)
    towns(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "Miss Trewin", "Mr Pip", "flask", "table for two", "chair", "rock in the sea", "lamp of the lighthouse on the floor", "beam of light", "beam of dark", "gallery of the lighthouse on the floor", "roof of the lighthouse on the floor", "lighthouse on the floor", "frame round the lamp", "lamp of the hanging lighthouse", "gallery of the hanging lighthouse", "hanging lighthouse", "bat", "ear of a bat", "wing of a bat", "window of a house on the ceiling", "wall of a house on the ceiling", "roof of a house on the ceiling", "chimney of a house on the ceiling", "window of a house on the floor", "wall of a house on the floor", "roof of a house on the floor", "chimney of a house on the floor", "pillar of the cave", "cliff", "ceiling", "sea in the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Bats", "cytoplasm": ("Gull", "braid"), "sky": "Veil"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Osprey", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Pelican", "element": "Charge", "count": 3},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
