"""The very middle of everything, where the axle goes through."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "axleoftheworld"
SEED = 5721
NAME = "It Does That About Four in the Morning"
DESCRIPTION = "The core is the bearing. The axle comes down through the roof and it goes out through the floor, and everything that you know about is on the outside, going round. It is not a difficult job. It wants a drop of oil at the top and a drop at the bottom, and you wipe it down after. There are nine of them, on three shifts, and there has always been somebody. It does squeak. It is only the once, at about four in the morning, and if you have ever lain awake you will have heard it, and thought that it was the gate. They do not talk about what happens if they stop. Somebody did drop a spanner in it, in 1752, and it lost eleven days. They have got the spanner on the wall, with a ribbon on it."
ORIGIN = {
    "maker": "the bearing",
    "today": "that the axle of the world goes through",
    "needs": "a great round bearing with a band of steel balls round its middle, a thick shining axle going up through the roof and down through the floor, three huge cog wheels lying flat round it at different heights, ladders and round walks with rails, men in caps with oil cans, one seen from behind with a long spout, a drip of oil, a bent spanner on a board with a ribbon, iron ribs going up all round to the roof",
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


def bearing(w):
    w.part = "ball of the bearing"
    for i in range(26): a = 2 * math.pi * i / 26; c = np.array([math.sin(a), 0, math.cos(a)]) * 536; [w.ring(c + UP * z, UP, r, 22, 22, 10, W.BLUE) for z, r in ((-34, 27), (-11, 42), (12, 42), (35, 27))]
    w.part = "race of the bearing"; [w.ring(UP * 78 * v, UP, 504, 30, 44, 60, GOLD) for v in (-1, 1)]; w.part = "bearing"; shell(w, lambda d: RUBY, 27, 480.0, 58)
    w.part = "axle"
    for v in (-1, 1): [w.ring(UP * v * (512 + 46 * m), UP, 150, 43, 36, 24, W.BLUE if m % 3 else JADE) for m in range(13) if 512 + 46 * m < 1090]; w.part = "collar of the axle"; w.ring(UP * v * 540, UP, 200, 44, 44, 28, GOLD); w.part = "axle"


def cog(w, y, R, n, t, t2):
    o = UP * y; w.part = "cog wheel"; m = int(2 * math.pi * R / 76); [w.ring(o, UP, R + z, 52, 62, int(2 * math.pi * (R + z) / 76), t) for z in (0, -66)]; w.part = "tooth of a cog"; [w.plate(o + np.array([math.sin(a), 0, math.cos(a)]) * (R + 62), UP, np.array([math.sin(a), 0, math.cos(a)]), (44, 48, 62), t) for a in 2 * math.pi * np.arange(n) / n]
    w.part = "spoke of a cog"
    for a in 2 * math.pi * np.arange(8) / 8:
        d = np.array([math.sin(a), 0, math.cos(a)]); r0 = max(232.0, math.sqrt(max(0.0, 545.0 ** 2 - y * y)))
        if R - 110 > r0 + 30: w.rod([o + d * r0, o + d * (R - 100)], 44, 34, 60, t2, normal=UP)


def walks(w):
    for y, R0, R1 in ((-205.0, 800.0, 0), (165.0, 860.0, 0)):
        n = int(2 * math.pi * R0 / 70); w.part = "plank of the walk"
        for i in range(n):
            a = 2 * math.pi * i / n; d = (a + math.pi) % (2 * math.pi) - math.pi
            if abs(d) < 0.70: continue
            o = np.array([math.sin(a), 0, math.cos(a)]); w.part = "plank of the walk"; w.plate(o * R0 + UP * y, UP, o, (64, 14, 96), GOLD if i % 2 else JADE)
            if i % 3 == 0: w.part = "rail of the walk"; w.rod([o * (R0 - 44) + UP * (y + 10), o * (R0 - 44) + UP * (y + 86)], 11, 11, 38, W.BLUE, normal=o)
            w.part = "rail of the walk"; w.plate(o * (R0 - 44) + UP * (y + 96), UP, np.array([math.cos(a), 0, -math.sin(a)]), (13, 13, 2 * math.pi * (R0 - 44) / n - 4), W.BLUE)
        for k, a in enumerate((0.95, -1.05, 1.6, -1.75, 2.4, -2.5)): walker(w, np.array([math.sin(a + y * 0.001) * (R0 + 4), y + 10, math.cos(a + y * 0.001) * (R0 + 4)]), np.array([-math.sin(a), 0, -math.cos(a)]), 0.72, (JADE, W.BLUE, RUBY)[k % 3], GOLD, GOLD if k % 3 else RUBY, (10, 40), "oil man")
    w.part = "ladder"
    for a in (0.86, -0.90, 2.0, -2.1): o = np.array([math.sin(a), 0, math.cos(a)]); s = np.array([math.cos(a), 0, -math.sin(a)]); A, B = o * 900 + UP * (GROUND + 20), o * 905 + UP * 420; [w.rod([A + s * 28 * v, B + s * 28 * v], 13, 13, 62, GOLD, normal=o) for v in (-1, 1)]; [w.plate(A + (B - A) * t, UP, s, (13, 13, 42), GOLD) for t in np.linspace(0.02, 0.98, 26)]


def front(w):
    walker(w, np.array([-345.0, GROUND + 16, 725.0]), np.array([0.42, 0, -0.9]), 1.55, JADE, RUBY, GOLD, (20, 60), "man with the can"); w.part = "oil can"; c = np.array([-228.0, -300.0, 660.0]); [w.ring(c + UP * 26 * m, UP, 50 - 11 * m, 25, 16, 12 - 2 * m, GOLD) for m in range(4)]; w.part = "spout of the can"; w.rod([c + UP * 60 + np.array([30, 0, -10]), c + np.array([90.0, 110.0, -50.0]), c + np.array([124.0, 190.0, -90.0])], 15, 15, 40, GOLD, normal=Z); w.part = "drip of oil"; [w.ring(c + np.array([128.0, y, -98.0]), UP, r, 15, 9, 6, JADE) for y, r in ((168, 7), (152, 12), (136, 9))]
    c = np.array([350.0, -310.0, 660.0]); g = W.unit(np.array([-0.30, 0.10, 0.95])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.part = "bent spanner"; L = [c + g * 24 + s * x + u * y for x, y in ((-86, -26), (-40, -18), (4, 4), (44, 30), (74, 40))]; w.rod(L, 26, 17, 40, GOLD, normal=g); [w.rod([p, p + d1 * 34 + d2 * 26], 18, 17, 32, GOLD, normal=g) for p, q in ((L[0], -1), (L[-1], 1)) for d1 in (s * q,) for d2 in (u, -u)]; w.part = "ribbon"; [w.ring(c + g * 28 + u * 62 + s * 25 * v, g, 17, 13, 12, 8, RUBY) for v in (-1, 1)]; w.part = "board of the spanner"; [w.plate(c + s * x + u * y, g, s, (56, 14, 78), W.BLUE) for x in (-82, 0, 82) for y in (-60, 0, 60)]; w.part = "post of the board"; w.rod([c - u * 90, c * np.array([1, 0, 1]) + UP * (GROUND + 14)], 30, 30, 46, RUBY, normal=g)


def works(w):
    cog(w, -420.0, 640.0, 40, RUBY, GOLD); cog(w, 420.0, 560.0, 34, GOLD, RUBY); cog(w, 640.0, 430.0, 26, JADE, GOLD); w.part = "iron rib"
    for i in range(20):
        a = 2 * math.pi * (i + 0.5) / 20; d = (a + math.pi) % (2 * math.pi) - math.pi; o = np.array([math.sin(a), 0, math.cos(a)])
        if abs(d) < 0.62: continue
        w.rod([o * math.sqrt(1075 ** 2 - y * y) + UP * y for y in np.linspace(-585, 960, 17)], 62, 44, 88, JADE if i % 2 else W.BLUE, normal=o)
    w.part = "hoop of the iron ribs"; [[w.plate(np.array([math.sin(a) * R, y, math.cos(a) * R]), np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)]), (40, 26, 2 * math.pi * R / 60 - 5), RUBY) for a in 2 * math.pi * np.arange(60) / 60 if abs((a + math.pi) % (2 * math.pi) - math.pi) > 0.6] for y in (-380.0, 0.0, 380.0, 700.0) for R in (math.sqrt(1035 ** 2 - y * y),)]
    w.part = "floor of the middle"; [w.plate(np.array([math.sin(a) * R, GROUND, math.cos(a) * R]), UP, np.array([math.cos(a), 0, -math.sin(a)]), (76, 16, 2 * math.pi * R / n - 6), W.BLUE if (i + j) % 2 else JADE) for j, R in enumerate(np.arange(250, 900, 82)) for n in (int(2 * math.pi * R / 86),) for i in range(n) for a in (2 * math.pi * i / n,)]


def build(w):
    bearing(w)
    front(w)
    walks(w)
    works(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ball of the bearing", "race of the bearing", "bearing", "collar of the axle", "axle", "spout of the can", "oil can", "drip of oil", "head of a man with the can", "hat of a man with the can", "man with the can", "leg of a man with the can", "arm of a man with the can", "bent spanner", "ribbon", "board of the spanner", "post of the board", "head of a oil man", "hat of a oil man", "oil man", "leg of a oil man", "arm of a oil man", "ladder", "plank of the walk", "rail of the walk", "tooth of a cog", "spoke of a cog", "cog wheel", "iron rib", "hoop of the iron ribs", "floor of the middle")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Gears", "membrane": "Girders", "cytoplasm": ("Bolt", "rings"), "sky": "Whatisitfor"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Beetle", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Owl", "element": "Space", "count": 4},
]
HIVES = []
