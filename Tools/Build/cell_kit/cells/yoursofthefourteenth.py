"""The head post office of the snails, just before the last collection."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "yoursofthefourteenth"
SEED = 5670
NAME = "Yours of the Fourteenth"
DESCRIPTION = "The core is the postmaster's shell. He has had it done out in brass. There is a letter on the counter that is marked urgent, and it is in reply to one of the fourteenth, and nobody can say of what. All of the letters here are answers. No one is left who remembers the questions. Most of them say yes. The tortoise has come in to ask if there is anything for him, and he has said that there is no hurry. The postman has got his cap on and he is ready to go, and he has been ready to go since the spring. There is a faster service. It costs double, and it is a different snail. Every so often somebody opens one that was posted to his grandfather, and it says that they would love to come, and he goes and puts the kettle on."
ORIGIN = {
    "maker": "the postmaster's shell",
    "today": "with a great deal of brass on it",
    "needs": "a big spiral shell with the postmaster's head and his eyes on stalks, a postman snail in a peaked cap with a bag, a tortoise with a walking stick and a hat, a letter on the counter marked urgent, a wall of pigeonholes with letters in them, scales for parcels, a brass clock, sacks of post and a floor with a silver trail across it",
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


def snail(w, c, k, f, u, t, cap):
    f = W.unit(f); s = W.unit(np.cross(u, f)); p = w.part


def master(w):
    w.part = "brass spiral"; T = np.linspace(0.6, 6.1 * math.pi, 60); L = [(0.036 * t * math.cos(t), 0.036 * t * math.sin(t)) for t in T]; [w.plate(F(x, y) * 520, F(x, y), W.unit(F(*L[min(i + 1, 59)]) - F(*L[max(i - 1, 0)])), (34, 26, max(16, np.linalg.norm(F(*L[min(i + 1, 59)]) - F(*L[max(i - 1, 0)])) * 258)), GOLD) for i, (x, y) in enumerate(L) if x * x + y * y < 0.9]; w.part = "middle of the shell"; d = F(0, 0); orb(w, d * 535, 34, 18, RUBY, 12)
    w.part = "rib of the shell"; [w.plate(F(x, y) * 508, F(x, y), W.unit(F(x * 1.12, y * 1.12) - F(x, y)), (11, 13, 46), W.BLUE) for a in 2 * math.pi * np.arange(26) / 26 for R in (0.34, 0.565, 0.79) for x, y in ((R * math.cos(a + R * 2), R * math.sin(a + R * 2)),)]
    w.part = "shell of the postmaster"; shell(w, lambda d: RUBY if math.hypot(d[0], d[1]) < 0.62 else JADE, 25, 482.0, 60)
    h = np.array([600.0, 90.0, 190.0]); f = W.unit(np.array([0.15, 0.0, 0.99])); s = X; w.part = "eye of the postmaster"
    for e, tip in ((-1, np.array([560.0, 385.0, 210.0])), (1, np.array([745.0, 350.0, 220.0]))): w.ring(tip + Z * 44, Z, 33, 18, 20, 14, W.BLUE); w.ring(tip + Z * 50, Z, 12, 17, 13, 7, RUBY); w.part = "stalk of the postmaster"; orb(w, tip, 44, 22, GOLD, 13); [w.ring(h + np.array([30.0 * e, 70.0, 0]) + (tip - UP * 44 - h - np.array([30.0 * e, 70.0, 0])) * (i + 0.5) / 5, W.unit(tip - h), 21, 34, 13, 9, GOLD) for i in range(5)]; w.part = "eye of the postmaster"
    w.part = "smile of the postmaster"; [w.plate(h + f * 80 + X * 15 * q - UP * (24 - 1.7 * q * q), f, W.unit(X + UP * 0.22 * q), (12, 14, 18), RUBY) for q in range(-3, 4)]; w.part = "postmaster"; [w.ring(np.array([600.0 - 5 * m * m * 0.3, 118.0 - 44 * m, 190.0 + 5 * m]), UP, (52, 74, 80, 82, 86, 92, 98, 104, 108, 108, 104)[m], 42, 24, (13, 18, 19, 19, 20, 21, 22, 23, 24, 24, 23)[m], GOLD if m != 3 else W.BLUE) for m in range(11)]; w.ring(np.array([600.0, 143.0, 190.0]), UP, 25, 13, 46, 9, GOLD)


def counter(w):
    k = 1.0; h = np.array([358.0, -240.0, 660.0]); f = W.unit(np.array([-0.36, 0.2, 0.91])); s = W.unit(np.cross(UP, f)); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the tortoise"; [(w.ring(h + f * 66 + s * 38 * e + UP * 16, f, 25, 16, 17, 12, W.BLUE), w.plate(h + f * 76 + s * 38 * e + UP * 12, f, UP, (13, 13, 16), RUBY), w.plate(h + f * 76 + s * 38 * e + UP * 44, f, s, (12, 13, 44), JADE)) for e in (-1, 1)]; w.part = "mouth of the tortoise"; [w.plate(h + f * 70 + s * 14 * q - UP * (32 - 1.2 * q * q), f, s, (9, 12, 15), RUBY) for q in range(-2, 3)]
    w.part = "hat of the tortoise"; [w.ring(h + UP * y, UP, R, H, T, N, RUBY if R != 60 else GOLD) for y, R, H, T, N in ((62, 104, 13, 40, 26), (82, 60, 26, 18, 17), (107, 58, 26, 18, 17), (126, 36, 13, 44, 12))]; w.part = "neck of the tortoise"; orb(w, h, 66, 32, GOLD, 14); [w.ring(h - UP * (80 + 25 * m) - g0 * 10 * m, UP, 44, 23, 17, 13, GOLD) for m in range(3)]
    w.part = "shell of the tortoise"; [w.plate(np.array(h - UP * 262 - g0 * 40) + s * 138 * math.sin(b) * math.cos(a) + UP * 128 * math.cos(b) + g0 * 128 * math.sin(b) * math.sin(a), W.unit(s * math.sin(b) * math.cos(a) + UP * math.cos(b) + g0 * math.sin(b) * math.sin(a)), W.unit(s * math.cos(b) * math.cos(a) - UP * math.sin(b) + g0 * math.cos(b) * math.sin(a)), (max(18, 2 * math.pi * 138 * math.sin(b) / 18 * 0.93), 24, 38), JADE if (i // 2 + j) % 2 else W.BLUE) for j, b in enumerate((0.42, 0.74, 1.06, 1.38, 1.70, 2.02)) for i, a in enumerate(2 * math.pi * np.arange(18) / 18)]
    w.part = "stick of the tortoise"; a = h - UP * 180 + g0 * 176 - s * 40; w.rod([a, a - UP * 170], 15, 15, 44, GOLD, normal=g0); w.rod([a, a + UP * 22 + g0 * 14, a + UP * 14 + g0 * 46], 15, 15, 24, GOLD, normal=s); w.rod([h - UP * 176 - s * 100 + g0 * 60, a], 32, 32, 36, GOLD, normal=UP)
    h = np.array([-352.0, -262.0, 680.0]); f = W.unit(np.array([0.40, 0.2, 0.89])); s = W.unit(np.cross(UP, f)); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "eye of the postman"
    for e in (-1, 1): tip = h + s * 54 * e + UP * (158 + 10 * e) + g0 * 12; w.ring(tip + f * 36, f, 26, 16, 17, 12, W.BLUE); w.ring(tip + f * 42, f, 10, 14, 11, 7, RUBY); w.part = "stalk of the postman"; orb(w, tip, 35, 18, GOLD, 12); [w.ring(h + s * 24 * e + UP * 46 + (tip - UP * 36 - h - s * 24 * e - UP * 46) * (i + 0.5) / 3, UP, 17, 24, 12, 8, GOLD) for i in range(3)]; w.part = "eye of the postman"
    w.part = "smile of the postman"; [w.plate(h + f * 60 + s * 14 * q - UP * (18 - 2 * q * q), f, W.unit(s + UP * 0.25 * q), (11, 13, 16), RUBY) for q in range(-2, 3)]; w.part = "peaked cap"; c = h + UP * 236 + g0 * 6; [w.ring(c + UP * 24 * m, UP, 58 + 8 * m, 23, 18, 17 + 2 * m, (RUBY, JADE)[m]) for m in range(2)]; w.ring(c + UP * 42, UP, 34, 12, 48, 11, JADE); w.plate(c + g0 * 82 - UP * 8, W.unit(UP + g0 * 0.3), s, (44, 11, 84), RUBY); w.plate(c + g0 * 72 + UP * 22, g0, UP, (24, 12, 26), GOLD)
    w.part = "postman"; [w.ring(h + UP * (22 - 34 * m) - g0 * 5 * m, UP, (46, 56, 60, 64, 70, 78, 84, 86)[m], 32, 20, (12, 14, 15, 16, 17, 19, 20, 20)[m], GOLD) for m in range(8)]; w.part = "shell of the postman"; c = h - UP * 130 - g0 * 40 - s * 150; [w.ring(c + g0 * (44 - 0.7 * R), g0, R, 24, 40, int(R / 6.0) + 3, (JADE, W.BLUE, RUBY, W.BLUE)[q % 4]) for q, R in enumerate((112, 86, 58, 30))]; [w.ring(c - g0 * 60, g0, 104, 40, 24, 24, JADE)]
    w.part = "bag of the postman"; c = h - UP * 150 + g0 * 104 + s * 24; [w.plate(c + s * 38 * i - UP * 38 * j, g0, UP, (35, 26, 35), RUBY) for i in (-1, 0, 1) for j in (0, 1)]; [w.plate(c + s * (30 * i) + UP * (34 + 6 * (i % 2)) , g0, W.unit(UP + s * 0.2 * i), (28, 9, 40), W.BLUE) for i in (-1, 0, 1)]
    c = np.array([0.0, -462.0, 650.0]); n = W.unit(np.array([0, 0.55, 0.84])); u = W.unit(UP - n * n[1]); w.part = "urgent"; write_(w, "URGENT", c + n * 18 - u * 26, n, u, 11.5, 13, RUBY); w.part = "stamp on the letter"; [w.plate(c + n * 16 - X * (150 - 27 * i) + u * (66 - 27 * j), n, u, (24, 11, 24), GOLD if (i + j) % 2 else JADE) for i in range(2) for j in range(2)]; w.part = "letter on the counter"; [w.plate(c + X * 57 * i + u * 62 * j, n, X, (59, 12, 54), W.BLUE) for i in range(-3, 4) for j in (-1, 0, 1)]


def office(w):
    r = np.random.default_rng(8); w.part = "letter in a pigeonhole"; B = []
    for q, p, n in back(860.0, 32, 0.95, 2.05):
        s = np.cross(UP, n)
        for j in range(8):
            c = p + UP * (-300 + 104 * j)
            if np.linalg.norm(c) > 985: continue
            B.append((c, n, s, q, j))
            if r.random() < 0.72: [w.plate(c + n * 14 + s * (-22 + 15 * i) - UP * 8, W.unit(s + n * 0.1), UP, (30, 7, 62 - 8 * (i % 2)), (W.BLUE, W.BLUE, RUBY, JADE)[r.integers(4)]) for i in range(int(r.integers(1, 4)))]
    w.part = "pigeonhole"; [(w.plate(c - UP * 50 + n * 8, UP, s, (54, 11, 78), GOLD), w.plate(c - s * 42 + n * 8, s, UP, (54, 11, 90), GOLD), w.plate(c - n * 30, n, UP, (76, 10, 88), RUBY if (q + j) % 2 else JADE)) for c, n, s, q, j in B]
    c = np.array([-715.0, 330.0, 150.0]); n = W.unit(np.array([0.45, 0, 0.89])); s = W.unit(np.cross(UP, n)); w.part = "hand of the clock"; [w.rod([c + n * 16, c + n * 16 + (UP * math.cos(a) + s * math.sin(a)) * L], 14, 10, 34, RUBY, normal=n) for a, L in ((0.6, 78), (-2.4, 52))]; w.part = "brass clock"; w.ring(c, n, 126, 28, 24, 30, GOLD); w.ring(c - n * 8, n, 56, 10, 102, 16, W.BLUE); [w.plate(c + n * 6 + (UP * math.cos(a) + s * math.sin(a)) * 92, n, UP * math.cos(a) + s * math.sin(a), (9, 11, 22), RUBY) for a in 2 * math.pi * np.arange(12) / 12]; w.rod([c - UP * 128, c - UP * 760], 40, 36, 66, GOLD, normal=n)
    w.part = "sack of post"; [([w.ring(np.array([x, GROUND + 26 + 33 * m, z]), UP, (60, 68, 66, 54, 30, 40)[m], 31, 20, (16, 18, 18, 15, 9, 11)[m], t if m != 4 else GOLD) for m in range(6)], [w.plate(np.array([x + 22 * i, GROUND + 228, z]), Z, W.unit(UP + X * 0.3 * i), (26, 8, 44), W.BLUE) for i in (-1, 0, 1)]) for x, z, t in ((800.0, 270.0, JADE), (-590.0, 460.0, W.BLUE), (-690.0, 340.0, JADE))]
    w.part = "silver trail"; P = [np.array([330 * math.sin(t * 2.1), GROUND + 34, 590.0 + 390 * t]) for t in np.linspace(0, 1, 12)]; w.part = "tile of the floor"; ground(w, lambda m, q: W.BLUE if abs(math.sin(0.5 * m + q * 0.16)) < 0.22 else (JADE if (q + m) % 2 else RUBY))


def build(w):
    master(w)
    counter(w)
    office(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "brass spiral", "middle of the shell", "rib of the shell", "shell of the postmaster", "eye of the postmaster", "stalk of the postmaster", "smile of the postmaster", "postmaster", "eye of the tortoise", "mouth of the tortoise", "hat of the tortoise", "neck of the tortoise", "shell of the tortoise", "stick of the tortoise", "eye of the postman", "stalk of the postman", "smile of the postman", "peaked cap", "postman", "shell of the postman", "bag of the postman", "urgent", "stamp on the letter", "letter on the counter", "hand of the clock", "brass clock", "sack of post", "letter in a pigeonhole", "pigeonhole", "tile of the floor")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Nautilus", "membrane": "Snails", "cytoplasm": ("Envelope", "streams"), "sky": "Knewhewouldcome"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Ivy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
