"""A town by the sea in a cave, on a Friday, and a man with a board on."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, turned, line

KEY = "endofpier"
SEED = 6629
NAME = "It Says the Rest of It Round the Back"
DESCRIPTION = "The core is the man with the board. It says THE END IS NIGH, in large letters, and he has been up and down with it since nine. Well, people do take it in. They have said sorry to each other over the fence. Mr Garland went to the bank and he told the manager what he had always thought of him, and he did the voice. Miss Tooley has told the postman. She said it in front of everybody. They have given away the beds, and the good plates, and somebody has let the donkeys go. And then the man got as far as the corner, and he turned round. It says OF THE PIER, on the back, TEAS AND ICES, MIND THE STEP. Nobody has said a word. They have all gone up there and had an ice, as they had their coats on. The postman has bought two."
ORIGIN = {
    "maker": "a very round man with a board on his front and a board on his back",
    "today": "a pier that goes all round a cave on iron legs, and a town that has put everything out in the street",
    "needs": "a very round man with a board on his front and a board on his back, a bowler hat, a bell, a pier on iron legs that goes all round, lamps on the pier, small round tea houses with pointed roofs, tables with ices, donkeys, beds and plates and chairs put out in the street, houses with the doors open, people who hold hands, a postman with two ices, the wall of a cave",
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


def person(w, p, f, h, T, U, name, up=False):
    f = W.unit(f); s = np.cross(UP, f); P = lambda x, y, d=0.0: p + (s * x + UP * y + f * d) * h; w.part = "leg of " + name; [w.plate(P(0.12 * v, 0.17, 0.1 * v), f, W.unit(UP - f * 0.35 * v), (0.14 * h, 0.14 * h, 0.33 * h), U) for v in (-1, 1)]; w.part = "coat of " + name; w.plate(P(0, 0.53), f, UP, (0.4 * h, 0.27 * h, 0.4 * h), T); w.part = "arm of " + name; [w.plate(P(0.27 * v, 0.76 if up else 0.55, 0.05 if up else 0.12), f, W.unit(UP + (s * 0.3 * v if up else -f * 0.9)), (0.12 * h, 0.12 * h, 0.36 * h), T) for v in (-1, 1)]; w.part = "head of " + name; w.plate(P(0, 0.87), f, UP, (0.26 * h, 0.24 * h, 0.27 * h), GOLD if T != GOLD else JADE); w.part = "hat of " + name; w.plate(P(0, 1.03), UP, s, (0.4 * h, 0.06 * h, 0.4 * h), U); w.plate(P(0, 1.1), UP, s, (0.26 * h, 0.09 * h, 0.26 * h), U)


def out(a):
    return np.array([math.sin(a), 0.0, math.cos(a)])


ROCK, PATCH = W.BLUE, W.BLUE


def back(w, x, y, a, size, T, n):
    """A mark on the back of the core, the right way round for somebody behind it."""
    d = np.array([-x, y, -math.sqrt(1 - x * x - y * y)]); r = W.unit(np.cross(UP, d)); u = np.cross(d, r); w.plate(d * n, d, r * math.cos(a) + u * math.sin(a), size, T)


def man_with_board(w):
    w.part = "writing on the board"
    for y, X0, T in ((0.30, (-0.20, -0.02, 0.17), RUBY), (0.13, (-0.24, -0.08, 0.10, 0.25), JADE), (-0.05, (-0.10, 0.09), JADE), (-0.24, (-0.25, -0.09, 0.08, 0.25), RUBY)):
        for q, x in enumerate(X0):
            [on(w, x + 0.045 * e, y + 0.03 * j, math.pi / 2, (18, 20, 30), T, 518) for e in (-1, 1) for j in (-1, 1)]; on(w, x, y + 0.05 * (q % 3 - 1), 0, (18, 20, 22), T, 518)
    w.part = "edge of the board"; P = [(x, y, a) for t in np.linspace(-1, 1, 11) for x, y, a in ((0.38 * t, 0.44, 0), (0.38 * t, -0.40, 0), (0.41, 0.42 * t + 0.02, math.pi / 2), (-0.41, 0.42 * t + 0.02, math.pi / 2))]; [on(w, x, y, a, (34, 30, 40), GOLD, 522) for x, y, a in P]; [back(w, x, y, a, (34, 30, 40), GOLD, 522) for x, y, a in P]
    w.part = "arrow on the back"; [back(w, 0.055 * k, 0.24, 0, (48, 20, 30), RUBY, 518) for k in range(-4, 3)]; [back(w, 0.24 - 0.05 * k, 0.24 + 0.05 * k * e, -0.8 * e, (34, 20, 38), RUBY, 518) for k in range(4) for e in (-1, 1)]
    w.part = "ice on the back"; [back(w, r * math.cos(b), -0.02 + 0.7 * r * math.sin(b), b + math.pi / 2, (30, 20, 34), JADE, 518) for r, m in ((0.05, 4), (0.12, 9)) for b in np.arange(m) * math.tau / m]; [back(w, 0.03 * (4 - j) * e, -0.14 - 0.05 * j, math.pi / 2 - 0.55 * e, (26, 20, 30), RUBY, 518) for j in range(4) for e in (-1, 1)]
    w.part = "strap of the board"; [w.plate(np.array([v * 250.0, 512 * math.sin(b), 512 * math.cos(b)]) * np.array([1.0, 0.87, 0.87]), np.array([0, math.sin(b), math.cos(b)]), np.array([0, math.cos(b), -math.sin(b)]), (50, 26, 42), RUBY) for v in (-1, 1) for b in np.linspace(0.62, math.pi - 0.62, 21)]
    w.part = "head of the man"; [w.ring(UP * (552 + 38 * k), UP, r, 36, 40, max(9, int(r / 8)), W.BLUE) for k, r in enumerate((62, 96, 108, 98))]; w.part = "nose of the man"; w.ring(np.array([0.0, 606, 142]), Z, 20, 40, 18, 8, RUBY); w.part = "moustache of the man"; [w.plate(np.array([v * (22 + 26 * k), 572 - 5 * k * k + 6 * k, 134 - 8 * k]), Z, X + UP * v * (0.3 - 0.35 * k), (26 - 5 * k, 20, 26), GOLD) for v in (-1, 1) for k in range(3)]; w.part = "eye of the man"; [w.plate(np.array([v * 42.0, 642, 124]), Z, UP, (16, 14, 26), JADE) for v in (-1, 1)]
    w.part = "bowler hat"; w.ring(UP * 706, UP, 150, 17, 52, 20, GOLD); [w.ring(UP * (738 + 40 * k), UP, r, 38, 36, max(9, int(r / 8)), GOLD if k else RUBY) for k, r in enumerate((104, 104, 92, 52))]
    w.part = "arm of the man"; p, q, e = np.array([500.0, 160, 60]), np.array([660.0, 40, 200]), np.array([690.0, 260, 230]); [w.ring(a + (b - a) * (k + 0.5) / 4, b - a, 38, np.linalg.norm(b - a) / 4 - 3, 26, 9, JADE) for a, b in ((p, q), (q, e)) for k in range(4)]; p, q = np.array([-500.0, 120, 60]), np.array([-640.0, -170, 160]); [w.ring(p + (q - p) * (k + 0.5) / 7, q - p, 38, np.linalg.norm(q - p) / 7 - 3, 26, 9, JADE) for k in range(7)]
    w.part = "bell of the man"; [w.ring(e + UP * (40 + 26 * k), UP, 13, 24, 11, 7, RUBY) for k in range(3)]; [w.ring(e + UP * (118 + 26 * k), UP, 24 + 13 * k, 25, 13, 12, GOLD) for k in range(4)]
    w.part = "leg of the man"; [w.ring(np.array([v * 130.0, -505 - 42.0 * k, 0]), UP, 48, 39, 30, 11, JADE) for v in (-1, 1) for k in range(5)]; w.part = "boot of the man"; [w.ring(np.array([v * 135.0, -716, -30 + 40.0 * k]), Z, 40 - 4 * k, 37, 28, 10, RUBY) for v in (-1, 1) for k in range(4)]
    w.part = "very round man"; shell(w, lambda d: W.BLUE if abs(d[2]) > 0.70 else JADE, 37, 484.0, 46)


def pier(w):
    n = 74; y = -190.0
    for i in range(n):
        a = 0.46 + (math.tau - 0.92) * i / (n - 1); o = out(a); t = np.cross(UP, o); w.part = "board of the pier"; [w.plate(o * (800 + 62 * k) + UP * y, UP, t, (59, 13, 5.35 * (800 + 62 * k) / 73 - 3), (GOLD if i % 2 else W.BLUE) if k != 1 else (W.BLUE if i % 2 else GOLD)) for k in range(4)]
        w.part = "rail of the pier"; [w.plate(o * (762 if e < 0 else 1030) + UP * (y + 34), o, UP, (9, 9, 54), JADE) for e in ((-1, 1) if i % 2 else ())]; [w.plate(o * r + UP * (y + 68), UP, t, (12, 11, 5.35 * r / 73 - 2), JADE) for r in (762, 1030)]
        if i % 4 == 0:
            w.part = "cross iron"; [w.plate(o * 885 + UP * (y - 130), t, o * 200 + UP * 220 * e, (12, 11, 250), RUBY) for e in (-1, 1)]
            w.part = "iron leg of the pier"
            for r in (785, 985): h = int((math.sqrt(1080.0 ** 2 - r * r) - 200) / 58); [w.ring(o * r + UP * (y - 38 - 58 * k), UP, 15, 55, 12, 7, RUBY) for k in range(h)]
        if i % 6 == 3: w.part = "lamp of the pier"; c = o * 1005 + UP * y; [w.ring(c + UP * (34 + 50 * k), UP, 9, 47, 8, 6, JADE) for k in range(4)]; [w.ring(c + UP * (226 + 20 * k), UP, r, 19, 13, 8, GOLD) for k, r in enumerate((16, 25, 16))]
    for a in (1.05, 2.0, math.pi, 4.28, 5.2):
        c = out(a) * 890 + UP * (y + 8); w.part = "tea house"; [w.plate(c + out(b) * 84 + UP * (30 + 48 * k), out(b), UP, (15, 14, 46), JADE if k % 2 else W.BLUE) for b in np.arange(9) * math.tau / 9 for k in range(3)]; w.part = "roof of the tea house"; [w.ring(c + UP * (158 + 26 * k), UP, r, 25, 34, max(7, int(r / 7)), RUBY if k % 2 else GOLD) for k, r in enumerate((108, 80, 52, 26, 10))]
        for e in (-1, 1): g = out(a + 0.20 * e) * 900 + UP * (y + 8); w.part = "tea table"; w.ring(g + UP * 40, UP, 26, 11, 34, 9, W.BLUE); w.ring(g + UP * 17, UP, 7, 32, 7, 6, GOLD); w.part = "ice"; [w.ring(g + UP * (54 + 14 * k), UP, 5 + 5 * k, 13, 6, 7, (GOLD, GOLD, RUBY, JADE)[k]) for k in range(4)]; [person(w, out(a + 0.20 * e) * r + UP * (y + 8), -out(a) * f, 118, (JADE, RUBY)[e > 0], GOLD, "the people", True) for r, f in ((828, -1), (972, 1))]


def town(w):
    w.part = "stone of the street"; [w.plate(np.array([92.0 * i, -778.0, 575 - 92.0 * j]), UP, X, (87, 14, 87), JADE if (i + j) % 2 else W.BLUE) for i in range(-6, 7) for j in range(13) if np.linalg.norm(np.array([92.0 * i, -778.0, 575 - 92.0 * j])) < 1080]
    for i in range(12):
        a = 0.60 + (math.tau - 1.2) * i / 11; o = out(a); t = np.cross(UP, o); c = o * 690 - UP * 768; T, U = ((RUBY, GOLD), (JADE, RUBY), (GOLD, JADE))[i % 3]; w.part = "house of the street"; [w.plate(c + t * 38 * v + UP * (32 + 60 * k), o, UP, (34, 70, 57), T) for v in (-1, 1) for k in range(3)]; w.plate(c + UP * 152, o, UP, (38, 70, 57), T); w.part = "door left open"; w.plate(c - o * 64 + t * 34 + UP * 50, t, UP, (44, 9, 92), U); w.part = "roof of the house"; [w.plate(c + t * 36 * v + UP * 206, W.unit(UP + t * 0.8 * v), o, (88, 14, 92), U) for v in (-1, 1)]
        g = o * 565 - UP * 768; k = i % 4
        if k == 0: w.part = "bed in the street"; [w.plate(g + t * 30 * j + UP * 34, UP, o, (28, 24, 66), W.BLUE if j else GOLD) for j in (-1, 0, 1)]; [w.plate(g + t * 52 * v + UP * 40, t, UP, (70, 9, 76), GOLD) for v in (-1, 1)]
        if k == 1: w.part = "good plates"; [w.ring(g + UP * (12 + 13 * j) + t * 40 * v, UP, 22, 9, 22, 9, W.BLUE if j % 2 else JADE) for v in (-1, 1) for j in range(4 + v)]
        if k == 2: w.part = "donkey"; [w.ring(g + t * (24 * j - 24) + UP * 66, t, 22, 23, 18, 8, JADE) for j in range(3)]; [w.plate(g + t * 30 * v + o * 12 * e + UP * 24, t, UP, (11, 11, 44), JADE) for v in (-1, 1) for e in (-1, 1)]; [w.ring(g + t * (56 + 14 * j) + UP * (88 + 12 * j), t, 14, 16, 12, 7, W.BLUE) for j in range(3)]; [w.plate(g + t * 60 + o * 10 * e + UP * 128, t, UP, (9, 8, 34), GOLD) for e in (-1, 1)]
        if k == 3: w.part = "armchair in the street"; w.plate(g + UP * 34, UP, t, (60, 34, 56), RUBY); w.plate(g + o * 38 + UP * 70, o, UP, (64, 14, 104), RUBY); [w.plate(g + t * 38 * v + UP * 44, t, UP, (60, 14, 60), GOLD) for v in (-1, 1)]
    p = np.array([-185.0, -768.0, 540.0]); person(w, p, W.unit(np.array([0.7, 0, 0.7])), 280, RUBY, GOLD, "the postman", True); w.part = "two ices"; [w.ring(p + np.array([88.0 + 44 * e, 158 + 17.0 * k, 66]), UP, 6 + 6 * k, 16, 7, 8, (GOLD, GOLD, W.BLUE, JADE)[k]) for e in (0, 1) for k in range(4)]; person(w, np.array([165.0, -768, 545]), W.unit(np.array([-0.7, 0, 0.7])), 265, JADE, W.BLUE, "Miss Tooley", True)


def cave(w):
    for m in range(18):
        v = 0.12 + 0.135 * m; r = 1150 * math.sin(v); n = max(5, int(math.tau * r / 146)); w.part = "wall of the cave"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v)
            if (d[2] > 0.62 and m > 3) or d[1] < -0.72: continue
            h = 12 + 13 * ((5 * i + 3 * m) % 4); w.plate(d * (1158 - h / 2), d, np.cross(UP, d), (142, h, math.tau * r / n - 8), PATCH if (i + 2 * m) % 12 == 0 else ROCK)


def build(w):
    man_with_board(w)
    town(w)
    pier(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "writing on the board", "edge of the board", "arrow on the back", "ice on the back", "strap of the board", "nose of the man", "moustache of the man", "eye of the man", "head of the man", "bowler hat", "bell of the man", "arm of the man", "leg of the man", "boot of the man", "very round man", "hat of the postman", "head of the postman", "arm of the postman", "coat of the postman", "leg of the postman", "hat of Miss Tooley", "head of Miss Tooley", "arm of Miss Tooley", "coat of Miss Tooley", "leg of Miss Tooley", "hat of the people", "head of the people", "arm of the people", "coat of the people", "leg of the people", "two ices", "ice", "tea table", "tea house", "roof of the tea house", "donkey", "good plates", "bed in the street", "armchair in the street", "door left open", "house of the street", "roof of the house", "lamp of the pier", "rail of the pier", "board of the pier", "iron leg of the pier", "cross iron", "stone of the street", "wall of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Dinghies", "cytoplasm": ("Gull", "streams"), "sky": "Harbour"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Pelican", "element": "Time", "count": 3},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
