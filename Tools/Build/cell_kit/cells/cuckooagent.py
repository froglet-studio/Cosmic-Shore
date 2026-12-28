"""A shop in a hollow cliff that finds nests for people, on the first warm Saturday in April."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "cuckooagent"
SEED = 6363
NAME = "The Egg Is Included"
DESCRIPTION = "The core is the picture in the window. It is a very sweet little nest, it is moss, it has had one careful owner. It faces south. Everybody who comes in wants that one. And Felicity says that they have got such good taste, and that there has been a lot of interest. She is a cuckoo. She has got a hundred and thirty on the books. She has got mud ones, and she has got a ball with a hole in the side, and there is one that is only two sticks, and she says that it is a project. She has never built one in her life. She says that she would not know where to start. And the Warblers have been round eleven this morning, they are only small, they have got a little bag each. And they have said that they will take it. He has done the forms. And his wife said, sorry, only, there are four eggs in it, and one of them is not like the others. It is as big as she is. And Felicity did not look up. She said, oh, that. That is included. It is in with the fittings. She said, if they could just see their way to keeping it warm. Everybody has had one. There is one in every nest in the shop. And she has asked them, for the forms, do they like cooking."
ORIGIN = {
    "maker": "a nest with a very large egg in it",
    "today": "a cuckoo's shop, where every nest comes with an egg",
    "needs": "a very large round picture of a nest with three small eggs and one very large one, nests on ledges with a large egg in each of them all the way round a cave, a cuckoo from behind with a clip board, a small round bird in a hat with a bag, a sign on a post",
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


def nest(w):
    def egg(x0, y0, wide, high, T, spot, r):
        Q = 0.056; n = int(wide / Q) + 1
        for j in range(-int(high / Q), int(high / Q) + 1):
            for i in range(-n, n + 1):
                x, y = i * Q, j * Q
                if math.hypot(x / wide, y / (high * (1.0 if y > 0 else 0.9))) > 1.0: continue
                if wide < 0.2 and math.hypot((x0 + x + 0.13) / 0.30, (y0 + y - 0.19) / 0.40) < 1.27: continue
                s = (i * 5 + j * 3) % 11 == 0; w.part = "spot on an egg" if s else "large egg" if wide > 0.2 else "small egg"; on(w, x0 + x, y0 + y, 0.0, (26.5, 30 if s else 26, 26.5), spot if s else T, r + 3 if s else r)
    egg(-0.13, 0.19, 0.30, 0.40, GOLD, RUBY, 503)
    for x, y in ((0.36, 0.10), (0.58, 0.02)): egg(x, y, 0.115, 0.16, GOLD, GOLD, 505)
    egg(-0.59, 0.03, 0.10, 0.15, GOLD, GOLD, 505)
    w.part = "nest of moss"
    for j in range(8):
        y = -0.13 - 0.058 * j; h = 0.66 * math.sqrt(max(0.0, 1 - ((y + 0.10) / 0.52) ** 2)); n = int(h / 0.082)
        for i in range(-n, n + 1): on(w, i * 0.082 + 0.035 * (j % 2), y + 0.012 * math.sin(2.1 * i + j), 0.20 * math.sin(1.9 * i + 2.3 * j), (24, 30 + 6 * (j == 0), 40), GOLD if (i * 3 + j * 5) % 11 == 0 else RUBY, 506)
    w.part = "sky behind the nest"; shell(w, lambda d: JADE, 27, 474.0, 56)


def little(w, a, y, k):
    r = math.sqrt(1002.0 ** 2 - (y + 45) ** 2); o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o); t, t2 = ((RUBY, GOLD), (JADE, GOLD), (GOLD, RUBY), (GOLD, JADE), (JADE, RUBY), (RUBY, GOLD), (JADE, GOLD))[k % 7]; c = o * r + UP * (y - 2); m = (k + k // 7) % 4
    if m in (0, 3):
        w.part = "nest on a ledge"; [w.plate(c + g * 27 * i + UP * (9 + 4 * abs(i)), o, W.unit(g + UP * 0.35 * i), (15, 38, 28), t) for i in (-1, 0, 1)]; [w.plate(c + g * 25 * i + UP * (25 + 3 * abs(i)) - o * 4, o, W.unit(g + UP * (0.3 * i + 0.12 * math.sin(k + i))), (12, 36, 27), t) for i in (-1.5, -0.5, 0.5, 1.5)]; e = c + g * 9 + UP * 52; w.part = "small egg in a nest"; [w.plate(c - g * x + UP * 41, o, UP, (15, 18, 15), t) for x in (17, 33)]
    elif m == 1: w.part = "round nest"; [w.plate(c + UP * 34 + (g * math.cos(b) + UP * math.sin(b)) * 27, o, -g * math.sin(b) + UP * math.cos(b), (14, 34, 19), t) for b in np.arange(9) * math.tau / 9]; e = c + UP * 34
    else: w.part = "nest of two sticks"; [w.plate(c + UP * (13 + 7 * v), o, W.unit(g + UP * 0.10 * v), (8, 22, 78 + 8 * v), t) for v in (-1, 1)]; e = c + UP * 38
    w.part = "large egg in a nest"; n = 0.8 if m == 1 else 1.0; [w.plate(e + UP * (12 * j - 1) * n, o, g, (11.5 * n, 26 if j else 30, (22, 28, 19)[j + 1] * n), t2) for j in (-1, 0, 1)]
    w.part = "card on a nest"; w.plate(c + g * 52 + UP * 20 - o * 8, o, W.unit(UP + g * 0.15 * math.sin(k * 2.2)), (22, 7, 28), W.BLUE); [w.plate(c + g * 52 + UP * z - o * 14, o, g, (4, 5, 14), t2) for z in (13, 21, 28)]


def cave(w):
    k = 0
    for q, y in enumerate((-398, -260, -122, 16, 154, 292, 430, 568, 700)):
        r = math.sqrt(1002.0 ** 2 - (y + 45) ** 2); n = int(math.tau * r / 146)
        for i in range(n):
            a = math.tau * (i + 0.5 * (q % 2)) / n; k += 1
            if math.cos(a) * r / 1002 < 0.51: little(w, a, y, i * 5 + q * 3 + k // 11)
        m = int(math.tau * r / 92); w.part = "ledge of the cliff"
        for i in range(m):
            a = math.tau * i / m
            if math.cos(a) * r / 1002 < 0.54: o = np.array([math.sin(a), 0, math.cos(a)]); w.plate(o * r + UP * (y - 13 + 3 * math.sin(2.1 * i)), W.unit(UP + o * 0.08 * math.sin(1.7 * i)), np.cross(UP, o), (62, 12, 86), W.BLUE)
    M, R = 27, 1072.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 8 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "rock of the cliff"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), RUBY if d[1] > 0.93 else W.BLUE)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "foot of Felicity"; [w.plate(c + s * (22 * v + 11 * i) + UP * 7 + f * 14, UP, W.unit(f + s * 0.32 * i), (8, 12, 38), GOLD) for v in (-1, 1) for i in (-1, 0, 1)]; [w.plate(c + s * 22 * v + UP * 27, f, UP, (13, 13, 28), GOLD) for v in (-1, 1)]; w.part = "jacket of Felicity"; [w.ring(c + UP * (56 + 33 * j), UP, (44, 56, 58, 48)[j], 32, 30, (10, 12, 12, 11)[j], RUBY) for j in range(4)]; w.part = "long tail of Felicity"; [w.plate(c - f * (72 + 24 * j) + UP * (66 - 14 * j) + s * 15 * i, W.unit(UP + f * 0.5), W.unit(-f - UP * 0.5), (14, 11, 34), GOLD if j % 2 else JADE) for j in range(3) for i in (-1, 0, 1)]
    h = c + UP * 190; w.part = "head of Felicity"; [w.ring(h + UP * 27 * j, UP, (36, 38, 26)[j], 26, 27, (9, 10, 7)[j], JADE) for j in range(3)]; w.part = "beak of Felicity"; w.plate(h + f * 72 + UP * 24, UP, f, (20, 16, 44), GOLD); w.part = "scarf of Felicity"; w.ring(h - UP * 18, UP, 48, 13, 18, 12, GOLD); w.part = "wing of Felicity"; [w.plate(c + s * (76 + 5 * j) + UP * (158 - 31 * j), s, W.unit(UP - s * 0.1), (54 - 9 * j, 14, 31), JADE) for j in range(3)]; w.rod([c - s * 62 + UP * 164, c - s * 104 + UP * 172, c - s * 116 + UP * 214 + f * 22], 17, 22, 31, JADE); w.part = "clip board of Felicity"; e = c - s * 118 + UP * 246 + f * 34; w.plate(e, f, UP, (58, 11, 70), GOLD); w.plate(e - f * 9 + UP * 30, f, s, (11, 9, 28), JADE); [w.plate(e - f * 9 + UP * (12 - 15 * i), f, s, (6, 7, 40), RUBY) for i in range(3)]
    p = np.array([395.0, GROUND + 24, 640.0]); w.part = "foot of Mr Warbler"; [w.plate(p + X * (24 * v + 11 * i) + UP * 7 + Z * 22, UP, W.unit(Z + X * 0.32 * i), (8, 12, 36), RUBY) for v in (-1, 1) for i in (-1, 0, 1)]; [w.plate(p + X * 24 * v + UP * 25, Z, UP, (12, 12, 26), RUBY) for v in (-1, 1)]; w.part = "body of Mr Warbler"; [w.ring(p + UP * (54 + 32 * j), UP, (52, 68, 72, 64, 44)[j], 31, 30, (12, 14, 15, 14, 10)[j], GOLD) for j in range(5)]; w.part = "waist coat of Mr Warbler"; [w.plate(p + Z * (96 + 2 * j) + X * 16 * v + UP * (76 + 30 * j), Z, UP, (26, 11, 28), JADE) for v in (-1, 1) for j in range(2)]
    w.part = "eye of Mr Warbler"; [w.plate(p + Z * 86 + X * 28 * v + UP * 158, Z, UP, (22, 11, 24), RUBY) for v in (-1, 1)]; w.part = "beak of Mr Warbler"; [w.plate(p + Z * 98 + UP * (138 - 11 * j), UP, Z, (22 - 6 * j, 9, 34 - 8 * j), RUBY) for j in range(2)]; w.part = "hat of Mr Warbler"; w.ring(p + UP * 205, UP, 46, 11, 40, 12, JADE); [w.ring(p + UP * (222 + 21 * j), UP, 27, 20, 25, 8, JADE if j else RUBY) for j in range(2)]
    w.part = "wing of Mr Warbler"; [w.plate(p + X * v * (100 - 4 * j) + UP * (138 - 30 * j), X, W.unit(UP + X * 0.12 * v), (48 - 9 * j, 13, 29), RUBY) for v in (-1, 1) for j in range(2)]; w.part = "bag of Mr Warbler"; b = p + X * 118 + Z * 44; [w.plate(b + X * 25 * v + UP * (18 + 27 * j), Z, X, (26, 32, 49), JADE if j else GOLD) for v in (-1, 1) for j in range(2)]; [w.plate(b + X * x + UP * z, Z, d, (8, 11, 22), RUBY) for x, z, d in ((-14, 70, UP), (14, 70, UP), (0, 82, X))]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "post of the sign"; [w.plate(q - X * 26 + UP * (16 + 31 * j), Z, UP, (13, 13, 30), GOLD) for j in range(4)]; w.part = "sign on the post"; [w.plate(q + X * (6 + 26 * i) + UP * (90 - 22 * j) + Z * 10, Z, X, (21, 10, 25), RUBY) for i in (0, 1) for j in range(2)]; w.part = "mark on the sign"; [w.plate(q + X * (20 + 11 * i) + UP * (80 - 3 * abs(i)) + Z * 18, Z, W.unit(X + UP * 0.4 * i), (8, 7, 12), GOLD) for i in (-1, 0, 1)]
    w.part = "floor of the cliff"; ground(w, lambda m, q: JADE if (m * 3 + q) % 7 == 0 else RUBY if (m * 3 + q) % 7 == 3 else W.BLUE)


def build(w):
    nest(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "spot on an egg", "small egg", "large egg", "nest of moss", "sky behind the nest", "clip board of Felicity", "beak of Felicity", "scarf of Felicity", "head of Felicity", "wing of Felicity", "foot of Felicity", "long tail of Felicity", "jacket of Felicity", "eye of Mr Warbler", "beak of Mr Warbler", "hat of Mr Warbler", "waist coat of Mr Warbler", "bag of Mr Warbler", "wing of Mr Warbler", "foot of Mr Warbler", "body of Mr Warbler", "mark on the sign", "sign on the post", "post of the sign", "card on a nest", "small egg in a nest", "large egg in a nest", "round nest", "nest of two sticks", "nest on a ledge", "ledge of the cliff", "rock of the cliff", "floor of the cliff")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Nest", "membrane": "Wicker", "cytoplasm": ("Eggshell", "rings"), "sky": "Dawn"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Gallus", "element": "Mass", "count": 3},
    {"species": "Goose", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Bee", "element": "Space", "count": 4},
]
HIVES = []
