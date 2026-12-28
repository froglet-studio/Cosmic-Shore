"""The front room at number forty, Bank Holiday Monday, the last roll."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "overthecat"
SEED = 5595
NAME = "She Has Papered Over the Cat"
DESCRIPTION = "She has done three walls since breakfast and she is very pleased. It is a stripe with a rose in it. The core is the globe of the ceiling lamp, which is on, because it is getting late. She has just stood back with the brush in her hand to see it all together. It is only that there is a lump. It was over by the window, and she smoothed it down, and now it is by the clock. It has got two ears. It is going along the wall about four feet up, quite slowly, and the roses are going up over it and down again behind it. She has asked her husband if he has seen Gerald. He has got his head in the bucket. The dog knows. The dog has known since the second wall. He is sitting in the middle of the dust sheet with his nose going slowly from left to right. There is a saucer on the floor that has not been touched, and out of the wall, by the skirting board, there is coming the very end of a tail."
ORIGIN = {
    "maker": "the lump in the wall",
    "today": "who has got two ears",
    "needs": "a great globe of a lamp with a chain, two walls of paper in stripes with roses, a lump in the shape of a cat that walks behind the paper, a tail that comes out at the bottom, a lady on a ladder with a brush, a man with a bucket, a dog on a dust sheet, rolls of paper, a table for the paste, a clock, a saucer and a floor of boards",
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


def globe(w):
    w.part = "chain of the lamp"
    for q in range(5):
        w.ring(UP * (620 + 44 * q), X if q % 2 else Z, 26, 14, 11, 9, GOLD)
    w.part = "cap of the lamp"
    for m, r in enumerate((178, 120, 60)):
        w.ring(UP * (492 + 34 * m), UP, r, 28, 30, 20 - 5 * m, GOLD)
    w.part = "globe of the lamp"
    for m in range(1, 17):
        v = m * math.pi / 17; r = 484 * math.sin(v); n = 24 if 3 < m < 14 else 12
        for q in range(n):
            a = 2 * math.pi * q / n; d = np.array([math.cos(a) * math.sin(v), math.cos(v), math.sin(a) * math.sin(v)]); g = np.array([-math.sin(a), 0, math.cos(a)]); w.plate(d * (484 + (8 if q % 4 == 0 else 0)), d, np.cross(d, g), (2 * math.pi * r / n - (6 if n == 24 else 9), 14, 82), GOLD if q % 4 == 0 else W.BLUE)


CAT = ["#.......#.#", "#.......###", "#.......###", "###########", ".##########", ".##########", ".#.#...#.#.", ".#.#...#.#."]


def lump(j, m):
    """Is this square of the paper over the cat? Its head is at the near end of the wall."""
    x, y = 13 - j, 11 - m
    return 0 <= x < 11 and 0 <= y < 8 and CAT[y][x] == "#"


def paper(w):
    for e in (-1, 1):
        for j in range(22):
            for m in range(17):
                z = 640.0 - 62 * j; y = -540.0 + 62 * m; p = np.array([880.0 * e, y, z]); cat = e < 0
                if np.linalg.norm(p) > 1062 or (not cat and j in (5, 6, 7) and 6 <= m <= 11):
                    continue
                D = 74.0 if cat and lump(j, m) else 0.0; rose = j % 4 == 1 and (m + (j // 4) * 2) % 4 == 1; n = X * -e; w.part = "lump in the shape of a cat" if D > 0 else "striped paper"
                if D > 0:
                    w.plate(p - X * e * D, n, UP, (58, 14, 58), GOLD)
                    for a, b, g in ((1, 0, -Z), (-1, 0, Z), (0, 1, UP), (0, -1, -UP)):
                        if not lump(j + a, m + b):
                            w.plate(p - X * e * D * 0.5 + g * 23, g, X, (56, 9, 52), GOLD)
                    continue
                w.plate(p, n, UP, (59, 12, 59), RUBY if j % 4 == 1 else JADE if j % 4 == 3 else W.BLUE)
                if rose:
                    w.part = "rose on the paper"; c = p - X * e * 14; w.ring(c + n * 4, n, 25, 10, 12, 9, GOLD); w.plate(c + n * 8, n, UP, (20, 12, 20), GOLD)
    w.part = "end of a tail"; w.rod(W.resample([np.array([-868.0, -470.0, 150.0]), np.array([-820.0, -486.0, 140.0]), np.array([-780.0, -460.0, 120.0]), np.array([-770.0, -400.0, 104.0]), np.array([-790.0, -350.0, 100.0])], 28), 26, 26, 28, GOLD, normal=Z)
    w.part = "border of the paper"
    for e in (-1, 1):
        for j in range(13):
            for y, t in ((-572.0, GOLD), (534.0, GOLD)):
                p = np.array([872.0 * e, y, 560.0 - 104 * j])
                if np.linalg.norm(p) < 1062:
                    w.plate(p, X, Z, (40, 24, 99), t)


def front_room(w):
    w.part = "lady with the brush"; h = np.array([420.0, -60.0, 560.0]); f, s, u = look(w, h, (-0.50, 0.10, 0.86), 1.15, GOLD, JADE); w.part = "head scarf"; w.ring(h + u * 30 - f * 10, u, 54, 28, 17, 15, RUBY); w.ring(h + u * 56 - f * 12, u, 38, 24, 16, 11, RUBY)
    for e in (-1, 1):
        w.plate(h + u * 78 + s * 20 * e + f * 14, f, W.unit(s * e + u * 0.7), (24, 12, 44), JADE)
    w.part = "lady with the brush"; coat(w, h, 1.15, 6, JADE, (40, 56, 60, 58, 66, 74), GOLD); g = arm(w, h, s, 1, f, 1.15, (104, -60, 16), (128, 14, 30), JADE); arm(w, h, s, -1, f, 1.15, (100, -140, 0), (64, -170, 40), JADE); w.part = "paste brush"; w.rod([g - UP * 6, g + UP * 40], 16, 16, 48, GOLD, normal=f)
    for i in range(-2, 3):
        w.plate(g + UP * 58 + s * 26 * i, f, s, (24, 26, 25), RUBY); w.plate(g + UP * 88 + s * 26 * i, f, UP, (22, 20, 34), W.BLUE)
    w.part = "ladder"; q0 = h - UP * 272
    for e in (-1, 1):
        for z, k in ((60, 1), (-90, -1)):
            w.rod([q0 + s * 64 * e + f * 6 * k, np.array([(q0 + s * 84 * e + f * z)[0], GROUND + 22, (q0 + s * 84 * e + f * z)[2]])], 18, 18, 62, GOLD, normal=s)
    for m in range(4):
        w.plate(q0 - UP * (8 + 62 * m) + f * (10 + 12 * m), UP, s, (38, 13, 128 + 8 * m), GOLD)
    w.part = "man with a bucket"; h = np.array([-420.0, -330.0, 640.0]); d = W.unit(np.array([0.66, 0, 0.75])); s = np.cross(UP, d); k = W.unit(d * 0.4 - UP)
    for m in range(4):
        w.ring(h + k * (30 - 34 * m), k, 60 + 7 * m, 32, 15, 14, JADE if m != 1 else W.BLUE)
    w.ring(h - k * 92, k, 80, 14, 16, 15, GOLD); w.part = "man with a bucket"; b = h - d * 70 - UP * 60
    for m in range(6):
        t = m / 5.0; c = h - k * 60 - d * (40 + 120 * t) - UP * (6 + 40 * t * t); w.ring(c, W.unit(d * (1 - 0.5 * t) + UP * (0.2 + 0.6 * t)), 56 + 10 * math.sin(3 * t), 27, 17, 13, RUBY)
    for e in (-1, 1):
        a = h - d * 200 - UP * 80 + s * 34 * e; w.rod([a, a - UP * 70 + d * 14, np.array([a[0], GROUND + 40, a[2]])], 38, 34, 80, W.BLUE, normal=s); w.plate(np.array([a[0], GROUND + 28, a[2]]) + d * 22, UP, d, (38, 22, 76), GOLD)
        w.rod([h - d * 60 + s * 58 * e, h - UP * 60 + s * 96 * e - d * 20, h - UP * 20 + s * 72 * e + d * 14], 25, 24, 52, RUBY, normal=UP)
    w.part = "dog on the dust sheet"; c = np.array([60.0, -455.0, 640.0]); f = W.unit(np.array([-0.62, 0, 0.78])); s = np.cross(UP, f); g = W.unit(f + UP * 0.35); h = c + f * 26 + UP * 146; v = np.cross(g, s); v = v if v[1] > 0 else -v
    for e in (-1, 1):
        w.ring(h + (g * 44 + s * 21 * e + v * 14), W.unit(g + s * 0.3 * e), 14, 10, 9, 10, RUBY); w.plate(h + g * 44 + s * 21 * e + v * 14, g, v, (11, 8, 11), W.BLUE); w.plate(h + s * 58 * e - UP * 16, W.unit(s * e + f * 0.2), UP, (44, 12, 82), RUBY)
    for m in range(2):
        w.ring(h + g * (56 + 28 * m) - v * 14, g, 27 - 4 * m, 26, 13, 10, W.BLUE)
    w.plate(h + g * 102 - v * 4, g, v, (24, 15, 22), RUBY); orb(w, h, 48, 18, GOLD, 11)
    for m in range(5):
        w.ring(c + UP * (84 - 36 * m) - f * 11 * m, UP, (42, 56, 64, 70, 72)[m], 33, 17, 14, GOLD if m != 0 else JADE)
    for e in (-1, 1):
        w.rod([c + f * 64 + s * 28 * e + UP * 10, c + f * 78 + s * 28 * e - UP * 100], 26, 25, 60, GOLD, normal=f); w.plate(c + f * 96 + s * 28 * e - UP * 106, UP, f, (34, 18, 50), W.BLUE)
    w.part = "saucer"; c = np.array([250.0, GROUND + 36, 770.0]); w.ring(c, UP, 54, 13, 22, 14, JADE); w.plate(c, UP, X, (62, 11, 62), W.BLUE); w.part = "roll of paper"; r = np.random.default_rng(5)
    for q, (x, z, a) in enumerate(((600.0, 260.0, 0.4), (640.0, 160.0, 0.2), (620.0, 40.0, -0.2), (625.0, 150.0, 0.3))):
        c = np.array([x, GROUND + 66 + (84 if q == 3 else 0), z]); d = np.array([math.cos(a), 0, math.sin(a)])
        for m in range(4):
            w.ring(c + d * (54 * m - 80), d, 40, 50, 14, 11, (RUBY, W.BLUE, JADE, W.BLUE)[m])
        w.ring(c - d * 112, d, 22, 14, 10, 8, GOLD)
    w.part = "table for the paste"; c = np.array([-560.0, -300.0, -330.0])
    for i in range(6):
        for j in range(2):
            w.plate(c + np.array([88.0 * i - 60, 0, 88.0 * j]), UP, X, (84, 15, 84), GOLD)
        w.plate(c + np.array([88.0 * i - 60, 16, 44.0]), UP, X, (110, 11, 86), (W.BLUE, RUBY, W.BLUE, JADE)[i % 4])
    for x in (-90.0, 400.0):
        for z in (-20.0, 110.0):
            w.rod([c + np.array([x, y, z]) for y in (-20, -90, -160, -230, -265)], 17, 17, 66, GOLD, normal=Z)
    w.part = "clock"; c = np.array([846.0, 110.0, 268.0]); w.ring(c, X, 118, 26, 26, 22, GOLD); w.rod([c - X * 18, c - X * 18 + UP * 76], 13, 12, 74, RUBY, normal=X); w.rod([c - X * 18, c - X * 18 + UP * 14 + Z * 44], 15, 12, 46, RUBY, normal=X)
    for q in range(12):
        a = q * math.pi / 6; w.plate(c - X * 14 + (Z * math.sin(a) + UP * math.cos(a)) * 86, X, Z * math.sin(a) + UP * math.cos(a), (10, 10, 18), JADE)
    for i in (-1, 1):
        for j in (-1, 1):
            w.plate(c + Z * 45 * i + UP * 45 * j, X, UP, (86, 11, 86), W.BLUE)
    w.part = "dust sheet"
    for i in range(-3, 4):
        for j in range(4):
            w.plate(np.array([92.0 * i + 20, GROUND + 22 + 6 * ((i + j) % 2), 760.0 - 92 * j]), W.unit(np.array([0.10 * (-1) ** i, 1, 0.10 * (-1) ** j])), X, (90, 10, 90), W.BLUE)
    w.part = "floor of boards"
    for i in range(-14, 15):
        for j in range(8):
            z = 730 - 216.0 * j + (108 if i % 2 else 0); p = np.array([70.0 * i, GROUND, z])
            if np.linalg.norm(p) < 1040 and z < 800:
                w.plate(p, UP, Z, (65, 14, 210), GOLD if (i + 2 * j) % 4 == 0 else JADE)


def build(w):
    globe(w)
    front_room(w)
    paper(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "chain of the lamp", "cap of the lamp", "globe of the lamp", "striped paper", "lump in the shape of a cat", "rose on the paper", "end of a tail", "border of the paper", "lady with the brush", "head scarf", "paste brush", "ladder", "man with a bucket", "dog on the dust sheet", "saucer", "roll of paper", "table for the paste", "clock", "dust sheet", "floor of boards")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Posy", "membrane": "Thereismoreofhim", "cytoplasm": ("Shaving", "layers"), "sky": "Nothingelseon"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Honesty", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.41},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Kitten", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Silverfish", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
