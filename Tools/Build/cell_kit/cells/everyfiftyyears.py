"""A cave by a foot path, with names all over it, on the ninth of June."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, turned, line

KEY = "everyfiftyyears"
SEED = 6256
NAME = "It Is the Same Hand Every Fifty Years"
DESCRIPTION = "The core is him. You are not meant to write on it, but they have, there is not a bit of that wall without a name on. And there is a lady who looks after it, she is called Iris, she is a Miss Pomfret, and she has written them all down in a book. It has taken her most of her life. And there was one that she kept coming to. It said, A. Fenn, 1704. And round the corner it said, A. Fenn, 1754. And there was an 1804. It was the same hand. It had got the same funny F. It was on the ninth of June, every time, and there was one for every fifty years. She thought, well, that cannot be. And she counted it up, and it was this year. It was a week on Thursday. So she took a chair, and a flask. She sat there all day. And at ten to five there was a sort of a scraping, and she got up, and there was nobody there. And she looked down. It was a tortoise. He had got a nail in his mouth. He said, afternoon. It is his walk. He goes round the hill. He had stopped to look at some flowers in about 1870. He did his name, and he did it very neat, and she gave him the lettuce out of her sandwich. He said, same time again? And she said that she did not think that she would be here. He looked at her for a good long while. And then he turned round, and he did another one, underneath. He did not hurry it. It was dark when he had done. It says, and Iris."
ORIGIN = {
    "maker": "a very old tortoise",
    "today": "a cave with names written on the wall, and one of them comes back every fifty years",
    "needs": "a very large round tortoise shell with a pattern of six sided plates, his head on a long neck at one side with a nail in his mouth, his feet, walls of rock that are covered with names and dates in big letters and a few hearts, one name in gold again and again, a lady from behind with a flask and a bun, a folding chair with a book on it, a lettuce sandwich",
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


FONT = {"A": ".#.#.#####.##.#", "B": "##.#.###.#.###.", "D": "##.#.##.##.###.", "E": "####..##.#..###", "F": "####..##.#..#..", "I": "###.#..#..#.###", "J": "..#..#..##.####", "M": "#.#####.##.##.#", "N": "##.#.##.##.##.#", "O": "####.##.##.####", "P": "####.#####..#..", "R": "##.#.###.#.##.#", "S": "####..###..####", "T": "###.#..#..#..#.", "Y": "#.##.#.#..#..#.", "0": "####.##.##.####", "1": ".#.##..#..#.###", "2": "###..#####..###", "4": "#.##.####..#..#", "5": "####..###..####", "7": "###..#..#.#..#.", "8": "####.#####.####", "9": "####.####..####", "<": "#.########.#...", " ": "." * 15}


def tortoise(w):
    def edge(a, b, t, wd):
        L = math.dist(a, b); m = max(1, round(L * 500 / 58)); [on(w, a[0] + (b[0] - a[0]) * (i + 0.5) / m, a[1] + (b[1] - a[1]) * (i + 0.5) / m, math.atan2(b[1] - a[1], b[0] - a[0]), (wd, 16, L * 500 / m * 0.90), t, 497) for i in range(m)]
    S = 0.27; w.part = "plate of the shell"
    for q in range(-2, 3):
        for r in range(-2, 3):
            if abs(q + r) > 2: continue
            cx, cy = S * 1.5 * q, S * 3 ** 0.5 * (r + q / 2); V = lambda k, z: (cx + S * z * math.cos(math.pi * k / 3), cy + S * z * math.sin(math.pi * k / 3))
            for k in range(6):
                a, b = V(k, 0.86), V(k + 1, 0.86); max(math.hypot(*a), math.hypot(*b)) < 0.90 and edge(a, b, W.BLUE, 26); a, b = V(k, 0.44), V(k + 1, 0.44); max(math.hypot(*a), math.hypot(*b)) < 0.88 and edge(a, b, GOLD, 30)
    w.part = "side of the shell"; shell(w, lambda d: JADE, 27, 474.0, 56)
    P = [np.array(p, float) for p in ((535, -250, 90), (590, -235, 120), (640, -200, 150), (680, -150, 178), (712, -96, 200))]; w.part = "neck of the tortoise"; [w.ring((a + b) / 2, W.unit(b - a), 44, np.linalg.norm(b - a) * 0.9, 28, 10, GOLD) for a, b in zip(P, P[1:])]; h = P[-1] + np.array([26, 30, 20]); D = W.unit(np.array([0.55, 0.10, 0.65])); w.part = "head of the tortoise"; [w.ring(h + D * 40 * j, D, (56, 58, 42)[j], 38, 30, (11, 11, 9)[j], GOLD) for j in range(3)]; s = W.unit(np.cross(UP, D)); w.part = "nail in his mouth"; w.rod([h + D * 112 - UP * 10 - s * 70, h + D * 112 - UP * 10 + s * 70], 14, 14, 46, RUBY); w.part = "look of the tortoise"; [w.ring(h + D * 46 + s * 82 * v + UP * 26, W.unit(s * v + D * 0.5), 14, 14, 14, 6, RUBY) for v in (-1, 1)]
    w.part = "foot of the tortoise"; [w.ring(np.array([x, GROUND + 50 + 36 * j, z]), UP, (62, 54, 50)[j], 35, 28, 11, GOLD) for x, z in ((470, 250), (-470, 250), (460, -290), (-460, -290)) for j in range(3)]


def wall(w):
    M, R = 27, 1005.0; bump = lambda a, th: 16 * math.sin(4 * a + 2 * math.sin(3 * th)) + 9 * math.sin(8 * th + 3 * a)
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 100))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + bump(a, th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24 or th > 1.42: continue
            t = np.cross(UP, o); w.part = "rock with names on"; w.plate(d * (r + 6), W.unit(d + t * 0.05 * math.sin(3 * i + k)), t, (math.pi * R / M * 0.93, 20, 2 * math.pi * R * cr / n * 0.93), (RUBY if (3 * i + 7 * k) % 8 == 0 else GOLD if (3 * i + 7 * k) % 8 == 4 else W.BLUE) if th > 0.55 else W.BLUE)
    def write(txt, a0, th, S, col, tilt=0.0):
        r = 952; n = len(txt) * 4 - 1; x = -n / 2.0 * S; w.part = "name of A. Fenn" if col == GOLD else "name on the wall"
        for m, ch in enumerate(txt):
            for q, b in enumerate(FONT[ch]):
                if b != "#": continue
                u, v = x + S * (4 * m + q % 3 + 0.5), S * (2 - q // 3) + tilt * (x + S * 4 * m); th2 = th + v / r; a = a0 + u / (r * math.cos(th)); o = np.array([math.sin(a), 0, math.cos(a)]); d = o * math.cos(th2) + UP * math.sin(th2); p = d * r
                if d[2] < 0.57 and p[1] > GROUND + 60: w.plate(p, d, np.cross(UP, o), (S * 0.93, 13, S * 0.93), col)
    for i, (y, a) in enumerate((("A FENN 1704", 1.50), ("A FENN 1754", 2.42), ("A FENN 1804", 3.86), ("A FENN 1854", 4.78))): write(y, a, -0.02 + 0.10 * (i % 2), 25, GOLD, 0.03 * (-1) ** i)
    N = ("TOM", "MAY", "J < M", "ROSE", "SID 1922", "ANN", "PAT", "JIM < JO", "BESS", "FRED", "NED 1815", "TED", "AMY", "DOT", "PIP", "JOE", "SAM", "MO < RAY", "IDA 1901", "BEN", "TESS", "ROY", "JEAN", "DAI", "PEN", "STAN", "RITA", "NAN", "BOB", "EMMA")
    for i, nm in enumerate(N): j = i % 5; write(nm, 1.12 + 0.70 * ((i // 5) + 0.42 * (j % 2)) + 0.05 * math.sin(5 * i), (-0.40, -0.24, 0.32, 0.52, 0.72)[j], (17, 16, 19, 18, 17)[j], (JADE, RUBY, W.BLUE, JADE, RUBY, JADE, W.BLUE)[(i * 3) % 7], 0.10 * math.sin(3 * i))


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "skirt of Miss Pomfret"; [w.ring(c + UP * (24 + 36 * j), UP, (64, 57, 50)[j], 35, 26, (14, 13, 12)[j], RUBY) for j in range(3)]; w.part = "coat of Miss Pomfret"; [w.ring(c + UP * (132 + 33 * j), UP, (45, 49, 45)[j], 32, 28, (10, 11, 10)[j], W.BLUE if j % 2 else RUBY) for j in range(3)]; w.part = "head of Miss Pomfret"; [w.ring(c + UP * (228 + 28 * j), UP, (30, 33)[j], 27, 27, 8, GOLD) for j in range(2)]; w.part = "bun of Miss Pomfret"; [w.ring(c + UP * (284 + 23 * j) - f * 6, UP, (31, 18)[j], 22, 26, (8, 5)[j], RUBY) for j in range(2)]
    w.part = "arm of Miss Pomfret"; w.rod([c + s * 56 + UP * 206, c + s * 104 + UP * 190 + f * 14, c + s * 136 + UP * 208 + f * 34], 18, 18, 38, RUBY); w.rod([c - s * 56 + UP * 206, c - s * 94 + UP * 168, c - s * 90 + UP * 132], 18, 18, 38, RUBY); w.part = "leaf of lettuce"; g = c + s * 160 + UP * 232 + f * 40; [w.plate(g + s * 20 * v + UP * 14, W.unit(f + s * 0.4 * v), W.unit(UP + s * 0.4 * v), (32, 11, 54), JADE) for v in (-1, 1)]; w.part = "flask of Miss Pomfret"; h = c - s * 88 + UP * 104; [w.ring(h - UP * 26 * j, UP, 16, 25, 17, 6, (JADE, GOLD, GOLD)[j]) for j in range(3)]
    p = np.array([385.0, GROUND + 24, 650.0]); w.part = "folding chair"; q = p + X * 26; [w.plate(q + X * 50 * (i - 1) + UP * 104, UP, X, (112, 15, 47), JADE) for i in range(3)]; [w.plate(q + X * 50 * (i - 1) - Z * 52 + UP * (142 + 50 * j), Z, UP, (47, 13, 47), JADE) for i in range(3) for j in range(2)]; [w.rod([q + X * 72 * v + Z * 48 * z + UP * 90, q + X * 72 * v - Z * 48 * z + UP * 4], 13, 13, 48, GOLD) for v in (-1, 1) for z in ((-1,) if v < 0 else (1,))]; [w.rod([q + X * 58 * v - Z * 48 * z + UP * 90, q + X * 58 * v + Z * 48 * z + UP * 4], 13, 13, 48, GOLD) for v in (-1, 1) for z in ((-1,) if v < 0 else (1,))]
    w.part = "book of names"; g = q + UP * 124 + Z * 8; [w.plate(g + X * 36 * v, W.unit(UP + X * 0.16 * v), X, (88, 16, 66), W.BLUE) for v in (-1, 1)]; [w.plate(g + X * 36 * v + UP * 15 + Z * (26 - 18 * j), W.unit(UP + X * 0.16 * v), X, (7, 7, 46), RUBY) for v in (-1, 1) for j in range(4)]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "sandwich"; [w.plate(q + X * 22 * v + UP * (8 + 16 * j), UP, X, ((64, 72, 58)[j], 13, 41), (GOLD, JADE, GOLD)[j]) for v in (-1, 1) for j in range(3)]
    w.part = "floor of the cave of names"; ground(w, lambda m, q: RUBY if (m * 3 + q) % 11 == 0 else GOLD if (m + 2 * q) % 9 == 0 else W.BLUE)


def build(w):
    tortoise(w)
    front(w)
    wall(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "plate of the shell", "side of the shell", "look of the tortoise", "nail in his mouth", "head of the tortoise", "neck of the tortoise", "foot of the tortoise", "head of Miss Pomfret", "bun of Miss Pomfret", "coat of Miss Pomfret", "skirt of Miss Pomfret", "arm of Miss Pomfret", "leaf of lettuce", "flask of Miss Pomfret", "book of names", "folding chair", "sandwich", "name of A. Fenn", "name on the wall", "rock with names on", "floor of the cave of names")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Nautilus", "membrane": "Script", "cytoplasm": ("Pencil", "streams"), "sky": "Foothills"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Hedgehog", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
