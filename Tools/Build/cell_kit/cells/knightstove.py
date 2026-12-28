"""A bears' cave in the winter, with the stove going and everybody in."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "knightstove"
SEED = 6312
NAME = "He Is Very Good about the Toast"
DESCRIPTION = "The core is his helmet. Sir Osbert came up here to fight the bears. He had come a long way, and it was raining, and he stood in the door and he held up his sword and he said, have at you. And he stopped like that. It was the joints. He had rusted solid, he could move one eye. Well, they could not leave him out in it. It took five of them to get him in, and they stood him by the wall, and he was dripping, so they put a bit of coal in him to dry him off. It goes in at the front. He draws beautifully. They have never been so warm. There is a kettle stands on his head, and somebody's socks are on his arm, and if you lift the visor there is a place in there that is just right for a slice. He says when it is done. He goes, mm. That was seven winters ago. And on the Sunday there was a knock, it was a boy called Cedric with an oil can, he had been looking in every cave there is. He did the elbow, and he did the neck. It all went quiet. There were forty bears there, each with a slice of toast. And he put his arm up and he undid his visor by himself. He looked at the snow, and he looked at them. He asked Cedric if he would mind just doing that arm again, it was a bit stiff, and then shutting the door, because there was somebody's crumpet in."
ORIGIN = {
    "maker": "the helmet of a knight who is a stove",
    "today": "a cave where a rusted knight has been the bears' stove for seven winters",
    "needs": "a very large round stone with a helmet on it and fire in the slots, rows of small bears with toast on ledges all the way round a cave, a boy from behind with an oil can and a feather in his cap, a suit of armour with a fire in its chest and a kettle on its head and a pipe going up, a plate with a heap of toast",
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


def helmet(w):
    Q = 0.061; S = (".......pp.....", ".....pppppp...", "....pppp.ppp..", "....hhhhhh.pp.", "..hhhhhhhhhh..", ".hhhhhhhhhhhh.", ".hhhhhhhhhhhh.", ".ssssssssssss.", ".ooooohhooooo.", ".ssssssssssss.", ".hhohohhohohh.", ".hhohohhohohh.", "..hohohhohoh..", "..hhhhhhhhhh..", "...hhhhhhhh...", "..ssssssssss..")
    for j, r in enumerate(S):
        for i, ch in enumerate(r):
            if ch == ".": continue
            w.part = {"p": "plume of the helmet", "h": "steel of the helmet", "s": "band of the helmet", "o": "fire in the slot"}[ch]; on(w, (6.5 - i) * Q, 0.47 - j * Q, 0.0, (28.5, 24 if ch in "so" else 17, 28.5), {"p": GOLD, "h": JADE, "s": W.BLUE, "o": GOLD}[ch], 501 if ch in "so" else 497)
    w.part = "side of the helmet stone"; shell(w, lambda d: RUBY, 27, 474.0, 56)


def bear(w, c, o, k):
    g = np.cross(UP, o); t = (GOLD, W.BLUE, RUBY, W.BLUE)[k % 4]; K = 1.0 + 0.16 * (k % 3 - 1); w.part = "small bear"; [w.ring(c + UP * (17 + 30 * j) * K, UP, (30, 27)[j] * K, 29 * K, 18, (8, 7)[j], t) for j in range(2)]; w.ring(c + UP * 78 * K, UP, 19 * K, 29 * K, 17, 7, t); w.plate(c + UP * 96 * K, UP, g, (24 * K, 9, 24 * K), t); w.part = "ear of a small bear"; [w.plate(c + (g * 20 * v + UP * 101) * K, o, UP, (14 * K, 11, 14 * K), t) for v in (-1, 1)]; w.part = "nose of a small bear"; w.plate(c - o * 32 * K + UP * 72 * K, o, UP, (17 * K, 11, 14 * K), JADE)
    z = c - o * 46 * K + UP * 30 * K; w.part = "slice of toast"; w.plate(z, W.unit(o - UP * 0.2), UP, (36, 8, 30), GOLD if t != GOLD else RUBY); [w.plate(z + g * 11 * v + UP * 21, W.unit(o - UP * 0.2), UP, (17, 8, 12), GOLD if t != GOLD else RUBY) for v in (-1, 1)]


def cave(w):
    M, R = 27, 1060.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 10 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "rock of the warm cave"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), (JADE if i % 2 else GOLD) if d[1] > 0.56 and (3 * i + 4 * k) % 3 == 0 else W.BLUE)
    for q, y in enumerate((-446, -272, -98, 76, 250, 424)):
        r = math.sqrt(985 ** 2 - (abs(y) + (100 if y > -99 else 0)) ** 2) - 54; n = int(2 * math.pi * r / 82); m = int(2 * math.pi * r / 124)
        for i in range(n):
            a = 2 * math.pi * i / n; o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o)
            if o[2] * r > 520: continue
            w.part = "ledge of the warm cave"; w.plate(o * (r + 4) + UP * (y - 12), UP, g, (112, 20, 2 * math.pi * r / n * 0.94), W.BLUE if i % 5 else JADE)
        for i in range(m):
            a = 2 * math.pi * (i + 0.5 * (q % 2)) / m; o = np.array([math.sin(a), 0, math.cos(a)])
            if o[2] * r > 490: continue
            bear(w, o * (r + 8) + UP * (y - 1), o, 3 * i + 2 * q)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "hose of Cedric"; [w.ring(c + s * 26 * v + UP * (18 + 34 * j), UP, 20, 33, 22, 7, GOLD if v > 0 else W.BLUE) for v in (-1, 1) for j in range(3)]; w.part = "tunic of Cedric"; [w.ring(c + UP * (106 + 33 * j), UP, (68, 57, 54, 44)[j], 32, 27, (15, 13, 12, 10)[j], JADE) for j in range(4)]; w.part = "head of Cedric"; w.ring(c + UP * 234, UP, 31, 30, 26, 8, W.BLUE); w.part = "hair of Cedric"; [w.plate(c + (s * math.cos(a) - f * math.sin(a)) * 45 + UP * 230, W.unit(s * math.cos(a) - f * math.sin(a)), UP, (21, 12, 34), GOLD) for a in np.linspace(0.0, math.pi, 7)]; w.part = "cap of Cedric"; w.ring(c + UP * 262, UP, 43, 18, 28, 10, RUBY); w.ring(c + UP * 280, UP, 27, 17, 26, 7, RUBY); w.rod([c + s * 40 + UP * 270, c + s * 72 + UP * 316 - f * 10, c + s * 76 + UP * 356 - f * 24], 17, 8, 30, GOLD)
    w.part = "arm of Cedric"; w.rod([c + s * 54 + UP * 208, c + s * 98 + UP * 170, c + s * 100 + UP * 132], 19, 19, 34, JADE); w.rod([c - s * 54 + UP * 208, c - s * 100 + UP * 206 + f * 12, c - s * 116 + UP * 246 + f * 32], 19, 19, 34, JADE); w.part = "oil can"; e = c - s * 120 + UP * 268 + f * 38; [w.ring(e + UP * (4 + 21 * j), UP, (28, 25, 14)[j], 20, 14, (8, 8, 6)[j], RUBY if j != 1 else GOLD) for j in range(3)]; w.rod([e + UP * 58, e + UP * 82 - s * 12, e + UP * 112 - s * 44], 8, 8, 32, GOLD)
    p = np.array([395.0, GROUND + 24, 640.0]); w.part = "foot of Sir Osbert"; [w.plate(p + X * 36 * v + Z * 26 + UP * 13, UP, Z, (40, 22, 84), W.BLUE) for v in (-1, 1)]; w.part = "leg of Sir Osbert"; [w.ring(p + X * 34 * v + UP * (42 + 33 * j), UP, (25, 28, 27)[j], 32, 24, 8, JADE if j != 1 else GOLD) for v in (-1, 1) for j in range(3)]; w.part = "breastplate of Sir Osbert"
    for j in range(4):
        r = (66, 74, 78, 66)[j]; n = 14
        for i in range(n):
            a = math.tau * i / n; o = X * math.cos(a) + Z * math.sin(a)
            if not (j in (1, 2) and math.sin(a) > 0.82): w.plate(p + o * r + UP * (142 + 35 * j), o, UP, (math.tau * r / n * 0.9, 18, 34), JADE if j else GOLD)
    w.part = "fire in Sir Osbert"; [w.plate(p + Z * 68 + X * (-20 + 13 * i) + UP * (190 + 6 * (i % 2)), Z, W.unit(UP + X * 0.12 * (-1) ** i), (11, 11, 50), GOLD if i % 2 == 0 else RUBY) for i in range(4)]; w.part = "bar of the grate"; [w.plate(p + Z * 92 + UP * (172 + 24 * j), Z, X, (7, 9, 60), W.BLUE) for j in range(3)]
    h = p + UP * 306; w.part = "helmet of Sir Osbert"; [w.ring(h + UP * 29 * j, UP, (38, 43, 34)[j], 28, 26, (9, 10, 8)[j], JADE) for j in range(3)]; w.part = "visor of Sir Osbert"; w.plate(h + Z * 60 + UP * 30, Z, X, (10, 10, 52), GOLD); [w.plate(h + Z * 60 + X * (-15 + 15 * i) + UP * 6, Z, UP, (6, 10, 22), RUBY) for i in range(3)]; w.part = "kettle on his head"; k = h + UP * 82; [w.ring(k + UP * (10 + 22 * j), UP, (32, 28)[j], 21, 22, (8, 7)[j], RUBY) for j in range(2)]; w.rod([k + X * 34 + UP * 14, k + X * 62 + UP * 38], 11, 11, 26, RUBY); w.rod([k - X * 24 + UP * 44, k - X * 14 + UP * 72, k + X * 14 + UP * 72, k + X * 24 + UP * 44], 8, 8, 26, GOLD)
    w.part = "arm of Sir Osbert"; w.rod([p + X * 86 + UP * 252, p + X * 128 + UP * 218, p + X * 142 + UP * 158], 27, 27, 38, JADE); w.rod([p - X * 86 + UP * 252, p - X * 130 + UP * 262, p - X * 146 + UP * 330], 27, 27, 38, JADE); w.part = "sword of Sir Osbert"; b = p - X * 148 + UP * 356; w.plate(b, UP, X, (14, 12, 60), GOLD); [w.plate(b + UP * (30 + 42 * j), Z, UP, (20 - 3 * j, 9, 40), W.BLUE) for j in range(3)]
    w.part = "sock on his arm"; [(w.plate(p - X * (92 + 26 * i) + Z * 22 + UP * (226 - 2 * i), Z, UP, (19, 10, 42), t), w.plate(p - X * (98 + 26 * i) + Z * 22 + UP * (198 - 2 * i), Z, X, (17, 10, 29), t)) for i, t in enumerate((RUBY, GOLD))]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "plate of toast"; w.ring(q + UP * 9, UP, 50, 11, 26, 13, W.BLUE); w.plate(q + UP * 9, UP, X, (60, 9, 60), W.BLUE); w.part = "toast on the plate"; [w.plate(q + UP * (24 + 17 * j) + X * 7 * math.sin(2.2 * j) + Z * 5 * math.cos(1.7 * j), UP, W.unit(X + Z * 0.35 * math.sin(1.9 * j)), (62, 13, 70), GOLD if j % 2 == 0 else RUBY) for j in range(5)]
    w.part = "floor of the warm cave"; ground(w, lambda m, q: JADE if (m * 3 + q) % 8 == 0 else GOLD if (m * 3 + q) % 8 == 4 else W.BLUE)


def build(w):
    helmet(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "fire in the slot", "band of the helmet", "plume of the helmet", "steel of the helmet", "side of the helmet stone", "oil can", "cap of Cedric", "hair of Cedric", "head of Cedric", "arm of Cedric", "tunic of Cedric", "hose of Cedric", "fire in Sir Osbert", "bar of the grate", "visor of Sir Osbert", "kettle on his head", "helmet of Sir Osbert", "sword of Sir Osbert", "sock on his arm", "breastplate of Sir Osbert", "arm of Sir Osbert", "leg of Sir Osbert", "foot of Sir Osbert", "toast on the plate", "plate of toast", "slice of toast", "nose of a small bear", "ear of a small bear", "small bear", "ledge of the warm cave", "rock of the warm cave", "floor of the warm cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Bud", "membrane": "Flames", "cytoplasm": ("Spark", "streams"), "sky": "Hearth"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Hedgehog", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
