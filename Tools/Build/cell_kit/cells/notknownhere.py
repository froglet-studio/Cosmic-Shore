"""The room at the back of the post office where the letters go when nobody lives there any more."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "notknownhere"
SEED = 5617
NAME = "Not Known at This Address"
DESCRIPTION = "The core is a parcel. It has been round the world four times, and it has got more stamps on it now than paper, and in the last week or so it has begun to purr. There are six hundred pigeon holes in here and there is a pigeon in one of them. Mister Ames opens every letter that nobody can read the outside of, and he is the only man in the country who is allowed to. He has sent on a tooth, a door key, and a proposal of marriage from nineteen eleven, and she said yes. He writes back to all the ones for Father Christmas himself, in green ink, and nobody has ever asked him to, and he has never told anybody, and the pigeon knows. He has put a saucer down by the parcel. It is against the rules. He has not looked round since, so that he will not have seen anything if anybody asks."
ORIGIN = {
    "maker": "the parcel",
    "today": "which has begun to purr",
    "needs": "a huge parcel tied up with string and covered in stamps, two ears and a tail that have come out through the paper, a wall of pigeon holes with letters in them, a clerk in an eye shade with a pen, a pigeon with a satchel, a saucer of milk, two ladders on a rail, sacks of post, a set of scales and a floor of boards",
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


def parcel(w):
    H = 516.0; w.part = "face of the parcel"
    for e in (-1, 1):
        c = np.array([205.0 * e, 95.0, H + 26])
        for m in range(9): a = math.pi * (0.10 + 0.80 * m / 8); w.plate(c + X * math.cos(a) * 78 + UP * (math.sin(a) * 40 - 20), Z, W.unit(X * -math.sin(a) + UP * 0.5 * math.cos(a)), (34, 15, 27), RUBY)
        for m in range(3): w.plate(np.array([(300.0 + 24 * (m == 1)) * e, -30.0 - 42 * m, H + 28]), Z, W.unit(X * e - UP * (0.35 * (m - 1))), (15, 12, 156), W.BLUE)
        for m in range(6): a = math.pi * (1.05 + 0.9 * m / 5); w.plate(np.array([42.0 * e + 42 * math.cos(a), -68 + 34 * math.sin(a), H + 28]), Z, W.unit(X * -math.sin(a) + UP * math.cos(a)), (25, 13, 27), RUBY)
    for m in range(5): w.plate(np.array([0, 6.0 - 17 * m, H + 30]), Z, X, (16, 17, 96 - 20 * m), RUBY)
    w.part = "string of the parcel"
    for i, n in enumerate((Z, X, -Z, -X, UP)):
        s = W.unit(np.cross(UP, n)) if i < 4 else X; u = np.cross(n, s)
        for q in range(-7, 8):
            if i == 0 and abs(q) < 3: continue
            w.plate(n * (H + 20) + u * 68 * q, n, u, (30, 20, 65), JADE)
        for q in range(-7, 8):
            if i == 0: w.plate(n * (H + 20) + s * 68 * q - u * 250, n, s, (30, 20, 65), JADE)
            else: w.plate(n * (H + 20) + s * 68 * q - (u * 250 if i < 4 else 0), n, s, (30, 20, 65), JADE)
    w.part = "bow of the parcel"; o = np.array([0.0, -250.0, H + 60])
    for e in (-1, 1):
        P = [o + X * e * 105 * (1 - math.cos(t)) * 0.75 + UP * 66 * math.sin(t) for t in np.linspace(0, 2 * math.pi, 15)]; w.rod(P[1:-1], 26, 22, 30, JADE, normal=Z); w.rod([o - UP * 20 + X * 14 * e, o + X * 60 * e - UP * 90, o + X * 96 * e - UP * 170], 24, 18, 42, JADE, normal=Z)
    orb(w, o, 26, 10, JADE, 11)
    w.part = "stamp on the parcel"; r = np.random.default_rng(3)
    S = [(Z, -390, 370, 110, 140), (Z, 390, 360, 120, 110), (Z, -395, 190, 100, 120), (Z, 400, -400, 130, 110), (Z, -390, -410, 100, 130), (Z, 180, 390, 130, 110), (Z, -170, 380, 110, 90), (Z, 180, -400, 90, 120), (Z, -200, -400, 120, 90)] + [(n, x + r.uniform(-20, 20), y + r.uniform(-20, 20), 118, 132) for n in (X, -X) for x in (-380, -190, 130, 340) for y in (-390, -110, 90, 330)]
    for q, (n, x, y, a, b) in enumerate(S):
        s = np.cross(UP, n); g = W.unit(UP + s * r.uniform(-0.18, 0.18)); h = np.cross(g, n); c = n * (H + 19) + s * x + UP * y; t = (RUBY, JADE, W.BLUE)[q % 3]
        w.plate(c + n * 9, n, g, (a * 0.66, 10, b * 0.66), t); 
        for m in range(-2, 3):
            for e in (-1, 1): w.plate(c + h * a * 0.215 * m + g * e * b * 0.44, n, g, (a * 0.15, 10, b * 0.10), W.BLUE if t != W.BLUE else RUBY); w.plate(c + g * b * 0.19 * m + h * e * a * 0.46, n, g, (a * 0.09, 10, b * 0.13), W.BLUE if t != W.BLUE else RUBY)
    w.part = "paper of the parcel"
    for i, n in enumerate((Z, X, -Z, -X, UP, -UP)):
        s = W.unit(np.cross(UP, n)) if i < 4 else X; u = np.cross(n, s)
        for x in range(-4, 5):
            for y in range(-4, 5): w.plate(n * H + s * 114 * x + u * 114 * y, n, u, (111, 15, 111), GOLD if i == 0 or (x + y) % 5 else W.BLUE)
    w.part = "ear of the parcel"
    for e in (-1, 1):
        for m in range(6):
            b = np.array([(330.0 + 12 * m) * e, 545 + 33 * m, 505.0 - 6 * m]); w.plate(b, Z, X, (31, 34, 200 - 32 * m), RUBY)
            if m < 4: w.plate(b + Z * 27, Z, X, (30, 11, 96 - 24 * m), W.BLUE)
    w.part = "tail of the parcel"
    P = [np.array([-560 - 170 * math.sin(2.6 * t), -330 + 560 * t, 300 - 90 * t + 60 * math.sin(5 * t)]) for t in np.linspace(0, 1, 15)]
    for m in range(14): d = W.unit(P[m + 1] - P[m]); w.ring((P[m] + P[m + 1]) / 2, d, 38 - m * 0.8, np.linalg.norm(P[m + 1] - P[m]) - 4, 18, 10, W.BLUE if m > 11 or m % 4 == 3 else RUBY)


def office(w):
    h = np.array([355.0, -215.0, 700.0]); f, s, u = look(w, h, (-0.34, 0.04, 0.94), 1.2, GOLD, JADE, "smile"); w.part = "eye shade of the clerk"
    w.ring(h + u * 38, u, 54, 17, 14, 15, JADE)
    for m in range(-4, 5): a = m * 0.24; d = f * math.cos(a) + s * math.sin(a); w.plate(h + u * 40 + d * 84, W.unit(u + d * 0.25), d, (22, 9, 56), JADE)
    w.part = "clerk"; coat(w, h, 1.2, 7, W.BLUE, (42, 62, 68, 70, 72, 76, 80), RUBY); g = arm(w, h, s, -1, f, 1.2, (98, -110, 30), (60, -120, 88), W.BLUE); arm(w, h, s, 1, f, 1.2, (98, -120, 30), (50, -180, 60), W.BLUE); w.part = "green pen"; w.rod([g + UP * 10 - s * 6, g + UP * 60 - s * 20, g + UP * 120 - s * 44], 13, 13, 40, JADE, normal=f)
    h = np.array([-355.0, -190.0, 700.0]); f = W.unit(np.array([0.40, 0.10, 0.90])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); k = 1.2; w.part = "eye of the pigeon"
    for e in (-1, 1): w.ring(h + (f * 40 + s * 27 * e + u * 8) * k, W.unit(f + s * 0.4 * e), 13 * k, 11, 12 * k, 10, GOLD); w.plate(h + (f * 44 + s * 29 * e + u * 8) * k, W.unit(f + s * 0.4 * e), u, (10 * k, 9, 10 * k), RUBY)
    w.part = "beak of the pigeon"
    for m in range(4): w.plate(h + (f * (50 + 13 * m) - u * (10 + 5 * m * m * 0.5)) * k, f, s, ((17 - 3 * m) * k, 17, (24 - 5 * m) * k), GOLD)
    w.part = "pigeon"; orb(w, h, 42 * k, 24, W.BLUE, 10)
    for m in range(9): w.ring(h - UP * (54 + 32 * m) * k - f * 6 * m, UP, (42, 52, 70, 86, 94, 94, 86, 70, 48)[m] * k, 30 * k, 17, 15, (JADE, RUBY)[m % 2] if m < 2 else W.BLUE)
    for e in (-1, 1):
        w.part = "wing of the pigeon"
        for m in range(6): 
            for q in range(3): w.plate(h - UP * (120 + 34 * m) * k + s * e * (96 - 4 * abs(m - 2)) * k + f * (34 - 38 * q - 10 * m) * k, W.unit(s * e + f * 0.2), W.unit(UP + f * 0.5), (34 * k, 12, 33 * k), RUBY if m in (2, 4) else W.BLUE)
    w.part = "satchel of the pigeon"; c = h - UP * 300 + f * 96 - s * 34; w.plate(c, f, s, (74, 34, 108), GOLD); w.plate(c + f * 20 + UP * 16, f, s, (40, 9, 104), RUBY); w.rod([c + UP * 40 + s * 40, h - UP * 170 + f * 112 + s * 40, h - UP * 84 + f * 66 + s * 60], 15, 10, 44, GOLD, normal=f)
    w.part = "saucer of milk"; c = np.array([0.0, GROUND + 8, 740.0])
    for R, t in ((88, JADE), (62, JADE), (36, W.BLUE), (12, W.BLUE)): w.ring(c + UP * (R - 30) * 0.3, UP, R, 13, 25, max(6, R // 4), t)


def holes(w):
    r = np.random.default_rng(8)
    for q, p, n in back(935.0, 38, 0.92, 2.08):
        s = np.cross(UP, n)
        for m in range(11):
            c = p + UP * (-500 + 92 * m)
            if np.linalg.norm(c) > 1035: continue
            w.part = "shelf of the pigeon holes"; w.plate(c - UP * 46, UP, s, (56, 13, 76), RUBY if m % 3 else GOLD); w.part = "post of the pigeon holes"; w.plate(c + s * 39, s, UP, (52, 11, 76), GOLD)
            if (q, m) == (11, 6):
                w.part = "pigeon at home"; orb(w, c + n * 20, 26, 10, JADE, 8); continue
            w.part = "letter in a pigeon hole"
            for i in range(int(r.integers(0, 4))): w.plate(c + s * (-18 + 15 * i) - UP * 6 + n * r.uniform(-8, 26), W.unit(s + n * r.uniform(-0.2, 0.2)), W.unit(UP + n * r.uniform(-0.1, 0.4)), (44, 7, 52), (W.BLUE, JADE, W.BLUE, RUBY)[i])
    w.part = "ladder on a rail"
    for a in (1.10, 1.84):
        d = np.array([math.cos(a * math.pi), 0, math.sin(a * math.pi)]); s = np.cross(UP, d)
        for e in (-1, 1): w.rod([d * 740 + s * 46 * e + UP * (GROUND + 20), d * 850 + s * 46 * e + UP * 420], 17, 17, 76, W.BLUE, normal=d)
        for m in range(13): t = (m + 0.5) / 13; w.plate(d * (740 + 110 * t) + UP * (GROUND + 20 + 990 * t), d, s, (13, 20, 74), W.BLUE)
    w.part = "sack of post"
    for q, (x, z, k) in enumerate(((700.0, 330.0, 1.1), (-700.0, 330.0, 1.0), (800.0, 90.0, 1.2), (-800.0, 70.0, 1.25))):
        o = np.array([x, GROUND, z])
        for m in range(6): w.ring(o + UP * (22 + 40 * m) * k, UP, (78, 92, 92, 78, 50, 58)[m] * k, 38 * k, 18, 15, JADE if q % 2 else GOLD)
        for m in range(6): w.plate(o + UP * 262 * k + r.normal(0, 24, 3), W.unit(r.normal(0, 1, 3) * np.array([1, 0.3, 1])), W.unit(UP + X * r.uniform(-0.6, 0.6)), (52, 7, 70), W.BLUE)
    w.part = "floor of boards"; ground(w, lambda m, q: RUBY if (q + 2 * m) % 4 == 0 else JADE)


def build(w):
    parcel(w)
    office(w)
    holes(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "face of the parcel", "string of the parcel", "bow of the parcel", "stamp on the parcel", "paper of the parcel", "ear of the parcel", "tail of the parcel", "eye shade of the clerk", "clerk", "green pen", "eye of the pigeon", "beak of the pigeon", "pigeon", "wing of the pigeon", "satchel of the pigeon", "saucer of milk", "pigeon at home", "letter in a pigeon hole", "shelf of the pigeon holes", "post of the pigeon holes", "ladder on a rail", "sack of post", "floor of boards")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Reels", "membrane": "Script", "cytoplasm": ("Envelope", "streams"), "sky": "Hush"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Gallus", "element": "Charge", "count": 3},
    {"species": "Kitten", "element": "Space", "count": 4},
]
HIVES = []
