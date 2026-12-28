"""The front of a loom, with a valley coming off it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "wherethepubwas"
SEED = 5701
NAME = "She Has Dropped a Stitch Where the Pub Was"
DESCRIPTION = "The core is the green wool. She is doing the valley. She has done the hills, and she has done the river, and it all comes down off the loom and lies on the floor, and people move into it. You can see where she was tired. There is a field that is meant to be square. The sheep are only a kind of knot. She does not look at the pattern now, she has done so many, and she talks while she does it, and that was how it happened. She dropped a stitch at about ten to eleven last night. The pub was there, and then there was a hole with a bit of wool round it. They have put a rope up. Eleven men are standing at the edge and looking down with their hats off. She says it is no trouble. She can pick it up from the other side, and it will be a little bit nearer to the church."
ORIGIN = {
    "maker": "the green wool",
    "today": "that all of the fields are made of",
    "needs": "a huge ball of wool with the end coming off it, two enormous hands from either side with a shuttle, a woven valley lying in front with square fields and a winding river and hills, threads going up from the edge of it to a beam, two great posts, sheep, small houses, a church, a hole in the cloth with loose ends and a rope round it, men with their hats off, bobbins on pegs and a pair of scissors",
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


def wool(w):
    w.part = "winding of the wool"; r = np.random.default_rng(7)
    for i, (ax, off) in enumerate((((0.9, 0.35, 0.1), 0.0), ((0.9, 0.35, 0.1), 0.22), ((0.9, 0.35, 0.1), -0.22), ((-0.5, 0.8, 0.3), 0.0), ((-0.5, 0.8, 0.3), 0.2), ((-0.5, 0.8, 0.3), -0.2), ((0.1, 0.4, 0.9), 0.62), ((0.1, 0.4, 0.9), 0.78))):
        a = W.unit(np.array(ax)); e1 = W.unit(np.cross(a, UP + 0.1 * X)); e2 = np.cross(a, e1); R = math.sqrt(1 - off * off); [w.plate((a * off + (e1 * math.cos(t) + e2 * math.sin(t)) * R) * (507 + 5 * (i // 3)), W.unit(a * off + (e1 * math.cos(t) + e2 * math.sin(t)) * R), -e1 * math.sin(t) + e2 * math.cos(t), (34, 17, 2 * math.pi * 510 * R / 46 - 5), W.BLUE if i % 3 == 0 else JADE) for t in 2 * math.pi * np.arange(46) / 46]
    w.part = "ball of wool"; shell(w, lambda d: JADE, 25, 482.0, 60); w.part = "end of the wool"; w.rod([np.array([120.0, -480.0, 170.0]), np.array([190.0, -440.0, 420.0]), np.array([120.0, -330.0, 600.0]), np.array([20.0, -262.0, 668.0])], 17, 17, 36, JADE, normal=UP)


H = lambda x, z: 62 * math.exp(-((x - 430) ** 2 + (z - 420) ** 2) / 42000) + 92 * math.exp(-((x + 520) ** 2 + (z - 250) ** 2) / 60000) + 80 * math.exp(-((x - 640) ** 2 + (z + 60) ** 2) / 70000)
RIV = lambda z: 120 * math.sin(z / 170.0) + 60
HOLE = (-165.0, 770.0)


def valley(w):
    st = 58.0
    for i in range(-16, 17):
        for j in range(-14, 17):
            x, z = st * i, st * j; y = -560 + H(x, z)
            if x * x + z * z + y * y > 1085 ** 2: continue
            if abs(x - HOLE[0]) < 66 and abs(z - HOLE[1]) < 66: continue
            n = W.unit(np.array([H(x - 20, z) - H(x + 20, z), 40.0, H(x, z - 20) - H(x, z + 20)])); f = ((i // 3) * 5 + (j // 3) * 3) % 4; river = abs(x - RIV(z)) < 34; w.part = "river" if river else "field"; w.plate(np.array([x, y, z]), n, W.unit(np.cross(n, Z) if (i + j) % 2 else np.cross(n, X)), (53, 15, 55), W.BLUE if river else (JADE, GOLD, RUBY, JADE)[f])
    w.part = "loose end of the hole"
    for k in range(12): a = 2 * math.pi * k / 12; c = np.array([HOLE[0] + 82 * math.cos(a), -548.0, HOLE[1] + 82 * math.sin(a)]); v = np.array([-math.cos(a), 0, -math.sin(a)]); w.rod([c, c + UP * 24 + v * 14, c + UP * (30 - 12 * (k % 3)) + v * 40], 11, 11, 26, (JADE, GOLD, RUBY)[k % 3], normal=UP)
    for k in range(9):
        a = 0.3 + 2 * math.pi * k / 9; c = np.array([HOLE[0] + 142 * math.cos(a), -548.0, HOLE[1] + 128 * math.sin(a)]); walker(w, c, np.array([HOLE[0], 0, HOLE[1]]) - c * np.array([1, 0, 1]), 0.52, (RUBY, GOLD, W.BLUE)[k % 3], JADE, W.BLUE, (-50, -50), "man with his hat off") if np.linalg.norm(c) < 1000 and c[2] < 860 else None
    w.part = "sheep"
    for x, z in ((300.0, 640.0), (350.0, 690.0), (270.0, 720.0), (420.0, 600.0), (-420.0, 560.0), (-470.0, 610.0), (-380.0, 640.0), (610.0, 330.0), (660.0, 260.0)): c = np.array([x, -560 + H(x, z) + 34, z]); w.ring(c, UP, 15, 26, 26, 7, W.BLUE); w.plate(c + X * 34 + UP * 6, X, UP, (19, 18, 20), RUBY)
    for x, z, t in ((500.0, 480.0, RUBY), (-600.0, 380.0, GOLD), (-520.0, 440.0, RUBY), (700.0, 120.0, GOLD), (-700.0, 180.0, RUBY), (560.0, 400.0, GOLD)): c = np.array([x, -560 + H(x, z) + 10, z]); w.part = "small house"; [w.plate(c + UP * (18 + 28 * m), Z, X, (26, 52, 74), W.BLUE) for m in range(2)]; [w.plate(c + UP * 78 + Z * 20 * v, W.unit(UP + Z * v), X, (46, 12, 86), t) for v in (-1, 1)]
    w.part = "church"; c = np.array([-330.0, -550.0 + H(-330, 480), 480.0]); [w.plate(c + UP * (24 + 44 * j), Z, UP, (50, 50, 42), W.BLUE) for j in range(4)]; [w.ring(c + UP * (190 + 27 * m), UP, 32 - 10 * m, 26, 15, max(4, 7 - 2 * m), GOLD) for m in range(3)]; w.plate(c + X * 66 + UP * 34, Z, X, (62, 48, 78), W.BLUE); [w.plate(c + X * 66 + UP * 84 + Z * 18 * v, W.unit(UP + Z * v), X, (42, 12, 82), GOLD) for v in (-1, 1)]


def loom(w):
    for e in (-1, 1):
        palm = np.array([e * 330.0, -170.0, 640.0]); f = W.unit(np.array([-e * 1.0, -0.36, 0.12])); n = W.unit(np.array([-e * 0.2, 0.55, 0.8])); s = W.unit(np.cross(n, f)); n = np.cross(f, s); w.part = "great finger"
        for k in range(4): o = palm + f * 74 + s * (k - 1.5) * 47; L = (112, 134, 128, 96)[k]; w.rod([o, o + f * L * 0.55 + n * 20, o + f * L * 0.95 - n * 16, o + f * L * 1.05 - n * 56], 41, 42, 40, GOLD, normal=n)
        w.part = "great thumb"; q = 1 if s[1] > 0 else -1; w.rod([palm + s * q * 90 - f * 10, palm + s * q * 128 + f * 60 + n * 14, palm + s * q * 104 + f * 130 + n * 10], 46, 44, 44, GOLD, normal=n); w.part = "back of the hand"; [w.plate(palm + f * 46 * i + s * 47 * (k - 1.5), n, f, (45, 52, 44), GOLD) for i in (-1, 0, 1) for k in range(4)]; w.part = "sleeve"; [w.ring(palm - f * (104 + 58 * m) , f, 96 + 12 * m, 55, 24, 18 + m, RUBY if m % 2 else W.BLUE) for m in range(6) if np.linalg.norm(palm - f * (104 + 58 * m)) < 950]
    w.part = "shuttle"; c = np.array([0.0, -258.0, 690.0]); [w.plate(c + X * 44 * i, Z, X, (52 - 9 * abs(i), 40, 42), RUBY if i else W.BLUE) for i in range(-3, 4)]
    w.part = "warp thread"
    for i in range(18):
        for e in (-1, 1): x = e * (300 + 26 * i); zt = 130.0; b = np.array([x, -520 + H(x, 360), 360.0 - 6 * i]); t = np.array([x * 0.92, 742.0, zt]); D = min(np.linalg.norm(b + (t - b) * k) for k in np.linspace(0, 1, 30)); (w.rod([b, t], 9, 9, 90, (W.BLUE, JADE, GOLD)[i % 3], normal=Z) if D > 512 else None)
    w.part = "beam of the loom"; [w.rod([np.array([-760.0, y, z]), np.array([760.0, y, z])], 64, 60, 92, t, normal=Z) for y, z, t in ((790.0, 130.0, RUBY),)]; w.part = "post of the loom"; [w.rod([np.array([e * 800.0, -540.0, z]), np.array([e * 772.0, 742.0, z * 0.9])], 84, 84, 96, RUBY, normal=Z) for e in (-1, 1) for z in (170.0,)]; [w.rod([np.array([e * 800.0, 260.0, 120.0]), np.array([e * 770.0, 330.0, -420.0])], 60, 60, 84, GOLD, normal=UP) for e in (-1, 1)]
    w.part = "bobbin on a peg"
    for q, p, n in back(900.0, 26, 0.95, 2.05):
        for j in range(6):
            b = p + UP * (-400 + 160 * j)
            if np.linalg.norm(b) > 1040: continue
            t = (JADE, GOLD, RUBY, W.BLUE)[(q + 2 * j) % 4]; w.part = "bobbin on a peg"; [w.ring(b + n * (24 * m + 4), n, (44, 26, 26, 44)[m], 22, 20, (11, 8, 8, 11)[m], t if m in (1, 2) else W.BLUE if t != W.BLUE else GOLD) for m in range(4)]


def build(w):
    wool(w)
    loom(w)
    valley(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "winding of the wool", "ball of wool", "end of the wool", "shuttle", "great finger", "great thumb", "back of the hand", "sleeve", "loose end of the hole", "head of a man with his hat off", "hat of a man with his hat off", "man with his hat off", "leg of a man with his hat off", "arm of a man with his hat off", "sheep", "small house", "church", "warp thread", "beam of the loom", "post of the loom", "bobbin on a peg", "river", "field")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windings", "membrane": "Knitting", "cytoplasm": ("Feather", "even"), "sky": "Seamstress"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Lycosa", "element": "Mass", "count": 3},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Goose", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
