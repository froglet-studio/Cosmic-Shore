"""A church in a cave, on a Sunday morning, with a ship over it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "caughtonthechurch"
SEED = 6586
NAME = "Something Has Caught on the Church"
DESCRIPTION = "The core is the round window over the door. They were on the second hymn, and it went dark, and something went bang on the roof. It was an anchor. There was a chain on it, and it went up, and up at the top of the chain there was the bottom of a ship. And then a man came down. He was swimming. He came down the chain with his cheeks out, and he got hold of the anchor and he pulled, and it would not come. It had got in under the cross. The vicar went up the ladder to give him a hand. He had a look at us and we had a look at him. He was going a bit blue. Let go of him, said the vicar, he can not breathe down here, it is too thick. So they got it off between them. He waved. That is the third one this year. There is a sign on the roof now that says no mooring, but they can not read it from up there without getting out."
ORIGIN = {
    "maker": "a very large round church window",
    "today": "a church in a cave with a ship moored to the roof of it",
    "needs": "a very large round window with petals and a ring of small circles, the front of a church with two towers and a pointed roof, tall thin windows, a cross, an anchor on a very long chain, the bottom of a large ship with a rudder and weed, men who swim in the air with bubbles, a vicar on a ladder, people in hats who look up, a door with arches, fish, a path with stones, the wall of a cave",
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
GROUND = -790.0
WALL = 60.0


def window(w):
    turn = lambda b: np.array([math.sin(b), math.cos(b)])
    for i in range(12):
        b = math.tau * i / 12; c = turn(b); s = np.array([c[1], -c[0]]); w.part = "petal of the window"
        for v in (-1, 1): pts = [c * (0.20 + 0.42 * t) + s * v * 0.105 * math.sin(math.pi * (0.10 + 0.82 * t)) ** 0.8 for t in np.linspace(0, 1, 6)]; [on(w, *((p + q) / 2), math.atan2(q[1] - p[1], q[0] - p[0]), (16, 17, 40), GOLD, 508) for p, q in zip(pts, pts[1:])]
        w.part = "small circle in the window"; m = turn(b + math.tau / 24) * 0.74; d = W.unit(np.array([m[0], m[1], math.sqrt(1 - m @ m)])); w.ring(d * 508, d, 32, 15, 17, 9, GOLD)
    w.part = "middle of the window"; w.ring(Z * 507, Z, 62, 22, 20, 14, GOLD); w.part = "edge of the window"; n = 48; [w.plate(np.array([math.cos(b) * 446, math.sin(b) * 446, 262.0]), W.unit(np.array([math.cos(b), math.sin(b), 0.7])), np.array([-math.sin(b), math.cos(b), 0.0]), (46, 28, math.tau * 446 / n - 4), GOLD if i % 2 else RUBY) for i, b in enumerate(np.arange(n) * math.tau / n)]
    w.part = "very large window"; shell(w, lambda d: (RUBY if int((math.atan2(d[0], d[1]) + math.pi + math.tau / 24) / math.tau * 12) % 2 else JADE) if 0.18 < math.hypot(d[0], d[1]) < 0.64 or d[2] < 0 else (RUBY if d[0] ** 2 + d[1] ** 2 < 0.04 else JADE), 37, 484.0, 46)


def church(w):
    a, h = 72.0, 44.0
    for j in range(36):
        y = GROUND + 22 + h * j; roof = 700 - 1.5 * max(0.0, y - 260)
        for i in range(-13, 14):
            x = (i + 0.5 * (j % 2)) * a; tower = 470 < abs(x) < 800 and y < 520; gable = abs(x) <= 470 and abs(x) < roof - 60
            if not (tower or gable) or x * x + (y * 1.02) ** 2 < 540.0 ** 2 or math.sqrt((abs(x) + 36) ** 2 + (abs(y) + 22) ** 2 + 90 ** 2) > 1090: continue
            if abs(x) < 150 and y < GROUND + 215 - 0.006 * x * x: continue
            lancet = tower and abs(abs(x) - 640) < 40 and (y - GROUND) % 420 > 170; w.part = "tower of the church" if tower else "front of the church"; w.plate(np.array([x, y, WALL + (26 if tower and not lancet else 0)]), Z, X, (h - 4, 40, a - 4), JADE if lancet else (W.BLUE if (i * 3 + j) % 5 else GOLD))
    w.part = "point on the tower"
    for v in (-1, 1):
        for q in (520.0, 640.0, 760.0): [w.plate(np.array([q * v, 548 + 40 * j, WALL + 20]), Z, X, (36, 40, 74 - 24 * j), RUBY if j else GOLD) for j in range(3) if math.hypot(q + 40, 570 + 40 * j) < 1060]
    w.part = "edge of the roof"; [w.plate(np.array([(60 + 62 * i) * v, 745 - 40 * i, WALL + 34]), Z, W.unit(np.array([1.0 * v, -0.65, 0])), (30, 64, 70), RUBY) for v in (-1, 1) for i in range(7)]
    w.part = "cross on the roof"; w.plate(np.array([0.0, 820, WALL + 34]), Z, UP, (24, 24, 130), GOLD); [w.plate(np.array([36.0 * v, 840, WALL + 34]), Z, X, (24, 24, 46), GOLD) for v in (-1, 1)]
    w.part = "arch over the door"
    for m in range(3): r = 128 + 27 * m; [w.plate(np.array([r * math.cos(b), GROUND + 100 + r * math.sin(b), WALL + 40 + 26 * m]), Z, W.unit(np.array([-math.sin(b), math.cos(b), 0])), (22, 30, math.pi * r / 9 - 4), (GOLD, RUBY, JADE)[m]) for b in (math.pi * (i + 0.5) / 9 for i in range(9))]; [w.plate(np.array([r * v, GROUND + 50, WALL + 40 + 26 * m]), Z, UP, (22, 30, 96), (GOLD, RUBY, JADE)[m]) for v in (-1, 1)]
    w.part = "church door"; [w.plate(np.array([36.0 * i, GROUND + 90, WALL]), Z, UP, (33, 20, 170), RUBY if i % 2 else GOLD) for i in (-3, -2, -1, 0, 1, 2, 3)]
    w.part = "side of the church"
    for v in (-1, 1):
        for i in range(6):
            z = -60.0 - 118 * i; [w.plate(np.array([700.0 * v, y, z]), X, UP, (30, 36, 84), RUBY if (i + k) % 4 == 0 else W.BLUE) for k, y in enumerate(np.arange(GROUND + 60, 480, 88.0)) if math.sqrt(720 ** 2 + (abs(y) + 44) ** 2 + z * z) < 1110]
            w.part = "tall window"; [[w.plate(np.array([704.0 * v, -330 + 74 * k, z - 59 + 22 * e]), X, UP, (17, 12, 70), (JADE, GOLD, JADE)[(k + e) % 3]) for e in (-1, 0, 1)] for k in range(8) if math.sqrt(720 ** 2 + (abs(-330 + 74 * k) + 40) ** 2 + (z - 80) ** 2) < 1110]; w.part = "side of the church"


def hull(w, c, g, z):
    """The underneath of a ship. z is how large it is."""
    s = np.cross(UP, g); deep = lambda t: 175 * z * (1 - abs(t) ** 2.6); wide = lambda t: 190 * z * (1 - abs(t) ** 2.2); w.part = "bottom of the ship"; n = 9 if z > 0.8 else 6; step = 62 * 9 * z / n
    for i in range(-n, n + 1):
        t = i / (n + 0.7); m = 11 if z > 0.8 else 7
        for j, q in enumerate(np.linspace(0.12, math.pi - 0.12, m)):
            p = c + g * step * i + s * wide(t) * math.cos(q) - UP * deep(t) * math.sin(q); f = W.unit(s * math.cos(q) * 0.9 - UP * math.sin(q))
            if np.linalg.norm(p) < 1085: w.plate(p, f, g, (484 * z / m * (0.35 + 0.65 * (1 - abs(t) ** 2)), 17, step - 3), RUBY if abs(j - m // 2) < 2 else (GOLD if (i + j) % 6 == 0 else JADE))
        w.part = "weed on the ship"
        if i % 2 == 0 and abs(i) < n - 1: p = c + g * step * i - UP * (deep(t) + 16); w.rod([p, p - UP * 34 + s * 12, p - UP * 74 - s * 9, p - UP * 104 + s * 10], 9, 11, 30, JADE)
        w.part = "bottom of the ship"


def ship(w):
    """Only the underneath of it, because that is all that you can see from down here."""
    c = np.array([-60.0, 900.0, 330.0]); g = W.unit(np.array([0.93, 0.0, -0.36])); s = np.cross(UP, g); hull(w, c, g, 1.0)
    for a, y, r, turn, z in ((1.75, 420.0, 800.0, 0.3, 0.52), (2.75, 250.0, 830.0, -0.2, 0.60), (-1.9, 330.0, 820.0, 0.1, 0.56), (-2.6, 560.0, 690.0, 0.5, 0.48)): o = out(a); d = W.unit(np.cross(UP, o) + o * turn); hull(w, o * r + UP * y, d, z)
    w.part = "rudder"; [w.plate(c + g * 590 - UP * (30 + 52 * k), s, UP, (62, 13, 49), GOLD) for k in range(3) if np.linalg.norm(c + g * 590 - UP * (30 + 52 * k)) < 1090]
    a, b = c - g * 380 - UP * 60, np.array([0.0, 742.0, WALL + 90]); n = 26; pts = [a + (b - a) * i / n + UP * -330 * math.sin(math.pi * i / n) + Z * 130 * math.sin(math.pi * i / n) for i in range(n + 1)]; w.part = "very long chain"
    for i, (p, q) in enumerate(zip(pts, pts[1:])): d = W.unit(q - p); f = W.unit(np.cross(d, X + Z * 0.3)); f = f if i % 2 else np.cross(d, f); L = np.linalg.norm(q - p); e = np.cross(d, f); [w.plate((p + q) / 2 + e * 10 * v, f, d, (8, 9, L - 2), GOLD) for v in (-1, 1)]
    k = np.array([0.0, 690.0, WALL + 96]); w.part = "anchor"; [w.plate(k + UP * (40 - 50 * i), Z, UP, (24, 20, 48), GOLD) for i in range(4)]; w.plate(k + UP * 24, Z, X, (20, 24, 110), GOLD); [w.plate(k + np.array([104 * math.sin(q), -28 - 104 * math.cos(q), 0]), Z, W.unit(np.array([math.cos(q), math.sin(q), 0])), (24, 20, 40), GOLD) for q in (-1.3, -0.9, -0.5, 0.5, 0.9, 1.3)]
    return pts


def swimmer(w, p, d, k):
    """d is the way that he is swimming."""
    T, U = ((GOLD, RUBY), (JADE, GOLD), (RUBY, JADE))[k % 3]; s = W.unit(np.cross(d, Z + UP * 0.2)); u = np.cross(s, d); P = lambda x, y, z: p + s * x + u * y + d * z; w.part = "man who swims"; [w.ring(P(0, 0, 25 * j), d, 22 + 3 * j, 23, 14, 9, T) for j in range(3)]; w.ring(P(0, 0, 86), d, 18, 30, 14, 8, W.BLUE); w.plate(P(0, 0, 106), d, s, (32, 9, 32), U); [w.rod([P(26 * v, 0, 54), P(56 * v, 0, 84), P(30 * v, 0, 122)], 13, 13, 32, T) for v in (-1, 1)]; [w.rod([P(11 * v, 0, -14), P(28 * v, 0, -50), P(10 * v, 0, -84)], 14, 14, 34, U) for v in (-1, 1)]
    w.part = "bubble"; [w.ring(p + d * 92 + Z * 32 + UP * (26 + 34 * j) + X * 9 * math.sin(2 * j + k), Z, 7 + 2.4 * j, 8, 9, 6 + j, W.BLUE) for j in range(4) if np.linalg.norm(p + UP * (120 + 34 * j)) < 1080]


def people(w, chain):
    swimmer(w, np.array([118.0, 690.0, WALL + 170]), W.unit(np.array([-0.75, -0.5, -0.1])), 0)
    for k, (i, side) in enumerate(((8, 1), (15, -1), (21, 1))): p = chain[i] + np.array([72.0 * side, -20, 46]); swimmer(w, p, W.unit(chain[i + 2] - chain[i]), k + 1)
    a, b = np.array([250.0, 300.0, WALL + 170]), np.array([150.0, 640.0, WALL + 110]); d = W.unit(b - a); w.part = "ladder"; [w.rod([a - d * 160 + X * 24 * v, b + X * 24 * v], 10, 10, 60, GOLD) for v in (-1, 1)]; [w.plate(a - d * 130 + d * 40 * i, W.unit(np.cross(X, d)), X, (9, 9, 37), GOLD) for i in range(12)]; person(w, a + d * 90 + Z * 32, W.unit(-Z + X * 0.1), 175, RUBY, W.BLUE, "the vicar", True)
    w.part = "path"; [w.plate(np.array([92.0 * i + 30 * math.sin(j), GROUND - 14, 590.0 - 74 * j]), UP, X, (70, 15, 88), GOLD if (i + j) % 3 == 0 else W.BLUE) for i in (-1, 0, 1) for j in range(7)]; w.part = "grass"; [w.plate(np.array([92.0 * i, GROUND - 14, 590.0 - 88 * j]), UP, Z, (88, 13, 84), JADE if (i + j) % 2 else W.BLUE) for i in range(-6, 7) for j in range(6) if 1 < abs(i) and math.hypot(92.0 * i, 590.0 - 88 * j) < 800]
    for i, (x, z, h) in enumerate(((-330, 520, 215), (-215, 440, 190), (-430, 400, 200), (330, 530, 210), (225, 430, 185), (440, 410, 205), (-560, 300, 190), (560, 300, 195), (-110, 330, 170), (120, 320, 180))): person(w, np.array([float(x), GROUND, float(z)]), W.unit(np.array([-x * 0.002, 0, 0.6 if i % 3 else -0.5])), h, (GOLD, RUBY, JADE)[i % 3], (RUBY, GOLD, GOLD)[i % 3], "the people in hats", True)
    w.part = "fish"
    for i in range(26): a = 0.7 + 0.19 * i; y = 380 + 190 * math.sin(1.7 * i); o = out(a); p = o * 860 + UP * y; d = np.cross(UP, o); T = (GOLD, RUBY, JADE)[i % 3]; [w.ring(p + d * 22 * j, d, (9, 18, 20, 11)[j], 20, 10, 7, T) for j in range(4)]; [w.plate(p - d * 26 + UP * 10 * v, o, W.unit(-d + UP * v), (15, 7, 30), T) for v in (-1, 1)]


def cave(w):
    for m in range(18):
        v = 0.12 + 0.135 * m; r = 1150 * math.sin(v); n = max(5, int(math.tau * r / 146)); w.part = "wall of the cave"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v)
            if (d[2] > 0.62 and m > 3) or d[1] < -0.72: continue
            h = 12 + 13 * ((5 * i + 3 * m) % 4); w.plate(d * (1158 - h / 2), d, np.cross(UP, d), (142, h, math.tau * r / n - 8), PATCH if (i + 2 * m) % 12 == 0 else ROCK)


def build(w):
    window(w)
    chain = ship(w)
    people(w, chain)
    church(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "middle of the window", "petal of the window", "small circle in the window", "edge of the window", "very large window", "anchor", "cross on the roof", "very long chain", "man who swims", "bubble", "hat of the vicar", "head of the vicar", "arm of the vicar", "coat of the vicar", "leg of the vicar", "hat of the people in hats", "head of the people in hats", "arm of the people in hats", "coat of the people in hats", "leg of the people in hats", "ladder", "rudder", "weed on the ship", "bottom of the ship", "fish", "arch over the door", "church door", "edge of the roof", "point on the tower", "tall window", "tower of the church", "front of the church", "side of the church", "path", "grass", "wall of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Anchors", "membrane": "Shoal", "cytoplasm": ("Bubbles", "streams"), "sky": "Leadlight"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Pelican", "element": "Mass", "count": 3},
    {"species": "Osprey", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Goose", "element": "Space", "count": 4},
]
HIVES = []
