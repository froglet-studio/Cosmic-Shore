"""The place where you go when you have only just dropped off, and then you trip."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "kerbasleep"
SEED = 5764
NAME = "There Was Not a Kerb"
DESCRIPTION = "The core is the kerb. It is a perfectly good kerb. It is only that it is not there when you put your foot on it. They have a lot of beds in here, and it is very quiet, and there is a man with a clipboard who listens to the breathing. You have to be nearly gone. If they are too early then you only scratch your nose, and if they are too late it does nothing. When he nods they take the kerb away. Your leg goes out all by itself, and you kick the wall, or the cat, or your husband. They think that it is the funniest thing in the world. They have to hold on to each other. There is a big net, so nobody has ever got hurt, and you go back up in the basket. You always say the same thing, and you say it out loud. You say that you were not asleep."
ORIGIN = {
    "maker": "the kerb",
    "today": "that was not there",
    "needs": "a great round stone with a step marked on it in dashes, beds on ledges all the way round the walls with somebody asleep in every one, people in nightshirts in the middle of falling with their arms and legs out, a big net underneath, baskets on ropes, a crew who are laughing, a man seen from behind with a clipboard, a cat that is leaving",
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


def kerb(w):
    w.part = "dash that marks the step"; P = [(-0.62, -0.30), (-0.36, -0.30), (-0.10, -0.30), (-0.10, -0.06), (-0.10, 0.18), (0.14, 0.18), (0.38, 0.18), (0.62, 0.18)]
    for (x0, y0), (x1, y1) in zip(P, P[1:]): L = [W.unit(np.array([-(x0 + (x1 - x0) * q), y0 + (y1 - y0) * q, math.sqrt(max(0.05, 1 - (x0 + (x1 - x0) * q) ** 2 - (y0 + (y1 - y0) * q) ** 2))])) * 528 for q in (0.18, 0.5, 0.82)]; w.rod(L, 46, 28, 42, GOLD, normal=Z)
    w.part = "edge of the kerb"
    for y in (-300, 300): w.ring(UP * y, UP, math.sqrt(520 ** 2 - y * y) + 4, 46, 30, 54, W.BLUE)
    w.part = "kerb"; shell(w, lambda d: JADE, 27, 480.0, 58)


def bed(w, c, o, k, q):
    s = np.cross(UP, o); t = (RUBY, JADE, W.BLUE)[q % 3]; w.part = "blanket"; [w.plate(c + s * (-28 + 44 * m) * k + UP * 34 * k, W.unit(UP + s * 0.12 * (-1) ** m), s, (84 * k, 26 * k, 41 * k), t) for m in range(3)]; w.part = "bed"; w.plate(c + s * 6 * k, UP, s, (96 * k, 22 * k, 196 * k), W.BLUE if t is not W.BLUE else RUBY); [w.plate(c + s * 110 * v * k + UP * 34 * k, s, UP, (100 * k, 18 * k, (96 if v < 0 else 66) * k), GOLD) for v in (-1, 1)]
    w.part = "pillow"; w.plate(c - s * 74 * k + UP * 24 * k, UP, o, (40 * k, 20 * k, 78 * k), W.BLUE); w.part = "head on a pillow"; [w.ring(c - s * 74 * k + UP * (48 + 17 * m) * k, UP, (22, 18)[m] * k, 16 * k, 16 * k, 7, GOLD) for m in (0, 1)]


def faller(w, c, k, q, r):
    e = W.unit(np.array([math.cos(q * 2.1), 0.35 * math.sin(q * 1.7), math.sin(q * 2.1)])); f = W.unit(np.cross(e, UP + r.normal(size=3) * 0.4)); g = np.cross(e, f); t = (W.BLUE, JADE, RUBY)[q % 3]; w.part = "somebody who is falling"; [w.ring(c + e * (30 * m - 34) * k, e, (30, 34, 40)[2 - m] * k, 28 * k, 18 * k, 9, t) for m in range(3)]; w.part = "head of somebody who is falling"; [w.ring(c + e * (62 + 20 * m) * k, e, (23, 24, 14)[m] * k, 18 * k, 18 * k, 7, GOLD) for m in range(3)]; w.part = "arm of somebody who is falling"; [w.rod([c + e * 30 * k + g * 40 * v * k, c + e * 52 * k + g * 84 * v * k, c + e * (92 if v > 0 else 20) * k + g * 116 * v * k], 18 * k, 18 * k, 30 * k, t, normal=f) for v in (-1, 1)]; w.part = "leg of somebody who is falling"; [w.rod([c - e * 56 * k + g * 20 * v * k, c - e * 88 * k + g * 50 * v * k + f * 14 * k, c - e * (128 if v > 0 else 92) * k + g * (40 if v > 0 else 96) * v * k], 21 * k, 21 * k, 32 * k, GOLD if t is not W.BLUE else JADE, normal=f) for v in (-1, 1)]


def ward(w):
    q = 0; r = np.random.default_rng(6)
    for j, (y, R, n) in enumerate(((-280.0, 960.0, 15), (-70.0, 1000.0, 16), (140.0, 1000.0, 16), (350.0, 940.0, 15), (550.0, 820.0, 13))):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (j % 2)) / n; d = (a + math.pi) % (2 * math.pi) - math.pi
            if abs(d) < 0.66: continue
            q += 1; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); L = 2 * math.pi * R / n; w.part = "ledge"; [w.plate(o * (R + 12) + s * L * 0.25 * x + UP * (y - 40), UP, s, (150, 18, L / 2 - 6), RUBY if j % 2 else W.BLUE) for x in (-1, 1)]
            if q % 6 == 4: w.part = "blanket thrown back"; c = o * R + UP * y; w.plate(c + s * 40 + UP * 26, W.unit(UP + s * 0.5), s, (84, 22, 70), GOLD); w.part = "bed"; w.plate(c + s * 6, UP, s, (92, 20, 190), JADE); [w.plate(c + s * 106 * v + UP * 32, s, UP, (94, 17, 88 if v < 0 else 60), GOLD) for v in (-1, 1)]
            else: bed(w, o * R + UP * y, o, 0.95, q)
    for i, (a, R, y) in enumerate(((0.88, 760, 210), (-0.92, 770, 120), (1.45, 740, -40), (-1.5, 750, 330), (2.05, 760, 250), (-2.1, 750, -60), (2.7, 760, 60), (-2.8, 750, 330), (1.15, 730, 440), (-1.15, 740, -230), (0.95, 760, -210))): faller(w, np.array([math.sin(a) * R, y, math.cos(a) * R]), 1.12, i, r)


def net(w):
    f = lambda R: -585 + 0.00032 * (R - 40) ** 2
    for m in range(9): R = 90 + 92 * m; w.part = "net"; w.ring(UP * f(R), UP, R, 15, 15, max(9, int(R / 7.5)), GOLD if m % 2 else W.BLUE)
    for i in range(40):
        a = 2 * math.pi * (i + 0.5) / 40; o = np.array([math.sin(a), 0, math.cos(a)])
        for m in range(8 if i % 2 else 7): R0 = 90 + 92 * (m if i % 2 else m + 1); w.part = "string of the net"; w.rod([o * (R0 + 14) + UP * f(R0 + 14), o * (R0 + 78) + UP * f(R0 + 78)], 13, 13, 66, JADE if i % 4 < 2 else GOLD, normal=UP) if R0 < 780 else None
    for a in (1.3, -1.3, 2.5, -2.5): o = np.array([math.sin(a), 0, math.cos(a)]); c = o * 640 + UP * (-250 if abs(a) < 2 else 90); s = np.cross(UP, o); w.part = "basket"; [w.ring(c + UP * 26 * m, UP, 52 + 5 * m, 24, 15, 14, RUBY) for m in range(3)]; w.part = "rope of a basket"; w.rod([c + UP * 170, c + UP * 640], 13, 13, 58, W.BLUE, normal=o); [w.rod([c + UP * 74 + s * 58 * v, c + UP * 164 + s * 8 * v], 11, 11, 44, W.BLUE, normal=o) for v in (-1, 1)]


def crew(w):
    f = W.unit(np.array([0.42, 0, -0.9])); walker(w, np.array([-345.0, GROUND + 130, 725.0]), f, 1.42, W.BLUE, RUBY, JADE, (-20, 40), "man with the clipboard"); w.part = "clipboard"; g = W.unit(np.array([0.1, 0.55, 0.83])); u = np.cross(g, X); u = u if u[1] > 0 else -u; c = np.array([-205.0, -260.0, 650.0]); w.plate(c, g, u, (96, 14, 122), GOLD); [w.rod([c + g * 14 - X * 32 + u * y, c + g * 14 + X * (32 if y > -20 else 6) + u * y], 9, 9, 30, RUBY, normal=g) for y in (34, 8, -18, -44)]
    c = np.array([400.0, GROUND + 110, 660.0]); w.part = "one who is laughing"; [walker(w, c + np.array([-75.0 + 125 * i, 0, 45.0 * i]), W.unit(np.array([1.0 if i == 0 else -1.0, 0, 0.3])), 1.15, (RUBY, GOLD)[i], W.BLUE, (GOLD, JADE)[i], (20, 40), "one who is laughing") for i in (0, 1)]
    w.part = "cat that is leaving"; c = np.array([75.0, GROUND + 150, 790.0]); e = W.unit(np.array([0.9, 0, 0.2])); s = np.cross(UP, e); [w.ring(c + e * (24 * m - 36) + UP * 8, e, (26, 30, 30, 26)[m], 22, 20, 8, RUBY) for m in range(4)]; [w.rod([c + e * 34 * a + s * 14 * b - UP * 14, c + e * 38 * a + s * 14 * b - UP * 52], 12, 12, 34, RUBY, normal=e) for a in (-1, 1) for b in (-1, 1)]; [w.ring(c + e * (68 + 17 * m) + UP * 34, e, (22, 20)[m], 16, 16, 7, RUBY) for m in (0, 1)]; w.rod([c - e * 52 + UP * 14, c - e * 84 + UP * 50, c - e * 82 + UP * 96], 12, 12, 32, RUBY, normal=s); [w.plate(c + e * 72 + s * 14 * v + UP * 64, e, UP, (12, 11, 18), GOLD) for v in (-1, 1)]


def build(w):
    kerb(w)
    crew(w)
    net(w)
    ward(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "dash that marks the step", "edge of the kerb", "kerb", "clipboard", "head of a man with the clipboard", "hat of a man with the clipboard", "man with the clipboard", "leg of a man with the clipboard", "arm of a man with the clipboard", "head of a one who is laughing", "hat of a one who is laughing", "one who is laughing", "leg of a one who is laughing", "arm of a one who is laughing", "cat that is leaving", "head of somebody who is falling", "somebody who is falling", "arm of somebody who is falling", "leg of somebody who is falling", "basket", "rope of a basket", "string of the net", "net", "head on a pillow", "pillow", "blanket", "blanket thrown back", "bed", "ledge")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Parasols", "membrane": "Netting", "cytoplasm": ("Feather", "streams"), "sky": "Onlyresting"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
