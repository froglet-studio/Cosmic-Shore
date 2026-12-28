"""A town of trolls, inside a mountain, on a Sunday, since about a quarter past two."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "trollstools"
SEED = 6355
NAME = "Everybody Is Standing on Something"
DESCRIPTION = "The core is a glass with nothing the matter with it. You put it over the top, and you slide a post card in under, and you take it to the door. That is all it is. Anybody can do it. And there are a hundred and forty trolls in this mountain, and the smallest of them can throw a cow, and every one of them is standing on a stool. It came out from behind the clock. Grizel saw it. She did not scream, she said, it was more of a remark. It was heard in Norway. So they rang for a knight. He came directly, he left his dinner. He has done ogres. He has done a thing in a lake. And he came in with his sword out and he said, where is the beast, and they all pointed. And he had a look at it. And he asked very quietly if there was another stool. So that is where they have got to. It is ten to five. There is the glass, and there is a very nice post card of a donkey, and it is in the middle of the floor, and nobody is going to go first. The spider has got up on a cotton reel. It is only a little one. It was looking for the way out. It came round the clock and there was a mountain with feet, all along one side, and it has not dared look down since."
ORIGIN = {
    "maker": "a glass and a post card with a spider in it",
    "today": "a town of trolls who are all on stools because of a spider",
    "needs": "a very large round picture of a drinking glass upside down over a spider, trolls standing on stools all the way round a cave with their hands up, a very large troll from behind on a very small stool, a knight in armour on a stool, a small spider on a cotton reel",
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


def glass(w):
    line = lambda x, y, x2, y2, T, wd=30, r=504: [on(w, x + (x2 - x) * (i + 0.5) / n, y + (y2 - y) * (i + 0.5) / n, math.atan2(y2 - y, x2 - x), (wd, 30, math.hypot(x2 - x, y2 - y) / n * 500), T, r) for n in [max(1, round(math.hypot(x2 - x, y2 - y) / 0.075))] for i in range(n)]
    w.part = "side of the glass"; [line(0.31 * v, 0.50, 0.41 * v, -0.36, GOLD, 36) for v in (-1, 1)]; w.part = "bottom of the glass"; [line(-0.33, y, 0.33, y, GOLD, 32) for y in (0.545, 0.61)]; w.part = "rim of the glass"; line(-0.46, -0.40, 0.46, -0.40, GOLD, 34, 506); w.part = "shine on the glass"; line(-0.235, 0.40, -0.28, 0.06, W.BLUE, 24); line(-0.29, -0.04, -0.30, -0.14, W.BLUE, 24)
    w.part = "post card"; [on(w, 0.075 * i, -0.485 - 0.065 * j, 0.0, (31, 24, 36), RUBY if j else W.BLUE, 502) for i in range(-6, 7) for j in range(2) if math.hypot(0.075 * i, 0.485 + 0.065 * j) < 0.67]
    w.part = "body of the spider"
    for i in range(-3, 4):
        for j in range(-3, 4):
            if math.hypot(i, j) < 3.3 and not (j == 1 and abs(i) == 1): on(w, 0.05 * i, -0.06 + 0.05 * j, 0.0, (24, 28, 24), RUBY, 504)
    w.part = "eye of the spider"; [on(w, 0.05 * v, -0.01, 0.0, (25, 36, 25), GOLD, 508) for v in (-1, 1)]; w.part = "leg of the spider"
    for v in (-1, 1):
        for y0, x1, y1, x2, y2 in ((0.02, 0.24, 0.13, 0.27, 0.02), (-0.03, 0.27, -0.04, 0.32, -0.14), (-0.09, 0.25, -0.15, 0.30, -0.27), (-0.14, 0.18, -0.22, 0.20, -0.32)): line(0.17 * v, y0, x1 * v, y1, RUBY, 15, 502); line(x1 * v, y1, x2 * v, y2, RUBY, 15, 502)
    w.part = "dark behind the glass"; shell(w, lambda d: JADE, 27, 474.0, 56)


def troll(w, a, y, k):
    r = math.sqrt(1002.0 ** 2 - (y + 60) ** 2); o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o); t, t2 = ((RUBY, GOLD), (JADE, GOLD), (RUBY, JADE), (GOLD, RUBY), (JADE, RUBY), (RUBY, GOLD), (GOLD, JADE))[k % 7]; c = o * r + UP * y; m = (k + k // 7) % 5
    w.part = "stool of a troll"; w.plate(c + UP * 27, UP, g, (32, 7, 40), W.BLUE); [w.plate(c + g * 14 * v + UP * 12, o, W.unit(UP - g * 0.18 * v), (6, 8, 23), W.BLUE) for v in (-1, 1)]; w.part = "troll on a stool"; [w.plate(c + g * 10 * v + UP * 38, o, UP, (13, 18, 14), t) for v in (-1, 1)]; w.plate(c + UP * 57, o, g, (24, 28, 44), t2); w.plate(c + UP * 78, o, g, (18, 27, 50), t2); h = c + UP * 102; w.plate(h, o, g, (28, 26, 34), t)
    w.part = "ear of a troll"; [w.plate(h + g * 24 * v + UP * 2, o, W.unit(g + UP * 0.35 * v), (11, 9, 15), t) for v in (-1, 1)]; w.part = "nose of a troll"; w.plate(h - o * 19 - UP * 1, o, UP, (10, 11, 13), t); w.part = "eye of a troll"; [w.plate(h - o * 16 + g * 10 * v + UP * 7, o, UP, (9, 7, 10), t2) for v in (-1, 1)]; w.part = "arm of a troll"
    if m in (0, 3): [w.plate(c + g * 33 * v + UP * 92, o, W.unit(UP + g * 0.4 * v), (11, 14, 38), t) for v in (-1, 1)]
    elif m == 1: [w.plate(h + g * 15 * v - UP * 15 - o * 20, o, W.unit(UP - g * 0.5 * v), (12, 11, 20), t) for v in (-1, 1)]
    elif m == 2: w.plate(c + g * 42 + UP * 76, o, W.unit(g - UP * 0.5), (11, 14, 36), t); w.plate(c - g * 30 + UP * 66, o, UP, (11, 14, 34), t)
    else: [w.plate(c + g * 31 * v + UP * 62, o, W.unit(UP - g * 0.3 * v), (11, 14, 36), t) for v in (-1, 1)]; w.part = "hair of a troll"; [w.plate(h + g * 9 * i + UP * 23, o, W.unit(UP + g * 0.3 * i), (6, 9, 18), t2) for i in (-1, 0, 1)]


def cave(w):
    k = 0
    for q, y in enumerate((-396, -242, -88, 66, 220, 374, 528, 676)):
        r = math.sqrt(1002.0 ** 2 - (y + 60) ** 2); n = int(math.tau * r / 128)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n; k += 1
            if math.cos(a) * r / 1002 < 0.51: troll(w, a, y, i * 5 + q * 3 + k // 11)
        m = int(math.tau * r / 92); w.part = "street of the trolls"
        for i in range(m):
            a = math.tau * i / m
            if math.cos(a) * r / 1002 < 0.54: o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * r + UP * (y - 12 + 3 * math.sin(2.1 * i)), W.unit(UP + o * 0.08 * math.sin(1.7 * i)), np.cross(UP, o), (76, 14, 86), W.BLUE)
    M, R = 27, 1072.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 8 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "rock of the mountain"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), RUBY if d[1] > 0.93 else W.BLUE)


def stool(w, c, high, wide, T):
    w.ring(c + UP * high, UP, wide * 0.55, 16, wide * 0.7, 9, T); w.plate(c + UP * high, UP, X, (wide * 0.32, 14, wide * 0.32), T); [w.rod([c + (X * math.cos(b) + Z * math.sin(b)) * wide * 0.62 + UP * (high - 14), c + (X * math.cos(b) + Z * math.sin(b)) * wide * 0.86 + UP * 4], 13, 13, 30, T) for b in (0.7, 2.44, 3.84, 5.58)]


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "very small stool"; stool(w, c, 56, 62, GOLD); c = c + UP * 66; w.part = "foot of Grizel"; [w.plate(c + s * 24 * v + UP * 14, UP, f, (34, 22, 54), JADE) for v in (-1, 1)]; [w.ring(c + s * 26 * v + UP * 40, UP, 12, 28, 20, 6, JADE) for v in (-1, 1)]; w.part = "skirt of Grizel"; [w.ring(c + UP * (70 + 31 * j), UP, (84, 80)[j], 30, 32, (16, 15)[j], RUBY) for j in range(2)]; w.part = "back of Grizel"; [w.ring(c + UP * (134 + 33 * j), UP, (80, 78, 62)[j], 32, 34, (15, 15, 12)[j], GOLD) for j in range(3)]
    h = c + UP * 232; w.part = "head of Grizel"; [w.ring(h + UP * 28 * j, UP, (42, 40)[j], 27, 30, (10, 10)[j], JADE) for j in range(2)]; w.part = "ear of Grizel"; [w.plate(h + s * 74 * v + UP * 16, f, W.unit(s + UP * 0.35 * v), (26, 14, 32), JADE) for v in (-1, 1)]; w.part = "bun of Grizel"; w.ring(h + UP * 58, UP, 24, 24, 28, 8, RUBY); w.ring(h + UP * 82, UP, 11, 20, 18, 5, RUBY); w.part = "arm of Grizel"; [w.rod([c + s * 84 * v + UP * 196, c + s * 118 * v + UP * 224, c + s * 104 * v + UP * 286], 22, 22, 32, JADE) for v in (-1, 1)]; w.part = "hand of Grizel"; [w.plate(c + s * (103 * v + 12 * i) + UP * (306 - 3 * abs(i)), f, W.unit(UP + s * 0.35 * i), (9, 14, 28), JADE) for v in (-1, 1) for i in (-1, 0, 1)]
    p = np.array([395.0, GROUND + 24, 640.0]); w.part = "stool of the knight"; stool(w, p, 84, 74, RUBY); p = p + UP * 94; w.part = "boot of the knight"; [w.plate(p + X * 24 * v + Z * 10 + UP * 12, UP, Z, (32, 20, 56), GOLD) for v in (-1, 1)]; w.part = "leg of the knight"; [w.ring(p + X * 26 * v + UP * (38 + 30 * j), UP, 14, 28, 18, 7, JADE if j == 1 else GOLD) for v in (-1, 1) for j in range(2)]; w.part = "armour of the knight"; [w.ring(p + UP * (100 + 32 * j), UP, (50, 56, 50)[j], 31, 28, (11, 12, 11)[j], GOLD) for j in range(3)]; w.part = "cross on the knight"; [w.plate(p + Z * 78 + X * x + UP * y, Z, UP, (18, 12, 18), RUBY) for x, y in ((0, 114), (0, 133), (0, 152), (-19, 138), (19, 138))]
    h = p + UP * 196; w.part = "helmet of the knight"; [w.ring(h + UP * 28 * j, UP, (38, 42, 34)[j], 27, 27, (9, 10, 8)[j], GOLD) for j in range(3)]; w.part = "eyes in the helmet"; [w.plate(h + Z * 62 + X * 17 * v + UP * 34, Z, UP, (24, 11, 20), RUBY) for v in (-1, 1)]; w.part = "plume of the knight"; [w.plate(h - Z * (8 * i) + UP * (84 + 17 * i - 4 * i * i), Z, W.unit(UP + X * 0.1), (17, 22, 22), RUBY) for i in range(4)]
    w.part = "arm of the knight"; [w.rod([p + X * 58 * v + UP * 166, p + X * 98 * v + UP * 140, p + X * 74 * v + UP * 188 + Z * 44], 20, 20, 31, GOLD) for v in (-1, 1)]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "cotton reel"; [w.ring(q + UP * y, UP, 26, 12, 24, 9, GOLD) for y in (8, 62)]; [w.ring(q + UP * (23 + 13 * j), UP, 20, 12, 18, 8, RUBY) for j in range(3)]; w.plate(q + UP * 62, UP, X, (26, 11, 26), GOLD); w.part = "little spider"; [w.plate(q + UP * (84 + 14 * j), Z, X, (13, 28, (28, 24)[j]), JADE) for j in range(2)]; [w.plate(q + Z * 19 + X * 7 * v + UP * 97, Z, UP, (11, 9, 11), GOLD) for v in (-1, 1)]; [w.rod([q + X * 17 * v + UP * 88 + Z * z, q + X * 36 * v + UP * 106 + Z * z * 1.6, q + X * 40 * v + UP * 74 + Z * z * 2], 5, 6, 20, JADE) for v in (-1, 1) for z in (-12, -4, 4, 12)]
    w.part = "floor of the mountain"; ground(w, lambda m, q: JADE if (m * 3 + q) % 7 == 0 else RUBY if (m * 3 + q) % 7 == 3 else W.BLUE)


def build(w):
    glass(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the spider", "body of the spider", "leg of the spider", "side of the glass", "bottom of the glass", "rim of the glass", "shine on the glass", "post card", "dark behind the glass", "little spider", "cotton reel", "hand of Grizel", "bun of Grizel", "ear of Grizel", "head of Grizel", "arm of Grizel", "foot of Grizel", "skirt of Grizel", "back of Grizel", "very small stool", "eyes in the helmet", "plume of the knight", "cross on the knight", "helmet of the knight", "arm of the knight", "boot of the knight", "leg of the knight", "armour of the knight", "stool of the knight", "nose of a troll", "eye of a troll", "ear of a troll", "hair of a troll", "arm of a troll", "troll on a stool", "stool of a troll", "street of the trolls", "rock of the mountain", "floor of the mountain")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Crockery", "membrane": "Webs", "cytoplasm": ("Button", "rings"), "sky": "Hearth"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Lycosa", "element": "Mass", "count": 3},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
