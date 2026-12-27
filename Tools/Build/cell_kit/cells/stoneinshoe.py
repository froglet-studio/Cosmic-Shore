"""The inside of a left shoe, in the fourth mile, from underneath the foot."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "stoneinshoe"
SEED = 5793
NAME = "It Is Only a Very Small One"
DESCRIPTION = "The core is the stone. It got in at the gate. He knows that it is there. He could stop, and sit on the wall, and it would take him half a minute, but the others are walking very fast, and it is only a small one. So he gives his foot a shake, and it goes along under the toes, and he says ah. Then he puts the foot down, and it has come back. Down here it is a different thing. Down here there is a ceiling, and it has got five toes on it, and it comes down once a second. It is all right in the arch. There is quite a nice place in the arch. They have got a camp there, two crumbs and an ant and a bit of a leaf, and they put the kettle on between steps. The stone has never hurt anybody before. It was on a beach for eleven thousand years. It would like to say that it is sorry, but it does not know which one is the ear."
ORIGIN = {
    "maker": "the stone",
    "today": "that got in at the gate",
    "needs": "a great round stone with rough faces and a white vein through it, a foot in a striped sock that comes down like a ceiling with five toes, leather walls with rows of stitches, eye holes with laces that cross, a sole with a pattern, a little camp with a tent and a kettle and an ant, a man seen from behind who holds up a pole",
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
    f = W.unit(np.array([f[0], 0, f[2]])); s = np.cross(UP, f); w.part = "leg of a " + name; [w.rod([c + s * 17 * v * k + f * 14 * v * k, c + s * 17 * v * k + UP * 62 * k], 22 * k, 24 * k, 30 * k, t2, normal=f) for v in (-1, 1)]; w.part = name; [w.ring(c + UP * (76 + 24 * m) * k, UP, (34, 37, 36, 28)[m] * k, 22 * k, 18 * k, 9, t) for m in range(4)]; w.part = "head of a " + name; [w.ring(c + UP * (182 + 21 * m) * k, UP, (22, 25)[m] * k, 19 * k, 18 * k, 7, W.BLUE) for m in range(2)]; w.part = "hat of a " + name; [w.ring(c + UP * (224 + 17 * m) * k, UP, (34, 21)[m] * k, 15 * k, (24, 18)[m] * k, 8, hat) for m in range(2 if hat is not None else 0)]
    w.part = "arm of a " + name; [w.rod([c + UP * 146 * k + s * 38 * v * k, c + UP * (146 + arms[i] * 0.5) * k + s * 50 * v * k + f * 24 * k, c + UP * (146 + arms[i]) * k + s * 34 * v * k + f * 62 * k], 17 * k, 17 * k, 28 * k, t, normal=s) for i, v in enumerate((-1, 1))]


def stone(w):
    r = np.random.default_rng(17); w.part = "vein of the stone"; P = [W.unit(np.array([math.sin(t), 0.62 * math.sin(t + 0.25) + 0.10 * math.sin(5 * t) - 0.05, math.cos(t)])) * 520 for t in np.linspace(0, 2 * math.pi, 74)]; [w.plate((p + q) / 2, W.unit(p), W.unit(q - p), (34, 26, np.linalg.norm(q - p) - 6), W.BLUE) for p, q in zip(P, P[1:])]
    w.part = "rough face of the stone"; [w.plate(d * 530, W.unit(d + r.normal(size=3) * 0.16), W.unit(np.cross(d, r.normal(size=3))), (r.uniform(70, 112), 38, r.uniform(80, 130)), JADE if r.random() < 0.75 else RUBY) for d in W.fibonacci(74)]; w.part = "stone"; shell(w, lambda d: JADE, 27, 480.0, 58)


def foot(w):
    w.part = "toe"
    for k in range(5):
        x = 420 - 205 * k; R = (138, 104, 96, 88, 78)[k]; z = (330, 350, 340, 310, 270)[k]; c = np.array([x * 0.98, 585 + 14 * k, z]); [w.ring(c + UP * (34 * m), UP, R * math.sqrt(max(0.10, 1 - ((m - 2) / 3.0) ** 2)), 32, 28, max(7, int(R * math.sqrt(max(0.10, 1 - ((m - 2) / 3.0) ** 2)) / 6)), GOLD if m % 2 else RUBY) for m in range(4)]; w.ring(c - UP * 4, UP, R * 0.40, 22, R * 0.50, 8, GOLD)
    w.part = "sock"
    for j in range(8):
        z = 230 - 128 * j
        for i in range(11):
            t = (i - 5) / 5.0; x = t * (600 - 22 * j); y = 830 + 34 * math.cos(j * 0.9) - 120 * abs(t) ** 2.2
            if x * x + y * y + z * z > 1108 ** 2: y = math.sqrt(max(0, 1108 ** 2 - x * x - z * z))
            if y > 560: w.plate(np.array([x, y, z]), W.unit(np.array([t * 0.7, 1.0, 0])), Z, (106, 22, 120), (GOLD, RUBY)[j % 2])


def shoe(w):
    n = 40
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n; d = (a + math.pi) % (2 * math.pi) - math.pi
        if abs(d) < 0.62: continue
        o = np.array([math.sin(a), 0, math.cos(a)]); s = np.cross(UP, o); L = 2 * math.pi * 990 / n; w.part = "leather"; [w.plate(o * (985 + 0 * m) + UP * (-470 + 132 * m), o, UP, (L - 4, 20, 128), W.BLUE if m in (0, 6) else RUBY if (m // 2) % 2 else JADE) for m in range(7)]; w.part = "stitch"; [w.plate(o * 962 + UP * y, o, s, (17, 12, L * 0.36), GOLD) for y in (-404, 388) for _ in (0,)]; [w.plate(o * 962 + UP * y + s * L * 0.5, o, s, (17, 12, L * 0.36), GOLD) for y in (-404, 388)]
        if i % 4 == 0: w.part = "eye hole"; [w.ring(o * 955 + UP * y, o, 34, 22, 18, 10, GOLD) for y in (-250, 0, 230)]
        if i % 4 == 0 and abs(d) > 0.62:
            b = a + 2 * math.pi * 4 / n; e = (b + math.pi) % (2 * math.pi) - math.pi
            if abs(e) > 0.62 and b - a < 1: O2 = np.array([math.sin(b), 0, math.cos(b)]); w.part = "lace"; [w.rod([o * 930 + UP * y0 + (O2 - o) * 0.06 * 930, (o + O2) / 2 * 930 + UP * (y0 + y1) / 2 - W.unit(o + O2) * (18 + 26 * v), O2 * 930 + UP * y1 - (O2 - o) * 0.06 * 930], 30, 14, 52, W.BLUE, normal=W.unit(o + O2)) for v, (y0, y1) in enumerate(((-250, 0), (0, -250), (0, 230), (230, 0)))]
    r = np.random.default_rng(5); w.part = "crumb"
    for i in range(22): a = r.uniform(0.7, 5.6); R = r.uniform(620, 900); c = np.array([math.sin(a) * R, GROUND + 50, math.cos(a) * R]); [w.plate(c + UP * 30 * m + r.normal(size=3) * 5, W.unit(UP + r.normal(size=3) * 0.4), W.unit(np.cross(UP, r.normal(size=3))), (70 - 22 * m, 28, 76 - 24 * m), (GOLD, W.BLUE)[i % 2]) for m in range(2)]


def camp(w):
    walker(w, np.array([-345.0, GROUND + 16, 725.0]), np.array([0.42, 0, -0.9]), 1.5, JADE, W.BLUE, RUBY, (120, 120), "crumb man"); w.part = "pole"; w.rod([np.array([-232.0, -345.0, 640.0]), np.array([-215.0, 60.0, 640.0]), np.array([-200.0, 330.0, 610.0])], 28, 26, 58, W.BLUE, normal=Z); c = np.array([385.0, GROUND + 16, 640.0]); w.part = "tent"
    for v in (-1, 1): [w.plate(c + np.array([v * (100 - 34 * m), 34 + 60 * m, 20 - 62 * z]), W.unit(np.array([0.87 * v, 0.49, 0])), Z, (66, 18, 58), JADE if (m + z) % 2 else W.BLUE) for m in range(3) for z in range(3)]
    c = np.array([110.0, GROUND + 26, 760.0]); w.part = "kettle"; [w.ring(c + UP * (18 + 24 * m), UP, (44, 48, 40, 20)[m], 23, 20, (11, 12, 10, 6)[m], RUBY) for m in range(4)]; w.rod([c + X * 48 + UP * 40, c + X * 84 + UP * 86], 16, 16, 40, RUBY, normal=Z); w.rod([c - X * 34 + UP * 104, c - X * 20 + UP * 142, c + X * 20 + UP * 142, c + X * 34 + UP * 104], 13, 13, 30, GOLD, normal=Z)
    c = np.array([-70.0, GROUND + 58, 760.0]); w.part = "ant"; [[w.ring(c + X * (x + 21 * m), X, (r, r * 1.12, r)[m + 1], 20, 16, max(6, int(r / 4)), JADE) for m in (-1, 0, 1)] for x, r in ((-74, 24), (0, 20), (66, 25))]; w.part = "leg of the ant"; [w.rod([c + X * 13 * k + Z * 22 * v, c + X * 26 * k + Z * 56 * v + UP * 12, c + X * 34 * k + Z * 76 * v - UP * 32], 9, 9, 34, JADE, normal=X) for k in (-1, 0, 1) for v in (-1, 1)]; w.rod([c + X * 88 + UP * 22, c + X * 116 + UP * 58], 8, 8, 34, JADE, normal=Z); w.part = "sole of the shoe"; ground(w, lambda m, q: GOLD if (m + q) % 2 else RUBY if m % 2 else W.BLUE)


def build(w):
    stone(w)
    camp(w)
    foot(w)
    shoe(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "vein of the stone", "rough face of the stone", "stone", "ant", "leg of the ant", "kettle", "tent", "pole", "head of a crumb man", "hat of a crumb man", "crumb man", "leg of a crumb man", "arm of a crumb man", "toe", "sock", "lace", "eye hole", "stitch", "leather", "crumb", "sole of the shoe")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Boots", "membrane": "Stitches", "cytoplasm": ("Salt", "streams"), "sky": "Murk"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Beetle", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
