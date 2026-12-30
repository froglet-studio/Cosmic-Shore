"""The front hall, at the end of a party, since about half past nine."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "longgoodbye"
SEED = 5772
NAME = "Well, Right Then"
DESCRIPTION = "The core is the door knob. He has had his hand on it for two hours and ten minutes. They have all said well. They have said right then, and they have said that they really must, and somebody has slapped both of his knees, and he was standing up. They have got their coats on. It is very hot. Every time that the door opens about an inch, somebody says oh, before I forget, and it is about a boiler. They have done the holidays. They have done which way to go home, and that it is no good going by the bridge. The hosts are both still smiling, but it has stopped going up to the eyes. There is a lady at the back who has quietly taken hers off again, and gone back in, and she is having some of the trifle. In the end it is the cat who goes. He just goes. They all watch him, and they think how do you do it."
ORIGIN = {
    "maker": "the door knob",
    "today": "that he has got his hand on",
    "needs": "a great round door knob on a plate with a keyhole under it, people in coats and hats packed all the way round and up the stairs, rows of pegs on the walls with more coats, a clock on the wall again and again, an umbrella stand full of umbrellas, a man seen from behind with one arm in his coat, a cat who is walking out",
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


def knob(w):
    w.part = "ring on the knob"; [w.ring(Z * z, Z, r, 30, 28, int(r / 7.6), W.BLUE) for z, r in ((500, 150), (400, 352))]; w.part = "shine on the knob"; [w.rod([W.unit(np.array([math.cos(a) * r, math.sin(a) * r, math.sqrt(1 - r * r)])) * 524 for a in np.linspace(a0, a1, 6)], 30, 22, 46, W.BLUE, normal=Z) for r, a0, a1 in ((0.56, 2.05, 2.8),)]; w.part = "knob"; shell(w, lambda d: GOLD, 27, 480.0, 58)
    w.part = "plate of the door"
    for x in range(-5, 6):
        for y in range(-7, 8):
            c = np.array([x * 78.0, y * 78.0, -560.0]); R = math.hypot(x / 5.6, y / 7.6)
            if R > 1.0: continue
            w.plate(c, Z, UP, (74, 26, 74), RUBY if R > 0.86 else JADE)


def guest(w, c, f, k, q):
    t, t2, h = ((RUBY, GOLD, W.BLUE), (W.BLUE, JADE, RUBY), (JADE, GOLD, RUBY), (W.BLUE, RUBY, GOLD), (JADE, RUBY, W.BLUE))[q % 5]; f = W.unit(f); s = np.cross(UP, f); w.part = "coat"; [w.ring(c + UP * (22 + 32 * m) * k, UP, (50, 46, 42, 38)[m] * k, 30 * k, 17 * k, 9, t) for m in range(4)]; w.part = "scarf"; w.ring(c + UP * 146 * k, UP, 32 * k, 16 * k, 17 * k, 8, t2); [w.plate(c + UP * (118 - 30 * m) * k + f * 56 * k + s * 12 * k, f, UP, (20 * k, 10, 28 * k), t2) for m in range(2)]; w.part = "face of a guest"; [w.ring(c + UP * (168 + 19 * m) * k, UP, 23 * k, 17 * k, 17 * k, 7, W.BLUE if h is not W.BLUE else GOLD) for m in range(2)]; w.part = "hat of a guest"; w.ring(c + UP * 206 * k, UP, 34 * k, 13 * k, 20 * k, 9, h)
    if q % 3: w.ring(c + UP * 224 * k, UP, 20 * k, 20 * k, 16 * k, 7, h)


def party(w):
    q = 0
    for j, (R, y, n) in enumerate(((650.0, GROUND + 14, 13), (785.0, GROUND + 74, 17), (905.0, GROUND + 144, 20))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (j % 2)) / n; d = (a + math.pi) % (2 * math.pi) - math.pi
            if abs(d) < 0.68: continue
            q += 1; o = np.array([math.sin(a), 0, math.cos(a)]); b = a + math.pi + 0.9 * math.sin(q * 2.3); guest(w, o * R + UP * y, np.array([math.sin(b), 0, math.cos(b)]), 0.98 + 0.08 * (q % 3), q)
        if j:
            m = int(2 * math.pi * R / 104)
            for i in range(m):
                a = 2 * math.pi * (i + 0.5) / m; d = (a + math.pi) % (2 * math.pi) - math.pi; o = np.array([math.sin(a), 0, math.cos(a)])
                if abs(d) > 0.64: w.part = "stair"; w.plate(o * R + UP * (y - 13), UP, o, (99, 18, 118), W.BLUE if i % 2 else GOLD)


def pegs(w):
    k = 0
    for j, (y, R, n) in enumerate(((20.0, 1040.0, 31), (260.0, 1010.0, 31), (490.0, 920.0, 27))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n; d = (a + math.pi) % (2 * math.pi) - math.pi
            if abs(d) < 0.64: continue
            k += 1; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); c = o * R + UP * y; L = 2 * math.pi * R / n; w.part = "rail of the pegs"; w.plate(c + UP * 76, o, s, (34, 18, L - 5), RUBY); w.part = "peg"; w.plate(c + UP * 74 - o * 26, UP, o, (13, 13, 32), GOLD)
            if k % 6 == 0: w.part = "clock on the wall"; [w.ring(c - UP * 16 - o * 4, o, r, 18, 15, max(6, int(r / 3.4)), W.BLUE if r > 30 else RUBY) for r in (12, 50)]; [w.rod([c - UP * 16 - o * 18, c - UP * 16 - o * 18 + (s * math.sin(b) * -1 + UP * math.cos(b)) * L2], 10, 10, 20, GOLD, normal=o) for b, L2 in ((5.8, 24), (4.2, 38))]
            else: t = (JADE, W.BLUE, GOLD, JADE, RUBY)[k % 5]; w.part = "coat on a peg"; [w.plate(c + UP * (34 - 44 * m) - o * (22 + 2 * m) + s * (17 + 2.4 * m) * v, W.unit(o + s * 0.28 * v), UP, (32 + 4 * m, 15, 42), t) for m in range(4) for v in (-1, 1)]; w.part = "sleeve on a peg"; [w.plate(c + UP * (6 - 36 * m) - o * 20 + s * (50 + 3 * m) * v, o, UP, (18, 15, 35), t) for m in range(3) for v in (-1, 1)]


def leaving(w):
    walker(w, np.array([-345.0, GROUND + 16, 725.0]), np.array([0.42, 0, -0.9]), 1.5, JADE, W.BLUE, RUBY, (70, -20), "man with one arm in his coat"); w.part = "coat that is half on"; [w.plate(np.array([-262.0 + 14 * m, -330.0 - 50 * m, 690.0]) + np.array([0.42, 0, 0.9]) * 38 * p, W.unit(np.array([0.9, 0.1, -0.42])), UP, (36, 13, 48), GOLD) for m in range(4) for p in (-0.5, 0.5)]
    c = np.array([385.0, GROUND + 20, 650.0]); w.part = "umbrella stand"; [w.ring(c + UP * (16 + 34 * m), UP, 72 + 3 * m, 32, 17, 18, RUBY if m % 2 else W.BLUE) for m in range(4)]; w.part = "umbrella"
    for i, (x, z) in enumerate(((-34, 0), (22, 26), (30, -26), (-6, 34))): e = W.unit(np.array([x * 0.006, 1.0, z * 0.005])); p = c + np.array([x, 60, z]); [w.ring(p + e * (54 * m + 20), e, (12, 18, 22, 14)[m], 50, 13, 7, (GOLD, JADE, W.BLUE, GOLD)[i]) for m in range(4)]; w.part = "handle of an umbrella"; h = p + e * 232; w.rod([h, h + e * 40, h + e * 62 + X * 14, h + e * 60 + X * 34, h + e * 42 + X * 42], 12, 12, 24, RUBY, normal=Z); w.part = "umbrella"
    w.part = "cat that goes"; c = np.array([70.0, GROUND + 74, 790.0]); e = W.unit(np.array([0.35, 0, -0.93])); s = np.cross(UP, e); [w.ring(c + e * (26 * m - 40) + UP * 8, e, (30, 34, 34, 28)[m], 24, 22, 9, JADE) for m in range(4)]; [w.rod([c + e * 38 * a + s * 17 * b - UP * 18, c + e * 42 * a + s * 17 * b - UP * 56], 14, 14, 36, JADE, normal=e) for a in (-1, 1) for b in (-1, 1)]; [w.ring(c + e * (72 + 18 * m) + UP * 38, e, (24, 22)[m], 17, 17, 8, JADE) for m in (0, 1)]; w.rod([c - e * 56 + UP * 18, c - e * 78 + UP * 66, c - e * 70 + UP * 122, c - e * 50 + UP * 150], 14, 14, 32, JADE, normal=s); [w.plate(c + e * 76 + s * 15 * v + UP * 70, e, UP, (13, 12, 20), GOLD) for v in (-1, 1)]; w.part = "mat of the hall"; ground(w, lambda m, q: RUBY if (m + q) % 2 else W.BLUE if m % 2 else GOLD)


def build(w):
    knob(w)
    leaving(w)
    party(w)
    pegs(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ring on the knob", "shine on the knob", "knob", "cat that goes", "coat that is half on", "head of a man with one arm in his coat", "hat of a man with one arm in his coat", "man with one arm in his coat", "leg of a man with one arm in his coat", "arm of a man with one arm in his coat", "handle of an umbrella", "umbrella", "umbrella stand", "scarf", "coat", "face of a guest", "hat of a guest", "stair", "clock on the wall", "peg", "coat on a peg", "sleeve on a peg", "rail of the pegs", "plate of the door", "mat of the hall")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Lamp", "membrane": "Hewasinvited", "cytoplasm": ("Key", "streams"), "sky": "Hearth"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
