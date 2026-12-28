"""The far end of a painted tomb in a cliff, at ten past eleven, some time ago."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "cavemirror"
SEED = 5974
NAME = "It Has Gone Behind a Cloud"
DESCRIPTION = "The core is the sun. There are eleven corners between the door and the end. You can not have a lamp, because of the smoke, and it would spoil the blue. So there is a boy outside with a mirror. He has got the sun in it. He gives it to a boy on the first corner, and that boy gives it to a girl on the second, and it goes all the way down like that, corner after corner, from one bit of polished bronze to the next, and it gets to the end and it lands on the wall. It is a bit wobbly. It is a very good light. He is doing an eye. He has been doing the eye since the morning, you only get one go at an eye, and he has got his brush up, and his tongue out. And it goes dark. Nobody says anything. And then very faint, a long way off, one after the other, getting nearer, round eleven corners, you can hear them passing it down. It has gone behind a cloud."
ORIGIN = {
    "maker": "the sun",
    "today": "in a mirror",
    "needs": "a great round mirror with a rim and rays in it, people who hold up mirrors all round with a beam of light that goes from one to the next, painted walls with eyes and birds and waves, a painter seen from behind with a brush up, a big eye on a stand with only half of it done, pots of paint",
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


def sun(w):
    def on(x, y, a, size, t, n=508): d = np.array([x, y, math.sqrt(1 - x * x - y * y)]); v = np.array([math.cos(a), math.sin(a), 0.0]); w.plate(d * n, d, W.unit(v - d * (v @ d)), size, t)
    w.part = "middle of the sun"; [on(r * math.cos(h), r * math.sin(h), h + math.pi / 2, (46, 44, 2 * math.pi * r * 508 / n * 0.92), GOLD, 512) for r, n in ((0.055, 4), (0.15, 9), (0.245, 15)) for h in np.arange(n) * 2 * math.pi / n]
    w.part = "ray in the mirror"; [on(r * math.cos(h), r * math.sin(h), h, (34 - 6 * k, 44, 44), GOLD, 512) for i, h in enumerate(np.arange(16) * 2 * math.pi / 16) for k, r in enumerate((0.36, 0.46, 0.56)) if k < 2 or i % 2 == 0]
    w.part = "rim of the mirror"; [w.ring(Z * z, Z, r, 34, 48, 52, t) for z, r, t in ((0, 540, JADE), (36, 548, GOLD), (-36, 548, GOLD))]; w.part = "handle of the mirror"; [w.ring(-UP * (580), Z, 40, 60, 24, 9, GOLD) for j in range(1)]
    w.part = "mirror"; shell(w, lambda d: RUBY, 27, 478.0, 58)


def corners(w):
    n = 12; Q = []
    for i in range(n):
        a = 0.84 + (2 * math.pi - 1.68) * i / (n - 1); r = (930, 660)[i % 2]; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); y = GROUND + 60 + (70 if i % 2 == 0 else 0); c = o * r + UP * y; t = (RUBY, W.BLUE, JADE)[i % 3]; w.part = "step for the corner"; i % 2 == 0 and [w.ring(c - UP * (18 + 34 * j), UP, 64 + 8 * j, 31, 56, 12, JADE if j else W.BLUE) for j in range(2)]
        w.part = "person with a mirror"; [w.ring(c + UP * (20 + 40 * j), UP, 38 - 4 * j, 37, 23, 8, t) for j in range(4)]; w.part = "head of a person with a mirror"; w.ring(c + UP * 188, UP, 26, 44, 23, 8, GOLD if t != GOLD else JADE); w.part = "arm of a person with a mirror"; [w.rod([c + s * 40 * v + UP * 130, c + s * 44 * v + UP * 230], 16, 16, 46, t) for v in (-1, 1)]; m = c + UP * 292; w.part = "bronze mirror"; u = W.unit(-o + 0.2 * UP); w.ring(m, u, 46, 14, 20, 14, GOLD); w.ring(m, u, 18, 12, 32, 7, W.BLUE); Q.append(m - o * 14)
    w.part = "beam of the light"
    for p, q in zip(Q, Q[1:]):
        L = np.linalg.norm(q - p); u = (q - p) / L; k = round((L - 110) / 46); [w.ring(p + u * (56 + (L - 112) * (j + 0.5) / k), u, 13, (L - 112) / k * 0.9, 13, 5, GOLD) for j in range(k)]
    g = 2 * math.pi - 1.36; N = 46
    for k in range(6):
        y = -330 + 130 * k; r = min(1010.0, math.sqrt(1085 ** 2 - (abs(y) + 60) ** 2))
        for i in range(N):
            a = 0.68 + g * (i + 0.5) / N; o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); L = g * r / N; w.part = "painted wall"; w.plate(o * (r + 22) + UP * y, o, s, (120, 30, L * 0.96), (W.BLUE, JADE, W.BLUE, W.BLUE, JADE, W.BLUE)[k]); c = o * (r - 4) + UP * y; H = lambda x, yy, h, sz, t: w.plate(c + s * x + UP * yy, o, W.unit(s * math.cos(h) + UP * math.sin(h)), sz, t)
            w.part = "picture on the wall"
            if k in (0, 5): [H(-L / 4 + L / 2 * m, 14 * (-1) ** (i * 2 + m), 0.7 * (-1) ** (i * 2 + m), (18, 14, L * 0.46), GOLD if k else RUBY) for m in (0, 1)]
            elif k == 2: i % 2 and [H(x, yy, h, z, t) for x, yy, h, z, t in ((-26, 14, 0.5, (15, 14, 58), RUBY), (26, 14, -0.5, (15, 14, 58), RUBY), (-26, -14, -0.5, (15, 14, 58), RUBY), (26, -14, 0.5, (15, 14, 58), RUBY), (0, 0, 0, (26, 14, 28), GOLD))]
            elif k == 3: i % 2 == 0 and [H(x, yy, h, z, t) for x, yy, h, z, t in ((0, 0, 0.3, (36, 14, 66), GOLD), (36, 30, 1.2, (15, 14, 40), GOLD), (50, 48, 0, (20, 14, 28), RUBY), (-42, -10, -0.2, (15, 14, 36), RUBY), (6, -36, 1.57, (10, 14, 34), RUBY))]
            else: (i % 3 == k % 3) and [H(-24 * m + 24, 0, 1.57, (17, 14, 78 - 26 * m), (RUBY, GOLD, RUBY)[m]) for m in range(3)]
    w.part = "star on the ceiling"
    for i, d in enumerate(W.fibonacci(240)):
        if d[1] > 0.62: x = W.unit(np.cross(d, UP + 0.01 * X)); y = np.cross(d, x); [w.plate(d * 1060, d, W.unit(x * math.cos(h) + y * math.sin(h)), (13, 13 - 2 * m, 58), GOLD if i % 3 else JADE) for m, h in enumerate((0, 1.05, 2.1)) if m == 0] ; [w.plate(d * 1060 + (x * math.cos(h) + y * math.sin(h)) * 22, d, x * math.cos(h) + y * math.sin(h), (12, 12, 28), GOLD if i % 3 else JADE) for h in (1.05, 2.1, 4.19, 5.24)]


def front(w):
    c = np.array([-345.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); walker(w, c, f, 1.5, W.BLUE, JADE, None, (-20, 100), "painter"); s = np.cross(UP, f); w.part = "hair of the painter"; [w.ring(c + UP * (350 - 24 * j), UP, 42 + 4 * j, 22, 40 - 10 * j, 9, RUBY) for j in range(2)]; w.part = "brush"; h = c + s * 78 + f * 140 + UP * 280; u = W.unit(f + 0.9 * UP); w.rod([h, h + u * 104], 12, 12, 48, GOLD); w.plate(h + u * 124, f, u, (24, 20, 36), RUBY)
    k = np.array([385.0, GROUND + 24, 655.0]); w.part = "eye that is half done"; S = [(1.75, 0), (1.45, 0.42), (0.95, 0.72), (0.3, 0.86), (-0.35, 0.80), (-1.0, 0.58), (-1.6, 0.18)]; [w.plate(k + np.array([-(p[0] + q[0]) * 33, 170 + (p[1] + q[1]) * 36, 22]), Z, W.unit(np.array([-(q[0] - p[0]) * 66, (q[1] - p[1]) * 72, 0])), (22, 20, math.hypot((q[0] - p[0]) * 66, (q[1] - p[1]) * 72) * 0.98), RUBY) for p, q in zip(S, S[1:])]; [w.plate(k + np.array([-x * 66, 170 - 0.55 * y * 72, 22]), Z, W.unit(X + g * UP), (20, 20, 40), RUBY) for x, y, g in ((1.3, 0.4, 0.6), (0.75, 0.85, 0.35))]; w.part = "middle of the eye"; w.ring(k + UP * 176 + Z * 22, Z, 24, 24, 20, 9, GOLD)
    w.part = "board for the eye"; [w.plate(k + np.array([x, y, 0]), Z, UP, (52, 18, 56), W.BLUE) for x in (-108, -54, 0, 54, 108) for y in (90, 150, 210, 270)]; w.part = "leg of the board"; [w.plate(k + X * 90 * v + UP * 28, Z, UP, (20, 20, 62), JADE) for v in (-1, 1)]
    b = np.array([75.0, GROUND + 24, 735.0]); w.part = "pot of paint"; [w.ring(b + X * (66 * i) + Z * (-20 * (i == 0)) + UP * (14 + 28 * j), UP, 26 + 3 * j, 26, 14, 9, W.BLUE) for i in (-1, 0, 1) for j in range(2)]; w.part = "paint in the pot"; [w.ring(b + X * (66 * i) + Z * (-20 * (i == 0)) + UP * 62, UP, 12, 10, 24, 6, (RUBY, GOLD, JADE)[i + 1]) for i in (-1, 0, 1)]; w.part = "floor of the tomb"; ground(w, lambda m, q: GOLD if (m * 2 + q) % 6 == 0 else W.BLUE)


def build(w):
    sun(w)
    front(w)
    corners(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "middle of the sun", "ray in the mirror", "rim of the mirror", "handle of the mirror", "mirror", "head of a painter", "hair of the painter", "painter", "leg of a painter", "arm of a painter", "brush", "eye that is half done", "middle of the eye", "board for the eye", "leg of the board", "paint in the pot", "pot of paint", "bronze mirror", "head of a person with a mirror", "arm of a person with a mirror", "person with a mirror", "step for the corner", "beam of the light", "picture on the wall", "painted wall", "star on the ceiling", "floor of the tomb")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Segments", "membrane": "Doublewindsor", "cytoplasm": ("Spark", "streams"), "sky": "Shehasbeenreadysincesix"}
FLORA = [
    {"species": "Honesty", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.41},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Dragonfly", "element": "Mass", "count": 4},
    {"species": "Beetle", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Egret", "element": "Space", "count": 4},
]
HIVES = []
