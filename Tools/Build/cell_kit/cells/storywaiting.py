"""The waiting room for people in stories, before anybody has thought of the story."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "storywaiting"
SEED = 5749
NAME = "They Have Told the Horse That It Might Be a Boat"
DESCRIPTION = "The core is the full stop. It gets called last, so it has brought a flask. The rest of them do not know yet. They have each got a number. There is a dragon, and he has been here the longest, and he has read all of the magazines. There is a girl with a suitcase. She has not got a name. She has got red shoes, and that is all that anybody has said. There are nine wolves, and there is only ever any call for the one. A horse has been told that it might be a boat, and that they will let it know. Every so often the bell goes, and a door opens, and there is a very bright light, and somebody gets up and pulls their coat straight. They never come back. You do hear about them. The number on the wall has just changed, and everyone has looked down."
ORIGIN = {
    "maker": "the full stop",
    "today": "that gets called last",
    "needs": "a great plain round full stop on a round mat, ONCE UPON A TIME in tall letters all round the wall and then it stops, chairs in a ring with people from stories on them, wolves in a row, a dragon seen from the side sitting up with a ticket, a horse with a sail, a door open with light coming out, a number on the wall, a girl seen from behind with a suitcase and red shoes, a table of magazines",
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
    f = W.unit(np.array([f[0], 0, f[2]])); s = np.cross(UP, f); w.part = "leg of a " + name; [w.rod([c + s * 17 * v * k + f * 14 * v * k, c + s * 17 * v * k + UP * 62 * k], 22 * k, 24 * k, 30 * k, t2, normal=f) for v in (-1, 1)]; w.part = name; [w.ring(c + UP * (76 + 24 * m) * k, UP, (34, 37, 36, 28)[m] * k, 22 * k, 18 * k, 9, t) for m in range(4)]; w.part = "head of a " + name; [w.ring(c + UP * (182 + 21 * m) * k, UP, (22, 25)[m] * k, 19 * k, 18 * k, 7, W.BLUE) for m in range(2)]; w.part = "hat of a " + name; [w.ring(c + UP * (224 + 17 * m) * k, UP, (34, 21)[m] * k, 15 * k, (24, 18)[m] * k, 8, hat) for m in range(2)]
    w.part = "arm of a " + name; [w.rod([c + UP * 146 * k + s * 38 * v * k, c + UP * (146 + arms[i] * 0.5) * k + s * 50 * v * k + f * 24 * k, c + UP * (146 + arms[i]) * k + s * 34 * v * k + f * 62 * k], 17 * k, 17 * k, 28 * k, t, normal=s) for i, v in enumerate((-1, 1))]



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
def stop(w):
    w.part = "full stop"; shell(w, lambda d: RUBY, 27, 480.0, 58); w.part = "mat"; [w.ring(UP * (GROUND + 30), UP, r, 48, 24, int(r / 8), t) for r, t in ((250, GOLD), (306, W.BLUE), (362, GOLD), (418, W.BLUE))]


def words(w):
    T = ("ONCE UPON", "A TIME"); w.part = "letter on the wall"
    for a0, a1, t in ((0.80, 1.98, T[0]), (2 * math.pi - 1.86, 2 * math.pi - 0.92, T[1])):
        for i, ch in enumerate(t):
            if ch == " ": continue
            a = a0 + (a1 - a0) * (i + 0.5) / len(t); o = np.array([math.sin(a), 0, math.cos(a)]); write_(w, ch, o * 945 + UP * 300, -o, UP, 21 if len(t) > 7 else 25, 30, GOLD)
    for j, y in enumerate(range(-540, 640, 98)):
        R = min(1040.0, math.sqrt(1120 ** 2 - (abs(y) + 50) ** 2)); n = int(2 * math.pi * R / 132)
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (j % 2)) / n; d = (a + math.pi) % (2 * math.pi) - math.pi
            if abs(d) < 0.60: continue
            if abs(a - 2.55) < 0.19 and y < 0: continue
            o = np.array([math.sin(a), 0, math.cos(a)]); w.part = "wall of the waiting room"; w.plate(o * R + UP * y, o, UP, (124, 22, 92), W.BLUE if y > 60 else JADE if (i + j) % 2 else W.BLUE)
    w.part = "door"; a = 0.92
    for a in (0.95, -0.95): o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); c = o * 930 + UP * -330; w.part = "frame of the door"; [w.rod([c + s * 118 * v - UP * 210, c + s * 118 * v + UP * 250], 38, 40, 58, RUBY, normal=o) for v in (-1, 1)]; w.rod([c - s * 136 + UP * 272, c + s * 136 + UP * 272], 40, 40, 54, RUBY, normal=o); w.part = "light from the door" if a > 0 else "shut door"; [w.plate(c + s * x + UP * y + o * 10, o, UP, (66, 14, 74), GOLD if a > 0 else JADE) for x in (-68, 0, 68) for y in range(-190, 231, 78)]


def chair(w, c, o, t):
    s = np.cross(UP, o); w.part = "chair"; w.plate(c + UP * 70, UP, s, (78, 15, 84), t); w.plate(c + UP * 124 + o * 44, o, UP, (84, 14, 82), t); [w.rod([c + s * 34 * u + o * 30 * v + UP * 4, c + s * 34 * u + o * 30 * v + UP * 60], 11, 11, 54, W.BLUE, normal=o) for u in (-1, 1) for v in (-1, 1)]


def wolf(w, c, o, k):
    s = np.cross(UP, o); f = -o; w.part = "wolf"; q = c + UP * 84; [w.ring(q + UP * 25 * m * k, UP, (32, 33, 28, 22)[m] * k, 24 * k, 18, 8, W.BLUE) for m in range(4)]; h = q + UP * 118 * k; [w.ring(h + f * 22 * m * k, f, (29, 27, 17, 12)[m] * k, 21 * k, 16, (8, 8, 6, 5)[m], W.BLUE) for m in range(4)]; w.part = "ear of a wolf"; [w.rod([h + UP * 26 * k + s * 18 * v * k, h + UP * 58 * k + s * 24 * v * k], 19 * k, 12, 22 * k, RUBY, normal=o) for v in (-1, 1)]


def waiting(w):
    R = 720.0; n = 19
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n; d = (a + math.pi) % (2 * math.pi) - math.pi
        if abs(d) < 0.70 : continue
        o = np.array([math.sin(a), 0, math.cos(a)]); c = o * R + UP * (GROUND + 14); chair(w, c, o, (RUBY, GOLD)[i % 2])
        if d < 0: wolf(w, c, o, 1.15)
        elif i % 5 != 4: walker(w, c + UP * 74, -o, 0.82, (JADE, GOLD, RUBY)[i % 3], W.BLUE, (GOLD, RUBY, JADE)[i % 3], (20, 20), "somebody in a story")
    f = W.unit(np.array([0.42, 0, -0.9])); walker(w, np.array([-345.0, GROUND + 16, 725.0]), f, 1.4, JADE, RUBY, GOLD, (-20, -20), "girl"); w.part = "suitcase"; c = np.array([-205.0, -520.0, 720.0]); [w.plate(c + UP * y, W.unit(np.array([0.3, 0, 1])), X, (52, 34, 108), GOLD) for y in (-28, 28)]; w.rod([c + UP * 62 - X * 20, c + UP * 82, c + UP * 62 + X * 20], 11, 11, 22, W.BLUE, normal=Z)
    dragon(w); horse(w); w.part = "number on the wall"; c = np.array([-600.0, 20.0, 400.0]); g = W.unit(np.array([0, 0, 1060.0]) - c); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); write_(w, "14", c + g * 18, g, u, 19, 14, GOLD); w.part = "board of the number"; [w.plate(c + s * 88 * x + u * 82 * y, g, s, (78, 15, 84), RUBY) for x in (-1, 0, 1) for y in (-0.5, 0.5) if abs(x) < 2]
    w.part = "table of magazines"; c = np.array([80.0, GROUND + 74, 790.0]); w.ring(c, UP, 30, 16, 60, 6, W.BLUE); w.ring(c - UP * 34, UP, 14, 52, 20, 6, W.BLUE); r = np.random.default_rng(4); w.part = "magazine"; [w.plate(c + np.array([r.uniform(-34, 34), 16 + 11 * i, r.uniform(-24, 24)]), UP, W.unit(np.array([r.normal(), 0, 1])), (38, 9, 50), (RUBY, JADE, GOLD)[i % 3]) for i in range(4)]
    w.part = "floor of the waiting room"; ground(w, lambda m, q: JADE if (m + q) % 2 else W.BLUE)


def dragon(w):
    c = np.array([385.0, GROUND + 30, 640.0]); w.part = "dragon"; L = [c + np.array([170, 4, 90]), c + np.array([110, 10, 130]), c + np.array([30, 24, 90]), c + np.array([0, 70, 20]), c + np.array([4, 140, 0]), c + np.array([6, 205, 6]), c + np.array([-14, 262, 24]), c + np.array([-34, 312, 40])]; P = []
    for q in np.linspace(0, len(L) - 1.001, 24): i = int(q); P.append((L[i] * (1 - q + i) + L[i + 1] * (q - i), q / (len(L) - 1)))
    for i in range(len(P) - 1): p, t = P[i]; d = W.unit(P[i + 1][0] - p); rr = float(np.interp(t, [0, 0.2, 0.42, 0.60, 0.74, 0.86, 1], [10, 26, 56, 58, 34, 24, 24])); w.ring(p, d, rr, 25, 20, max(6, int(rr * 6.28 / 36)), GOLD)
    h = L[-1] + UP * 14; f = W.unit(np.array([-0.93, -0.05, 0.37])); s = W.unit(np.cross(UP, f)); w.part = "head of the dragon"; [w.ring(h + f * (27 * m - 12) + UP * 14, f, (36, 44, 40, 27, 24, 26, 18)[m], 26, 22, (10, 11, 10, 8, 7, 7, 6)[m], GOLD) for m in range(7)]; [w.rod([h + UP * 56 + s * 20 * v, h + UP * 104 + s * 30 * v - f * 24, h + UP * 132 + s * 34 * v - f * 72], 19, 17, 32, W.BLUE, normal=s) for v in (-1, 1)]; w.part = "eye of the dragon"; [w.ring(h + f * 34 + UP * 30 + s * 66 * v, W.unit(s * v + UP * 0.3), 9, 18, 15, 6, RUBY) for v in (-1, 1)]
    w.part = "wing of the dragon"
    for v in (-1, 1):
        A = c + np.array([48.0 * v, 190, -20]); [w.rod([A, A + np.array([v * (60 + 24 * k), 130 - 46 * k, -20]), A + np.array([v * (120 + 34 * k), 170 - 88 * k, -30])], 40 - 2 * k, 13, 44, RUBY if k % 2 == 0 else JADE, normal=Z) for k in range(5)]
    w.part = "ticket of the dragon"; w.plate(c + np.array([-88, 160, 88]), W.unit(np.array([-0.2, 0.3, 1])), UP, (62, 12, 46), W.BLUE)


def horse(w):
    a = -2.75; o = np.array([math.sin(a), 0, math.cos(a)]); c = np.array([600.0, GROUND + 20, 170.0]); f = W.unit(np.array([-0.3, 0, 0.95])); s = np.cross(UP, f); w.part = "horse"; [w.ring(c + UP * 160 + f * 29 * m, f, r, 27, 24, int(r / 4.6), W.BLUE) for m, r in ((-2, 42), (-1, 48), (0, 46), (1, 48), (2, 40))]; [w.rod([c + f * x + s * 28 * v + UP * 126, c + f * x + s * 28 * v + UP * 4], 20, 20, 38, W.BLUE, normal=s) for x in (-56, 52) for v in (-1, 1)]; w.rod([c + f * 66 + UP * 178, c + f * 98 + UP * 236, c + f * 112 + UP * 276], 38, 32, 30, W.BLUE, normal=s); [w.ring(c + f * (118 + 23 * m) + UP * (290 - 12 * m), W.unit(f - UP * 0.4), (24, 22, 17)[m], 22, 18, 7, W.BLUE) for m in range(3)]; w.part = "mast of the horse"; w.rod([c + UP * 214, c + UP * 470], 14, 14, 42, GOLD, normal=f); w.part = "sail of the horse"; [w.plate(c + UP * (270 + 44 * m) + f * (10 + 0) - f * (58 - 11 * m) * 0 + f * 54 * (1 - m / 5.0), s, UP, (92 * (1 - m / 5.0), 12, 41), RUBY) for m in range(4)]


def build(w):
    stop(w)
    waiting(w)
    words(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "full stop", "mat", "letter on the wall", "suitcase", "head of a girl", "hat of a girl", "girl", "leg of a girl", "arm of a girl", "eye of the dragon", "head of the dragon", "ticket of the dragon", "dragon", "wing of the dragon", "ear of a wolf", "wolf", "horse", "sail of the horse", "mast of the horse", "head of a somebody in a story", "hat of a somebody in a story", "somebody in a story", "leg of a somebody in a story", "arm of a somebody in a story", "chair", "number on the wall", "board of the number", "magazine", "table of magazines", "light from the door", "shut door", "frame of the door", "wall of the waiting room", "floor of the waiting room")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Masks", "membrane": "Newspaperoffice", "cytoplasm": ("Onceuponatime", "streams"), "sky": "Walkinghouses"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Goose", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
