"""The right hand pocket of a very large coat, last worn on a Wednesday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import arc, Big, ball, box, eye, floor, limb, loose, near_line, picture, seen, stare, turned, angle, choose, hull, line, Big, near_line

KEY = "inhispocket"
SEED = 5614
NAME = "It Has Been in There a While"
DESCRIPTION = "The core is a mint. It was wrapped when it went in, and it was definitely white, and nobody can say with any confidence what it is now. Most of the pocket has stuck to it. There is lint in here the size of sheep, and there is a key that does not fit anything, a comb with four teeth left, and a coin with a hole worn through the middle, from him turning it over and over whenever he is waiting for a bus. There is also somebody who fell in on Friday, and she would like it known that she has already tried shouting. The moth says that she will get used to it. The moth has got the lease. And now it has gone dark at the top, and here come four fingers and a thumb, feeling about for something to suck, and all three of them are looking at the mint."
ORIGIN = {
    "maker": "the person who fell in",
    "today": "who has already tried shouting",
    "needs": "a huge striped mint with fluff and a bus ticket stuck to it and its wrapper twisted open at both ends, a person who fell in with her hands on her hips, a moth in spectacles, a hand in a glove with a hole in it coming in at the top, a key, a comb, a coin with a hole, three sheep of lint, tweed walls with stitching and a floor of folded cloth",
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


def mint(w):
    w.part = "bus ticket"; o = F(-0.36, 0.42); s = W.unit(np.cross(UP, o)); u = W.unit(np.cross(o, s) + s * 0.35); s = np.cross(u, o)
    w.plate(o * 512, o, u, (108, 9, 190), W.BLUE); write_(w, "42", o * 522 + u * 46, o, u, 7.5, 9, RUBY)
    for q in range(4): w.plate(o * 522 - u * (10 + 20 * q), o, s, (8, 9, 74 - 12 * (q % 2)), JADE)
    w.part = "stripe of the mint"
    def stripe(d):
        a = math.atan2(d[1], d[0]); r = math.acos(max(-1.0, min(1.0, d[2]))); return GOLD if (a + 1.5 * r) / (2 * math.pi) * 5 % 1 < 0.5 else W.BLUE
    for d in W.fibonacci(1250):
        o = W.unit(d - Z * d[2] + X * 1e-3); w.plate(d * 486, d, W.unit(o - d * (o @ d) + np.cross(d, o) * -0.75), (44, 14, 52), stripe(d))
    w.part = "fluff on the mint"; r = np.random.default_rng(5)
    for q in range(17):
        x, y = r.uniform(-1.0, 1.0), r.uniform(-0.75, 0.75)
        if (x + 0.36) ** 2 + (y - 0.42) ** 2 < 0.08: continue
        d = F(x, y)
        for m in range(8):
            g = W.unit(d + r.normal(0, 0.55, 3)); w.rod([d * 498 + g * 8, d * 498 + g * 42, d * 498 + W.unit(g + r.normal(0, 0.4, 3)) * 74], 6, 6, 34, (JADE, RUBY)[q % 2], normal=np.cross(g, UP))
    w.part = "wrapper of the mint"
    for e in (-1, 1):
        w.ring(X * e * 505, X, 64, 40, 20, 14, GOLD)
        for q in range(20):
            a = 2 * math.pi * q / 20; o = UP * math.cos(a) + Z * math.sin(a)
            for m in range(4): w.plate(X * e * (545 + 44 * m) + o * (58 + 46 * m), W.unit(np.cross(X * e + o, np.cross(X, o))), W.unit(X * e + o), (17 + 13 * m, 11, 56), RUBY if (q + m) % 2 else JADE)


def company(w):
    h = np.array([345.0, -170.0, 640.0]); f, s, u = look(w, h, (-0.30, 0.10, 0.95), 1.3, GOLD, JADE, "flat"); w.part = "hair of the person"
    w.ring(h + u * 32 - f * 12, u, 56, 38, 17, 15, RUBY); w.ring(h + u * 64 - f * 12, u, 32, 22, 26, 11, RUBY)
    for e in (-1, 1):
        for m in range(4): w.ring(h + s * (62 + 7 * m) * e - u * (6 + 32 * m) - f * 8, u, 15, 27, 10, 8, RUBY)
    w.part = "person who fell in"; coat(w, h, 1.3, 9, W.BLUE, (42, 62, 66, 62, 58, 66, 78, 90, 98), JADE)
    for e in (-1, 1): arm(w, h, s, e, f, 1.3, (128, -130, 10), (72, -178, 44), W.BLUE)
    h = np.array([-345.0, -190.0, 640.0]); f, s, u = look(w, h, (0.30, 0.14, 0.94), 1.35, W.BLUE, GOLD, "smile", False); w.part = "spectacles of the moth"
    for e in (-1, 1): w.ring(h + (f * 54 + s * 21 * e + u * 9) * 1.35, f, 34, 12, 8, 14, RUBY)
    w.plate(h + (f * 56 + u * 10) * 1.35, f, s, (9, 11, 16), RUBY); w.part = "feeler of the moth"
    for e in (-1, 1):
        P = [h + u * (50 + 40 * t) + s * e * (20 + 26 * t * t) + f * 20 * t for t in np.linspace(0, 1.7, 8)]; w.rod(P, 9, 9, 30, GOLD, normal=f)
        for p in P[2:]: w.plate(p + u * 15, f, W.unit(u + s * 0.3 * e), (6, 7, 26), GOLD); w.plate(p - u * 15, f, W.unit(u + s * 0.3 * e), (6, 7, 26), GOLD)
    w.part = "wing of the moth"
    for e in (-1, 1):
        for q in range(7):
            a = -0.9 + 0.27 * q; o = W.unit(s * e * math.cos(a) + UP * math.sin(a) - f * 0.55)
            for m in range(3): w.plate(h - UP * 120 + o * (110 + 58 * m), f, o, (28 + 14 * m, 12, 54), (JADE, RUBY, GOLD)[m] if q % 3 else W.BLUE)
    w.part = "moth"; coat(w, h, 1.35, 7, W.BLUE, (50, 62, 60, 56, 50, 44, 36), GOLD)


def pocket(w):
    w.part = "finger of the glove"
    for q, (x, l, z) in enumerate(((-330.0, 215, -200), (-120.0, 300, -140), (95.0, 320, -140), (300.0, 250, -200), (560.0, 190, -40))):
        k = np.array([x, 850.0, z - 110.0]); d = W.unit(np.array([0.08 - x / 2600, -1.0, 0.20])); n = int(l / 40); bare = q == 1
        for m in range(n):
            c = k + d * 42 * m; t = GOLD if bare and m >= n - 2 else RUBY
            if np.linalg.norm(c) + 60 < 1075: w.ring(c, d, 56 if t == RUBY else 46, 39, 20, 13, W.BLUE if bare and m == n - 3 else t)
        for r in (44, 20): w.ring(k + d * (42 * n - 6) , d, r - (8 if bare else 0), 20, 22, 9, GOLD if bare else RUBY)
    w.part = "coin with a hole"; c = np.array([700.0, -330.0, 60.0]); n = W.unit(np.array([-0.5, 0.1, 0.9]))
    for r, t in ((150, GOLD), (118, W.BLUE), (86, GOLD), (54, GOLD)): w.ring(c, n, r, 24 if r == 150 else 16, 29, max(10, int(r / 6)), t)
    w.part = "key that fits nothing"; c = np.array([-700.0, -300.0, 60.0]); g = W.unit(UP + X * 0.25); n = W.unit(np.array([0.5, 0, 0.86])); g = W.unit(g - n * (g @ n)); s = np.cross(n, g)
    for r in (78, 56): w.ring(c + g * 250, n, r, 24, 20, 18, JADE)
    w.rod([c - g * 210, c + g * 165], 34, 28, 58, JADE, normal=n)
    for m, l in enumerate((100, 70, 100)): w.plate(c - g * (200 - 52 * m) - s * l * 0.6, n, s, (34, 24, l), JADE)
    w.part = "comb"; c = np.array([-420.0, -60.0, -680.0]); g = W.unit(np.array([0.9, 0.4, 0.1])); n = W.unit(-c); g = W.unit(g - n * (g @ n)); s = np.cross(n, g); w.rod([c - g * 210, c + g * 210], 56, 20, 60, GOLD, normal=n)
    for m in (0, 1, 4, 9, 13, 14, 15): w.plate(c + g * (-195 + 26 * m) - s * (75 if m in (0, 4, 14, 15) else 40), n, s, (13, 14, 92 if m in (0, 4, 14, 15) else 22), GOLD)
    for x, z, k in ((610.0, 330.0, 1.0), (-610.0, 350.0, 0.95), (330.0, -720.0, 1.4), (-30.0, -820.0, 1.2)):
        w.part = "sheep of lint"; c = np.array([x, GROUND + 100 * k, z]); d = W.unit(np.array([-x * 0.4, 60, 700])); s = W.unit(np.cross(UP, d)); hd = c + d * 78 * k + UP * 40 * k
        for e in (-1, 1): w.ring(hd + d * 26 * k + s * 12 * e * k + UP * 8 * k, d, 8 * k, 9, 7 * k, 7, W.BLUE); w.plate(hd + s * 34 * e * k + UP * 12 * k, d, W.unit(s * e - UP * 0.4), (14 * k, 10, 28 * k), RUBY); w.rod([c + s * 34 * e * k + d * 24 * k - UP * 50 * k, c + s * 34 * e * k + d * 24 * k - UP * 92 * k], 13 * k, 13 * k, 40 * k, RUBY, normal=d)
        orb(w, hd, 25 * k, 10, RUBY, 9); r = np.random.default_rng(int(z) + 2000)
        for v in W.fibonacci(46): w.plate(c + v * 66 * k, W.unit(v + r.normal(0, 0.35, 3)), W.unit(np.cross(v, r.normal(0, 1, 3))), (28 * k, 15, 30 * k), W.BLUE)
    w.part = "stitching of the pocket"
    for q, p, n in back(880.0, 40, 0.97, 2.03):
        for y in (-455.0, 470.0): 
            if q % 2 == 0: w.plate(p + UP * y, n, np.cross(UP, n), (15, 13, 62), GOLD)
    w.part = "tweed of the wall"
    for q, p, n in back(925.0, 46, 0.95, 2.05):
        s = np.cross(UP, n)
        for m in range(12):
            c = p + UP * (-500 + 84 * m)
            if np.linalg.norm(c) < 1040: w.plate(c, n, W.unit(UP + s * (0.75 if q % 2 else -0.75)), (42, 13, 74), JADE if (q // 2 + m) % 3 else RUBY)
    w.part = "floor of folded cloth"; ground(w, lambda m, q: JADE if m % 2 else RUBY)


def build(w):
    mint(w)
    company(w)
    pocket(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "bus ticket", "stripe of the mint", "fluff on the mint", "wrapper of the mint", "hair of the person", "person who fell in", "spectacles of the moth", "feeler of the moth", "wing of the moth", "moth", "finger of the glove", "coin with a hole", "key that fits nothing", "comb", "sheep of lint", "stitching of the pocket", "tweed of the wall", "floor of folded cloth")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Rootball", "membrane": "Veins", "cytoplasm": ("Hemming", "clumps"), "sky": "Nursery"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Morel", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Mass"), ("Harvestman", "Time"), ("Firefly", "Charge"), ("Silkmoth", "Space"))]
HIVES = []
