"""Under the stage of a theatre in a cave, in the last act."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, box, eye, floor, limb, loose, picture, line

KEY = "hornstonose"
SEED = 6517
NAME = "They Can See Him From the Nose Up"
DESCRIPTION = "The core is the drum that the rope goes round. When you turn the drum the lift goes up. There is a very loud bang, and the trapdoor opens, and the Devil comes up in a puff of smoke with his fork and says that he has come for his soul. That is what is meant to happen. Reg and Colin turn the drum. They got him as far as his nose, and then it was one o'clock. It is in their contract. So the Devil is stood in the hole and all that they can see from the front is his eyes and his horns. He is doing it with his eyebrows. He is very good. Somebody in the third row has fainted. The lady has sung her bit again, eleven times, and she has started putting in things about sandwiches."
ORIGIN = {
    "maker": "the drum of a stage lift, wound with rope, between two toothed wheels",
    "today": "the machinery under a stage with a devil stuck half way through the floor of it",
    "needs": "a drum of rope between two very large toothed wheels, ropes that go up to pulleys, a devil with a tail and a fork who stands on a lift with his head in a hole in the stage, a cloud of smoke round his boots, two men with sandwiches on a box, a stage of boards with lamps along the front and a lady and a knight on it, racks of painted scenery with a moon, clouds, waves and trees, shelves of masks and hats, a brick cave",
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


def stander(w, p, u, f, h, k, q, arm=False):
    """Somebody whose up is u."""
    f = W.unit(f - u * (f @ u)); s = np.cross(u, f); T, U = ((JADE, GOLD), (GOLD, RUBY), (RUBY, JADE), (GOLD, JADE), (RUBY, GOLD))[k % 5]; P = lambda x, y, d=0.0: p + (s * x + u * y + f * d) * h; w.part = "leg of " + q; [w.plate(P(0.12 * v, 0.18, 0.05 * v), f, u, (0.15 * h, 0.15 * h, 0.32 * h), U) for v in (-1, 1)]
    w.part = "coat of " + q; w.plate(P(0, 0.54), f, u, (0.42 * h, 0.27 * h, 0.4 * h), T); w.part = "arm of " + q; [w.plate(P(0.29 * v, 0.84 if arm else 0.52), f, W.unit(u + s * 0.35 * v) if arm else u, (0.12 * h, 0.13 * h, 0.38 * h), T) for v in (-1, 1)]; w.part = "head of " + q; w.plate(P(0, 0.88), f, u, (0.27 * h, 0.25 * h, 0.26 * h), U)
    if k % 3 == 0: w.part = "hat of " + q; w.plate(P(0, 1.05), u, s, (0.42 * h, 0.07 * h, 0.42 * h), T)


def out(a):
    return np.array([math.sin(a), 0.0, math.cos(a)])


STAGE = 632.0
HOLE = np.array([0.0, 0.0, 575.0])


def wheel(w, c, axis, r, teeth, T, U, wide=30):
    """A toothed wheel with spokes that lie on the outside of it."""
    s = W.unit(np.cross(axis, UP)); t = np.cross(axis, s); w.part = "toothed wheel"; w.ring(c, axis, r, wide, 34, max(12, int(math.tau * r / 78)), T); w.part = "tooth"
    for i in range(teeth): b = math.tau * i / teeth; d = s * math.cos(b) + t * math.sin(b); w.plate(c + d * (r + 36), d, axis, (math.tau * r / teeth * 0.48, 34, wide), U)


def drum(w):
    w.part = "rope on the drum"
    for i in range(-10, 11):
        x = 29.0 * i; r = math.sqrt(512.0 ** 2 - x * x); n = int(math.tau * r / 58)
        for q in range(n): b = math.tau * (q + 0.5 * (i % 2)) / n; d = Z * math.cos(b) + UP * math.sin(b); w.plate(X * x + d * r, d, W.unit(np.cross(X, d) + X * 0.16), (24, 19, math.tau * r / n - 5), GOLD if i % 7 else RUBY)
    for v in (-1, 1):
        wheel(w, X * 352 * v, X, 500, 40, RUBY, JADE, 40); w.part = "spoke"
        for i in range(10):
            b = math.tau * i / 10; d = Z * math.cos(b) + UP * math.sin(b)
            for t in (0.12, 0.30, 0.48, 0.66): e = W.unit(X * v * math.cos(t) + d * math.sin(t)); w.plate(e * 512, e, W.unit(-X * v * math.sin(t) + d * math.cos(t)), (34, 17, 84), JADE)
        w.part = "axle"; [w.ring(X * v * (524 + 30 * j), X, 74 - 14 * j, 28, 26, 14 - 2 * j, GOLD) for j in range(4)]
    w.part = "core of the drum"; shell(w, lambda d: W.BLUE if abs(d[0]) > 0.62 else None, 33, 484.0, 50)
    for v in (-1, 1):
        for k, (y, z, r) in enumerate(((-330.0, 560.0, 158.0), (430.0, -520.0, 130.0))): wheel(w, np.array([352.0 * v, y, z]), X, r, 14, GOLD, W.BLUE, 34); w.part = "axle"; w.ring(np.array([352.0 * v, y, z]), X, 34, 44, 24, 10, RUBY)


def devil(w):
    c = HOLE + UP * 246; w.part = "lift"; [w.plate(c + X * (-88 + 44 * i) - UP * 12, UP, Z, (40, 18, 190), GOLD if i % 2 else W.BLUE) for i in range(5)]; [w.plate(c + Z * 84 * v - UP * 32, UP, X, (22, 18, 224), RUBY) for v in (-1, 1)]
    w.part = "boot of the devil"; [w.plate(c + X * 40 * v + UP * 13 + Z * 10, UP, Z, (36, 24, 66), GOLD) for v in (-1, 1)]; w.part = "leg of the devil"; [w.ring(c + X * 38 * v + UP * (42 + 32 * j), UP, 17 + 1.5 * j, 28, 11, 9, RUBY) for v in (-1, 1) for j in range(3)]
    w.part = "body of the devil"; [w.ring(c + UP * (140 + 31 * j), UP, (55, 52, 56, 64, 60, 42)[j], 27, 14, 14, RUBY if j != 1 else GOLD) for j in range(6)]; w.part = "neck of the devil"; w.ring(c + UP * 322, UP, 22, 24, 12, 9, RUBY)
    w.part = "horn of the devil"
    for v in (-1, 1): L = [c + UP * (436 + 46 * t) + X * v * (32 + 62 * math.sin(2.2 * t)) for t in (0.0, 0.4, 0.8, 1.2, 1.6, 2.0)]; [w.plate((p + q) / 2, Z, W.unit(q - p), (28 - 4 * i, 28 - 4 * i, np.linalg.norm(q - p) - 2), GOLD) for i, (p, q) in enumerate(zip(L, L[1:]))]
    w.part = "head of the devil"; [w.ring(c + UP * (350 + 29 * j), UP, (36, 46, 48, 38)[j], 26, 14, 13, RUBY) for j in range(4)]; w.part = "beard of the devil"; [w.plate(c + Z * (50 - 3 * j) + UP * (338 - 20 * j), Z, X, (17, 12, 36 - 11 * j), GOLD) for j in range(3)]
    w.part = "eyebrow of the devil"; [w.plate(c + X * 20 * v + Z * 60 + UP * 428, Z, W.unit(X * v + UP * 0.6), (10, 11, 36), GOLD) for v in (-1, 1)]; w.part = "eye of the devil"; [w.plate(c + X * 18 * v + Z * 62 + UP * 408, Z, X, (14, 10, 18), W.BLUE) for v in (-1, 1)]
    w.part = "arm of the devil"; [w.rod([c + X * 74 * v + UP * 280, c + X * 118 * v + UP * 226 + Z * 10, c + X * (150 if v > 0 else 64) * v + UP * (250 if v > 0 else 190) + Z * (34 if v > 0 else 66)], 26, 26, 40, RUBY) for v in (-1, 1)]
    p = c + X * 168 + Z * 40; w.part = "fork"; w.rod([p + UP * 20, p + UP * 268], 13, 13, 48, W.BLUE); w.plate(p + UP * 282, Z, X, (14, 14, 92), JADE); [w.plate(p + UP * 268 + X * 40 * v + UP * 42, Z, UP, (14, 14, 52), JADE) for v in (-1, 0, 1)]
    w.part = "tail of the devil"; L = [c + np.array([-30 - 190 * t, 150 - 330 * t + 150 * t * t + 40 * math.sin(6 * t), -60.0 + 150 * t]) for t in np.linspace(0, 1, 13)]; w.rod(L, 17, 17, 34, RUBY); e = W.unit(L[-1] - L[-2]); g = W.unit(np.cross(Z, e)); [w.plate(L[-1] + e * (16 + 21 * j), Z, g, (18, 14, 62 - 24 * j), GOLD) for j in range(3)]
    w.part = "smoke"
    for i in range(30): a = 2.39996 * i; r = 150 + 9.0 * i; q = c + out(a) * r * np.array([1.0, 0, 0.45]) + UP * (-30 + 26 * math.sin(1.7 * i) - 0.4 * i); u = W.unit(q + UP * 10); w.ring(q, u, 26 + 8 * (i % 3), 18, 17, 9, W.BLUE if i % 4 else JADE)
    for v in (-1, 1):
        for z in (-84.0, 84.0): a = c + X * 112 * v + Z * z; b = np.array([430.0 * v, STAGE - 52, 575.0 + z * 0.5]); w.part = "rope of the lift"; w.rod([a, a + UP * 238 + X * v * 34], 9, 9, 48, GOLD); w.rod([a + UP * 238 + X * v * 34, b], 9, 9, 48, GOLD); w.part = "pulley"; w.ring(b, Z, 34, 20, 13, 11, JADE); w.part = "rope to the drum"; w.rod([b + X * v * 34, np.array([250.0 * v, 250.0, 452.0 + z * 0.3])], 9, 9, 48, GOLD)


def stage(w):
    n = 23
    for i in range(n):
        x = -900 + 80.0 * i; L = math.sqrt(max(0.0, 935.0 ** 2 - x * x)); k = max(1, int(2 * L / 128)); w.part = "board of the stage"
        for j in range(k):
            z = -L + 2 * L * (j + 0.5) / k
            if abs(x) < 150 and abs(z - 575) < 160: continue
            if z > 780: continue
            w.plate(np.array([x, STAGE + 10.0, z]), UP, Z, (72, 17, 2 * L / k - 6), RUBY if (i + j) % 7 == 0 else W.BLUE)
        if i % 4 == 1: w.part = "beam of the stage"; [w.plate(np.array([x + 40, STAGE - 20.0, z]), UP, Z, (26, 34, 118), GOLD) for z in np.arange(-L + 80, min(L - 60, 760), 124.0) if not (abs(x + 40) < 200 and abs(z - 575) < 190)]
    w.part = "edge of the hole"; [w.plate(HOLE + UP * (STAGE + 28) + d * 132, UP, np.cross(UP, d), (24, 14, 230), GOLD) for d in (X, -X, Z, -Z)]
    w.part = "trapdoor"; [w.plate(HOLE + UP * (STAGE + 104) + X * v * 160, W.unit(X * v + UP * 0.12), Z, (140, 12, 220), JADE) for v in (-1, 1)]
    w.part = "lamp of the stage"
    for i in range(15): x = -420 + 60.0 * i; z = 800.0; w.ring(np.array([x, STAGE + 34, z]), UP, 15, 24, 9, 8, GOLD); w.plate(np.array([x, STAGE + 48, z + 24]), Z, X, (46, 9, 50), JADE)
    for q, (x, z, f, h, T, U) in {"the lady": (-330.0, 480.0, X, 236, JADE, GOLD), "the knight": (400.0, 440.0, -X, 236, GOLD, W.BLUE)}.items(): person(w, np.array([x, STAGE + 20, z]), W.unit(f + Z * 0.5), h, T, U, q, True)
    w.part = "curtain"
    for i in range(26): a = math.pi / 2 + 0.2 + (math.pi - 0.4) * i / 25; o = out(a); [w.plate(o * (848 + 10 * (i % 2) - 104 * j) + UP * (STAGE + 78 + 98 * j), W.unit(o + UP * 0.6 * j), UP, (84 - 9 * j, 13, 94), RUBY if i % 5 else GOLD) for j in range(3)]


def scenery(w):
    """The racks at the sides, with things that are painted on boards."""
    for v in (-1, 1):
        for y in (-520.0, -240.0, 40.0, 320.0):
            r = math.sqrt(1080.0 ** 2 - y * y); w.part = "rack"
            for i in range(7): a = v * (1.02 + 0.215 * i); w.plate(out(a) * (r - 40) + UP * y, UP, np.cross(UP, out(a)), (96, 17, r * 0.215 - 10), GOLD if i % 2 else W.BLUE)
            for i in range(7):
                a = v * (1.02 + 0.215 * i); o = out(a); s = np.cross(UP, o); c = o * (r - 56) + UP * (y + 10); k = (i + int((y + 520) / 280) * 3 + (v > 0) * 2) % 7; f = -o
                if k == 0: w.part = "painted moon"; g = c + UP * 112; [w.ring(g, f, 24 + 34 * j, 13, 30, 9 + 9 * j, GOLD) for j in range(3)]; [w.plate(g + f * 14 + s * 26 * e + UP * 20, f, UP, (14, 11, 20), RUBY) for e in (-1, 1)]; w.plate(g + f * 14 - UP * 34, f, s, (12, 11, 60), RUBY)
                elif k == 1: w.part = "painted cloud"; [w.ring(c + UP * (96 + 26 * (e % 2)) + s * 46 * (e - 1.5), f, 34, 14, 40, 12, W.BLUE) for e in range(4)]; w.rod([c, c + UP * 58], 12, 12, 50, GOLD)
                elif k == 2: w.part = "painted wave"; [w.plate(c + s * (-88 + 44 * e) + UP * (24 + 42 * j + 14 * (e % 2)) + f * 16 * (2 - j), f, W.unit(s + UP * (0.6 if e % 2 else -0.6)), (24, 12, 50), JADE if (e + j) % 2 else W.BLUE) for e in range(5) for j in range(4)]
                elif k == 3: w.part = "painted tree"; w.plate(c + UP * 48, f, UP, (30, 13, 90), GOLD); [w.plate(c + UP * (106 + 30 * j), f, s, (26, 13, 168 - 36 * j), JADE) for j in range(4)]
                elif k == 4: w.part = "painted tower"; [w.plate(c + UP * (24 + 42 * j) + s * 36 * e, f, s, (38, 13, 34), RUBY if (j + e) % 2 else W.BLUE) for j in range(4) for e in (-1, 0, 1) if not (e == 0 and j == 1)]; [w.plate(c + UP * 192 + s * 38 * e, f, UP, (24, 13, 30), RUBY) for e in (-1, 0, 1)]
                elif k == 5: person(w, c, f, 190, (RUBY, GOLD)[i % 2], JADE, "a suit on a stand")
                else: w.part = "mask"; [(w.ring(c + UP * (58 + 92 * j) + s * 48 * e, f, 26, 13, 24, 12, (GOLD, JADE, RUBY)[(j + e) % 3]), w.plate(c + UP * (52 + 92 * j) + s * 48 * e + f * 12, f, s, (9, 10, 28), W.BLUE)) for j in range(2) for e in (-1, 1)]


def below(w):
    Y = -790.0; w.part = "floor"
    for j in range(8):
        r = 56 + 104.0 * j; n = max(6, int(math.tau * r / 104)); [w.plate(out(math.tau * (i + 0.5 * (j % 2)) / n) * r + UP * (Y - 9), UP, np.cross(UP, out(math.tau * (i + 0.5 * (j % 2)) / n)), (98, 16, math.tau * r / n - 6), JADE if (i + 2 * j) % 7 == 0 else W.BLUE) for i in range(n)]
    c = np.array([0.0, Y, 560.0]); w.part = "box"; [w.plate(c + UP * (20 + 37 * j) + Z * 66 * e, Z, X, (34, 13, 320), GOLD) for j in range(3) for e in (-1, 1)]; [w.plate(c + UP * 118 + X * (-132 + 66 * i), UP, Z, (61, 14, 146), GOLD if i % 2 else RUBY) for i in range(5)]
    for v, q in ((-1, "Reg"), (1, "Colin")):
        p = c + X * 92 * v + UP * 126; person(w, p, W.unit(Z - X * 0.3 * v), 196, JADE if v < 0 else RUBY, W.BLUE if v < 0 else GOLD, q); w.part = "sandwich"; g = p + UP * 112 + Z * 62 - X * 20 * v; [w.plate(g + UP * 13 * j, UP, X, (40 - 4 * (j == 1), 10, 52), W.BLUE if j != 1 else JADE) for j in range(3)]
    w.part = "clock"; k = np.array([0.0, -600.0, -760.0]); [w.ring(k, W.unit(Z + UP * 0.1), 30 + 42 * j, 14, 38, 9 + 8 * j, W.BLUE if j < 2 else GOLD) for j in range(3)]
    for v in (-1, 1):
        q = np.array([430.0 * v, Y + 4, 330.0]); wheel(w, q + UP * 210, W.unit(X * v + Z * 0.5), 128, 12, GOLD, RUBY, 24); w.part = "post of a wheel"; w.rod([q, q + UP * 172], 24, 24, 58, W.BLUE); w.ring(q + UP * 210, W.unit(X * v + Z * 0.5), 26, 40, 22, 9, JADE)


def cave(w):
    for m in range(17):
        v = 0.66 + 0.118 * m; r = 1150 * math.sin(v); n = max(5, int(math.tau * r / 128)); w.part = "brick"
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; d = math.sin(v) * out(a) + UP * math.cos(v)
            if d[2] > 0.42 or d[1] * 1150 < -830: continue
            h = 12 + 9 * ((5 * i + 3 * m) % 4); w.plate(d * (1158 - h / 2), d, np.cross(UP, d), (124, h, math.tau * r / n - 7), RUBY if (i + m) % 5 == 0 else W.BLUE)


def build(w):
    drum(w)
    devil(w)
    stage(w)
    below(w)
    scenery(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the devil", "eyebrow of the devil", "beard of the devil", "horn of the devil", "head of the devil", "neck of the devil", "body of the devil", "arm of the devil", "boot of the devil", "leg of the devil", "tail of the devil", "fork", "lift", "rope on the drum", "tooth", "toothed wheel", "spoke", "axle", "core of the drum", "rope of the lift", "rope to the drum", "pulley", "hat of Reg", "head of Reg", "arm of Reg", "coat of Reg", "leg of Reg", "hat of Colin", "head of Colin", "arm of Colin", "coat of Colin", "leg of Colin", "hat of the lady", "head of the lady", "arm of the lady", "coat of the lady", "leg of the lady", "hat of the knight", "head of the knight", "arm of the knight", "coat of the knight", "leg of the knight", "sandwich", "box", "clock", "post of a wheel", "smoke", "edge of the hole", "trapdoor", "lamp of the stage", "beam of the stage", "board of the stage", "curtain", "painted moon", "painted cloud", "painted wave", "painted tree", "painted tower", "mask", "hat of a suit on a stand", "head of a suit on a stand", "arm of a suit on a stand", "coat of a suit on a stand", "leg of a suit on a stand", "rack", "floor", "brick")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gears", "membrane": "Lampions", "cytoplasm": ("Spark", "rings"), "sky": "Hearth"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Silverfish", "element": "Space", "count": 4},
]
HIVES = []
