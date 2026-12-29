"""A cave with a web in it, on somebody's birthday, and she has got the jumper on."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "yarnspider"
SEED = 6477
NAME = "There Is Always One Over"
DESCRIPTION = "The core is Vera, and it is her birthday, and her gran has done her a jumper. Her gran does not use a pattern. She does it by eye, and she has got eight. It is a lovely jumper. It has got nine sleeves. Vera has got it on, and you can see her going round. That is the one with the cup in it, and that is the one with the lamp, and that is the one with the umbrella, and she gets all the way back to the cup and there is one over. Nobody likes to say. Her gran has got her head on one side, and she has said, well, put your arm in. And Vera has said, which. So everybody has had a look. Her brother went up it at four o'clock to see if there was anything the matter with it, and he says that it is very nice, and he is stopping in there. And now her gran has gone quiet. You can see her counting. And over there by the wall there is her cousin Ron, who had his on Sunday. He has had one leg behind his back since Sunday. He had thought that it was him."
ORIGIN = {
    "maker": "a spider in a jumper",
    "today": "a cave where a spider has a jumper with nine sleeves",
    "needs": "a very large spider with eight eyes in a patterned jumper, eight sleeves that go out to the walls with a foot at the end of each, a cup, a lamp, an umbrella, a balloon, a present, a bell, a fan and a book, an empty sleeve that lies along the floor with somebody in it, a web, a gran with glasses and knitting, balls of wool, a cousin with seven sleeves, small spiders in paper hats, paper flags, a cake",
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


def out(a):
    return np.array([math.sin(a), 0.0, math.cos(a)])


def vera(w):
    w.part = "eye of Vera"
    for x, y, r in ((0.13, 0.3, 62), (0.35, 0.36, 46), (0.24, 0.52, 34), (0.08, 0.5, 30)): [(on(w, x * v, y, 0, (r * 1.5, 24, r * 1.5), GOLD, 514), on(w, x * v - 0.02, y - 0.02, 0, (r * 0.7, 16, r * 0.7), RUBY, 538)) for v in (-1, 1)]
    w.part = "smile of Vera"; [on(w, 0.056 * i, 0.075 + 0.011 * i * i, 0.36 * i, (17, 22, 30), RUBY, 512) for i in (-2, -1, 0, 1, 2)]
    w.part = "collar of the jumper"; [w.plate(W.unit(np.array([0.62 * math.cos(b), 0.31 + 0.36 * math.sin(b), 0.0]) + Z * math.sqrt(max(0.05, 1 - (0.62 * math.cos(b)) ** 2 - (0.31 + 0.36 * math.sin(b)) ** 2))) * 520, W.unit(np.array([0.62 * math.cos(b), 0.31 + 0.36 * math.sin(b), 0.75])), W.unit(np.array([-0.62 * math.sin(b), 0.36 * math.cos(b), 0.0])), (46, 36, 58), JADE if i % 2 else GOLD) for i, b in enumerate(np.arange(38) * math.tau / 38)]
    w.part = "jumper"
    rows = 40
    for m in range(rows):
        v = math.pi * (m + 0.5) / rows; r = 487 * math.sin(v); n = 4 * max(2, int(math.tau * r / 40 / 4)); y = math.cos(v)
        for q in range(n):
            a = math.tau * (q + 0.5) / n; d = np.array([math.cos(a) * math.sin(v), y, math.sin(a) * math.sin(v)]); face = math.hypot(d[0] / 0.6, (y - 0.31) / 0.34) < 1 and d[2] > 0
            k = q % 4; T = RUBY if face else GOLD if m % 10 in (0, 1) else JADE if m % 10 in (4, 5, 6) and (k + m) % 4 < 2 else W.BLUE if m % 10 == 8 else RUBY
            w.plate(d * 487, d, W.unit(UP * 1.0 + np.cross(UP, d) * (0.55 if q % 2 else -0.55) * (not face)), (math.tau * r / n * 0.8, 13, math.pi * 487 / rows * 0.96), T)


WAYS = [(0.86, 0.5, 0.2), (-0.86, 0.5, 0.2), (0.98, -0.1, 0.12), (-0.98, -0.1, 0.12), (0.52, 0.34, -0.8), (-0.52, 0.34, -0.8), (0.72, -0.42, -0.5), (-0.72, -0.42, -0.5)]


def stripe(t, j):
    return JADE if j % 6 == 0 else GOLD if j % 6 == 3 else RUBY


def sleeves(w):
    for k, way in enumerate(WAYS):
        d = W.unit(np.array(way)); s = W.unit(np.cross(d, UP)); u = np.cross(s, d); end = d * 900 + UP * 40; w.part = "sleeve of Vera"; tube(w, [d * 505, d * 690 + u * 74, end], lambda t: 98 - 34 * t, 14, 34, 19, stripe, 36.0); f = W.unit(end - d * 690 - u * 74); w.part = "cuff of a sleeve"; w.ring(end + f * 14, f, 74, 36, 20, 13, JADE)
        w.part = "foot of Vera"; [w.ring(end + f * (44 + 22 * j), f, 36 - 8 * j, 20, 15, 8, GOLD if j < 2 else JADE) for j in range(3)]; held(w, k, end + f * 74 + UP * 52, s)
    w.part = "somebody up the sleeve"; c = np.array([330.0, -520.0, 830.0]); f = W.unit(np.array([0.26, 0.0, 1.0])); small(w, c + f * 16 + UP * 6, f, 34, GOLD, JADE, "somebody up the sleeve", False)
    w.part = "sleeve that is over"; tube(w, [np.array([150.0, -300.0, 415.0]), np.array([220.0, -470.0, 560.0]), np.array([275.0, -524.0, 690.0]), np.array([322.0, -524.0, 815.0])], lambda t: 86 - 22 * t, 14, 34, 18, lambda t, j: W.BLUE if j % 4 == 2 else JADE if j % 2 else GOLD, 35.0)


def held(w, k, c, s):
    if k == 0: w.part = "cup of tea"; w.ring(c + UP * 20, UP, 34, 48, 12, 10, W.BLUE); w.plate(c + UP * 34, UP, X, (44, 9, 44), RUBY); w.plate(c + X * 50 + UP * 20, Z, UP, (14, 14, 34), W.BLUE)
    if k == 1: w.part = "lamp"; w.ring(c + UP * 10, UP, 26, 16, 12, 8, GOLD); w.ring(c + UP * 44, UP, 33, 46, 10, 9, GOLD); w.ring(c + UP * 76, UP, 22, 16, 12, 8, RUBY)
    if k == 2: w.part = "umbrella"; w.rod([c - UP * 20, c + UP * 130], 9, 9, 44, W.BLUE); [w.ring(c + UP * (92 + 22 * j), UP, 88 - 27 * j, 20, 22, 12 - 2 * j, JADE if j % 2 else GOLD) for j in range(3)]
    if k == 3: w.part = "balloon"; w.rod([c, c + UP * 110], 6, 6, 40, W.BLUE); [w.ring(c + UP * (124 + 30 * j), UP, (28, 48, 50, 30)[j], 28, 12, 10, JADE) for j in range(4)]
    if k == 4: w.part = "present"; w.plate(c + UP * 34, UP, X, (84, 70, 84), JADE); w.plate(c + UP * 75, UP, X, (22, 9, 90), GOLD); w.plate(c + UP * 85, UP, Z, (22, 9, 90), GOLD)
    if k == 5: w.part = "bell"; [w.ring(c + UP * (64 - 22 * j), UP, 20 + 13 * j, 20, 12, 9, GOLD) for j in range(4)]
    if k == 6: w.part = "fan"; [w.plate(c + (s * math.sin(b) + UP * math.cos(b)) * 60, np.cross(s, UP), W.unit(s * math.sin(b) + UP * math.cos(b)), (24, 8, 92), JADE if i % 2 else GOLD) for i, b in enumerate(np.linspace(-1.1, 1.1, 7))]
    if k == 7: w.part = "book"; [w.plate(c + s * 36 * v + UP * 34, W.unit(np.cross(s, UP) + s * 0.4 * v), UP, (66, 13, 88), W.BLUE if v > 0 else JADE) for v in (-1, 1)]


def small(w, p, f, r, T, U, name, legs=True, sleeve=8, hat=True):
    """Any other spider. It has so many sleeves, and the rest of its legs are bare."""
    f = W.unit(f); s = np.cross(UP, f); b = p + UP * r * 1.25; w.part = "eye of " + name; [w.plate(b + f * r * 1.32 + s * r * 0.26 * v + UP * r * (0.42 + 0.3 * h), f, UP, (r * 0.2, r * 0.14, r * 0.2), JADE if T != JADE else GOLD) for v in (-1, 1) for h in (0, 1)]
    w.part = "body of " + name; [w.ring(b - f * r * 0.35 + f * r * 0.44 * j, f, r * (0.72, 0.98, 0.98, 0.6)[j + 2], r * 0.42, r * 0.34, 9, U if j == 0 else T) for j in (-2, -1, 0, 1)]; w.plate(b + f * r * 0.92 + UP * r * 0.44, f, UP, (r * 0.9, r * 0.6, r * 0.8), T)
    if hat: w.part = "paper hat of " + name; [w.ring(b + f * r * 0.9 + UP * r * (0.98 + 0.26 * j), UP, r * (0.34 - 0.12 * j), r * 0.24, r * 0.16, 6, GOLD if T != GOLD else RUBY) for j in range(2)]
    if legs:
        w.part = "leg of " + name
        for i in range(8):
            v = -1 if i % 2 else 1; e = (i // 2 - 1.5) * 0.52; g = W.unit(s * v * math.cos(e) + f * math.sin(e)); fat = i < sleeve; w.rod([b + g * r * 0.8, b + g * r * 1.7 + UP * r * 0.85, p + g * r * 2.5 + UP * r * 0.14], r * (0.4 if fat else 0.13), r * (0.4 if fat else 0.13), r * 0.62, (U if i % 4 < 2 else T) if fat else W.BLUE)


def family(w):
    c = out(0.86) * 800 + UP * (GROUND + 6); f = W.unit(-c * np.array([1, 0, 1]) + Z * 520); s = np.cross(UP, f); small(w, c, f, 92, JADE, GOLD, "her gran", True, 8, False); b = c + UP * 115 + f * 98; w.part = "glasses of her gran"; [w.ring(b + s * 29 * v + UP * 52 + f * 42, f, 28, 12, 8, 10, RUBY) for v in (-1, 1)]; w.part = "bun of her gran"; [w.ring(c + UP * (208 + 18 * j) + f * 74, UP, 30 - 9 * j, 17, 13, 8, W.BLUE) for j in range(3)]
    w.part = "needle of her gran"; [w.rod([c + UP * 88 + f * 205 + s * 14 * v, c + UP * 196 + f * 215 - s * 120 * v], 10, 10, 44, RUBY) for v in (-1, 1)]; w.part = "knitting of her gran"; [w.plate(c + UP * (74 - 22 * j) + f * (212 + 5 * j) + s * 24 * i, f, UP, (21, 10, 20), (RUBY, GOLD, JADE)[j % 3]) for j in range(4) for i in range(-3, 4)]
    c = out(-0.95) * 830 + UP * (GROUND + 6); small(w, c, W.unit(-c * np.array([1, 0, 1]) + Z * 700), 80, GOLD, RUBY, "her cousin Ron", True, 7)
    for k, (a, r, q, T) in enumerate(((1.45, 880, 104, RUBY), (1.75, 760, 70, GOLD), (-1.5, 900, 92, JADE), (2.4, 850, 110, GOLD), (-2.3, 860, 84, RUBY), (3.1, 800, 74, JADE))): wool(w, out(a) * r + UP * (GROUND + 6 + q), q, T)
    c = np.array([-250.0, GROUND + 8, 760.0]); w.part = "cake"; [w.ring(c + UP * (24 + 42 * j), UP, 84 - 25 * j, 39, 20, 14 - 2 * j, GOLD if j % 2 else W.BLUE) for j in range(3)]; w.part = "candle on the cake"; [w.plate(c + UP * 146 + out(b) * 18, out(b), UP, (9, 9, 36), JADE) for b in np.arange(8) * math.tau / 8]


def wool(w, c, r, T):
    w.part = "ball of wool"
    for e, way in enumerate((UP, W.unit(X + 0.4 * UP), W.unit(Z + 0.5 * X))):
        for h in ((-0.75, -0.25, 0.25, 0.75) if e == 0 else (-0.3, 0.3)): R = r * math.sqrt(1 - h * h) * (0.86 if e == 0 else 1.0); w.ring(c + way * r * h * 0.86, way, R, r * 0.24, r * 0.15, max(8, int(math.tau * R / 30)), T if e != 2 else W.BLUE)


def web(w):
    rays = [math.tau * (i + 0.35 * math.sin(3 * i)) / 20 for i in range(20)]; at = lambda b, r: np.array([r * math.cos(b), r * math.sin(b), -110.0 + 90 * math.sin(2 * b)])
    k = 0
    for j, r in enumerate((590, 660, 735, 815, 900, 985)):
        for i in range(20):
            p, q = at(rays[i], r), at(rays[i] + (rays[(i + 1) % 20] - rays[i]) % math.tau, r); m = (p + q) / 2 * np.array([0.965, 0.965, 1.0])
            if min(p[1], q[1]) < GROUND + 30: continue
            w.part = "thread of the web"; w.rod([p, m, q], 12, 12, 58, GOLD if j % 3 == 2 else JADE)
            if (3 * i + 5 * j) % 5 == 0 and k < 30 and j: k += 1; small(w, m + UP * 11, Z, 25, (GOLD, RUBY, JADE)[k % 3], (RUBY, JADE, GOLD)[k % 3], "one of the small ones")
    w.part = "thread of the web"
    for b in rays:
        far = 1050 if math.sin(b) > -0.5 else (560 / abs(math.sin(b))); w.rod([at(b, 555), at(b, far)], 13, 13, 66, JADE)


def rock(w):
    w.part = "wall of the cave"
    for m in range(7, 18):
        v = 0.07 + 0.1365 * m; r = 1138 * math.sin(v); n = max(5, int(math.tau * r / 150))
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v)
            if abs((a + math.pi) % math.tau - math.pi) < 1.35 or d[1] < -0.5: continue
            h = 15 + 34 * ((5 * i + 3 * m) % 4); w.plate(d * (1140 - h / 2), d, np.cross(UP, d), (146, h, math.tau * r / n - 8), RUBY if (2 * i + 3 * m) % 9 == 0 else W.BLUE)
    w.part = "stone that hangs"
    for i, v in enumerate(np.linspace(0.2, 0.92, 24)): d = math.sin(v) * out(2.4 * i) + UP * math.cos(v); h = 90 + 40 * (i % 4); [w.ring(d * 1112 - UP * h * (j + 0.5) / 4, UP, 42 * (1 - j / 4.4), h / 4 - 3, 14, 7, GOLD if j == 3 else W.BLUE) for j in range(4)]


def bunting(w):
    w.part = "paper flag"
    for v in (-1, 1):
        for t in np.linspace(0.03, 0.97, 15): p = np.array([v * (170 + 640 * t), 830 - 260 * t - 170 * math.sin(math.pi * t), 420 - 120 * t]); w.plate(p, Z, X, (9, 9, 46), W.BLUE); w.plate(p - UP * 27, Z, UP, (34, 8, 40), (GOLD, JADE, RUBY)[int(t * 20) % 3])


def build(w):
    vera(w)
    sleeves(w)
    family(w)
    bunting(w)
    web(w)
    rock(w)
    roof(w, "roof of the cave", lambda m, q: GOLD if (m + 2 * q) % 9 == 0 else W.BLUE)
    w.part = "floor of the cave"; ground(w, lambda m, q: JADE if (m + q) % 6 == 0 else RUBY if (m + q) % 6 == 3 else W.BLUE)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of Vera", "smile of Vera", "collar of the jumper", "cup of tea", "lamp", "umbrella", "balloon", "present", "bell", "fan", "book", "foot of Vera", "cuff of a sleeve", "glasses of her gran", "bun of her gran", "needle of her gran", "knitting of her gran", "eye of somebody up the sleeve", "paper hat of somebody up the sleeve", "body of somebody up the sleeve", "leg of somebody up the sleeve", "eye of her gran", "paper hat of her gran", "body of her gran", "leg of her gran", "eye of her cousin Ron", "paper hat of her cousin Ron", "body of her cousin Ron", "leg of her cousin Ron", "eye of one of the small ones", "paper hat of one of the small ones", "body of one of the small ones", "leg of one of the small ones", "cake", "candle on the cake", "sleeve that is over", "sleeve of Vera", "jumper", "ball of wool", "paper flag", "thread of the web", "stone that hangs", "wall of the cave", "roof of the cave", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windings", "membrane": "Webs", "cytoplasm": ("Balloon", "layers"), "sky": "Lanterns"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Lycosa", "element": "Mass", "count": 3},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
