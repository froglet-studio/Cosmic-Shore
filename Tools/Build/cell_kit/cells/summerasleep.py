"""The cave in the hill where the seasons are kept when they are not wanted."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "summerasleep"
SEED = 5715
NAME = "Nobody Likes to Be the One Who Wakes Summer"
DESCRIPTION = "The core is the sun, turned down low, with a dust sheet over it. It belongs to Summer, who is asleep in a deck chair with a hat over the face and has been since September. You do not wake Summer. They sent somebody in to do it once, in March, and there was a drought. Autumn never sits down. Autumn has a rake, and rakes all four corners, and the others have asked if it could stop. Winter's door is the one with the rug along the bottom. It is kept shut, and there is a light on under it, and somebody in there is humming. Spring's door is open. Spring got out in the middle of February, with no coat on, and there is grass all down the passage, and they have all agreed that it was not anybody's turn to be watching."
ORIGIN = {
    "maker": "the sun",
    "today": "that is turned down low",
    "needs": "a great round sun with short rays, a sheet hanging over the top of it in folds, a striped deck chair with somebody lying in it under a wide hat, a parasol, heaps of leaves and leaves in the air, somebody with a rake seen from behind, a tall door with long icicles and a rug along the bottom, an open door with flowers and grass running out of it, a round window of warm rock, tree roots in the roof",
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


def sun(w):
    w.part = "dust sheet"
    for i in range(30):
        a = 2 * math.pi * i / 30; L = 0.98 + 0.20 * math.sin(3 * a) + 0.10 * math.sin(7 * a); th = np.linspace(0.10, L, 9); w.rod([np.array([math.sin(t) * math.sin(a), math.cos(t), math.sin(t) * math.cos(a)]) * (522 + (14 if i % 2 else 0) + 8 * t) for t in th], 40 if i % 2 else 52, 18, 62, W.BLUE, normal=np.array([math.sin(a), 0.6, math.cos(a)]))
    w.part = "ray of the sun"
    for p in W.fibonacci(64):
        if p[1] > 0.30: continue
        [w.ring(p * (512 + 34 * m), p, 30 - 9 * m, 33, 20, 8 - m, GOLD) for m in range(3)]
    w.part = "sun"; shell(w, lambda d: GOLD, 27, 480.0, 58)


def summer(w):
    g = W.unit(np.array([-0.30, 0, 0.95])); s = W.unit(np.cross(UP, g)); o = np.array([355.0, GROUND + 20, 690.0]); h = W.unit(np.array([0.95, 0, 0.30])); s = W.unit(np.cross(UP, h)); w.part = "deck chair"
    Q = [o - h * 150 + UP * 96, o - h * 60 + UP * 66, o + h * 20 + UP * 96, o + h * 90 + UP * 190, o + h * 150 + UP * 290]
    for v in (-1, 1): w.rod([o - h * 170 + s * 86 * v + UP * 6, o + h * 30 + s * 86 * v + UP * 130, o + h * 165 + s * 86 * v + UP * 310], 19, 19, 58, GOLD, normal=s); w.rod([o + h * 170 + s * 104 * v + UP * 6, o - h * 90 + s * 104 * v + UP * 150], 19, 19, 58, GOLD, normal=s)
    w.part = "cloth of the deck chair"; [w.rod([q + s * v for q in Q], 25, 12, 46, RUBY if i % 2 else W.BLUE, normal=np.cross(s, h)) for i, v in enumerate((-64, -32, 0, 32, 64))]
    w.part = "Summer"; R = [q + np.cross(h, s) * 36 for q in Q]; u = np.array([-h[0] * 0.5, 0.86, -h[2] * 0.5]); B = [Q[0] + u * 40, Q[1] + u * 44, Q[2] + u * 50, (Q[2] + Q[3]) / 2 + u * 54, Q[3] + u * 56]; [w.ring((B[i] * (1 - t) + B[i + 1] * t), W.unit(B[i + 1] - B[i]), 34 + 5 * i, 34, 18, 10, JADE) for i in range(4) for t in (0.0, 0.5)]
    w.part = "hat over the face"; c = Q[4] + u * 58 - h * 4; [w.ring(c + u * z, u, r, 27, 18, int(r / 4.4), GOLD) for z, r in ((0, 94), (4, 66), (30, 42), (52, 24))]
    w.part = "parasol"; b = o + h * 60 - s * 150 * 0 + np.array([150.0, 0, -120.0]); w.rod([b, b + UP * 430], 17, 17, 60, W.BLUE, normal=Z); [w.ring(b + UP * (470 - 34 * m), UP, 34 + 50 * m, 48, 14, 8 + 7 * m, RUBY if m % 2 else W.BLUE) for m in range(4)]


def others(w):
    walker(w, np.array([-340.0, GROUND + 16, 725.0]), np.array([0.40, 0, -0.91]), 1.5, RUBY, GOLD, GOLD, (40, 60), "Autumn"); w.part = "rake"; A, B = np.array([-215.0, -250.0, 690.0]), np.array([-110.0, GROUND + 34, 790.0]); w.rod([A, B], 17, 17, 54, GOLD, normal=X); s = W.unit(np.array([0.8, 0, -0.6])); w.rod([B - s * 74, B + s * 74], 18, 18, 38, W.BLUE, normal=UP); [w.rod([B + s * x, B + s * x - UP * 22 + np.array([0.4, 0, 0.6]) * 34], 9, 9, 34, W.BLUE, normal=s) for x in (-60, -30, 0, 30, 60)]
    r = np.random.default_rng(3); w.part = "leaf in a heap"
    for cx, cz, R, H in ((-560.0, 420.0, 150, 130), (120.0, 850.0, 90, 50), (-700.0, 40.0, 120, 100)):
        for i in range(70): a, q = r.uniform(0, 6.283), math.sqrt(r.random()); p = np.array([cx + math.sin(a) * R * q, GROUND + 26 + H * (1 - q) * r.random(), cz + math.cos(a) * R * q]); w.plate(p, W.unit(r.normal(size=3) + UP), W.unit(r.normal(size=3)), (30, 11, 44), GOLD if i % 3 else RUBY)
    w.part = "leaf in the air"
    for i in range(90):
        a = r.uniform(-3.1, -0.45); R = r.uniform(610, 960); y = r.uniform(-420, 420); w.plate(np.array([math.sin(a) * R, y, math.cos(a) * R]), W.unit(r.normal(size=3)), W.unit(r.normal(size=3)), (28, 10, 44), GOLD if i % 3 else RUBY)


def door(w, a, t, shut):
    o = np.array([math.sin(a), 0, math.cos(a)]); s = np.array([math.cos(a), 0, -math.sin(a)]); c = o * 900; w.part = "frame of a door"; H = [(-170, y) for y in range(-560, 40, 62)] + [(170 * math.cos(q), 40 + 150 * math.sin(q)) for q in np.linspace(math.pi, 0, 9)] + [(170, y) for y in range(-560, 40, 62)]; [w.plate(c + s * x + UP * y, o, UP if abs(x) > 160 else s, (46, 60, 56), GOLD if not shut else W.BLUE) for x, y in H]
    if shut: w.part = "door of Winter"; [w.plate(c + o * 26 + s * x + UP * y, o, UP, (52, 18, 78), JADE) for x in (-112, -56, 0, 56, 112) for y in range(-510, 130, 84) if math.hypot(x, max(0, y - 40)) < 145]; w.part = "icicle"; [[w.ring(c - o * 44 + s * x + UP * (y - 44 * m), UP, 21 - 5 * m, 41, 14, 7 - m, W.BLUE) for m in range(2 + i % 3)] for i, (x, y) in enumerate(((-150, 30), (-108, 120), (-60, 168), (-10, 180), (44, 172), (96, 134), (142, 52)))]; w.part = "rug along the bottom"; w.rod([c - o * 60 + s * x + UP * (GROUND + 38) for x in np.linspace(-165, 165, 7)], 44, 50, 46, RUBY, normal=UP)
    else:
        w.part = "door of Spring"; e = c - s * 180 - o * 20; d = W.unit(-o * 0.9 - s * 0.45); [w.plate(e + d * z + UP * y, np.cross(d, UP), UP, (52, 18, 78), RUBY) for z in (32, 88, 144, 200, 256) for y in range(-510, 100, 84)]; r = np.random.default_rng(5)
        for i in range(64):
            t = r.random(); p = c * (1 - t) + np.array([math.sin(a - 0.9 * t) * 640, 0, math.cos(a - 0.9 * t) * 640]) * t + s * r.uniform(-120, 120); b = np.array([p[0], GROUND + 14, p[2]])
            if math.hypot(b[0], b[2]) < 330: continue
            if i % 3: w.part = "grass"; [w.rod([b + s * 9 * v, b + s * 22 * v + UP * r.uniform(50, 92)], 11, 10, 40, JADE, normal=o) for v in (-1, 0, 1)]
            else: h = r.uniform(70, 130); w.part = "stalk"; w.rod([b, b + UP * h], 10, 10, 40, JADE, normal=o); w.part = "flower"; q = b + UP * (h + 14); n = W.unit(UP + 0.5 * r.normal(size=3)); [w.plate(q + 21 * (math.cos(z) * W.unit(np.cross(n, X)) + math.sin(z) * np.cross(n, W.unit(np.cross(n, X)))), n, math.cos(z) * W.unit(np.cross(n, X)) + math.sin(z) * np.cross(n, W.unit(np.cross(n, X))), (20, 10, 28), (GOLD, RUBY, W.BLUE)[i // 3 % 3]) for z in 2 * math.pi * np.arange(5) / 5]


def cave(w):
    door(w, -1.75, JADE, True); door(w, 1.72, RUBY, False); w.part = "root in the roof"
    for i in range(16): a = 2 * math.pi * i / 16 + 0.1; L = [np.array([math.sin(a + 0.22 * math.sin(3 * t + i)) * (240 + 640 * t), 990 - 330 * t * t - 40 * math.sin(5 * t + i), math.cos(a + 0.22 * math.sin(3 * t + i)) * (240 + 640 * t)]) for t in np.linspace(0, 1, 10)]; w.rod([p for p in L if np.linalg.norm(p) < 1115], 40, 40, 70, GOLD if i % 2 else W.BLUE, normal=UP)
    w.part = "warm rock"
    for i, p in enumerate(W.fibonacci(620)):
        if p[1] < -0.45 or p[2] > 0.60 or p[1] > 0.80: continue
        w.plate(p * (1066 + 20 * math.sin(i * 1.9)), W.unit(p + 0.22 * np.array([math.sin(i * 1.1), math.cos(i * 2.3), math.sin(i * 0.7)])), W.unit(np.cross(p, UP)), (90, 30, 106), JADE if p[0] > 0.35 else W.BLUE if p[0] < -0.45 else RUBY)
    w.part = "floor of the cave"; ground(w, lambda m, q: RUBY if (m + q) % 2 else W.BLUE if m % 2 else JADE)


def build(w):
    sun(w)
    summer(w)
    others(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "dust sheet", "ray of the sun", "sun", "hat over the face", "Summer", "cloth of the deck chair", "deck chair", "parasol", "head of a Autumn", "hat of a Autumn", "Autumn", "leg of a Autumn", "arm of a Autumn", "rake", "icicle", "rug along the bottom", "door of Winter", "door of Spring", "frame of a door", "flower", "stalk", "grass", "leaf in a heap", "leaf in the air", "root in the roof", "warm rock", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Posy", "membrane": "Autumn", "cytoplasm": ("Leaf", "rings"), "sky": "Windowopen"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Bee", "element": "Mass", "count": 4},
    {"species": "Hedgehog", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Moth", "element": "Space", "count": 4},
]
HIVES = []
