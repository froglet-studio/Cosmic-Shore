"""The bottom of a very high cave, where nobody ever goes."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, picture, line

KEY = "feetontheground"
SEED = 5680
NAME = "He Is Quite Happy Where He Is, Thank You"
DESCRIPTION = "The core is a bat who does not like heights. He found out on the first day. Everybody else goes up to the roof and lets go of the floor, and hangs there by the feet, over all that nothing, and goes to sleep. He has looked into it. He has put in for a mattress on the ground, and he wears a hard hat, and he has got a rope round his middle that is tied to a stone. His mother comes down on Sundays. She has to hold on to something, because she cannot see how he can bear to have it all on top of him. She has hung his picture up at home, and she has told the neighbours that he is in the basement. The mole who has the flat below has asked him down. He has said that it is very kind, and could the mole tell him how many steps."
ORIGIN = {
    "maker": "a bat in a hard hat",
    "today": "who is holding on to the floor",
    "needs": "a bat with great ears and shut eyes under a hard hat with a lamp, a rope tied to a stone, his mother upside down on a perch with a handbag, a mole with a tray of tea coming up through a hole, a mattress with a pillow, a hundred bats hanging a long way up, pillars of stone, a sign with an arrow, a safety rail and the cave floor",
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


def bat(w):
    w.part = "shut eye of the bat"; [[w.plate(F(0.27 * e + 0.15 * v, 0.06 + 0.055 * v * v) * 516, F(0.27 * e, 0.06), W.unit(X + UP * 0.7 * v), (22, 20, 26), W.BLUE) for v in np.linspace(-1, 1, 7)] + [w.plate(F(0.27 * e + 0.17 * v, 0.01 + 0.03 * v * v) * 518, F(0.27 * e, 0), W.unit(-UP + X * 0.7 * v), (9, 13, 30), W.BLUE) for v in (-0.9, -0.3, 0.3, 0.9)] for e in (-1, 1)]; w.part = "worried brow"; [lay(w, [(0.12 * e, 0.27), (0.26 * e, 0.25), (0.40 * e, 0.16)], 24, GOLD, 514) for e in (-1, 1)]
    w.part = "nose of the bat"; d = F(0, -0.12); w.ring(d * 520, d, 54, 28, 24, 17, GOLD); [w.plate(d * 526 + X * 20 * e, d, UP, (18, 18, 24), JADE) for e in (-1, 1)]; [w.plate(d * 522 + UP * (70 + 24 * m), d, UP, (44 - 15 * m, 18, 22), GOLD) for m in range(2)]; w.part = "mouth of the bat"; lay(w, [(-0.24, -0.34), (-0.12, -0.30), (0.0, -0.34), (0.12, -0.30), (0.24, -0.34)], 20, GOLD, 514); w.part = "fang of the bat"; [w.plate(F(0.13 * e, -0.38) * 522, F(0.13 * e, -0.38), UP, (17, 15, 36), W.BLUE) for e in (-1, 1)]
    w.part = "ear of the bat"
    for e in (-1, 1):
        for j in range(9):
            c = np.array([e * (430 + 24 * j), 250.0 + 54 * j, 60.0]); H = (118, 134, 140, 136, 126, 110, 90, 64, 34)[j]; ax = W.unit(X - UP * e * 0.35); [w.plate(c + ax * H * v, W.unit(Z + ax * 0.35 * v), W.unit(UP + X * e * 0.35), (H * 0.46, 18, 55), JADE if abs(v) > 0.5 else RUBY) for v in (-0.75, -0.25, 0.25, 0.75)]
    w.part = "hard hat"; [w.ring(UP * (400 + 42 * m), UP, (352, 318, 292, 250, 188)[m], 40 if m else 18, 26 if m else 74, (40, 38, 35, 30, 23)[m], GOLD if m != 1 else W.BLUE) for m in range(5)]; w.ring(UP * 580, UP, 90, 22, 76, 14, GOLD); w.part = "lamp of the hard hat"; c = np.array([0.0, 470.0, 345.0]); [w.ring(c + Z * 16 * m, Z, 62 - 24 * m, 22, 22, 18 - 6 * m, (JADE, W.BLUE)[m]) for m in range(2)]; w.ring(c + Z * 30, Z, 13, 12, 17, 7, GOLD)
    w.part = "bat"; shell(w, lambda d: RUBY if d[1] < -0.72 else JADE, 25, 482.0, 60)


def family(w):
    b = np.array([352.0, -60.0, 650.0]); f = W.unit(np.array([-0.36, 0.05, 0.93])); g0 = W.unit(np.array([f[0], 0, f[2]])); s = W.unit(np.cross(UP, f)); w.part = "perch"; top = b + UP * 220; w.rod([top - s * 170, top + s * 170], 24, 24, 48, GOLD, normal=UP); [w.rod([top + s * 160 * e, top + s * 160 * e + UP * 150 - g0 * 240], 11, 11, 50, GOLD, normal=X) for e in (-1, 1)]; w.part = "foot of his mother"; [[w.plate(top + s * (34 * e + 11 * v) + UP * 14, g0, UP, (9, 30, 34), JADE) for v in (-1, 0, 1)] for e in (-1, 1)]
    w.part = "his mother"; [w.ring(top - UP * (32 + 28 * m), UP, (50, 74, 88, 94, 92, 82, 64)[m], 26, 21, (13, 17, 20, 21, 21, 19, 15)[m], RUBY if m not in (3,) else GOLD) for m in range(7)]; h = top - UP * 268; w.part = "eye of his mother"; [(w.ring(h + f * 62 + s * 33 * e - UP * 14, f, 25, 16, 17, 12, W.BLUE), w.ring(h + f * 70 + s * 32 * e - UP * 14, f, 9, 14, 11, 6, JADE)) for e in (-1, 1)]; w.part = "smile of his mother"; [w.plate(h + f * 66 + s * 13 * q + UP * (32 - 2.4 * q * q), f, W.unit(s - UP * 0.3 * q), (10, 12, 14), JADE) for q in range(-2, 3)]; w.part = "his mother"; orb(w, h, 62, 30, RUBY, 14); [[w.plate(h - UP * (62 + 26 * j) + s * e * (44 + 7 * j) + s * 13 * v, f, UP, (24 - 5 * j, 14, 25), RUBY if v else JADE) for j in range(3) for v in (-1, 1)] for e in (-1, 1)]
    w.part = "wing of his mother"; [[w.plate(top - UP * (70 + 44 * j) + s * e * (112 + 12 * math.sin(j)) - g0 * 6 * j, W.unit(s * e + g0 * 0.3), UP, (74, 11, 42), JADE if j % 2 else RUBY) for j in range(5)] for e in (-1, 1)]; w.part = "handbag"; c = top - UP * 330 - s * 128 + g0 * 30; [w.plate(c + s * 33 * i - UP * 18, g0, UP, (31, 26, 52), GOLD) for i in (-1, 0, 1)]; w.rod([c - s * 40 + UP * 8, c - s * 20 + UP * 62, c + s * 20 + UP * 62, c + s * 40 + UP * 8], 9, 9, 32, W.BLUE, normal=g0)
    h = np.array([-352.0, -285.0, 680.0]); f = W.unit(np.array([0.36, 0.36, 0.86])); s = W.unit(np.cross(UP, f)); u = np.cross(f, s); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "spectacles of the mole"; [(w.ring(h + f * 68 + s * 34 * e + u * 22, f, 29, 12, 11, 13, GOLD), w.ring(h + f * 66 + s * 34 * e + u * 22, f, 12, 12, 16, 8, W.BLUE)) for e in (-1, 1)]; w.part = "nose of the mole"; [w.ring(h + f * (66 + 24 * m) - u * (18 + 2 * m), f, 36 - 7 * m, 24, 18, 12 - 2 * m, W.BLUE if m < 2 else RUBY) for m in range(3)]; w.part = "mole"; orb(w, h, 66, 31, JADE, 14); [w.ring(h - UP * (84 + 31 * m) - g0 * 6 * m, UP, (76, 98, 108, 108)[m], 28, 23, (17, 20, 22, 22)[m], RUBY if m in (1, 2) else JADE) for m in range(4)]
    w.part = "arm of the mole"; [w.rod([h - UP * 116 + s * e * 104, h - UP * 150 + s * e * 116 + g0 * 60, h - UP * 128 + s * e * 72 + g0 * 126], 32, 32, 38, JADE, normal=UP) for e in (-1, 1)]; w.part = "tray of tea"; c = h - UP * 108 + g0 * 150; [w.plate(c + s * 42 * i, UP, s, (92, 11, 40), GOLD) for i in range(-2, 3)]; [([w.ring(c + s * x + UP * (18 + 19 * m), UP, 17 + 4 * m, 18, 10, 9, W.BLUE) for m in range(2)]) for x in (-52, 52)]; [w.ring(c + UP * (18 + 19 * m), UP, (24, 29, 18)[m], 18, 13, (10, 11, 8)[m], RUBY) for m in range(3)]; w.part = "hole of the mole"; e0 = np.array([h[0], GROUND + 30, h[2] - 10]); [w.ring(e0 + UP * 22 * m, UP, 136 - 9 * m, 24, 34, 20, GOLD if m else W.BLUE) for m in range(2)]


def cave(w):
    c = np.array([0.0, GROUND + 56, 780.0]); w.part = "stone with a rope round it"; [w.ring(c + UP * (-22 + 29 * m), UP, (72, 78, 66, 38)[m], 27, 24, (17, 18, 16, 10)[m], W.BLUE) for m in range(4)]; w.part = "rope"; w.ring(c + UP * 22, UP, 108, 20, 14, 26, GOLD); w.rod([c + UP * 24 - Z * 122, np.array([0.0, -470.0, 580.0]), np.array([0.0, -470.0, 470.0])], 20, 20, 32, GOLD, normal=X)
    w.part = "safety rail"; [(w.rod([np.array([e * 560.0, -560.0, 420.0]), np.array([e * 560.0, -430.0, 420.0])], 15, 15, 56, RUBY, normal=Z), w.rod([np.array([e * 560.0, -440.0, 420.0]), np.array([e * 700.0, -440.0, 250.0]), np.array([e * 800.0, -440.0, 60.0])], 15, 15, 54, RUBY, normal=UP), w.rod([np.array([e * 700.0, -560.0, 250.0]), np.array([e * 700.0, -430.0, 250.0])], 15, 15, 56, RUBY, normal=Z)) for e in (-1, 1)]
    r = np.random.default_rng(7); w.part = "bat a long way up"
    for q in range(74):
        a = 2.4 * q; R = 380 + 60 * (q % 6); y = math.sqrt(max(0, 960 ** 2 - R * R)) - 30 - 26 * (q % 3); c = np.array([R * math.cos(a), y, R * math.sin(a)])
        if abs(c[0]) < 330 and c[2] > 120 or c[1] < 520: continue
        t = (RUBY, JADE, GOLD, W.BLUE)[q % 4]; g = W.unit(np.array([math.cos(q * 1.7), 0, math.sin(q * 1.7)])); s = np.cross(UP, g); w.plate(c - UP * 30, g, UP, (24, 20, 54), t); [w.plate(c - UP * 28 + s * 22 * v, W.unit(g + s * v), UP, (22, 8, 46), t) for v in (-1, 1)]; w.ring(c - UP * 70, UP, 11, 20, 13, 7, t)
    w.part = "pillar of stone"
    for x, z, k in ((690.0, 60.0, 1.0), (-690.0, 60.0, 1.0), (830.0, -190.0, 1.1), (-830.0, -190.0, 1.1), (560.0, -480.0, 1.2), (-560.0, -480.0, 1.2)):
        for m in range(17): y = -520 + 66 * m; t = (m - 8) / 8; (w.ring(np.array([x, y, z]), UP, k * (38 + 62 * t * t + 7 * (m % 2)), 62, 22, int(k * (38 + 62 * t * t) / 4.4) + 3, (GOLD if m % 4 == 1 else W.BLUE if m % 2 else JADE)) if np.linalg.norm([abs(x) + 70, y, z]) < 1015 else None)
    w.part = "stone hanging down"; [[w.ring(np.array([x, y0 - 52 * m, z]), UP, 40 - 9 * m, 48, 18, 11 - 2 * m, GOLD if m % 2 else RUBY) for m in range(4)] for x, y0, z in ((420.0, 760.0, -300.0), (-420.0, 760.0, -300.0), (250.0, 830.0, -250.0), (-250.0, 830.0, -250.0), (560.0, 700.0, 200.0), (-560.0, 700.0, 200.0))]
    w.part = "floor of the cave"; ground(w, lambda m, q: W.BLUE if (q + m) % 2 else RUBY if q % 3 == 0 else GOLD)


def build(w):
    bat(w)
    family(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "shut eye of the bat", "worried brow", "nose of the bat", "mouth of the bat", "fang of the bat", "lamp of the hard hat", "hard hat", "ear of the bat", "bat", "foot of his mother", "perch", "eye of his mother", "smile of his mother", "his mother", "handbag", "wing of his mother", "spectacles of the mole", "nose of the mole", "tray of tea", "mole", "arm of the mole", "hole of the mole", "rope", "stone with a rope round it", "bat a long way up", "safety rail", "pillar of stone", "stone hanging down", "floor of the cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Bats", "cytoplasm": ("Moth", "rings"), "sky": "Whatisitfor"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Moth", "element": "Mass", "count": 4},
    {"species": "Owl", "element": "Time", "count": 4},
    {"species": "Dragonfly", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
