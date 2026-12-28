"""A railway tunnel under a hill, on a Sunday, with an engine asleep in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, seen, line

KEY = "enginesleeps"
SEED = 5734
NAME = "It Has Dreamt That It Is a Boat"
DESCRIPTION = "The core is the front of the engine. You can tell that it is asleep by the steam, which goes out for a long time and then stops, and then everybody waits, and then it comes in. They shut the line in 1962 and nobody liked to say so. There is a man who comes on Sundays with a bucket. He does the brass. He does it very lightly. The bats are used to him. Lately it has been making a noise in the night that is not a train noise. It is long and it is low, and he knew it at once, because his brother is on the ferries. He has not told it that it is not one. He has brought it a rope, and he has tied it up at the platform."
ORIGIN = {
    "maker": "the front of the engine",
    "today": "that is asleep in the tunnel",
    "needs": "a round engine front with a hinged door and a wheel handle and a ring of rivets, a chimney with puffs of steam that curl along the roof, two buffers and a red beam, a lamp on a bracket, brick arches of the tunnel one behind the other, bats hanging from the crown, two rails and sleepers coming out to you, a blanket over the wheels, a thick rope from the buffer round a post, a man seen from behind with a cloth, a bucket, a platform with a bench",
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


def front(w):
    w.part = "rivet"; [w.ring(np.array([math.cos(a) * 405, math.sin(a) * 405, 322]), W.unit(np.array([math.cos(a) * 0.78, math.sin(a) * 0.78, 0.62])), 9, 20, 18, 5, GOLD) for a in 2 * math.pi * np.arange(30) / 30]
    w.part = "rim of the door"; [w.ring(Z * z, Z, r, 46, 30, int(r * 6.28 / 48), t) for z, r, t in ((428, 292, GOLD), (300, 440, RUBY), (30, 520, RUBY), (-200, 482, RUBY))]
    w.part = "handle of the door"; w.ring(Z * 562, Z, 86, 34, 24, 17, GOLD); [w.rod([np.array([math.cos(a) * 14, math.sin(a) * 14, 560]), np.array([math.cos(a) * 68, math.sin(a) * 68, 560])], 18, 18, 30, GOLD, normal=Z) for a in np.arange(4) * math.pi / 2 + 0.5]; w.ring(Z * 532, Z, 20, 30, 40, 7, GOLD)
    w.part = "hinge of the door"; [w.rod([W.unit(np.array([x, y * 170 / 500, 0.9 - abs(x) * 0.4])) * 514 for x in np.linspace(-0.72, -0.08, 7)], 38, 22, 46, W.BLUE, normal=Z) for y in (-0.8, 0.8)]
    w.part = "engine front"; shell(w, lambda d: JADE, 27, 480.0, 58)
    w.part = "chimney"; [w.ring(np.array([0, y, 130.0]), UP, r, 46, 30, int(r / 7.4), t) for y, r, t in ((512, 116, JADE), (558, 92, JADE), (604, 88, JADE), (650, 92, JADE), (694, 116, GOLD))]
    w.part = "lamp"; c = np.array([0.0, 420.0, 395.0]); [w.ring(c + Z * 26 * m, Z, 46, 27, 20, 11, GOLD) for m in range(3)]
    w.part = "buffer beam"; [w.plate(np.array([x, y, 440.0]), Z, X, (72, 34, 56), RUBY) for x in np.arange(-375, 376, 75) for y in (-420, -362) if math.hypot(math.hypot(x, y), 415) > 540]
    w.part = "buffer"
    for v in (-1, 1): c = np.array([265.0 * v, -392.0, 470.0]); [w.ring(c + Z * 27 * m, Z, 34, 26, 18, 9, W.BLUE) for m in range(4)]; [w.ring(c + Z * 116, Z, r, 25, 24, int(r / 4), GOLD) for r in (18, 44, 70)]


def steam(w):
    w.part = "puff of steam"
    for j, (a0, y0) in enumerate(((0.05, 790), (0.75, 830), (-0.7, 850), (1.5, 800), (-1.5, 810), (2.4, 830), (-2.4, 800))):
        R = 330 if j else 130; c = np.array([math.sin(a0) * R, y0, math.cos(a0) * R]); k = 1.0 if j else 0.8
        for q in range(3): a = q * 2.1 + j; b = c + np.array([math.cos(a) * 68, 20 * math.sin(a * 2), math.sin(a) * 68]) * k; [w.ring(b + UP * 34 * h * k, UP, r * k, 34, 30, int(r / 5), W.BLUE) for h, r in ((-1, 44), (0, 62), (1, 42))]


def tunnel(w):
    for m, z in enumerate((-880.0, -680.0, -480.0, -280.0, -80.0, 120.0, 320.0, 520.0)):
        R = min(math.sqrt(1125 ** 2 - (abs(z) + 60) ** 2) - 30, 950.0); n = int(math.pi * R / 70)
        for q in range(n + 1):
            a = -0.42 + (math.pi + 0.84) * q / n; o = np.array([math.cos(a), math.sin(a), 0]); y = o[1] * R
            if y < GROUND + 40: continue
            w.part = "arch of the tunnel"; w.plate(o * R + Z * z, o, Z, (62, 44, 82), RUBY if m % 2 else GOLD)
            if m < 7 and q % 2 == m % 2: w.part = "brick"; w.plate(o * (R + 4) + Z * (z + 100), o, Z, (118, 22, 92), (W.BLUE, JADE)[(q // 2 + m) % 2]) if math.hypot(R + 40, abs(z + 100) + 60) < 1165 else None
    w.part = "bat"; r = np.random.default_rng(6)
    for i in range(26):
        z = r.uniform(-700, 480); R = min(math.sqrt(1125 ** 2 - (abs(z) + 60) ** 2) - 30, 950.0) - 50; a = math.pi / 2 + r.uniform(-0.75, 0.75); p = np.array([math.cos(a) * R, math.sin(a) * R, z]); w.part = "bat"; w.rod([p, p - UP * 66], 30, 26, 32, JADE, normal=Z); w.part = "wing of a bat"; [w.plate(p + X * 26 * v - UP * 34, W.unit(X * v + Z), UP, (34, 11, 74), W.BLUE) for v in (-1, 1)]


def sunday(w):
    walker(w, np.array([-345.0, GROUND + 16, 725.0]), np.array([0.35, 0, -0.93]), 1.5, GOLD, W.BLUE, RUBY, (-15, 120), "man with a cloth"); w.part = "cloth"; c = np.array([-205.0, -205.0, 680.0]); [w.plate(c + UP * 24 * m + X * 8 * m, W.unit(np.array([0.1, 0.2 * m, 1])), X, (22, 12, 62), W.BLUE) for m in (-1, 0, 1)]
    w.part = "bucket"; c = np.array([-150.0, GROUND + 40, 800.0]); [w.ring(c + UP * 28 * m, UP, 40 + 6 * m, 24, 15, 11, JADE) for m in range(4)]
    w.part = "post"; p = np.array([395.0, GROUND + 30, 690.0]); [w.ring(p + UP * 40 * m, UP, r, 37, 30, int(r / 5.4), RUBY) for m, r in enumerate((66, 50, 46, 46, 50, 70))]; w.part = "turn of the rope"; [w.ring(p + UP * (60 + 25 * m), UP, 84, 40, 22, 14, GOLD) for m in range(4)]
    w.part = "rope"; q = np.array([265.0, -392.0, 545.0]); L = [p + np.array([-60, 100, -50]), p + np.array([-110, 76, -70]), q + np.array([40, 6, 46]), q + np.array([0, 70, 10])]; w.rod(L, 24, 24, 34, GOLD, normal=UP); [w.rod([p + np.array([40, 60, 60]), p + np.array([30, 10, 130]), p + np.array([-60, -6, 160])], 24, 22, 34, GOLD, normal=UP)]
    w.part = "blanket"
    for v in (-1, 1):
        for a in np.arange(0.35, 2.7, 0.105):
            for m in range(4): o = np.array([math.sin(a) * v, 0, math.cos(a)]); w.plate(o * (520 + 16 * m) + UP * (-300 - 64 * m), W.unit(o + UP * 0.3), UP, (50, 16, 58), ((RUBY, GOLD, W.BLUE)[(int(a / 0.105) + m) % 3]))
    w.part = "sleeper"; [w.plate(np.array([0, GROUND + 14, z]), UP, X, (44, 26, 420), W.BLUE) for z in range(560, 960, 78)]; w.part = "rail"; [w.rod([np.array([150.0 * v, GROUND + 42, 540]), np.array([150.0 * v, GROUND + 42, 930])], 26, 24, 62, JADE, normal=UP) for v in (-1, 1)]
    w.part = "edge of the platform"
    for v in (-1, 1): [w.plate(np.array([v * 640.0, y, z]), X, Z, (52, 40, 88), (GOLD if y > -500 else JADE)) for z in range(-560, 561, 92) for y in (-560, -500) if math.hypot(640, z) > 530]
    w.part = "bench"
    for v, z in ((1, 200.0), (1, -200.0), (-1, 200.0), (-1, -200.0)): c = np.array([v * 760.0, -400.0, z]); [w.rod([c + X * dx * v + UP * dy - Z * 90, c + X * dx * v + UP * dy + Z * 90], 26, 14, 58, RUBY, normal=n) for dx, dy, n in ((-30, 0, UP), (2, 0, UP), (34, 34, X), (40, 72, X))]; [w.rod([c + Z * 70 * u - UP * 16, c + Z * 70 * u - UP * 70], 18, 18, 26, W.BLUE, normal=X) for u in (-1, 1)]
    w.part = "floor of the tunnel"; ground(w, lambda m, q: JADE if (m + q) % 2 else W.BLUE)


def build(w):
    front(w)
    sunday(w)
    steam(w)
    tunnel(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "rivet", "rim of the door", "handle of the door", "hinge of the door", "engine front", "lamp", "chimney", "buffer", "buffer beam", "cloth", "head of a man with a cloth", "hat of a man with a cloth", "man with a cloth", "leg of a man with a cloth", "arm of a man with a cloth", "bucket", "turn of the rope", "rope", "post", "blanket", "rail", "sleeper", "puff of steam", "bench", "edge of the platform", "arch of the tunnel", "bat", "wing of a bat", "brick", "floor of the tunnel")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Suds", "membrane": "Rails", "cytoplasm": ("Bat", "whorl"), "sky": "Hecameoverfaint"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Clover", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Lavender", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [
    {"species": "Owl", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Mouse", "element": "Charge", "count": 4},
    {"species": "Hedgehog", "element": "Space", "count": 4},
]
HIVES = []
