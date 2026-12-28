"""An underground river, and the house that it goes under."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "cavekayak"
SEED = 6088
NAME = "He Has Gone Left"
DESCRIPTION = "The core is a pie. It is steak and onion, and it is Thursday. There is a place where the river goes two ways, and there is a very clear sign there, in three languages, and it says to go right. He had a look down the left. It looked nicer. So he has been in the dark for about six hours, and he has gone down eleven waterfalls, and one of them was backwards. And it got narrower, and it got a great deal faster, and there was a sort of a pop. And he came up through the floor of a kitchen in Halifax. He had still got his helmet on. There were nine of them round the table, and nobody said anything. The father had a fork half way. And then the grandmother got up, and she got another plate. She said that he was the third one this month, and did he like gravy. He has told them that he is terribly sorry about the floor. She says that it always does that. The small boy wants to know if he can keep the paddle. There are two men at the end of the table already, in helmets, drying up."
ORIGIN = {
    "maker": "a pie",
    "today": "with an underground river that has come up beside it",
    "needs": "a very large round pie with leaves of pastry on it and a crust all the way round and steam, an enormous knife and an enormous fork, a river that winds down round the walls with kayaks in it, waterfalls, a family sitting at a long curved table with plates, a man seen from behind in a helmet with a paddle, a kayak with its nose up out of a hole in the floor, a jug of gravy, stones that hang",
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


def pie(w):
    w.part = "leaf of pastry"
    for h in 2 * math.pi * np.arange(6) / 6 + 0.5: [on(w, r * math.cos(h), r * math.sin(h), h, (g, 32, 40), RUBY, 512) for r, g in ((0.17, 40), (0.25, 66), (0.33, 78), (0.41, 58), (0.49, 28))]
    w.part = "hole in the pie"; [on(w, 0.075 * math.cos(h), 0.075 * math.sin(h), h, (30, 34, 24), JADE, 514) for h in np.arange(7) * 2 * math.pi / 7]
    w.part = "crust"; n = 30
    for i in range(n): h = 2 * math.pi * i / n; d = np.array([math.cos(h) * 0.80, math.sin(h) * 0.80, 0.60]); w.plate(d * 532, W.unit(d + 0.5 * Z), W.unit(np.array([math.cos(h) + 0.5 * math.sin(h), math.sin(h) - 0.5 * math.cos(h), -0.8])), (62, 54, 128), GOLD if i % 2 else W.BLUE)
    w.part = "side of the pie"; shell(w, lambda d: GOLD, 27, 474.0, 56)
    w.part = "steam"
    for v in (-1, 0, 1): w.rod([np.array([v * 170 + 46 * math.sin(m * 1.1 + v), 560 + 62 * m - 40 * abs(v), 130]) for m in range(7)], 26, 26, 56, W.BLUE)


def cutlery(w):
    w.part = "fork"; q = lambda x, y: np.array([x, y, 150.0 - 0.10 * abs(y)]); w.rod([q(690, -400), q(690, 40)], 46, 26, 74, JADE); w.plate(q(690, 74), Z, X, (56, 26, 186), JADE); [w.rod([q(690 + 53 * j, 106), q(690 + 53 * j, 330)], 26, 26, 72, JADE) for j in (-1.5, -0.5, 0.5, 1.5)]
    w.part = "knife"; w.rod([q(-690, -400), q(-690, -60)], 54, 28, 74, RUBY); [w.plate(q(-690 - (0, 0, 0, 0, 10, 22)[j], -20 + 66 * j), Z, UP, ((96, 96, 96, 96, 76, 46)[j], 24, 62), JADE) for j in range(6)]


def river(w):
    n = 170; T = 2.6; P = []
    for i in range(n + 1): u = i / n; a = 0.86 + (2 * math.pi - 1.72) * (0.5 - 0.5 * math.cos(math.pi * T * u)); P.append((a, 760 - 1080 * u + 30 * math.sin(u * 40)))
    for i, ((a, y), (b, z)) in enumerate(zip(P, P[1:])):
        R = min(990, math.sqrt(max(1, 1085 ** 2 - (abs(y) + 90) ** 2))); p = np.array([math.sin(a) * R, y, math.cos(a) * R]); q = np.array([math.sin(b) * R, z, math.cos(b) * R]); d = q - p; L = np.linalg.norm(d); o = W.unit(p * np.array([1, 0, 1])); d = W.unit(d if L > 8 else -UP); w.part = "river"; e = W.unit(np.cross(d, o)); e = e if e[1] > 0 else -e
        w.plate((p + q) / 2, e, d, (118, 26, max(30, L) * 0.95), JADE if i % 3 else W.BLUE)
        if i % 3 == 0: w.part = "bank of the river"; w.plate((p + q) / 2 + o * 78 + UP * 14, e, d, (32, 50, max(30, L * 2.6)), W.BLUE)
        if i % 13 == 6 and L > 20: w.part = "kayak in the river"; c = (p + q) / 2 + e * 32; [w.plate(c + d * 34 * j, e, W.unit(d), (34 - 13 * abs(j), 24, 33), RUBY) for j in (-2, -1, 0, 1, 2)]; w.part = "helmet in a kayak"; w.ring(c + e * 40, e, 12, 34, 14, 7, GOLD)


def table(w):
    n = 23; R = 735
    for i in range(n):
        a = 2 * math.pi * i / n; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o)
        if o[2] > 0.52: continue
        w.part = "table"; w.plate(o * R + UP * (GROUND + 118), UP, s, (150, 24, 2 * math.pi * R / n * 0.96), RUBY); w.part = "leg of the table"; i % 3 == 0 and w.plate(o * R + UP * (GROUND + 54), o, UP, (26, 26, 100), W.BLUE)
        w.part = "plate on the table"; w.ring(o * (R - 22) + UP * (GROUND + 138), UP, 18, 12, 24, 9, W.BLUE); t = (JADE, GOLD, W.BLUE)[i % 3]; c = o * (R + 116) + UP * (GROUND + 30); w.part = "person at the table"; [w.ring(c + UP * (34 + 46 * j), UP, 30 - 3 * j, 45, 22, 9, t) for j in range(4)]; w.part = "head of a person at the table"; w.ring(c + UP * 222, UP, 18, 44, 19, 9, GOLD if t != GOLD else RUBY)


def front(w):
    c = np.array([-345.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); walker(w, c, f, 1.5, RUBY, JADE, GOLD, (52, 52), "man"); s = np.cross(UP, f); w.part = "paddle"; p = c + f * 96 + UP * 138; d = W.unit(s + 0.42 * UP); w.rod([p - d * 170, p + d * 170], 18, 18, 56, W.BLUE); [w.plate(p + d * v * 208, W.unit(f), d, (58, 16, 72), JADE) for v in (-1, 1)]
    k = np.array([385.0, GROUND + 24, 650.0]); w.part = "kayak"; u = W.unit(UP + 0.55 * X); e = W.unit(np.cross(u, Z)); [w.ring(k + u * (16 + 46 * j), u, (52, 56, 54, 46, 34, 18)[j], 45, 22, (13, 13, 13, 11, 9, 6)[j], RUBY if j != 3 else GOLD) for j in range(6)]; w.part = "broken floor"; [w.plate(k + (X * math.cos(h) + Z * math.sin(h)) * 104 + UP * 16, W.unit(UP + 0.8 * (X * math.cos(h) + Z * math.sin(h))), X * -math.sin(h) + Z * math.cos(h), (50, 20, 62), W.BLUE) for h in np.arange(9) * 2 * math.pi / 9]
    b = np.array([75.0, GROUND + 24, 735.0]); w.part = "jug of gravy"; [w.ring(b + UP * (16 + 27 * j), UP, (28, 32, 27, 22)[j], 26, 14, 11, GOLD) for j in range(4)]; w.rod([b + X * 44 + UP * 92, b + X * 74 + UP * 72, b + X * 72 + UP * 38, b + X * 46 + UP * 22], 14, 14, 30, GOLD)
    w.part = "floor of the cave"; ground(w, lambda m, q: W.BLUE if (m + q) % 2 else (JADE if m % 3 == 0 else GOLD if q % 6 == 0 else W.BLUE))


def build(w):
    pie(w)
    front(w)
    cutlery(w)
    table(w)
    river(w)
    hanging(w, low=0.90)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "leaf of pastry", "hole in the pie", "crust", "side of the pie", "steam", "paddle", "hat of a man", "head of a man", "man", "leg of a man", "arm of a man", "kayak", "broken floor", "jug of gravy", "fork", "knife", "plate on the table", "head of a person at the table", "person at the table", "table", "leg of the table", "helmet in a kayak", "kayak in the river", "river", "bank of the river", "stone that hangs", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Cutlery", "cytoplasm": ("Rain", "streams"), "sky": "Hearth"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Otter", "element": "Mass", "count": 3},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Dragonfly", "element": "Space", "count": 4},
]
HIVES = []
