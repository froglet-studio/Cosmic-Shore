"""The queen's birthday parade, and somebody has come up in the middle of it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "allowedtomove"
SEED = 5644
NAME = "None of Them Is Allowed to Move"
DESCRIPTION = "The core is his head. He is a mole, and he has come up in the wrong place. There are ninety soldiers in the big hats, standing round him in a square, and all of them are looking straight to the front. They are not allowed to do anything else. He cannot see a thing, but he can hear that it has gone very quiet, and he has said sorry, and then he has said is anybody there. The band has come to the end of the page. A horse looked down, and has pretended that it did not. The queen has a very small smile that she has been keeping for sixty years, and she has just used it, and her dog has gone all the way across the gravel, by itself, and put its nose against his nose."
ORIGIN = {
    "maker": "his head",
    "today": "which has come up in the wrong place",
    "needs": "a mole with round dark glasses and a pink nose whose head is the core, two great digging hands, a ring of thrown up earth, a queen with a crown and a handbag, a guardsman in a tall hat who looks straight in front of him, a small dog, ninety soldiers in three rows in tall hats, a palace with windows and a flag, and gravel",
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


def mole(w):
    w.part = "dark glasses"; [disc(w, 0.30 * e, 0.20, ((78, 22, GOLD), (50, 34, W.BLUE), (20, 24, W.BLUE)), 512) for e in (-1, 1)]; lay(w, [(-0.10, 0.23), (0, 0.26), (0.10, 0.23)], 21, GOLD, 522); [lay(w, [(e * (0.47 + 0.10 * t), 0.23 + 0.02 * t) for t in range(5)], 20, GOLD, 516) for e in (-1, 1)]
    w.part = "nose of the mole"; [w.ring(np.array([0, -40.0 + 4 * m, 508 + 27 * m]), Z, 128 - 21 * m, 25, 24, 27 - 4 * m, RUBY if m > 2 else JADE) for m in range(5)]; w.ring(np.array([0, -22.0, 646]), Z, 24, 26, 26, 8, RUBY); w.part = "whisker"; [w.rod([np.array([92.0 * e, -46 - 20 * i, 575]), np.array([180.0 * e, -34 - 34 * i, 590]), np.array([262.0 * e, -48 - 46 * i, 580])], 8, 8, 44, W.BLUE, normal=Z) for e in (-1, 1) for i in range(3)]
    w.part = "mouth of the mole"; lay(w, [(0.20 * t, -0.42 + 0.06 * t * t) for t in np.linspace(-1, 1, 8)], 23, RUBY, 512); w.part = "eyebrow of the mole"; [lay(w, [(e * (0.18 + 0.075 * t), 0.44 + 0.05 * math.sin(0.2 + t * 0.7)) for t in range(5)], 25, W.BLUE, 514) for e in (-1, 1)]
    w.part = "mole"; shell(w, lambda d: JADE, 23, 484.0, 68); w.part = "digging hand"
    for e in (-1, 1): c = np.array([575.0 * e, -215, 300.0]); n = W.unit(np.array([0.1 * e, 0.45, 0.9])); v = W.unit(UP - n * n[1]); z = np.cross(v, n); [w.ring(c, n, r2, 30, b, k, RUBY) for r2, b, k in ((66, 30, 13), (32, 30, 7))]; [w.rod([c + (v * math.cos(a) + z * math.sin(a)) * 88, c + (v * math.cos(a) + z * math.sin(a)) * 132 + n * 14], 28, 24, 40, RUBY, normal=n) for a in (-0.95, -0.47, 0, 0.47, 0.95)]; w.part = "claw"; [w.rod([c + (v * math.cos(a) + z * math.sin(a)) * 144 + n * 18, c + (v * math.cos(a) + z * math.sin(a)) * 186 + n * 30], 15, 13, 40, W.BLUE, normal=n) for a in (-0.95, -0.47, 0, 0.47, 0.95)]; w.part = "digging hand"
    w.part = "earth"; r = np.random.default_rng(8)
    for q in range(150): a = r.uniform(0, 2 * math.pi); t = r.uniform(0, 1); R = 420 + 230 * t; y = -330 - 215 * t ** 0.8 - 10 * r.uniform(0, 1); c = np.array([R * math.cos(a), y, R * math.sin(a)]); n = W.unit(np.array([math.cos(a), 0.9, math.sin(a)]) + r.normal(0, 0.35, 3)); (w.plate(c, n, W.unit(r.normal(0, 1, 3)), (62, 26, 52), (GOLD, RUBY, GOLD, JADE)[q % 4]) if np.linalg.norm(c) > 540 else None)


def guard(w, c, f, k, nm, small=True):
    f = W.unit(np.array([f[0], 0, f[2]], float)); s = np.cross(UP, f); w.part = "tall hat"; [w.ring(c + UP * (26 + 21 * m) * k, UP, (30, 35, 35, 26)[m] * k, 20 * k, 13, 9, JADE) for m in range(4)]; w.part = "face of a soldier"; w.ring(c, UP, 21 * k, 28 * k, 12, 8, W.BLUE); w.part = nm; [w.ring(c - UP * (34 + 29 * m) * k, UP, (33, 32)[m] * k, 27 * k, 13, 9, RUBY) for m in range(2)]; w.part = "belt"; w.ring(c - UP * 86 * k, UP, 32 * k, 11 * k, 12, 8, GOLD)


def court(w):
    k = 1.4; h = np.array([355.0, -190.0, 660.0]); f, s, u = look(w, h, (-0.46, 0.18, 0.87), k, W.BLUE, JADE, "o"); w.part = "hair of the queen"; [orb(w, h + (s * 58 * e + u * (34 - 34 * i) - f * 14) * k, 34, 13, JADE, 12) for e in (-1, 1) for i in range(2)]; w.part = "crown"; w.ring(h + u * 62 * k, u, 52 * k, 28, 15, 17, GOLD); [w.plate(h + u * 88 * k + (f * math.cos(a) + s * math.sin(a)) * 53 * k, f * math.cos(a) + s * math.sin(a), u, (17, 12, 38), GOLD if q % 2 else RUBY) for q, a in enumerate(2 * math.pi * np.arange(10) / 10)]; orb(w, h + u * 104 * k, 20, 10, RUBY, 11)
    w.part = "queen"; coat(w, h, k, 8, GOLD, (42, 58, 66, 74, 86, 98, 108, 112), W.BLUE); g = arm(w, h, s, -1, f, k, (106, -120, 26), (66, -150, 96), GOLD); arm(w, h, s, 1, f, k, (106, -124, 10), (112, -210, 30), GOLD); w.part = "handbag"; c = g - UP * 74 + f * 10; [w.plate(c + f * 17 * i, f, UP, (76, 13, 92), RUBY) for i in (-1, 1)]; w.ring(c + UP * 56, f, 28, 11, 10, 10, RUBY); w.plate(c + f * 27 + UP * 22, f, s, (15, 9, 23), W.BLUE)
    h = np.array([-355.0, -215.0, 660.0]); f, s, u = look(w, h, (0.30, 0.10, 0.95), k, W.BLUE, JADE, "o"); w.part = "tall hat of the guardsman"; [w.ring(h + u * (52 + 23 * m) * k, u, (56, 62, 64, 62, 54, 36)[m] * k, 31, 21, (17, 19, 19, 19, 17, 12)[m], JADE) for m in range(6)]; w.part = "chin strap"; [w.rod([h + s * 60 * e * k + u * 34 * k + f * 20, h + s * 56 * e * k - u * 16 * k + f * 34, h + s * 24 * e * k - u * 58 * k + f * 48], 10, 10, 36, GOLD, normal=f) for e in (-1, 1)]
    w.part = "guardsman"; coat(w, h, k, 7, RUBY, (46, 70, 74, 74, 76, 80, 84), GOLD); [arm(w, h, s, e, f, k, (106, -124, 10), (104, -214, 16), RUBY) for e in (-1, 1)]
    h = np.array([75.0, -425.0, 745.0]); f = W.unit(np.array([-0.30, 0.75, -0.45])); f2 = W.unit(np.array([0.1, 0.35, 0.93])); s = W.unit(np.cross(UP, f2)); w.part = "ear of the dog"; [w.rod([h + s * 46 * e + UP * 34, h + s * 68 * e + UP * 88], 34, 14, 36, GOLD, normal=f2) for e in (-1, 1)]; w.part = "eye of the dog"; [w.plate(h + f2 * 52 + s * 20 * e + UP * 12, f2, UP, (15, 13, 17), RUBY) for e in (-1, 1)]; [w.ring(h + f2 * (52 + 16 * m) - UP * 14, f2, 22 - 6 * m, 16, 12, 9 - m, W.BLUE if m == 0 else RUBY) for m in range(2)]; w.part = "small dog"; orb(w, h, 48, 24, GOLD, 12); [w.ring(h - UP * (62 + 24 * m) - f2 * 14 * m, UP, 46 + 4 * m, 22, 16, 13, W.BLUE if m == 0 else GOLD) for m in range(3)]


def parade(w):
    for m, (R, y, n) in enumerate(((720.0, -330.0, 27), (815.0, -240.0, 31), (890.0, -140.0, 32))):
        for q, p, i in back(R, n, 0.93, 2.07): guard(w, p + UP * y, Z, 1.0, "soldier")
    w.part = "step"; [[w.plate(p + UP * (y - 98), UP, np.cross(UP, i), (84, 14, 3.58 * R / 30 - 4), W.BLUE) for q, p, i in back(R, 30, 0.93, 2.07)] for R, y in ((720.0, -330.0), (815.0, -240.0), (890.0, -140.0))]
    for q, p, n in back(925.0, 23, 0.94, 2.06):
        s = np.cross(UP, n)
        for m in range(4):
            c = p + UP * (30 + 150 * m)
            if np.linalg.norm(c) > 1022: continue
            w.part = "wall of the palace"; [w.plate(c + s * 48 * e, n, UP, (26, 15, 144), W.BLUE) for e in (-1, 1)]; w.plate(c + UP * 58, n, s, (26, 15, 66), GOLD); w.part = "window of the palace"; w.plate(c - UP * 10, n, UP, (62, 9, 98), JADE if (q + m) % 5 else GOLD)
    w.part = "flag"; o = np.array([-500.0, 480.0, -330.0]); [(w.rod([o, o + UP * 300], 11, 11, 60, GOLD, normal=Z), [w.plate(o + UP * (268 - 32 * j) + X * (26 + 40 * i), W.unit(Z + X * 0.3 * (-1) ** i), X, (30, 9, 38), (RUBY, W.BLUE, JADE)[j]) for i in range(4) for j in range(3)])]
    w.part = "gravel"; ground(w, lambda m, q: (GOLD, W.BLUE, JADE)[(q + m) % 3] if m > 3 else RUBY)


def build(w):
    mole(w)
    court(w)
    parade(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "dark glasses", "nose of the mole", "whisker", "mouth of the mole", "eyebrow of the mole", "mole", "digging hand", "claw", "crown", "hair of the queen", "handbag", "queen", "tall hat of the guardsman", "chin strap", "guardsman", "eye of the dog", "ear of the dog", "small dog", "earth", "tall hat", "face of a soldier", "soldier", "belt", "step", "window of the palace", "wall of the palace", "flag", "gravel")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Band", "membrane": "Suits", "cytoplasm": ("Newarrival", "rays"), "sky": "Itwilltakethetuba"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Goose", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
