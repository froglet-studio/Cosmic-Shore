"""The long cave where they keep the scenery, when it is not out."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "sceneryandhills"
SEED = 5718
NAME = "He Can Have the Small Hill Until Wednesday"
DESCRIPTION = "The core is the sun. It is the second best one, and it is on its hook, with a label. Nearly everything that you have ever seen out of a train came from here. The mountains are kept rolled. The sea is on rollers, and it wants oiling. There is a rack for sunsets, and there are eleven left, and there is one that they do not lend out any more since the business at Whitby. You fill in the form. The man in the brown coat goes and has a look, and he comes back, and he says that he can do you a small hill until Wednesday, and there is a sheep that goes with it. You must bring it back dry. If you look at the back of a view you can see the number on it, in chalk, and the bit of wood that it leans on."
ORIGIN = {
    "maker": "the sun",
    "today": "that is on its hook",
    "needs": "a great round sun with a ring of flat wooden rays and a label on a string, painted mountains with snow on top leaning on struts one behind another, rolls of scenery stacked on racks with spirals at the ends, rows of cut out waves on rollers with handles, clouds and moons hanging on lines, cut out fir trees, a small hill on a trolley with one sheep, a man in a long coat seen from behind with a board in one hand, planks on the floor",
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
    w.part = "ray of the sun"
    for i in range(24): a = 2 * math.pi * i / 24; d = np.array([math.sin(a), math.cos(a), 0]); s = np.array([math.cos(a), -math.sin(a), 0]); L = 3 if i % 2 else 2; [w.plate(d * (590 + 62 * m), Z, s, (58, 20, (104 - 32 * m) * (1.0 if i % 2 else 0.7)), GOLD if i % 2 else RUBY) for m in range(L)]
    w.part = "label of the sun"; c = np.array([215.0, -215.0, 520.0]); g = W.unit(np.array([0.32, -0.12, 0.94])); s = W.unit(np.cross(UP, g)); u = np.cross(g, s); w.rod([np.array([90.0, 60.0, 512.0]), np.array([150.0, -60.0, 520.0]), c + u * 62], 10, 10, 40, W.BLUE, normal=Z); [w.plate(c + u * y, g, s, (40, 14, 160), W.BLUE) for y in (-42, 0, 42)]; write_(w, "No 2", c + g * 16, g, u, 8, 12, RUBY)
    w.part = "sun"; shell(w, lambda d: GOLD, 27, 480.0, 58); w.part = "hook"; w.rod([UP * 660, UP * 960], 20, 20, 56, W.BLUE, normal=X); w.ring(UP * 632, Z, 34, 24, 20, 12, W.BLUE)


def flat(w, c, g, W_, H, t, t2, name):
    s = np.cross(UP, g); n = max(3, int(H / 46)); w.part = name
    for j in range(n):
        y = H * (j + 0.5) / n; half = W_ / 2 * (1 - (j + 0.35) / n); m = max(1, int(round(2 * half / 62))); [w.plate(c + UP * y + s * (-half + 2 * half * (q + 0.5) / m), g, UP, (2 * half / m - 4, 16, H / n - 4), t2 if j >= n - max(1, n // 3) else t) for q in range(m)]
    w.part = "strut"; w.rod([c + UP * H * 0.62 - g * 18, c - g * H * 0.42 + UP * 6], 15, 15, 48, GOLD, normal=s)


def views(w):
    for a, R, W_, H, t in ((0.98, 800.0, 420, 560, RUBY), (1.30, 740.0, 330, 360, JADE), (1.62, 800.0, 440, 620, RUBY), (-1.75, 800.0, 440, 520, RUBY), (-2.15, 760.0, 340, 330, JADE), (2.1, 770.0, 340, 390, JADE), (2.7, 800.0, 440, 540, RUBY), (-2.72, 800.0, 440, 480, RUBY)): c = np.array([math.sin(a) * R, GROUND + 14, math.cos(a) * R]); flat(w, c, W.unit(np.array([-c[0] * 0.55, 0, 1000 - c[2]])), W_, H, t, W.BLUE, "painted mountain")
    for i, (a, R, k) in enumerate(((1.05, 610.0, 0.8), (1.42, 640.0, 1.1), (1.9, 630.0, 0.9), (2.4, 640.0, 1.0), (-1.95, 640.0, 0.9), (-2.45, 640.0, 1.1), (3.1, 650.0, 1.0))):
        c = np.array([math.sin(a) * R, GROUND + 14, math.cos(a) * R]); g = -W.unit(c * np.array([1, 0, 1])); s = np.cross(UP, g); w.part = "painted fir"; [w.plate(c + UP * (40 + 48 * j) * k, g, s, (45 * k, 15, (150 - 34 * j) * k), JADE) for j in range(4)]; w.plate(c + UP * 8 * k, g, UP, (24 * k, 15, 30 * k), GOLD)


def rack(w):
    for a0 in (-0.92, -1.36):
        o = np.array([math.sin(a0), 0, math.cos(a0)]); s = np.array([math.cos(a0), 0, -math.sin(a0)]); w.part = "rack"; [w.rod([o * 790 + s * x + UP * (GROUND + 14), o * 790 + s * x + UP * 330], 24, 24, 62, W.BLUE, normal=o) for x in (-165, 165)]
        for j in range(5):
            y = GROUND + 40 + 172 * j; w.part = "rack"; w.rod([o * 790 - s * 165 + UP * y, o * 790 + s * 165 + UP * y], 24, 24, 58, W.BLUE, normal=UP); R = 60
            for i, x in enumerate((-88, 40)):
                t = (RUBY, GOLD, JADE)[(i + j) % 3]; c = o * 770 + s * x + UP * (y + 78); w.part = "end of a roll"; [w.ring(c - o * 34, -o, r, 15, 13, max(6, int(r / 3.4)), W.BLUE) for r in (14, 36)]; w.part = "rolled up mountain"; [w.ring(c + o * 46 * m, o, R, 43, 18, 18, t) for m in range(5) if np.linalg.norm(c + o * 46 * m) + R < 1100]


def sea(w):
    w.part = "wooden wave"
    for j, z in enumerate((640.0, 715.0, 790.0, 865.0)):
        for i in range(9):
            x = -205 + 51 * i + 20 * (j % 2); c = np.array([x, GROUND + 44 + 20 * j * 0 + 14 * math.sin(i * 1.3 + j), z]); w.plate(c, Z, X, (62, 16, 47), JADE if j % 2 else W.BLUE); w.plate(c + UP * 42, Z, W.unit(X + UP * 0.9), (22, 15, 34), W.BLUE if j % 2 else JADE)
        w.part = "roller of the sea"; w.rod([np.array([-262.0, GROUND + 36, z + 22]), np.array([270.0, GROUND + 36, z + 22])], 20, 20, 66, GOLD, normal=UP); w.ring(np.array([284.0, GROUND + 50, z + 22]), X, 30, 20, 13, 10, RUBY); w.part = "wooden wave"


def lines(w):
    w.part = "line"; Y = 560.0
    for z in (-420.0, -140.0, 140.0, 400.0): h = math.sqrt(1060 ** 2 - Y * Y - z * z); w.rod([np.array([x, Y, z]) for x in np.linspace(-h, h, 9)], 12, 12, 72, W.BLUE, normal=UP)
    for i, (x, z) in enumerate((x, z) for z in (-420.0, -140.0, 140.0, 400.0) for x in (-690, -450, -215, 215, 450, 690)):
        if math.sqrt(x * x + z * z + 400 ** 2) < 590 or math.sqrt(x * x + z * z + Y * Y) > 1040: continue
        c = np.array([x, 430.0 - 40 * (i % 2), z]); w.part = "line"; w.rod([c + UP * 60, np.array([x, Y - 10, z])], 9, 9, 44, W.BLUE, normal=X)
        if i % 3 == 2: w.part = "moon on a line"; [w.plate(c + 52 * np.array([math.cos(b), math.sin(b), 0]), Z, np.array([-math.sin(b), math.cos(b), 0]), (30 * math.sin((b - 0.9) / 4.4 * math.pi) + 8, 15, 34), GOLD) for b in np.linspace(1.0, 5.2, 8)]
        else: w.part = "cloud on a line"; [w.ring(c + np.array([dx, dy, 0]), Z, r, 16, 0.8 * r, max(7, int(r / 4)), W.BLUE if i % 2 else RUBY) for dx, dy, r in ((-58, -8, 30), (0, 14, 42), (60, -6, 32))]


def loan(w):
    walker(w, np.array([-350.0, GROUND + 16, 720.0]), np.array([0.4, 0, -0.9]), 1.55, GOLD, RUBY, W.BLUE, (-10, 50), "storeman"); w.part = "board"; c = np.array([-205.0, -330.0, 660.0]); g = W.unit(np.array([0.1, 0.35, 0.95])); [w.plate(c + UP * y, g, X, (40, 13, 96), W.BLUE) for y in (-42, 0, 42)]
    c = np.array([395.0, GROUND + 14, 660.0]); w.part = "trolley"; [w.ring(c + np.array([x, 22, z]), X, 21, 16, 13, 9, RUBY) for x in (-92, 92) for z in (-60, 60)]; [w.plate(c + np.array([x, 54, 0]), UP, Z, (52, 15, 190), GOLD) for x in (-84, -28, 28, 84)]; w.part = "small hill"; [w.ring(c + UP * (76 + 27 * m), UP, R, 28, 26, int(R / 4.6), JADE) for m, R in enumerate((92, 82, 64, 40, 16))]
    w.part = "sheep"; q = c + UP * 232; [w.ring(q + X * 20 * m, X, (17, 27, 27, 17)[m + 2 if m < 2 else 3], 20, 14, 8, W.BLUE) for m in (-2, -1, 0, 1)]; w.ring(q + X * 46 + UP * 14, X, 9, 24, 13, 6, RUBY); [w.rod([q + X * x - UP * 24, q + X * x - UP * 52], 9, 9, 26, RUBY, normal=Z) for x in (-34, 14)]


def store(w):
    w.part = "rib of the roof"
    for i in range(9): z = -760 + 190 * i; R = math.sqrt(1075 ** 2 - z * z); [w.plate(np.array([math.sin(b) * R, math.cos(b) * R, z]), np.array([math.sin(b), math.cos(b), 0]), np.array([math.cos(b), -math.sin(b), 0]), (48, 34, R * 0.098), RUBY if i % 2 else GOLD) for b in np.arange(-1.85, 1.86, 0.105)]
    w.part = "floor of the store"; ground(w, lambda m, q: W.BLUE if (m + q) % 2 else JADE if m % 2 else RUBY)


def build(w):
    sun(w)
    loan(w)
    sea(w)
    rack(w)
    views(w)
    lines(w)
    store(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "ray of the sun", "label of the sun", "sun", "hook", "board", "head of a storeman", "hat of a storeman", "storeman", "leg of a storeman", "arm of a storeman", "sheep", "small hill", "trolley", "wooden wave", "roller of the sea", "end of a roll", "rolled up mountain", "rack", "painted fir", "painted mountain", "strut", "moon on a line", "cloud on a line", "line", "rib of the roof", "floor of the store")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Sails", "membrane": "Telegraph", "cytoplasm": ("Note", "rays"), "sky": "Dawn"}
FLORA = [
    {"species": "Poppy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Lavender", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.46},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Owl", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
