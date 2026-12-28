"""A cave for two, that has been fourteen degrees since the last ice age."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "caveheating"
SEED = 6091
NAME = "He Turns It Up and She Turns It Down"
DESCRIPTION = "The core is the thing on the wall that you turn. It says fourteen. It has always said fourteen. A cave is the same in the summer and in the winter, it is the one thing that everybody knows about a cave. But he feels the cold. He has got two jumpers on, and a hat with flaps, and he gets up about four times in an evening and he walks over to it, not looking at anybody, and he gives it a bit to the right. And then he sits down, and he says, that is better. And she is in shorts. She waits until he is asleep. She gives it a bit to the left, and she says that at last you can breathe in here. They have been married for forty-four years. There is a man called Geoff who comes once a year to service it. He knows. He put it in. There are pipes that go out of the back of it, very big ones, and they go right round the walls, and they are all done beautifully, with brackets, and he never joined them on to anything. He told one other person, in a pub. He said that it was the best day's work that he ever did."
ORIGIN = {
    "maker": "a dial on a wall",
    "today": "that is not joined on to anything",
    "needs": "a very large round dial with the number fourteen on it and a ring of marks that are violet on one side and cyan on the other, pipes that go out of it and all round the walls and stop at open ends, one side of the cave full of fires and hot water bottles and a chair with blankets, the other side full of fans and ice, a man seen from behind in a hat and a scarf, a fan on a stand, a cat in the exact middle, stones that hang",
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


def bands(w, teams, gap=170, start=130):
    for k in range(7):
        y0 = GROUND + start + gap * k; n = 36
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); y = y0 + 34 * math.sin(a * 2 + k * 0.6); R = math.sqrt(max(1, 1105 ** 2 - (abs(y) + 60) ** 2)) - 36
            if R < 560 or (o[2] > 0.66 and y < 540): continue
            w.part = "band of rock"; w.plate(o * R + UP * y, o, W.unit(np.cross(UP, o) + UP * 0.07 * math.cos(a * 2 + k * 0.6)), (92 - 14 * (i % 3), 36, 2 * math.pi * R / n * 0.90), teams[(k + i // 7) % len(teams)])


def dial(w):
    w.part = "number on the dial"; pixels(w, ["..#..#..#", ".##..#..#", "#.#..#..#", "..#..#..#", "..#..####", "..#.....#", "..#.....#", "..#.....#"], 0.070, 0.30, RUBY, 1.0, 514)
    w.part = "mark on the dial"
    for i in range(23): h = -0.66 + (math.pi + 1.32) * i / 22; r = 0.80; g = 92 if i % 2 == 0 else 54; on(w, r * math.cos(h), r * math.sin(h), h + 0, (32, 34, g), GOLD if i == 11 else (JADE if i < 11 else RUBY), 514)
    w.part = "edge of the dial"; [w.ring(Z * z, Z, r, 44, 34, 40, W.BLUE) for z, r in ((150, 540), (110, 552))]
    w.part = "face of the dial"; shell(w, lambda d: W.BLUE if d[2] < 0.35 else GOLD, 27, 474.0, 56)


def tube(w, P, r, t, n=9):
    for i, (p, q) in enumerate(zip(P, P[1:])):
        d = q - p; L = np.linalg.norm(d); d = d / L; o = W.unit(np.cross(d, UP if abs(d[1]) < 0.9 else X)); s = np.cross(d, o); [w.plate((p + q) / 2 + (o * math.cos(h) + s * math.sin(h)) * r, o * math.cos(h) + s * math.sin(h), d, (2 * math.pi * r / n * 0.90, 20, L * 0.95), t) for h in np.arange(n) * 2 * math.pi / n if 520 < np.linalg.norm((p + q) / 2 + (o * math.cos(h) + s * math.sin(h)) * r) < 1080]


def pipes(w):
    for v in (-1, 1):
        for k, y in enumerate((-60, 170, 400)):
            t = RUBY if v < 0 else JADE; R = 915 - 40 * k; A = [math.pi / 2 + 0.95, math.pi / 2 - 0.02, math.pi / 2 + 0.48][k]; w.part = "pipe"; s0 = np.array([v * (500 - 34 * k), y * 0.72, -60.0 - 10 * k]); S = [s0 + (np.array([v * (R - 90), y, -60.0]) - s0) * u for u in np.linspace(0.06, 1, 5)]; tube(w, S, 34, t); m = 15; a1 = 0.86
            for sgn, end in ((1, math.pi - 0.2), (-1, 0.86 + 0.05 * k)): B = [np.array([v * math.sin(a) * R, y, math.cos(a) * R]) for a in np.linspace(math.pi / 2 + 0.10 * sgn, end, m)]; tube(w, B, 34, t)
            e = np.array([v * math.sin(0.86 + 0.05 * k) * R, y, math.cos(0.86 + 0.05 * k) * R]); d = W.unit(np.array([-v * math.cos(0.86 + 0.05 * k), 0, math.sin(0.86 + 0.05 * k)])); w.part = "open end of a pipe"; w.ring(e + d * 30, d, 52, 30, 22, 12, GOLD)
            w.part = "bracket"; [w.plate(np.array([v * math.sin(a) * (R + 58), y, math.cos(a) * (R + 58)]), np.array([v * math.sin(a), 0, math.cos(a)]), UP, (30, 26, 116), W.BLUE) for a in np.arange(1.1, 3.0, 0.42)]


def sides(w):
    for v in (-1, 1):
        for i in range(11):
            a = 0.92 + 2.0 * i / 10; o = np.array([v * math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); c = o * (760 if i % 2 else 890) + UP * (GROUND + 26)
            if v < 0:
                if i % 3 == 0: w.part = "chair with a blanket"; w.plate(c + UP * 46, UP, s, (104, 40, 116), GOLD); w.plate(c + o * 50 + UP * 116, o, s, (120, 34, 116), RUBY); [w.plate(c + UP * 80 + s * 66 * g, s, o, (62, 24, 96), GOLD) for g in (-1, 1)]
                elif i % 3 == 1: w.part = "small fire"; [w.plate(c + UP * (34 + 16 * (j % 2)) + 28 * (o * math.cos(j * 0.9) + s * math.sin(j * 0.9)), o * math.cos(j * 0.9) + s * math.sin(j * 0.9), UP, (22, 16, 68 + 34 * (j % 2)), GOLD if j % 2 else RUBY) for j in range(7)]
                else: w.part = "hot water bottle"; w.plate(c + UP * 64, o, UP, (92, 36, 120), RUBY); w.plate(c + UP * 138, o, UP, (32, 26, 30), GOLD)
            else:
                if i % 3 == 0: w.part = "fan"; w.rod([c, c + UP * 120], 20, 20, 40, W.BLUE); w.ring(c + UP * 178, o, 60, 18, 14, 16, W.BLUE); [w.plate(c + UP * 178 + (UP * math.cos(h) + s * math.sin(h)) * 28, W.unit(o + 0.5 * (s * math.cos(h) - UP * math.sin(h))), UP * math.cos(h) + s * math.sin(h), (30, 12, 40), JADE) for h in np.arange(4) * math.pi / 2 + i]
                else: w.part = "block of ice"; [w.plate(c + UP * (36 + 62 * j) + s * (0 if j == 2 else 34 * g), W.unit(UP + 0.1 * s * g), s, (62, 60, 62), JADE if (j + g) % 2 else W.BLUE) for j in range(3) for g in ((-1, 1) if j < 2 else (1,))]


def front(w):
    c = np.array([-345.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); walker(w, c, f, 1.5, GOLD, W.BLUE, RUBY, (96, -10), "man"); s = np.cross(UP, f); w.part = "scarf of the man"; w.ring(c + UP * 246, UP, 40, 34, 20, 11, RUBY); w.rod([c - f * 54 + UP * 236 + s * 14, c - f * 66 + UP * 120 + s * 20], 34, 18, 56, RUBY)
    k = np.array([385.0, GROUND + 24, 650.0]); w.part = "fan on a stand"; w.ring(k + UP * 12, UP, 50, 22, 46, 12, W.BLUE); w.rod([k + UP * 24, k + UP * 170], 26, 26, 50, W.BLUE); e = W.unit(np.array([-0.35, 0.1, 1.0])); g = k + UP * 252; w.ring(g, e, 92, 26, 18, 20, W.BLUE); a = W.unit(np.cross(UP, e)); b = np.cross(e, a); [w.plate(g + (a * math.cos(h) + b * math.sin(h)) * 46, W.unit(e + 0.45 * (b * math.cos(h) - a * math.sin(h))), a * math.cos(h) + b * math.sin(h), (52, 15, 62), JADE) for h in np.arange(5) * 2 * math.pi / 5]; w.part = "middle of the fan"; w.plate(g + e * 16, e, a, (30, 26, 30), RUBY)
    b = np.array([20.0, GROUND + 24, 745.0]); w.part = "cat in the exact middle"; [w.ring(b + UP * (16 + 26 * j), UP, (34, 31, 24)[j], 25, 22, 11, W.BLUE) for j in range(3)]; w.ring(b + UP * 98, UP, 21, 32, 20, 9, GOLD); [w.plate(b + UP * 124 + X * 19 * v, Z, UP, (15, 13, 22), GOLD) for v in (-1, 1)]; w.rod([b + X * 44 + UP * 10 + Z * 20, b + X * 78 + UP * 18, b + X * 92 + UP * 48], 14, 14, 34, W.BLUE)
    w.part = "floor of the cave"; ground(w, lambda m, q: JADE if (m * 2 + q) % 6 == 0 else W.BLUE)


def build(w):
    dial(w)
    front(w)
    pipes(w)
    sides(w)
    hanging(w, low=0.80)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "number on the dial", "mark on the dial", "edge of the dial", "face of the dial", "scarf of the man", "hat of a man", "head of a man", "man", "leg of a man", "arm of a man", "middle of the fan", "fan on a stand", "cat in the exact middle", "open end of a pipe", "pipe", "bracket", "hot water bottle", "small fire", "chair with a blanket", "fan", "block of ice", "stone that hangs", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windcups", "membrane": "Threeturnsandstop", "cytoplasm": ("Snowflake", "whorl"), "sky": "Quarterpast"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Penguin", "element": "Time", "count": 3},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Cicada", "element": "Space", "count": 4},
]
HIVES = []
