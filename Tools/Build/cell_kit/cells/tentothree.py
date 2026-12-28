"""A town in a cave, at ten minutes to three."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "tentothree"
SEED = 6551
NAME = "He Did Aim for the Field"
DESCRIPTION = "The core is the clock. He did aim for the field. There was a bit of a wind, and he has come down on the big hand, and there he is. It was ten to three, and it can not get past him, so that is what it is. It is still ten to three. The school has not come out. The three o'clock train is standing there with its steam up, and the guard has got his arm in the air. Mrs Vine put an egg on for four minutes, and she says that you could play tennis with it. They have sent him up a sandwich. They have all been very nice. There is a wedding at three, and she is on the steps, and the flowers are not what they were. He can see it from there. It is his."
ORIGIN = {
    "maker": "a very large town clock at ten minutes to three",
    "today": "a town in a cave where a man with a parachute has stopped the clock",
    "needs": "a very large clock with a man who hangs from the big hand, a very large striped parachute over the top of it with long lines, a hole in the roof, a train with steam and a guard with his arm up, a bride on the steps of a church, a ladder with a sandwich at the top, a school with a face at every window, houses with clocks on them, people who stand still, the wall of a cave",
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


ROCK, PATCH = W.BLUE, JADE
GROUND = -770.0
HAND = W.unit(np.array([0.66, 0.40, 0.64]))


def house(w, p, f, k, wide=1.0):
    """A small house with its front to f."""
    s = np.cross(UP, f); T, R = ((W.BLUE, RUBY), (GOLD, JADE), (RUBY, GOLD), (JADE, W.BLUE))[k % 4]; n = 2 + k % 2; w.part = "wall of a house"
    for j in range(n):
        [w.plate(p + UP * (22 + 44 * j) + f * 38 + s * 40 * q, f, s, (41, 13, 37), T) for q in (-1, 0, 1) if not (j == 0 and q == 0) and not (j == 1 and q)]; [w.plate(p + UP * (22 + 44 * j) + s * 60 * v - f * 4, s, f, (41, 13, 70), T) for v in (-1, 1)]
    w.part = "door of a house"; w.plate(p + UP * 20 + f * 35, f, UP, (30, 9, 37), R); w.part = "roof of a house"; [w.plate(p + UP * (44 * n + 14 + 25 * j) + s * v * (58 - 27 * j), W.unit(UP + s * v), f, (40, 12, 104), R) for j in range(3) for v in (-1, 1)]; w.part = "chimney"; w.plate(p + UP * (44 * n + 84) + s * 34, f, UP, (17, 17, 42), GOLD if R != GOLD else RUBY)


def ground(w, A_, B_):
    w.part = "ground"
    for j in range(8): r = 45 + 98.0 * j; n = max(6, int(math.tau * r / 110)); [w.plate(out(math.tau * (i + 0.5 * (j % 2)) / n) * r + UP * (GROUND - 12), UP, np.cross(UP, out(math.tau * (i + 0.5 * (j % 2)) / n)), (92, 16, math.tau * r / n - 6), A_ if (i + 2 * j) % 3 else B_) for i in range(n)]


def clock(w):
    w.part = "hand of the clock"; [on(w, 0.70 * t, 0.42 * t, 0.54, (30 - 14 * t, 20, 33), RUBY, 513) for t in np.linspace(-0.12, 1.0, 14)]; [on(w, -0.42 * t, 0.045 * t, 3.04, (44 - 18 * t, 20, 33), RUBY, 513) for t in np.linspace(-0.10, 1.0, 9)]
    w.part = "middle of the clock"; [on(w, 0.05 * math.sin(b), 0.05 * math.cos(b), -b, (22, 24, 26), W.BLUE, 516) for b in np.arange(7) * math.tau / 7]
    w.part = "mark on the clock"; [on(w, 0.76 * math.sin(b), 0.76 * math.cos(b), math.pi / 2 - b, ((36, 18, 80) if i % 3 == 0 else (22, 18, 52)), JADE, 511) for i, b in enumerate(np.arange(12) * math.tau / 12) if i != 10]; [on(w, 0.60 * math.sin(b), 0.60 * math.cos(b), -b, (12, 16, 24), JADE, 510) for b in np.arange(60) * math.tau / 60 if abs(math.remainder(b - 1.03, math.tau)) > 0.12]
    w.part = "rim of the clock"; [on(w, 0.90 * math.sin(b), 0.90 * math.cos(b), -b, (32, 30, 44), RUBY, 516) for b in np.arange(58) * math.tau / 58]
    w.part = "clock"; shell(w, lambda d: GOLD if d[2] > 0.44 else JADE, 37, 484.0, 46)


def parachute(w):
    """He is on the big hand, and the parachute has come down over the top."""
    c = np.array([60.0, 630.0, 90.0]); g = W.unit(np.array([0.10, 1.0, -0.10])); u = W.unit(np.cross(g, Z)); v = np.cross(u, g); H = HAND * 560 - UP * 40; w.part = "parachute"
    for j in range(9):
        q = 0.16 + 0.155 * j; R = 640 * math.sin(q); y = 430 * math.cos(q) - 30; n = 32 if j > 3 else 16 if j else 8
        for i in range(n):
            b = math.tau * (i + 0.5) / n; o = u * math.cos(b) + v * math.sin(b); d = W.unit(o * math.sin(q) / 640 + g * math.cos(q) / 430); p = c + o * R * (1 + 0.03 * math.sin(16 * b)) + g * y; w.plate(p, d, np.cross(d, W.unit(np.cross(g, d))), (math.tau * R / n - 5, 15, 88), (RUBY, GOLD, W.BLUE, JADE)[(i * 16 // n) // 2 % 4])
    w.part = "line of the parachute"
    for i in range(16): b = math.tau * i / 16; o = u * math.cos(b) + v * math.sin(b); p = c + o * 640 + g * 30; m = (p + H) / 2; m = m * max(1.0, 620 / np.linalg.norm(m)); w.rod([p, m, H], 8, 8, 60, W.BLUE)
    f = W.unit(HAND * np.array([1, 0, 1])); person(w, HAND * 590 - UP * 214, f, 190, JADE, GOLD, "the man on the big hand", True); w.part = "flower"; w.ring(HAND * 590 - UP * 100 + f * 34, f, 11, 10, 8, 6, RUBY)


def train(w):
    c = np.array([620.0, GROUND, 470.0]); f = W.unit(np.array([-0.35, 0.0, 1.0])); s = np.cross(UP, f); P = lambda x, y, z: c + s * x + UP * y + f * z; w.part = "train"
    [w.ring(P(0, 104, 20 + 42 * j), f, 56, 39, 17, 13, RUBY if j % 3 else GOLD) for j in range(5)]; [w.plate(P(60 * v, 90 + 46 * j, -74 + 44 * i), s, f, (43, 12, 41), RUBY) for v in (-1, 1) for j in range(3) for i in range(3)]; w.plate(P(0, 216, -30), UP, f, (150, 13, 150), GOLD); [w.ring(P(0, 184 + 32 * j, 160), UP, (19, 21, 30)[j], 30, 12, (7, 8, 10)[j], GOLD) for j in range(3)]
    for m in range(2): z = -280 - 260 * m; [w.plate(P(62 * v, 66 + 46 * j, z - 88 + 44 * i), s, f, (43, 12, 41), (JADE if j != 1 else (GOLD if i % 2 else JADE))) for v in (-1, 1) for j in range(3) for i in range(5)]; w.plate(P(0, 194, z), UP, f, (140, 12, 226), RUBY)
    w.part = "wheel of the train"; [w.ring(P(72 * v, 36, 180 - 88 * i), s, 30, 12, 11, 9, JADE) for v in (-1, 1) for i in range(9)]
    w.part = "steam"; [w.ring(P(20 * math.sin(j), 320 + 58 * j, 160 - 26 * j), W.unit(UP + 0.4 * out(2.0 * j)), 28 + 11 * j, 22, 15, 8 + 2 * j, W.BLUE) for j in range(6)]
    p = P(-150, 4, 90); person(w, p, W.unit(-s + f), 168, W.BLUE, RUBY, "the guard", True); w.part = "flag of the guard"; q = p + UP * 214 + np.cross(UP, W.unit(-s + f)) * 58; w.rod([q - UP * 30, q + UP * 76], 9, 9, 50, GOLD); w.plate(q + UP * 58 + s * 36, f, s, (44, 8, 58), JADE)


def wedding(w):
    c = np.array([-640.0, GROUND, 350.0]); f = W.unit(np.array([0.45, 0.0, 0.9])); s = np.cross(UP, f); P = lambda x, y, z: c + s * x + UP * y + f * z; w.part = "church"
    [w.plate(P(110 * v, 30 + 54 * j, -96 + 64 * i), s, f, (51, 14, 61), GOLD if (i + j) % 4 else W.BLUE) for v in (-1, 1) for j in range(5) for i in range(4)]; [w.plate(P(-80 + 80 * i, 30 + 54 * j, 40), f, s, (51, 14, 77), GOLD) for j in range(6) for i in range(3) if not (i == 1 and j < 3)]; [w.plate(P(v * 58, 330, -96 + 64 * i), W.unit(s * v * 0.7 + UP), f, (150, 13, 61), RUBY) for v in (-1, 1) for i in range(4)]; w.part = "spire of the church"; [w.ring(P(0, 400 + 46 * j, 10), UP, 62 - 13 * j, 43, 15, 12 - 2 * j, RUBY) for j in range(5)]
    w.part = "step of the church"; [w.plate(P(0, 10 + 18 * j, 150 - 34 * j), UP, s, (34, 17, 230 - 20 * j), W.BLUE) for j in range(4)]
    p = P(0, 32, 128); w.part = "bride"; [w.ring(p + UP * (16 + 30 * j), UP, (58, 46, 34, 24)[j], 28, 12, (13, 11, 9, 7)[j], W.BLUE) for j in range(4)]; w.ring(p + UP * 142, UP, 19, 28, 14, 8, GOLD); w.part = "veil"; [w.plate(p + UP * (158 - 34 * j) - f * (26 + 14 * j) + s * 22 * v, W.unit(-f + UP * 0.4), UP, (42, 7, 38), JADE) for j in range(4) for v in (-1, 1)]; w.part = "flower"; [w.ring(p + UP * (92 + 9 * (j % 2)) + f * 44 + s * (j - 1) * 20, f, 11, 11, 9, 6, RUBY) for j in range(3)]
    for i in range(9): person(w, P(-250 + 62 * i, 4, 235 + 40 * abs(i - 4) / 4), W.unit(-f + 0.9 * Z), 138, (JADE, RUBY, GOLD)[i % 3], (GOLD, W.BLUE, JADE)[i % 3], "somebody at the wedding", False)


def town(w):
    L = [(1.12 + (math.tau - 2.24) * i / 18, 820.0 if i % 2 else 735.0, GROUND) for i in range(19)]
    for y, r, m in ((-250.0, 930.0, 21), (170.0, 925.0, 21)):
        n = 64; w.part = "ledge of the town"
        for i in range(n):
            a = 0.62 + (math.tau - 1.24) * (i + 0.5) / n; o = out(a); q = (math.tau - 1.24) * r / n - 5; w.plate(o * r + UP * (y - 10), UP, np.cross(UP, o), (170, 16, q), JADE if i % 4 else GOLD); w.plate(o * (r - 80) + UP * (y - 36), o, np.cross(UP, o), (36, 14, q), RUBY)
        L += [(0.72 + (math.tau - 1.44) * i / (m - 1), r, y) for i in range(m)]
    for i, (a, r, y) in enumerate(L):
        o = out(a); p = o * r + UP * y; f = W.unit(-o + 0.4 * Z); house(w, p, f, i); w.part = "clock on a house"; q = p + UP * 128 + f * 64; w.ring(q, f, 23, 11, 8, 9, RUBY if i % 2 else GOLD); w.plate(q + UP * 5 + np.cross(UP, f) * 6, f, W.unit(UP * 0.5 + np.cross(UP, f)), (6, 7, 24), JADE)
    for i in range(16): a = 1.0 + (math.tau - 2.0) * i / 15; o = out(a); person(w, o * (560 + 60 * (i % 2)) + UP * (GROUND + 4), W.unit(out(a + 2.0) + 0.3 * Z), 132, (RUBY, JADE, GOLD)[i % 3], W.BLUE, "somebody who stands still", i % 3 == 0)
    a, b = np.array([330.0, GROUND, 760.0]), np.array([440.0, -110.0, 560.0]); v = W.unit(b - a); s = W.unit(np.cross(v, Z)); w.part = "ladder"; [w.rod([a + s * 34 * e, b + s * 34 * e], 13, 13, 78, GOLD) for e in (-1, 1)]; [w.plate(a + v * (30 + 56 * j), np.cross(v, s), s, (11, 11, 54), GOLD) for j in range(11)]; p = a + v * 430 + Z * 40; person(w, p, W.unit(-Z + 0.2 * X), 150, RUBY, W.BLUE, "the lady with the sandwich", True); w.part = "sandwich"; [w.plate(p + UP * (190 + 15 * j), UP, X, (70, 13, 70), (GOLD, JADE, GOLD)[j]) for j in range(3)]


def cave(w):
    for m in range(18):
        v = 0.12 + 0.135 * m; r = 1150 * math.sin(v); n = max(5, int(math.tau * r / 146)); w.part = "wall of the cave"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v)
            if (d[2] > 0.62 and m > 3) or d[1] < -0.72: continue
            h = 12 + 13 * ((5 * i + 3 * m) % 4); w.plate(d * (1158 - h / 2), d, np.cross(UP, d), (142, h, math.tau * r / n - 8), PATCH if (i + 2 * m) % 12 == 0 else ROCK)


def build(w):
    parachute(w)
    clock(w)
    train(w)
    wedding(w)
    town(w)
    ground(w, JADE, W.BLUE)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "hand of the clock", "middle of the clock", "mark on the clock", "rim of the clock", "clock", "flower", "sandwich", "veil", "bride", "flag of the guard", "hat of the man on the big hand", "head of the man on the big hand", "arm of the man on the big hand", "coat of the man on the big hand", "leg of the man on the big hand", "hat of the guard", "head of the guard", "arm of the guard", "coat of the guard", "leg of the guard", "hat of the lady with the sandwich", "head of the lady with the sandwich", "arm of the lady with the sandwich", "coat of the lady with the sandwich", "leg of the lady with the sandwich", "hat of somebody at the wedding", "head of somebody at the wedding", "arm of somebody at the wedding", "coat of somebody at the wedding", "leg of somebody at the wedding", "hat of somebody who stands still", "head of somebody who stands still", "arm of somebody who stands still", "coat of somebody who stands still", "leg of somebody who stands still", "line of the parachute", "parachute", "train", "wheel of the train", "steam", "church", "spire of the church", "step of the church", "ladder", "clock on a house", "ledge of the town", "chimney", "roof of a house", "door of a house", "wall of a house", "ground", "wall of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Clocks", "membrane": "Clockwork", "cytoplasm": ("Petal", "streams"), "sky": "Shafts"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Gallus", "element": "Time", "count": 3},
    {"species": "Goose", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
