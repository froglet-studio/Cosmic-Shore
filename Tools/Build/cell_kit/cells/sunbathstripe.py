"""A very hot beach, at about twenty past four."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "sunbathstripe"
SEED = 5851
NAME = "He Nodded Off with a Hat on His Tummy"
DESCRIPTION = "The core is his stomach. It is pink, except for the hat. It is a very good hat, you can make out the ribbon. He only shut his eyes. All the way along the sand they are standing up now and finding out what they have got. There is a man with a strap, and there is a man with one white hand on his chest, like a prince. A lady put her book down open on her knees, and it says Chapter Nine on them, the wrong way round, and people have begun to read it. Somebody has got the shape of a small dog. Nobody told anybody. They have all come and looked at each other, and they have breathed in, and they have pressed it with one finger to see it go white. It does not hurt yet. There is a shop at the top of the steps with some cream for it, and it sold the last one in the morning, to a man who said he never burns."
ORIGIN = {
    "maker": "his stomach",
    "today": "that has a hat on it in white",
    "needs": "a great round pink stomach with the shape of a hat on it in white and a button in the middle, swimming trunks in stripes, parasols all the way round, people who stand and look down at the white shapes on them, the sea with waves, a man seen from behind who shades his eyes, a sandcastle with flags, a small dog",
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


def tummy(w):
    def on(x, y, ux, uy, size, t, n=506): d = np.array([x, y, math.sqrt(1 - x * x - y * y)]); a = np.array([ux, uy, 0.0]); w.plate(d * n, d, W.unit(a - d * (a @ d)), size, t)
    w.part = "ribbon of the hat"; [on(-0.225 + 0.15 * i, 0.165, 1, 0, (50, 36, 71), GOLD) for i in range(4)]; w.part = "hat in white"
    for y, h in ((0.02, 0.60), (0.29, 0.285), (0.41, 0.255), (0.52, 0.19)): n = max(2, round(2 * h / 0.15)); [on(-h + 2 * h * (i + 0.5) / n, y, 1, 0, (74 if y < 0.1 else 58, 34, 2 * h / n * 506 * (0.96 + 0.25 * (h * (2 * (i + 0.5) / n - 1)) ** 2)), W.BLUE) for i in range(n)]
    w.part = "button in the middle"; on(0, -0.27, 0, 1, (44, 26, 44), GOLD); [on(0.115 * math.cos(g), -0.27 + 0.115 * math.sin(g), -math.sin(g), math.cos(g), (26, 34, 40), GOLD) for g in np.arange(8) * math.pi / 4]
    w.part = "swimming trunks"
    for j in range(3):
        y = -0.58 - 0.135 * j; r = math.sqrt(1 - y * y); n = 34 - 5 * j; [w.plate(d * 506, d, W.unit(np.cross(UP, d)), (76, 40, 2 * math.pi * 506 * r / n - 5), JADE if (i // 2) % 2 else W.BLUE) for i in range(n) for d in (np.array([math.sin(2 * math.pi * i / n) * r, y, math.cos(2 * math.pi * i / n) * r]),)]
    w.part = "stomach"; shell(w, lambda d: RUBY, 27, 480.0, 58)


def beach(w):
    n = 11
    for i in range(n):
        a = 0.84 + (2 * math.pi - 1.68) * i / (n - 1); o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); c = o * 860 + UP * (GROUND + 24); t = (GOLD, RUBY, JADE)[i % 3]; l = W.unit(UP + s * 0.16 * (1 if i % 2 else -1)); w.part = "pole of a parasol"; w.rod([c, c + l * 470], 24, 24, 78, W.BLUE); w.part = "parasol"; u = W.unit(np.cross(l, o)); v = np.cross(l, u); top = c + l * 540
        for r, y, k in ((176, -86, 16), (112, -44, 11), (48, -12, 6)): [w.plate(top + l * y + (u * math.cos(h) + v * math.sin(h)) * r, W.unit(l + (u * math.cos(h) + v * math.sin(h)) * 0.62), W.unit(-u * math.sin(h) + v * math.cos(h)), (74, 18, 2 * math.pi * r / k * 0.95), t if q % 2 else W.BLUE) for q in range(k) for h in (2 * math.pi * q / k,)]
        c = o * 715 + s * (60 if i % 2 else -60) + UP * (GROUND + 16); w.part = "somebody who is pink"; [w.plate(c + s * 25 * x + UP * (42 + 82 * j), s, UP, (40, 36, 78), RUBY) for x in (-1, 1) for j in range(2)]; w.ring(c + UP * 188, UP, 52, 36, 26, 10, (JADE, W.BLUE, GOLD)[i % 3]); [w.ring(c + UP * (228 + 42 * j), UP, 52, 39, 26, 10, RUBY) for j in range(2)]; w.ring(c + UP * 330, UP, 27, 54, 25, 8, RUBY); w.part = "white shape on somebody"; k = i % 3
        if k == 0: [w.plate(c - o * 74 + UP * (252 + 26 * j) + s * (-34 + 34 * j), o, W.unit(s + UP * 0.75), (22, 14, 40), W.BLUE) for j in range(3)]
        elif k == 1: w.plate(c - o * 74 + UP * 246, o, UP, (44, 14, 36), W.BLUE); [w.plate(c - o * 74 + s * x + UP * 288, o, UP, (11, 13, 40), W.BLUE) for x in (-18, -4, 10, 24)]
        else: [w.plate(c - o * 74 + s * 26 * v + UP * 262, o, UP, (44, 14, 62), W.BLUE) for v in (-1, 1)]
    w.part = "wave of the sea"; n = 46
    for j in range(3):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (j % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)])
            if o[2] < math.cos(0.64): y = -470 + 96 * j + 34 * math.sin(a * 11 + j * 2); w.plate(o * (985 + 26 * j) + UP * y, W.unit(o - UP * 0.35), W.unit(np.cross(UP, o) + UP * 0.37 * math.cos(a * 11 + j * 2)), (92, 24, 2 * math.pi * (985 + 26 * j) / n - 5), W.BLUE if j == 2 else JADE)


def front(w):
    c = np.array([-345.0, GROUND + 16, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); walker(w, c, f, 1.5, JADE, GOLD, GOLD, (15, 20), "man who never burns"); w.part = "hand over his eyes"; w.rod([c + s * 96 + UP * 330, c + s * 190 + UP * 390, c + s * 100 + f * 60 + UP * 462], 32, 30, 62, RUBY); k = np.array([385.0, GROUND + 24, 655.0]); w.part = "sandcastle"
    [w.ring(k + UP * (30 + 54 * m), UP, 116 - 8 * m, 50, 26, 20 - m, GOLD) for m in range(2)]
    for x, z in ((-70, 50), (70, 50), (0, -76)): [w.ring(k + np.array([x, 140 + 46 * m, z]), UP, 40 - 3 * m, 43, 20, 9, GOLD) for m in range(3)]; [w.plate(k + np.array([x + 34 * math.cos(h), 272, z + 34 * math.sin(h)]), np.array([math.cos(h), 0, math.sin(h)]), UP, (22, 18, 30), RUBY) for h in np.arange(5) * 2 * math.pi / 5]
    w.part = "flag on the sandcastle"; [w.rod([k + np.array([x, 262, z]), k + np.array([x, 372, z])], 13, 13, 50, W.BLUE) for x, z in ((-70, 50), (70, 50), (0, -76))]; [w.plate(k + np.array([x - 30, 352, z]), Z, X, (38, 14, 46), t) for (x, z), t in zip(((-70, 50), (70, 50), (0, -76)), (RUBY, JADE, W.BLUE))]
    b = np.array([75.0, GROUND + 24, 735.0]); w.part = "small dog on the sand"; [w.ring(b + UP * 60 + X * (-54 + 40 * j), X, (28, 34, 32)[j], 38, 20, (7, 8, 8)[j], W.BLUE) for j in range(3)]; [w.plate(b + X * 46 * v + Z * 20 * z + UP * 14, X, UP, (18, 16, 34), W.BLUE) for v in (-1, 1) for z in (-1, 1)]; w.ring(b + X * 62 + UP * 108, UP, 26, 42, 22, 7, RUBY); w.part = "sand"; ground(w, lambda m, q: GOLD if (m + q) % 3 else JADE if m % 2 else W.BLUE)


def build(w):
    tummy(w)
    front(w)
    beach(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ribbon of the hat", "hat in white", "button in the middle", "swimming trunks", "stomach", "head of a man who never burns", "hat of a man who never burns", "hand over his eyes", "man who never burns", "leg of a man who never burns", "arm of a man who never burns", "flag on the sandcastle", "sandcastle", "small dog on the sand", "white shape on somebody", "somebody who is pink", "pole of a parasol", "parasol", "wave of the sea", "sand")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rootball", "membrane": "Ripples", "cytoplasm": ("Whelk", "streams"), "sky": "Nothingbutcoppers"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Gallus", "element": "Mass", "count": 3},
    {"species": "Pelican", "element": "Time", "count": 3},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
