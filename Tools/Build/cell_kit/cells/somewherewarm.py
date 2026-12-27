"""A beach on the first hot day, with every deck chair taken."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "somewherewarm"
SEED = 5649
NAME = "They Have Sent Him Somewhere Warm"
DESCRIPTION = "The core is his head. The doctor said a fortnight, somewhere warm, and no walking about in blizzards. He has caught the sun on his nose. He has a handkerchief on with a knot in each corner, and he is on his ninth lolly. The man in the next chair takes photographs. He has been up that mountain for thirty years with a flask and a very good camera, and he has got eleven hundred pictures of some snow. His sister said that he ought to have a rest from it. They have been getting on very well. They have talked about knees. He has asked the big chap if he would mind just taking one of him, with the sea behind, and it has come out beautifully."
ORIGIN = {
    "maker": "his head",
    "today": "which has caught the sun on its nose",
    "needs": "a yeti with long shaggy fur, a sunburnt nose, a smile with two teeth and a handkerchief with four knots, a big ice lolly in his hand, a man in a sun hat with a camera round his neck, a boy with a bucket and a spade, striped deck chairs, a sand castle with flags, beach huts, a pier on legs with a round house at the end, gulls, sun shades, the sea and the sand",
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


def yeti(w):
    w.part = "eye of the yeti"; [disc(w, 0.24 * e, 0.17, ((52, 24, W.BLUE), (30, 22, JADE), (11, 23, RUBY)), 512) for e in (-1, 1)]; w.part = "eyebrow of the yeti"; [w.plate(F(e * (0.10 + 0.062 * t), 0.40 + 0.03 * math.sin(t * 0.8)) * 522, F(e * 0.24, 0.40), W.unit(UP + X * e * (0.10 + 0.16 * t)), (28, 19, 48), W.BLUE if t % 2 else JADE) for t in range(5) for e in (-1, 1)]
    w.part = "nose of the yeti"; [w.ring(F(0, -0.045) * (516 + 20 * m), F(0, -0.045), (66, 58, 40, 15)[m], 23, 25, (19, 17, 12, 6)[m], RUBY) for m in range(4)]; w.part = "smile of the yeti"; [w.plate(F(0.062 * q, -0.375 + 0.0052 * q * q) * 520, F(0.062 * q, -0.37), W.unit(X + UP * 0.14 * q), (19, 17, 30), RUBY) for q in range(-6, 7)]; w.part = "tooth of the yeti"; [w.plate(F(0.13 * e, -0.30) * 527, F(0.13 * e, -0.30), UP, (28, 14, 34), W.BLUE) for e in (-1, 1)]
    w.part = "cheek of the yeti"; [disc(w, 0.41 * e, -0.12, ((44, 20, RUBY), (22, 19, RUBY)), 506) for e in (-1, 1)]; w.part = "face of the yeti"; shell(w, lambda d: GOLD if d[2] > 0 and (d[0] / 0.60) ** 2 + ((d[1] + 0.02) / 0.58) ** 2 < 1 else None, 24, 484.0, 60)
    w.part = "fur of the yeti"
    for q, d in enumerate(W.fibonacci(560)):
        if d[1] > 0.70 or (d[2] > 0 and (d[0] / 0.63) ** 2 + ((d[1] + 0.02) / 0.62) ** 2 < 1): continue
        g = W.unit(-UP * 0.8 + X * d[0] * 0.7 + d * 0.35 + X * 0.12 * math.sin(q * 1.7)); n = W.unit(d - g * np.dot(d, g)); L = 74 + 26 * math.sin(q * 2.4); w.plate(d * 505 + g * 6 + n * 7, n, g, (31, 14, L), W.BLUE if q % 5 else JADE)
    w.part = "handkerchief"
    for i in range(-7, 8):
        for j in range(-7, 8):
            x, z = i / 7.6, j / 7.6; r = math.hypot(x, z); d = W.unit(np.array([x * 0.72, 0.86, z * 0.72])); (w.plate(d * 548, d, X, (45, 13, 45), RUBY if (i % 3 == 0) != (j % 3 == 0) else W.BLUE) if r < 1.3 else None)
    w.part = "knot of the handkerchief"
    for a in (0.7, 2.44, 3.84, 5.58): d = W.unit(np.array([0.80 * math.cos(a), 0.55, 0.80 * math.sin(a)])); orb(w, d * 590, 30, 10, RUBY, 14); [w.plate(d * 645 + g * 18, W.unit(np.cross(g, Z) + d * 0.1), W.unit(d + g / 60.0), (25, 11, 62), W.BLUE) for g in (X * 20, -X * 20)]


def lolly(w):
    w.part = "paw of the yeti"; c = np.array([690.0, -20.0, 235.0]); orb(w, c - UP * 45, 66, 26, W.BLUE, 17); [w.plate(c - UP * (20 + 26 * i) + Z * 70 - X * 14, Z, X, (23, 21, 70), GOLD) for i in range(3)]; w.part = "lolly"; [w.plate(c + UP * (76 + 46 * m) + X * 34 * i, Z, UP, (31, 44, 43), RUBY if m < 2 else GOLD if m < 3 else W.BLUE) for m in range(4) for i in (-1, 0, 1) if not (m == 3 and i == 1)]; w.part = "stick of the lolly"; w.plate(c + UP * 34, Z, UP, (25, 14, 40), GOLD); w.part = "drip"; [w.plate(c + UP * (42 - 34 * i) + X * (38 + 5 * i) + Z * 34, Z, UP, (11, 11, 23), RUBY) for i in range(3)]


def people(w):
    k = 1.40; h = np.array([-358.0, -190.0, 655.0]); f, s, u = look(w, h, (0.36, 0.20, 0.90), k, GOLD, RUBY, "o"); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "sun hat of the man"; [w.ring(h + u * (44 + 15 * m) * k, u, (88, 58, 48, 30)[m] * k, 15 if m == 0 else 26, 46 if m == 0 else 20, (23, 18, 15, 10)[m], W.BLUE if m != 1 else RUBY) for m in range(4)]
    w.part = "camera of the man"; c = h - UP * 178 + g0 * 142; [w.plate(c + s * 32 * i + UP * 28 * j, g0, UP, (29, 40, 25), RUBY if j else W.BLUE) for i in (-1, 0, 1) for j in (0, 1)]; [w.ring(c + g0 * (32 + 17 * m) + UP * 10, g0, 27 - 4 * m, 15, 13, 10, W.BLUE if m else GOLD) for m in range(2)]; w.part = "strap of the camera"; [w.rod([h - UP * 92 + g0 * 66 + s * e * 62, h - UP * 130 + g0 * 116 + s * e * 60, c + UP * 34 + s * e * 48], 12, 9, 32, RUBY, normal=g0) for e in (-1, 1)]
    w.part = "man in the next chair"; coat(w, h, k, 5, JADE, (44, 62, 70, 74, 76), W.BLUE); arm(w, h, s, 1, f, k, (110, -130, 26), (80, -168, 104), JADE); arm(w, h, s, -1, f, k, (110, -130, 26), (80, -168, 104), JADE); w.part = "leg of the man"; [w.rod([h - UP * 330 + s * 44 * e + f * 10, h - UP * 318 + s * 52 * e + g0 * 120, h - UP * 400 + s * 54 * e + g0 * 150], 34, 28, 46, GOLD, normal=g0) for e in (-1, 1)]
    h = np.array([352.0, -240.0, 660.0]); k = 1.32; f, s, u = look(w, h, (-0.36, 0.34, 0.86), k, GOLD, JADE, "o"); g0 = W.unit(np.array([f[0], 0, f[2]])); w.part = "hair of the boy"; [w.plate(h + (u * (60 + 6 * (q % 2)) + s * 19 * q + f * 22) * k, W.unit(f + u * 0.7), W.unit(u + s * 0.22 * q), (22, 15, 44), RUBY) for q in range(-3, 4)]; [w.plate(h + (u * 58 + s * 23 * q - f * 24) * k, W.unit(u + s * 0.3 * q), f, (28, 14, 66), RUBY) for q in (-2, -1, 0, 1, 2)]
    w.part = "boy"; [w.ring(h - UP * (92 + 30 * m) - g0 * 5 * m, UP, (56, 72, 80, 84, 84, 78)[m], 26, 18, (13, 16, 18, 19, 19, 17)[m], W.BLUE if m % 2 else RUBY) for m in range(6)]; g = arm(w, h, s, 1, f, k, (104, -112, 20), (98, -170, 84), RUBY); q_ = arm(w, h, s, -1, f, k, (106, -90, 26), (98, -22, 90), RUBY); w.part = "bucket"; c = g - UP * 88; [w.ring(c + UP * 26 * m, UP, 33 + 6 * m, 23, 10, 12, JADE if m != 1 else W.BLUE) for m in range(3)]; w.part = "spade"; w.rod([q_ - UP * 30, q_ + UP * 80], 13, 13, 54, GOLD, normal=f); [w.plate(q_ + UP * (106 + 30 * m) + s * 17 * i, f, UP, (32, 9, 28), JADE) for m in range(2) for i in (-1, 1)]


def chair(w, o, n, k, t):
    s = np.cross(UP, n); w.part = "deck chair"; [w.plate(o + (n * (62 - 24 * i) + UP * (22 + 3.6 * (i - 2) ** 2 + 8 * i) + s * 22 * j) * k, W.unit(UP * (1.0 - 0.10 * i) + n * (0.05 + 0.15 * (i - 1))), n, (20 * k, 9, 24 * k), t if j % 2 else W.BLUE) for i in range(7) for j in (-2, -1, 0, 1, 2)]; [w.rod([o + (n * 72 + UP * 26 + s * 60 * e) * k, o + (-n * 60 - UP * 40 + s * 60 * e) * k], 11, 11, 44, GOLD, normal=s) for e in (-1, 1)]; [w.rod([o + (-n * 98 + UP * 176 + s * 62 * e) * k, o + (n * 46 - UP * 40 + s * 62 * e) * k], 11, 11, 44, GOLD, normal=s) for e in (-1, 1)]


def beach(w):
    for x, z, t in ((-560.0, 420.0, RUBY), (590.0, 430.0, RUBY), (-800.0, 130.0, JADE), (800.0, 90.0, RUBY), (-520.0, -640.0, RUBY)): o = np.array([x, -545.0, z]); chair(w, o, W.unit(np.array([-x * 0.3, 0, 500.0])), 1.0, t)
    for q, (x, z) in enumerate(((-700.0, 330.0), (720.0, -190.0), (-800.0, -230.0))):
        o = np.array([x, GROUND + 20, z]); w.part = "pole of the sun shade"; w.rod([o, o + UP * 260], 13, 13, 52, GOLD, normal=Z); w.part = "sun shade"
        for a_ in range(16): a = 2 * math.pi * a_ / 16; d = np.array([math.cos(a), 0, math.sin(a)]); [w.plate(o + UP * (296 - 15 * m - 5 * m * m) + d * (26 + 44 * m), W.unit(UP + d * (0.3 + 0.2 * m)), d, (9 + 17 * m, 10, 41), (RUBY, W.BLUE)[(a_ // 2) % 2]) for m in range(3)]
    c = np.array([0.0, -560.0, 760.0]); w.part = "sand castle"
    for x, z, n_ in ((-95, 0, 3), (95, 0, 3), (0, -72, 4), (0, 70, 2)):
        o = c + np.array([x, 0, z]); [w.ring(o + UP * (6 + 33 * m), UP, 42 - 4 * m, 31, 16, 12, GOLD) for m in range(n_)]; [w.plate(o + np.array([30 * math.cos(a), 33.0 * n_ - 6, 30 * math.sin(a)]), UP, np.array([-math.sin(a), 0, math.cos(a)]), (14, 14, 14), GOLD) for a in 2 * math.pi * np.arange(6) / 6]; w.rod([o + UP * 33 * n_, o + UP * (33 * n_ + 58)], 6, 6, 28, W.BLUE, normal=Z); w.plate(o + UP * (33 * n_ + 48) + X * 20, Z, X, (20, 6, 32), RUBY)
    w.part = "shell on the castle"; [w.ring(c + np.array([x, 20.0, 68.0]), Z, 12, 13, 11, 7, W.BLUE) for x in (-95, 95)]
    for q, p, n in back(905.0, 15, 0.88, 1.52):
        s = np.cross(UP, n); t = (RUBY, W.BLUE, JADE)[q % 3]; w.part = "beach hut"; [w.plate(p + s * 25 * i + UP * (-500 + 74 * j), n, UP, (22, 16, 70), t if i % 2 else (W.BLUE if t != W.BLUE else GOLD)) for i in (-2, -1, 0, 1, 2) for j in range(3)]; w.part = "roof of the hut"; [w.plate(p + UP * (-282 + 38 * m - 18) + s * e * (56 - 34 * m) + n * 10, W.unit(UP * 0.6 + s * e * 0.8), W.unit(s * -e * 0.75 + UP * 0.6), (60, 13, 46), RUBY if t != RUBY else GOLD) for m in range(2) for e in (-1, 1)]; w.part = "door of the hut"; [w.plate(p + n * 18 + UP * (-478 + 58 * j) + s * 14 * i, n, UP, (25, 12, 54), GOLD) for i in (-1, 1) for j in range(2)]
    w.part = "pier"; o = np.array([-560.0, -300.0, -520.0]); d = W.unit(np.array([-0.70, 0, 0.30])); e_ = np.cross(UP, d)
    for i in range(8): p = o + d * 58 * i; (([w.plate(p, UP, d, (108, 16, 53), GOLD)], [w.rod([p + e_ * 44 * e - UP * 14, p + e_ * 44 * e - UP * 250], 12, 12, 56, RUBY, normal=d) for e in (-1, 1) if i % 2 == 0], [w.plate(p + e_ * 52 * e + UP * 34, e_, d, (9, 9, 54), W.BLUE) for e in (-1, 1)], [w.plate(p + e_ * 52 * e + UP * 18, e_, UP, (8, 8, 24), W.BLUE) for e in (-1, 1)]) if np.linalg.norm(p) < 985 else None)
    c = np.array([-690.0, -270.0, -440.0]); w.part = "round house on the pier"; [w.ring(c + UP * (24 + 46 * m), UP, 72, 43, 14, 16, W.BLUE if m % 2 else RUBY) for m in range(3)]; [w.ring(c + UP * (158 + 27 * m), UP, 84 - 26 * m, 25, 28, 17 - 4 * m, JADE if m % 2 else GOLD) for m in range(3)]
    w.part = "gull"
    for q, (x, y, z) in enumerate(((-560, 480, 330), (600, 540, 260), (-700, 380, 60), (760, 330, 80), (430, 690, 280))): o = np.array([float(x), float(y), float(z)]); w.plate(o, UP, W.unit(X + Z * 0.4), (17, 15, 52), W.BLUE); [w.rod([o + Z * 8 * e, o + Z * 44 * e + UP * 26, o + Z * 96 * e + UP * 8] if False else [o, o + W.unit(Z * e - X * 0.4) * 46 + UP * 26, o + W.unit(Z * e - X * 0.4) * 104 + UP * 6], 20, 8, 34, W.BLUE if q % 2 else JADE, normal=UP) for e in (-1, 1)]; w.plate(o + W.unit(X + Z * 0.4) * 34, UP, W.unit(X + Z * 0.4), (8, 8, 16), GOLD)
    w.part = "sea"
    for m in range(5):
        R = 570 + 92 * m; n_ = int(2 * math.pi * R / 96)
        for q in range(n_): a = 2 * math.pi * (q + 0.5 * (m % 2)) / n_; (w.plate(np.array([R * math.cos(a), -505 + 12 * math.sin(6 * a + m), R * math.sin(a)]), W.unit(UP + Z * 0.15 * math.sin(6 * a)), np.array([-math.sin(a), 0, math.cos(a)]), (62, 12, 91), JADE if (m + q // 2) % 3 else W.BLUE) if math.sin(a) < -0.62 and np.linalg.norm([R, 505]) < 1020 else None)
    w.part = "sand"; ground(w, lambda m, q: RUBY if (q * 7 + m * 3) % 11 == 0 else W.BLUE if (q * 5 + m) % 13 == 0 else GOLD)


def build(w):
    yeti(w)
    lolly(w)
    people(w)
    beach(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "eye of the yeti", "eyebrow of the yeti", "nose of the yeti", "smile of the yeti", "tooth of the yeti", "cheek of the yeti", "face of the yeti", "knot of the handkerchief", "handkerchief", "fur of the yeti", "lolly", "stick of the lolly", "drip", "paw of the yeti", "sun hat of the man", "camera of the man", "strap of the camera", "man in the next chair", "leg of the man", "hair of the boy", "boy", "bucket", "spade", "sand castle", "shell on the castle", "deck chair", "pole of the sun shade", "sun shade", "beach hut", "roof of the hut", "door of the hut", "pier", "round house on the pier", "gull", "sea", "sand")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Chairstack", "cytoplasm": ("Surfsup", "streams"), "sky": "Witheverything"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Lavender", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Pelican", "element": "Mass", "count": 3},
    {"species": "Goose", "element": "Time", "count": 4},
    {"species": "Otter", "element": "Charge", "count": 3},
    {"species": "Dragonfly", "element": "Space", "count": 4},
]
HIVES = []
