"""A witch's cave, at four in the afternoon, with something on the fire."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "cauldronspa"
SEED = 6311
NAME = "He Has Asked for the Bubbles"
DESCRIPTION = "The core is the pot. Prudence has had it on since the morning. It is a very old recipe, it was her grandmother's, and it wants a gentleman from a coach. And there he was, he had come up the path in a dressing gown with a towel round his neck. He said, is it through here. She had not said a word. He hung it up on the hook and he got in by himself. He is called Mr Fairbrother, he has booked it for his back. She did not like to say. She put the parsley in, and he said, oh, is that extra. She put in an onion. He said that they do not do that at the other place. And it says in the book, simmer until tender. Well, it got to half past four, and he did go tender, he told her all about his mother. She had to sit down. She had never known what became of anybody afterwards, they do not generally say. She got him a biscuit. He has been every week since, he has brought his sister, and there are nine pots now and a book to write it down in. She has had to get a rail for the towels. And nobody has ever asked her what the big spoon is for. She does the shoulders with it. She has got ever such good hands, they all say so, and it is lovely to see something come out again."
ORIGIN = {
    "maker": "a cauldron with somebody in it",
    "today": "a witch's cave that somebody has taken for a spa",
    "needs": "a very large round stone with a cauldron on it and a man looking out over the top, shelves of jars all the way round a cave with eyes and leaves in them, a witch from behind with a big spoon and a bent hat, a man in a cauldron with a towel on his head and his toes out, a pair of slippers on a folded dressing gown",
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


def pot(w):
    Q = 0.062; S = ("....tttttt....", "...tttttttt...", "...tttttttt...", "...ffeffeff...", "...ffffffff...", "...fffmmfff...", "kkkkkkkkkkkkkk", "kkkkkkkkkkkkkk", ".kkkkkkkkkkkk.", ".kkkkkkkkkkkk.", ".kkkkkkkkkkkk.", "..kkkkkkkkkk..", "...kkkkkkkk...", "..kk......kk..")
    for j, r in enumerate(S):
        for i, ch in enumerate(r):
            if ch == ".": continue
            w.part = {"t": "towel on the big head", "f": "face over the pot", "e": "eye over the pot", "m": "smile over the pot", "k": "the big pot"}[ch]; on(w, (6.5 - i) * Q, 0.42 - j * Q, 0.0, (29, 24 if ch in "em" else 17, 29), {"t": W.BLUE, "f": GOLD, "e": RUBY, "m": RUBY, "k": RUBY}[ch], 501 if ch in "em" else 497)
    w.part = "bubble over the big pot"
    for x, y, r in ((0.40, 0.18, 0.055), (0.47, 0.36, 0.036), (-0.40, 0.22, 0.05), (-0.48, 0.40, 0.034), (0.30, 0.50, 0.03)): [on(w, x + r * math.cos(a), y + r * math.sin(a), a + math.pi / 2, (13, 24, r * 330), GOLD, 501) for a in np.arange(8) * math.tau / 8]
    w.part = "side of the pot stone"; shell(w, lambda d: JADE, 27, 474.0, 56)


def jar(w, c, o, g, k):
    t = (RUBY, GOLD, JADE, GOLD, RUBY)[k % 5]; r = (31, 25, 28)[k % 3]; H = (62, 82, 48)[(k // 2) % 3]; w.part = "glass of a jar"; w.ring(c + UP * (H / 2 + 2), UP, r, H - 4, 8, 7, W.BLUE); w.part = "lid of a jar"; w.plate(c + UP * (H + 7), UP, g, (r * 1.7, 11, r * 1.7), t); w.part = "thing in a jar"; e = k % 4
    if e == 0: w.plate(c - o * (r + 9) + UP * H * 0.5, o, UP, (28, 6, 28), GOLD if t != GOLD else JADE); w.part = "pupil in a jar"; w.plate(c - o * (r + 15) + UP * H * 0.5, o, UP, (12, 5, 14), RUBY if t != RUBY else W.BLUE)
    elif e == 1: [w.plate(c - o * (r + 8) + UP * (14 + 17 * j) + g * 5 * (-1) ** j, o, W.unit(UP + g * 0.7 * (-1) ** j), (9, 5, 21), JADE) for j in range(int((H - 14) / 17))]
    elif e == 2: [w.plate(c - o * (r + 8) + UP * (H * 0.5 - 9 + 18 * j) + g * 10 * v, o, UP, (15, 5, 14), t) for v in (-1, 1) for j in range(2)]
    else: w.plate(c - o * (r + 8) + UP * H * 0.45, o, g, (24, 5, 34), W.BLUE); [w.plate(c - o * (r + 13) + UP * (H * 0.45 + 6 - 11 * j), o, g, (5, 4, 24), RUBY) for j in range(2)]


def cave(w):
    M, R = 27, 1060.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 10 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "rock of the witch's cave"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), (GOLD if i % 2 else RUBY) if d[1] > 0.62 and (3 * i + 4 * k) % 3 == 0 else W.BLUE)
    for q, y in enumerate((-446, -286, -126, 34, 194, 354)):
        r = math.sqrt(985 ** 2 - (y + (95 if y > -60 else 0)) ** 2) - 44; n = int(2 * math.pi * r / 82); m = int(2 * math.pi * r / 92)
        for i in range(n):
            a = 2 * math.pi * i / n; o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o)
            if o[2] * r > 520: continue
            w.part = "shelf of the witch"; w.plate(o * (r + 6) + UP * (y - 9), UP, g, (90, 14, 2 * math.pi * r / n * 0.94), W.BLUE if i % 4 else GOLD)
        for i in range(m):
            a = 2 * math.pi * (i + 0.5 * (q % 2)) / m; o = np.array([math.sin(a), 0, math.cos(a)])
            if o[2] * r > 490 or (i * 5 + q) % 13 == 0: continue
            jar(w, o * (r + 4) + UP * y, o, np.cross(UP, o), 3 * i + 4 * q)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "skirt of Prudence"; [w.ring(c + UP * (18 + 35 * j), UP, (90, 80, 68, 56)[j], 34, 28, (18, 16, 14, 12)[j], RUBY if j % 2 == 0 else W.BLUE) for j in range(4)]; w.part = "bodice of Prudence"; [w.ring(c + UP * (158 + 33 * j), UP, (54, 45)[j], 32, 27, (12, 10)[j], RUBY) for j in range(2)]; w.part = "bow of the apron"; [w.plate(c - f * 74 + s * 22 * v + UP * 148, f, W.unit(s * v + UP * 0.3), (20, 11, 34), GOLD) for v in (-1, 1)]; [w.plate(c - f * (86 + 6 * j) + s * 10 * v + UP * (120 - 28 * j), f, UP, (13, 9, 30), GOLD) for v in (-1, 1) for j in range(2)]
    w.part = "head of Prudence"; w.ring(c + UP * 226, UP, 31, 32, 26, 8, W.BLUE); w.part = "hair of Prudence"; [w.plate(c + (s * math.cos(a) - f * math.sin(a)) * 46 + UP * 208, W.unit(s * math.cos(a) - f * math.sin(a)), UP, (22, 12, 62), GOLD) for a in np.linspace(0.0, math.pi, 7)]; w.part = "hat of Prudence"; w.ring(c + UP * 250, UP, 62, 10, 32, 14, JADE); [w.ring(c + UP * (268 + (0, 27, 50, 62)[j]) + s * (0, 6, 24, 54)[j], W.unit(UP + s * (0, 0.3, 0.9, 2.2)[j]), (37, 28, 19, 11)[j], 27, 24, (9, 7, 6, 5)[j], JADE if j != 0 else RUBY) for j in range(4)]
    w.part = "arm of Prudence"; w.rod([c + s * 54 + UP * 194, c + s * 100 + UP * 154, c + s * 66 + UP * 128 - f * 20], 20, 20, 36, RUBY); w.rod([c - s * 54 + UP * 194, c - s * 104 + UP * 206 + f * 10, c - s * 120 + UP * 256 + f * 28], 20, 20, 36, RUBY); w.part = "big spoon"; e = c - s * 122 + f * 30; w.rod([e + UP * 150, e + UP * 330], 14, 14, 38, GOLD); w.ring(e + UP * 358, f, 21, 16, 14, 9, GOLD); w.plate(e + UP * 358, f, UP, (24, 8, 26), GOLD)
    p = np.array([395.0, GROUND + 24, 640.0]); w.part = "log on the fire"; [w.plate(p + (X * math.cos(a) + Z * math.sin(a)) * 74 + UP * 13, UP, X * math.cos(a) + Z * math.sin(a), (24, 24, 70), GOLD) for a in np.arange(7) * math.tau / 7]; w.part = "flame of the fire"; [w.plate(p + (X * math.cos(a) + Z * math.sin(a)) * 98 + UP * (44 + 6 * (i % 2)), W.unit(X * math.cos(a) + Z * math.sin(a)), W.unit(UP + 0.3 * (-X * math.sin(a) + Z * math.cos(a)) * (-1) ** i), (17, 12, 44), JADE if i % 2 else GOLD) for i, a in enumerate(np.arange(12) * math.tau / 12)]
    w.part = "pot on the fire"; [w.ring(p + UP * (54 + 35 * j), UP, (58, 88, 102, 100, 92)[j], 34, 26, (12, 17, 19, 19, 17)[j], RUBY) for j in range(5)]; w.ring(p + UP * 220, UP, 104, 17, 34, 20, W.BLUE);
    h = p - Z * 30 + UP * 236; w.part = "man in the pot"; w.ring(h - UP * 14, UP, 40, 24, 26, 10, GOLD); w.part = "head of the man in the pot"; w.ring(h + UP * 26, UP, 34, 34, 26, 8, GOLD); w.part = "cucumber on his eye"; [w.ring(h + X * 16 * v + Z * 54 + UP * 32, Z, 7, 8, 9, 6, JADE) for v in (-1, 1)]; w.part = "towel on his head"; [w.ring(h + UP * (54 + 21 * j) + X * 5 * j, W.unit(UP + X * 0.15 * j), (42, 40, 25)[j], 20, 28, (10, 9, 7)[j], W.BLUE) for j in range(3)]; w.part = "toe out of the pot"; [w.plate(p + X * (26 * v + 11 * (i - 1)) + Z * 96 + UP * (254 - 4 * abs(i - 1 + 0.5 * v)), Z, UP, (10, 15, 28), GOLD) for v in (-1, 1) for i in range(3)]
    q = np.array([75.0, GROUND + 24, 735.0]); w.part = "dressing gown"; [w.plate(q + UP * (12 + 21 * j) + X * 3 * j, UP, X, (78 - 5 * j, 18, 116 - 8 * j), JADE if j % 2 else W.BLUE) for j in range(3)]; w.part = "slipper"; [(w.plate(q + X * 25 * v + UP * 71, UP, Z, (32, 11, 72), GOLD), w.plate(q + X * 25 * v + UP * 87 + Z * 15, W.unit(UP + Z * 0.3), Z, (32, 18, 40), RUBY)) for v in (-1, 1)]
    w.part = "floor of the witch's cave"; ground(w, lambda m, q: GOLD if (m * 3 + q) % 8 == 0 else RUBY if (m * 3 + q) % 8 == 4 else W.BLUE)


def build(w):
    pot(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye over the pot", "smile over the pot", "face over the pot", "towel on the big head", "the big pot", "bubble over the big pot", "side of the pot stone", "big spoon", "hat of Prudence", "hair of Prudence", "head of Prudence", "arm of Prudence", "bow of the apron", "bodice of Prudence", "skirt of Prudence", "cucumber on his eye", "towel on his head", "head of the man in the pot", "man in the pot", "toe out of the pot", "pot on the fire", "flame of the fire", "log on the fire", "slipper", "dressing gown", "pupil in a jar", "thing in a jar", "lid of a jar", "glass of a jar", "shelf of the witch", "rock of the witch's cave", "floor of the witch's cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Toadstools", "cytoplasm": ("Bubbles", "rings"), "sky": "Murk"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
