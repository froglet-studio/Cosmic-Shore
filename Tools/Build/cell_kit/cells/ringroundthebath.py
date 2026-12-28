"""A lake on a Saturday night, with a giantess in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "ringroundthebath"
SEED = 5645
NAME = "There Will Be a Ring Round It Afterwards"
DESCRIPTION = "The core is her head. She only comes down on a Saturday, and it is the only one that is big enough. There are eleven boats out, and they have all pulled their hats down over their eyes, and nobody looks. The ferry goes round by the knee. There is a duck, and he is a real duck, and she has put him on the side twice now, and said that she is sorry. She has a very nice voice. When she sings they shut the windows, and then after a bit they open them again. At ten o'clock she gets out, and the whole of the lake goes down by a yard and a half, and there is a church there. They have just got time for a wedding."
ORIGIN = {
    "maker": "her head",
    "today": "which is all that anybody has ever seen",
    "needs": "a giantess in a bath cap with curls and pink cheeks whose head is the core, her two knees like islands, an arm with a long brush, a ring of foam and bubbles, a fisherman in a boat with his hat over his eyes, a cross duck, five more boats, a ferry with a funnel, pine trees and hills round the shore and the water of the lake",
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


LAKE = -395.0


def lady(w):
    w.part = "eye of the giantess"
    for e in (-1, 1): disc(w, 0.29 * e, 0.09, ((54, 25, W.BLUE), (31, 21, W.BLUE), (12, 24, RUBY)), 510); w.part = "eyelash"; [w.plate(F(0.29 * e + 0.15 * math.sin(a), 0.09 + 0.15 * math.cos(a)) * 522, F(0.29 * e, 0.09), W.unit(UP * math.cos(a) + X * math.sin(a)), (12, 13, 40), RUBY) for a in (-0.75, -0.35, 0.05, 0.45, 0.85)]; w.part = "eye of the giantess"
    w.part = "eyebrow of the giantess"; [lay(w, [(e * (0.14 + 0.075 * t), 0.36 + 0.035 * math.sin(t * 0.8)) for t in range(5)], 20, RUBY, 512) for e in (-1, 1)]; w.part = "cheek of the giantess"; [disc(w, 0.50 * e, -0.16, ((60, 26, RUBY), (32, 26, RUBY), (10, 17, RUBY)), 508) for e in (-1, 1)]
    w.part = "nose of the giantess"; d = F(0, -0.04); [w.ring(d * (515 + 17 * m), d, 34 - 8 * m, 24, 22, 10 - m, GOLD) for m in range(2)]; w.part = "mouth of the giantess"; d = F(0, -0.32); w.ring(d * 512, d, 54, 24, 26, 14, RUBY); w.ring(d * 508, d, 24, 14, 26, 8, W.BLUE)
    w.part = "curl"; [w.ring(F(x, y) * 548, F(x, y), 38, 26, 22, 12, JADE) for x, y in ((-0.62, 0.42), (-0.40, 0.52), (-0.16, 0.57), (0.10, 0.57), (0.34, 0.54), (0.58, 0.44), (0.80, 0.20), (-0.82, 0.20), (0.88, -0.06), (-0.88, -0.06))]
    w.part = "bath cap"; [w.ring(UP * (330 + 40 * m), UP, (438, 470, 470, 440, 390, 310)[m], 37, 28, (48, 50, 50, 48, 42, 35)[m], (W.BLUE, JADE)[m % 2] if m else RUBY) for m in range(6)]; [w.ring(UP * (562 + 10 * m), UP, 240 - 76 * m, 19, 72, 24 - 7 * m, W.BLUE if m % 2 else JADE) for m in range(3)]; [w.plate(np.array([math.cos(a), 0, math.sin(a)]) * (470 + 14 * (-1) ** q) + UP * 306, W.unit(UP * 0.4 + np.array([math.cos(a), 0, math.sin(a)])), UP, (54, 12, 44), RUBY if q % 2 else GOLD) for q, a in enumerate(2 * math.pi * np.arange(48) / 48)]
    w.part = "giantess"; shell(w, lambda d: None if d[1] > 0.72 else GOLD, 23, 484.0, 68)


def rest(w):
    w.part = "knee"
    for e in (-1, 1): c = np.array([655.0 * e, LAKE, 180.0]); [w.ring(c + UP * (24 + 44 * m), UP, (150, 146, 134, 112, 78, 34)[m], 43, 19, (30, 29, 27, 23, 16, 8)[m], GOLD if m != 2 or e < 0 else RUBY) for m in range(6)]
    w.part = "arm with the brush"; P = [np.array(p) for p in ((-560.0, LAKE + 20, -160.0), (-700.0, -120.0, -190.0), (-740.0, 130.0, -150.0), (-650.0, 330.0, -90.0))]; [[w.ring(a + (b - a) * (m + 0.5) / 5, W.unit(b - a), 60 - 5 * i, np.linalg.norm(b - a) / 5 - 3, 18, 13, GOLD) for m in range(5)] for i, (a, b) in enumerate(zip(P, P[1:]))]; w.part = "long brush"; d = W.unit(np.array([0.55, 0.62, 0.1])); o = P[-1] + np.array([10.0, 40, 0]); w.rod([o - d * 130, o + d * 190], 26, 20, 54, RUBY, normal=Z); [w.plate(o + d * (205 + 24 * i) + np.cross(Z, d) * 22 * (1 if j else -1), Z, np.cross(Z, d), (20, 52, 34), W.BLUE if j else RUBY) for i in range(5) for j in (0, 1)]
    r = np.random.default_rng(11); w.part = "bubble"
    for q in range(58): a = 2 * math.pi * q / 58 * 2.0 + 0.1 * r.uniform(-1, 1); R = (560, 640)[q % 2] + 18 * r.uniform(-1, 1); k = r.uniform(24, 50); c = np.array([R * math.cos(a), LAKE + 6 + k * 0.6, R * math.sin(a)]); [w.ring(c, n, k, 9, 9, int(k / 4), W.BLUE if q % 3 else JADE) for n in (W.unit(np.array([math.cos(a), 0.3, math.sin(a)])),)]; w.ring(c, UP, k * 0.98, 9, 8, int(k / 5), W.BLUE)
    for q in range(16): c = np.array([r.uniform(-640, 640), r.uniform(330, 640), r.uniform(60, 330)]); k = r.uniform(20, 42); (w.ring(c, Z, k, 8, 8, 12, (W.BLUE, JADE)[q % 2]) if abs(c[0]) > 380 else None)


def boat(w, c, f, k, t, nm="boat"):
    f = W.unit(f); s = np.cross(UP, f); w.part = nm
    for j in range(3):
        for i in range(-4, 5): b = (34 + 13 * j) * math.cos(i / 4.6 * 1.45) ** 0.6; [w.plate(c + (f * 25 * i * (1 + 0.1 * j) + s * b * e + UP * (4 + 19 * j)) * k, W.unit(s * e - UP * 0.35 + f * 0.16 * i * 0.5), f, (18 * k, 11, 25 * k), t if j != 2 else GOLD if t != GOLD else RUBY) for e in (-1, 1)]
    [w.plate(c + (f * 25 * i + UP * 4) * k, UP, f, (44 * k, 10, 23 * k), t) for i in range(-3, 4)]


def shore(w):
    c = np.array([365.0, LAKE - 30, 660.0]); boat(w, c, np.array([-0.55, 0, 0.83]), 2.5, JADE, "boat of the fisherman"); k = 1.35; h = np.array([355.0, -175.0, 655.0]); f, s, u = look(w, h, (-0.40, 0.12, 0.90), k, GOLD, JADE, "o"); w.part = "hat over his eyes"; w.ring(h + u * 10 * k, W.unit(u + f * 0.25), 70 * k, 13, 40, 19, RUBY); [w.ring(h + u * (28 + 23 * m) * k, u, (54, 51, 44)[m] * k, 29, 17, 16, W.BLUE if m == 0 else RUBY) for m in range(3)]; w.plate(h + u * 88 * k, u, s, (72, 11, 72), RUBY)
    w.part = "fisherman"; coat(w, h, k, 4, W.BLUE, (44, 62, 70, 76), JADE); g = arm(w, h, s, -1, f, k, (106, -110, 30), (72, -110, 104), W.BLUE); arm(w, h, s, 1, f, k, (106, -110, 30), (72, -120, 100), W.BLUE); w.part = "fishing rod"; e_ = W.unit(np.array([-0.45, 0.75, 0.05])); w.rod([g - e_ * 50, g + e_ * 90, g + e_ * 230 + X * -18], 11, 11, 50, GOLD, normal=f)
    h = np.array([-352.0, -165.0, 660.0]); f = W.unit(np.array([0.36, 0.12, 0.92])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); w.part = "eye of the duck"; [w.ring(h + f * 74 + s * 36 * e + u * 26, f, 23, 16, 16, 11, W.BLUE) for e in (-1, 1)]; [w.plate(h + f * 80 + s * 34 * e + u * 25, f, u, (15, 13, 17), RUBY) for e in (-1, 1)]; [w.plate(h + f * 78 + s * 36 * e + u * 58, f, W.unit(s - u * 0.5 * e), (13, 14, 48), W.BLUE) for e in (-1, 1)]
    w.part = "bill of the duck"; [w.plate(h + f * (84 + 22 * m) - u * (12 + 3 * m), W.unit(u + f * 0.2), s, (24, 19, 62 + 14 * m), GOLD) for m in range(4)]; [w.plate(h + f * (84 + 22 * m) - u * (36 + 5 * m), u, s, (22, 13, 56 + 10 * m), RUBY) for m in range(2)]; w.part = "duck"; orb(w, h, 74, 38, JADE, 13); w.ring(h - UP * 80, UP, 64, 19, 18, 14, W.BLUE)
    for m in range(6): c = h - UP * (108 + 30 * m) - np.array([f[0], 0, f[2]]) * 22 * m; w.ring(c, UP, (74, 108, 134, 146, 140, 116)[m], 27, 24, (15, 21, 25, 27, 26, 21)[m], (JADE, RUBY, W.BLUE, W.BLUE, JADE, W.BLUE)[m])
    w.part = "wing of the duck"; [[w.rod([h + s * e * 150 - UP * (170 + 34 * i) + f * 50, h + s * e * 176 - UP * (160 + 34 * i) - f * 50, h + s * e * 158 - UP * (128 + 30 * i) - f * 160], 30, 15, 50, GOLD if i % 2 else JADE, normal=s) for i in range(3)] for e in (-1, 1)]
    for q, (x, z, t) in enumerate(((560.0, 470.0, RUBY), (-590.0, 440.0, W.BLUE), (840.0, 120.0, GOLD), (-850.0, 60.0, RUBY), (760.0, -330.0, W.BLUE))):
        c = np.array([x, LAKE + 6, z]); boat(w, c, np.array([1.0, 0, 0.3 * (-1) ** q]), 0.95, t, "small boat"); w.part = "man who is not looking"; [w.ring(c + UP * (38 + 25 * m), UP, (23, 21)[m], 23, 11, 8, (JADE, GOLD)[m]) for m in range(2)]; w.ring(c + UP * 82, UP, 40, 10, 22, 10, RUBY if t != RUBY else W.BLUE); w.ring(c + UP * 98, UP, 23, 22, 12, 8, RUBY if t != RUBY else W.BLUE)
    c = np.array([-760.0, LAKE + 8, -330.0]); boat(w, c, X, 1.6, GOLD, "ferry"); [w.plate(c + UP * (92 + 40 * m) + X * 44 * i + Z * 20, Z, UP, (42, 40, 37), W.BLUE if (i + m) % 2 else RUBY) for m in range(2) for i in range(-2 + m, 3 - m)]; [w.ring(c + UP * (176 + 28 * m), UP, 21, 26, 11, 8, RUBY if m % 2 else GOLD) for m in range(4)]
    for q, p, n in back(925.0, 29, 0.86, 2.14):
        H = 3 + (q * 5) % 4; w.part = "pine tree"; o = p + UP * (LAKE + 26 + 50 * abs(math.sin(q * 0.8))); [w.ring(o + UP * (44 + 46 * m), UP, (64 - 50 * m / H), 40, 22, max(6, int(15 - 9 * m / H)), JADE if (q + m) % 3 else W.BLUE) for m in range(H + 1)]; w.part = "hill of the shore"; [w.plate(p + UP * (LAKE - 14 + 36 * j), n, np.cross(UP, n), (34, 20, 190), GOLD if j % 2 else RUBY) for j in range(1 + int(1.4 * abs(math.sin(q * 0.8))))]
    w.part = "water of the lake"
    for m in range(6):
        R = 505 + 82 * m; n = int(2 * math.pi * R / 104)
        for q in range(n): a = 2 * math.pi * (q + 0.5 * (m % 2)) / n; p = np.array([R * math.cos(a), LAKE - 10 + 7 * math.sin(4 * a + m), R * math.sin(a)]); (w.plate(p, UP, np.array([-math.sin(a), 0, math.cos(a)]), (75, 12, 98), (W.BLUE, JADE, W.BLUE, RUBY)[(m + q // 3) % 4]) if np.linalg.norm(p) < 1035 else None)


def build(w):
    lady(w)
    rest(w)
    shore(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the giantess", "eyelash", "eyebrow of the giantess", "nose of the giantess", "mouth of the giantess", "cheek of the giantess", "curl", "bath cap", "giantess", "knee", "arm with the brush", "long brush", "hat over his eyes", "fisherman", "fishing rod", "boat of the fisherman", "eye of the duck", "bill of the duck", "duck", "wing of the duck", "small boat", "man who is not looking", "ferry", "bubble", "pine tree", "hill of the shore", "water of the lake")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Swimmingbaths", "cytoplasm": ("Quietafternoon", "clumps"), "sky": "Fjord"}
FLORA = [
    {"species": "Lavender", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.46},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Otter", "element": "Time", "count": 3},
    {"species": "Pike", "element": "Charge", "count": 4},
    {"species": "Egret", "element": "Space", "count": 4},
]
HIVES = []
