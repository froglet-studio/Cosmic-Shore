"""A cave on an island off Scotland, with a king in it, in the winter of 1306."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "brucespider"
SEED = 6048
NAME = "The War Can Wait Until She Has Finished"
DESCRIPTION = "The core is where she has got to. He only came in here to be miserable. He is a king, and he has lost six battles, and he has got a hole in his boot. And there was a spider. She was trying to get a thread across from that stone to that one, and she missed. She missed six times. And you are meant to look at that and think, well, there you are then, and go out and win. And he did think it. But then he thought, she wants to go a bit more to the left. So he told her. And he held the end for her. And that was in November. It is a very good web now, it goes all the way round. He has got a stick, and he does the high bits, and she does the corners. He has learned to do a sort of a loop. They have stopped for a biscuit. There are four thousand men outside in the rain with spears, and one of them put his head in on Tuesday, and he asked if it would be long. The king said, shush. He said, she is doing the middle."
ORIGIN = {
    "maker": "the middle of a web",
    "today": "that is not finished yet",
    "needs": "a great round web with threads across it and a gap in it that has not been done, long threads that go right across the cave from stone to stone in rings, a big spider on a thread, stones that stand and hang all round, a king seen from behind with a crown and a stick, a shield and a sword that lean on a stone, one boot, a biscuit on a plate, a ball of wool",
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


def web(w):
    def on(x, y, a, size, t, n=508): d = np.array([x, y, math.sqrt(1 - x * x - y * y)]); v = np.array([math.cos(a), math.sin(a), 0.0]); w.plate(d * n, d, W.unit(v - d * (v @ d)), size, t)
    w.part = "thread of the web"; [on(math.cos(a) * r, math.sin(a) * r, a, (17, 26, 48), GOLD, 512) for a in (np.arange(12) + 0.5) * math.pi / 6 for r in np.arange(0.12, 0.86, 0.098)]
    w.part = "ring of the web"
    for k, r in enumerate((0.17, 0.31, 0.45, 0.59, 0.73, 0.86)):
        for i in range(12):
            if (k >= 3 and i in (1, 2)) or (k == 5 and i in (0, 3)): continue
            a, b = (i - 0.5) * math.pi / 6, (i + 0.5) * math.pi / 6; m = max(1, round(r * 5))
            for j in range(m): u = (j + 0.5) / m; h = a + (b - a) * u; q = r * (1 - 0.10 * math.sin(math.pi * u)); on(math.cos(h) * q, math.sin(h) * q, h + math.pi / 2, (17, 22, r * 508 * math.pi / 6 / m * 0.84), GOLD, 508)
    w.part = "loose end of the web"; [on(0.30 + 0.09 * i, 0.62 + 0.05 * math.sin(i * 2), 0.5 * math.cos(i * 2), (16, 26, 44), W.BLUE, 520) for i in range(3)]
    w.part = "stone behind the web"; shell(w, lambda d: RUBY if d[2] > 0.25 else W.BLUE, 27, 474.0, 52)


def spider(w):
    c = np.array([-405.0, 150, 540]); o = W.unit(-c); f = W.unit(np.array([0.5, 0, 0.86])); s = np.cross(UP, f); w.part = "spider"; [w.ring(c + UP * (30 * j), UP, (28, 40, 28)[j + 1], 31, 26, (9, 12, 9)[j + 1], JADE) for j in (-1, 0, 1)]; w.part = "head of the spider"; w.ring(c - UP * 62, UP, 20, 34, 20, 8, JADE); w.part = "eye of the spider"; [w.plate(c - UP * 58 + f * 36 + s * 14 * v, f, UP, (15, 12, 15), GOLD) for v in (-1, 1)]
    w.part = "leg of the spider"
    for v in (-1, 1):
        for j in range(4): a = c + s * 44 * v - UP * (30 - 14 * j); b = a + s * 74 * v + UP * (56 - 34 * j); e = b + s * 42 * v - UP * (78 + 10 * j); w.rod([a, b, e], 11, 11, 42, JADE)
    w.part = "thread of the spider"; w.rod([c + UP * 64, c + UP * 420], 8, 8, 58, GOLD)


def cave(w):
    S = []
    for i in range(20):
        a = 0.86 + (2 * math.pi - 1.72) * i / 19; o = np.array([math.sin(a), 0, math.cos(a)]); g = 8 + (i * 5) % 5; stone(w, o * (850 + 24 * (i % 2)) + UP * (GROUND + 80), UP, g, 62, 62, ((W.BLUE, JADE, W.BLUE), (W.BLUE, W.BLUE, RUBY), (JADE, W.BLUE, W.BLUE))[i % 3], "stone that stands"); S.append(o)
    for i, d in enumerate(W.fibonacci(560)):
        if d[1] > 0.66 and not (d[2] > 0 and abs(d[0]) < 0.40): stone(w, d * 1085, -UP, 3 + (i * 7) % 5, 34 + 6 * (i % 3), 50, ((W.BLUE, JADE, W.BLUE), (W.BLUE, W.BLUE, JADE))[i % 2], "stone that hangs")
    w.part = "long thread"
    for k in range(6):
        y = -330 + 132 * k; r = 726 - 14 * k
        for i in range(19):
            a, b = S[i] * r + UP * (y + 26 * math.sin(i * 2.1 + k)), S[i + 1] * r + UP * (y + 26 * math.sin((i + 1) * 2.1 + k)); m = 4
            for j in range(m): p, q = [a + (b - a) * u - UP * 150 * u * (1 - u) for u in (j / m, (j + 1) / m)]; w.plate((p + q) / 2, W.unit((p + q) * np.array([1, 0, 1])), W.unit(q - p), (13, 12, np.linalg.norm(q - p) * 0.92), GOLD if k % 2 else W.BLUE)
    w.part = "thread that goes up"; [w.plate(S[i] * 700 + UP * (-330 + 660 * (j + 0.5) / 10), S[i], UP, (11, 11, 60), W.BLUE) for i in range(20) for j in range(10) if j % 2 == i % 2]


def front(w):
    c = np.array([-345.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); walker(w, c, f, 1.5, RUBY, W.BLUE, None, (146, -14), "king"); s = np.cross(UP, f); w.part = "crown of the king"; w.ring(c + UP * 316, UP, 48, 26, 16, 14, GOLD); [w.plate(c + UP * 342 + (f * math.cos(h) + s * math.sin(h)) * 56, f * math.cos(h) + s * math.sin(h), UP, (17, 14, 30), GOLD) for h in np.arange(7) * 2 * math.pi / 7]; w.part = "cloak of the king"; [w.plate(c - f * (74 + 7 * j) + s * 38 * v + UP * (222 - 62 * j), -f, UP, (72 + 6 * j, 14, 58), GOLD if j == 2 else RUBY) for j in range(3) for v in (-1, 1)]; w.part = "stick"; w.rod([c + f * 78 - s * 66 + UP * 290, c + f * 190 - s * 66 + UP * 470], 13, 13, 52, W.BLUE)
    k = np.array([385.0, GROUND + 24, 655.0]); m = W.unit(Z + 0.28 * UP); e = W.unit(np.cross(X, m)); q = k + UP * 116; w.part = "shield"; [w.plate(q + X * 48 * i - e * 48 * j, m, X, (45, 18, 45), GOLD if (i == 0 or j == 0) else RUBY) for i in (-1, 0, 1) for j in (-1, 0, 1, 2) if not (j == 2 and i)]; w.part = "sword"; w.rod([k + X * -118 + UP * 8 + Z * 30, k + X * -104 + UP * 170 + Z * 8], 20, 9, 52, W.BLUE); w.plate(k + X * -103 + UP * 180 + Z * 7, Z, X, (15, 15, 72), GOLD); w.plate(k + X * -101 + UP * 208 + Z * 4, Z, UP, (14, 14, 36), RUBY)
    b = np.array([75.0, GROUND + 24, 735.0]); w.part = "boot"; [w.ring(b - X * 20 + UP * (44 + 30 * j), UP, 16, 29, 14, 8, JADE) for j in range(2)]; w.plate(b - X * 20 + UP * 14 - Z * 16, UP, Z, (36, 26, 76), JADE); w.part = "plate"; w.ring(b + X * 66 + UP * 5, UP, 24, 9, 16, 10, W.BLUE); w.part = "biscuit"; w.ring(b + X * 66 + UP * 18, UP, 9, 13, 16, 7, GOLD); w.part = "ball of wool"; [w.ring(b + X * 142 + UP * (18 + 20 * j), UP, (18, 24, 14)[j], 19, 16, (8, 10, 7)[j], W.BLUE) for j in range(3)]
    w.part = "floor of the cave"; ground(w, lambda m, q: JADE if (m * 2 + q) % 6 == 0 else W.BLUE)


def build(w):
    web(w)
    front(w)
    spider(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "loose end of the web", "thread of the web", "ring of the web", "stone behind the web", "crown of the king", "stick", "head of a king", "king", "leg of a king", "arm of a king", "cloak of the king", "sword", "shield", "boot", "biscuit", "plate", "ball of wool", "eye of the spider", "head of the spider", "spider", "leg of the spider", "thread of the spider", "long thread", "thread that goes up", "stone that stands", "stone that hangs", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Shields", "membrane": "Onlyforaminute", "cytoplasm": ("Dart", "streams"), "sky": "Itwasthisbig"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Lycosa", "element": "Mass", "count": 3},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Goose", "element": "Space", "count": 4},
]
HIVES = []
