"""A cave behind the goal at the far end of a football pitch, on a Saturday."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "ballback"
SEED = 6313
NAME = "Can We Have Our Ball Back"
DESCRIPTION = "The core is a ball. If it goes over the bar at that end then it goes in the cave, and nobody has ever gone in after it. So there are four hundred of them. There is a troll in there. He had always wanted a family. And on the first Saturday there was an egg came in at the door, by itself, it rolled right up to his foot. He could not believe his luck. He has sat on every one of them. He turns them over at night, and he has knitted them all a hat. He has been at it for thirty one years, and he does not say anything, but not one of them has ever so much as tapped. And this Saturday there was a boy came in. He is number nine, it was his best ball, it was his birthday. He got to the corner and he saw the hats. And the troll put his finger up to his mouth. Well, what do you say. The boy sat down for a bit. He held some wool. And then he said that he had an idea what it was. He said, they want kicking, it brings them on. The troll went quite white. But he came out, he had one under each arm, and he had a look at what went on. They have put him in the goal. He does not know the rules. He only knows that nobody is going to let one of those hit the ground, and there has not been one get past him since the March."
ORIGIN = {
    "maker": "a football",
    "today": "a cave where a troll has been sitting on footballs for thirty one years, because he thinks that they are eggs",
    "needs": "a very large round football with patches on it, footballs in hats in nests on ledges all the way round a cave, a boy from behind in a striped shirt with a number nine on it, a troll sitting on a nest of footballs with his knitting, one small ball in a hat in a nest",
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


def stone(w, base, up, n, r, h, t, name):
    w.part = name
    for j in range(n): q = j / max(1, n - 1); w.ring(base + up * h * (j + 0.5), up, max(12, r * (1 - q) ** 0.8 * (1 + 0.16 * math.sin(j * 2.3 + r)) + 8), h * 0.93, max(12, 26 * (1 - 0.5 * q)), max(5, round(3 + r * (1 - q) / 9)), t[j % len(t)])


def on(w, x, y, a, size, t, n=508):
    d = np.array([x, y, math.sqrt(1 - x * x - y * y)]); v = np.array([math.cos(a), math.sin(a), 0.0]); w.plate(d * n, d, W.unit(v - d * (v @ d)), size, t)


def pixels(w, rows, q, y0, t, tall=1.0, n=512):
    mid = (len(rows[0]) - 1) / 2; [on(w, (mid - i) * q, y0 - j * q * tall, 0, (q * 508 * 0.95 * tall, 26, q * 508 * 0.95), t, n) for j, row in enumerate(rows) for i, ch in enumerate(row) if ch == '#']


def hanging(w, teams=((W.BLUE, JADE, W.BLUE), (W.BLUE, W.BLUE, GOLD)), low=0.80):
    for i, d in enumerate(W.fibonacci(520)):
        if d[1] > low and math.hypot(d[0], d[2]) > 0.36 and not (d[2] > 0 and abs(d[0]) < 0.32): stone(w, d * 1085, -UP, 2 + (i * 7) % 4, 32 + 6 * (i % 3), 48, teams[i % 2], "stone that hangs")


def ball(w):
    def seg(p, q, n):
        h = math.atan2(q[1] - p[1], q[0] - p[0]); L = math.hypot(q[0] - p[0], q[1] - p[1]) / n; [on(w, p[0] + (q[0] - p[0]) * (i + 0.5) / n, p[1] + (q[1] - p[1]) * (i + 0.5) / n, h, (13, 22, L * 470 * 0.92), W.BLUE, 501) for i in range(n)]
    def patch(cx, cy, r, a0):
        w.part = "patch of the football"; Q = 0.052; V = [(cx + r * math.cos(a0 + math.tau * i / 5), cy + r * math.sin(a0 + math.tau * i / 5)) for i in range(5)]
        for i in range(-9, 10):
            for j in range(-9, 10):
                x, y = cx + i * Q, cy + j * Q
                if math.hypot(x, y) < 0.69 and all((V[(m + 1) % 5][0] - V[m][0]) * (y - V[m][1]) - (V[(m + 1) % 5][1] - V[m][1]) * (x - V[m][0]) > -0.004 for m in range(5)): on(w, x, y, 0.0, (24.5, 20, 24.5), RUBY, 499)
        return V
    V = patch(0, 0, 0.235, math.pi / 2); w.part = "seam of the football"
    for i in range(5):
        a = math.pi / 2 + math.tau * i / 5; w.part = "seam of the football"; seg((0.25 * math.cos(a), 0.25 * math.sin(a)), (0.40 * math.cos(a), 0.40 * math.sin(a)), 2); P = (0.40 * math.cos(a), 0.40 * math.sin(a))
        for v in (-1, 1): b = a + 0.31 * v; seg(P, (0.52 * math.cos(b), 0.52 * math.sin(b)), 2)
        b = a + math.pi / 5; patch(0.62 * math.cos(b), 0.62 * math.sin(b), 0.20, b + math.pi)
    w.part = "side of the football"; shell(w, lambda d: JADE, 27, 474.0, 56)


def egg(w, c, o, k, K=1.0):
    g = np.cross(UP, o); t = (RUBY, GOLD, JADE)[k % 3]; t2 = (GOLD, W.BLUE, RUBY)[k % 3]; w.part = "nest of a football"; [w.plate(c + (g * math.cos(a) + o * math.sin(a)) * 42 * K + UP * 9 * K, W.unit(g * math.cos(a) + o * math.sin(a) + UP * 0.5), W.unit(-g * math.sin(a) + o * math.cos(a) + UP * 0.2 * (-1) ** i), (15 * K, 10 * K, 34 * K), GOLD) for i, a in enumerate(np.arange(8) * math.tau / 8)]
    b = c + UP * 38 * K; w.part = "football in a nest"
    for th, m in ((-0.35, 7), (0.35, 7)): [w.plate(b + ((g * math.cos(a) + o * math.sin(a)) * math.cos(th) + UP * math.sin(th)) * 30 * K, (g * math.cos(a) + o * math.sin(a)) * math.cos(th) + UP * math.sin(th), -g * math.sin(a) + o * math.cos(a), (20 * K, 8, 23 * K), W.BLUE if (i + k + (th > 0)) % 3 else RUBY) for i, a in enumerate((np.arange(m) + (0.5 if th > 0 else 0)) * math.tau / m)]
    w.part = "hat of a football"; tilt = W.unit(UP + g * 0.25 * (1 if k % 2 else -1)); w.ring(b + tilt * 27 * K, tilt, 27 * K, 14 * K, 13 * K, 8, t2); w.ring(b + tilt * 42 * K, tilt, 18 * K, 17 * K, 15 * K, 6, t); w.part = "bobble of a hat"; w.plate(b + tilt * 59 * K, o, tilt, (17 * K, 15 * K, 16 * K), t2)


def cave(w):
    M, R = 27, 1060.0
    for k in range(M):
        th = math.pi * (k + 0.5) / M - math.pi / 2; cr = math.cos(th); n = max(6, int(2 * math.pi * R * cr / 104))
        for i in range(n):
            a = 2 * math.pi * (i + 0.5 * (k % 2)) / n; o = np.array([math.sin(a), 0, math.cos(a)]); d = o * cr + UP * math.sin(th); r = R + 10 * math.sin(4 * a + 6 * th)
            if d[2] > 0.60 or d[1] * r < GROUND + 24: continue
            w.part = "rock of the football cave"; w.plate(d * r, W.unit(d + UP * 0.08 * math.sin(3 * i + 2 * k)), np.cross(UP, o), (math.pi * R / M * 0.92, 18, 2 * math.pi * R * cr / n * 0.92), (RUBY if i % 2 else GOLD) if d[1] > 0.60 and (3 * i + 4 * k) % 3 == 0 else W.BLUE)
    for q, y in enumerate((-446, -280, -114, 52, 218, 384)):
        r = math.sqrt(985 ** 2 - (abs(y) + (90 if y > -99 else 0)) ** 2) - 58; n = int(2 * math.pi * r / 82); m = int(2 * math.pi * r / 148)
        for i in range(n):
            a = 2 * math.pi * i / n; o = np.array([math.sin(a), 0, math.cos(a)]); g = np.cross(UP, o)
            if o[2] * r > 520: continue
            w.part = "ledge of the football cave"; w.plate(o * (r + 6) + UP * (y - 12), UP, g, (118, 20, 2 * math.pi * r / n * 0.94), W.BLUE if i % 5 else JADE)
        for i in range(m):
            a = 2 * math.pi * (i + 0.5 * (q % 2)) / m; o = np.array([math.sin(a), 0, math.cos(a)])
            if o[2] * r > 490: continue
            egg(w, o * r + UP * y, o, i + 2 * q, 1.12)


def front(w):
    c = np.array([-345.0, GROUND + 24, 725.0]); f = W.unit(np.array([0.42, 0, -0.9])); s = np.cross(UP, f); w.part = "boot of the boy"; [w.plate(c + s * 27 * v + f * 9 + UP * 12, UP, f, (28, 20, 52), RUBY) for v in (-1, 1)]; w.part = "sock of the boy"; [w.ring(c + s * 27 * v + UP * (38 + 30 * j), UP, 18, 29, 20, 7, GOLD if j == 0 else W.BLUE) for v in (-1, 1) for j in range(2)]; w.part = "shorts of the boy"; [w.ring(c + s * 26 * v + UP * 98, UP, 25, 30, 22, 8, W.BLUE) for v in (-1, 1)]; w.part = "shirt of the boy"; [w.ring(c + UP * (130 + 33 * j), UP, (56, 57, 56, 45)[j], 32, 26, (13, 13, 13, 10)[j], RUBY if j % 2 else JADE) for j in range(4)]
    w.part = "number on his shirt"; [w.plate(c - f * 80 + s * (1 - i) * 17 + UP * (212 - 17 * j), f, UP, (15, 11, 15), GOLD) for j, r in enumerate(("###", "#.#", "###", "..#", "###")) for i, ch in enumerate(r) if ch == "#"]; w.part = "head of the boy"; w.ring(c + UP * 262, UP, 32, 34, 26, 8, W.BLUE); w.part = "hair of the boy"; [w.plate(c + (s * math.cos(a) - f * math.sin(a)) * 45 + UP * 272, W.unit(s * math.cos(a) - f * math.sin(a)), UP, (21, 12, 30), GOLD) for a in np.linspace(0.0, math.pi, 7)]; w.ring(c + UP * 290, UP, 28, 16, 28, 7, GOLD)
    w.part = "arm of the boy"; w.rod([c + s * 56 + UP * 232, c + s * 98 + UP * 194, c + s * 96 + UP * 152 + f * 6], 19, 19, 34, JADE); w.rod([c - s * 56 + UP * 232, c - s * 102 + UP * 214 + f * 14, c - s * 92 + UP * 218 + f * 56], 19, 19, 34, JADE)
    p = np.array([395.0, GROUND + 24, 620.0]); w.part = "football under the troll"
    for i, a in enumerate(np.arange(8) * math.tau / 8 + 0.2): b = p + (X * math.cos(a) + Z * math.sin(a)) * 88 + UP * 28; [w.ring(b + UP * 26 * j - UP * 10, UP, 24, 25, 18, 7, W.BLUE if (i + j) % 2 else RUBY) for j in range(2)]
    w.part = "straw under the troll"; [w.plate(p + (X * math.cos(a) + Z * math.sin(a)) * 126 + UP * (13 + 6 * (i % 2)), W.unit(X * math.cos(a) + Z * math.sin(a) + UP * 0.6), W.unit(-X * math.sin(a) + Z * math.cos(a) + UP * 0.25 * (-1) ** i), (24, 11, 58), GOLD) for i, a in enumerate(np.arange(14) * math.tau / 14)]
    w.part = "body of the troll"; b = p + UP * 66; [w.ring(b + UP * (18 + 35 * j), UP, (92, 90, 80, 62)[j], 34, 28, (18, 18, 16, 13)[j], JADE) for j in range(4)]; w.part = "head of the troll"; h = b + UP * 164; [w.ring(h + UP * 31 * j, UP, (54, 50)[j], 30, 28, (12, 11)[j], JADE) for j in range(2)]; w.part = "nose of the troll"; [w.ring(h + Z * (76 + 22 * j) + UP * 8, Z, 19 - 4 * j, 21, 16, 7, RUBY) for j in range(2)]; w.part = "eye of the troll"; [w.plate(h + Z * 68 + X * 23 * v + UP * 36, Z, UP, (15, 9, 17), GOLD) for v in (-1, 1)]; w.part = "ear of the troll"; [w.plate(h + X * 84 * v + UP * 22, W.unit(Z + X * 0.3 * v), W.unit(X * v + UP * 0.35), (30, 12, 44), JADE) for v in (-1, 1)]; w.part = "hair of the troll"; [w.plate(h + X * 19 * i + UP * (66 - 3 * abs(i)), Z, W.unit(UP + X * 0.25 * i), (12, 12, 38), GOLD) for i in range(-2, 3)]
    w.part = "arm of the troll"; [w.rod([b + X * 76 * v + UP * 132, b + X * 118 * v + UP * 84 + Z * 26, b + X * 62 * v + UP * 78 + Z * 112], 29, 29, 38, JADE) for v in (-1, 1)]; w.part = "knitting of the troll"; m = b + UP * 92 + Z * 142; [w.plate(m + X * (-24 + 24 * i) - UP * (14 + 23 * j), Z, UP, (22, 10, 21), RUBY if j % 2 else GOLD) for i in range(3) for j in range(2)]; [w.rod([m + X * 8 * v, m + X * 80 * v + UP * 38], 9, 9, 34, W.BLUE) for v in (-1, 1)]
    q = np.array([75.0, GROUND + 24, 735.0]); egg(w, q, Z * -1.0, 1, 1.5)
    w.part = "floor of the football cave"; ground(w, lambda m, q: RUBY if (m * 3 + q) % 8 == 0 else GOLD if (m * 3 + q) % 8 == 4 else W.BLUE)


def build(w):
    ball(w)
    front(w)
    cave(w)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "patch of the football", "seam of the football", "side of the football", "number on his shirt", "hair of the boy", "head of the boy", "arm of the boy", "shirt of the boy", "shorts of the boy", "sock of the boy", "boot of the boy", "knitting of the troll", "eye of the troll", "nose of the troll", "hair of the troll", "ear of the troll", "head of the troll", "arm of the troll", "body of the troll", "football under the troll", "straw under the troll", "bobble of a hat", "hat of a football", "football in a nest", "nest of a football", "ledge of the football cave", "rock of the football cave", "floor of the football cave")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "PuzzleBall", "membrane": "Trellis", "cytoplasm": ("Ring", "clumps"), "sky": "Nursery"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Poppy", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [
    {"species": "Hedgehog", "element": "Mass", "count": 4},
    {"species": "Mouse", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Beetle", "element": "Space", "count": 4},
]
HIVES = []
